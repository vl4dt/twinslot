from __future__ import annotations

from pathlib import Path

import pytest

from twinslot_host.fleet import (
    HostResult,
    LocalTransport,
    format_status_table,
    plan_rollout,
    rollout,
)


def test_plan_rollout_canary_first() -> None:
    assert plan_rollout(["pi1", "pi2", "pi3"], canary="pi2") == ["pi2", "pi1", "pi3"]


def test_plan_rollout_without_canary_keeps_order() -> None:
    assert plan_rollout(["pi1", "pi2"]) == ["pi1", "pi2"]


def test_plan_rollout_rejects_duplicates_and_unknown_canary() -> None:
    with pytest.raises(ValueError):
        plan_rollout(["pi1", "pi1"])
    with pytest.raises(ValueError):
        plan_rollout(["pi1"], canary="pi9")
    with pytest.raises(ValueError):
        plan_rollout([])


def test_rollout_success_visits_all_hosts(tmp_path: Path) -> None:
    bundle = tmp_path / "2.0.0.tsb"
    bundle.write_bytes(b"bundle")
    transport = LocalTransport()
    results = rollout(bundle, ["pi1", "pi2"], transport, canary="pi1")
    assert [r.host for r in results] == ["pi1", "pi2"]
    assert all(r.ok for r in results)
    assert ("pi1", "copy") in transport.calls
    assert ("pi2", "run") in transport.calls


def test_rollout_stops_after_failure(tmp_path: Path) -> None:
    bundle = tmp_path / "2.0.0.tsb"
    bundle.write_bytes(b"bundle")
    transport = LocalTransport(fail_hosts={"pi2"})
    results = rollout(bundle, ["pi1", "pi2", "pi3"], transport)
    assert [r.host for r in results] == ["pi1", "pi2"]
    assert results[0].ok and not results[1].ok
    assert ("pi3", "copy") not in transport.calls


def test_rollout_canary_failure_blocks_fleet(tmp_path: Path) -> None:
    bundle = tmp_path / "2.0.0.tsb"
    bundle.write_bytes(b"bundle")
    transport = LocalTransport(fail_hosts={"pi2"})
    results = rollout(bundle, ["pi1", "pi2", "pi3"], transport, canary="pi2")
    assert [r.host for r in results] == ["pi2"]
    assert not results[0].ok
    assert ("pi1", "copy") not in transport.calls


def test_rollout_uses_expected_remote_commands(tmp_path: Path) -> None:
    bundle = tmp_path / "2.0.0.tsb"
    bundle.write_bytes(b"bundle")
    transport = LocalTransport()
    rollout(bundle, ["pi1"], transport)
    assert transport.files[("pi1", "/data/twinslot/inbox/2.0.0.tsb")] == bundle
    assert transport.commands[("pi1", 0)] == [
        "otactl",
        "update",
        "/data/twinslot/inbox/2.0.0.tsb",
        "--wait",
    ]


def test_status_table_contains_columns_and_rows() -> None:
    text = format_status_table(
        [
            {"host": "pi1", "version": "2.0.0", "slot": "B", "healthy": True},
            {"host": "pi2", "version": "1.0.0", "slot": "A", "healthy": False},
        ]
    )
    assert "HOST" in text.upper()
    assert "VERSION" in text.upper()
    assert "pi1" in text and "2.0.0" in text
    assert "pi2" in text and "1.0.0" in text
    assert isinstance(HostResult("pi1", True, "done"), HostResult)
