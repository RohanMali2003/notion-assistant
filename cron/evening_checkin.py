"""Standalone script for proactive Evening Accountability Check-in.

Queries Notion for uncompleted focus tasks scheduled for today or overdue,
and dispatches an evening check-in alert to WhatsApp and Telegram.
"""

import os
import sys
from datetime import datetime, timezone
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# Add project root directory to sys.path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import requests
from app.notion_client import NotionAssistantClient


def run_evening_checkin() -> None:
    """Run proactive evening accountability check."""
    notion_api_key = os.environ.get("NOTION_API_KEY") or os.environ.get("NOTION_TOKEN")
    notion_tasks_db_id = os.environ.get("NOTION_TASKS_DB_ID") or os.environ.get("NOTION_DATABASE_ID")
    telegram_bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    telegram_chat_id = os.environ.get("TELEGRAM_CHAT_ID")

    missing_vars = []
    if not notion_api_key:
        missing_vars.append("NOTION_API_KEY")
    if not notion_tasks_db_id:
        missing_vars.append("NOTION_TASKS_DB_ID")
    if not telegram_bot_token:
        missing_vars.append("TELEGRAM_BOT_TOKEN")
    if not telegram_chat_id:
        missing_vars.append("TELEGRAM_CHAT_ID")

    if missing_vars:
        missing_str = ", ".join(missing_vars)
        raise ValueError(
            f"Missing required environment variable(s): [{missing_str}]"
        )

    notion_client = NotionAssistantClient(
        token=notion_api_key, database_id=notion_tasks_db_id
    )

    categorized = notion_client.get_categorized_reminder_candidates()
    due_today = categorized.get("due_today", [])
    overdue = categorized.get("overdue", [])

    lines = []
    lines.append("🌙 *Evening Accountability Check-in*")

    if not due_today and not overdue:
        lines.append("🎉 All tasks for today are completed! Great work keeping momentum.")
    else:
        if due_today:
            lines.append("\n📌 *Pending for Today:*")
            for task in due_today:
                title = task.get("title", "Untitled")
                lines.append(f"• {title}")

        if overdue:
            recent_overdue = [t for t in overdue if t.get("days_overdue", 0) <= 3]
            if recent_overdue:
                lines.append("\n⚠️ *Recently Overdue:*")
                for task in recent_overdue[:3]:
                    title = task.get("title", "Untitled")
                    days = task.get("days_overdue", 1)
                    lines.append(f"• {title} ({days}d overdue)")

        lines.append("\n_Ready to knock these out tonight, or should I push them to tomorrow?_")

    message = "\n".join(lines).strip()

    # Deliver to Telegram
    url = f"https://api.telegram.org/bot{telegram_bot_token}/sendMessage"
    payload = {
        "chat_id": telegram_chat_id,
        "text": message,
        "parse_mode": "Markdown",
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code != 200:
            payload.pop("parse_mode", None)
            response = requests.post(url, json=payload, timeout=10)

        if response.status_code != 200:
            print(
                f"Telegram send failed with HTTP status {response.status_code}: {response.text}",
                file=sys.stderr,
            )
            sys.exit(1)

        result = response.json()
        if not result.get("ok"):
            print(
                f"Telegram API returned non-ok response: {result}",
                file=sys.stderr,
            )
            sys.exit(1)

        print("Telegram evening check-in sent successfully.")
    except Exception as err:
        print(f"Error executing Telegram evening check-in: {err}", file=sys.stderr)
        sys.exit(1)

    # Deliver to WhatsApp if configured
    whatsapp_token = os.environ.get("WHATSAPP_TOKEN")
    whatsapp_phone_id = os.environ.get("WHATSAPP_PHONE_NUMBER_ID")
    whatsapp_recipient = os.environ.get("WHATSAPP_PHONE_NUMBER") or os.environ.get("DEFAULT_RECIPIENT_PHONE")

    if whatsapp_token and whatsapp_phone_id and whatsapp_recipient:
        try:
            from app.whatsapp_client import WhatsAppAssistantClient
            wa_client = WhatsAppAssistantClient(token=whatsapp_token, phone_number_id=whatsapp_phone_id)
            if due_today or overdue:
                has_lc = any("leetcode" in str(t.get("title", "")).lower() for t in due_today)
                btn1 = {"id": "done_leetcode", "title": "✅ Done LeetCode"} if has_lc else {"id": "done_all_today", "title": "✅ Done Today"}
                buttons = [
                    btn1,
                    {"id": "push_tomorrow", "title": "⏳ Push +1d"},
                ]
                wa_res = wa_client.send_interactive_buttons(
                    to=whatsapp_recipient,
                    body_text=message,
                    buttons=buttons,
                )
            else:
                wa_res = wa_client.send_message(to=whatsapp_recipient, text=message, use_template_fallback=True)
            print(f"WhatsApp evening check-in sent successfully (status: {wa_res.get('status', 'ok')}).")
        except Exception as wa_err:
            print(f"WhatsApp evening check-in warning: {wa_err}", file=sys.stderr)


if __name__ == "__main__":
    from pathlib import Path
    env_file = Path(".env")
    if env_file.is_file():
        try:
            from dotenv import load_dotenv
            load_dotenv(dotenv_path=env_file)
        except ImportError:
            pass
    run_evening_checkin()
