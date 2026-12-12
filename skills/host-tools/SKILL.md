---
name: host-tools
description: Implement and test TwinSlot host tooling in Python — bundle signing/packing, manifest canonicalization, fleet rollout planning, and evidence validation. Use for tasks T04–T06, T19, T20 or whenever pytest, cryptography, bundles, or fleetctl are involved.
---

# Host Tooling (Python)

## Layout

```
host/
├── requirements.txt          cryptography, pytest
├── twinslot_host/
│   ├── __init__.py
│   ├── bundle.py             keygen, manifest, pack, verify, inspect
│   ├── fleet.py              Transport interface + SshTransport + rollout plan
│   └── evidence.py           parse/validate evidence tar
├── tools/tsb.py              CLI: keygen|pack|verify|inspect
└── tests/                    test_bundle.py, test_fleet.py, test_evidence.py
```

## Development loop

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r host/requirements.txt
pytest host/tests -q                  # red first (TDD)
pytest host/tests/test_bundle.py -q -x
```

## Bundle API contract (implement exactly)

```python
# twinslot_host/bundle.py
def canonical_json(obj: dict) -> bytes
def manifest_hash(manifest: dict) -> bytes          # sha512
def build_manifest(payload: bytes, *, version: str, min_version: str,
                   product: str, hw: str, slot_kind: str,
                   created: str | None = None, key_id_hex: str = "") -> dict
def key_id(pubkey: bytes) -> bytes                  # sha512(pub)[:8]
def keygen(seed: bytes | None = None) -> dict       # {"seed_hex","public_key_hex","key_id_hex"}
def pack(payload: bytes, manifest: dict, seed: bytes, out_path: Path) -> None
def verify(path: Path, pubkey: bytes) -> dict       # returns manifest; raises BundleError
def inspect(path: Path) -> dict                     # header + manifest, no verify
def check_version(manifest: dict, current_version: str | None) -> None
def load_keyfile(path: Path) -> dict
class BundleError(Exception): ...
```

Rules:
- Canonical JSON must match `docs/FORMATS.md` §2.1 exactly.
- Signature message: `DOMAIN + sha512(manifest_bytes) + sha512(payload)` (FORMATS §2.2).
- Reject: bad magic, format != 1, trailing bytes, manifest > 64 KiB,
  payload > 512 MiB, bad sig, key id mismatch, version <= min_version.
- `pack` takes the raw 32-byte Ed25519 **seed** (tests pass `TEST_SEED`).
- `keygen --test` must be deterministic from a fixed seed stored in the
  fixture JSON (for committed fixtures only).

## CLI

```bash
python host/tools/tsb.py keygen --out ~/.twinslot/keys/dev.json
python host/tools/tsb.py pack --payload demo/payload --version 2.0.0 \
    --min-version 1.0.0 --key ~/.twinslot/keys/dev.json -o 2.0.0.tsb
python host/tools/tsb.py verify 2.0.0.tsb --key ~/.twinslot/keys/dev.json
python host/tools/tsb.py inspect 2.0.0.tsb
```

## Fleet tool

- `Transport` protocol: `copy(host, local, remote)`, `run(host, argv) -> (rc, out)`.
- `SshTransport` shells out with `subprocess.run([...], check=False)` — list
  args only, never `shell=True`.
- `copy` raises on a transport error; `run` returns a non-zero rc instead.
  `rollout` catches both and marks that host failed.
- `LocalTransport` for tests records `calls` (`(host, "copy"|"run")`),
  `files` (`(host, remote_path) -> local_path`), and `commands`
  (`(host, attempt_index) -> argv`). `fail_hosts` makes every operation on
  those hosts fail.
- Rollout algorithm: canary first; on failure stop all remaining; every
  attempted host gets a `HostResult`; hosts not attempted are omitted.
  `--max-parallel` is accepted but v1 runs sequentially.

## Testing rules

- No network, no real SSH in tests. Use `LocalTransport`.
- Deterministic timestamps: `build_manifest(created=...)` injection.
- Tamper tests flip exactly one byte and assert `BundleError`.
- Keep fixtures small (< 4 KiB payloads).

## Common failures

| Symptom | Cause |
|---|---|
| signature invalid in C but valid in Python | canonical JSON mismatch or domain string |
| `cryptography` import error | venv not active / not installed |
| fixture regression after format change | regenerate with `make fixtures`; commit |
