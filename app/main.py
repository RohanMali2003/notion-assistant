"""FastAPI Application Entrypoint for Ocean v0 Assistant.

Handles webhook verification and ingress dispatching for WhatsApp, Telegram,
REST /chat, and health diagnostics.
"""

import logging
import os
from typing import Any, Dict, Optional, Tuple

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from app.config import settings
from app.core.event_bus import event_bus
from app.dispatcher import process_incoming_text_message
from app.engine.conversation_engine import conversation_engine
from app.notion_client import NotionAssistantClient
from app.telegram_client import TelegramAssistantClient
from app.whatsapp_client import WhatsAppAssistantClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ocean.main")

app = FastAPI(
    title="Ocean Assistant API",
    description="Ocean v0 Conversational Second Brain Assistant.",
    version="0.1.0",
)


# ==========================================
# --- Request / Response Models ---
# ==========================================

class WebhookResponse(BaseModel):
    status: str = "ok"


class ChatRequest(BaseModel):
    message: str
    sender_id: str = "default_user"


class ChatResponse(BaseModel):
    reply: str
    sender_id: str


# ==========================================
# --- Health & Observability Routes ---
# ==========================================

@app.get("/health", response_model=WebhookResponse)
def health_check():
    """Health check endpoint for uptime monitors and container probes."""
    return WebhookResponse(status="ok")


@app.get("/ocean/debug")
def ocean_debug_status():
    """Lightweight observability and diagnostic endpoint."""
    from datetime import datetime, timezone

    events = event_bus.get_recent_events(limit=15)
    recent_events_summary = [
        {
            "event_id": e.event_id,
            "event_type": e.event_type,
            "correlation_id": e.correlation_id,
            "timestamp": e.timestamp,
            "sender_id": e.sender_id,
            "payload_preview": str(e.payload)[:100],
        }
        for e in events
    ]

    ocean_db_exists = os.path.exists("data/ocean.db")
    from app.core.replay import replay_store
    recent_replays = replay_store.get_recent_replays(limit=5)

    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "databases": {
            "ocean_db": {
                "exists": ocean_db_exists,
                "size_bytes": os.path.getsize("data/ocean.db") if ocean_db_exists else 0,
            },
        },
        "metrics": replay_store.get_metrics_summary(),
        "recent_replays_count": len(recent_replays),
        "recent_replays": [
            {
                "turn_id": r.turn_id,
                "timestamp": r.timestamp,
                "user_message": r.user_message,
                "final_response": r.final_response[:120],
                "tools_used": [t.tool_name for t in r.tool_calls],
                "developer_traces": r.developer_traces,
                "duration_ms": r.duration_ms,
                "status": r.status,
            }
            for r in recent_replays
        ],
        "recent_events_count": len(events),
        "recent_events": recent_events_summary,
    }


@app.get("/ocean/replay/{turn_id}")
def get_turn_replay_endpoint(turn_id: str):
    """Chrome DevTools-style turn inspection endpoint."""
    from app.core.replay import replay_store
    replay = replay_store.get_replay(turn_id)
    if not replay:
        raise HTTPException(status_code=404, detail=f"Turn replay '{turn_id}' not found")
    return replay.model_dump()


@app.get("/ocean/metrics")
def get_metrics_endpoint():
    """Concrete operational conversation & tool metrics."""
    from app.core.replay import replay_store
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "metrics": replay_store.get_metrics_summary(),
    }



# ==========================================
# --- Direct REST Chat API ---
# ==========================================

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest):
    """Direct conversational endpoint for Ocean v0 ConversationEngine."""
    notion_client = NotionAssistantClient()
    reply = await conversation_engine.process_message(
        sender_id=payload.sender_id,
        text=payload.message,
        notion_client=notion_client,
    )
    return ChatResponse(reply=reply, sender_id=payload.sender_id)


# ==========================================
# --- WhatsApp Webhook Routes ---
# ==========================================

@app.get("/webhook")
def whatsapp_webhook_handshake(
    hub_mode: Optional[str] = Query(None, alias="hub.mode"),
    hub_verify_token: Optional[str] = Query(None, alias="hub.verify_token"),
    hub_challenge: Optional[str] = Query(None, alias="hub.challenge"),
):
    """WhatsApp Cloud API webhook verification handshake."""
    expected_verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN") or getattr(settings, "WHATSAPP_VERIFY_TOKEN", "")
    if hub_mode == "subscribe" and hub_verify_token and hub_verify_token == expected_verify_token:
        logger.info("WhatsApp webhook handshake verified successfully.")
        return PlainTextResponse(content=hub_challenge or "", status_code=200)

    logger.warning("WhatsApp webhook handshake verification failed.")
    raise HTTPException(status_code=403, detail="Verification token mismatch")


def _extract_whatsapp_event(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Extract sender, message type, and content from WhatsApp Cloud API webhook payload."""
    try:
        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                for msg in change.get("value", {}).get("messages", []):
                    sender = str(msg.get("from")) if msg.get("from") else None
                    msg_type = msg.get("type", "text")

                    if msg_type == "text" or "text" in msg:
                        text = msg.get("text", {}).get("body", "") if isinstance(msg.get("text"), dict) else str(msg.get("text", ""))
                        return {"sender": sender, "type": "text", "text": text}

                    if msg_type in ("audio", "voice"):
                        audio_obj = msg.get(msg_type, {})
                        media_id = audio_obj.get("id")
                        mime_type = audio_obj.get("mime_type", "audio/ogg")
                        return {
                            "sender": sender,
                            "type": "audio",
                            "media_id": media_id,
                            "mime_type": mime_type,
                            "text": None,
                        }

                    if msg_type == "interactive":
                        interactive = msg.get("interactive", {})
                        i_type = interactive.get("type")
                        if i_type == "button_reply":
                            reply = interactive.get("button_reply", {})
                            return {
                                "sender": sender,
                                "type": "button_reply",
                                "text": reply.get("id") or reply.get("title", ""),
                            }
                        elif i_type == "list_reply":
                            reply = interactive.get("list_reply", {})
                            return {
                                "sender": sender,
                                "type": "list_reply",
                                "text": reply.get("id") or reply.get("title", ""),
                            }
    except Exception as exc:
        logger.debug("Error extracting WhatsApp event: %s", exc)
    return {"sender": None, "type": None, "text": None}


@app.post("/webhook")
async def whatsapp_webhook(
    background_tasks: BackgroundTasks,
    request: Request = None,
):
    """WhatsApp Cloud API incoming message webhook."""
    payload: Dict[str, Any] = {}
    if request is not None:
        try:
            payload = await request.json()
        except Exception:
            payload = {}

    event = _extract_whatsapp_event(payload)
    sender_phone = event.get("sender")
    text = event.get("text")
    event_type = event.get("type")

    if not sender_phone:
        logger.info("WhatsApp webhook received empty sender.")
        return PlainTextResponse(content="EVENT_RECEIVED", status_code=200)

    whatsapp_client = WhatsAppAssistantClient()
    notion_client = NotionAssistantClient()

    # Handle Audio / Voice Note Ingestion
    if event_type == "audio":
        media_id = event.get("media_id")
        mime_type = event.get("mime_type", "audio/ogg")
        if media_id:
            try:
                audio_bytes, mime = await run_in_threadpool(
                    whatsapp_client.download_media_bytes, media_id=media_id
                )
                from app.ai import transcribe_audio_bytes
                transcript = await run_in_threadpool(
                    transcribe_audio_bytes, audio_bytes=audio_bytes, mime_type=mime
                )
                if transcript and transcript.strip():
                    text = f"🎙️ [Voice Memo] {transcript.strip()}"
                    logger.info("Transcribed WhatsApp voice note for %s: %s", sender_phone, transcript[:80])
                else:
                    await run_in_threadpool(
                        whatsapp_client.send_message,
                        to=sender_phone,
                        text="🎙️ _Couldn't hear that clearly. Could you resend or type it out?_",
                    )
                    return PlainTextResponse(content="EVENT_RECEIVED", status_code=200)
            except Exception as exc:
                logger.error("Failed to process WhatsApp audio memo: %s", exc)
                return PlainTextResponse(content="EVENT_RECEIVED", status_code=200)

    if not text:
        logger.info("WhatsApp webhook received non-text event.")
        return PlainTextResponse(content="EVENT_RECEIVED", status_code=200)

    try:
        await process_incoming_text_message(
            text=text,
            sender_id=sender_phone,
            background_tasks=background_tasks,
            notion_client=notion_client,
            to_phone=sender_phone,
            whatsapp_client=whatsapp_client,
        )
    except Exception as exc:
        logger.error("Failed to process WhatsApp message: %s", exc)

    return PlainTextResponse(content="EVENT_RECEIVED", status_code=200)


# ==========================================
# --- Telegram Webhook Routes ---
# ==========================================

@app.post("/webhook/telegram", response_model=WebhookResponse)
async def telegram_webhook(
    update: Dict[str, Any],
    background_tasks: BackgroundTasks,
    x_telegram_bot_api_secret_token: Optional[str] = Header(None),
):
    """Telegram Bot API incoming message webhook."""
    secret = os.getenv("TELEGRAM_WEBHOOK_SECRET")
    if secret and x_telegram_bot_api_secret_token != secret:
        raise HTTPException(status_code=403, detail="Invalid Telegram secret token")

    message = update.get("message") or update.get("edited_message") or {}
    text = message.get("text", "")
    chat = message.get("chat", {})
    chat_id = str(chat.get("id", "")) if chat.get("id") else None

    if not text or not chat_id:
        return WebhookResponse(status="ok")

    telegram_client = TelegramAssistantClient()
    notion_client = NotionAssistantClient()

    try:
        await process_incoming_text_message(
            text=text,
            sender_id=chat_id,
            background_tasks=background_tasks,
            notion_client=notion_client,
            chat_id=chat_id,
            telegram_client=telegram_client,
        )
    except Exception as exc:
        logger.error("Failed to process Telegram message: %s", exc)

    return WebhookResponse(status="ok")
