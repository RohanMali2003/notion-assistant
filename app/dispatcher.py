"""Unified Message and Module Action Dispatcher.

Orchestrates incoming messages across channels (WhatsApp, Telegram, API),
routes module executions, manages conversational state, and triggers background pipelines.
"""

import logging
from typing import Any, Dict, Optional
from fastapi import BackgroundTasks
from starlette.concurrency import run_in_threadpool

from app.graph_memory_service import graph_memory
from app.learning_service import execute_learning_background_pipeline
from app.leetcode_service import execute_leetcode_background_pipeline
from app.memory import conversation_memory
from app.module_handlers import handler_registry
from app.motion import persona_router
from app.notion_client import NotionAssistantClient
from app.notifier import send_notification
from app.parsers import analyze_user_text_two_stage
from app.schemas import (
    RollbackAnalysis,
    SearchQueryAnalysis,
    TaskActionAnalysis,
    TaskActionType,
    TaskAnalysis,
    WorkspaceEntryItem,
)
from app.search_service import execute_second_brain_search_pipeline
from app.url_digest_service import (
    execute_url_digest_background_pipeline,
    extract_urls,
    is_url_dominant_message,
)
from app.weekly_digest_service import execute_weekly_digest_pipeline

logger = logging.getLogger("notion-assistant.dispatcher")


from app.core.cards import Card, CardAction, CardSection
from app.core.interaction_policy import interaction_policy, VerbosityLevel


async def handle_pending_menu_reply(
    sender_id: str,
    text: str,
    notion_client: NotionAssistantClient,
) -> Optional[str]:
    """Check if user text or button tap resolves a pending interactive disambiguation menu."""
    pending_menu = conversation_memory.get_pending_menu(sender_id)
    if not pending_menu:
        return None

    clean = text.strip().lower()
    idx = None
    if clean in ("1", "1st", "first", "option 1", "choice 1", "#1", "menu_choice_0", "choice_0", "btn_0", "btn_choice_0"):
        idx = 0
    elif clean in ("2", "2nd", "second", "option 2", "choice 2", "#2", "menu_choice_1", "choice_1", "btn_1", "btn_choice_1"):
        idx = 1
    elif clean in ("3", "3rd", "third", "option 3", "choice 3", "#3", "menu_choice_2", "choice_2", "btn_2", "btn_choice_2"):
        idx = 2

    candidates = pending_menu.get("candidates", [])
    if idx is None:
        for c_idx, c in enumerate(candidates):
            c_title = c.get("title", "").strip().lower()
            if c_title and (clean == c_title or clean in c_title or c.get("page_id") == clean):
                idx = c_idx
                break

    if idx is not None and 0 <= idx < len(candidates):
        selected_item = candidates[idx]
        conversation_memory.clear_pending_menu(sender_id)

        module = pending_menu.get("module")
        if module == "TASK_ACTION":
            raw_action = pending_menu.get("action_analysis", {})
            action_analysis = TaskActionAnalysis.model_validate(raw_action)
            page_id = selected_item.get("page_id")
            task_title = selected_item.get("title", "Untitled")
            task_url = selected_item.get("url", "#")
            action_type = action_analysis.action

            if action_type == TaskActionType.MARK_DONE:
                status_name = action_analysis.new_status_name or "Done"
                notion_client.client.pages.update(
                    page_id=page_id,
                    properties={"Status": {"status": {"name": status_name}}},
                )
                return f"✅ Selected **#{idx+1}**: Marked **[{task_title}]({task_url})** as *{status_name}*!"
            elif action_type == TaskActionType.MARK_IN_PROGRESS:
                status_name = action_analysis.new_status_name or "In progress"
                notion_client.client.pages.update(
                    page_id=page_id,
                    properties={"Status": {"status": {"name": status_name}}},
                )
                return f"🔄 Selected **#{idx+1}**: Set **[{task_title}]({task_url})** to *{status_name}*!"
            elif action_type == TaskActionType.DELETE_TASK:
                notion_client.client.pages.update(page_id=page_id, archived=True)
                return f"🗑️ Selected **#{idx+1}**: Archived **[{task_title}]({task_url})**!"

    return None


async def handle_active_workflow_reply(
    sender_id: str,
    text: str,
    notion_client: NotionAssistantClient,
) -> Optional[Any]:
    """Check if user text or button tap advances an active multi-turn workflow."""
    workflow = conversation_memory.get_active_workflow(sender_id)
    if not workflow:
        return None

    clean = text.strip().lower()
    wf_type = workflow.get("workflow_type")
    step = workflow.get("step")
    state = workflow.get("state", {})

    if wf_type == "OPPORTUNITY_WORKFLOW":
        if step == "AWAITING_DRAFT_ACTION":
            if clean in ("btn_email", "email", "draft", "yes", "draft email"):
                conversation_memory.set_active_workflow(
                    sender_id=sender_id,
                    workflow_type=wf_type,
                    step="AWAITING_SCHEDULE",
                    state_data=state,
                )
                target_name = state.get("target_name", "Contact")
                card = Card(
                    header="Email Draft Ready",
                    subtitle=f"Follow-up for {target_name}",
                    sections=[
                        CardSection(
                            title="Draft Preview",
                            content=f"Hi {target_name},\n\nThank you for our conversation earlier today. I would love to connect this week to discuss next steps.\n\nBest regards,\nOcean",
                        )
                    ],
                    actions=[
                        CardAction(id="btn_schedule_9am", label="Send 9 AM", is_primary=True),
                        CardAction(id="btn_schedule_2pm", label="Send 2 PM"),
                        CardAction(id="btn_dismiss", label="Dismiss"),
                    ],
                    footer="Select schedule time",
                )
                return card
            elif clean in ("btn_dismiss", "dismiss", "ignore", "cancel"):
                conversation_memory.clear_active_workflow(sender_id)
                return "Opportunity workflow dismissed."

        elif step == "AWAITING_SCHEDULE":
            if clean in ("btn_schedule_9am", "btn_schedule_2pm", "9 am", "2 pm", "schedule"):
                time_slot = "9:00 AM" if "9" in clean else "2:00 PM"
                target_name = state.get("target_name", "Contact")
                try:
                    if notion_client.client:
                        notion_client.add_task(f"Send follow-up email to {target_name} ({time_slot})")
                except Exception:
                    pass

                conversation_memory.clear_active_workflow(sender_id)
                card = Card(
                    header="Workflow Completed",
                    subtitle="Reminder Scheduled",
                    sections=[
                        CardSection(
                            title=None,
                            content=f"Follow-up task created for tomorrow at *{time_slot}*.",
                            badge="⏰",
                        )
                    ],
                    actions=[
                        CardAction(id="today", label="View Today", is_primary=True),
                    ],
                )
                return card
            elif clean in ("btn_dismiss", "dismiss", "cancel"):
                conversation_memory.clear_active_workflow(sender_id)
                return "Workflow dismissed."

    return None


from app.module_handlers import handler_registry


def _get_app_main_fn(name: str, fallback: Any) -> Any:
    """Helper to retrieve patched functions from app.main during unit testing."""
    import sys
    app_main = sys.modules.get("app.main")
    return getattr(app_main, name, fallback) if app_main else fallback


async def execute_module_action(
    module: str,
    parsed_result: Any,
    text: str,
    notion_client: NotionAssistantClient,
    sender_id: Optional[str] = None,
) -> str:
    """Execute module action polymorphically via handler_registry."""
    return await handler_registry.execute(
        module=module,
        parsed_result=parsed_result,
        text=text,
        notion_client=notion_client,
        sender_id=sender_id,
    )


async def process_incoming_text_message(
    text: str,
    sender_id: str,
    background_tasks: BackgroundTasks,
    notion_client: NotionAssistantClient,
    to_phone: Optional[str] = None,
    chat_id: Optional[str] = None,
    whatsapp_client: Optional[Any] = None,
    telegram_client: Optional[Any] = None,
) -> Optional[str]:
    """Unified text message processing pipeline across WhatsApp and Telegram.

    Returns reply text if synchronous reply is appropriate.
    """
    # 1. Check for 1-Tap URL Ingestion
    if is_url_dominant_message(text):
        urls = extract_urls(text)
        if urls:
            primary_url = urls[0]
            send_notification(
                "Digesting link with Gemini...",
                to_phone=to_phone,
                chat_id=chat_id,
                whatsapp_client=whatsapp_client,
                telegram_client=telegram_client,
            )
            conversation_memory.add_assistant_message(sender_id, "Digesting link with Gemini...", module="LEARNING")
            url_bg = _get_app_main_fn("execute_url_digest_background_pipeline", execute_url_digest_background_pipeline)
            background_tasks.add_task(
                url_bg,
                url=primary_url,
                user_comment=text,
                to_phone=to_phone,
                chat_id=chat_id,
            )
            return None

    # 2. Check for interactive disambiguation menu reply
    pending_menu_reply = await handle_pending_menu_reply(sender_id, text, notion_client)
    if pending_menu_reply:
        send_notification(
            pending_menu_reply,
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, pending_menu_reply, module="TASK_ACTION")
        return None

    # 2.5 Check for Active Multi-Turn Workflow reply
    workflow_reply = await handle_active_workflow_reply(sender_id, text, notion_client)
    if workflow_reply:
        if isinstance(workflow_reply, Card):
            send_notification(
                text=workflow_reply.render_text(),
                card=workflow_reply,
                to_phone=to_phone,
                chat_id=chat_id,
                whatsapp_client=whatsapp_client,
                telegram_client=telegram_client,
            )
            conversation_memory.add_assistant_message(sender_id, workflow_reply.render_text(), module="WORKFLOW")
            return workflow_reply.render_text()
        else:
            send_notification(
                str(workflow_reply),
                to_phone=to_phone,
                chat_id=chat_id,
                whatsapp_client=whatsapp_client,
                telegram_client=telegram_client,
            )
            conversation_memory.add_assistant_message(sender_id, str(workflow_reply), module="WORKFLOW")
            return str(workflow_reply)

    # 3. Check for Motion Persona Routing (@motion or motion:)
    if persona_router.is_motion_invoked(text):
        conversation_memory.add_user_message(sender_id, text)
        reply_text = await run_in_threadpool(
            persona_router.process_motion_request,
            text=text,
            sender_id=sender_id,
        )
        send_notification(
            reply_text,
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, reply_text, module="MOTION")
        return None

    # 3.5 Check for Instant Deterministic Fast-Paths (0ms LLM Latency)
    clean_lower = text.strip().lower().rstrip(".!?")

    # Daily Mission Fast-Paths
    if clean_lower.startswith("mission:") or clean_lower.startswith("today's mission:"):
        mission_body = text.split(":", 1)[1].strip()
        conversation_memory.set_daily_mission(sender_id, mission_body)
        card = Card(
            header="Daily Mission Locked",
            sections=[
                CardSection(title=None, content=f"🎯 *{mission_body}*", badge="🔥")
            ],
            actions=[
                CardAction(id="today", label="View Today", is_primary=True),
                CardAction(id="btn_runway", label="Runway"),
            ],
            footer="Stay focused on the lead domino",
        )
        send_notification(
            card.render_text(),
            card=card,
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, card.render_text(), module="MISSION")
        return card.render_text()

    if clean_lower in ("mission", "today's mission", "daily mission", "my mission"):
        mission_record = conversation_memory.get_daily_mission(sender_id)
        if mission_record:
            m_text = mission_record["mission_text"]
            card = Card(
                header="Today's Mission",
                sections=[CardSection(title=None, content=f"🎯 *{m_text}*", badge="🔥")],
                actions=[CardAction(id="today", label="Today Focus", is_primary=True)],
            )
            msg = card.render_text()
        else:
            msg = "🎯 *No active mission set for today.*\nReply with `mission: <your goal>` to lock one in."
        send_notification(msg, to_phone=to_phone, chat_id=chat_id, whatsapp_client=whatsapp_client, telegram_client=telegram_client)
        conversation_memory.add_assistant_message(sender_id, msg, module="MISSION")
        return msg

    # Opportunity Detection / Proactive Workflow Trigger
    if any(kw in clean_lower for kw in ("met prof", "met professor", "spoke with prof", "spoke with professor")) and not clean_lower.startswith("query"):
        conversation_memory.add_user_message(sender_id, text)
        # Extract name
        words = text.split()
        target_name = "Professor"
        for idx, w in enumerate(words):
            if w.lower() in ("prof", "prof.", "professor") and idx + 1 < len(words):
                target_name = f"Prof. {words[idx+1].strip(',.!?')}"
                break

        conversation_memory.set_active_workflow(
            sender_id=sender_id,
            workflow_type="OPPORTUNITY_WORKFLOW",
            step="AWAITING_DRAFT_ACTION",
            state_data={"target_name": target_name, "raw_text": text},
        )
        card = Card(
            header="Opportunity Detected",
            subtitle=target_name,
            confidence=0.96,
            sections=[
                CardSection(
                    title="Relationship / Leverage",
                    content=f"Captured connection with *{target_name}*.\nRecommended Next Step: Draft follow-up email.",
                    badge="🤝",
                )
            ],
            actions=[
                CardAction(id="btn_email", label="Email Draft", is_primary=True),
                CardAction(id="btn_dismiss", label="Dismiss"),
            ],
            footer="Ocean Executive Assistant",
        )
        send_notification(
            card.render_text(),
            card=card,
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, card.render_text(), module="OPPORTUNITY")
        return card.render_text()

    # Runway & Cash Flow Fast-Path
    if clean_lower in ("runway", "explain runway", "my runway", "cash runway", "runway status", "how long will my money last", "burn rate"):
        conversation_memory.add_user_message(sender_id, text)
        from app.finance_service import _query_service
        q_res = _query_service.query("explain runway")
        reply_text = q_res.get("reply_text", "🧭 *Runway Intelligence:* Cash flow calculations up to date.")
        card = Card(
            header="Cash Runway Radar",
            sections=[CardSection(title=None, content=reply_text, badge="💳")],
            actions=[
                CardAction(id="today", label="View Today", is_primary=True),
                CardAction(id="balance sheet", label="Balance Sheet"),
            ],
            footer="Finances 2.0 Double-Entry Ledger",
        )
        send_notification(
            card.render_text(),
            card=card,
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, card.render_text(), module="FINANCE")
        return card.render_text()

    # Balance Sheet & Capital Fast-Path
    if clean_lower in ("balance sheet", "capital balance", "my balance sheet", "show balance sheet", "net worth", "capital ledger", "assets vs liabilities"):
        conversation_memory.add_user_message(sender_id, text)
        from app.executive.runtime import executive_runtime
        reply_text = executive_runtime.format_balance_sheet()
        card = Card(
            header="Compounding Balance Sheet",
            sections=[CardSection(title=None, content=reply_text)],
            actions=[
                CardAction(id="runway", label="View Runway", is_primary=True),
                CardAction(id="today", label="Today Focus"),
            ],
            footer="Ocean Capital Assets",
        )
        send_notification(
            card.render_text(),
            card=card,
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, card.render_text(), module="EXECUTIVE")
        return card.render_text()

    # Finances Natural Logging Fast-Path (e.g. "finances: i have 1030 cash + 1000 on forex card...")
    if clean_lower.startswith("finances:") or clean_lower.startswith("finance:"):
        conversation_memory.add_user_message(sender_id, text)
        fin_body = text.split(":", 1)[1].strip()
        from app.workspace_service import add_entries_to_workspace_target
        append_res = await run_in_threadpool(
            add_entries_to_workspace_target,
            target_query="Finances for UMass Fall ‘26",
            items=[WorkspaceEntryItem(title=fin_body)],
            block_type="bulleted_list_item",
            notion_client=notion_client,
            sender_id=sender_id,
        )
        card = Card(
            header="Finances & Capital",
            sections=[
                CardSection(title="Logged Entry", content=f"📝 *{fin_body}*", badge="💳"),
                CardSection(title="Destination", content="📌 Notion: *Finances for UMass Fall ‘26*"),
            ],
            actions=[
                CardAction(id="runway", label="View Runway", is_primary=True),
                CardAction(id="balance sheet", label="Balance Sheet"),
            ],
            footer="Finances 2.0 Ledger & Workspace",
        )
        send_notification(
            card.render_text(),
            card=card,
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, card.render_text(), module="FINANCE")
        return card.render_text()

    if clean_lower in ("today", "todays tasks", "today's tasks", "what's due today", "what is due today", "what's on my plate", "what is on my plate", "today tasks", "attention", "today's attention"):
        conversation_memory.add_user_message(sender_id, text)
        fast_result = TaskAnalysis(intent="QUERY_TODAY")
        raw_reply = await execute_module_action("TASKS", fast_result, text, notion_client, sender_id=sender_id)
        
        mission_rec = conversation_memory.get_daily_mission(sender_id)
        sections = []
        if mission_rec:
            sections.append(CardSection(title="Daily Mission", content=f"🎯 *{mission_rec['mission_text']}*", badge="🔥"))
        sections.append(CardSection(title="Active Priorities", content=raw_reply))
        
        card = Card(
            header="Today's Attention",
            sections=sections,
            actions=[
                CardAction(id="runway", label="Runway", is_primary=True),
                CardAction(id="balance sheet", label="Balance Sheet"),
            ],
            footer="Ocean Executive Radar",
        )
        send_notification(card.render_text(), card=card, to_phone=to_phone, chat_id=chat_id, whatsapp_client=whatsapp_client, telegram_client=telegram_client)
        conversation_memory.add_assistant_message(sender_id, card.render_text(), module="TASKS")
        return card.render_text()

    if clean_lower in ("undo", "undo that", "revert", "revert that", "cancel last action", "undo last task"):
        conversation_memory.add_user_message(sender_id, text)
        fast_result = RollbackAnalysis(command="ROLLBACK_LAST")
        reply_text = await execute_module_action("ROLLBACK", fast_result, text, notion_client, sender_id=sender_id)
        if reply_text:
            send_notification(reply_text, to_phone=to_phone, chat_id=chat_id, whatsapp_client=whatsapp_client, telegram_client=telegram_client)
            conversation_memory.add_assistant_message(sender_id, reply_text, module="ROLLBACK")
        return reply_text

    # Ocean vNext Fast-Paths: Human Inquiries & Executive Reality Radar
    if clean_lower in (
        "who should i meet", "who to meet", "who should i reach out to",
        "what am i forgetting", "what is slipping", "what's slipping", "slipping",
        "what deserves attention", "what should i focus on", "lead domino", "focus",
        "what should i kill", "what to kill", "what should i drop", "prune",
        "agenda", "show agenda", "battle plan", "strategic agenda",
        "crm", "opportunities", "show opportunities", "pipeline", "show crm",
        "assets", "show assets", "asset ledger", "compounding assets",
        "decisions", "decision review", "calibration", "decision journal"
    ):
        conversation_memory.add_user_message(sender_id, text)
        fast_result = text
        reply_text = await execute_module_action("EXECUTIVE", fast_result, text, notion_client, sender_id=sender_id)
        if reply_text:
            send_notification(reply_text, to_phone=to_phone, chat_id=chat_id, whatsapp_client=whatsapp_client, telegram_client=telegram_client)
            conversation_memory.add_assistant_message(sender_id, reply_text, module="EXECUTIVE")
        return reply_text

    # 4. Context Enrichment
    conversation_memory.add_user_message(sender_id, text)
    context = conversation_memory.format_context_prompt(sender_id, max_turns=4)
    graph_ctx = graph_memory.format_graph_context_for_prompt(text)
    if graph_ctx:
        context = f"{graph_ctx}\n\n{context}" if context else graph_ctx

    # 5. Two-Stage Classification & Parsing
    module, parsed_result = await run_in_threadpool(analyze_user_text_two_stage, text, context=context)

    # Background entity extraction for knowledge & executive modules
    if module in ("MIND", "LEARNING", "LEETCODE", "DOCUMENT_APPEND", "EXECUTIVE"):
        background_tasks.add_task(graph_memory.extract_and_index_entities_from_text, text, module)

    # Asynchronous Background Pipelines
    if module == "LEARNING":
        send_notification(
            "Building your study plan...",
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, "Building your study plan...", module="LEARNING")
        learn_bg = _get_app_main_fn("execute_learning_background_pipeline", execute_learning_background_pipeline)
        background_tasks.add_task(
            learn_bg,
            parsed_result,
            to_phone=to_phone,
            chat_id=chat_id,
        )
        return None

    if module == "LEETCODE":
        send_notification(
            "Pulling your latest solution...",
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, "Pulling your latest solution...", module="LEETCODE")
        lc_bg = _get_app_main_fn("execute_leetcode_background_pipeline", execute_leetcode_background_pipeline)
        background_tasks.add_task(
            lc_bg,
            parsed_result,
            to_phone=to_phone,
            chat_id=chat_id,
        )
        return None

    if module == "DIGEST":
        send_notification(
            "Compiling your weekly velocity digest...",
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, "Compiling your weekly velocity digest...", module="DIGEST")
        digest_bg = _get_app_main_fn("execute_weekly_digest_pipeline", execute_weekly_digest_pipeline)
        background_tasks.add_task(
            digest_bg,
            to_phone=to_phone,
            chat_id=chat_id,
        )
        return None

    if module == "SEARCH":
        search_analysis = parsed_result if isinstance(parsed_result, SearchQueryAnalysis) else SearchQueryAnalysis(query=text)
        send_notification(
            "Searching your second brain...",
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        conversation_memory.add_assistant_message(sender_id, "Searching your second brain...", module="SEARCH")
        search_bg = _get_app_main_fn("execute_second_brain_search_pipeline", execute_second_brain_search_pipeline)
        background_tasks.add_task(
            search_bg,
            query=search_analysis.query,
            search_analysis=search_analysis,
            to_phone=to_phone,
            chat_id=chat_id,
        )
        return None

    # 7. Synchronous Module Actions
    try:
        reply_text = await execute_module_action(module, parsed_result, text, notion_client, sender_id=sender_id)
        if reply_text:
            send_notification(
                reply_text,
                to_phone=to_phone,
                chat_id=chat_id,
                whatsapp_client=whatsapp_client,
                telegram_client=telegram_client,
            )
            conversation_memory.add_assistant_message(sender_id, reply_text, module=module)
        return reply_text
    except Exception as exc:
        logger.error("Failed to execute module action for module=%s: %s", module, exc)
        raise


