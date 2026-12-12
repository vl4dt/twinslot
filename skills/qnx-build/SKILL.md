---
name: qnx-build
description: Set up the QNX 8.0 SDP toolchain, cross-compile TwinSlot for QEMU x86_64 or Raspberry Pi 4 aarch64, deploy over SSH, and read QNX logs. Use when building or running anything for QNX, when qcc or qnxsdp-env.sh is missing, or when deploying binaries to a target.
---

# QNX Build & Deploy

## 1. One-time SDP install (human-assisted)

1. Get a free non-commercial license: https://www.qnx.com/getqnx
   (sign in with myQNX, accept the license).
2. Install QNX Software Center (QSC), sign in, install:
   - `com.qnx.qnx800` (SDP 8.0)
   - `com.qnx.qnx800.quickstart.rpi4` (RPi image) if using hardware
   - QSTI for QEMU package (see QNX Everywhere docs) if using QEMU
3. Locate the environment script:
   ```bash
   ls ~/qnx800/qnxsdp-env.sh || find ~ -maxdepth 3 -name 'qnxsdp-env.sh' 2>/dev/null
   ```

## 2. Per-shell environment

```bash
export QNX_ROOT="$HOME/qnx800"
source "$QNX_ROOT/qnxsdp-env.sh"
qcc --version
```

If `qcc` is not found, STOP and write a BLOCKERS.md entry — do not guess paths.

## 3. Build commands (repo Makefile handles these)

```bash
make target TARGET=aarch64    # RPi4: qcc -Vgcc_ntoaarch64le
make target TARGET=x86_64     # QEMU:  qcc -Vgcc_ntox86_64
```

The Makefile must pass `-Wall -Wextra -Werror -std=c11`. If a QNX header is
missing, search the SDP: `find "$QNX_TARGET" -name '<header>.h'`.

## 4. Deploy to target

```bash
bash scripts/deploy.sh qnxuser@<host> aarch64
```

The script copies `build/aarch64/*` to `/data/twinslot/bin/` and restarts
`otad` (or prints instructions). Never overwrite a running binary in place —
copy to `.new`, `mv` into place, restart.

## 5. Run and observe

```bash
ssh qnxuser@<host>
/data/twinslot/bin/otactl status
slog2info -w | grep -i twinslot
pidin | grep -E 'otad|bootcheck|demoapp'
```

Serial console (recommended for boot debugging): 115200 8N1 on the Pi's UART
pins via a USB-TTL adapter; boot messages appear before networking.

## 6. QEMU target (no hardware)

Use the QSTI QEMU image per QNX docs. Boot it with a writable disk image and
port-forward SSH:

```bash
qemu-system-x86_64 -m 2G -smp 2 \
  -drive file=qnx-qsti.qcow2,if=virtio,cache=none \
  -netdev user,id=n1,hostfwd=tcp::2222-:22 -device virtio-net-pci,netdev=n1 \
  -nographic
```

`cache=none` matters: power-cut tests (`kill -9`) must not leave host page
cache lies. Prefer `cache=writethrough` if your QEMU build supports it.

## 7. Common failures

| Symptom | Cause | Fix |
|---|---|---|
| `qcc: command not found` | env not sourced | `source ~/qnx800/qnxsdp-env.sh` |
| `cannot find -lcrypto` | never use OpenSSL; use vendored TweetNaCl | build with our lib only |
| Target binary segfaults at start | wrong arch (x86 on aarch64) | `file build/*/otad`; rebuild correct TARGET |
| `scp` permission denied | key not installed | `ssh-copy-id qnxuser@host` |
| `slog2info` empty | daemon not logging to slog2 | check `TS_LOG` implementation; use stderr in dev |
