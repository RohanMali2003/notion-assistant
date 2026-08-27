"""Unit tests for Tier 1 Strategic Constitution Engine."""

import os
import shutil
import tempfile
import pytest

from app.core.constitution import (
    ConstitutionEngine,
    StrategicConstitution,
)


@pytest.fixture
def temp_constitution():
    """Create an isolated temporary constitution environment."""
    temp_dir = tempfile.mkdtemp(prefix="test_const_")
    const_file = os.path.join(temp_dir, "constitution.json")
    engine = ConstitutionEngine(constitution_path=const_file)
    yield engine
    shutil.rmtree(temp_dir, ignore_errors=True)


def test_constitution_initialization(temp_constitution):
    """Verify that default Strategic Constitution v4 is initialized properly with invariants."""
    const = temp_constitution.load_constitution()

    assert const.version == 4
    assert "extraordinarily valuable person in the AI ecosystem" in const.mission
    assert "Financial Freedom" in const.definition_of_success
    assert "Professional Reputation" in const.definition_of_success
    assert "Career Optionality" in const.definition_of_success
    assert "Personal Autonomy" in const.definition_of_success
    assert "Long-term leverage" in const.decision_hierarchy[0]
    assert len(const.weekly_evaluation_questions) == 6
    assert len(const.audit_history) == 1
    assert const.audit_history[0]["action"] == "INITIAL_RATIFICATION"


def test_constitution_invariant_protection_without_confirmation(temp_constitution):
    """Verify that autonomous agents cannot mutate the constitution without explicit human ratification."""
    const = temp_constitution.load_constitution()
    const.mission = "Compromised mission by unauthorized autonomous routine"

    with pytest.raises(PermissionError) as exc_info:
        temp_constitution.ratify_amendment(const, explicit_user_confirmation=False)

    assert "Constitutional Invariant Violation" in str(exc_info.value)


def test_constitution_ratification_ceremony(temp_constitution):
    """Verify that formal human ratification increments version and records audit history."""
    const = temp_constitution.load_constitution()
    const.strategic_identity = "World-class AI systems researcher and founding architect"

    updated = temp_constitution.ratify_amendment(
        new_constitution=const,
        explicit_user_confirmation=True,
        amendment_rationale="Fall 2026 Formal Semi-Annual Review",
    )

    assert updated.version == 5
    assert len(updated.audit_history) == 2
    assert updated.audit_history[-1]["action"] == "AMENDMENT_RATIFIED"
    assert updated.audit_history[-1]["version"] == 5
    assert updated.audit_history[-1]["rationale"] == "Fall 2026 Formal Semi-Annual Review"

    # Reload from disk and verify persistence
    reloaded = temp_constitution.load_constitution()
    assert reloaded.version == 5
    assert reloaded.strategic_identity == "World-class AI systems researcher and founding architect"
