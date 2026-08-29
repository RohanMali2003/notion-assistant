"""Structured Course & Subject Study Plan Generation Service.

Generates comprehensive multi-week technical study plans, literature references,
and hands-on milestone projects in Notion.
"""

import logging
from typing import Any, Dict, List, Optional

from app.ai import DEFAULT_GEMINI_MODEL, generate_text, get_gemini_model
from app.notion_client import NotionAssistantClient, clean_math_and_markdown
from app.repositories.workspace_repository import NotionWorkspaceRepository

logger = logging.getLogger("ocean.learning")


def generate_study_plan(
    topic: str,
    duration_weeks: int = 4,
    target_depth: str = "Deep Technical Dive",
    notion_client: Optional[NotionAssistantClient] = None,
) -> str:
    """Generate structured syllabus and record in Notion."""
    prompt = (
        f"You are Ocean, a computer science professor and senior systems architect.\n\n"
        f"Topic: {topic}\n"
        f"Duration: {duration_weeks} weeks\n"
        f"Depth: {target_depth}\n\n"
        "Generate a structured, high-signal curriculum:\n"
        "1. Core Conceptual Foundations (prerequisites & mental models)\n"
        "2. Week-by-Week Syllabus & Key Milestones:\n"
        "   - Week 1..N: Specific focus, reading, and concrete hands-on implementation project\n"
        "3. Top 3-5 Canonical References (seminal papers, books, or repositories)\n"
        "4. DO NOT use LaTeX math ($...$). Write clean standard Markdown."
    )

    model_name = get_gemini_model(default=DEFAULT_GEMINI_MODEL)
    syllabus = generate_text(
        prompt=prompt,
        model=model_name,
        fallback_default=f"Study Plan for {topic} generated.",
    )

    # Persist to Notion
    try:
        notion = notion_client or NotionAssistantClient()
        ws_repo = NotionWorkspaceRepository(notion)
        items = [
            {"title": f"📚 [Study Plan] {topic} ({duration_weeks} Weeks)"},
        ]
        for line in syllabus.split("\n"):
            if line.strip():
                items.append({"title": line.strip()})

        ws_repo.append_entry(target_query="Subjects", items=items)
    except Exception as exc:
        logger.warning("Could not record Study Plan in Notion: %s", exc)

    return f"📚 **Study Plan: {topic} ({duration_weeks} Weeks)**\n\n{syllabus}"
