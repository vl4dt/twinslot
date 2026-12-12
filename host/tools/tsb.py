#!/usr/bin/env python3
"""tsb.py — TwinSlot bundle CLI (host side).

Commands:
  keygen   create an Ed25519 keypair JSON file
  pack     sign a payload directory or tar into a .tsb bundle
  verify   verify a bundle against a key file
  inspect  print the header and manifest without verifying
"""

from __future__ import annotations

import argparse
import json
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "host"))

from twinslot_host import bundle  # noqa: E402

DEFAULT_KEY = Path.home() / ".twinslot" / "keys" / "dev.json"


def payload_bytes(path: Path, version: str) -> bytes:
    if path.is_file():
        return path.read_bytes()
    if not path.is_dir():
        raise SystemExit(f"payload not found: {path}")

    import io

    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for item in sorted(path.rglob("*")):
            arcname = item.relative_to(path).as_posix()
            info = tar.gettarinfo(str(item), arcname=arcname)
            info.mtime = 0
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            if item.is_file():
                with item.open("rb") as f:
                    tar.addfile(info, f)
            else:
                tar.addfile(info)
    return buf.getvalue()


def cmd_keygen(args: argparse.Namespace) -> int:
    if args.test:
        fixture = ROOT / "firmware" / "lib" / "test" / "fixtures" / "test_key.json"
        seed = bytes.fromhex(json.loads(fixture.read_text())["seed_hex"])
    elif args.seed_hex:
        seed = bytes.fromhex(args.seed_hex)
    else:
        seed = None
    if seed is not None and len(seed) != 32:
        raise SystemExit("seed must be exactly 32 bytes of hex")
    key = bundle.keygen(seed)
    out = Path(args.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} (key id {key['key_id_hex']})")
    return 0


def cmd_pack(args: argparse.Namespace) -> int:
    key = bundle.load_keyfile(Path(args.key).expanduser())
    payload = payload_bytes(Path(args.payload), args.version)
    manifest = bundle.build_manifest(
        payload,
        version=args.version,
        min_version=args.min_version,
        product=args.product,
        hw=args.hw,
        slot_kind=args.slot_kind,
        key_id_hex=key["key_id_hex"],
    )
    bundle.pack(payload, manifest, bytes.fromhex(key["seed_hex"]), Path(args.out))
    print(f"packed {args.out} version {args.version}")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    key = bundle.load_keyfile(Path(args.key).expanduser())
    manifest = bundle.verify(Path(args.bundle), bytes.fromhex(key["public_key_hex"]))
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    print(json.dumps(bundle.inspect(Path(args.bundle)), indent=2, sort_keys=True))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="tsb.py", description="TwinSlot bundle tool")
    sub = p.add_subparsers(dest="cmd", required=True)

    k = sub.add_parser("keygen", help="create an Ed25519 keypair")
    k.add_argument("--out", default=str(DEFAULT_KEY))
    k.add_argument("--test", action="store_true", help="use the committed fixture seed")
    k.add_argument("--seed-hex", help="32-byte hex seed (deterministic)")
    k.set_defaults(func=cmd_keygen)

    pk = sub.add_parser("pack", help="sign a payload into a .tsb")
    pk.add_argument("--payload", required=True, help="directory or tar file")
    pk.add_argument("--version", required=True)
    pk.add_argument("--min-version", default="0.0.0")
    pk.add_argument("--product", default="twinslot-demo")
    pk.add_argument("--hw", default="rpi4")
    pk.add_argument("--slot-kind", default="dir", choices=["dir", "ifs"])
    pk.add_argument("--key", default=str(DEFAULT_KEY))
    pk.add_argument("-o", "--out", required=True)
    pk.set_defaults(func=cmd_pack)

    v = sub.add_parser("verify", help="verify a .tsb")
    v.add_argument("bundle")
    v.add_argument("--key", default=str(DEFAULT_KEY))
    v.set_defaults(func=cmd_verify)

    i = sub.add_parser("inspect", help="print header + manifest")
    i.add_argument("bundle")
    i.set_defaults(func=cmd_inspect)

    args = p.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
