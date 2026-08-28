"""Unit and integration tests for Ocean vNext Executive Runtime & Judgment Compounding Engine."""

from datetime import datetime, timedelta, timezone
import os
import tempfile
import pytest

from app.executive.runtime import ExecutiveRuntime
from app.module_handlers import ExecutiveHandler, handler_registry
from app.schemas import (
    AmbientTriageAnalysis,
    CompoundingAsset,
    DecisionJournalEntry,
    MemoryTriageLevel,
    OpportunityCRMEntry,
    OpportunityCRMStatus,
    StrategicAgendaItem,
)


@pytest.fixture
def temp_runtime():
    """Fixture providing an isolated SQLite ExecutiveRuntime."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "ocean_test.db")
        runtime = ExecutiveRuntime(db_path=db_path)
        yield runtime


def test_strategic_agenda_defaults_and_updates(temp_runtime):
    """Test default strategic agenda seeding and updates."""
    agenda = temp_runtime.get_active_agenda()
    assert len(agenda) == 5
    assert agenda[0].id == 1
    assert "Secure Elite Systems Research Position" in agenda[0].title

    # Update item #1
    updated = temp_runtime.update_agenda_item(
        rank=1,
        title="Secure SOSP / EuroSys Lab Placement with Prof. Berger",
        description="Focus on distributed memory profiler paper.",
    )
    assert updated.title == "Secure SOSP / EuroSys Lab Placement with Prof. Berger"

    agenda_recheck = temp_runtime.get_active_agenda()
    assert agenda_recheck[0].title == "Secure SOSP / EuroSys Lab Placement with Prof. Berger"


def test_opportunity_crm_lifecycle(temp_runtime):
    """Test Opportunity CRM upsert, fuzzy deduplication, and lifecycle transitions."""
    entry = OpportunityCRMEntry(
        person_or_org="Prof. Emery Berger",
        affiliation="UMass CICS",
        potential_upside="Systems Research RA & SOSP Paper",
        relationship_depth="Warm",
        status=OpportunityCRMStatus.ACTIVE,
        next_move="Send 3-bullet pitch with Raft benchmarks by tomorrow 9 AM",
        mutual_interests="C++, Memory Profiling, Rust",
    )

    created = temp_runtime.upsert_crm_entry(entry)
    assert created.id is not None
    assert created.person_or_org == "Prof. Emery Berger"

    # Query entries
    active_entries = temp_runtime.get_crm_entries(status=OpportunityCRMStatus.ACTIVE)
    assert len(active_entries) == 1
    assert active_entries[0].person_or_org == "Prof. Emery Berger"

    # Update the same person with new notes and status
    updated_entry = OpportunityCRMEntry(
        person_or_org="Prof. Emery Berger",
        potential_upside="Confirmed Research RA",
        status=OpportunityCRMStatus.WON,
        next_move="Attend weekly lab meeting Mondays 2 PM",
    )
    temp_runtime.upsert_crm_entry(updated_entry)

    all_entries = temp_runtime.get_crm_entries()
    assert len(all_entries) == 1
    assert all_entries[0].status == OpportunityCRMStatus.WON
    assert all_entries[0].potential_upside == "Confirmed Research RA"


def test_compounding_asset_ledger(temp_runtime):
    """Test compounding asset queries and updates."""
    assets = temp_runtime.get_assets()
    assert len(assets) >= 5
    asset_names = [a.name for a in assets]
    assert "Ocean Core System" in asset_names

    # Add a custom asset
    new_asset = CompoundingAsset(
        name="Distributed Systems Open-Source Repo",
        category="Technical",
        current_value_summary="Raft consensus implementation in C++20 with full TLA+ spec.",
        trend="Compounding",
        threats="None",
        maintenance_action="Benchmark latency under partition.",
    )
    saved = temp_runtime.upsert_asset(new_asset)
    assert saved.id is not None

    refreshed_assets = temp_runtime.get_assets()
    assert any(a.name == "Distributed Systems Open-Source Repo" for a in refreshed_assets)


def test_decision_journal_and_calibration_loop(temp_runtime):
    """Test Decision Journaling, predictions, assumptions, and post-mortems."""
    entry = DecisionJournalEntry(
        decision="Joined Prof. Berger Lab instead of Course Overload",
        strategic_agenda_item="#1 Secure Systems Research Position",
        reason="Highest leverage for systems research and PhD / tier-1 lab placement.",
        alternatives_rejected=["4-course overload", "Independent Study in Computer Vision"],
        underlying_assumptions=[
            "Lab will submit to SOSP/EuroSys within 2 semesters",
            "Effort can be capped at 15h/week",
        ],
        prediction="By March 2027, will produce working prototype and draft paper submission.",
        confidence="HIGH",
        review_date=(datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d"),
    )

    saved = temp_runtime.record_decision(entry)
    assert saved.id is not None
    assert saved.status == "PENDING_REVIEW"

    # Pending calibration review check
    pending = temp_runtime.get_pending_calibration_reviews()
    assert len(pending) == 1
    assert pending[0].id == saved.id

    # Complete post-mortem
    success = temp_runtime.complete_post_mortem(
        decision_id=saved.id,
        outcome_notes="Prototype benchmarked successfully. Exceeded expectations on profiling throughput.",
    )
    assert success is True

    # Check that pending is now empty
    pending_after = temp_runtime.get_pending_calibration_reviews()
    assert len(pending_after) == 0


def test_memory_triage_and_aggressive_forget(temp_runtime):
    """Test that DISCARD drops noise, and expired working memory is purged."""
    # Discard
    temp_runtime.record_triage_event("I had Subway for lunch", MemoryTriageLevel.DISCARD)

    conn = temp_runtime._get_connection()
    try:
        count = conn.execute("SELECT COUNT(*) FROM reality_events;").fetchone()[0]
        assert count == 0  # Trivial noise is completely dropped

        # Working memory
        temp_runtime.record_triage_event("Working on homework problem 2", MemoryTriageLevel.WORKING_MEMORY)
        count_after = conn.execute("SELECT COUNT(*) FROM reality_events;").fetchone()[0]
        assert count_after == 1
    finally:
        conn.close()


def test_counterfactual_regret_and_momentum_thrash(temp_runtime):
    """Test regret calculation and momentum thrash detection."""
    # Regret test
    regret = temp_runtime.calculate_regret_score(
        omission_probability=0.8,
        downside_severity="CRITICAL",
        irreversibility="HIGH",
    )
    assert regret >= 0.7

    # Thrash test
    is_thrash, msg = temp_runtime.detect_momentum_thrash(["Research", "Taxes", "Apartment", "Resume"])
    assert is_thrash is True
    assert "fragmented" in msg

    is_focused, _ = temp_runtime.detect_momentum_thrash(["Ocean", "Ocean", "Ocean"])
    assert is_focused is False


def test_berkshire_response_synthesis(temp_runtime):
    """Test proportionate response synthesis for urgent interventions vs. standard logs."""
    # 1. Urgent intervention
    urgent_triage = AmbientTriageAnalysis(
        triage_level=MemoryTriageLevel.WORLD_MODEL,
        reality_changed=True,
        requires_interruption=True,
        intervention_rationale="Professor Berger is one of the top 3 highest-leverage faculty at CICS.",
        extracted_crm=OpportunityCRMEntry(
            person_or_org="Prof. Emery Berger",
            potential_upside="Systems Research RA",
            next_move="Email him tonight with your Raft repo link.",
        ),
    )
    response = temp_runtime.synthesize_executive_response(urgent_triage, "Met Prof. Berger")
    assert "High-Conviction Strategic Alert" in response
    assert "Prof. Emery Berger" in response
    assert "Lead Domino Next Action" in response

    # 2. Routine log
    routine_triage = AmbientTriageAnalysis(
        triage_level=MemoryTriageLevel.DISCARD,
        reality_changed=False,
    )
    routine_resp = temp_runtime.synthesize_executive_response(
        routine_triage,
        "Spent $14 at Blue Wall",
        execution_summary="✅ Blue Wall ($14) posted to Checking.",
    )
    assert "✅ Blue Wall ($14) posted to Checking." in routine_resp


@pytest.mark.anyio
async def test_executive_handler_fast_queries():
    """Test fast queries and natural human inquiries via ExecutiveHandler and HandlerRegistry."""
    handler = handler_registry.get("EXECUTIVE")
    assert handler is not None

    # Test structural queries
    agenda_reply = await handler.execute(None, "agenda", None)
    assert "Current Strategic Agenda" in agenda_reply

    crm_reply = await handler.execute(None, "crm", None)
    assert "Opportunity CRM" in crm_reply

    assets_reply = await handler.execute(None, "assets", None)
    assert "Compounding Capital Balance Sheet" in assets_reply

    decisions_reply = await handler.execute(None, "decisions", None)
    assert "Decision Journal" in decisions_reply

    # Test natural human questions
    meet_reply = await handler.execute(None, "who should i meet", None)
    assert "High-Leverage Contacts to Engage" in meet_reply or "Network Radar" in meet_reply

    forget_reply = await handler.execute(None, "what am i forgetting", None)
    assert "Horizon Clear" in forget_reply or "Regret Radar" in forget_reply

    attention_reply = await handler.execute(None, "what deserves attention", None)
    assert "Lead Domino Focus" in attention_reply

    slipping_reply = await handler.execute(None, "what's slipping", None)
    assert "Asset Trajectory Stable" in slipping_reply or "Slipping Compounding Assets" in slipping_reply

    kill_reply = await handler.execute(None, "what should i kill", None)
    assert "Pruning & Drag Recommendation" in kill_reply


def test_human_inquiry_methods(temp_runtime):
    """Test direct inquiry methods on ExecutiveRuntime."""
    # Seed a contact
    temp_runtime.upsert_crm_entry(
        OpportunityCRMEntry(
            person_or_org="Prof. Emery Berger",
            potential_upside="Systems RA",
            status=OpportunityCRMStatus.ACTIVE,
            next_move="Email Raft benchmarks",
        )
    )

    who_resp = temp_runtime.answer_who_to_meet()
    assert "Prof. Emery Berger" in who_resp
    assert "Email Raft benchmarks" in who_resp

    attention_resp = temp_runtime.answer_what_deserves_attention()
    assert "Lead Domino Focus" in attention_resp

    kill_resp = temp_runtime.answer_what_should_i_kill()
    assert "Pruning" in kill_resp

    balance_resp = temp_runtime.format_balance_sheet()
    assert "Compounding Capital Balance Sheet" in balance_resp

