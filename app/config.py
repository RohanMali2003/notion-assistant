import os
from pathlib import Path

# Use python-dotenv for local dev only if .env file exists
env_file = Path(".env")
if env_file.is_file():
    try:
        from dotenv import load_dotenv
        load_dotenv(dotenv_path=env_file)
    except ImportError:
        pass

# Populate aliases if standard keys are not explicitly set
if not os.getenv("NOTION_TOKEN") and os.getenv("NOTION_API_KEY"):
    os.environ["NOTION_TOKEN"] = os.environ["NOTION_API_KEY"]

if not os.getenv("NOTION_DATABASE_ID") and os.getenv("NOTION_TASKS_DB_ID"):
    os.environ["NOTION_DATABASE_ID"] = os.environ["NOTION_TASKS_DB_ID"]

if not os.getenv("WHATSAPP_TOKEN") and os.getenv("WHATSAPP_ACCESS_TOKEN"):
    os.environ["WHATSAPP_TOKEN"] = os.environ["WHATSAPP_ACCESS_TOKEN"]

if not os.getenv("WHATSAPP_PHONE_NUMBER_ID") and os.getenv("WHATSAPP_PHONE_ID"):
    os.environ["WHATSAPP_PHONE_NUMBER_ID"] = os.environ["WHATSAPP_PHONE_ID"]

REQUIRED_ENV_VARS = [
    "NOTION_TOKEN",
    "NOTION_DATABASE_ID",
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_CHAT_ID",
]

# Check for missing required environment variables at startup
missing_vars = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]

if missing_vars:
    missing_str = ", ".join(missing_vars)
    raise RuntimeError(
        f"Missing required environment variable(s): [{missing_str}]. "
        "Please specify these variables in your environment or local .env file."
    )


class Settings:
    """Application settings loaded from environment variables."""

    NOTION_TOKEN: str = os.environ["NOTION_TOKEN"]
    NOTION_DATABASE_ID: str = os.environ["NOTION_DATABASE_ID"]
    TELEGRAM_BOT_TOKEN: str = os.environ["TELEGRAM_BOT_TOKEN"]
    TELEGRAM_CHAT_ID: str = os.environ["TELEGRAM_CHAT_ID"]
    NOTION_TASKS_DB_ID: str = os.getenv("NOTION_TASKS_DB_ID", os.environ.get("NOTION_DATABASE_ID", ""))
    NOTION_SUBSTACK_ID: str = os.getenv("NOTION_SUBSTACK_ID", "")
    NOTION_RAMBLINGS_ID: str = os.getenv("NOTION_RAMBLINGS_ID", "")
    NOTION_DAILY_LOGS_ID: str = os.getenv("NOTION_DAILY_LOGS_ID", "")
    NOTION_SUBJECTS_DB_ID: str = os.getenv("NOTION_SUBJECTS_DB_ID", "")
    NOTION_RESOURCES_DB_ID: str = os.getenv("NOTION_RESOURCES_DB_ID", "")
    NOTION_LEETCODE_LOG_DB_ID: str = os.getenv("NOTION_LEETCODE_LOG_DB_ID", os.getenv("NOTION_LEETCODE_DB_ID", ""))
    GITHUB_PAT: str = os.getenv("GITHUB_PAT", "")
    GITHUB_LEETHUB_REPO: str = os.getenv("GITHUB_LEETHUB_REPO", "")
    APP_ENV: str = os.getenv("APP_ENV", "production")
    PORT: int = int(os.getenv("PORT", "8000"))
    WEBHOOK_SECRET: str = os.getenv("WEBHOOK_SECRET", "")
    TELEGRAM_WEBHOOK_SECRET: str = os.getenv("TELEGRAM_WEBHOOK_SECRET", os.getenv("WEBHOOK_SECRET", ""))
    WHATSAPP_VERIFY_TOKEN: str = os.getenv("WHATSAPP_VERIFY_TOKEN", "")
    WHATSAPP_TOKEN: str = os.getenv("WHATSAPP_TOKEN", "")
    WHATSAPP_PHONE_NUMBER_ID: str = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
    WHATSAPP_API_URL: str = os.getenv("WHATSAPP_API_URL", "https://graph.facebook.com/v20.0")
    MOTION_DATA_DIR: str = os.getenv("MOTION_DATA_DIR", "data/motion")
    NOTION_FINANCES_HUB_ID: str = os.getenv("NOTION_FINANCES_HUB_ID", "")
    NOTION_TRANSACTIONS_DB_ID: str = os.getenv("NOTION_TRANSACTIONS_DB_ID", "")
    NOTION_ACCOUNTS_DB_ID: str = os.getenv("NOTION_ACCOUNTS_DB_ID", "")
    NOTION_SUBSCRIPTIONS_DB_ID: str = os.getenv("NOTION_SUBSCRIPTIONS_DB_ID", "")
    NOTION_REMITTANCES_DB_ID: str = os.getenv("NOTION_REMITTANCES_DB_ID", "")
    DEFAULT_USD_INR_FX_RATE: float = float(os.getenv("DEFAULT_USD_INR_FX_RATE", "87.0"))


settings = Settings()


