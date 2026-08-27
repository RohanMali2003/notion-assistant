"""Strategic Constitution Engine for Ocean.

Maintains the immutable Tier 1 optimization function, decision rules, identity, and invariants.
Autonomous routines CANNOT overwrite or mutate the Constitution automatically.
Amendments require explicit human ratification ceremonies.
"""

from datetime import datetime, timezone
import json
import logging
import os
import shutil
import tempfile
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("notion-assistant.core.constitution")

DEFAULT_CONSTITUTION_PATH = os.path.join("data", "motion", "constitution.json")


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


class StrategicConstitution(BaseModel):
    """Tier 1 Strategic Constitution: Enduring optimization function and invariants.
    
    Contains NO temporary semester goals, projects, or tasks.
    """
    version: int = Field(default=4, description="Constitution revision version.")
    name: str = Field(default="Ocean Strategic Constitution v4", description="Constitution document title.")
    mission: str = Field(
        default="To become an extraordinarily valuable person in the AI ecosystem, optimizing for long-term leverage where opportunities compete for me rather than me competing for opportunities.",
        description="Core mission and optimization target.",
    )
    definition_of_success: Dict[str, str] = Field(
        default_factory=lambda: {
            "Financial Freedom": "Primary objective. Accumulate enough wealth that work becomes a choice rather than a necessity. Money is evidence of exceptional value created.",
            "Professional Reputation": "Known for technical judgment, execution ability, and systems thinking among the strongest engineers in the field. Reputation compounds.",
            "Career Optionality": "Continuously maximize optionality across AI infra leadership, distinguished engineer, technical founder, research scientist, or elite PhD.",
            "Personal Autonomy": "Complete freedom over where I work, what I build, who I work with, and what problems I solve.",
        },
        description="The four enduring pillars of success.",
    )
    strategic_identity: str = Field(
        default="One of the highest-leverage builders in AI. AI is the current vehicle; identity transcends individual roles, employers, or single technologies.",
        description="Core identity definition.",
    )
    decision_hierarchy: List[str] = Field(
        default_factory=lambda: [
            "Long-term leverage",
            "Reputation gain",
            "Wealth creation",
            "Skill compounding",
            "Network compounding",
            "Short-term rewards",
        ],
        description="Priority ranking for evaluating all decisions and trade-offs. Never sacrifice long-term leverage for short-term convenience.",
    )
    market_value_principle: str = Field(
        default="Which activity most increases my market value? (Not which is easiest, most urgent, or checks the most boxes).",
        description="The foundational filter for prioritization.",
    )
    long_term_principle: str = Field(
        default="Will this decision make future versions of me more valuable, more trusted, more capable, or more free?",
        description="The litmus test before finalizing recommendations.",
    )
    opportunity_framework: Dict[str, Any] = Field(
        default_factory=lambda: {
            "high_leverage_categories": [
                "exceptional internships",
                "elite professors",
                "research collaborations",
                "startup opportunities",
                "competitions",
                "scholarships",
                "conferences",
                "influential relationships",
            ],
            "rule": "Asymmetric upside opportunities deserve disproportionate attention. The expected return is far greater than ordinary linear tasks.",
        },
        description="Criteria for asymmetric upside recognition.",
    )
    coaching_style_and_guardrails: Dict[str, Any] = Field(
        default_factory=lambda: {
            "persona": "Elite Executive Staff & Coach. Expose trade-offs, quantify opportunity costs, discourage ego/vanity decisions, optimize for decades.",
            "guardrails": [
                "Prevent burnout that damages long-term cognitive stamina.",
                "Prevent overcommitting to too many concurrent initiatives.",
                "Prevent chasing prestige without real leverage.",
                "Prevent spending excessive time on low-return compliance work.",
                "Prevent confusing activity with progress.",
            ],
        },
        description="Operational guardrails and constraints.",
    )
    weekly_evaluation_questions: List[str] = Field(
        default_factory=lambda: [
            "What increased my market value this week?",
            "What increased my reputation this week?",
            "What created new opportunities?",
            "What work produced the highest leverage?",
            "What work should never be repeated because the return was too low?",
            "If this week repeated fifty times, where would I end up?",
        ],
        description="The 6 core reflection questions evaluated every week.",
    )
    ratified_at: str = Field(default_factory=utc_now_iso, description="Timestamp of ratification.")
    last_reviewed_at: str = Field(default_factory=utc_now_iso, description="Timestamp of last formal review.")
    audit_history: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Append-only log of formal ratifications and amendments.",
    )


class ConstitutionEngine:
    """Manager and custodian of the Strategic Constitution."""

    def __init__(self, constitution_path: str = DEFAULT_CONSTITUTION_PATH):
        self.constitution_path = constitution_path
        self._ensure_initialized()

    def _ensure_initialized(self) -> None:
        """Initialize default constitution file if not present."""
        os.makedirs(os.path.dirname(os.path.abspath(self.constitution_path)), exist_ok=True)
        if not os.path.exists(self.constitution_path):
            initial_const = StrategicConstitution()
            initial_const.audit_history.append({
                "action": "INITIAL_RATIFICATION",
                "version": initial_const.version,
                "timestamp": utc_now_iso(),
                "rationale": "Genesis ratification of Ocean Strategic Constitution v4.",
            })
            self._write_atomic(initial_const)

    def _write_atomic(self, constitution: StrategicConstitution) -> None:
        """Write constitution JSON atomically to avoid corruption."""
        dir_name = os.path.dirname(os.path.abspath(self.constitution_path))
        os.makedirs(dir_name, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", dir=dir_name, delete=False, encoding="utf-8") as tf:
            json.dump(constitution.model_dump(), tf, indent=2)
            temp_name = tf.name
        shutil.move(temp_name, self.constitution_path)

    def load_constitution(self) -> StrategicConstitution:
        """Load active Strategic Constitution from disk."""
        if not os.path.exists(self.constitution_path):
            self._ensure_initialized()
        try:
            with open(self.constitution_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return StrategicConstitution(**data)
        except Exception as err:
            logger.error("Failed to load constitution from %s: %s. Falling back to default.", self.constitution_path, err)
            return StrategicConstitution()

    def ratify_amendment(
        self,
        new_constitution: StrategicConstitution,
        explicit_user_confirmation: bool = False,
        amendment_rationale: str = "Formal semi-annual constitutional review",
    ) -> StrategicConstitution:
        """Ratify a new version of the Constitution.
        
        Strictly enforces that the Constitution can NEVER be modified by autonomous AI agents without
        explicit human user ratification.
        """
        if not explicit_user_confirmation:
            raise PermissionError(
                "Constitutional Invariant Violation: The Strategic Constitution cannot be modified by autonomous routines. "
                "Explicit human confirmation is required."
            )

        current = self.load_constitution()
        new_version = current.version + 1
        new_constitution.version = new_version
        new_constitution.ratified_at = utc_now_iso()
        new_constitution.last_reviewed_at = utc_now_iso()

        # Append to immutable audit log
        history = list(current.audit_history)
        history.append({
            "action": "AMENDMENT_RATIFIED",
            "version": new_version,
            "timestamp": new_constitution.ratified_at,
            "rationale": amendment_rationale,
            "previous_version": current.version,
        })
        new_constitution.audit_history = history

        self._write_atomic(new_constitution)
        logger.info("Strategic Constitution successfully amended to Version %d: %s", new_version, amendment_rationale)
        return new_constitution


constitution_engine = ConstitutionEngine()
