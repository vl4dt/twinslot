---
name: powercut
description: Safely perform destructive power-loss and chaos tests on QNX targets (QEMU SIGKILL, RPi4 unplug) and verify crash-safe recovery from the journal and state copies. Use for tasks T16 and T18 or whenever testing an interrupted update, corrupted SD, or rollback.
---

# Power-Cut & Chaos Testing

## Safety first (RPi4)

1. **Backup the SD card** before any destructive test:
   ```bash
   lsblk -o NAME,SIZE,MODEL      # identify the card; confirm model+size twice
   sudo dd if=/dev/sdX of=backup-<date>.img bs=4M status=progress conv=fsync
   ```
2. Label physical cards with tape: `A=candidate`, `B=backup`, `C=chaos`.
3. Use a switchable power strip. Never yank the USB-C cable from a live Pi
   repeatedly — use the switch.
4. After each test: boot, capture `otactl history --limit 15`, record result in
   `docs/TRANSCRIPT.md`.

## QEMU power-cut (fast, repeatable)

Use `cache=none` on the qcow2 drive so host caching doesn't mask behavior.

```bash
# terminal 1
qemu-system-x86_64 ... -drive file=qnx.qcow2,if=virtio,cache=none ...

# terminal 2: start update, then kill at the right stage
ssh -p 2222 qnxuser@localhost '/data/twinslot/bin/otactl update /data/twinslot/inbox/2.0.0.tsb'
# watch journal until STAGE_BEGIN/COMMIT appears, then:
kill -9 "$(pgrep -f qnx.qcow2)"
```

Scripted version: `scripts/qemu-powercut.py --stage stage|commit --image qnx.qcow2`.
The script must print the exact journal tail after reboot.

## RPi4 power-cut procedure

1. Confirm the device is on the **test** SD card and the backup exists.
2. Start the update:
   ```bash
   ssh qnxuser@<pi> '/data/twinslot/bin/otactl update /data/twinslot/inbox/2.0.0.tsb &'
   ```
3. Watch the journal live:
   ```bash
   ssh qnxuser@<pi> 'tail -f /data/twinslot/journal.log | xxd'
   ```
   Or poll `otactl status` until the target event appears.
4. Flip the power strip off. Wait 5 seconds. Power on.
5. Capture evidence before touching anything else:
   ```bash
   ssh qnxuser@<pi> 'otactl status; otactl history --limit 15'
   ```
6. Compare against the expected row in `docs/TESTING.md` §7.

## Pass criteria

- Device always boots to a working version (A or B), never hangs.
- Journal parses; the expected tail event is present or the record is absent
  (never corrupt-then-continue).
- `state.a`/`state.b`: at least one valid copy; seq monotonic.

## Failure triage

| Symptom | First check |
|---|---|
| Boots to nothing | serial console; `ls /data/twinslot`; state CRC |
| Boots old version but trial flag set | `bootcheck` increment logic |
| Journal parse stops early | bit-flip in a record; CRC implementation |
| Both state copies invalid | write protocol wrote both (violation of FORMATS §4) |

## Anti-patterns

- Do not "simulate" power loss by `reboot` — that flushes caches and proves nothing.
- Do not test on the only SD card.
- Do not continue a test matrix after a failed recovery; fix the recovery path first.
- Do not delete the journal between tests; you need the sequence for evidence.
