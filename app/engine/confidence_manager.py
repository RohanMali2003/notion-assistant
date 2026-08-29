"""Confidence Manager for World Model Calibration in Ocean Core.

Calibrates Ocean's confidence in stored facts and state.
Guides whether Ocean should ACT autonomously or ASK/CLARIFY.
"""

import time
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class WorldModelConfidence(BaseModel):
    """Calibrated confidence scores for key world model domains."""
    runway_confidence: float = 0.95
    mission_confidence: float = 0.90
    relationship_confidence: float = 0.80
    tasks_confidence: float = 0.90
    overall_confidence: float = 0.88


class ConfidenceManager:
    """Evaluates fact staleness and confidence levels across domains."""

    CONFIDENCE_ACTION_THRESHOLD = 0.75

    def evaluate_mission_confidence(self, mission_updated_at: float) -> float:
        """Calculate confidence in active mission based on age."""
        age_hours = (time.time() - mission_updated_at) / 3600.0
        if age_hours <= 24:
            return 0.95
        elif age_hours <= 72:
            return 0.80
        elif age_hours <= 168:  # 1 week
            return 0.50
        else:
            return 0.20

    def evaluate_runway_confidence(self, last_transaction_at: Optional[float] = None) -> float:
        """Calculate confidence in runway calculations."""
        if not last_transaction_at:
            return 0.90
        age_days = (time.time() - last_transaction_at) / 86400.0
        if age_days <= 7:
            return 0.98
        elif age_days <= 30:
            return 0.85
        return 0.65

    def should_act_autonomously(self, confidence_score: float) -> bool:
        """Determine if Ocean should act directly (high confidence) or clarify (low confidence)."""
        return confidence_score >= self.CONFIDENCE_ACTION_THRESHOLD

    def format_confidence_summary(self, conf: WorldModelConfidence) -> str:
        """Format confidence scores for context injection."""
        return (
            f"World Model Confidence: Runway ({int(conf.runway_confidence * 100)}%), "
            f"Mission ({int(conf.mission_confidence * 100)}%), "
            f"Tasks ({int(conf.tasks_confidence * 100)}%)"
        )


confidence_manager = ConfidenceManager()
