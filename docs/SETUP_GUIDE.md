# Ocean v0 Setup & Deployment Guide

## 1. Environment Configuration (`.env`)

```ini
# Meta / WhatsApp Cloud API
WHATSAPP_TOKEN=your_meta_system_user_token
WHATSAPP_PHONE_NUMBER_ID=your_whatsapp_phone_number_id
WHATSAPP_VERIFY_TOKEN=your_custom_verify_token_here

# Telegram Bot API (Optional)
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_WEBHOOK_SECRET=your_telegram_secret

# AI & Notion
GEMINI_API_KEY=your_gemini_api_key
NOTION_TOKEN=secret_your_notion_integration_token
NOTION_DATABASE_ID=your_notion_tasks_database_id
```

---

## 2. Running Locally

```powershell
uvicorn app.main:app --reload --port 8000
```

To test locally with REST:
```powershell
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d "{\"message\": \"What tasks do I have due today?\", \"sender_id\": \"user_1\"}"
```

---

## 3. WhatsApp Integration via Render

1. Deploy the repo to Render (runs `Procfile`: `web: uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}`).
2. In Meta Developer Dashboard $\to$ WhatsApp $\to$ Configuration:
   - **Callback URL**: `https://<your-render-url>/webhook`
   - **Verify Token**: Matching `WHATSAPP_VERIFY_TOKEN`
3. Subscribe to the `messages` webhook field.
