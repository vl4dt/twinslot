#!/usr/bin/env python3
"""fleetctl.py — roll a TwinSlot bundle out to a fleet over SSH."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "host"))

from twinslot_host import fleet  # noqa: E402


def hosts_arg(value: str) -> list[str]:
    hosts = [h.strip() for h in value.split(",") if h.strip()]
    if not hosts:
        raise argparse.ArgumentTypeError("at least one host is required")
    return hosts


def cmd_status(args: argparse.Namespace) -> int:
    rows = []
    transport = fleet.SshTransport(user=args.user, port=args.port)
    for host in args.hosts:
        rc, out = transport.run(host, ["otactl", "status", "--json"])
        rows.append({"host": host, "raw": out.strip(), "healthy": rc == 0})
    print(fleet.format_status_table(rows))
    return 0 if all(r["healthy"] for r in rows) else 1


def cmd_rollout(args: argparse.Namespace) -> int:
    transport = fleet.LocalTransport() if args.dry_run else fleet.SshTransport(
        user=args.user, port=args.port
    )
    results = fleet.rollout(
        Path(args.bundle),
        args.hosts,
        transport,
        canary=args.canary,
        remote_dir=args.remote_dir,
    )
    for r in results:
        print(f"{r.host:20s} {'ok' if r.ok else 'FAIL':4s} {r.stage:8s} {r.message}")
    return 0 if results and all(r.ok for r in results) else 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="fleetctl.py")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status")
    s.add_argument("--hosts", required=True, type=hosts_arg)
    s.add_argument("--user", default="qnxuser")
    s.add_argument("--port", type=int, default=22)
    s.set_defaults(func=cmd_status)

    r = sub.add_parser("rollout")
    r.add_argument("bundle")
    r.add_argument("--hosts", required=True, type=hosts_arg)
    r.add_argument("--canary")
    r.add_argument("--remote-dir", default="/data/twinslot/inbox")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--user", default="qnxuser")
    r.add_argument("--port", type=int, default=22)
    r.set_defaults(func=cmd_rollout)

    args = p.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
