"""Unit tests for Confidence Manager."""

import time
from app.engine.confidence_manager import ConfidenceManager, WorldModelConfidence


def test_confidence_manager_evaluations():
    cm = ConfidenceManager()

    # Fresh mission (updated just now)
    conf_fresh = cm.evaluate_mission_confidence(time.time() - 3600)
    assert conf_fresh >= 0.90
    assert cm.should_act_autonomously(conf_fresh) is True

    # Stale mission (updated 20 days ago)
    conf_stale = cm.evaluate_mission_confidence(time.time() - (20 * 86400))
    assert conf_stale <= 0.30
    assert cm.should_act_autonomously(conf_stale) is False

    # Runway confidence
    conf_runway_fresh = cm.evaluate_runway_confidence(time.time() - 86400)
    assert conf_runway_fresh >= 0.95

    conf_obj = WorldModelConfidence(
        runway_confidence=0.98,
        mission_confidence=0.85,
        tasks_confidence=0.90,
    )
    summary = cm.format_confidence_summary(conf_obj)
    assert "Runway (98%)" in summary
