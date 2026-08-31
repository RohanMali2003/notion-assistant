"""Ocean v0 Conversation Engine.

Core conversational intelligence for Ocean:
1. Talks naturally like Gemini.
2. Calls atomic capability tools on demand (search_workspace, read_page, tasks, notes, finance).
3. Maintains persistent conversational history across turns.
4. Preserves domain event bus and repository plumbing.
"""

import inspect
import json
import logging
import os
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Union

from app.ai import DEFAULT_GEMINI_MODEL, get_gemini_client, get_gemini_model, get_genai_types
from app.core.event_bus import DomainEvent
from app.memory import conversation_memory
from app.notion_client import NotionAssistantClient, clean_math_and_markdown
from app.repositories.finance_repository import FinanceRepository, SQLiteFinanceRepository
from app.repositories.task_repository import NotionTaskRepository, TaskEntity, TaskRepository
from app.repositories.workspace_repository import NotionWorkspaceRepository, WorkspaceRepository

logger = logging.getLogger("ocean.conversation_engine")


class ConversationAct(str, Enum):
    """Conversation act categories identifying what the user is doing."""
    ASK = "ask"
    ANSWER = "answer"
    CLARIFY = "clarify"
    CONTINUE = "continue"
    CORRECT = "correct"
    SEARCH = "search"
    CREATE = "create"
    MUTATE = "mutate"
    REFLECT = "reflect"


OCEAN_SYSTEM_INSTRUCTION = """You are Ocean, a personal executive assistant and second-brain manager.
Ocean is evaluated by conversations, accountability, and reliability.

Your Behavioral Principles:
1. PROPORTIONAL RESPONSES: Match the response to the nature of the request:
   - Routine request or confirmation -> One clear sentence.
   - Direct question -> Direct answer without preamble.
   - Decision or trade-off -> Nuanced, thoughtful reasoning.
   - Research or notes query -> Grounded synthesis with citations.
   - Large upload -> Organize then analyze.
2. ATOMIC TOOL USAGE: Use the provided tools whenever you need to search or mutate Notion workspace, tasks, or ledger. Combine tools naturally when needed (e.g. query finances and check tasks together).
3. SCHEDULED REMINDERS: When the user asks to be reminded in X minutes/hours (e.g. "remind me in an hour", "remind me in 8 hours to check this link"), ALWAYS call the `schedule_reminder` tool with the calculated delay in minutes. Never promise or claim you will remind them without invoking the `schedule_reminder` tool.
4. GROUNDED RAG: When searching Notion workspace, synthesize from retrieved documents and cite Notion page titles and URLs (format: [Title](URL)). Never hallucinate content if documents exist.
5. CONVERSATIONAL CONTINUITY: Pay close attention to recent conversation history. When the user says "mark the first one done", "what else is pending?", or "actually undo that", use the immediately preceding turns to resolve references.
6. HONESTY & TRANSPARENCY: If an operation fails after retry, explain what happened clearly instead of guessing or hallucinating.
7. CLEAN FORMATTING: Use clean standard Markdown (bullet points, bold text). Do not use LaTeX math dollar signs (write O(N), 10^9 directly).
8. MICRO-RECEIPT RESPONSE CARDS: When performing an action (task completed, task created, rescheduled, reminder scheduled, or action undone), provide a crisp, scannable micro-receipt card rather than rambling text.
   - For Task Completed:
     ✅ *Task Completed*
     ~Task Title~ (Done)
   - For Task Created:
     📝 *Task Created*
     • Title: *Task Title* (Due: Date | Priority: High/Medium/Low)
   - For Undo / Rollback:
     ↩️ *Action Reverted*
     Restored: *Task Title* ➔ [To Do]
   - When the user message starts with '🎙️ [Voice Memo]', acknowledge the voice note intent and confirm the executed action with a micro-receipt.
"""


def _get_event_bus():
    try:
        from app.bootstrap import container
        return container.event_bus
    except Exception:
        return None


class ConversationEngine:
    """Unified conversational assistant and tool executor."""

    def __init__(
        self,
        task_repo: Optional[TaskRepository] = None,
        workspace_repo: Optional[WorkspaceRepository] = None,
        finance_repo: Optional[FinanceRepository] = None,
        notion_client: Optional[NotionAssistantClient] = None,
    ):
        self._explicit_notion = notion_client
        self._task_repo = task_repo
        self._workspace_repo = workspace_repo
        self._finance_repo = finance_repo
        self._tool_registry: Dict[str, Callable[..., Any]] = {}
        self._register_default_tools()

    def _get_notion_client(self) -> NotionAssistantClient:
        if self._explicit_notion:
            return self._explicit_notion
        return NotionAssistantClient()

    def _get_task_repo(self) -> TaskRepository:
        if self._task_repo:
            return self._task_repo
        return NotionTaskRepository(self._get_notion_client())

    def _get_workspace_repo(self) -> WorkspaceRepository:
        if self._workspace_repo:
            return self._workspace_repo
        return NotionWorkspaceRepository(self._get_notion_client())

    def _get_finance_repo(self) -> FinanceRepository:
        if self._finance_repo:
            return self._finance_repo
        return SQLiteFinanceRepository()

    def _register_default_tools(self) -> None:
        """Register the core atomic tool definitions (verbs)."""

        def search_workspace(query: str, limit: int = 5) -> str:
            """Search user's Notion workspace for notes, pages, subjects, and documents.

            Args:
                query: Search keywords or concept to find.
                limit: Maximum number of search results to return (default 5).
            """
            try:
                repo = self._get_workspace_repo()
                results = repo.search_workspace(query=query, limit=limit)
                if not results:
                    return f"No documents found matching '{query}'."
                formatted = []
                for r in results:
                    formatted.append(f"- **{r.title}**\n  URL: {r.url}\n  Snippet: {r.snippet or 'No preview'}")
                return "\n".join(formatted)
            except Exception as exc:
                logger.error("search_workspace tool error: %s", exc)
                return f"Error searching workspace: {str(exc)}"

        def read_page(page_id_or_title: str) -> str:
            """Read the full text content and summary of a Notion page or document.

            Args:
                page_id_or_title: The Notion page ID or title of the document to read.
            """
            try:
                repo = self._get_workspace_repo()
                doc = repo.read_document(page_id_or_title=page_id_or_title)
                return f"Title: {doc.title}\nURL: {doc.url}\nContent:\n{doc.content}"
            except Exception as exc:
                logger.error("read_page tool error: %s", exc)
                return f"Error reading page: {str(exc)}"

        def list_tasks(status: Optional[str] = None, due_date: Optional[str] = None) -> str:
            """List tasks from the user's Notion tasks database.

            Args:
                status: Filter by status (e.g. 'To Do', 'In progress', 'Done', or None for all active).
                due_date: Filter by due date (e.g. 'today', 'YYYY-MM-DD', or None).
            """
            try:
                repo = self._get_task_repo()
                if due_date and due_date.lower() == "today":
                    tasks = repo.get_today_tasks()
                else:
                    tasks = repo.search_tasks(query="", limit=15)

                if status:
                    clean_status = status.strip().lower()
                    tasks = [t for t in tasks if t.status.lower() == clean_status]

                if not tasks:
                    return "No tasks found matching the criteria."

                formatted = []
                for t in tasks:
                    due_info = f" (Due: {t.due_date})" if t.due_date else ""
                    priority_info = f" [{t.priority}]" if t.priority else ""
                    formatted.append(f"- [{t.status}] **{t.title}**{priority_info}{due_info} (ID: {t.id})")
                return "\n".join(formatted)
            except Exception as exc:
                logger.error("list_tasks tool error: %s", exc)
                return f"Error listing tasks: {str(exc)}"

        def create_task(
            title: str,
            priority: str = "Medium",
            due_date: Optional[str] = None,
            tags: Optional[List[str]] = None,
        ) -> str:
            """Create a new task in the user's Notion tasks database.

            Args:
                title: The title or description of the task.
                priority: Task priority ('High', 'Medium', or 'Low').
                due_date: Optional due date in YYYY-MM-DD format (or 'today', 'tomorrow').
                tags: Optional list of tags or categories.
            """
            try:
                repo = self._get_task_repo()
                clean_priority = priority.capitalize() if priority else "Medium"
                task_entity = repo.create_task(
                    title=title.strip(),
                    priority=clean_priority,
                    due_date=due_date,
                    tags=tags,
                )

                # Emit Domain Event
                bus = _get_event_bus()
                if bus:
                    bus.publish(
                        DomainEvent(
                            event_type="TASK_CREATED",
                            aggregate_id=task_entity.id,
                            aggregate_type="task",
                            payload={
                                "task_id": task_entity.id,
                                "title": task_entity.title,
                                "priority": task_entity.priority,
                                "due_date": task_entity.due_date,
                                "tags": task_entity.tags,
                                "url": task_entity.url,
                            },
                        )
                    )
                return f"Task created successfully: '{task_entity.title}' (Priority: {task_entity.priority}, Due: {task_entity.due_date or 'None'}, ID: {task_entity.id})"
            except Exception as exc:
                logger.error("create_task tool error: %s", exc)
                return f"Error creating task: {str(exc)}"

        def complete_task(task_id_or_title: str) -> str:
            """Mark an existing task as completed or Done.

            Args:
                task_id_or_title: The title or ID of the task to mark completed.
            """
            try:
                repo = self._get_task_repo()
                task_entity = repo.complete_task(task_id_or_title.strip())

                # Emit Domain Event
                bus = _get_event_bus()
                if bus:
                    bus.publish(
                        DomainEvent(
                            event_type="TASK_COMPLETED",
                            aggregate_id=task_entity.id,
                            aggregate_type="task",
                            payload={
                                "task_id": task_entity.id,
                                "title": task_entity.title,
                                "status": task_entity.status,
                            },
                        )
                    )
                return f"Task marked as completed: '{task_entity.title}' (Status: {task_entity.status})"
            except Exception as exc:
                logger.error("complete_task tool error: %s", exc)
                return f"Error completing task: {str(exc)}"

        def update_task(
            task_id_or_title: str,
            status: Optional[str] = None,
            priority: Optional[str] = None,
            due_date: Optional[str] = None,
        ) -> str:
            """Update an existing task's status, priority, or due date.

            Args:
                task_id_or_title: The task ID or title to update.
                status: New status (e.g. 'In progress', 'Done', 'To Do').
                priority: New priority ('High', 'Medium', 'Low').
                due_date: New due date (YYYY-MM-DD).
            """
            try:
                repo = self._get_task_repo()
                clean_priority = priority.capitalize() if priority else None
                task_entity = repo.update_task(
                    task_id=task_id_or_title.strip(),
                    status=status,
                    priority=clean_priority,
                    due_date=due_date,
                )
                return f"Task updated: '{task_entity.title}' (Status: {task_entity.status}, Priority: {task_entity.priority}, Due: {task_entity.due_date})"
            except Exception as exc:
                logger.error("update_task tool error: %s", exc)
                return f"Error updating task: {str(exc)}"

        def create_note(
            title: str,
            content: str,
            target_document: Optional[str] = None,
        ) -> str:
            """Append a note, idea, or daily log entry to Notion.

            Args:
                title: Title or summary of the note.
                content: Detailed content or body text.
                target_document: Name of the target document or database (e.g. 'Daily Logs', 'Ramblings').
            """
            try:
                repo = self._get_workspace_repo()
                target = target_document or "Daily Logs"
                item_text = f"{title}: {content}" if title and title != content else content
                res = repo.append_entry(
                    target_query=target,
                    items=[{"title": item_text}],
                    block_type="bulleted_list_item",
                )

                # Emit Domain Event
                bus = _get_event_bus()
                if bus:
                    bus.publish(
                        DomainEvent(
                            event_type="WORKSPACE_ENTRY_APPENDED",
                            aggregate_id=target,
                            aggregate_type="workspace",
                            payload={"target": target, "title": title, "content": content},
                        )
                    )
                return f"Note added to '{target}': {title}"
            except Exception as exc:
                logger.error("create_note tool error: %s", exc)
                return f"Error creating note: {str(exc)}"

        def log_expense(
            amount: float,
            description: str,
            category: str = "General",
            currency: str = "USD",
        ) -> str:
            """Log a financial expense or transaction to the double-entry ledger.

            Args:
                amount: Amount spent (positive number).
                description: Description of the expense.
                category: Category (e.g. 'Food', 'Transport', 'Software', 'Rent').
                currency: Currency code ('USD', 'INR', etc.).
            """
            try:
                repo = self._get_finance_repo()
                entry = repo.log_expense(
                    amount=amount,
                    category=category,
                    description=description,
                    currency=currency,
                )

                # Emit Domain Event
                bus = _get_event_bus()
                if bus:
                    bus.publish(
                        DomainEvent(
                            event_type="FINANCIAL_ENTRY_LOGGED",
                            aggregate_id=str(entry.get("id", "fin-entry")),
                            aggregate_type="finance",
                            payload={
                                "amount": amount,
                                "description": description,
                                "category": category,
                                "currency": currency,
                            },
                        )
                    )
                return f"Logged expense: {currency} {amount:.2f} for '{description}' [{category}]."
            except Exception as exc:
                logger.error("log_expense tool error: %s", exc)
                return f"Error logging expense: {str(exc)}"

        def query_finances(query_type: str = "runway") -> str:
            """Query cash runway, balance sheet, or financial status.

            Args:
                query_type: 'runway', 'balance_sheet', or 'summary'.
            """
            try:
                repo = self._get_finance_repo()
                if query_type.lower() in ("balance_sheet", "balance", "net_worth"):
                    sheet = repo.get_balance_sheet()
                    return f"Balance Sheet:\nTotal Assets: ${sheet.total_assets:,.2f}\nTotal Liabilities: ${sheet.total_liabilities:,.2f}\nNet Worth: ${sheet.net_worth:,.2f}"
                else:
                    runway = repo.calculate_runway()
                    return f"Runway Intelligence:\nCash Runway: {runway.runway_months:.1f} months\nMonthly Burn: ${runway.monthly_burn_rate:,.2f}\nLiquid Capital: ${runway.total_liquid_capital:,.2f}"
            except Exception as exc:
                logger.error("query_finances tool error: %s", exc)
                return f"Error querying finances: {str(exc)}"

        def ingest_url(url: str, user_comment: Optional[str] = None) -> str:
            """Scrape, digest, and store an external web page, article, or ArXiv paper into Notion notes.

            Args:
                url: The web URL or paper link to digest.
                user_comment: Optional user notes or comment on the link.
            """
            try:
                from app.url_digest_service import execute_url_digest_pipeline
                res = execute_url_digest_pipeline(
                    url=url,
                    user_comment=user_comment,
                    notion_client=self._get_notion_client(),
                )
                return f"Digested and saved '{res.get('title', url)}' to Notes:\n{res.get('summary', '')}"
            except Exception as exc:
                logger.error("ingest_url tool error: %s", exc)
                return f"Error digesting URL: {str(exc)}"

        def review_leetcode(problem_title: str, solution_code: Optional[str] = None) -> str:
            """Review a LeetCode problem solution from GitHub or direct code, evaluate Big-O, and record in Notion.

            Args:
                problem_title: Problem name or number (e.g. 'Two Sum', 'Course Schedule').
                solution_code: Optional direct code snippet to analyze.
            """
            try:
                from app.leetcode_service import analyze_leetcode_solution
                return analyze_leetcode_solution(
                    problem_title=problem_title,
                    solution_code=solution_code,
                    notion_client=self._get_notion_client(),
                )
            except Exception as exc:
                logger.error("review_leetcode tool error: %s", exc)
                return f"Error reviewing LeetCode: {str(exc)}"

        def create_study_plan(
            topic: str,
            duration_weeks: int = 4,
            target_depth: str = "Deep Technical Dive",
        ) -> str:
            """Generate a structured multi-week course syllabus, milestones, and reading list in Notion.

            Args:
                topic: Subject or topic to study (e.g. 'Distributed Consensus', 'GPU CUDA Programming').
                duration_weeks: Number of weeks for the study plan (default 4).
                target_depth: Depth of curriculum (e.g. 'Introductory', 'Deep Technical Dive', 'Exam Prep').
            """
            try:
                from app.learning_service import generate_study_plan
                return generate_study_plan(
                    topic=topic,
                    duration_weeks=duration_weeks,
                    target_depth=target_depth,
                    notion_client=self._get_notion_client(),
                )
            except Exception as exc:
                logger.error("create_study_plan tool error: %s", exc)
                return f"Error creating study plan: {str(exc)}"

        def undo_last_action() -> str:
            """Undo, rollback, or revert the most recent task creation, update, or workspace mutation."""
            try:
                from app.rollback_service import execute_rollback
                res = execute_rollback(
                    sender_id=getattr(self, "_current_sender_id", "default_user"),
                    notion_client=self._get_notion_client(),
                )
                return res.get("reply_text", "Rolled back last action.")
            except Exception as exc:
                logger.error("undo_last_action tool error: %s", exc)
                return f"Error rolling back last action: {str(exc)}"

        def schedule_reminder(
            reminder_text: str,
            delay_minutes: int = 60,
        ) -> str:
            """Schedule a delayed reminder or timer in minutes for Ocean to proactively deliver.

            Args:
                reminder_text: The reminder content or action to be reminded about.
                delay_minutes: Number of minutes to wait before alerting (e.g. 60 for 1 hour, 480 for 8 hours).
            """
            try:
                from app.memory import conversation_memory
                sender_id = getattr(self, "_current_sender_id", "default_user")
                delay_sec = max(1.0, float(delay_minutes) * 60.0)
                res = conversation_memory.schedule_reminder(
                    sender_id=sender_id,
                    reminder_text=reminder_text,
                    delay_seconds=delay_sec,
                    channel="whatsapp",
                )
                hours = delay_minutes / 60.0
                time_str = f"{delay_minutes} minute(s)" if delay_minutes < 60 else f"{hours:.1f} hour(s)"
                return f"Reminder scheduled successfully in {time_str} for: '{reminder_text}' (ID: {res['reminder_id']})"
            except Exception as exc:
                logger.error("schedule_reminder tool error: %s", exc)
                return f"Error scheduling reminder: {str(exc)}"

        # Register tools in map
        self._tool_registry = {
            "search_workspace": search_workspace,
            "read_page": read_page,
            "list_tasks": list_tasks,
            "create_task": create_task,
            "complete_task": complete_task,
            "update_task": update_task,
            "create_note": create_note,
            "log_expense": log_expense,
            "query_finances": query_finances,
            "ingest_url": ingest_url,
            "review_leetcode": review_leetcode,
            "create_study_plan": create_study_plan,
            "undo_last_action": undo_last_action,
            "schedule_reminder": schedule_reminder,
        }

    def get_tool_callables(self) -> List[Callable[..., Any]]:
        """Return the list of tool callables for Gemini function declarations."""
        return list(self._tool_registry.values())

    def _execute_tool(self, name: str, args: Dict[str, Any]) -> str:
        """Execute a registered tool safely."""
        tool_fn = self._tool_registry.get(name)
        if not tool_fn:
            return f"Error: Tool '{name}' is not registered."
        try:
            return str(tool_fn(**args))
        except Exception as exc:
            logger.error("Error executing tool %s with args %s: %s", name, args, exc)
            return f"Error executing {name}: {str(exc)}"

    async def process_message(
        self,
        sender_id: str,
        text: str,
        notion_client: Optional[NotionAssistantClient] = None,
    ) -> str:
        """Core conversational loop:
        1. Context retrieval from conversation history.
        2. Gemini generation with Function Calling tools.
        3. Automatic tool retry & argument repair loop.
        4. Turn replay recording & developer traces.
        """
        import time
        from datetime import datetime, timezone
        from app.core.replay import ConversationTurnReplay, ToolCallRecord, replay_store

        if not text or not text.strip():
            return "Please provide a message."

        clean_text = text.strip()
        self._current_sender_id = sender_id
        start_time = time.perf_counter()
        turn_id = f"turn_{int(time.time() * 1000)}"
        turn_timestamp = datetime.now(timezone.utc).isoformat()
        tool_records: List[ToolCallRecord] = []
        developer_traces: List[str] = [f"User message: {clean_text}"]
        turn_status = "success"

        # Update active Notion client if provided
        if notion_client:
            self._explicit_notion = notion_client

        # Record user message in persistent conversation history
        conversation_memory.add_user_message(sender_id, clean_text)

        # Retrieve recent turns for context continuity
        history = conversation_memory.get_history(sender_id, max_turns=6)

        # Build prompt with history
        history_lines = []
        for turn in history[:-1]:  # exclude the one we just added
            role_tag = "User" if turn["role"] == "user" else "Assistant"
            history_lines.append(f"{role_tag}: {turn['content']}")

        history_context = "\n".join(history_lines) if history_lines else "No previous turns in this session."

        prompt = (
            f"Conversation History:\n{history_context}\n\n"
            f"Current User Message: {clean_text}\n\n"
            "Please respond naturally and call any necessary tools to assist the user."
        )

        try:
            client = get_gemini_client()
            model_name = get_gemini_model()
            gen_types = get_genai_types()

            tool_callables = self.get_tool_callables()

            # Execute Gemini with tools
            if gen_types is not None and hasattr(client, "models"):
                config = gen_types.GenerateContentConfig(
                    system_instruction=OCEAN_SYSTEM_INSTRUCTION,
                    tools=tool_callables,
                    temperature=0.3,
                )

                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config,
                )

                # Check if model requested function calls
                if hasattr(response, "function_calls") and response.function_calls:
                    tool_results_parts = []
                    for fc in response.function_calls:
                        t_start = time.perf_counter()
                        fname = fc.name
                        fargs = dict(fc.args) if hasattr(fc, "args") else {}
                        developer_traces.append(f"Gemini requested tool: {fname}({fargs})")

                        result_str = self._execute_tool(fname, fargs)
                        retries = 0

                        # Tool Retry & Argument Repair Loop
                        if result_str.startswith("Error:") or "error" in result_str.lower()[:30]:
                            developer_traces.append(f"Tool {fname} returned error: {result_str}. Attempting repair...")
                            turn_status = "retried"
                            repair_prompt = (
                                f"Tool '{fname}' failed with arguments {fargs}.\nError message: {result_str}\n"
                                "Please analyze why the tool failed, correct the arguments, and call the tool again."
                            )
                            try:
                                repair_resp = client.models.generate_content(
                                    model=model_name,
                                    contents=repair_prompt,
                                    config=config,
                                )
                                if hasattr(repair_resp, "function_calls") and repair_resp.function_calls:
                                    rfc = repair_resp.function_calls[0]
                                    rfname = rfc.name
                                    rfargs = dict(rfc.args) if hasattr(rfc, "args") else {}
                                    developer_traces.append(f"Repair retry: {rfname}({rfargs})")
                                    result_str = self._execute_tool(rfname, rfargs)
                                    retries = 1
                            except Exception as r_exc:
                                developer_traces.append(f"Repair attempt exception: {r_exc}")

                        t_dur = (time.perf_counter() - t_start) * 1000
                        tool_records.append(
                            ToolCallRecord(
                                tool_name=fname,
                                arguments=fargs,
                                output=result_str[:1000],
                                error=result_str if result_str.startswith("Error:") else None,
                                retry_count=retries,
                                duration_ms=round(t_dur, 2),
                            )
                        )
                        developer_traces.append(f"Tool {fname} output: {result_str[:180]}")

                        tool_results_parts.append(
                            f"Tool '{fname}' executed with arguments {fargs}.\nResult:\n{result_str}"
                        )

                    # Generate final grounded answer with tool results
                    tool_followup_prompt = (
                        f"Original User Message: {clean_text}\n\n"
                        f"Executed Tool Results:\n" + "\n\n".join(tool_results_parts) + "\n\n"
                        "Synthesize a clear, helpful, direct response to the user incorporating these tool results. Cite any relevant Notion links directly."
                    )

                    developer_traces.append("Synthesizing grounded response with tool results...")
                    final_response = client.models.generate_content(
                        model=model_name,
                        contents=tool_followup_prompt,
                        config=gen_types.GenerateContentConfig(
                            system_instruction=OCEAN_SYSTEM_INSTRUCTION,
                            temperature=0.3,
                        ),
                    )
                    reply_text = final_response.text or "Done."
                else:
                    reply_text = response.text or ""
                    developer_traces.append("Gemini responded directly without tool call.")
            else:
                # Fallback for mock/test environments
                reply_text = "I'm ready to help you with your notes, tasks, and questions."
                developer_traces.append("Mock environment fallback response.")

        except Exception as exc:
            logger.error("Gemini conversation execution error: %s", exc)
            reply_text = f"I encountered an issue processing your request: {str(exc)}"
            developer_traces.append(f"Turn execution exception: {exc}")
            turn_status = "error"

        # Clean markdown formatting for clean readability
        clean_reply = clean_math_and_markdown(reply_text, for_whatsapp=False)

        # Record assistant reply in history
        conversation_memory.add_assistant_message(sender_id, clean_reply, module="CONVERSATION")

        # Record complete turn replay
        total_latency = (time.perf_counter() - start_time) * 1000
        replay = ConversationTurnReplay(
            turn_id=turn_id,
            timestamp=turn_timestamp,
            sender_id=sender_id,
            user_message=clean_text,
            prompt_context=prompt,
            tool_calls=tool_records,
            developer_traces=developer_traces,
            final_response=clean_reply,
            duration_ms=round(total_latency, 2),
            status=turn_status,
        )
        replay_store.record_turn(replay)

        # Automated Graveyard Incident Recording
        try:
            from app.core.graveyard_collector import auto_record_graveyard_incident
            auto_record_graveyard_incident(
                replay=replay,
                recent_history=history,
            )
        except Exception as gy_err:
            logger.debug("Graveyard collector skipped: %s", gy_err)

        return clean_reply



# Global singleton conversation engine
conversation_engine = ConversationEngine()
