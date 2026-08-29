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
)
from app.search_service import execute_second_brain_search_pipeline
from app.url_digest_service import (
    execute_url_digest_background_pipeline,
    extract_urls,
    is_url_dominant_message,
)
from app.weekly_digest_service import execute_weekly_digest_pipeline

logger = logging.getLogger("notion-assistant.dispatcher")


async def handle_pending_menu_reply(
    sender_id: str,
    text: str,
    notion_client: NotionAssistantClient,
) -> Optional[str]:
    """Check if user text resolves a pending interactive disambiguation menu."""
    pending_menu = conversation_memory.get_pending_menu(sender_id)
    if not pending_menu:
        return None

    clean = text.strip().lower()
    idx = None
    if clean in ("1", "1st", "first", "option 1", "choice 1", "#1"):
        idx = 0
    elif clean in ("2", "2nd", "second", "option 2", "choice 2", "#2"):
        idx = 1
    elif clean in ("3", "3rd", "third", "option 3", "choice 3", "#3"):
        idx = 2

    candidates = pending_menu.get("candidates", [])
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
    if clean_lower in ("today", "todays tasks", "today's tasks", "what's due today", "what is due today", "what's on my plate", "what is on my plate", "today tasks"):
        conversation_memory.add_user_message(sender_id, text)
        fast_result = TaskAnalysis(intent="QUERY_TODAY")
        reply_text = await execute_module_action("TASKS", fast_result, text, notion_client, sender_id=sender_id)
        if reply_text:
            send_notification(reply_text, to_phone=to_phone, chat_id=chat_id, whatsapp_client=whatsapp_client, telegram_client=telegram_client)
            conversation_memory.add_assistant_message(sender_id, reply_text, module="TASKS")
        return reply_text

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
        "balance sheet", "capital balance", "my balance sheet", "show balance sheet",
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

    # 6. Asynchronous Background Pipelines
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

