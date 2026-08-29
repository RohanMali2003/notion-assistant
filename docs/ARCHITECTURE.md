# Ocean v0 Architecture

Ocean v0 is a conversational AI assistant and second-brain intelligence that operates as a direct chatbot powered by Google Gemini, conversation history, and atomic capability tools.

```mermaid
flowchart TD
    User([User: WhatsApp / Telegram / REST]) --> Dispatcher[app.dispatcher]
    Dispatcher --> Engine[app.engine.ConversationEngine]
    
    subgraph Conversation Loop
        Engine --> Memory[app.memory.ConversationMemory]
        Memory --> SQLite[(SQLite: data/ocean.db)]
        Engine --> Gemini[Google GenAI: Gemini 2.5 Flash]
        Gemini -- Function Call Request --> Engine
        Engine --> Repos[app.repositories]
        Repos --> Notion[(Notion API)]
        Repos --> FinanceStore[(SQLite Finance Ledger)]
        Repos --> EventBus[app.core.EventBus]
        EventBus --> SQLite
    end
    
    Engine -- Grounded Markdown Reply --> Dispatcher
    Dispatcher --> Notifier[app.notifier]
    Notifier --> User
```

---

## Core Responsibilities

1. **Talk naturally like Gemini**: Zero forced cognitive personas, routers, or stance modes. If the user asks a question, reflects on life, or discusses concepts, it talks directly and insightfully.
2. **Atomic Tool Calling (Verbs)**:
   - `search_workspace(query)`: Searches workspace documents and second-brain pages.
   - `read_page(page_id_or_title)`: Reads full block contents for grounded document synthesis.
   - `list_tasks(status, due_date)`: Queries Notion task database.
   - `create_task(title, priority, due_date, tags)`: Adds a new task to Notion.
   - `complete_task(task_id_or_title)`: Marks a task completed.
   - `update_task(task_id_or_title, status, priority, due_date)`: Updates task attributes.
   - `create_note(title, content, target_document)`: Logs entries or daily notes.
   - `log_expense(amount, description, category, currency)`: Records transactions.
   - `query_finances(query_type)`: Calculates runway and balance sheet.
3. **Conversational Memory**: Multi-turn history stored in SQLite `data/ocean.db` enabling seamless follow-up clarifications and corrections.
4. **Decoupled Plumbing**: Domain events published on the Event Bus (`TASK_CREATED`, `TASK_COMPLETED`, `WORKSPACE_ENTRY_APPENDED`, `FINANCIAL_ENTRY_LOGGED`) with clean repository abstraction.
