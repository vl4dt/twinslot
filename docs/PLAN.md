# TwinSlot — Execution Plan

**Today:** Friday, Dec 11, 2026
**Deadline:** Tuesday, Dec 15, 2026, 2:00 PM ET (hard, Devpost)
**Effective build time:** ~4 days + submission morning.

## 1. Milestones and gates

| Milestone | When | Tasks | Gate (must be true to proceed) |
|---|---|---|---|
| **M0 Foundations** | Fri Dec 11 EOD | T01–T03 | Toolchain works; boot hook identified; crypto tests green |
| **M1 Portable core** | Sat Dec 12 EOD | T04–T10 | `make host-test` green (C + Python) |
| **M2 Target binaries** | Sun Dec 13 EOD | T11–T14 | `otad` + `otactl` run on QEMU; manual update works |
| **M3 E2E + chaos** | Mon Dec 14 EOD | T15–T19 | S1–S6 pass on QEMU; RPi happy path + one power-cut pass |
| **M4 Submission** | Tue Dec 15, 10:00 AM | T20–T24 | Video uploaded, repo public, Devpost submitted by 1:00 PM |

If a gate slips by more than 3 hours, apply the cut list (§4) immediately.

## 2. Daily shape

| Slot | Work |
|---|---|
| 09:00–12:00 | Hardest task of the day (target/QNX) |
| 13:00–17:00 | Portable code + tests |
| 17:00–19:00 | Integration / hardware |
| 19:00–20:00 | Docs, commit, push, next-day prep |
| 20:00–22:00 | Buffer (only if green) |

The small model executes tasks; the human orchestrator (or bigger model)
reviews each commit and unblocks `BLOCKERS.md` items.

## 3. Dependency graph

```
T01 env ──► T02 boot spike ──► T14 boot hook ──► T15 E2E
T03 crypto ──► T09 bundle verify ──► T12 staging ──► T15
T04–T06 host bundle ──► T09
T07 journal ──► T11/T12 ──► T15
T08 state ──► T10 rollback ──► T13/T14 ──► T15
T15 ──► T16 chaos ──► T17/T18 RPi ──► T19 fleet ──► T22 video
T20 evidence, T21 README, T23 codelab ──► T24 submit
```

Tasks T04–T08 can be done in any order; everything else respects the arrows.

## 4. Cut list (in order, when behind)

1. **Drop v2 IFS backend** (already out of scope; keep it a roadmap line).
2. **Drop evidence signing** (keep plain tar + SHA-512).
3. **Reduce fleet demo to 2 Pis** (still a fleet).
4. **Drop `--json` CLI output** (keep text).
5. **Drop history rotation** (journal < 1 MB during demo; note as TODO).
6. **Drop codelab** only if submission itself is at risk — never miss the
   main submission for the bonus track.

Never cut: bundle signature verification, journal fsync, state two-copy,
automatic rollback, power-cut demo, README build instructions.

## 5. Stretch goals (in order)

1. IFS-level A/B via the RPi bootloader (`docs/BOOTCHAIN.md` v2 notes).
2. Ed25519-signed evidence summary.
3. Tiny web dashboard for fleet status (screenshot in video).
4. Second bundle format: app + config split (two payload roots).

## 6. Definition of "submittable"

- Public repo, Apache-2.0 at top, README quickstart works on a clean machine.
- Video < 3 min on YouTube, shows the device booting and the power cut.
- Build/run instructions name QNX 8.0, target (RPi4/QEMU), toolchain.
- Devpost description points reviewers at the QNX evidence files.
- Category selected: **Automotive & Mobility** (primary).
- Codelab URL field filled (if T23 done).

## 7. Risk register (top 5)

| Risk | Owner | Trigger | Response |
|---|---|---|---|
| Boot hook cannot auto-start `bootcheck` | T02 | No writable rc script found | Rebuild IFS with `mkifs` (T14b), or use QSTI's launcher if documented |
| QNX toolchain install fails | T01 | `qcc` missing after install | Use QEMU x86_64 QSTI first; RPi deploy as soon as available |
| Tar extraction unsafe/unsupported | T12 | toybox tar lacks flags | Validate entries with `tar -tf`; extract only after whitelist check |
| Small model stuck on resmgr skeleton | T11 | No compile success in 2h | Use the working skeleton in `skills/resmgr/SKILL.md` verbatim |
| Time overrun | all | Gate slipped 3h | Apply §4 cut list immediately |

## 8. Post-deadline (ignore until after Dec 15)

- Port `otad` to a QNX-native package (`qnx-ports` style build).
- Fleet server with mTLS + signed commands.
- IFS backend design doc.
- Product landing page + QNX Launchpad application.
