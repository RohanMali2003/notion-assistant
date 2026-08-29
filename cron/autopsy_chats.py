"""Standalone Automated WhatsApp & Telegram Chat Autopsy Script.

Scans SQLite conversation replays for turns with errors, tool retries,
or user corrections, and writes structured regression test cases into `graveyard/`.

Usage:
    python -m cron.autopsy_chats
    python cron/autopsy_chats.py --limit 50
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.graveyard_collector import auto_record_graveyard_incident, detect_friction_or_failure
from app.core.replay import replay_store

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("ocean.cron.autopsy")


def run_chat_autopsy(limit: int = 50) -> int:
    """Scan recent replays and export friction turns to graveyard/."""
    logger.info("Starting automated chat autopsy (scanning last %d turns)...", limit)
    replays = replay_store.get_recent_replays(limit=limit)
    if not replays:
        logger.info("No replays found in database.")
        return 0

    incidents_recorded = 0
    for replay in replays:
        reason = detect_friction_or_failure(
            user_text=replay.user_message,
            status=replay.status,
            tool_calls=replay.tool_calls,
            final_response=replay.final_response,
        )
        if reason:
            path = auto_record_graveyard_incident(replay=replay, failure_reason=reason)
            if path:
                logger.info("Recorded incident [%s]: %s -> %s", replay.turn_id, reason, path)
                incidents_recorded += 1

    logger.info("Autopsy complete. %d incidents archived to graveyard/.", incidents_recorded)
    return incidents_recorded


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automated Chat Autopsy")
    parser.add_argument("--limit", type=int, default=50, help="Number of turns to scan")
    args = parser.parse_args()
    run_chat_autopsy(limit=args.limit)
