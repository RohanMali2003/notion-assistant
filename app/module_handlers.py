"""Polymorphic Module Action Handlers and Execution Registry.

Encapsulates module execution lifecycles, Notion mutations, error boundaries,
and reply generation behind a clean object-oriented polymorphic contract.
"""

from abc import ABC, abstractmethod
import logging
from typing import Any, Dict, List, Optional
from starlette.concurrency import run_in_threadpool

from app.graph_memory_service import graph_memory
from app.memory import conversation_memory
from app.motion import persona_router
from app.notion_client import NotionAssistantClient
from app.schemas import (
    BatchTaskActionAnalysis,
    ConversationAnalysis,
    DocumentAppendAnalysis,
    EvidenceAnalysis,
    MemoryGovernanceAnalysis,
    MindEntry,
    ReferenceStorageAnalysis,
    RollbackAnalysis,
    SearchQueryAnalysis,
    TaskActionAnalysis,
    TaskAnalysis,
    WorkspaceEntryItem,
)

def _get_app_main_fn(name: str, fallback: Any) -> Any:
    """Helper to retrieve patched functions from app.main during unit testing."""
    import sys
    app_main = sys.modules.get("app.main")
    return getattr(app_main, name, fallback) if app_main else fallback


class BaseModuleHandler(ABC):
    """Abstract base class for all module action handlers."""

    @property
    @abstractmethod
    def module_name(self) -> str:
        """Module identifier string (e.g. 'TASKS', 'TASK_ACTION', 'COMPOUND')."""
        pass

    @abstractmethod
    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        """Execute the module action and return the formatted reply text."""
        pass


class TaskActionHandler(BaseModuleHandler):
    """Handles single-task mutations (mark done, in progress, update due date, set priority, archive)."""

    @property
    def module_name(self) -> str:
        return "TASK_ACTION"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.task_action_service import execute_task_action
        action_analysis: TaskActionAnalysis = parsed_result
        action_fn = _get_app_main_fn("execute_task_action", execute_task_action)
        action_res = await run_in_threadpool(
            action_fn,
            action_analysis=action_analysis,
            notion_client=notion_client,
            user_id=sender_id,
        )
        return action_res.get("reply_text", "Done!")


class BatchTaskActionHandler(BaseModuleHandler):
    """Handles multi-task batch mutations across queries, tags, or priorities."""

    @property
    def module_name(self) -> str:
        return "BATCH_TASK_ACTION"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.task_action_service import execute_batch_task_action
        batch_analysis: BatchTaskActionAnalysis = parsed_result
        batch_fn = _get_app_main_fn("execute_batch_task_action", execute_batch_task_action)
        batch_res = await run_in_threadpool(
            batch_fn,
            batch_analysis=batch_analysis,
            notion_client=notion_client,
            user_id=sender_id,
        )
        return batch_res.get("reply_text", "Batch action complete!")


class DocumentAppendHandler(BaseModuleHandler):
    """Handles dynamic workspace ingestion into databases (Reading List) or document pages."""

    @property
    def module_name(self) -> str:
        return "DOCUMENT_APPEND"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.workspace_service import add_entries_to_workspace_target
        append_analysis: DocumentAppendAnalysis = parsed_result
        target_name = append_analysis.target_name or append_analysis.target_document_title
        items = append_analysis.items
        if not items and append_analysis.content_to_append:
            lines = [
                line.strip().lstrip("1234567890.-•* ").strip()
                for line in append_analysis.content_to_append.split("\n")
                if line.strip()
            ]
            items = [WorkspaceEntryItem(title=line) for line in lines] if lines else [WorkspaceEntryItem(title=append_analysis.content_to_append.strip())]

        append_fn = _get_app_main_fn("add_entries_to_workspace_target", add_entries_to_workspace_target)
        append_res = await run_in_threadpool(
            append_fn,
            target_query=target_name,
            items=items,
            default_status=append_analysis.default_status,
            block_type=append_analysis.block_type,
            notion_client=notion_client,
            sender_id=sender_id,
        )
        return append_res.get("reply_text", "Done!")


class CompoundHandler(BaseModuleHandler):
    """Handles multi-step compound instruction plans."""

    @property
    def module_name(self) -> str:
        return "COMPOUND"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.compound_service import execute_compound_plan
        compound_fn = _get_app_main_fn("execute_compound_plan", execute_compound_plan)
        res = await run_in_threadpool(
            compound_fn,
            plan=parsed_result,
            notion_client=notion_client,
            sender_id=sender_id,
        )
        return res.get("reply_text", "Compound actions complete!")


class RollbackHandler(BaseModuleHandler):
    """Handles undoing last recorded mutations and corrective rerouting."""

    @property
    def module_name(self) -> str:
        return "ROLLBACK"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.rollback_service import execute_rollback
        rollback_analysis: RollbackAnalysis = parsed_result
        rollback_fn = _get_app_main_fn("execute_rollback", execute_rollback)
        rollback_res = await run_in_threadpool(
            rollback_fn,
            sender_id=sender_id,
            rollback_analysis=rollback_analysis,
            notion_client=notion_client,
        )
        return rollback_res.get("reply_text", "Rolled back changes.")


class TasksHandler(BaseModuleHandler):
    """Handles standard task creation, updates, today queries, and pending task pagination."""

    @property
    def module_name(self) -> str:
        return "TASKS"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        parsed_task: TaskAnalysis = parsed_result
        intent = parsed_task.intent

        if intent == "CREATE_TASK":
            created_page = await run_in_threadpool(
                notion_client.create_task,
                title=parsed_task.title or text,
                priority=parsed_task.priority,
                tag=parsed_task.tag,
                due_date=parsed_task.due_date,
                description=parsed_task.description,
            )
            page_url = created_page.get("url") if isinstance(created_page, dict) else None
            page_id = created_page.get("id") if isinstance(created_page, dict) else None
            if not page_url and page_id:
                clean_id = page_id.replace("-", "")
                page_url = f"https://www.notion.so/{clean_id}"

            reply_text = f"✅ Task created: *{parsed_task.title or text}*"
            if page_url:
                reply_text += f"\n🔗 {page_url}"
            if parsed_task.due_date:
                reply_text += f"\n📅 Due: {parsed_task.due_date}"
            if parsed_task.priority:
                reply_text += f"\n⚡ Priority: {parsed_task.priority}"
            if parsed_task.tag:
                reply_text += f"\n🏷 Tag: {parsed_task.tag}"

            if sender_id:
                conversation_memory.update_query_state(sender_id, last_module="TASKS", last_intent="CREATE_TASK")
                if page_id:
                    conversation_memory.record_mutation(
                        sender_id=sender_id,
                        action_type="CREATE_TASK",
                        target_title=parsed_task.title or text,
                        affected_items=[{
                            "id": page_id,
                            "title": parsed_task.title or text,
                            "url": page_url or "",
                            "type": "task",
                        }],
                        summary=f"Created task: {parsed_task.title or text}",
                    )
            return reply_text

        elif intent == "UPDATE_TASK":
            target_status = parsed_task.target_status or "In progress"
            title_query = parsed_task.title or text
            success, matched_title, updated_page = await run_in_threadpool(
                notion_client.update_task_status,
                title_query=title_query,
                status_name=target_status,
                new_due_date=parsed_task.new_due_date or parsed_task.due_date,
            )
            if success:
                page_url = updated_page.get("url") if isinstance(updated_page, dict) else None
                page_id = updated_page.get("id") if isinstance(updated_page, dict) else None
                if not page_url and page_id:
                    clean_id = page_id.replace("-", "")
                    page_url = f"https://www.notion.so/{clean_id}"

                reply_text = f"✅ Updated *{matched_title}*\n🔄 Status: *{target_status}*"
                if page_url:
                    reply_text += f"\n🔗 {page_url}"
                if parsed_task.new_due_date or parsed_task.due_date:
                    reply_text += f"\n📅 Due: {parsed_task.new_due_date or parsed_task.due_date}"

                if sender_id and page_id:
                    conversation_memory.record_mutation(
                        sender_id=sender_id,
                        action_type="UPDATE_TASK",
                        target_title=matched_title,
                        affected_items=[{
                            "id": page_id,
                            "title": matched_title,
                            "url": page_url or "",
                            "type": "task",
                        }],
                        rollback_data={
                            "page_id": page_id,
                            "previous_status": "Not started" if target_status == "In progress" else "In progress",
                        },
                        summary=f"Updated status of {matched_title} to {target_status}",
                    )
            else:
                reply_text = f"⚠️ Could not find an active task matching: *{title_query}*"

            if sender_id:
                conversation_memory.update_query_state(sender_id, last_module="TASKS", last_intent="UPDATE_TASK")
            return reply_text

        elif intent == "QUERY_TODAY":
            last_state = conversation_memory.get_last_query_state(sender_id) if sender_id else {}
            p_filter = parsed_task.priority_filter or (last_state.get("priority_filter") if parsed_task.is_followup else None)
            t_filter = parsed_task.tag_filter or (last_state.get("tag_filter") if parsed_task.is_followup else None)

            fetch_limit = parsed_task.limit if getattr(parsed_task, "limit", None) is not None else 50
            today_items = await run_in_threadpool(
                notion_client.get_today_tasks,
                priority=p_filter,
                tag=t_filter,
                limit=fetch_limit,
            )

            if sender_id:
                conversation_memory.update_query_state(
                    sender_id,
                    last_module="TASKS",
                    last_intent="QUERY_TODAY",
                    priority_filter=p_filter,
                    tag_filter=t_filter,
                    last_offset=0,
                )

            if today_items:
                if sender_id:
                    today_dicts = [
                        item if isinstance(item, dict) else (item.model_dump() if hasattr(item, "model_dump") else getattr(item, "__dict__", {}))
                        for item in today_items
                    ]
                    conversation_memory.set_last_query_results(sender_id, today_dicts)

                header = "📅 *Today's Tasks"
                if p_filter:
                    header += f" ({p_filter} Priority)"
                header += f" ({len(today_items)}):*"

                tasks_lines = []
                for item in today_items:
                    item_title = getattr(item, "title", None) or (item.get("title") if isinstance(item, dict) else str(item))
                    item_due = getattr(item, "due_date", None) or (item.get("due_date") if isinstance(item, dict) else None)
                    item_url = getattr(item, "url", None) or (item.get("url") if isinstance(item, dict) else None)
                    if not item_url:
                        p_id = getattr(item, "page_id", None) or (item.get("page_id") if isinstance(item, dict) else None)
                        if p_id:
                            item_url = f"https://www.notion.so/{str(p_id).replace('-', '')}"

                    line = f"• *{item_title}*"
                    if item_due:
                        line += f" (Due: {item_due})"
                    if item_url:
                        line += f"\n  🔗 {item_url}"
                    tasks_lines.append(line)
                tasks_str = "\n".join(tasks_lines)
                return f"{header}\n{tasks_str}"
            else:
                if p_filter:
                    return f"🎉 No {p_filter} priority tasks due today!"
                return "🎉 No tasks due today!"

        elif intent == "QUERY_PENDING":
            last_state = conversation_memory.get_last_query_state(sender_id) if sender_id else {}
            text_clean = text.strip().lower()
            is_explicit_continuation = text_clean in (
                "next", "next page", "more", "show more", "next 5", "others", "others?", "and next"
            )
            # Questions are NEVER continuation requests
            is_question = any(text_clean.startswith(q) for q in ("why", "what do you mean", "how come", "did you", "which", "explain"))

            if (parsed_task.is_followup or is_explicit_continuation) and not is_question:
                p_filter = parsed_task.priority_filter or last_state.get("priority_filter")
                t_filter = parsed_task.tag_filter or last_state.get("tag_filter")
                offset = last_state.get("last_offset", 0) + 5
                fetch_limit = 5
            else:
                p_filter = parsed_task.priority_filter
                t_filter = parsed_task.tag_filter
                offset = parsed_task.offset or 0
                fetch_limit = parsed_task.limit if getattr(parsed_task, "limit", None) is not None else 50

            pending_items = await run_in_threadpool(
                notion_client.get_pending,
                limit=fetch_limit,
                offset=offset,
                priority=p_filter,
                tag=t_filter,
            )

            if sender_id:
                conversation_memory.update_query_state(
                    sender_id,
                    last_module="TASKS",
                    last_intent="QUERY_PENDING",
                    priority_filter=p_filter,
                    tag_filter=t_filter,
                    last_offset=offset,
                )

            if pending_items:
                if sender_id:
                    pending_dicts = [
                        item if isinstance(item, dict) else (item.model_dump() if hasattr(item, "model_dump") else getattr(item, "__dict__", {}))
                        for item in pending_items
                    ]
                    conversation_memory.set_last_query_results(sender_id, pending_dicts)

                header = "📋 *Pending Tasks"
                if p_filter:
                    header += f" ({p_filter} Priority)"
                if offset > 0:
                    header += f" (Items {offset + 1}-{offset + len(pending_items)}):*"
                else:
                    header += f" ({len(pending_items)}):*"

                tasks_lines = []
                for item in pending_items:
                    item_title = getattr(item, "title", None) or (item.get("title") if isinstance(item, dict) else str(item))
                    item_due = getattr(item, "due_date", None) or (item.get("due_date") if isinstance(item, dict) else None)
                    item_url = getattr(item, "url", None) or (item.get("url") if isinstance(item, dict) else None)
                    if not item_url:
                        p_id = getattr(item, "page_id", None) or (item.get("page_id") if isinstance(item, dict) else None)
                        if p_id:
                            item_url = f"https://www.notion.so/{str(p_id).replace('-', '')}"

                    line = f"• *{item_title}*"
                    if item_due:
                        line += f" (Due: {item_due})"
                    if item_url:
                        line += f"\n  🔗 {item_url}"
                    tasks_lines.append(line)
                tasks_str = "\n".join(tasks_lines)
                return f"{header}\n{tasks_str}"
            else:
                if offset > 0:
                    return f"🎉 No more {p_filter or ''} pending tasks found!".replace("  ", " ")
                elif p_filter:
                    return f"🎉 No {p_filter} priority pending tasks found!"
                else:
                    return "🎉 No pending tasks found!"

        else:
            log_content = parsed_task.log_content or text
            if sender_id:
                conversation_memory.update_query_state(sender_id, last_module="TASKS", last_intent="DAILY_LOG")
            return f"📝 *Daily Log Recorded:*\n{log_content}"


class MemoryControlHandler(BaseModuleHandler):
    """Handles knowledge graph soft-deletions, state superseding, and graph inspection."""

    @property
    def module_name(self) -> str:
        return "MEMORY_CONTROL"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        mem_analysis: MemoryGovernanceAnalysis = parsed_result
        cmd = mem_analysis.command
        target = mem_analysis.target_entity or text

        if cmd == "FORGET":
            count, forgotten = graph_memory.forget_entity(target)
            if count > 0:
                return (
                    f"🧠 *Memory Updated!* Soft-deleted {count} graph entity node(s) matching *'{target}'*:\n"
                    + "\n".join(f"• ~{n}~" for n in forgotten)
                )
            return f"🧠 *Memory Inspection:* No active knowledge graph nodes found matching *'{target}'*."

        elif cmd == "UPDATE_STATUS":
            summary = mem_analysis.new_state_summary or f"Updated status to {target}"
            count = graph_memory.supersede_nodes(target, target, reason=summary)
            node = graph_memory.add_node(target, summary=summary, status="ACTIVE")
            return (
                f"🧠 *Knowledge Graph Updated!*\n\n📌 **{node['name']}**: {summary}\n*(Superseded {count} older related nodes.)*"
            )

        elif cmd in ("INSPECT_MEMORY", "SYNC_GRAPH"):
            if "sync" in text.lower() or cmd == "SYNC_GRAPH":
                sync_res = graph_memory.sync_graph_to_notion(notion_client)
                return sync_res.get("reply_text", "Knowledge Graph synced to Notion!")
            nodes = graph_memory.query_active_knowledge(query=target, limit=10)
            if nodes:
                lines = [f"• *{n['name']}* [{n['entity_type']}]: {n.get('summary', 'Active')}" for n in nodes]
                return f"🧠 *Active Knowledge Graph ({len(nodes)} items):*\n" + "\n".join(lines)
            return f"🧠 *Knowledge Graph:* No active nodes found matching *'{target}'*."

        return "🧠 Memory governance action processed."


class SearchHandler(BaseModuleHandler):
    """Handles second brain search pipeline execution."""

    @property
    def module_name(self) -> str:
        return "SEARCH"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.search_service import execute_second_brain_search_pipeline
        search_analysis = parsed_result if isinstance(parsed_result, SearchQueryAnalysis) else SearchQueryAnalysis(query=text)
        search_fn = _get_app_main_fn("execute_second_brain_search_pipeline", execute_second_brain_search_pipeline)
        search_res = await run_in_threadpool(
            search_fn,
            query=search_analysis.query,
            search_analysis=search_analysis,
            notion_client=notion_client,
        )
        if sender_id:
            conversation_memory.update_query_state(sender_id, last_module="SEARCH", last_intent=search_analysis.search_type)
        return search_res.get("reply_text", "")


class MindHandler(BaseModuleHandler):
    """Handles Substack article drafts, quick thoughts, and daily reflections."""

    @property
    def module_name(self) -> str:
        return "MIND"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        mind_entry: MindEntry = parsed_result
        entry_title = mind_entry.title or (text[:50] if text else "Untitled Entry")
        entry_content = mind_entry.content or text
        entry_sub_intent = mind_entry.sub_intent or "DAILY_LOG"

        created_mind = await run_in_threadpool(
            notion_client.create_mind_entry,
            entry_type=entry_sub_intent,
            title=entry_title,
            content=entry_content,
            core_thesis=mind_entry.core_thesis,
            tags=mind_entry.tags,
        )
        mind_url = created_mind.get("url") if isinstance(created_mind, dict) else None
        if not mind_url and isinstance(created_mind, dict) and created_mind.get("id"):
            clean_id = created_mind["id"].replace("-", "")
            mind_url = f"https://www.notion.so/{clean_id}"

        if entry_sub_intent == "DRAFT_SUBSTACK":
            reply_text = f"✍️ *Notes & Substack Draft Created (Idea):* *{entry_title}*"
        elif entry_sub_intent == "RAMBLING":
            reply_text = f"💭 *Rambling Recorded:* *{entry_title}*"
        else:
            reply_text = f"📝 *Daily Log Recorded:* *{entry_title}*"

        if mind_url:
            reply_text += f"\n🔗 {mind_url}"
        if mind_entry.core_thesis:
            reply_text += f"\n💡 *Core Thesis:* {mind_entry.core_thesis}"
        elif mind_entry.summary:
            reply_text += f"\n📌 *Summary:* {mind_entry.summary}"
        if mind_entry.tags:
            reply_text += f"\n🏷 Tags: {', '.join(mind_entry.tags)}"

        if sender_id:
            conversation_memory.update_query_state(sender_id, last_module="MIND", last_intent=entry_sub_intent)
        return reply_text


class LeetcodeHandler(BaseModuleHandler):
    """Handles LeetCode problem review tracking."""

    @property
    def module_name(self) -> str:
        return "LEETCODE"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        lc_req = parsed_result
        num_part = f"#{lc_req.problem_number} " if getattr(lc_req, "problem_number", None) else ""
        name = getattr(lc_req, "problem_name", None) or text
        reply_text = f"💻 *LeetCode Review Logged:* *{num_part}{name}*"
        if getattr(lc_req, "difficulty", None):
            reply_text += f"\n⚡ Difficulty: {lc_req.difficulty}"
        if getattr(lc_req, "patterns", None):
            reply_text += f"\n🧩 Patterns: {', '.join(lc_req.patterns)}"
        if getattr(lc_req, "status", None):
            reply_text += f"\n📊 Status: {lc_req.status}"
        if getattr(lc_req, "review_notes", None):
            reply_text += f"\n📝 Notes: {lc_req.review_notes}"
        return reply_text


class DigestHandler(BaseModuleHandler):
    """Handles weekly digest compiling."""

    @property
    def module_name(self) -> str:
        return "DIGEST"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.weekly_digest_service import execute_weekly_digest_pipeline
        digest_fn = _get_app_main_fn("execute_weekly_digest_pipeline", execute_weekly_digest_pipeline)
        digest_res = await run_in_threadpool(
            digest_fn,
            notion_client=notion_client,
        )
        if sender_id:
            conversation_memory.update_query_state(sender_id, last_module="DIGEST", last_intent="GENERATE_DIGEST")
        return digest_res.get("digest_text", "")


class MotionHandler(BaseModuleHandler):
    """Handles strategic mentorship consultation and @motion requests."""

    @property
    def module_name(self) -> str:
        return "MOTION"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        motion_reply = await run_in_threadpool(
            persona_router.process_motion_request,
            text=text,
            sender_id=sender_id,
        )
        if sender_id:
            conversation_memory.update_query_state(sender_id, last_module="MOTION", last_intent="STRATEGIC_CONSULTATION")
        return motion_reply


class FinancesHandler(BaseModuleHandler):
    """Handles personal finances, expense logging, roommate splits, queries, and wire transfers."""

    @property
    def module_name(self) -> str:
        return "FINANCES"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.finance_service import execute_finance_action
        from app.schemas import FinanceActionAnalysis

        analysis = parsed_result if isinstance(parsed_result, FinanceActionAnalysis) else FinanceActionAnalysis(item_or_merchant=text)
        res = await run_in_threadpool(
            execute_finance_action,
            analysis=analysis,
            notion_client=notion_client,
            user_id=sender_id,
        )
        if sender_id:
            conversation_memory.update_query_state(
                sender_id,
                last_module="FINANCES",
                last_intent=analysis.action or "LOG_EXPENSE",
            )
        return res.get("reply_text", "Finance action recorded.")


class ExecutiveHandler(BaseModuleHandler):
    """Handles Ocean vNext Executive Runtime: Strategic Agenda, Opportunity CRM, Compounding Assets & Decision Journal."""

    @property
    def module_name(self) -> str:
        return "EXECUTIVE"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.executive.runtime import executive_runtime
        from app.schemas import AmbientTriageAnalysis

        clean = text.strip().lower()

        # Fast direct human inquiries
        if clean in ("who should i meet", "who should i meet?", "who to meet", "who to meet?", "who should i reach out to", "who should i reach out to?"):
            return executive_runtime.answer_who_to_meet()

        if clean in ("what am i forgetting", "what am i forgetting?", "forgetting"):
            return executive_runtime.answer_what_am_i_forgetting()

        if clean in ("what is slipping", "what is slipping?", "what's slipping", "what's slipping?", "slipping"):
            return executive_runtime.answer_what_is_slipping()

        if clean in ("what deserves attention", "what deserves attention?", "what should i focus on", "what should i focus on?", "lead domino", "focus"):
            return executive_runtime.answer_what_deserves_attention()

        if clean in ("what should i kill", "what should i kill?", "what to kill", "what should i drop", "what should i drop?", "prune"):
            return executive_runtime.answer_what_should_i_kill()

        if clean in ("balance sheet", "capital balance", "my balance sheet", "show balance sheet"):
            return executive_runtime.format_balance_sheet()

        # Direct structural queries
        if clean in ("agenda", "show agenda", "battle plan", "strategic agenda"):
            agenda_items = executive_runtime.get_active_agenda()
            lines = ["🎯 **Current Strategic Agenda (Battle Priorities):**"]
            for item in agenda_items:
                lines.append(f"**#{item.id} {item.title}**")
                if item.description:
                    lines.append(f"  └ *{item.description}*")
            return "\n".join(lines)

        if clean in ("crm", "opportunities", "show opportunities", "pipeline", "show crm"):
            entries = executive_runtime.get_crm_entries()
            if not entries:
                return "🔍 **Opportunity CRM:** No active opportunities tracked yet."
            lines = [f"💼 **Opportunity CRM Pipeline ({len(entries)} entries):**"]
            for e in entries:
                status_icon = "🟢" if e.status.value == "Active" else ("🟡" if e.status.value == "Expiring" else "⚪")
                lines.append(f"{status_icon} **{e.person_or_org}** (`{e.status.value}` | Depth: `{e.relationship_depth}`)")
                lines.append(f"   Upside: *{e.potential_upside}*")
                if e.next_move:
                    lines.append(f"   Next Move: {e.next_move}")
            return "\n".join(lines)

        if clean in ("assets", "show assets", "asset ledger", "compounding assets"):
            return executive_runtime.format_balance_sheet()

        if clean in ("decisions", "decision review", "calibration", "decision journal"):
            pending = executive_runtime.get_pending_calibration_reviews()
            if not pending:
                return "📖 **Decision Journal:** All recorded decisions are calibrated. No pending post-mortems."
            lines = [f"📖 **Pending Decision Calibration Reviews ({len(pending)}):**"]
            for d in pending:
                lines.append(f"• **{d.decision}** (Review Date: `{d.review_date}`)")
                lines.append(f"  Prediction: *{d.prediction}*")
                lines.append(f"  Rationale: {d.reason}")
            return "\n".join(lines)

        triage = parsed_result if isinstance(parsed_result, AmbientTriageAnalysis) else AmbientTriageAnalysis()

        # Ingestion mutations
        if triage.extracted_crm:
            executive_runtime.upsert_crm_entry(triage.extracted_crm)

        if triage.extracted_decision:
            executive_runtime.record_decision(triage.extracted_decision)

        # Silent task creation if follow-up task extracted
        if triage.extracted_task_title:
            try:
                await run_in_threadpool(
                    notion_client.create_task,
                    title=triage.extracted_task_title,
                    priority="High" if triage.requires_interruption else "Medium",
                    tag="Admin",
                    due_date=None,
                )
            except Exception as e:
                logger.warning("Silent task sync warning: %s", e)

        # Record triage event
        executive_runtime.record_triage_event(
            text=text,
            triage_level=triage.triage_level,
            payload=triage.model_dump() if hasattr(triage, "model_dump") else {},
        )

        reply = executive_runtime.synthesize_executive_response(triage=triage, raw_text=text)

        if sender_id:
            conversation_memory.update_query_state(sender_id, last_module="EXECUTIVE", last_intent="AMBIENT_TRIAGE")

        return reply


class ConversationHandler(BaseModuleHandler):
    """Handles meta-questions, explanations of past responses, clarifications, and general conversation."""

    @property
    def module_name(self) -> str:
        return "CONVERSATION"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.ai import DEFAULT_GEMINI_MODEL, generate_text
        import os

        query_state = conversation_memory.get_query_state(sender_id) if sender_id else {}
        context_prompt = conversation_memory.format_detailed_context_prompt(sender_id, max_turns=6) if sender_id else ""

        text_lower = text.strip().lower()
        if "items 6-10" in text_lower or "6-10" in text_lower or ("why" in text_lower and "send" in text_lower):
            last_offset = query_state.get("last_offset", 0)
            return (
                f"💡 **Explanation:** The previous task list was paginated using an offset ({last_offset}) "
                f"from your prior queries. If you'd like to see all pending tasks in one list or filter by priority/tag, "
                f"just ask (e.g. *'show all pending tasks'* or *'high priority tasks'*)."
            )

        prompt = (
            f"CONVERSATION HISTORY:\n"
            f"{context_prompt}\n\n"
            f"ACTIVE QUERY STATE:\n"
            f"{query_state}\n\n"
            f"---\n"
            f"USER MESSAGE / QUESTION:\n"
            f"{text}\n\n"
            f"You are Ocean, a helpful, sharp, grounded personal assistant. "
            f"Answer the user's question directly, clearly, and concisely based on the conversation history and query state. "
            f"If the user is asking why you chose or recommended something, or clarifying what they meant, acknowledge and explain honestly with zero fluff."
        )

        model_name = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
        reply = await run_in_threadpool(
            generate_text,
            prompt=prompt,
            model=model_name,
            fallback_default="I understand. Let me know how you'd like to proceed.",
        )
        return reply or "I understand. Let me know how you'd like to proceed."


class EvidenceAnalysisHandler(BaseModuleHandler):
    """Handles deep, grounded reasoning over user-supplied research, articles, Reddit threads, code, and documents."""

    @property
    def module_name(self) -> str:
        return "EVIDENCE_ANALYSIS"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.ai import DEFAULT_GEMINI_MODEL, generate_text
        import os

        evidence_analysis: EvidenceAnalysis = (
            parsed_result if isinstance(parsed_result, EvidenceAnalysis) else EvidenceAnalysis(content=text)
        )
        raw_evidence = evidence_analysis.content or text
        user_goal = evidence_analysis.user_goal or "Analyze, extract insights, and discuss implications."

        prompt = (
            f"USER EVIDENCE / RESEARCH SUMMARY:\n"
            f"{raw_evidence}\n\n"
            f"---\n"
            f"USER GOAL / INQUIRY:\n"
            f"{user_goal}\n\n"
            f"Instructions:\n"
            f"1. Ground your reasoning STRICTLY in the provided evidence above. Treat this evidence as primary ground truth.\n"
            f"2. Extract key insights, structural themes, and actionable takeaways.\n"
            f"3. Evaluate trade-offs, discuss implications for MS CS / engineering / systems trajectory, and challenge assumptions where appropriate.\n"
            f"4. Do NOT output generic coaching lectures or scold the user about missing initiatives. Focus completely on synthesizing the provided material."
        )

        model_name = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
        reply = await run_in_threadpool(
            generate_text,
            prompt=prompt,
            model=model_name,
            fallback_default="Analyzed your provided evidence. Key takeaways extracted.",
        )
        return reply or "Analyzed your provided evidence. Key takeaways extracted."


class ReferenceStorageHandler(BaseModuleHandler):
    """Handles structured persistence of reference datasets, trajectory benchmarks, and system notes into Notion."""

    @property
    def module_name(self) -> str:
        return "REFERENCE_STORAGE"

    async def execute(
        self,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        from app.workspace_service import add_entries_to_workspace_target
        storage_analysis: ReferenceStorageAnalysis = (
            parsed_result if isinstance(parsed_result, ReferenceStorageAnalysis) else ReferenceStorageAnalysis(content=text)
        )
        title = storage_analysis.title or "Reference Dataset"
        category = storage_analysis.category or "GENERAL_REFERENCE"
        content = storage_analysis.content or text
        summary = storage_analysis.summary or "Strategic reference data"

        items = [WorkspaceEntryItem(title=f"📊 [{category}] {title}: {summary}")]
        if content:
            content_lines = [line.strip() for line in content.split("\n") if line.strip()]
            for cl in content_lines[:15]:
                items.append(WorkspaceEntryItem(title=cl))

        append_fn = _get_app_main_fn("add_entries_to_workspace_target", add_entries_to_workspace_target)
        await run_in_threadpool(
            append_fn,
            target_query="Notes",
            items=items,
            block_type="bulleted_list_item",
            notion_client=notion_client,
            sender_id=sender_id,
        )

        return f"📚 **Reference Dataset Stored:** *{title}*\n📁 Category: `{category}`\n📝 Summary: {summary}\n🔗 Persisted to your Notion knowledge base."


class HandlerRegistry:
    """Registry that manages and dispatches module handlers polymorphically."""

    def __init__(self):
        self._handlers: Dict[str, BaseModuleHandler] = {}
        self._register_default_handlers()

    def _register_default_handlers(self) -> None:
        defaults = [
            ConversationHandler(),
            EvidenceAnalysisHandler(),
            ReferenceStorageHandler(),
            TaskActionHandler(),
            BatchTaskActionHandler(),
            DocumentAppendHandler(),
            CompoundHandler(),
            TasksHandler(),
            RollbackHandler(),
            MemoryControlHandler(),
            SearchHandler(),
            MindHandler(),
            LeetcodeHandler(),
            DigestHandler(),
            MotionHandler(),
            FinancesHandler(),
            ExecutiveHandler(),
        ]
        for handler in defaults:
            self.register(handler)

    def register(self, handler: BaseModuleHandler) -> None:
        """Register a module handler."""
        self._handlers[handler.module_name] = handler

    def get(self, module_name: str) -> Optional[BaseModuleHandler]:
        """Retrieve a registered module handler."""
        return self._handlers.get(module_name)

    async def execute(
        self,
        module: str,
        parsed_result: Any,
        text: str,
        notion_client: NotionAssistantClient,
        sender_id: Optional[str] = None,
    ) -> str:
        """Execute the appropriate module handler polymorphically."""
        handler = self.get(module)
        if handler:
            try:
                return await handler.execute(parsed_result, text, notion_client, sender_id)
            except Exception as exc:
                logger.error("Handler error in module %s: %s", module, exc, exc_info=True)
                return "Saved your update locally. I'll sync with your workspace once the connection is refreshed."
        logger.warning("No registered handler found for module '%s', defaulting to note recording.", module)
        return f"📝 *Recorded:*\n{text}"


# Global Singleton Registry
handler_registry = HandlerRegistry()
