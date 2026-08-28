# User Guide: Using Notion

In the Ocean ecosystem, Notion is not a scratchpad; it is the **rich visual view layer** that mirrors the underlying SQLite state machines and provides visual dashboards.

---

## 1. Workspace Hierarchy

Your Notion workspace is organized into structured, specialized databases:

```
Ocean Notion Workspace/
├── 📋 Tasks Tracker DB            # Active, completed, and recurring tasks
├── 💰 Transactions & Budgets DB   # Double-entry transaction mirrors & category views
├── 📚 Subjects & Resources DB     # Compiled study syllabi & research papers
├── ✍️ Substack & Ramblings DB     # Long-form essays, ideas, and drafts
└── 💻 LeetCode Mastery DB         # Algorithmic review logs and complexity notes
```

---

## 2. Safe Manual Editing vs. Automated Sync

Because SQLite is the authoritative source of truth for high-integrity state (finances, knowledge graph, executive journal), follow these rules when editing Notion:

### Safe to Edit in Notion:
- Checking off task checkboxes in the Tasks Tracker DB.
- Editing draft text inside Substack or Ramblings pages.
- Adding personal notes or highlights to Resources pages.
- Re-arranging visual dashboard views (Kanban, Gallery, Timeline).

### Do NOT Edit Directly in Notion (Use Chat Instead):
- Manually editing transaction amounts or account balances (breaks double-entry ledger parity).
- Renaming core property columns without updating `app/notion_schema_engine.py`.
- Deleting root database containers.

---

## 3. Dynamic Hierarchy Explorer & Deep Block QA

You can query your Notion workspace conversationally from WhatsApp/Telegram:

- **List Folder Contents**: `"What's in my notes folder?"`
  $\rightarrow$ Ocean crawls the page tree and returns child pages with breadcrumb paths.
- **Deep Block QA**: `"What's in that Year 1 Budget page?"`
  $\rightarrow$ Ocean recursively extracts paragraphs, tables, and callouts from the document to answer specific questions grounded in the actual document content.
- **Append Content**: `"Add 'Designing Data-Intensive Applications' to Reading List"`
  $\rightarrow$ Resolves the target database and appends the entry.
