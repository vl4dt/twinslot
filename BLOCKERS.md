# BLOCKERS

The coding agent appends an entry here when a task cannot proceed. Template:

```markdown
## TNN — <short title>
- Date:
- Tried:
- Error output (last 20 lines):
- Suspected cause:
- What I need from the bigger model:
```

## Open

## T02 — Boot-chain spike blocked: QNX SDP / qcc not installed
- Date: 2026-12-12
- Tried: ran T01 host checks; sourced `scripts/qnx-env.sh`; checked `command -v qcc`.
- Error output (last 20 lines):
  ```
  QNX SDP not found at /home/vl4dt/qnx800
  Install QNX SDP 8.0 and set QNX_ROOT, or write a BLOCKERS.md entry.
  exit=1
  qcc: not found
  ```
- Suspected cause: QNX SDP 8.0 (and QSTI for QEMU) has not been installed on
  this host; `~/qnx800` does not exist.
- What I need from the bigger model: human-assisted SDP install per
  `skills/qnx-build/SKILL.md` §1 (license + QNX Software Center), then rerun
  T01 step 3 and proceed with T02. All host-only tasks (T03–T10) continue.

## Resolved

## T01 — Verify build environment (findings; SDP gap recorded under T02)
- Date: 2026-12-12
- Tried:
  1. venv: `.venv` already present, Python 3.13.14; `pip list` shows
     `cryptography 51.0.1`, `pytest 9.2.0` (requirements satisfied).
  2. `make host-test` — red baseline captured (expected until T03–T10 done):
     - C tests fail in `test_bundle`, `test_crc32`, `test_ed25519`,
       `test_journal`, `test_manifest`, `test_rollback`, `test_state`,
       `test_version` (stubs present, tests are the spec).
     - Python: 38 failed in `host/tests/test_bundle.py`, `test_evidence.py`,
       `test_fleet.py` (`NotImplementedError` stubs).
  3. `scripts/qnx-env.sh` sourced → fails: SDP not at `$HOME/qnx800`.
     `qcc --version` impossible; recorded above under T02.
  4. gcc present (host C compiler OK for `firmware/lib/` host tests).
- Error output (last 20 lines): see T02 entry.
- Suspected cause: n/a — environment verified; only the QNX SDP is missing.
- What I need from the bigger model: nothing; proceeding with host-only tasks.
