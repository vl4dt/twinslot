# RPi4 Boot Chain Findings (fill during T02)

> Status: **UNFILLED** — the boot-spike task must complete this file before T14.
> Owner: boot-spike executor. Do not guess; every claim needs a command/output.

## 1. QSTI image facts

| Item | Value (fill) |
|---|---|
| QSTI package | `com.qnx.qnx800.quickstart.rpi4` |
| Boot partition device | (e.g., `/dev/hd0t12`, FAT32, mounted `/boot`) |
| Kernel/IFS file name(s) | (e.g., `kernel8.img`? `qnx-ifs`? other) |
| Bootloader config file | (e.g., `config.txt`; paste relevant lines) |
| Firmware files observed | (start4.elf, fixup4.dat, ...) |
| IFS size / location | |
| Writable /usr device | (e.g., `/dev/hd0t178`) |
| Writable /data device | (e.g., `/dev/hd0t179`) |

Commands used:

```bash
# host, with SD mounted
lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINT
mkdir -p /mnt/qnxboot && sudo mount /dev/sdX1 /mnt/qnxboot
ls -la /mnt/qnxboot
cat /mnt/qnxboot/config.txt
# target
df -h; mount | head -20; ls -la /boot; cat /boot/config.txt
```

## 2. Boot hook candidates (test each)

| Candidate | Exists? | Runs at boot? | Writable? | Chosen? |
|---|---|---|---|---|
| `/usr/etc/rc.d/rc.local` | | | | |
| `/etc/rc.d/rc.local` | | | | |
| `/proc/boot/rc.local` (IFS) | | | | |
| QSTI session/launcher script (find with `grep -r`) | | | | |
| Custom IFS via `mkifs` (fallback) | | | | |

Commands used:

```bash
find /etc /usr/etc -maxdepth 3 -name 'rc*' -o -name '*.sh' 2>/dev/null
grep -R "rc.d\|rc.local\|startup" /etc /usr/etc 2>/dev/null | head
pidin | head -30
```

## 3. Decision

- **Chosen boot hook mechanism:** (e.g., append one line to `/usr/etc/rc.d/rc.local`)
- **Exact provisioning command:**
  ```sh
  # fill in
  ```
- **Fallback if hook fails:** rebuild IFS with `mkifs` using the QSTI buildfile
  (document buildfile path and patch).
- **Evidence of success:** 3 consecutive reboots each produced a `BOOT_START`
  journal record (paste `otactl history --limit 3` output).

## 4. v2 notes — IFS-level A/B (not built)

- RPi firmware `tryboot` mechanism: investigate `tryboot.txt` behavior,
  `reboot "0 tryboot"` support on QNX, mailbox access (`/dev/rpi_mbox`?).
- Alternative: two `config.txt` variants + firmware boot flags.
- Risks: FAT writes are not atomic; must keep a recovery image and a
  physical reflash path.
- Decision: deferred until v1 ships (ADR-001, ADR-009).
