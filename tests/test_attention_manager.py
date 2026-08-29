"""Unit tests for Attention Manager and Interrupt Controller."""

from app.engine.attention_manager import AttentionManager, AttentionItem


def test_attention_scoring_and_interruption():
    mgr = AttentionManager()

    # High urgency, high impact -> Interruption
    item_urgent = mgr.score_item(
        title="Immigration deadline tomorrow",
        category="deadline",
        urgency=1.0,
        impact=1.0,
    )
    assert item_urgent.score == 100
    assert item_urgent.deserves_interruption is True

    # Low urgency, low impact -> Passive
    item_routine = mgr.score_item(
        title="Logged $4 coffee expense",
        category="routine",
        urgency=0.1,
        impact=0.1,
    )
    assert item_routine.score < 30
    assert item_routine.deserves_interruption is False

    # Ranking
    ranked = mgr.rank_attention_items([item_routine, item_urgent])
    assert ranked[0].id == item_urgent.id
    assert ranked[1].id == item_routine.id

    briefing = mgr.format_attention_briefing([item_routine, item_urgent])
    assert "🚨 INTERRUPT" in briefing
    assert "Immigration deadline" in briefing
