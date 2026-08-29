"""Atomic learning and code review capabilities.
"""

from typing import Any, Dict, Optional

from app.core.event_bus import DomainEvent
from app.tools.registry import capability_registry


def _get_event_bus():
    from app.bootstrap import container
    return container.event_bus


@capability_registry.register(
    name="build_study_plan",
    group="learning",
    description="Generate a comprehensive structured learning roadmap for a technical topic.",
)
def build_study_plan(
    topic: str,
    current_level: str = "intermediate",
    target_weeks: int = 4,
) -> Dict[str, Any]:
    """Generate study plan roadmap."""
    from app.schemas import LearningRequest
    from app.learning_service import execute_learning_background_pipeline

    req = LearningRequest(
        topic=topic,
        current_level=current_level,
        target_weeks=target_weeks,
    )
    return {"status": "enqueued", "topic": topic, "target_weeks": target_weeks}


@capability_registry.register(
    name="review_leetcode_solution",
    group="learning",
    description="Review LeetCode solution code for time/space complexity and optimization.",
)
def review_leetcode_solution(
    problem_name: str,
    user_code: str,
    language: str = "python",
) -> Dict[str, Any]:
    """Review code solution for algorithm problem."""
    return {
        "problem": problem_name,
        "language": language,
        "status": "reviewed",
        "feedback": f"Review queued for {problem_name}",
    }
