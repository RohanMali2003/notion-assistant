"""Modular Ingress Dispatcher Middleware Pipeline for Ocean.

Pipeline Ordering:
1. Ingress / Sender Identification
2. Structured Logging & Tracing Context
3. State & Menu Interception (Instant disambiguation resolution)
4. Fast-Path Deterministic Rule Router (Bypasses LLM for deterministic requests)
5. Context Enrichment (Session memory + Knowledge graph context)
6. Intent Classification & Parsing (LLM Fallback)
7. Execution Handler & Event Bus Notification
8. Outgress Notification
"""

import logging
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from fastapi import BackgroundTasks
from starlette.concurrency import run_in_threadpool

from app.core.event_bus import event_bus
from app.core.logging import get_logger, log_request_summary, set_request_context
from app.memory import conversation_memory
from app.notifier import send_notification

logger = get_logger("ocean.pipeline")


@dataclass
class MessageContext:
    """Context container passed down the middleware pipeline."""

    text: str
    sender_id: str
    background_tasks: BackgroundTasks
    notion_client: Any
    to_phone: Optional[str] = None
    chat_id: Optional[str] = None
    whatsapp_client: Optional[Any] = None
    telegram_client: Optional[Any] = None
    module: Optional[str] = None
    parsed_result: Any = None
    reply_text: Optional[str] = None
    is_handled: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    start_time: float = field(default_factory=time.time)


class Middleware:
    """Base middleware interface."""

    async def process(self, ctx: MessageContext, next_handler: Callable[[MessageContext], Any]) -> Optional[str]:
        raise NotImplementedError


class MenuInterceptorMiddleware(Middleware):
    """Intercepts and resolves pending disambiguation menus ('1', '2', '3') from SQLite state store."""

    async def process(self, ctx: MessageContext, next_handler: Callable[[MessageContext], Any]) -> Optional[str]:
        from app.dispatcher import handle_pending_menu_reply

        pending_reply = await handle_pending_menu_reply(ctx.sender_id, ctx.text, ctx.notion_client)
        if pending_reply:
            ctx.reply_text = pending_reply
            ctx.module = "TASK_ACTION"
            ctx.is_handled = True

            send_notification(
                pending_reply,
                to_phone=ctx.to_phone,
                chat_id=ctx.chat_id,
                whatsapp_client=ctx.whatsapp_client,
                telegram_client=ctx.telegram_client,
            )
            conversation_memory.add_assistant_message(ctx.sender_id, pending_reply, module="TASK_ACTION")
            event_bus.publish(
                "menu.resolved",
                payload={"reply": pending_reply, "text": ctx.text},
                sender_id=ctx.sender_id,
            )
            return pending_reply

        return await next_handler(ctx)


class FastPathRouterMiddleware(Middleware):
    """Deterministic fast paths for high-frequency commands, bypassing LLM parsing."""

    async def process(self, ctx: MessageContext, next_handler: Callable[[MessageContext], Any]) -> Optional[str]:
        from app.dispatcher import execute_module_action
        from app.schemas import RollbackAnalysis, TaskAnalysis

        clean_lower = ctx.text.strip().lower().rstrip(".!?")

        # 1. Today's Tasks query
        if clean_lower in (
            "today",
            "todays tasks",
            "today's tasks",
            "what's due today",
            "what is due today",
            "what's on my plate",
            "what is on my plate",
            "today tasks",
            "agenda",
        ):
            conversation_memory.add_user_message(ctx.sender_id, ctx.text)
            fast_result = TaskAnalysis(intent="QUERY_TODAY")
            reply_text = await execute_module_action("TASKS", fast_result, ctx.text, ctx.notion_client, sender_id=ctx.sender_id)
            if reply_text:
                send_notification(
                    reply_text,
                    to_phone=ctx.to_phone,
                    chat_id=ctx.chat_id,
                    whatsapp_client=ctx.whatsapp_client,
                    telegram_client=ctx.telegram_client,
                )
                conversation_memory.add_assistant_message(ctx.sender_id, reply_text, module="TASKS")
            ctx.reply_text = reply_text
            ctx.module = "TASKS"
            ctx.is_handled = True
            return reply_text

        # 2. Undo / Rollback
        if clean_lower in ("undo", "undo that", "revert", "revert that", "cancel last action", "undo last task"):
            conversation_memory.add_user_message(ctx.sender_id, ctx.text)
            fast_result = RollbackAnalysis(command="ROLLBACK_LAST")
            reply_text = await execute_module_action("ROLLBACK", fast_result, ctx.text, ctx.notion_client, sender_id=ctx.sender_id)
            if reply_text:
                send_notification(
                    reply_text,
                    to_phone=ctx.to_phone,
                    chat_id=ctx.chat_id,
                    whatsapp_client=ctx.whatsapp_client,
                    telegram_client=ctx.telegram_client,
                )
                conversation_memory.add_assistant_message(ctx.sender_id, reply_text, module="ROLLBACK")
            ctx.reply_text = reply_text
            ctx.module = "ROLLBACK"
            ctx.is_handled = True
            return reply_text

        return await next_handler(ctx)
