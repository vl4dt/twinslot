# Environment Setup (human steps)

The coding agent cannot install licensed software. A human does these once; the
agent verifies them in T01/T02 and records any gap in `BLOCKERS.md`.

## 1. QNX license and SDP 8.0

1. Create a free non-commercial account: <https://www.qnx.com/getqnx>.
2. Install **QNX Software Center (QSC)** and sign in.
3. Install these packages:
   - `com.qnx.qnx800` — QNX SDP 8.0 (compiler, headers, `mkifs`)
   - `com.qnx.qnx800.quickstart.rpi4` — Raspberry Pi 4 QSTI image
   - the QSTI QEMU package from the QNX Everywhere docs, if building without
     hardware: <https://www.qnx.com/developers/docs/qnxeverywhere/>
4. Verify from the repo:

   ```bash
   . scripts/qnx-env.sh
   qcc --version
   ```

   If this fails, the agent writes a `BLOCKERS.md` entry; it must not guess
   install paths.

## 2. Raspberry Pi 4 target

- 4× RPi4 8GB (available). Use one as the **test** device, keep one spare.
- 16GB+ SD cards, labeled with tape: `main`, `backup`, `chaos`.
- Flash the QNX QSTI image with Raspberry Pi Imager (custom image).
- Before first boot, configure networking (`/boot/network` or the documented
  QSTI config) and note the DHCP address.
- Strongly recommended: USB-TTL serial console at **115200 8N1** for boot
  debugging (networking comes up later than the boot hook).

Record for each Pi:

| Name | IP | Serial? | SD card | Notes |
|---|---|---|---|---|
| pi1 | | | | |
| pi2 | | | | |
| pi3 | | | | |
| pi4 | | | | |

## 3. Host machine

```bash
python3 --version          # 3.11+
gcc --version              # C11
python3 -m venv .venv
. .venv/bin/activate
pip install -r host/requirements.txt
make c-test                # expected red until implemented
```

## 4. Secrets and keys

- Signing keys live **outside the repo**: default `~/.twinslot/keys/dev.json`.
- The only key in the repo is the public RFC 8032 test vector in
  `firmware/lib/test/fixtures/test_key.json`.
- Never commit a real seed, private key, or generated bundle for a customer.

## 5. First hardware boot checklist

- [ ] Serial console shows the QSTI boot
- [ ] SSH works (`qnxuser@<ip>`)
- [ ] `/data` is writable and survives reboot
- [ ] NTP/time is sane (`date`) — journal timestamps matter for evidence
- [ ] SD backup taken before any destructive test (`dd` to a labeled image)

## 6. Known setup blockers

| Blocker | Unblock |
|---|---|
| No QNX license | Human registers at qnx.com/getqnx |
| `qcc` not found | Install `com.qnx.qnx800`, source `scripts/qnx-env.sh` |
| Pi not on network | Serial console; check `/boot/network` |
| No SD reader | USB reader + `lsblk`; never write an unidentified device |
| QEMU image missing | Install the QSTI QEMU package; use `cache=none` for power-cut tests |
