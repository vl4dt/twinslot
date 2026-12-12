---
name: submission
description: Prepare and submit the TwinSlot entry to the QNX Global Hackathon — Devpost fields, repo license/README checks, demo video requirements, category choice, and the codelab bonus URL. Use for tasks T22–T24 or whenever submission readiness, Devpost, YouTube, or license requirements are involved.
---

# Hackathon Submission Checklist

## 1. Repo requirements (Stage-1 gating)

- [ ] Public GitHub/GitLab/Bitbucket repo
- [ ] Annex open-source license (Apache-2.0) **detectable in the About section**
- [ ] README contains: what it is, QNX version (8.0), target (RPi4 + QEMU),
      toolchain, build/run steps, and "evidence of QNX use" pointers
- [ ] No missing submodules; fresh clone builds the host tests
- [ ] **Project was created during the submission period** (Nov 2–Dec 15, 2026)
      and is original work; no third-party assets without permission

## 2. Devpost fields

| Field | Value |
|---|---|
| Category | **Automotive & Mobility** |
| Repo URL | https://github.com/vl4dt/twinslot |
| Video URL | YouTube, public, < 3:00 |
| Description | see template below |
| QNX evidence | bullet list of files/functions (see below) |
| Codelab URL | only if T23 is done (separate bonus entry) |

### Description template

```
TwinSlot gives QNX devices crash-proof A/B software updates: signed bundles,
dual-slot staging, an fsync'd journal, trial boots, and automatic rollback.

QNX connection (where to look):
- firmware/target/otad/ — QNX resource manager at /dev/twinslot
- firmware/target/bootcheck/ — boot-time validation + rollback
- firmware/lib/src/journal.c — fs-qnx6 journal with CRC + fsync
- docs/FORMATS.md — bundle/journal/state formats
- demo: Raspberry Pi 4 / QNX 8.0 (QEMU variant provided)

Why QNX: updates to safety-critical systems must be atomic and revertible at
the image level; QNX's microkernel + power-safe filesystem make trial-boot
rollback reliable in a way a GPOS cannot guarantee.

Build/run: see README (QNX 8.0 SDP, qcc aarch64le, RPi4 QSTI; QEMU x86_64).
License: Apache-2.0.
```

## 3. Video rules

- Under 3:00 (judges may ignore the rest)
- Shows the project **functioning on the device it was built for**
- Public YouTube link
- No third-party trademarks or copyrighted music
- Script: `docs/DEMO.md`

## 4. QNX evidence map (reviewers verify this)

- Resource manager registration + handlers: `firmware/target/otad/main.c`
- Native message passing: `otactl` ↔ `/dev/twinslot`
- Boot customization: `docs/BOOTCHAIN.md` + `bootcheck`
- Power-safe journal: `firmware/lib/src/journal.c` + `docs/FORMATS.md` §3
- Buildfiles: `firmware/Makefile` (qcc flags, QNX libraries)

## 5. Codelab bonus (optional, $3.5k)

- Attach the codelab URL in the designated field on the **same submission**.
- Codelab must teach a task on/for QNX 8.0; it does not have to match the project.
- Publish at a stable URL (GitHub Pages / raw Markdown + repo).
- Suggested: "Crash-proof A/B OTA on QNX 8.0 in 6 steps" (QEMU-runnable).

## 6. Final 30 minutes

1. Fresh clone into `/tmp`, follow README verbatim; fix anything missing.
2. Click the Devpost "preview" and check every link resolves (repo, video, codelab).
3. Submit **before 1:00 PM ET** (deadline 2:00 PM ET; leave buffer).
4. Screenshot the confirmation page; save it in `docs/SUBMITTED.md`.
5. Do not edit the repo after submission (rules allow only Sponsor-approved changes).
