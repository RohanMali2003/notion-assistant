"""Autonomous Executive Background Loop.

Periodic background evaluation that inspects reality:
- Has anything become urgent?
- Did attention rankings cross the interrupt threshold?
- Any deadlines expiring or missions decaying?
"""

import logging
import time
from typing import Any, Dict, List, Optional

from app.core.logging import get_logger
from app.engine.attention_manager import AttentionItem, attention_manager
from app.engine.confidence_manager import confidence_manager
from app.engine.executive_state import executive_state_store

logger = get_logger("ocean.cron.executive_loop")


def execute_executive_background_scan(sender_id: str = "default_user") -> List[AttentionItem]:
    """Perform periodic scan of executive reality and identify items needing attention."""
    logger.info("Starting autonomous executive background scan for %s", sender_id)
    items_to_evaluate: List[AttentionItem] = []

    # 1. Check Executive State & Mission Freshness
    state = executive_state_store.get_state(sender_id)
    if state.mission:
        conf = confidence_manager.evaluate_mission_confidence(state.updated_at)
        if conf < 0.50:
            # Mission is decaying / stale (> 7 days)
            item = attention_manager.score_item(
                title=f"Decaying Mission: '{state.mission}'",
                category="mission",
                urgency=0.85,
                impact=0.90,
                decay_hours=(time.time() - state.updated_at) / 3600.0,
            )
            items_to_evaluate.append(item)
    else:
        # No active mission locked
        item = attention_manager.score_item(
            title="No Active Daily Mission Locked",
            category="mission",
            urgency=0.75,
            impact=0.80,
        )
        items_to_evaluate.append(item)

    # 2. Rank and identify interruptions
    interrupted_items = [it for it in items_to_evaluate if it.deserves_interruption]
    logger.info(
        "Executive scan completed: %d total items, %d deserve interruption",
        len(items_to_evaluate),
        len(interrupted_items),
    )
    return items_to_evaluate
