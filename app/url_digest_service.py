"""1-Tap URL Ingestion and Web Article Digesting Service.

Scrapes web pages, ArXiv papers, blog posts, and documentation, uses Gemini
to synthesize structured takeaways, and stores them in Notion with WhatsApp/Telegram alerts.
"""

import logging
import os
import re
from typing import Any, Dict, List, Optional

from app.ai import DEFAULT_GEMINI_MODEL, generate_text, get_gemini_model
from app.core.web_reader import extract_urls, fetch_url_content, is_url_dominant_message
from app.notion_client import NotionAssistantClient, clean_math_and_markdown
from app.notion_utils import build_notion_block
from app.notifier import send_notification
from app.repositories.workspace_repository import NotionWorkspaceRepository

logger = logging.getLogger("ocean.url_digest")


def execute_url_digest_pipeline(
    url: str,
    user_comment: Optional[str] = None,
    to_phone: Optional[str] = None,
    chat_id: Optional[str] = None,
    notion_client: Optional[NotionAssistantClient] = None,
    whatsapp_client: Optional[Any] = None,
    telegram_client: Optional[Any] = None,
) -> Dict[str, Any]:
    """Execute complete background pipeline for URL scraping, summarizing, and Notion storage."""
    notion = notion_client or NotionAssistantClient()

    logger.info("Starting URL digest for %s", url)

    # 1. Scrape Web Page Content
    fetched = fetch_url_content(url)
    title = fetched.get("title") or url
    raw_text = fetched.get("raw_text") or ""
    source = fetched.get("source", "Web")
    canonical_url = fetched.get("canonical_url", url)

    # 2. Summarize & Extract Takeaways with Gemini
    prompt = (
        f"You are Ocean, a personal executive assistant and second-brain manager.\n\n"
        f"URL: {canonical_url}\n"
        f"Title: {title}\n"
        f"User Comment: {user_comment or 'None'}\n\n"
        f"Article Content:\n{raw_text[:6000]}\n\n"
        "Instructions:\n"
        "1. Write a 1-sentence Executive TL;DR.\n"
        "2. Provide 3-4 Key Highlights / Architectural Takeaways (technical depth, high ROI insights).\n"
        "3. Provide Actionable Implementation Ideas / Next Steps (concrete tools, workflows, or experiments the user could adopt or evaluate).\n"
        "4. Provide 2-3 Core Concepts/Tags (e.g. Self-Hosting, Distributed Systems, Optimization).\n"
        "5. DO NOT use LaTeX math ($...$). Write clean standard Markdown."
    )

    model_name = get_gemini_model(default=DEFAULT_GEMINI_MODEL)
    summary_text = generate_text(
        prompt=prompt,
        model=model_name,
        fallback_default="Key Takeaways:\n• Summary extracted from web resource.",
    )

    # 3. Store in Notion Workspace
    ws_repo = NotionWorkspaceRepository(notion)
    items = [
        {"title": f"🌐 [{source}] {title}"},
        {"title": f"🔗 URL: {canonical_url}"},
    ]
    for line in summary_text.split("\n"):
        if line.strip():
            items.append({"title": line.strip()})

    append_res = ws_repo.append_entry(
        target_query="Notes",
        items=items,
    )

    # 4. Format and Deliver Notification
    formatted_reply = (
        f"🌐 **Digested & Saved to Notes:** *{title}*\n\n"
        f"{summary_text}\n\n"
        f"🔗 [{title}]({canonical_url})"
    )
    clean_reply = clean_math_and_markdown(formatted_reply, for_whatsapp=bool(to_phone))

    send_notification(
        text=clean_reply,
        to_phone=to_phone,
        chat_id=chat_id,
        whatsapp_client=whatsapp_client,
        telegram_client=telegram_client,
    )

    return {
        "status": "success",
        "url": canonical_url,
        "title": title,
        "summary": summary_text,
        "notion_result": append_res,
    }
