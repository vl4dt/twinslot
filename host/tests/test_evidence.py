from __future__ import annotations

import io
import json
import tarfile
from pathlib import Path

import pytest

from twinslot_host.evidence import EvidenceError, parse_evidence, validate_summary


def good_summary() -> dict:
    return {
        "device": "twinslot-demo",
        "active_slot": "B",
        "active_version": "2.0.0",
        "trial_slot": None,
        "journal_records": 42,
        "status": "healthy",
        "generated": "2026-12-14T10:00:00Z",
    }


def write_tar(path: Path, members: dict[str, bytes]) -> Path:
    with tarfile.open(path, "w") as tar:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return path


def good_members() -> dict[str, bytes]:
    return {
        "summary.json": json.dumps(good_summary()).encode(),
        "journal.log": b"TSJ1" + b"\x00" * 124,
        "state.a": b"TSS1" + b"\x00" * 60,
        "state.b": b"TSS1" + b"\x00" * 60,
        "slots/A.sha512": b"a" * 128 + b"  A\n",
        "slots/B.sha512": b"b" * 128 + b"  B\n",
    }


def test_validate_summary_accepts_good() -> None:
    validate_summary(good_summary())


def test_validate_summary_rejects_missing_key() -> None:
    s = good_summary()
    del s["journal_records"]
    with pytest.raises(EvidenceError):
        validate_summary(s)


def test_validate_summary_rejects_bad_status_and_slot() -> None:
    s = good_summary()
    s["status"] = "fine"
    with pytest.raises(EvidenceError):
        validate_summary(s)
    s = good_summary()
    s["active_slot"] = "C"
    with pytest.raises(EvidenceError):
        validate_summary(s)


def test_parse_evidence_returns_summary(tmp_path: Path) -> None:
    path = write_tar(tmp_path / "evidence.tar", good_members())
    assert parse_evidence(path) == good_summary()


def test_parse_evidence_rejects_missing_member(tmp_path: Path) -> None:
    members = good_members()
    del members["state.b"]
    path = write_tar(tmp_path / "evidence.tar", members)
    with pytest.raises(EvidenceError):
        parse_evidence(path)


def test_parse_evidence_rejects_invalid_json(tmp_path: Path) -> None:
    members = good_members()
    members["summary.json"] = b"{not json"
    path = write_tar(tmp_path / "evidence.tar", members)
    with pytest.raises(EvidenceError):
        parse_evidence(path)
