"""Ocean Message Dispatcher.

Orchestrates incoming messages across channels (WhatsApp, Telegram, API),
routes conversation through the Ocean ConversationEngine, and delivers responses.
"""

import logging
from typing import Any, Optional
from fastapi import BackgroundTasks

from app.engine.conversation_engine import conversation_engine
from app.notion_client import NotionAssistantClient
from app.notifier import send_notification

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
