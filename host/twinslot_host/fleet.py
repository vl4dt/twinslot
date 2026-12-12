"""Fleet rollout planning over an abstract transport (ADR-006).

No cloud server in v1: SshTransport shells out to scp/ssh, LocalTransport is
used by tests. Tests never touch the network.
"""

from __future__ import annotations

import posixpath
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class Transport(Protocol):
    def copy(self, host: str, local_path: Path, remote_path: str) -> None: ...
    def run(self, host: str, argv: list[str]) -> tuple[int, str]: ...


@dataclass
class HostResult:
    host: str
    ok: bool
    stage: str
    message: str = ""


class SshTransport:
    """Real transport. Uses argument lists only, never shell=True."""

    def __init__(self, user: str = "qnxuser", port: int = 22) -> None:
        self.user = user
        self.port = port

    def _target(self, host: str) -> str:
        return f"{self.user}@{host}"

    def copy(self, host: str, local_path: Path, remote_path: str) -> None:
        raise NotImplementedError("T19: implement SshTransport.copy")

    def run(self, host: str, argv: list[str]) -> tuple[int, str]:
        raise NotImplementedError("T19: implement SshTransport.run")


class LocalTransport:
    """In-memory transport for tests and --dry-run."""

    def __init__(self, fail_hosts: set[str] | None = None) -> None:
        self.fail_hosts = fail_hosts or set()
        # Records ("<host>", "copy"|"run") in call order.
        self.calls: list[tuple[str, str]] = []
        # (host, remote_path) -> local path that was copied.
        self.files: dict[tuple[str, str], Path] = {}
        # (host, attempt_index) -> argv of the run call.
        self.commands: dict[tuple[str, int], list[str]] = {}
        self._runs: dict[str, int] = {}

    def copy(self, host: str, local_path: Path, remote_path: str) -> None:
        raise NotImplementedError("T19: implement LocalTransport.copy")

    def run(self, host: str, argv: list[str]) -> tuple[int, str]:
        raise NotImplementedError("T19: implement LocalTransport.run")


def plan_rollout(hosts: list[str], canary: str | None = None) -> list[str]:
    """Return hosts in execution order: canary (if any) first, no duplicates.

    Raises ValueError for an empty list, duplicate host names, or a canary that
    is not in hosts.
    """
    raise NotImplementedError("T19: implement plan_rollout")


def rollout(
    bundle_path: Path,
    hosts: list[str],
    transport: Transport,
    *,
    canary: str | None = None,
    remote_dir: str = "/data/twinslot/inbox",
) -> list[HostResult]:
    """Copy the bundle and run `otactl update --wait` on each host, in order.

    Stops at the first failure; hosts not attempted are omitted from the
    returned list. One result per attempted host.
    """
    raise NotImplementedError("T19: implement rollout")


def format_status_table(rows: list[dict]) -> str:
    """Format [{"host","version","slot","healthy"}] as a fixed text table."""
    raise NotImplementedError("T19: implement format_status_table")
