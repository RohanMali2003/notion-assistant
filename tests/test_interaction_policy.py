"""Unit tests for Interaction Policy Engine."""

from app.core.interaction_policy import (
    InteractionPolicyEngine,
    NotificationTiming,
    VerbosityLevel,
)


def test_interaction_policy_terse():
    policy = InteractionPolicyEngine()
    decision = policy.evaluate(sender_id="user_123", text="done cs hw")
    assert decision.verbosity == VerbosityLevel.TERSE
    assert decision.should_interrupt is True


def test_interaction_policy_deep_dive():
    policy = InteractionPolicyEngine()
    decision = policy.evaluate(sender_id="user_123", text="Sunday summary", module="WEEKLY_DIGEST")
    assert decision.verbosity == VerbosityLevel.DEEP_DIVE


def test_interaction_policy_opportunity_chaining():
    policy = InteractionPolicyEngine()
    decision = policy.evaluate(sender_id="user_123", text="Met Professor Berger today about research")
    assert decision.should_chain is True
    assert decision.primary_action_verb == "Email"


def test_interaction_policy_quiet_hours():
    policy = InteractionPolicyEngine()
    decision = policy.evaluate(sender_id="user_123", text="Log thought", current_hour=2)
    assert decision.notification_timing == NotificationTiming.TOMORROW_MORNING
    assert decision.should_interrupt is False
