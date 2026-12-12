# TwinSlot — Product Specification

Version 1.0 · Frozen 2026-12-11 · Owner: project lead
Status: **normative**. If code and spec disagree, the spec wins.

## 1. Purpose

TwinSlot updates software on QNX 8.0 devices without bricking them. It provides:

- signed, version-monotonic update bundles;
- A/B slot staging (the running slot is never written during an update);
- a crash-safe journal that survives power loss at any point;
- trial boots with automatic rollback after N failed confirmations;
- an operator CLI and a fleet rollout tool;
- an evidence export for audits (UN R156 / IEC 62304 style).

## 2. Users and scenarios

| User | Scenario |
|---|---|
| Device operator | `otactl update bundle.tsb --wait` and watch the device reboot into the new version |
| Fleet manager | `fleetctl rollout bundle.tsb --hosts pi1,pi2,pi3,pi4` with canary + abort |
| Auditor | export evidence; verify every update, boot, and rollback is journaled |
| Developer | run the full lifecycle on QEMU without hardware |

## 3. Definitions

- **Slot**: one of two bootable software versions, `A` or `B`.
- **Active slot**: the slot currently selected for booting.
- **Trial slot**: the slot being validated; confirmed by `bootcheck` after selftest.
- **Bundle**: a signed update file (`.tsb`) containing manifest + payload.
- **Payload**: a tar archive whose contents become the selected slot's software tree.
- **Journal**: append-only, CRC-protected record log on `/data`.
- **State**: two-copy, CRC-protected marker file selecting slots and trial counters.

## 4. Functional requirements

### FR-1 Bundle verification
`otad` must verify a bundle before any persistent change:
- container magic/version valid;
- manifest parses and canonicalizes;
- payload SHA-512 matches manifest;
- Ed25519 signature valid over the domain-separated message (FORMATS §2);
- signer key id matches a trusted key;
- `version` > `min_version` and `version` != currently active version (anti-rollback floor).
On any failure: exit with the documented error, journal `VERIFY_FAIL`, make **no**
slot/state changes.

### FR-2 Staging
On successful verification, `otad` extracts the payload into the **inactive**
slot directory via a temp path, then atomically renames it into place. If the
inactive slot already holds an older version, it is removed after the new tree
is fully extracted and fsync'd, immediately before the rename. The active slot
directory is never opened for write during staging.
A power cut during staging must leave: active slot intact, stager temp garbage
cleaned or ignored on next boot, journal showing `STAGE_ABORT` if incomplete.

### FR-3 Journaling
Every lifecycle event appends a fixed-size, CRC-protected record and fsyncs:
`UPDATE_RECEIVED, VERIFY_OK, VERIFY_FAIL, STAGE_BEGIN, STAGE_OK, STAGE_ABORT,
COMMIT, BOOT_TRY, BOOT_CONFIRMED, SELFTEST_FAIL, ROLLBACK, RECOVERY`.
Records are never modified after write. A corrupted tail record is ignored,
not fatal. FR-3 acceptance: power cut after any record → journal parses.

### FR-4 Activation
Activation writes state with `trial_slot = new`, `active_slot` unchanged,
`trial_boots = 0`, then triggers a reboot. The state write uses the two-copy
protocol (FORMATS §4). A power cut during state write must leave one valid copy.

### FR-5 Boot trial and confirmation
`bootcheck` runs at boot before the application starts:
1. Read state (recover from partial write if needed).
2. If `trial_slot` set: increment `trial_boots`; if `trial_boots > max_trial_boots`
   → rollback (FR-6). Else journal `BOOT_TRY`.
3. Run the slot's selftest: execute `<slot>/bin/selftest` with a 10 s timeout.
4. Pass → set `active_slot = trial_slot`, clear trial, journal `BOOT_CONFIRMED`.
5. Fail → journal `SELFTEST_FAIL`; keep trial; reboot after 2 s so the next
   boot counts again. Reboot is part of the trial contract: without it the
   device would sit on the old slot and never reach the rollback limit.
6. Start `otad` in the background from `/data/twinslot/bin/otad`.
7. Start the demo application from the active slot.

### FR-6 Rollback
On rollback: `active_slot` returns to the previous slot, trial cleared, journal
`ROLLBACK` with reason (boot limit / selftest / manual). The device must boot
the previous slot successfully and the demo app must report the previous version.

### FR-7 Operator CLI
`otactl` is a thin client over the `/dev/twinslot` resource manager. Grammar:

```
otactl status [--json]
otactl update <bundle-path> [--wait] [--timeout <seconds>]
otactl confirm
otactl rollback
otactl history [--limit <n>] [--json]
otactl evidence --out <path>
```

Exit codes: `0` ok · `2` usage · `3` not found · `4` verification failed ·
`5` busy · `6` I/O · `7` rollback required. Output formats are in §6.

### FR-8 Fleet rollout
`fleetctl` (host) must:
- `fleetctl status --hosts h1,h2,...` → table of version, slot, healthy;
- `fleetctl rollout bundle.tsb --hosts ... [--canary h1] [--max-parallel 1]` →
  copy bundle, run `otactl update --wait`, reboot, poll status until healthy,
  abort remaining hosts on failure; exit non-zero if any host fails;
- never print private keys.

### FR-9 Evidence export
`otactl evidence --out <path>` creates a tar containing: journal copy, both
state copies, active/trial slot hashes, bundle manifests seen, and a
`summary.json` (device id, versions, timestamps, final status). The tar's
SHA-512 is printed to stdout. (Signing the summary is a stretch goal, not FR.)

### FR-10 Boot hook
A documented, provisioned mechanism must run `bootcheck` on every boot before
the demo app starts. The mechanism is chosen by the boot-spike task and
recorded in `docs/BOOTCHAIN.md`. Acceptance: 3 consecutive power cycles each
produce a `BOOT_TRY` journal entry.

## 5. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-1 | Power-cut safety at every stage: no boot failure, no state loss beyond the in-flight operation |
| NFR-2 | Staging throughput ≥ 2 MB/s on RPi4 SD; CPU < 25% during staging |
| NFR-3 | `otad` RSS < 16 MB; `bootcheck` < 8 MB |
| NFR-4 | `status` responds < 200 ms while an update is staging |
| NFR-5 | No unbounded disk growth: journal rotation at 1 MB (keep last 4096 records) |
| NFR-6 | All target binaries built `-Wall -Wextra -Werror`, C11 |
| NFR-7 | Host tests run on Linux CI without QNX or hardware |

## 6. CLI output contracts (exact)

`otactl status`:
```
device: twinslot-demo
active: B version 2.0.0
trial: none
update: idle
journal: 42 records, last seq 42
state: healthy
```

`update` is one of `idle`, `verifying`, `staging`, `activating`, `failed`.
`--wait` polls until `activating` (success, exit 0) or `failed` (exit 7) or
the timeout (exit 5). The daemon sets `failed` only for errors that happen
after the control write was accepted.

`otactl status --json`:
```json
{"device":"twinslot-demo","active":"B","version":"2.0.0","trial":null,"trial_boots":0,"max_trial_boots":3,"update":"idle","journal_records":42,"healthy":true}
```

`otactl update --wait`:
```
verifying... ok (key 3f2a11c0)
staging to slot A... ok (8.2 MB, 2.1 MB/s)
activating slot A (trial)
rebooting in 1s...
```

`otactl history`:
```
SEQ  TIME              EVENT            SLOT  VERSION  RESULT  DETAIL
42   2026-12-14T10:02  BOOT_CONFIRMED   B     2.0.0    ok
41   2026-12-14T10:01  BOOT_TRY         B     2.0.0    ok
...
```

`otactl rollback`:
```
rollback requested
active: A version 1.0.0 (trial B cleared)
```

## 7. Demo application

`demoapp` (target) prints a version banner every second and writes
`/data/demoapp.version`. Its version comes from
`/data/twinslot/slots/<active>/VERSION`.
It exists so the demo can show "before vs after" without a GUI.

Acceptance: after update + reboot, `demoapp` prints `version 2.0.0`; after
rollback, `1.0.0`.

## 8. Out of scope (v1)

- Delta/patch updates (v2), encrypted payloads (v2), key rotation (v2)
- Updating the QNX IFS/kernel itself (v2 stretch — see `docs/BOOTCHAIN.md`)
- Cloud-hosted fleet UI, RBAC, multi-tenant server (post-hackathon)
- Windows host tooling (Linux/macOS only)

## 9. Acceptance matrix (summary)

| Requirement | Test |
|---|---|
| FR-1 | `pytest host/tests/test_bundle.py` + C `test_bundle` fixtures |
| FR-2, FR-3, FR-4 | `firmware/lib/test/test_journal`, `test_state`, `test_rollback` |
| FR-5, FR-6 | Integration scenarios S1–S6 in `docs/TESTING.md` |
| FR-7 | Integration S1 (CLI transcript) |
| FR-8 | `host/tests/test_fleet.py` (dry-run mode) |
| FR-9 | Integration S6 (evidence tar contents) |
| FR-10 | 3 power cycles on RPi4, journal check |

## 10. Change control

Any change to this spec requires an entry in `docs/DECISIONS.md` (ADR) and a
version bump of this file. The coding agent must not change this file.
