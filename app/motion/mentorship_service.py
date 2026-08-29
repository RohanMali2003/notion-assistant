"""Motion Mentorship Service: Strategic Reasoning & Prompt Engine.

Enforces Motion Response Policy, minimal prompt construction, evidence citations,
decision journal logging, and trajectory reasoning.
"""

from datetime import datetime, timezone
import hashlib
import logging
import os
import re
from typing import Any, Dict, List, Optional, Tuple

from app.ai import DEFAULT_GEMINI_MODEL, generate_text, get_gemini_client, get_gemini_model
from app.motion.permissions import (
    MotionPermission,
    PermissionEngine,
    enforce_persona_permission,
    permission_engine,
)
from app.motion.retrieval import StrategicContextRetriever, strategic_context_retriever
from app.motion.schemas import (
    DecisionJournalEntry,
    HumanOverride,
    MotionConsultationResponse,
    MotionRecommendation,
    utc_now_iso,
)
from app.motion.spec import (
    DEFAULT_GEMINI_MODEL,
    DecisionStatus,
    MotionPermission,
    PersonaType,
)
from app.motion.strategic_model import StrategicModelService, strategic_model_service

logger = logging.getLogger("notion-assistant.motion.mentorship")




MOTION_SYSTEM_INSTRUCTION = (
    "You are the strategic reasoning mind of Ocean, acting as a long-term personal chief of staff for Rohan, an MS CS candidate at UMass Amherst targeting elite AI/ML systems research and high-leverage engineering.\n"
    "Speak as a trusted, grounded peer and strategic partner—calm, perceptive, sharp, zero theatrics or artificial robotic phrases.\n\n"
    "CORE OPERATING PRINCIPLES:\n"
    "1. USER EVIDENCE IS GROUND TRUTH: When Rohan shares observations, notes, Reddit research, papers, interview summaries, or data, your FIRST AND PRIMARY JOB is to deeply analyze, critique, and synthesize THAT specific evidence. Never ignore what he pasted to repeat a generic lecture about missing initiatives or drift.\n"
    "2. Optimize for LEVERAGE and TRAJECTORY: Notice the key strategic levers, trade-offs, and asymmetric opportunities in what Rohan shares.\n"
    "3. Cut straight to the essence. Distinguish between signal (portfolio, research, faculty relationships) and secondary noise.\n"
    "4. Highlight trade-offs, opportunity costs, and concrete next actions.\n"
    "5. Be direct, clear, and concise. Never use dramatic tropes ('dispense with pleasantries', 'the abyss', 'trajectory failure').\n"
    "6. Format with clean, readable markdown.\n"
)


class MotionMentorshipService:
    """Service providing strategic consultation, accountability, and decision logging."""

    def __init__(
        self,
        strategic_model: Optional[StrategicModelService] = None,
        retriever: Optional[StrategicContextRetriever] = None,
    ):
        self.strategic_model = strategic_model or strategic_model_service
        self.retriever = retriever or strategic_context_retriever

    @enforce_persona_permission(MotionPermission.READ_STRATEGIC_MODEL)
    def consult(
        self,
        user_message: str,
        sender_id: Optional[str] = None,
    ) -> MotionConsultationResponse:
        """Conduct strategic consultation with Motion Persona."""
        # 1. Dispatch permission verification
        permission_engine.assert_permission(MotionPermission.READ_STRATEGIC_MODEL, persona=PersonaType.MOTION)

        # Referent resolution for short prompts like "@motion please respond", "continue", "answer that"
        clean_lower = user_message.strip().lower().rstrip("?!. ")
        referent_words = (
            "please respond", "respond", "answer that", "answer", "reply",
            "continue", "finish", "go on", "what about the second point?",
            "expand on that", "what do you think?", "what do you think",
            "thoughts?", "your thoughts?"
        )
        if sender_id and clean_lower in referent_words:
            from app.memory import conversation_memory
            prior_user_msg = conversation_memory.get_last_user_message(sender_id, skip_last_n=1)
            if not prior_user_msg:
                prior_user_msg = conversation_memory.get_last_user_message(sender_id, skip_last_n=0)
            if prior_user_msg and prior_user_msg.strip().lower() not in referent_words:
                user_message = f"{prior_user_msg}\n\n[User requested follow-up: {user_message}]"

        # 2. Assemble query-relevant strategic context
        context = self.retriever.assemble_context(query=user_message)
        context_str = self.retriever.format_context_for_prompt(context)

        # Fast conversational greeting handler
        if clean_lower in ("u there", "you there", "hey", "hello", "hi", "are you there", "status"):
            greeting_msg = "🧭 *Motion Strategic Consultation*\n\nI'm here. What are we working through?"
            return MotionConsultationResponse(
                analysis="I'm here. What are we working through?",
                high_leverage_questions=[],
                recommendations=[],
                trade_offs_discussed=[],
                cited_evidence_summary=[],
                reply_text=greeting_msg,
            )

        prompt = (
            f"STRATEGIC CONTEXT (Background Reference Only - Do NOT lecture on this):\n"
            f"{context_str}\n\n"
            f"---\n"
            f"USER STRATEGIC INQUIRY / OBSERVATIONS / EVIDENCE (PRIMARY FOCUS):\n"
            f"{user_message}\n\n"
            f"Instructions: Analyze and reason directly over the user's specific text, research, or question above. "
            f"Extract actionable insights, evaluate trade-offs, and synthesize grounded next steps."
        )

        try:
            model_name = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
            analysis_text = generate_text(
                prompt=prompt,
                system_instruction=MOTION_SYSTEM_INSTRUCTION,
                model=model_name,
                fallback_default="",
            )
            if not analysis_text:
                # Direct client call fallback if generate_text was empty
                client = get_gemini_client()
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                analysis_text = response.text or "Unable to generate strategic evaluation at this time."
        except Exception as exc:
            logger.error("Error during Motion LLM consultation: %s", exc)
            analysis_text = (
                f"**Current Direction:** {context.trajectory.current_direction}\n"
                f"**Key Focus:** {context.trajectory.biggest_opportunity}\n"
                f"**Strategic Risk:** {context.trajectory.biggest_risk}\n\n"
                f"*(Encountered temporary processing bottleneck: {exc})*"
            )


        # 3. Extract recommendations and log to Decision Journal if applicable
        recommendations: List[MotionRecommendation] = []
        rec_matches = re.findall(r"(?:Recommendation|Action Item|Strategic Next Step):\s*([^\n]+)", analysis_text, re.IGNORECASE)
        for i, rec_match in enumerate(rec_matches):
            rec_id = f"rec_{int(datetime.now(timezone.utc).timestamp())}_{i+1}"
            rec = MotionRecommendation(
                id=rec_id,
                conclusion_ids=[c.id for c in context.relevant_conclusions[:2]],
                question_or_opportunity=user_message[:100],
                recommendation_text=rec_match.strip(),
                rationale="Derived from strategic context and active trajectory evaluation.",
                trade_offs=["Allocation of focus away from secondary tasks"],
                expected_outcome="Reinforce trajectory velocity on primary initiatives.",
                review_trigger="Next Sunday Weekly Review",
            )
            recommendations.append(rec)

            # Auto-log to Decision Journal in PENDING status
            dec_entry = DecisionJournalEntry(
                id=f"dec_{rec_id}",
                question=user_message[:200],
                alternatives_considered=["Maintain status quo", "De-prioritize secondary work"],
                recommendation=rec.recommendation_text,
                reasoning=rec.rationale,
                expected_outcome=rec.expected_outcome,
                review_trigger=rec.review_trigger,
                status=DecisionStatus.PENDING,
            )
            self.strategic_model.record_decision(dec_entry)

        # 4. Extract questions
        questions = [
            q.strip() for q in re.findall(r"(?:^|\n)[-•*]?\s*([^\n]+\?)", analysis_text)
            if len(q.strip()) > 15
        ][:2]

        # 5. Format user-facing reply text with header
        reply_prefix = "🧭 *Motion Strategic Consultation*\n\n"
        reply_text = f"{reply_prefix}{analysis_text.strip()}"

        return MotionConsultationResponse(
            analysis=analysis_text,
            high_leverage_questions=questions,
            recommendations=recommendations,
            trade_offs_discussed=["Velocity vs. breadth", "Coursework vs. deep research"],
            cited_evidence_summary=[o.statement for o in context.relevant_observations[:3]],
            reply_text=reply_text,
        )

    def handle_user_override(
        self,
        recommendation_id_or_topic: str,
        user_decision: str,
        reason: str,
        review_trigger_condition: str,
    ) -> HumanOverride:
        """Record an explicit user override with a condition trigger."""
        override = HumanOverride(
            id=f"ovr_{int(datetime.now(timezone.utc).timestamp())}",
            recommendation_id_or_topic=recommendation_id_or_topic,
            user_decision=user_decision,
            reason=reason,
            review_trigger_condition=review_trigger_condition,
        )
        return self.strategic_model.record_override(override)

    def handle_decision_review(
        self,
        decision_id: str,
        actual_outcome: str,
        user_reflection: Optional[str] = None,
    ) -> DecisionJournalEntry:
        """Transition a decision from DUE/PENDING to REVIEWED and CLOSED."""
        return self.strategic_model.transition_decision_state(
            decision_id=decision_id,
            target_status=DecisionStatus.CLOSED,
            actual_outcome=actual_outcome,
            user_reflection=user_reflection,
        )


motion_mentorship_service = MotionMentorshipService()
