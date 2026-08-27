"""Unit tests for 7-Dimensional Capital Accounting Model & Ledger Engine."""

import os
import shutil
import tempfile
import pytest

from app.core.capital import (
    CapitalLedgerEngine,
    CapitalLedgerState,
    CapitalTransaction,
    CapitalVector,
)


@pytest.fixture
def temp_capital_ledger():
    """Create an isolated temporary capital ledger environment."""
    temp_dir = tempfile.mkdtemp(prefix="test_cap_")
    ledger_file = os.path.join(temp_dir, "capital_ledger.json")
    engine = CapitalLedgerEngine(ledger_path=ledger_file)
    yield engine
    shutil.rmtree(temp_dir, ignore_errors=True)


def test_capital_vector_arithmetic():
    """Test vector addition, subtraction, scalar multiplication, and formatting."""
    v1 = CapitalVector(technical=5.0, execution=2.0, health=-1.0)
    v2 = CapitalVector(social=3.0, reputational=2.0, technical=1.0)

    # Addition
    v_sum = v1 + v2
    assert v_sum.technical == 6.0
    assert v_sum.social == 3.0
    assert v_sum.reputational == 2.0
    assert v_sum.execution == 2.0
    assert v_sum.health == -1.0

    # Subtraction
    v_diff = v_sum - v2
    assert v_diff.technical == 5.0
    assert v_diff.execution == 2.0
    assert v_diff.health == -1.0

    # Multiplication
    v_scaled = v1 * 2.0
    assert v_scaled.technical == 10.0
    assert v_scaled.health == -2.0

    # Formatted string
    formatted = v1.to_formatted_string()
    assert "Technical +5.0" in formatted
    assert "Execution +2.0" in formatted
    assert "Health -1.0" in formatted


def test_capital_transaction_recording(temp_capital_ledger):
    """Test logging an atomic capital transaction and updating aggregate balances."""
    initial_state = temp_capital_ledger.load_state()
    init_tech = initial_state.balances.technical
    init_rep = initial_state.balances.reputational

    delta = CapitalVector(technical=4.0, reputational=2.0, execution=1.0, health=-0.5)
    tx = temp_capital_ledger.record_transaction(
        activity_type="Ocean Architecture Redesign",
        description="Completed multi-mind executive staff architecture refactor",
        delta=delta,
        rationale="Deep systems engineering and technical artifact compounding",
    )

    assert tx.id.startswith("ctx_")
    assert tx.delta.technical == 4.0

    updated_state = temp_capital_ledger.load_state()
    assert len(updated_state.transactions) == 1
    assert updated_state.balances.technical == init_tech + 4.0
    assert updated_state.balances.reputational == init_rep + 2.0


def test_capital_velocity_calculation(temp_capital_ledger):
    """Test calculating net accumulated capital shifts over a window."""
    temp_capital_ledger.record_transaction(
        activity_type="LeetCode",
        description="Solved 3 Graph problems",
        delta=CapitalVector(technical=3.0, execution=1.0),
    )
    temp_capital_ledger.record_transaction(
        activity_type="Faculty Discussion",
        description="Meeting with systems professor",
        delta=CapitalVector(social=4.0, reputational=2.0),
    )

    velocity = temp_capital_ledger.calculate_velocity(window_days=7)
    assert velocity.technical == 3.0
    assert velocity.social == 4.0
    assert velocity.reputational == 2.0
    assert velocity.execution == 1.0


def test_heuristic_activity_delta_estimation(temp_capital_ledger):
    """Test heuristic capital delta mapping."""
    delta_leetcode = temp_capital_ledger.estimate_activity_delta("Daily LeetCode Problem Solving", duration_hours=2.0)
    assert delta_leetcode.technical == 3.0
    assert delta_leetcode.execution == 1.0

    delta_ocean = temp_capital_ledger.estimate_activity_delta("Ocean Agent Runtime Development", duration_hours=3.0)
    assert delta_ocean.technical == 6.0
    assert delta_ocean.reputational == 2.4

    delta_gym = temp_capital_ledger.estimate_activity_delta("Gym Workout & Recovery", duration_hours=1.5)
    assert delta_gym.health == 4.5
