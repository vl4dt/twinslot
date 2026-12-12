# AGENTS.md — Operating Manual for the Coding Agent

You are a smaller coding model implementing **TwinSlot**, a QNX 8.0 A/B OTA
update system, for a hackathon with a hard deadline (**Dec 15, 2026, 2:00 PM ET**).
This file is your contract. Follow it literally. Do not improvise architecture.

## 1. Read order (every session)

1. This file (`AGENTS.md`)
2. `docs/SPEC.md` — what must be true
3. `docs/FORMATS.md` — exact byte layouts (never change them)
4. `tasks/TASKS.md` — find the next unchecked task
5. The skill matching your task (`skills/<name>/SKILL.md`)
6. `docs/ARCHITECTURE.md` / `docs/RULES.md` as needed

## 2. Work protocol

- Work **one task card at a time, in order**. Do not batch unrelated tasks.
- For each task:
  1. Read the task card and its acceptance criteria.
  2. Run the matching test command before coding (see it fail).
  3. Implement the smallest change that satisfies the card.
  4. Run the acceptance tests. All must pass.
  5. Update the task checkbox in `tasks/TASKS.md` (`[ ]` → `[x]`).
  6. Commit: `feat(scope): TNN short description` (see §6).
- **Never mark a task done without running its acceptance command.**
- One commit per task. Do not mix tasks in one commit.
- If a task needs more than ~2 hours of work, stop and write a `BLOCKERS.md`
  entry (template in §8) instead of hacking around it.
- If a task is blocked by a missing external dependency (QNX SDP, Raspberry Pi,
  network), write the `BLOCKERS.md` entry, commit it, and move to the next
  task whose dependencies are satisfied. Never mark a blocked task `[x]` and
  never fake its acceptance evidence.

## 3. Hard rules

- **Do not modify files under `host/tests/` or `firmware/lib/test/`** to make
  tests pass. The tests are the specification. If a test is genuinely wrong,
  write a `BLOCKERS.md` entry and stop.
- **Do not change `docs/FORMATS.md` or the public headers in `include/twinslot/`.**
  They are frozen contracts. Additions require an ADR in `docs/DECISIONS.md`.
- **No new dependencies.** Target code: C11 + vendored TweetNaCl only.
  Host code: Python 3.11+ with `cryptography` and `pytest` only.
- **Never commit secrets, private keys, or `fixtures/*.key`.** Only the test
  key seed committed under `firmware/lib/test/fixtures/` is public by design.
- **Never run destructive commands on hardware** (`dd`, `mkfs`, partitioning,
  writing raw devices) without the explicit per-command confirmation described
  in `skills/powercut/SKILL.md`. When in doubt: stop.
- Do not touch unrelated directories or user files. The repo root is your only
  workspace.
- Do not "clean up" or refactor code beyond the task card.

## 4. Definition of done (per task)

- [ ] Code compiles with `-Wall -Wextra -Werror` (C) / no syntax errors (Python)
- [ ] Acceptance tests from the card pass locally
- [ ] No compiler warnings introduced
- [ ] Task checkbox updated, committed with the TNN id
- [ ] Docs updated only if the card says so

## 5. Environment

| Item | Value |
|---|---|
| Host OS | Ubuntu Linux (this machine) |
| Host C compiler | `gcc` (C11) |
| Python | 3.11+ (`python3 --version`) |
| QNX SDP | `~/qnx800` (source `scripts/qnx-env.sh`); not installed yet |
| QEMU target | x86_64 QSTI (see `skills/qnx-build`) |
| Hardware target | Raspberry Pi 4 / 8GB running QSTI aarch64 |
| Repo root | `/home/vl4dt/Projects/Devpost/twinslot` |

QNX-specific code cannot be compiled or tested on the host. Keep all portable
logic in `firmware/lib/` (host-testable) and keep `firmware/target/` thin.

## 6. Git rules

- Branch: `main` only (solo repo). Small commits.
- Message format: `type(scope): TNN summary`
  - types: `feat`, `fix`, `test`, `docs`, `chore`, `refactor`
  - scopes: `lib`, `otad`, `otactl`, `bootcheck`, `host`, `bundle`, `fleet`, `ci`
- Never force-push. Never rewrite history. Never commit build artifacts
  (`*.o`, `build/`, `.venv/`, `__pycache__`).
- Push at the end of every completed task: `git push origin main`.

## 7. Decision boundaries

You may decide: local variable names, small refactors inside a file you are
already editing, test fixtures naming.

You may NOT decide: formats, protocols, file layout on target, CLI grammar,
threading model, crypto choices, dependency additions, scope changes.

If the task card conflicts with the spec: **the spec wins**. Write a
`BLOCKERS.md` entry if that makes the task impossible.

## 8. BLOCKERS.md template

```markdown
## TNN — <short title>
- Date:
- Tried:
- Error output (last 20 lines):
- Suspected cause:
- What I need from the bigger model:
```

## 9. Model-specific guidance

You are a smaller model. You are judged on *following the plan*, not on
creativity:

- Copy the code patterns from the matching skill instead of inventing them.
- Keep functions small and boring. No macros beyond constants.
- When an API is unclear, search the local docs first (`docs/`, skill files),
  then the QNX docs linked in the skill. Never guess an API signature.
- If the build fails, read the *first* error only, fix it, rebuild. Do not
  attempt to fix all errors at once.
- Prefer explicit code over clever code. The next reader is a tired human
  reviewing a hackathon submission at 1 AM.

## 10. Deadline triage

If the deadline is near and tests are red, follow `docs/PLAN.md` §"Cut list":
ship the smallest coherent demo, keep the repo buildable, and never submit a
broken main branch. The submission checklist is in `skills/submission/SKILL.md`.
