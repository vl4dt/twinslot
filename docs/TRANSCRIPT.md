# Demo Transcript (fill during T16–T18 and T22)

Exact commands and outputs used in the demo video. Reviewers should be able to
reproduce every claim from this file.

## Environment

- QNX SDP version:
- Target(s): QEMU x86_64 / RPi4 aarch64
- Bundle: version, SHA-512:

## S1 — Happy path

```text
$ otactl status
(fill)
```

## S2 — Power cut during staging

```text
(fill)
```

## S3 — Power cut during commit

```text
(fill)
```

## S4 — Bad update rollback

```text
(fill)
```

## S5 — Corrupted bundle rejection

```text
(fill)
```

## S6 — Evidence export

```text
(fill)
```

## RPi4 power-cut matrix (P1–P7)

| # | Cut point | Observed boot | Journal tail | Pass |
|---|---|---|---|---|
| P1 | inbox copy | | | |
| P2 | verify | | | |
| P3 | extraction | | | |
| P4 | after STAGE_OK | | | |
| P5 | after COMMIT | | | |
| P6 | selftest | | | |
| P7 | state write | | | |
