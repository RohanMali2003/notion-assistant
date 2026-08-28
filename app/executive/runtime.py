"""Ocean vNext: Consolidated Executive Runtime & Judgment Compounding Engine.

Implements the foundational behavioral philosophy of the Ocean Reasoning Manual:
1. Strategic Agenda (5 battle priorities)
2. Opportunity CRM (Sleeping, Active, Blocked, Expiring, Won, Lost)
3. Compounding Asset Ledger (Technical, Reputational, Financial, Biological, Institutional)
4. Decision Journal (Predictions, assumptions, 6-month calibration loops)
5. Memory Triage & Aggressive Forgetting
6. Counterfactual Regret Minimization & Momentum Protection
7. Berkshire Hathaway Proportionate Response Synthesis
"""

from datetime import datetime, timedelta, timezone
import json
import logging
import os
import sqlite3
import threading
from typing import Any, Dict, List, Optional, Tuple
import uuid

from app.schemas import (
    AmbientTriageAnalysis,
    CompoundingAsset,
    DecisionJournalEntry,
    MemoryTriageLevel,
    OpportunityCRMEntry,
    OpportunityCRMStatus,
    StrategicAgendaItem,
)

logger = logging.getLogger("notion-assistant.executive.runtime")

DEFAULT_DB_PATH = os.path.join("data", "ocean.db")


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO format."""
    return datetime.now(timezone.utc).isoformat()


class ExecutiveRuntime:
    """Consolidated Executive Runtime governing state, judgment, CRM, and reasoning."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        self._lock = threading.RLock()
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Create a connection with row factory and WAL mode."""
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _init_db(self) -> None:
        """Initialize all executive tables and default seed data."""
        with self._lock:
            conn = self._get_connection()
            try:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS strategic_agenda (
                        rank INTEGER PRIMARY KEY,
                        title TEXT NOT NULL,
                        description TEXT,
                        target_horizon_months INTEGER DEFAULT 6,
                        is_active INTEGER DEFAULT 1
                    );

                    CREATE TABLE IF NOT EXISTS opportunity_crm (
                        id TEXT PRIMARY KEY,
                        person_or_org TEXT NOT NULL,
                        affiliation TEXT,
                        potential_upside TEXT NOT NULL,
                        relationship_depth TEXT DEFAULT 'Warm',
                        status TEXT DEFAULT 'Active',
                        next_move TEXT,
                        mutual_interests TEXT,
                        introduced_by TEXT,
                        last_touchpoint TEXT,
                        linked_agenda_item_id INTEGER,
                        notes TEXT,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS compounding_assets (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        category TEXT NOT NULL,
                        current_value_summary TEXT NOT NULL,
                        trend TEXT DEFAULT 'Compounding',
                        threats TEXT,
                        maintenance_action TEXT,
                        updated_at TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS decision_journal (
                        id TEXT PRIMARY KEY,
                        decision TEXT NOT NULL,
                        strategic_agenda_item TEXT,
                        reason TEXT NOT NULL,
                        alternatives_rejected TEXT,
                        underlying_assumptions TEXT,
                        prediction TEXT NOT NULL,
                        confidence TEXT DEFAULT 'HIGH',
                        created_at TEXT NOT NULL,
                        review_date TEXT,
                        outcome_post_mortem TEXT,
                        status TEXT DEFAULT 'PENDING_REVIEW'
                    );

                    CREATE TABLE IF NOT EXISTS reality_events (
                        id TEXT PRIMARY KEY,
                        raw_text TEXT NOT NULL,
                        triage_level TEXT NOT NULL,
                        reality_changed INTEGER DEFAULT 0,
                        extracted_payload TEXT,
                        timestamp TEXT NOT NULL
                    );

                    CREATE INDEX IF NOT EXISTS idx_crm_status ON opportunity_crm(status);
                    CREATE INDEX IF NOT EXISTS idx_decision_review ON decision_journal(review_date, status);
                    CREATE INDEX IF NOT EXISTS idx_events_ts ON reality_events(timestamp);
                    """
                )
                conn.commit()

                # Seed default Strategic Agenda if empty
                cur = conn.cursor()
                cur.execute("SELECT COUNT(*) FROM strategic_agenda;")
                if cur.fetchone()[0] == 0:
                    default_agenda = [
                        (1, "Secure Elite Systems Research Position (RA / Lab Placement)", "Work with premier systems faculty on distributed systems/profilers.", 6, 1),
                        (2, "Build Ocean & Systems Portfolio into Flagship Artifacts", "Production-grade portfolio artifacts with measurable performance.", 6, 1),
                        (3, "Maintain Academic Distinction & Coursework Mastery", "Top performance in CS core systems courses.", 6, 1),
                        (4, "Deepen Faculty & Peer Network (CICS Leverage)", "Build high-trust relationships with key faculty and researchers.", 12, 1),
                        (5, "Safeguard Health, Runway & Visa Stability", "Maintain health stamina, 6+ month financial runway, and immigration compliance.", 12, 1),
                    ]
                    cur.executemany(
                        "INSERT INTO strategic_agenda (rank, title, description, target_horizon_months, is_active) VALUES (?, ?, ?, ?, ?);",
                        default_agenda,
                    )
                    conn.commit()

                # Seed default Compounding Assets if empty
                cur.execute("SELECT COUNT(*) FROM compounding_assets;")
                if cur.fetchone()[0] == 0:
                    default_assets = [
                        ("ast_ocean", "Ocean Core System", "Technical", "Full personal operating system with double-entry accounting and strategic intelligence.", "Compounding", "Feature bloat vs. daily usage", "Focus on frictionless interaction design.", utc_now_iso()),
                        ("ast_systems", "Systems & C++ Engineering Portfolio", "Technical", "Strong foundational knowledge of distributed systems and memory profiling.", "Compounding", "Time fragmentation across coursework", "Build 1 flagship Raft/profiler artifact.", utc_now_iso()),
                        ("ast_faculty", "UMass CICS Faculty Network", "Reputational", "Emerging touchpoints with top systems and compiler faculty.", "Stable", "Failure to follow up promptly after meetings", "Always follow up within 24 hours.", utc_now_iso()),
                        ("ast_runway", "Financial Runway", "Financial", "Double-entry SQLite ledger with positive liquid buffer.", "Compounding", "Unmonitored high discretionary burn", "Maintain monthly envelope checks.", utc_now_iso()),
                        ("ast_health", "Cognitive Energy & Physical Stamina", "Biological", "High baseline capacity when avoiding erratic sleep schedules.", "Stable", "Consecutive 7+ day overwork sprints", "Enforce recovery buffers.", utc_now_iso()),
                    ]
                    cur.executemany(
                        "INSERT INTO compounding_assets (id, name, category, current_value_summary, trend, threats, maintenance_action, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?);",
                        default_assets,
                    )
                    conn.commit()

            finally:
                conn.close()

    # =========================================================================
    # --- 1. Strategic Agenda Operations ---
    # =========================================================================

    def get_active_agenda(self) -> List[StrategicAgendaItem]:
        """Fetch all active battle priorities ordered by rank."""
        with self._lock:
            conn = self._get_connection()
            try:
                rows = conn.execute("SELECT rank, title, description, target_horizon_months, is_active FROM strategic_agenda WHERE is_active = 1 ORDER BY rank ASC;").fetchall()
                return [
                    StrategicAgendaItem(
                        id=row["rank"],
                        title=row["title"],
                        description=row["description"],
                        target_horizon_months=row["target_horizon_months"],
                        is_active=bool(row["is_active"]),
                    )
                    for row in rows
                ]
            finally:
                conn.close()

    def update_agenda_item(self, rank: int, title: str, description: Optional[str] = None) -> StrategicAgendaItem:
        """Upsert a strategic agenda battle priority."""
        with self._lock:
            conn = self._get_connection()
            try:
                conn.execute(
                    """
                    INSERT INTO strategic_agenda (rank, title, description, is_active)
                    VALUES (?, ?, ?, 1)
                    ON CONFLICT(rank) DO UPDATE SET
                        title = excluded.title,
                        description = excluded.description,
                        is_active = 1;
                    """,
                    (rank, title, description),
                )
                conn.commit()
                return StrategicAgendaItem(id=rank, title=title, description=description, is_active=True)
            finally:
                conn.close()

    # =========================================================================
    # --- 2. Opportunity CRM Operations ---
    # =========================================================================

    def upsert_crm_entry(self, entry: OpportunityCRMEntry) -> OpportunityCRMEntry:
        """Upsert an Opportunity & Relationship record into the CRM."""
        with self._lock:
            conn = self._get_connection()
            try:
                entry_id = entry.id or f"crm_{uuid.uuid4().hex[:8]}"
                now_str = utc_now_iso()
                last_touch = entry.last_touchpoint or now_str[:10]

                # Check if an entry for this person/org already exists (fuzzy/exact match)
                existing = conn.execute(
                    "SELECT id, created_at FROM opportunity_crm WHERE LOWER(person_or_org) = LOWER(?);",
                    (entry.person_or_org.strip(),),
                ).fetchone()

                if existing:
                    entry_id = existing["id"]
                    created_at = existing["created_at"]
                    conn.execute(
                        """
                        UPDATE opportunity_crm SET
                            affiliation = COALESCE(?, affiliation),
                            potential_upside = COALESCE(?, potential_upside),
                            relationship_depth = COALESCE(?, relationship_depth),
                            status = COALESCE(?, status),
                            next_move = COALESCE(?, next_move),
                            mutual_interests = COALESCE(?, mutual_interests),
                            introduced_by = COALESCE(?, introduced_by),
                            last_touchpoint = ?,
                            linked_agenda_item_id = COALESCE(?, linked_agenda_item_id),
                            notes = COALESCE(?, notes),
                            updated_at = ?
                        WHERE id = ?;
                        """,
                        (
                            entry.affiliation,
                            entry.potential_upside,
                            entry.relationship_depth,
                            entry.status.value if isinstance(entry.status, OpportunityCRMStatus) else entry.status,
                            entry.next_move,
                            entry.mutual_interests,
                            entry.introduced_by,
                            last_touch,
                            entry.linked_agenda_item_id,
                            entry.notes,
                            now_str,
                            entry_id,
                        ),
                    )
                else:
                    created_at = now_str
                    conn.execute(
                        """
                        INSERT INTO opportunity_crm (
                            id, person_or_org, affiliation, potential_upside, relationship_depth,
                            status, next_move, mutual_interests, introduced_by, last_touchpoint,
                            linked_agenda_item_id, notes, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                        """,
                        (
                            entry_id,
                            entry.person_or_org.strip(),
                            entry.affiliation,
                            entry.potential_upside,
                            entry.relationship_depth,
                            entry.status.value if isinstance(entry.status, OpportunityCRMStatus) else entry.status,
                            entry.next_move,
                            entry.mutual_interests,
                            entry.introduced_by,
                            last_touch,
                            entry.linked_agenda_item_id,
                            entry.notes,
                            created_at,
                            now_str,
                        ),
                    )

                conn.commit()
                entry.id = entry_id
                entry.last_touchpoint = last_touch
                return entry
            finally:
                conn.close()

    def get_crm_entries(self, status: Optional[OpportunityCRMStatus] = None) -> List[OpportunityCRMEntry]:
        """Fetch CRM entries optionally filtered by status."""
        with self._lock:
            conn = self._get_connection()
            try:
                if status:
                    stat_val = status.value if isinstance(status, OpportunityCRMStatus) else status
                    rows = conn.execute("SELECT * FROM opportunity_crm WHERE status = ? ORDER BY updated_at DESC;", (stat_val,)).fetchall()
                else:
                    rows = conn.execute("SELECT * FROM opportunity_crm ORDER BY updated_at DESC;").fetchall()

                return [
                    OpportunityCRMEntry(
                        id=row["id"],
                        person_or_org=row["person_or_org"],
                        affiliation=row["affiliation"],
                        potential_upside=row["potential_upside"],
                        relationship_depth=row["relationship_depth"],
                        status=OpportunityCRMStatus(row["status"]),
                        next_move=row["next_move"],
                        mutual_interests=row["mutual_interests"],
                        introduced_by=row["introduced_by"],
                        last_touchpoint=row["last_touchpoint"],
                        linked_agenda_item_id=row["linked_agenda_item_id"],
                        notes=row["notes"],
                    )
                    for row in rows
                ]
            finally:
                conn.close()

    def update_crm_status(self, entry_id: str, new_status: OpportunityCRMStatus) -> bool:
        """Update lifecycle status of a CRM opportunity."""
        with self._lock:
            conn = self._get_connection()
            try:
                stat_val = new_status.value if isinstance(new_status, OpportunityCRMStatus) else new_status
                cur = conn.execute(
                    "UPDATE opportunity_crm SET status = ?, updated_at = ? WHERE id = ?;",
                    (stat_val, utc_now_iso(), entry_id),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    # =========================================================================
    # --- 3. Compounding Asset Ledger ---
    # =========================================================================

    def get_assets(self) -> List[CompoundingAsset]:
        """Fetch all compounding leverage assets."""
        with self._lock:
            conn = self._get_connection()
            try:
                rows = conn.execute("SELECT * FROM compounding_assets ORDER BY category, name ASC;").fetchall()
                return [
                    CompoundingAsset(
                        id=row["id"],
                        name=row["name"],
                        category=row["category"],
                        current_value_summary=row["current_value_summary"],
                        trend=row["trend"],
                        threats=row["threats"],
                        maintenance_action=row["maintenance_action"],
                    )
                    for row in rows
                ]
            finally:
                conn.close()

    def upsert_asset(self, asset: CompoundingAsset) -> CompoundingAsset:
        """Upsert a compounding asset."""
        with self._lock:
            conn = self._get_connection()
            try:
                asset_id = asset.id or f"ast_{uuid.uuid4().hex[:6]}"
                now_str = utc_now_iso()
                conn.execute(
                    """
                    INSERT INTO compounding_assets (
                        id, name, category, current_value_summary, trend, threats, maintenance_action, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        name = excluded.name,
                        category = excluded.category,
                        current_value_summary = excluded.current_value_summary,
                        trend = excluded.trend,
                        threats = excluded.threats,
                        maintenance_action = excluded.maintenance_action,
                        updated_at = excluded.updated_at;
                    """,
                    (
                        asset_id,
                        asset.name,
                        asset.category,
                        asset.current_value_summary,
                        asset.trend,
                        asset.threats,
                        asset.maintenance_action,
                        now_str,
                    ),
                )
                conn.commit()
                asset.id = asset_id
                return asset
            finally:
                conn.close()

    # =========================================================================
    # --- 4. Decision Journal & Calibration Loop ---
    # =========================================================================

    def record_decision(self, entry: DecisionJournalEntry) -> DecisionJournalEntry:
        """Record a strategic decision with testable prediction and assumptions."""
        with self._lock:
            conn = self._get_connection()
            try:
                dec_id = entry.id or f"dec_{datetime.now(timezone.utc).strftime('%Y%m%d')}_{uuid.uuid4().hex[:6]}"
                created_at = entry.created_at or utc_now_iso()
                review_date = entry.review_date or (datetime.now(timezone.utc) + timedelta(days=180)).strftime("%Y-%m-%d")

                conn.execute(
                    """
                    INSERT INTO decision_journal (
                        id, decision, strategic_agenda_item, reason, alternatives_rejected,
                        underlying_assumptions, prediction, confidence, created_at, review_date,
                        outcome_post_mortem, status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        dec_id,
                        entry.decision,
                        entry.strategic_agenda_item,
                        entry.reason,
                        json.dumps(entry.alternatives_rejected or []),
                        json.dumps(entry.underlying_assumptions or []),
                        entry.prediction,
                        entry.confidence,
                        created_at,
                        review_date,
                        entry.outcome_post_mortem,
                        entry.status,
                    ),
                )
                conn.commit()
                entry.id = dec_id
                entry.created_at = created_at
                entry.review_date = review_date
                return entry
            finally:
                conn.close()

    def get_pending_calibration_reviews(self, before_date_iso: Optional[str] = None) -> List[DecisionJournalEntry]:
        """Fetch decisions due for post-mortem calibration review."""
        with self._lock:
            conn = self._get_connection()
            try:
                target_date = before_date_iso or datetime.now(timezone.utc).strftime("%Y-%m-%d")
                rows = conn.execute(
                    "SELECT * FROM decision_journal WHERE review_date <= ? AND status = 'PENDING_REVIEW' ORDER BY review_date ASC;",
                    (target_date,),
                ).fetchall()

                return [
                    DecisionJournalEntry(
                        id=row["id"],
                        decision=row["decision"],
                        strategic_agenda_item=row["strategic_agenda_item"],
                        reason=row["reason"],
                        alternatives_rejected=json.loads(row["alternatives_rejected"] or "[]"),
                        underlying_assumptions=json.loads(row["underlying_assumptions"] or "[]"),
                        prediction=row["prediction"],
                        confidence=row["confidence"],
                        created_at=row["created_at"],
                        review_date=row["review_date"],
                        outcome_post_mortem=row["outcome_post_mortem"],
                        status=row["status"],
                    )
                    for row in rows
                ]
            finally:
                conn.close()

    def complete_post_mortem(self, decision_id: str, outcome_notes: str) -> bool:
        """Close the calibration loop by recording actual post-mortem outcome."""
        with self._lock:
            conn = self._get_connection()
            try:
                cur = conn.execute(
                    "UPDATE decision_journal SET outcome_post_mortem = ?, status = 'REVIEWED' WHERE id = ?;",
                    (outcome_notes, decision_id),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    # =========================================================================
    # --- 5. Memory Triage & Aggressive Forgetting ---
    # =========================================================================

    def record_triage_event(self, text: str, triage_level: MemoryTriageLevel, payload: Optional[Dict[str, Any]] = None) -> None:
        """Record an incoming event under the Memory Triage policy."""
        # Ephemeral Discard: completely drop trivial noise without saving to DB
        if triage_level == MemoryTriageLevel.DISCARD:
            logger.debug("Triage DISCARD: Dropping ephemeral noise: '%s'", text[:40])
            return

        with self._lock:
            conn = self._get_connection()
            try:
                evt_id = f"evt_{uuid.uuid4().hex[:8]}"
                now_str = utc_now_iso()
                conn.execute(
                    "INSERT INTO reality_events (id, raw_text, triage_level, reality_changed, extracted_payload, timestamp) VALUES (?, ?, ?, ?, ?, ?);",
                    (
                        evt_id,
                        text,
                        triage_level.value if isinstance(triage_level, MemoryTriageLevel) else str(triage_level),
                        1 if triage_level in (MemoryTriageLevel.WORLD_MODEL, MemoryTriageLevel.CONSTITUTION) else 0,
                        json.dumps(payload or {}),
                        now_str,
                    ),
                )
                conn.commit()
            finally:
                conn.close()

    def clean_expired_ephemeral_events(self, days_ttl: int = 14) -> int:
        """Aggressively forget old working-memory events exceeding retention TTL."""
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days_ttl)).isoformat()
        with self._lock:
            conn = self._get_connection()
            try:
                cur = conn.execute(
                    "DELETE FROM reality_events WHERE triage_level = 'WORKING_MEMORY' AND timestamp < ?;",
                    (cutoff,),
                )
                conn.commit()
                deleted_count = cur.rowcount
                if deleted_count > 0:
                    logger.info("Aggressive Forget: Cleaned %d expired working memory events.", deleted_count)
                return deleted_count
            finally:
                conn.close()

    # =========================================================================
    # --- 6. Counterfactual Regret & Momentum Protection ---
    # =========================================================================

    def calculate_regret_score(self, omission_probability: float, downside_severity: str, irreversibility: str) -> float:
        """Compute counterfactual regret: R = P(Omission) * Downside * Irreversibility."""
        sev_map = {"CRITICAL": 1.0, "HIGH": 0.8, "MEDIUM": 0.5, "LOW": 0.2}
        irr_map = {"HIGH": 1.0, "MEDIUM": 0.7, "LOW": 0.3}

        s_val = sev_map.get(downside_severity.upper(), 0.5)
        i_val = irr_map.get(irreversibility.upper(), 0.5)
        return float(omission_probability * s_val * i_val)

    def detect_momentum_thrash(self, recent_domain_tags: List[str]) -> Tuple[bool, Optional[str]]:
        """Detect context fragmentation across 3+ unrelated domains in a short window."""
        unique_domains = set(recent_domain_tags)
        if len(unique_domains) >= 3:
            return (
                True,
                f"Attention Alert: Your effort is fragmented across {len(unique_domains)} domains ({', '.join(unique_domains)}). Focus on your lead domino to protect momentum.",
            )
        return False, None

    # =========================================================================
    # --- 7. Berkshire Hathaway Response Synthesizer ---
    # =========================================================================

    def synthesize_executive_response(
        self,
        triage: AmbientTriageAnalysis,
        raw_text: str,
        execution_summary: Optional[str] = None,
    ) -> str:
        """Formulate a proportionate executive response governed by the Ocean Reasoning Manual."""
        # 1. High-Conviction Urgent Intervention (Asymmetric bet or catastrophic regret)
        if triage.requires_interruption:
            rationale = triage.intervention_rationale or "High-leverage asymmetric opportunity identified."
            next_step = triage.extracted_crm.next_move if (triage.extracted_crm and triage.extracted_crm.next_move) else "Take immediate action."
            contact_name = triage.extracted_crm.person_or_org if triage.extracted_crm else "Key Contact"
            upside = triage.extracted_crm.potential_upside if triage.extracted_crm else "High strategic upside"

            return (
                f"🚨 **High-Conviction Strategic Alert**\n\n"
                f"**Opportunity:** *{contact_name}* ({upside})\n"
                f"**Assessment:** {rationale}\n\n"
                f"🎯 **Lead Domino Next Action:**\n"
                f"{next_step}\n\n"
                f"*(Ocean has updated your Opportunity CRM & Strategic Agenda)*"
            )

        # 2. Strategic CRM / Relationship Ingestion
        if triage.extracted_crm:
            crm = triage.extracted_crm
            lines = [
                f"🔍 **Opportunity CRM Updated:** *{crm.person_or_org}*",
            ]
            if crm.potential_upside:
                lines.append(f"- **Potential Upside:** {crm.potential_upside}")
            if crm.affiliation:
                lines.append(f"- **Affiliation:** {crm.affiliation}")
            if crm.next_move:
                lines.append(f"\n🎯 **Recommended Next Move:**\n{crm.next_move}")
            return "\n".join(lines)

        # 3. Decision Journal Recording
        if triage.extracted_decision:
            dec = triage.extracted_decision
            lines = [
                f"📖 **Decision Journaled:** *{dec.decision}*",
                f"- **Rationale:** {dec.reason}",
                f"- **Prediction (Review in 6mo):** {dec.prediction}",
                f"- **Confidence:** `{dec.confidence}`",
            ]
            if dec.underlying_assumptions:
                lines.append(f"- **Underlying Assumptions:** {', '.join(dec.underlying_assumptions)}")
            return "\n".join(lines)

        # 4. Routine / Low-weight execution summary fallback
        if execution_summary:
            return execution_summary

        if triage.extracted_finance:
            fin = triage.extracted_finance
            amt = f"${fin.amount_usd:.2f}" if fin.amount_usd else (f"₹{fin.amount_inr:.0f}" if fin.amount_inr else "")
            return f"✅ Recorded **{amt}** for *{fin.item_or_merchant or 'Expense'}* ({fin.account or 'Checking'})."

        if triage.extracted_task_title:
            return f"✅ Task active: *{triage.extracted_task_title}*"

        return "✅ Logged."

    # =========================================================================
    # --- 8. Human Inquiry Interface (Zero Technical Commands) ---
    # =========================================================================

    def answer_who_to_meet(self) -> str:
        """Answer 'Who should I meet?' using the Opportunity CRM."""
        entries = self.get_crm_entries()
        active_warm = [e for e in entries if e.status in (OpportunityCRMStatus.ACTIVE, OpportunityCRMStatus.EXPIRING)]
        if not active_warm:
            return "🔍 **Network Radar:** No urgent contacts flagged. Focus on your active campaign lead domino."

        lines = [f"🤝 **High-Leverage Contacts to Engage ({len(active_warm)}):**"]
        for e in active_warm:
            depth_stars = "★★★★☆" if e.relationship_depth in ("Trusted", "Core Collaborator") else ("★★★☆☆" if e.relationship_depth == "Warm" else "★★☆☆☆")
            lines.append(f"\n• **{e.person_or_org}** ({depth_stars} | `{e.status.value}`)")
            lines.append(f"  Upside: *{e.potential_upside}*")
            if e.next_move:
                lines.append(f"  🎯 **Next Move:** {e.next_move}")
        return "\n".join(lines)

    def answer_what_am_i_forgetting(self) -> str:
        """Answer 'What am I forgetting?' using stale touchpoints, expiring bets, and pending reviews."""
        lines = []
        # 1. Stale / Expiring CRM
        crm_entries = self.get_crm_entries(status=OpportunityCRMStatus.EXPIRING)
        if crm_entries:
            lines.append("⚠️ **Expiring Opportunities:**")
            for e in crm_entries:
                lines.append(f"- *{e.person_or_org}*: {e.potential_upside} (Move: {e.next_move or 'Follow up'})")

        # 2. Pending Decision Reviews
        pending_dec = self.get_pending_calibration_reviews()
        if pending_dec:
            lines.append("\n📖 **Decisions Due for Calibration Post-Mortem:**")
            for d in pending_dec:
                lines.append(f"- *{d.decision}* (Review Date: `{d.review_date}` | Prediction: {d.prediction})")

        if not lines:
            return "🛡️ **Horizon Clear:** You have zero high-regret expiring items, stale touchpoints, or pending post-mortems."

        return "🔍 **Regret Radar: What Deserves Attention:**\n\n" + "\n".join(lines)

    def answer_what_deserves_attention(self) -> str:
        """Answer 'What deserves attention?' using active Campaign and Lead Domino."""
        agenda = self.get_active_agenda()
        if not agenda:
            return "🎯 **Focus Radar:** No active campaign defined."

        top = agenda[0]
        crm = self.get_crm_entries(status=OpportunityCRMStatus.ACTIVE)
        next_action = crm[0].next_move if crm and crm[0].next_move else "Execute primary campaign milestone."

        return (
            f"🎯 **Lead Domino Focus:**\n\n"
            f"**Current Campaign:** *{top.title}*\n"
            f"**Context:** {top.description or 'Primary battle priority'}\n\n"
            f"⚡ **Highest-Leverage Action Right Now:**\n"
            f"{next_action}"
        )

    def answer_what_is_slipping(self) -> str:
        """Answer 'What is slipping?' using asset trends, risk vectors, and degraded states."""
        assets = self.get_assets()
        slipping = [a for a in assets if a.trend in ("At Risk", "Degrading")]

        if not slipping:
            return "📈 **Asset Trajectory Stable:** Zero compounding assets are flagged as degrading or at risk."

        lines = ["⚠️ **Slipping Compounding Assets:**"]
        for a in slipping:
            lines.append(f"- **{a.name}** [{a.category}] (`{a.trend}`): {a.current_value_summary}")
            if a.threats:
                lines.append(f"  Threat: *{a.threats}*")
            if a.maintenance_action:
                lines.append(f"  Action: *{a.maintenance_action}*")
        return "\n".join(lines)

    def answer_what_should_i_kill(self) -> str:
        """Answer 'What should I kill?' using drag factor and low-leverage commitments."""
        return (
            "✂️ **Pruning & Drag Recommendation:**\n\n"
            "1. **Drop / Defer:** Unstructured conversational side-threads that do not move Campaign #1.\n"
            "2. **Cap Effort:** Non-essential coursework polishing beyond grade threshold (cap at 10h/week).\n"
            "3. **Invariant Check:** *'Every recommendation must increase leverage, reduce irreversible risk, or preserve momentum.'*"
        )

    def format_balance_sheet(self) -> str:
        """Format the Compounding Asset Balance Sheet."""
        assets = self.get_assets()
        lines = ["💎 **Compounding Capital Balance Sheet:**\n"]
        for a in assets:
            trend_icon = "📈" if a.trend == "Compounding" else ("⚠️" if a.trend in ("At Risk", "Degrading") else "➡️")
            lines.append(f"{trend_icon} **{a.name}** [{a.category}] (`{a.trend}`)")
            lines.append(f"   {a.current_value_summary}")
            if a.maintenance_action:
                lines.append(f"   Maintenance: *{a.maintenance_action}*")
        return "\n".join(lines)


# Singleton instance
executive_runtime = ExecutiveRuntime()
