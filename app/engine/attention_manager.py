"""Attention Manager & Interrupt Controller for Ocean Core.

Evaluates competing demands and scores them (0-100) to answer:
"What deserves interruption vs what stays passive?"
"""

import time
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AttentionItem(BaseModel):
    """An item evaluated by the attention interrupt controller."""
    id: str
    title: str
    category: str  # deadline, opportunity, relationship, runway, task, routine
    score: int  # 0 to 100
    deserves_interruption: bool
    reason: str
    suggested_action: Optional[str] = None
    created_at: float = Field(default_factory=time.time)


class AttentionManager:
    """Calculates attention scores and manages interrupt thresholds."""

    INTERRUPT_THRESHOLD = 75

    def score_item(
        self,
        title: str,
        category: str,
        urgency: float,  # 0.0 to 1.0
        impact: float,   # 0.0 to 1.0
        decay_hours: float = 0.0,
    ) -> AttentionItem:
        """Score an individual item using an urgency-impact-decay matrix."""
        # Base score out of 100
        raw_score = (urgency * 60) + (impact * 40)
        
        # Urgency multiplier for time decay / expiring windows
        if decay_hours > 48:
            raw_score = min(100, raw_score + 15)

        final_score = int(max(0, min(100, raw_score)))
        deserves_interrupt = final_score >= self.INTERRUPT_THRESHOLD

        reasons = []
        if urgency >= 0.8:
            reasons.append("High time sensitivity")
        if impact >= 0.8:
            reasons.append("High strategic leverage")
        if not reasons:
            reasons.append("Routine item")

        return AttentionItem(
            id=f"attn_{int(time.time() * 1000)}",
            title=title,
            category=category,
            score=final_score,
            deserves_interruption=deserves_interrupt,
            reason=", ".join(reasons),
        )

    def rank_attention_items(self, items: List[AttentionItem]) -> List[AttentionItem]:
        """Sort items descending by attention score."""
        return sorted(items, key=lambda x: x.score, reverse=True)

    def format_attention_briefing(self, items: List[AttentionItem]) -> str:
        """Format highest attention items for prompt injection."""
        if not items:
            return "No high-priority interruptions pending."

        sorted_items = self.rank_attention_items(items)
        lines = []
        for it in sorted_items[:3]:
            interrupt_badge = "🚨 INTERRUPT" if it.deserves_interruption else "ℹ️ Passive"
            lines.append(f"- [{it.score}/100] {interrupt_badge}: {it.title} ({it.reason})")
        return "\n".join(lines)


attention_manager = AttentionManager()
