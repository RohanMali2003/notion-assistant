# Ocean — Conversational Second Brain & Assistant

Ocean is a personal assistant and second-brain intelligence that operates as a direct conversational chatbot powered by **Google Gemini**, persistent multi-turn history, and atomic tools that interact with your **Notion** workspace, task databases, and finances.

---

## 🌊 Core Philosophy (Ocean v0)

1. **Talks Naturally**: No rigid router personas or cognitive modes. Ocean converses directly, insightfully, and empathetically using Gemini.
2. **Calls Tools on Demand**: Only calls tools when you need to act on or search your personal workspace.
3. **Conversational Memory**: Persistent history stored in SQLite (`data/ocean.db`) for multi-turn context retention and natural follow-up corrections.
4. **Decoupled Plumbing**: Robust repository layer and domain event bus (`TASK_CREATED`, `TASK_COMPLETED`, `WORKSPACE_ENTRY_APPENDED`, `FINANCIAL_ENTRY_LOGGED`).

---

## 🛠️ The Atomic Tools (Verbs)

| Tool | Description |
| :--- | :--- |
| `search_workspace(query)` | Search Notion pages, databases, and second-brain notes |
| `read_page(page_id_or_title)` | Read full block contents of documents for grounded synthesis |
| `list_tasks(status, due_date)` | Query Notion tasks (e.g. today's tasks, pending tasks) |
| `create_task(title, priority, due_date, tags)` | Create a new task in Notion |
| `complete_task(task_id_or_title)` | Mark a task as completed |
| `update_task(task_id_or_title, status, priority, due_date)` | Update task status, priority, or due date |
| `create_note(title, content, target_document)` | Append notes or logs to Notion pages |
| `ingest_url(url, user_comment)` | Scrape external web pages/ArXiv papers and store takeaways |
| `review_leetcode(problem_title, code)` | Review algorithmic patterns, Big-O, and sync to LeetCode Log |
| `create_study_plan(topic, duration_weeks)` | Generate a structured multi-week syllabus & milestones in Notion |
| `undo_last_action()` | Rollback or revert the most recent task creation, update, or mutation |
| `log_expense(amount, description, category, currency)` | Record transactions in the ledger |
| `query_finances(query_type)` | Calculate cash runway and balance metrics |

---


## 🚀 Quickstart

### 1. Configure Environment Variables
Copy `.env.example` to `.env` and configure your API tokens:

```ini
# Meta / WhatsApp Cloud API
WHATSAPP_TOKEN=your_whatsapp_bearer_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
WHATSAPP_VERIFY_TOKEN=your_verify_token

# Gemini AI
GEMINI_API_KEY=your_gemini_api_key

# Notion API
NOTION_TOKEN=secret_your_notion_token
NOTION_DATABASE_ID=your_tasks_database_id
```

### 2. Install Dependencies & Run
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. Direct Chat API
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What tasks do I have due today?", "sender_id": "user_1"}'
```

---

## 📱 Channels Supported

- **WhatsApp**: Webhook ingress via `/webhook` (Meta Cloud API).
- **Telegram**: Webhook ingress via `/webhook/telegram`.
- **REST API**: Direct `POST /chat` and `GET /health`.

---

## ⏰ Automated Cron Jobs

The `cron/` directory provides standalone automated background scripts for alerts and maintenance:

- `python cron/check_reminders.py`: Checks tasks due soon or high priority without due date, sending alerts via WhatsApp / Telegram.
- `python cron/weekly_digest.py`: Runs the Sunday Velocity Digest evaluating weekly progress and publishing a Notion review page.
- `python cron/find_duplicates.py`: Scans Notion databases for duplicate pages and tasks.
- `python cron/cleanup_leetcode.py`: Identifies expired LeetCode tasks and marks them completed.

---

## 🧪 Testing

```bash
pytest
```

