"""Ocean Message Dispatcher.

Orchestrates incoming messages across channels (WhatsApp, Telegram, API),
routes conversation through the Ocean ConversationEngine, and delivers responses.
"""

import logging
from typing import Any, Optional
from fastapi import BackgroundTasks

from app.core.web_reader import extract_urls, is_url_dominant_message
from app.engine.conversation_engine import conversation_engine
from app.notion_client import NotionAssistantClient
from app.notifier import send_notification
from app.url_digest_service import execute_url_digest_pipeline

logger = logging.getLogger("ocean.dispatcher")


async def process_incoming_text_message(
    text: str,
    sender_id: str,
    background_tasks: Optional[BackgroundTasks] = None,
    notion_client: Optional[NotionAssistantClient] = None,
    to_phone: Optional[str] = None,
    chat_id: Optional[str] = None,
    whatsapp_client: Optional[Any] = None,
    telegram_client: Optional[Any] = None,
) -> Optional[str]:
    """Unified text message processing pipeline across WhatsApp, Telegram, and REST.

    Routes conversation directly through Ocean v0 ConversationEngine.
    """
    # 1. Fast-Path: @help and Capabilities Guide
    clean_lower = text.strip().lower()
    if clean_lower in ("@help", "help", "/help", "help me", "what can you do?", "what can you do", "capabilities", "guide"):
        from app.help_service import get_help_guide
        help_text = get_help_guide(for_whatsapp=bool(to_phone))
        send_notification(
            help_text,
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        return help_text

    # 2. Fast-Path: 1-Tap URL Ingestion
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
            if background_tasks:
                background_tasks.add_task(
                    execute_url_digest_pipeline,
                    url=primary_url,
                    user_comment=text,
                    to_phone=to_phone,
                    chat_id=chat_id,
                    notion_client=notion_client,
                    whatsapp_client=whatsapp_client,
                    telegram_client=telegram_client,
                )
            else:
                execute_url_digest_pipeline(
                    url=primary_url,
                    user_comment=text,
                    to_phone=to_phone,
                    chat_id=chat_id,
                    notion_client=notion_client,
                    whatsapp_client=whatsapp_client,
                    telegram_client=telegram_client,
                )
            return None

    # 2. Main Conversational Engine (Gemini + Memory + Atomic Tools)
    try:
        reply_text = await conversation_engine.process_message(
            sender_id=sender_id,
            text=text,
            notion_client=notion_client,
        )

        if reply_text:
            send_notification(
                reply_text,
                to_phone=to_phone,
                chat_id=chat_id,
                whatsapp_client=whatsapp_client,
                telegram_client=telegram_client,
            )

        return reply_text

    except Exception as exc:
        logger.error("Error in process_incoming_text_message: %s", exc)
        err_msg = "Sorry, I had trouble processing that request. Please try again."
        send_notification(
            err_msg,
            to_phone=to_phone,
            chat_id=chat_id,
            whatsapp_client=whatsapp_client,
            telegram_client=telegram_client,
        )
        return err_msg
