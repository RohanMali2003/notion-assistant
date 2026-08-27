"""Unit tests for Ocean Executive Staff Suite & Chief of Staff Orchestrator."""

import pytest

from app.executive import (
    ChiefOfStaff,
    DevilsAdvocate,
    ExecutiveCoach,
    ExecutiveCouncilDeliberation,
    ExecutiveCouncilFormatter,
    InvestmentAdvisor,
    OperationsManager,
    chief_of_staff,
    devils_advocate,
    executive_coach,
    investment_advisor,
    operations_manager,
)


def test_investment_advisor_evaluation():
    """Test that the Investment Advisor computes capital ROI and opportunity costs."""
    advisor = InvestmentAdvisor()
    eval_res = advisor.evaluate_proposal("Join Professor X's Distributed Systems Lab for a semester research project")

    assert eval_res.expected_capital_gain.social > 0
    assert eval_res.expected_capital_gain.reputational > 0
    assert eval_res.asymmetric_upside_present is True
    assert eval_res.capital_roi_tier == "HIGH"
    assert "opportunity cost" in eval_res.opportunity_cost_summary.lower()


def test_devils_advocate_red_teaming():
    """Test that Devil's Advocate surfaces 6-month pre-mortems and required mitigations."""
    da = DevilsAdvocate()
    eval_res = da.red_team_proposal("Build a custom blockchain storage layer for Ocean")

    assert "RED TEAM WARNING" in eval_res.red_team_verdict
    assert len(eval_res.pre_mortem_failure_scenarios) >= 3
    assert len(eval_res.required_mitigations) >= 1
    assert any("Scenario A" in s for s in eval_res.pre_mortem_failure_scenarios)


def test_executive_coach_socratic_inquiry():
    """Test that Executive Coach challenges intent and checks guardrails."""
    coach = ExecutiveCoach()
    eval_res = coach.evaluate_proposal("Work 14 hours a day to do both heavy research and full-time coding")

    assert len(eval_res.guardrail_warnings) >= 1
    assert any("Overcommitment" in w or "Stamina" in w for w in eval_res.guardrail_warnings)
    assert len(eval_res.socratic_challenges) >= 2
    assert "Constitutional Test" in eval_res.socratic_challenges[-1]


def test_operations_manager_scheduling():
    """Test that Operations Manager evaluates feasibility and maps focus blocks."""
    ops = OperationsManager()
    eval_res = ops.evaluate_feasibility("Design and ship Ocean Multi-Mind Runtime")

    assert eval_res.feasibility_score > 0.8
    assert eval_res.estimated_weekly_hours_required > 0
    assert len(eval_res.scheduled_focus_blocks) >= 2
    assert len(eval_res.tactical_next_steps) >= 2


def test_chief_of_staff_council_deliberation():
    """Test full Chief of Staff orchestration synthesizing all 4 minds into a unified council deliberation."""
    cos = ChiefOfStaff()
    delib = cos.deliberate("Should I pause LeetCode practice for 3 weeks to build a complex prototype?")

    assert isinstance(delib, ExecutiveCouncilDeliberation)
    assert delib.unified_verdict is not None
    assert len(delib.actionable_directives) >= 2
    assert "Executive Staff Council Deliberation" in delib.formatted_markdown
    assert "Investment Advisor" in delib.formatted_markdown
    assert "Devil's Advocate" in delib.formatted_markdown
    assert "Executive Coach" in delib.formatted_markdown
    assert "Operations Manager" in delib.formatted_markdown
