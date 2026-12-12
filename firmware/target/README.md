# Target binaries (QNX 8.0)

This directory is intentionally empty until milestone **M2**. The portable
logic in `firmware/lib/` is already host-testable; these programs are thin QNX
shells around it.

| App | Task | Purpose | Skill to follow |
|---|---|---|---|
| `otad/` | T11–T12 | Resource manager at `/dev/twinslot`; verify + stage worker | `skills/resmgr/SKILL.md` |
| `otactl/` | T13 | CLI client (status/update/confirm/rollback/history/evidence) | `skills/resmgr/SKILL.md` |
| `bootcheck/` | T14 | Boot-time trial/rollback + start `demoapp` | `skills/boot-spike/SKILL.md` |
| `demoapp/` | T14 | Version banner app (or use the shell script in `demo/`) | `docs/SPEC.md` §7 |

Rules:

- Include QNX headers **only** here, never in `firmware/lib/`.
- The dispatch thread must not block on I/O; staging runs on the worker.
- Build with `scripts/build-target.sh aarch64` (RPi4) or `x86_64` (QEMU).
- Integration acceptance lives in `docs/TESTING.md` §6–§7.
