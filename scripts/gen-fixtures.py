#!/usr/bin/env python3
"""Generate the committed bundle fixtures (T06).

Run from the repo root:  make fixtures
Requires the host venv with `cryptography` installed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "host"))

from twinslot_host import bundle  # noqa: E402

FIXTURES = ROOT / "firmware" / "lib" / "test" / "fixtures"
CREATED = "2026-12-11T18:00:00Z"


def pack(name: str, payload: bytes, version: str, min_version: str, seed: bytes, key_id_hex: str) -> Path:
    manifest = bundle.build_manifest(
        payload,
        version=version,
        min_version=min_version,
        created=CREATED,
        key_id_hex=key_id_hex,
    )
    out = FIXTURES / name
    bundle.pack(payload, manifest, seed, out)
    return out


def main() -> int:
    key = json.loads((FIXTURES / "test_key.json").read_text(encoding="utf-8"))
    seed = bytes.fromhex(key["seed_hex"])
    key_id_hex = key["key_id_hex"]

    FIXTURES.mkdir(parents=True, exist_ok=True)
    payload = b"twinslot fixture payload\n"

    valid = pack("valid.tsb", payload, "2.0.0", "1.0.0", seed, key_id_hex)
    data = valid.read_bytes()

    bad_sig = bytearray(data)
    bad_sig[24] ^= 0x01
    (FIXTURES / "bad_sig.tsb").write_bytes(bad_sig)

    bad_payload = bytearray(data)
    bad_payload[-1] ^= 0x01
    (FIXTURES / "bad_payload.tsb").write_bytes(bad_payload)

    (FIXTURES / "truncated.tsb").write_bytes(data[:-4])
    pack("downgrade.tsb", payload, "0.9.0", "0.1.0", seed, key_id_hex)

    for path in sorted(FIXTURES.glob("*.tsb")):
        print(f"{path.name}: {path.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
