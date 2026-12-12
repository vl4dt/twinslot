# TwinSlot — Task Cards (T01–T24)

Work in order. One task = one commit = one green acceptance command.
Estimates assume a smaller model + human review.

Legend: `[ ]` todo · `[x]` done · deps in brackets.

**If QNX SDP / hardware is not ready:** do T01's host checks, record the gap in
`BLOCKERS.md`, then continue with the host-only tasks **T03 → T08 → T10**.
T02 and everything from T11 onward waits for QNX. Do not skip a task's tests.

---

## M0 — Foundations (Fri Dec 11)

### [x] T01 — Verify build environment · deps: none · ~45 min
**Goal:** prove the host toolchain works and the repo builds.
**Steps:**
1. `python3 -m venv .venv && . .venv/bin/activate && pip install -r host/requirements.txt`
2. `make host-test` — record the expected failures (red baseline).
3. Create `scripts/qnx-env.sh` from the template; if SDP exists, source it and
   run `qcc --version`; build the hello-world check in `skills/qnx-build` §3.
4. Write findings (SDP present? version?) into `BLOCKERS.md` if missing.
**Accept:** host commands run; `qcc --version` output captured in the commit
message or `BLOCKERS.md` entry.
**Commit:** `chore(ci): T01 verify environment`

### [ ] T02 — Boot-chain spike · deps: T01 · ~3 h · **GATE**
**Goal:** answer "how does bootcheck auto-start?" and fill `docs/BOOTCHAIN.md`.
**Steps:** follow `skills/boot-spike/SKILL.md` exactly, in order.
**Accept:** `docs/BOOTCHAIN.md` has no `(fill)` placeholders; 3 consecutive
reboots produced evidence; chosen mechanism has an exact provisioning command.
**Commit:** `docs(boot): T02 boot chain findings`

### [x] T03 — Vendor crypto + verify Ed25519 · deps: none · ~1 h
**Goal:** prove TweetNaCl works on host and matches RFC 8032.
**Files:** `firmware/third_party/tweetnacl/{tweetnacl.c,tweetnacl.h}` (vendored),
`firmware/lib/src/ed25519_verify.c`, `firmware/lib/test/test_ed25519.c`.
**Steps:** follow `skills/crypto/SKILL.md` §1; the RFC 8032 vector is already
in the test file.
**Accept:** `make test-ed25519` green (other tests may still fail).
**Commit:** `feat(lib): T03 ed25519 verify wrapper`

---

## M1 — Portable core (Sat Dec 12)

### [x] T04 — Bundle: canonical manifest + keygen · deps: none · ~2 h
**Files:** `host/twinslot_host/bundle.py`, `host/tests/test_bundle.py` (read-only).
**Steps:** implement `canonical_json`, `manifest_hash`, `build_manifest`,
`key_id`, `keygen` (deterministic test mode) per `skills/host-tools/SKILL.md`
and FORMATS §2.1.
**Accept:** `pytest host/tests/test_bundle.py -q -k "canon or keygen"` green.
**Commit:** `feat(bundle): T04 manifest + keygen`

### [x] T05 — Bundle: pack/verify · deps: T04 · ~2 h
**Steps:** implement `pack`, `verify`, `inspect`, `check_version` per
`skills/host-tools/SKILL.md`; all rejection rules in FORMATS §1 + SPEC FR-1;
`BundleError` with reason codes.
**Accept:** `pytest host/tests/test_bundle.py -q` green (all cases).
**Commit:** `feat(bundle): T05 pack and verify`

### [x] T06 — Fixtures + trusted key generation · deps: T05 · ~45 min
**Steps:** implement the bodies of `scripts/gen-fixtures.py` and
`scripts/gen-trusted-key.py` (already wired into `make fixtures`); generate
the five fixture bundles + `trusted_key.c`; commit fixtures.
**Accept:** `make fixtures` reproducible (same hashes on rerun);
`firmware/lib/src/trusted_key.c` matches `fixtures/test_key.json`.
**Commit:** `test(fixtures): T06 generate bundle fixtures`

### [ ] T07 — Journal library · deps: T03 · ~2 h
**Files:** `include/twinslot/journal.h`, `firmware/lib/src/journal.c`,
`firmware/lib/test/test_journal.c`.
**Steps:** append/parse/rotate per FORMATS §3; CRC-32 per §3;
accept truncated tail; enforce seq monotonic.
**Accept:** `make test-journal` and `make test-crc32` green.
**Commit:** `feat(lib): T07 journal`

### [ ] T08 — State library · deps: T07 · ~2 h
**Files:** `include/twinslot/state.h`, `firmware/lib/src/state.c`,
`firmware/lib/test/test_state.c`.
**Steps:** two-copy load/save per FORMATS §4; recovery path; CRC; seq.
**Accept:** `make test-state` green.
**Commit:** `feat(lib): T08 two-copy state`

### [ ] T09 — Bundle parser/verifier (C) · deps: T05, T06, T03 · ~3 h
**Files:** `include/twinslot/bundle.h`, `firmware/lib/src/bundle.c`,
`firmware/lib/src/manifest.c`, `firmware/lib/src/version.c`,
`firmware/lib/test/test_bundle.c`, `test_manifest.c`, `test_version.c`.
**Steps:** parse container, verify sha512/sig/keyid/version using fixtures
(signature message per `skills/crypto/SKILL.md` §3); implement
`ts_manifest_get_str/u64` and `ts_version_valid/cmp`; enforce size caps;
return `TS_E_*`.
**Accept:** `make test-bundle`, `make test-manifest`, `make test-version`
green.
**Commit:** `feat(lib): T09 bundle verify`

### [ ] T10 — Rollback decision engine · deps: T08 · ~1.5 h
**Files:** `include/twinslot/rollback.h`, `firmware/lib/src/rollback.c`,
`firmware/lib/test/test_rollback.c`.
**Steps:** pure function `ts_rollback_step(state, outcome) -> action` per
SPEC FR-5/FR-6; table-driven tests.
**Accept:** `make test-rollback` green; **all M1 tests green** (`make c-test`).
**Commit:** `feat(lib): T10 rollback engine`

---

## M2 — Target binaries (Sun Dec 13)

### [ ] T11 — Resource manager skeleton · deps: T07 · ~2.5 h
**Files:** `firmware/target/otad/main.c`, `firmware/target/otad/control.c`.
**Steps:** copy `skills/resmgr/SKILL.md` skeleton; attach 3 paths; implement
`status`/`history` text (SPEC §6) and control parsing; job queue depth 1.
**Accept:** compiles for QEMU; on target `cat /dev/twinslot/status` returns the
fixed-format text; `echo rollback > control` returns EOK.
**Commit:** `feat(otad): T11 resource manager`

### [ ] T12 — Staging engine · deps: T09, T11 · ~3 h
**Files:** `firmware/target/otad/stage.c`.
**Steps:** follow `skills/staging/SKILL.md` exactly: verify bundle → extract
payload tar into `staging/<slot>.tmp` after validating entry names → fsync →
remove stale inactive slot → rename → journal STAGE_BEGIN/OK/ABORT; wipe
`staging/` on startup.
**Accept:** integration S1 staging steps work on QEMU (manual runbook ok).
**Commit:** `feat(otad): T12 staging`

### [ ] T13 — otactl CLI · deps: T11 · ~1.5 h
**Files:** `firmware/target/otactl/main.c`.
**Steps:** implement verbs + exact outputs (SPEC §6) + exit-code mapping
(FORMATS §7). `--wait` polls status every 500 ms until terminal state/timeout.
**Accept:** on target, all 6 verbs produce the specified output; exit codes
match a manual table.
**Commit:** `feat(otactl): T13 CLI`

### [ ] T14 — Boot check + hook · deps: T02, T10, T12 · ~3 h
**Files:** `firmware/target/bootcheck/main.c`, `firmware/target/demoapp/main.c`,
`scripts/provision-boot-hook.sh`.
**Steps:** implement SPEC FR-5 (including the 2 s reboot on selftest failure);
install hook per BOOTCHAIN; wipe staging; seed slot A from
`demo/payload-1.0.0` if absent; start `otad` in the background, then `demoapp`
from the active slot (or exec the shell app from `demo/`).
**Accept:** 3 reboots → BOOT_TRY/BOOT_CONFIRMED sequence per SPEC; manual
`kill -9` during selftest still boots.
**Commit:** `feat(bootcheck): T14 boot hook`

---

## M3 — E2E + chaos (Mon Dec 14)

### [ ] T15 — Happy path E2E on QEMU · deps: T11–T14 · ~2 h
**Steps:** run S1 end-to-end; fix integration bugs (only in target code).
**Accept:** S1 passes; journal sequence exactly matches; `demoapp` shows 2.0.0.
**Commit:** `test(e2e): T15 happy path`

### [ ] T16 — Power-cut matrix on QEMU · deps: T15 · ~2.5 h
**Steps:** implement `scripts/qemu-powercut.py` (stage/commit points); run P2–P7.
**Accept:** every row in TESTING §7 expected-boot column true; transcript saved.
**Commit:** `test(chaos): T16 qemu power cuts`

### [ ] T17 — RPi4 happy path · deps: T15, T02 · ~2 h
**Files:** `scripts/deploy.sh` (replace the stub).
**Steps:** flash, provision hook, deploy, run S1 on hardware.
**Accept:** version 2.0.0 running on RPi4; journal captured.
**Commit:** `test(rpi): T17 hardware happy path`

### [ ] T18 — RPi4 destructive test · deps: T17 · ~1.5 h
**Steps:** backup SD; run P3 (stage) + P5 (commit) with physical power strip.
**Accept:** both recover; journal tail matches expectation; no reflash needed.
**Commit:** `test(rpi): T18 power-cut recovery`

### [ ] T19 — Fleet rollout · deps: T17 · ~2 h
**Files:** `host/twinslot_host/fleet.py`, `host/tools/fleetctl.py`,
`host/tests/test_fleet.py`.
**Steps:** implement Transport + SshTransport + LocalTransport; rollout with
canary/abort; dry-run.
**Accept:** `pytest host/tests/test_fleet.py -q` green; real rollout on 2–4 Pis
documented in TRANSCRIPT.
**Commit:** `feat(fleet): T19 rollout`

---

## M4 — Submission (Tue Dec 15 morning)

### [ ] T20 — Evidence export · deps: T15 · ~1.5 h
**Steps:** implement `otactl evidence` per SPEC FR-9 + FORMATS §6; host-side
validator + test.
**Accept:** S6 passes; tar contents + summary verified.
**Commit:** `feat(evidence): T20 export`

### [ ] T21 — README + fresh-clone verification · deps: T15 · ~1 h
**Steps:** fill build/run instructions (QNX version, targets, toolchain);
fresh clone into `/tmp`; follow README verbatim; fix.
**Accept:** fresh clone builds host tests and produces a bundle; instructions
have zero missing steps.
**Commit:** `docs(readme): T21 verified quickstart`

### [ ] T22 — Demo video · deps: T17, T18 · ~3 h
**Steps:** follow `docs/DEMO.md`; record, edit, upload public to YouTube;
write `docs/TRANSCRIPT.md` with exact commands/outputs.
**Accept:** URL works logged-out; duration < 3:00; device visible.
**Commit:** `docs(demo): T22 video link + transcript`

### [ ] T23 — Codelab (bonus) · deps: T15 · ~2 h
**Steps:** write "Crash-proof A/B OTA on QNX 8.0 in 6 steps" (QEMU-runnable),
publish at a stable URL; link in `docs/CODELAB.md`.
**Accept:** a reader can follow it from a clean repo; URL resolves.
**Commit:** `docs(codelab): T23 published tutorial`

### [ ] T24 — Submit · deps: all · ~30 min
**Steps:** `skills/submission/SKILL.md` checklist; submit by 1:00 PM ET;
save confirmation in `docs/SUBMITTED.md`.
**Accept:** Devpost shows submitted; links verified.
**Commit:** `docs(submission): T24 submitted`

---

## If you are blocked

Write `BLOCKERS.md` with the TNN, what you tried, the first 20 lines of error,
and what you need. Then continue with an independent task (docs, host tooling).
Never silently stall.
