"""Central Interaction Policy Engine for Ocean.

Decides:
- Verbosity profiles (TERSE, PROGRESSIVE_CARD, EXECUTIVE, DEEP_DIVE)
- Notification & interruption timing (IMMEDIATE, EVENING_DIGEST, TOMORROW_MORNING, WEEKLY_REVIEW, SILENT)
- Confidence-weighted action triggers and multi-turn workflow chaining
- Progressive disclosure and primary action verb selection
"""

from dataclasses import dataclass
from enum import Enum
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger("ocean.interaction_policy")


class VerbosityLevel(str, Enum):
    TERSE = "TERSE"                       # 1-2 lines on the go + 1 action button
    PROGRESSIVE_CARD = "PROGRESSIVE_CARD" # Clean structured card + primary action + [More]
    EXECUTIVE = "EXECUTIVE"               # Chief of Staff strategic brief
    DEEP_DIVE = "DEEP_DIVE"               # Comprehensive multi-section analysis


class NotificationTiming(str, Enum):
    IMMEDIATE = "IMMEDIATE"               # Interrupt user immediately
    EVENING_DIGEST = "EVENING_DIGEST"     # Batch for 8 PM review
    TOMORROW_MORNING = "TOMORROW_MORNING" # Queue for 8 AM daily kickoff
    WEEKLY_REVIEW = "WEEKLY_REVIEW"       # Defer to Sunday evening digest
    SILENT = "SILENT"                     # Acknowledge or store silently


@dataclass
class PolicyDecision:
    """The unified decision returned by the Interaction Policy Engine."""

    verbosity: VerbosityLevel
    notification_timing: NotificationTiming
    should_interrupt: bool
    should_chain: bool
    confidence_score: float
    primary_action_verb: Optional[str] = None
    suggested_actions: Optional[List[str]] = None


class InteractionPolicyEngine:
    """Central engine evaluating interaction context before output generation."""

    def __init__(
        self,
        high_confidence_threshold: float = 0.85,
        low_confidence_threshold: float = 0.70,
    ):
        self.high_confidence_threshold = high_confidence_threshold
        self.low_confidence_threshold = low_confidence_threshold

    def evaluate(
        self,
        sender_id: str,
        text: str,
        module: Optional[str] = None,
        confidence: float = 0.95,
        current_hour: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PolicyDecision:
        """Evaluate context and determine the ideal interaction strategy."""
        norm_text = text.strip().lower()
        word_count = len(norm_text.split())

        # 1. Evaluate Verbosity Profile
        if module in ("WEEKLY_DIGEST", "DEEP_DIVE", "RESEARCH"):
            verbosity = VerbosityLevel.DEEP_DIVE
        elif module in ("EXECUTIVE_STRATEGY", "PORTFOLIO_AUDIT"):
            verbosity = VerbosityLevel.EXECUTIVE
        elif word_count <= 4 and not any(kw in norm_text for kw in ("review", "digest", "analyze", "explain")):
            # Ultra-short inputs on the go ("spent 15", "done cs hw", "runway", "tasks")
            verbosity = VerbosityLevel.TERSE
        else:
            verbosity = VerbosityLevel.PROGRESSIVE_CARD

        # 2. Evaluate Notification / Interruption Timing
        # Silent / Immediate defaults
        if any(kw in norm_text for kw in ("urgent", "now", "alert", "error", "failed")):
            timing = NotificationTiming.IMMEDIATE
            should_interrupt = True
        elif current_hour is not None and (current_hour < 7 or current_hour >= 23):
            # Late night / early morning quiet hours
            timing = NotificationTiming.TOMORROW_MORNING
            should_interrupt = False
        else:
            timing = NotificationTiming.IMMEDIATE
            should_interrupt = True

        # 3. Evaluate Action Chaining
        # If opportunity or high-leverage capture detected, enable chaining
        should_chain = False
        if any(kw in norm_text for kw in ("opportunity", "met ", "spoke with", "interview", "offer", "deadline", "prof", "professor")):
            should_chain = True

        # 4. Action Verbs Resolution based on Module & Confidence
        primary_verb = "Next"
        suggested = ["More"]

        if module == "TASK_ACTION":
            primary_verb = "Mark Done"
            suggested = ["Delay", "Archive"]
        elif module == "FINANCE":
            primary_verb = "View Runway"
            suggested = ["Breakdown", "Undo"]
        elif module == "LEETCODE":
            primary_verb = "Hint"
            suggested = ["Solution", "Next Problem"]
        elif should_chain:
            primary_verb = "Email"
            suggested = ["Schedule", "Dismiss"]

        return PolicyDecision(
            verbosity=verbosity,
            notification_timing=timing,
            should_interrupt=should_interrupt,
            should_chain=should_chain,
            confidence_score=confidence,
            primary_action_verb=primary_verb,
            suggested_actions=suggested,
        )


# Global singleton instance
interaction_policy = InteractionPolicyEngine()
