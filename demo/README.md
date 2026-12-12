# Demo payloads

These are the software trees `otad` stages into slots. The bundle payload is a
tar archive of one directory:

```bash
tar -C demo/payload-2.0.0 -cf build/payload-2.0.0.tar .
```

| Directory | VERSION | selftest |
|---|---|---|
| `payload-1.0.0/` | 1.0.0 | exits 0 |
| `payload-2.0.0/` | 2.0.0 | exits 0 |
| `payload-bad/` | 2.0.0 | exits 1 (rollback demo) |

Every payload must contain `VERSION`, `bin/selftest`, and `bin/demoapp`; see
`docs/FORMATS.md` §5. On QNX these are plain `sh` scripts; no compiled app is
required for the update/rollback demo.

`demoapp` prints a version banner every second. `bootcheck` runs `selftest`
(10 s timeout) before starting `demoapp` from the active slot.
