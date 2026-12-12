"""Evidence bundle validation (SPEC FR-9, FORMATS §6).

`otactl evidence` writes a tar on the target. This module validates the tar
on the host so the demo and CI can assert its contents.
"""

from __future__ import annotations

import json
import tarfile
from pathlib import Path

REQUIRED_MEMBERS = {
    "summary.json",
    "journal.log",
    "state.a",
    "state.b",
    "slots/A.sha512",
    "slots/B.sha512",
}
SUMMARY_KEYS = {
    "device",
    "active_slot",
    "active_version",
    "trial_slot",
    "journal_records",
    "status",
    "generated",
}
VALID_STATUS = {"healthy", "rollback", "recovery"}


class EvidenceError(Exception):
    pass


def validate_summary(summary: dict) -> None:
    """Raise EvidenceError unless summary matches the SPEC/FORMATS schema."""
    raise NotImplementedError("T20: implement validate_summary")


def parse_evidence(path: Path) -> dict:
    """Validate an evidence tar and return its parsed summary.json.

    Raises EvidenceError if the tar is unreadable, a required member is
    missing, or summary validation fails.
    """
    raise NotImplementedError("T20: implement parse_evidence")
