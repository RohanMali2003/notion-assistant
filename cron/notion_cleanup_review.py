"""Standalone Cron Script for Notion Workspace Cleanup & Backlog Review.

Audits Notion for overdue tasks, rotting backlog items, and untagged entries,
then delivers an actionable cleanup triage prompt to WhatsApp and Telegram.
"""

import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# Add project root directory to sys.path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import requests
from app.notion_client import NotionAssistantClient
from app.whatsapp_client import WhatsAppAssistantClient


def build_cleanup_review_message(notion_client: NotionAssistantClient) -> Dict[str, Any]:
    """Audit workspace and compile clean review message."""
    categorized = notion_client.get_categorized_reminder_candidates()
    overdue = categorized.get("overdue", [])
    high_priority_no_due = categorized.get("high_priority_no_due", [])
    due_today = categorized.get("due_today", [])
    due_soon = categorized.get("due_soon", [])

    lines = [
        "🧹 *Notion Workspace Cleanup & Triage*",
        "Time for a quick workspace sweep to keep your system high-signal!\n",
    ]

    # 1. Overdue / Stale tasks
    if overdue:
        lines.append(f"⚠️ *Decaying / Overdue Tasks ({len(overdue)}):*")
        for task in overdue[:6]:
            title = task.get("title", "Untitled")
            days = task.get("days_overdue", 1)
            lines.append(f"• {title} `({days}d overdue)`")
        if len(overdue) > 6:
            lines.append(f"  _...and {len(overdue) - 6} more overdue items_")
        lines.append("")
    else:
        lines.append("✨ *Zero overdue tasks!* Workspace is fully on schedule.\n")

    # 2. High priority backlog (no due date)
    if high_priority_no_due:
        lines.append(f"🔥 *High-Priority Backlog ({len(high_priority_no_due)}):*")
        for task in high_priority_no_due[:4]:
            title = task.get("title", "Untitled")
            lines.append(f"• {title}")
        lines.append("")

    lines.append("🎯 *Quick Triage Options:*")
    lines.append("• Reply `push overdue +7d` to defer decaying tasks")
    lines.append("• Reply `done <task_name>` to mark items complete")
    lines.append("• Reply `archive overdue` to clean out stale tasks")

    message_text = "\n".join(lines).strip()
    return {
        "text": message_text,
        "overdue_count": len(overdue),
        "backlog_count": len(high_priority_no_due),
    }


def run_notion_cleanup_review() -> None:
    """Execute Notion cleanup review delivery to Telegram and WhatsApp."""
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
        raise ValueError(f"Missing required environment variable(s): [{missing_str}]")

    notion_client = NotionAssistantClient(token=notion_api_key, database_id=notion_tasks_db_id)
    review_data = build_cleanup_review_message(notion_client)
    message = review_data["text"]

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
            print(f"Telegram send failed with HTTP {response.status_code}: {response.text}", file=sys.stderr)
            sys.exit(1)

        result = response.json()
        if not result.get("ok"):
            print(f"Telegram API returned non-ok response: {result}", file=sys.stderr)
            sys.exit(1)

        print("Telegram Notion cleanup review sent successfully.")
    except Exception as err:
        print(f"Error executing Telegram cleanup review: {err}", file=sys.stderr)
        sys.exit(1)

    # Deliver to WhatsApp if configured
    whatsapp_token = os.environ.get("WHATSAPP_TOKEN")
    whatsapp_phone_id = os.environ.get("WHATSAPP_PHONE_NUMBER_ID")
    whatsapp_recipient = os.environ.get("WHATSAPP_PHONE_NUMBER") or os.environ.get("DEFAULT_RECIPIENT_PHONE")

    if whatsapp_token and whatsapp_phone_id and whatsapp_recipient:
        try:
            wa_client = WhatsAppAssistantClient(token=whatsapp_token, phone_number_id=whatsapp_phone_id)
            buttons = [
                {"id": "push_overdue_week", "title": "⏳ Push Overdue +7d"},
                {"id": "view_notion_tasks", "title": "📋 Open Notion"},
            ]
            wa_res = wa_client.send_interactive_buttons(
                to=whatsapp_recipient,
                body_text=message,
                buttons=buttons,
            )
            print(f"WhatsApp cleanup review sent successfully (status: {wa_res.get('status', 'ok')}).")
        except Exception as wa_err:
            print(f"WhatsApp cleanup review warning: {wa_err}", file=sys.stderr)


if __name__ == "__main__":
    from pathlib import Path
    env_file = Path(".env")
    if env_file.is_file():
        try:
            from dotenv import load_dotenv
            load_dotenv(dotenv_path=env_file)
        except ImportError:
            pass
    run_notion_cleanup_review()
