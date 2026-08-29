"""Help and Capabilities Discovery Service for Ocean.

Generates structured, intelligent guides detailing Ocean's real-world
capabilities, tools, and example prompts.
"""

from typing import Optional
from app.notion_client import clean_math_and_markdown


OCEAN_HELP_GUIDE = """🌊 **Ocean Assistant & Second Brain — Capabilities Guide**

I am your personal AI assistant and second-brain intelligence. Here is everything I can do for you and how to access each capability:

---

### 💬 1. Direct Conversation & Brainstorming
Talk naturally with me about anything—systems concepts, coursework, career decisions, or life reflections.
• *"I'm feeling overwhelmed about interview prep this semester."*
• *"Explain how Raft leader election handles network partitions."*

---

### 📋 2. Task Management (Notion Tasks)
Create, track, complete, and prioritize tasks directly in your Notion database:
• **Today's Tasks**: *"What tasks do I have scheduled for today?"*
• **Create Task**: *"Add task: Submit Distributed Systems Homework 2 by Friday with High priority"*
• **Complete Task**: *"Mark 'Finish OS reading' as completed"*
• **Update Task**: *"Change priority of 'Review PR' to High and due date to tomorrow"*

---

### 🔍 3. Second-Brain Search & Grounded Reading (RAG)
Search your Notion workspace documents, notes, subjects, and reading lists:
• **Search Workspace**: *"Search my notes for Paxos consensus"*
• **Read Page**: *"Read my notes on 'Distributed Systems Review' and summarize key algorithms"*

---

### 🌐 4. 1-Tap URL & Paper Ingestion
Paste any web article, blog post, or ArXiv paper link into chat:
• Just send a link: `https://arxiv.org/abs/2301.00001`
• Or with comment: `https://blog.bytebytego.com/p/ep1 - great post on microservices`
*Ocean scrapes the content, synthesizes 1-sentence takeaways + key highlights with Gemini, and saves it to your Notion Notes.*

---

### 🧩 5. LeetCode Solution Review (GitHub Synced)
Review algorithmic complexity and patterns from your GitHub LeetHub repository:
• *"Review LeetCode: Course Schedule"*
• *"Review my solution for 'Two Sum II' and analyze time/space complexity"*

---

### 📚 6. Course & Subject Study Plan Generator
Generate a comprehensive multi-week syllabus with milestones and seminal papers:
• *"Create a 4-week study plan for GPU CUDA Programming"*
• *"Generate a syllabus for Distributed Consensus with milestone projects"*

---

### 💳 7. Finances & Cash Runway
Track expenses and double-entry ledger metrics:
• **Log Expense**: *"Spent $24.50 on lunch with lab team [Food]"*
• **Check Runway**: *"What is my current cash runway and monthly burn?"*
• **Balance Sheet**: *"Show my balance sheet and net worth"*

---

### 🔄 8. Undo & Rollback
Accidentally created a task or made a change? Just say:
• *"undo that"* or *"revert last action"*

---

💡 **Pro-Tip**: You can combine multiple actions in one message (e.g. *"Mark task X done, create task Y for Monday, and show my runway"*).
"""


def get_help_guide(for_whatsapp: bool = False) -> str:
    """Return formatted help guide tailored for WhatsApp or standard Markdown."""
    return clean_math_and_markdown(OCEAN_HELP_GUIDE, for_whatsapp=for_whatsapp)
