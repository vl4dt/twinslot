---
name: boot-spike
description: Investigate how the QNX Everywhere Raspberry Pi 4 image boots, find a writable boot hook that can auto-start bootcheck, and record the decision in docs/BOOTCHAIN.md. Use for task T02 or whenever the boot hook mechanism is unknown, broken, or needs re-verification.
---

# Boot-Chain Spike (T02)

Goal: answer **"how do we run `bootcheck` automatically at every boot?"** with
evidence, and fill `docs/BOOTCHAIN.md`. Timebox: 3 hours. If no hook is found,
stop and record the fallback (custom IFS via mkifs).

## 1. Flash and boot a Pi (or boot QEMU QSTI)

- Use Raspberry Pi Imager, custom image `qnx_sdp8.0_rpi4_quickstart_*.img`.
- Before first boot, edit `/boot/network` (or `wpa_supplicant.conf`) for network.
- Boot, find the IP (router DHCP table or serial console), SSH:
  ```bash
  ssh qnxuser@<ip>       # default password per QNX docs
  su -                   # root password per docs
  ```

## 2. Inspect the boot chain

On the host (SD mounted):
```bash
lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINT
sudo mount /dev/sdX1 /mnt/qnxboot
ls -la /mnt/qnxboot
cat /mnt/qnxboot/config.txt
```
Record every file and the exact `kernel=`/`include` lines in BOOTCHAIN §1.

On the target:
```bash
df -h
mount
ls -la /boot
cat /boot/config.txt
uname -a
```

## 3. Hunt for a boot hook (in this order)

```bash
# 1. rc scripts on writable filesystems
ls -la /usr/etc/rc.d /etc/rc.d 2>/dev/null
find /usr/etc /etc -maxdepth 3 \( -name 'rc*' -o -name '*.sh' \) 2>/dev/null

# 2. what starts services at boot
pidin | head -40
ls -la /proc/boot | head -40

# 3. who runs the login/session
psh -h   # or: pidin -p <pid>   for each suspicious process
```

Test each candidate by appending a harmless line that touches a temp file:
```sh
echo 'date >> /data/boothook-test.log' >> /usr/etc/rc.d/rc.local
reboot
# after reboot:
cat /data/boothook-test.log
```
Record pass/fail per candidate in BOOTCHAIN §2.

## 4. Fallback: custom IFS

Only if no writable hook exists:
1. Find the QSTI buildfile in the SDP:
   `find "$QNX_TARGET" -name '*rpi4*.build' -o -name '*.build' | grep -i rpi`
2. Copy it, add:
   ```text
   [+script] .script = {
       ...
       /data/twinslot/bin/bootcheck &
   }
   ```
3. Build with `mkifs`, flash, verify. This is slower and riskier; timebox 2h.

## 5. Decide and record

Fill `docs/BOOTCHAIN.md` §1–§3 completely:
- kernel/IFS file name and loader;
- chosen hook with exact provisioning command;
- 3-reboot evidence (`otactl history` output or the temp-file test repeated 3×).

**Acceptance:** a fresh reboot writes evidence that the hook ran, three times
in a row, and the file contains no `(fill)` placeholders. Commit:
`docs(boot): T02 boot chain findings`.
