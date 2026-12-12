# TwinSlot

**Crash-proof A/B OTA updates for QNX 8.0.**

TwinSlot is an update system for QNX devices: signed update bundles, dual-slot
staging, a crash-safe journal, trial boots with automatic rollback, and an
audit-ready evidence export. Built for the [QNX Global Hackathon](https://qnx.devpost.com).

> **Repo status:** scaffolded for implementation by a small coding model.
> The test suites in `firmware/lib/test/` and `host/tests/` define the
> contract. CI is **red on purpose** until the task list is complete.
> See `tasks/TASKS.md` for the build order.

## What it does

```
bundle.tsb ──► otad ──► verify (Ed25519) ──► stage inactive slot
                                                  │
                     journal (fsync'd) ◄──────────┘
                                                  │
                     reboot ──► bootcheck ──► selftest pass? ──► confirm
                                                  │
                                              fail N times ──► rollback
```

- **A/B slots** — the running slot is never modified during an update.
- **Power-cut proof** — every state transition is journaled and fsync'd; the
  device always boots a consistent slot.
- **Trial boot + auto-rollback** — a new slot must prove itself; failure
  reverts automatically, no human intervention.
- **Signed bundles** — Ed25519 + SHA-512, anti-rollback version floor.
- **Evidence export** — tamper-evident history for auditors (UN R156 / IEC 62304).

## Repository map

| Path | Contents |
|---|---|
| `AGENTS.md` | **Operating manual for the coding agent — read first** |
| `docs/SPEC.md` | Functional requirements, CLI contract, acceptance criteria |
| `docs/ARCHITECTURE.md` | Components, data flow, thread model |
| `docs/FORMATS.md` | Byte-level bundle / journal / state formats |
| `docs/PLAN.md` | Milestones and schedule (deadline Dec 15, 2026) |
| `docs/RULES.md` | Coding standards, git rules, safety rules |
| `docs/TESTING.md` | Test strategy, fixtures, chaos matrix |
| `docs/DEMO.md` | 3-minute demo video script |
| `docs/DECISIONS.md` | Architecture decision records |
| `docs/BOOTCHAIN.md` | RPi4 boot-chain findings (filled by boot-spike task) |
| `docs/SETUP.md` | Human setup: QNX license, SDP, Pi, serial, keys |
| `skills/` | Step-by-step procedures for the agent (also linked at `.opencode/skills`) |
| `tasks/TASKS.md` | Granular task cards T01–T24, in build order |
| `firmware/lib/` | Portable C library (host-testable) |
| `firmware/target/` | QNX-target binaries (`otad`, `otactl`, `bootcheck`) |
| `host/` | Python bundle/fleet tooling + tests |
| `scripts/` | Build, deploy, flash, power-cut harness |

## Quick start (host side, no QNX needed)

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r host/requirements.txt
make host-test          # C unit tests + Python tests (red until implemented)
make fixtures           # after T04/T05: test bundles + trusted_key.c
```

The red tests are the specification, not an accident. Do not edit them to make
them pass; implement the library until they go green (`AGENTS.md` §3).

## Target side (QNX 8.0)

Requires a QNX Everywhere license and the SDP 8.0 installation.

```bash
. scripts/qnx-env.sh
make target TARGET=aarch64      # Raspberry Pi 4 (QSTI)
make target TARGET=x86_64       # QEMU QSTI
```

See `skills/qnx-build/SKILL.md` and `docs/TESTING.md`.

## Coding agent quick start

This repo is prepared for a small local model (for example
`unsloth/Qwen4-35B-A3B-GGUF:UD-Q3_K_XL`) with a larger model unblocking it.

1. Open the repo root in OpenCode and select the small model.
2. Paste the matching prompt from [`PROMPTS.md`](PROMPTS.md) into a fresh
   session. The first-session prompt covers the QNX-blocked start.
3. The agent must stop after ~2 hours on one task and append to `BLOCKERS.md`.
4. The larger model reviews the commit, resolves the blocker, and clears it.

`PROMPTS.md` also has the continue-session, QNX-ready, and reviewer prompts.

Project skills are available both at `skills/` and through the native
`.opencode/skills` link. `AGENTS.md` is the contract; `tasks/TASKS.md` is the
queue; `docs/SPEC.md` + the tests are the truth.

## License

Apache-2.0. Vendored TweetNaCl is public domain (see `firmware/third_party/tweetnacl/README.md`).
