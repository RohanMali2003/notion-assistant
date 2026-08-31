"""Standalone script to check Notion reminders and send Telegram alerts.

Reads environment variables directly, queries Notion for reminder candidates,
and dispatches Telegram alerts via direct HTTP POST requests without FastAPI dependencies.
"""

import os
import sys
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# Add project root directory to sys.path if running directly as python cron/check_reminders.py
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import requests
from app.notion_client import NotionAssistantClient


def check_reminders() -> None:
    """Fetch reminder candidates, dispatch scheduled alerts, and send summary notification."""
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

    # 1. Dispatch any due SQLite scheduled reminders
    try:
        from app.notifier import dispatch_due_scheduled_reminders
        dispatched_count = dispatch_due_scheduled_reminders()
        if dispatched_count > 0:
            print(f"Dispatched {dispatched_count} due scheduled reminder(s).")
    except Exception as sched_err:
        print(f"Scheduled reminders dispatch warning: {sched_err}", file=sys.stderr)

    # 2. Fetch Notion Reminders
    notion_client = NotionAssistantClient(
        token=notion_api_key, database_id=notion_tasks_db_id
    )

    overdue_tasks = []
    due_today_tasks = []
    due_soon_tasks = []
    high_priority_no_due = []

    categorized = None
    if hasattr(notion_client, "get_categorized_reminder_candidates"):
        res = notion_client.get_categorized_reminder_candidates()
        if isinstance(res, dict):
            categorized = res

    if categorized is not None:
        overdue_tasks = categorized.get("overdue", [])
        due_today_tasks = categorized.get("due_today", [])
        due_soon_tasks = categorized.get("due_soon", [])
        high_priority_no_due = categorized.get("high_priority_no_due", [])
    else:
        res = notion_client.get_reminder_candidates()
        if isinstance(res, (tuple, list)) and len(res) >= 2:
            due_soon_tasks, high_priority_no_due = res[0], res[1]
        else:
            due_soon_tasks, high_priority_no_due = [], []

    has_active_tasks = bool(overdue_tasks or due_today_tasks or due_soon_tasks or high_priority_no_due)
    if not has_active_tasks:
        print("No reminders due soon or high priority without due date.")
        sys.exit(0)

    lines = []

    # Due Today & Due Soon
    lines.append("📋 *Due soon*")
    if due_today_tasks or due_soon_tasks:
        for task in due_today_tasks:
            title = task.get("title", "Untitled")
            due_date = task.get("due_date")
            lines.append(f"• {title} (Due: Today)")
        for task in due_soon_tasks:
            title = task.get("title", "Untitled")
            due_date = task.get("due_date")
            if due_date:
                lines.append(f"• {title} (Due: {due_date})")
            else:
                lines.append(f"• {title}")
    else:
        lines.append("None")

    lines.append("")

    # Overdue / Procrastination Alert
    if overdue_tasks:
        lines.append("⚠️ *Overdue / Procrastination Alert*")
        for task in overdue_tasks:
            title = task.get("title", "Untitled")
            due_date = task.get("due_date", "Unknown")
            days = task.get("days_overdue", "")
            days_str = f"Overdue by {days}d - " if days else ""
            lines.append(f"• {title} ({days_str}Due: {due_date})")
        lines.append("")

    # High Priority Backlog
    lines.append("🔥 *High priority, no due date*")
    if high_priority_no_due:
        for task in high_priority_no_due:
            title = task.get("title", "Untitled")
            lines.append(f"• {title}")
    else:
        lines.append("None")

    message = "\n".join(lines).strip()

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

        print("Telegram notification sent successfully.")
    except Exception as err:
        print(f"Error executing Telegram request: {err}", file=sys.stderr)
        sys.exit(1)

    # Optional WhatsApp Proactive Notification
    whatsapp_token = os.environ.get("WHATSAPP_TOKEN")
    whatsapp_phone_id = os.environ.get("WHATSAPP_PHONE_NUMBER_ID")
    whatsapp_recipient = os.environ.get("WHATSAPP_PHONE_NUMBER") or os.environ.get("DEFAULT_RECIPIENT_PHONE")

    if whatsapp_token and whatsapp_phone_id and whatsapp_recipient:
        try:
            from app.whatsapp_client import WhatsAppAssistantClient
            wa_client = WhatsAppAssistantClient(token=whatsapp_token, phone_number_id=whatsapp_phone_id)
            wa_res = wa_client.send_message(to=whatsapp_recipient, text=message, use_template_fallback=True)
            print(f"WhatsApp notification sent successfully (status: {wa_res.get('status', 'ok')}).")
        except Exception as wa_err:
            print(f"WhatsApp notification warning: {wa_err}", file=sys.stderr)


if __name__ == "__main__":
    from pathlib import Path
    env_file = Path(".env")
    if env_file.is_file():
        try:
            from dotenv import load_dotenv
            load_dotenv(dotenv_path=env_file)
        except ImportError:
            pass
    check_reminders()

