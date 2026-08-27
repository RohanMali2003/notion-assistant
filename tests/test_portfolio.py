"""Unit tests for Strategic Portfolio Engine."""

import os
import shutil
import tempfile
import pytest

from app.core.portfolio import (
    PortfolioEngine,
    PortfolioPosition,
    StrategicPortfolio,
)


@pytest.fixture
def temp_portfolio():
    """Create an isolated temporary portfolio environment."""
    temp_dir = tempfile.mkdtemp(prefix="test_port_")
    port_file = os.path.join(temp_dir, "portfolio.json")
    engine = PortfolioEngine(portfolio_path=port_file)
    yield engine
    shutil.rmtree(temp_dir, ignore_errors=True)


def test_portfolio_initialization(temp_portfolio):
    """Verify default portfolio holdings are initialized properly."""
    portfolio = temp_portfolio.load_portfolio()

    assert "Asset Accumulation" in portfolio.current_phase
    assert len(portfolio.positions) >= 5

    pos_names = [p.name for p in portfolio.positions]
    assert any("Ocean" in name for name in pos_names)
    assert any("UMass" in name for name in pos_names)
    assert any("Career" in name for name in pos_names)
    assert any("Health" in name for name in pos_names)
    assert any("Network" in name for name in pos_names)


def test_portfolio_position_update(temp_portfolio):
    """Test updating position attributes."""
    portfolio = temp_portfolio.load_portfolio()
    target_id = portfolio.positions[0].id

    updated = temp_portfolio.update_position(
        position_id=target_id,
        target_allocation_pct=40.0,
        momentum="HIGH",
        expected_return="Accelerated release of Ocean autonomous staff",
    )

    assert updated is not None
    assert updated.target_allocation_pct == 40.0
    assert updated.momentum == "HIGH"

    reloaded = temp_portfolio.load_portfolio()
    assert reloaded.positions[0].target_allocation_pct == 40.0


def test_allocation_drift_evaluation(temp_portfolio):
    """Test calculating target vs. actual allocation drift across portfolio positions."""
    # 40 total hours logged: 30h on Ocean, 5h on UMass, 5h on other
    hours_map = {
        "pos_ocean": 30.0,
        "pos_umass_academic": 5.0,
        "pos_career_recruiting": 5.0,
    }

    drift_res = temp_portfolio.evaluate_allocation_drift(hours_map)

    assert drift_res["total_hours"] == 40.0
    assert drift_res["drift_detected"] is True
    assert "pos_ocean" in drift_res["allocations"]
    assert drift_res["allocations"]["pos_ocean"]["actual_pct"] == 75.0
    assert drift_res["allocations"]["pos_ocean"]["delta_pct"] == 40.0
    assert any("Over-allocated" in alert for alert in drift_res["drift_alerts"])
