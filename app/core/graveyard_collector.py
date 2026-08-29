"""Automated Graveyard Ingestion and Conversational Autopsy Engine.

Continuously inspects incoming conversations, detects user friction, frustration,
misunderstandings, tool retries, or execution errors, and automatically writes
diagnostic regression transcripts into `graveyard/`.
"""

import logging
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml

from app.core.replay import ConversationTurnReplay

logger = logging.getLogger("ocean.graveyard")

GRAVEYARD_DIR = Path("graveyard")

# Indicators of conversational friction or user dissatisfaction
FRICTION_PATTERNS = [
    r"\b(no|nope|wrong|incorrect)\b",
    r"\b(undo|revert|cancel that|delete that)\b",
    r"\b(why did you|why did it)\b",
    r"\b(i said|i asked for|i meant)\b",
    r"\b(you missed|you forgot|not what i asked)\b",
    r"\b(stupid|dumb|broken|fail|failed|hallucinating)\b",
    r"\b(try again|retry|do it again)\b",
]

COMPILED_FRICTION_RE = re.compile("|".join(FRICTION_PATTERNS), re.IGNORECASE)


def detect_friction_or_failure(
    user_text: str,
    status: str,
    tool_calls: List[Any],
    final_response: str,
) -> Optional[str]:
    """Determine if a conversational turn exhibited friction, error, or user correction.

    Returns the reason string if friction was detected, or None.
    """
    # 1. Direct Execution Error
    if status == "error":
        return "Execution Error: turn status was 'error'"

    # 2. Tool Failure / Repair
    for tc in tool_calls:
        err = getattr(tc, "error", None) or (tc.get("error") if isinstance(tc, dict) else None)
        retries = getattr(tc, "retry_count", 0) or (tc.get("retry_count", 0) if isinstance(tc, dict) else 0)
        if err or retries > 0:
            return f"Tool Friction: Tool '{getattr(tc, 'tool_name', '')}' required retry or returned error: {err}"

    # 3. User Correction / Frustration Pattern
    clean_user = user_text.strip()
    if len(clean_user) < 150 and COMPILED_FRICTION_RE.search(clean_user):
        return f"User Correction/Friction detected in prompt: '{clean_user}'"

    # 4. Assistant Apology / Uncertainty Pattern
    lower_resp = final_response.lower()
    if any(apology in lower_resp for apology in ["sorry, i had trouble", "encountered an issue", "failed to roll back"]):
        return "Assistant Apology / Execution Issue"

    return None


def auto_record_graveyard_incident(
    replay: ConversationTurnReplay,
    recent_history: Optional[List[Dict[str, Any]]] = None,
    failure_reason: Optional[str] = None,
) -> Optional[str]:
    """Auto-generate a structured YAML regression file in graveyard/."""
    try:
        GRAVEYARD_DIR.mkdir(parents=True, exist_ok=True)

        reason = failure_reason or detect_friction_or_failure(
            user_text=replay.user_message,
            status=replay.status,
            tool_calls=replay.tool_calls,
            final_response=replay.final_response,
        )

        if not reason:
            return None

        # Build clean timestamp and filename slug
        now_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        slug_raw = re.sub(r"[^a-zA-Z0-9\s]", "", replay.user_message)[:25].strip().replace(" ", "_").lower()
        slug = slug_raw or "incident"
        filename = f"auto_{now_str}_{slug}.yaml"
        file_path = GRAVEYARD_DIR / filename

        # Compile turn data
        turns_data = []
        if recent_history:
            for turn in recent_history:
                turns_data.append({
                    "role": turn.get("role", "user"),
                    "content": turn.get("content", ""),
                })

        # Add current turn
        turns_data.append({
            "role": "user",
            "content": replay.user_message,
            "tools_called": [t.tool_name for t in replay.tool_calls],
            "developer_traces": replay.developer_traces,
        })
        turns_data.append({
            "role": "assistant",
            "content": replay.final_response,
            "status": replay.status,
        })

        incident_doc = {
            "title": f"Auto-Captured Failure: {replay.user_message[:50]}",
            "captured_at": replay.timestamp,
            "turn_id": replay.turn_id,
            "sender_id": replay.sender_id,
            "failure_reason": reason,
            "latency_ms": replay.duration_ms,
            "turns": turns_data,
        }

        with open(file_path, "w", encoding="utf-8") as f:
            yaml.safe_dump(incident_doc, f, sort_keys=False, allow_unicode=True)

        logger.info("Automatically recorded graveyard incident to %s (%s)", file_path, reason)
        return str(file_path)

    except Exception as exc:
        logger.error("Failed to auto-record graveyard incident: %s", exc)
        return None
