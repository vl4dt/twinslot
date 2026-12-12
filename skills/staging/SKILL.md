---
name: staging
description: Implement crash-safe staging of a verified TwinSlot payload into the inactive slot, including safe tar extraction and directory publication. Use for task T12 or whenever extraction, path validation, fsync, or slot renaming is involved.
---

# Staging (T12)

Input: a verified `.tsb` and the inactive slot (`B` when active is `A`).
Output: a complete slot tree, journaled `STAGE_BEGIN` → `STAGE_OK`, or
`STAGE_ABORT` with no change to the active slot.

## 1. Order of operations

```
verify (no writes)
  → wipe staging/ leftovers
  → write staging/payload.tar          (payload bytes from bundle offset 104+manifest_len)
  → validate tar entry names
  → extract to staging/<slot>.tmp
  → fsync files + staging dir
  → remove stale slots/<slot> (if present)
  → rename staging/<slot>.tmp → slots/<slot>
  → journal STAGE_OK
```

`STAGE_BEGIN` is journaled immediately before extraction; `STAGE_ABORT` on any
failure after it. A power cut at any point leaves the active slot untouched.

## 2. Safe tar extraction

Never pass untrusted names to a shell. Validate **every** listed entry first:

```c
static int safe_tar_name(const char *name)
{
    size_t i, len;

    if (name == NULL || name[0] == '\0' || name[0] == '/') {
        return 0;                          /* empty or absolute */
    }
    len = strlen(name);
    if (len > 255) {
        return 0;
    }
    for (i = 0; i + 1 < len; i++) {
        if (name[i] == '.' && name[i + 1] == '.') {
            return 0;                      /* any ".." component */
        }
        if (name[i] == '\\') {
            return 0;                      /* backslash tricks */
        }
    }
    return 1;
}
```

List with `tar -tf <payload.tar>` (fixed argv, no shell) and reject the whole
bundle if any name fails. Require `VERSION`, `bin/selftest`, and `bin/demoapp`
to be present after extraction.

Extract with fork/exec, never `system()`:

```c
pid_t pid = fork();
if (pid == 0) {
    execlp("tar", "tar", "-C", tmpdir, "-xf", tarpath, (char *)NULL);
    _exit(127);
}
waitpid(pid, &status, 0);
if (!WIFEXITED(status) || WEXITSTATUS(status) != 0) {
    /* STAGE_ABORT */
}
```

QSTI should ship `tar`; if `command -v tar` fails on the target, write a
`BLOCKERS.md` entry. The fallback is a minimal USTAR parser in
`firmware/lib/src/tar.c` (header 512, name 0, size at 124, typeflag at 156).

## 3. Stale inactive slot

`rename(tmp, slots/B)` fails if `slots/B` is a non-empty directory. After the
new tree is fully extracted and fsync'd:

1. Remove `slots/B` recursively (it is the **inactive** slot; active A is
   untouched). A power cut here leaves B absent, which is safe.
2. `rename(staging/B.tmp, slots/B)`.
3. `fsync` the `slots` directory.

Never remove the active slot, even if the bundle requests it. Determine the
inactive slot from state, not from the bundle manifest.

## 4. Failure mapping

| Failure | Journal | Return |
|---|---|---|
| tar entry unsafe | `STAGE_ABORT` | `TS_E_VERIFY` |
| extraction command failed | `STAGE_ABORT` | `TS_E_IO` |
| missing required file | `STAGE_ABORT` | `TS_E_VERIFY` |
| fsync/rename failed | `STAGE_ABORT` | `TS_E_IO` |
| power cut | (none) | next boot wipes `staging/` |

## 5. Acceptance

- Integration S1 stages the demo payload; `slots/B` contains the tree.
- S2 (power cut during staging): active A still boots, `staging/` is wiped or
  ignored, journal ends at `STAGE_BEGIN` or shows `STAGE_ABORT`.
- Never leave a half-written tree at `slots/<inactive>`.
