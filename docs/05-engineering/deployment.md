# Engineering: Deployment & Infrastructure

How Ocean is deployed as a 24/7 high-availability service with zero monthly infrastructure cost.

---

## 1. Hosting Architecture

Ocean runs as a containerized web service on **Render** with scheduled cron maintenance executing via **GitHub Actions**.

```mermaid
graph TD
    subgraph CloudHosts["Cloud Infrastructure"]
        Render["Render Web Service (24/7 FastAPI Server)"]
        GHA["GitHub Actions (Scheduled Cron Workflows)"]
    end

    subgraph ExternalGateways["Messaging & AI Services"]
        Meta["Meta WhatsApp Cloud API"]
        TG["Telegram Bot API"]
        Gemini["Google AI Studio (Gemini 2.5 Flash)"]
        Notion["Notion API"]
    end

    Meta & TG -->|HTTPS Webhook| Render
    GHA -->|Trigger Cron Scripts| Render
    Render --> Gemini & Notion
```

---

## 2. Process Configuration (`Procfile`)

The application process is defined in `Procfile` for platform-agnostic deployment:

```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1
```

*Note: Workers are pinned to 1 to ensure that local SQLite in-process locks (`threading.RLock`) and memory caches remain strictly unified in a single process.*

---

## 3. Environment Variables Configuration

Create a `.env` file with production credentials:

```env
# --- Notion API ---
NOTION_TOKEN=secret_your_notion_integration_token
NOTION_DATABASE_ID=your_tasks_database_id
NOTION_TASKS_DB_ID=your_tasks_database_id
NOTION_SUBJECTS_DB_ID=your_subjects_database_id
NOTION_RESOURCES_DB_ID=your_resources_database_id
NOTION_TRANSACTIONS_DB_ID=your_transactions_database_id
NOTION_LEETCODE_LOG_DB_ID=your_leetcode_database_id

# --- Google Gemini ---
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

# --- Meta WhatsApp Cloud API ---
WHATSAPP_TOKEN=your_meta_system_user_token
WHATSAPP_PHONE_NUMBER_ID=your_whatsapp_phone_number_id
WHATSAPP_VERIFY_TOKEN=your_custom_webhook_verify_token

# --- Telegram Bot API ---
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id

# --- App Settings ---
APP_ENV=production
PORT=8000
MOTION_DATA_DIR=data/motion
FINANCE_DATA_DIR=data
```

---

## 4. Zero-Cost Infrastructure Breakdown

| Component | Provider | Tier | Monthly Cost |
| :--- | :--- | :--- | :--- |
| **Messaging (WhatsApp)** | Meta Cloud API | Free tier (1,000 conversations/mo + utility template fallback) | $0.00 |
| **Messaging (Telegram)** | Telegram Bot API | Unlimited free tier | $0.00 |
| **Compute / API Server** | Render Web Service | Free instance tier | $0.00 |
| **Intelligence** | Google AI Studio | Free Gemini 2.5 Flash tier | $0.00 |
| **Second Brain View Layer**| Notion API | Free personal integration tier | $0.00 |
| **Persistent Storage** | Local SQLite & JSON | Embedded on-disk databases | $0.00 |
| **Automated Cron Jobs** | GitHub Actions | 2,000 free workflow minutes/mo | $0.00 |
| **Total** | | | **$0.00 / month** |
