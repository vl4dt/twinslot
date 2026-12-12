# Prompts for the coding agent

Copy one block into a **fresh** OpenCode session in this repo. `AGENTS.md` is
read automatically, but the prompt fixes the scope of the session so the model
does not wander.

## First session (QNX not installed yet)

> Read `AGENTS.md`, then `docs/SPEC.md`, `docs/FORMATS.md`, and
> `tasks/TASKS.md`. QNX SDP is not installed, so T02 is blocked. Do T01 now:
> run the host checks, source `scripts/qnx-env.sh`, record the missing `qcc`
> in `BLOCKERS.md`, and commit. Then continue with T03 → T04 → T05 → T06 in
> order (host-only tasks). One task, one commit, push when its acceptance
> command is green. Never edit `host/tests/` or `firmware/lib/test/`. The red
> tests are the specification. Stop after ~2 hours on one task and append to
> `BLOCKERS.md`.

## Continue session (same or next day)

> Read `AGENTS.md` and `tasks/TASKS.md`. Find the first unchecked task whose
> dependencies are satisfied. Do only that task: run its acceptance command
> first and watch it fail, implement, rerun until green, tick the checkbox,
> commit as `type(scope): TNN summary`, and push. If the task is blocked by a
> missing external dependency, write `BLOCKERS.md`, commit it, and move to the
> next unblocked task. Never edit the tests.

## When QNX SDP and the Pi are ready

> Read `AGENTS.md` and `skills/qnx-build/SKILL.md`. Finish T01's QNX steps, then
> do T02 exactly per `skills/boot-spike/SKILL.md`. Fill `docs/BOOTCHAIN.md`,
> reboot three times, capture the evidence, commit, and push. Do not start any
> target task until T02 has no `(fill)` placeholders left.

## Reviewer session (larger model)

> Review the latest commit against its task card in `tasks/TASKS.md`, the
> acceptance command in that card, and `docs/SPEC.md`. Run the tests yourself.
> If green, say so and name the next task. If red, diagnose it, fix it or write
> an ADR/BLOCKER, then give the small model a precise follow-up instruction.

## Session hygiene

- One task per session is ideal; at most one task per commit.
- Start a fresh session after every completed task to keep the context small.
- Give the model the whole repo root; do not paste files one by one.
- If the model starts inventing formats or editing tests, stop it and point at
  `AGENTS.md` §3. That is a hard boundary, not a suggestion.
