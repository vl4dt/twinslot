# TwinSlot — Demo Video Plan (< 3 minutes)

Judges are not required to watch beyond 3:00. The video must show the project
running on the device it was built for. Target length: **2:40**.

## Story arc

> "Phones update safely. Cars, pumps, and trains running QNX don't.
> TwinSlot gives them the same guarantee — and we'll prove it by pulling the
> power plug mid-update on real hardware."

## Shot list

| Time | Shot | On screen | Voiceover |
|---|---|---|---|
| 0:00–0:12 | Title card + RPi rig | TwinSlot logo, 4 Pis powered | "Every connected device needs updates. A failed update can brick a car or a medical pump." |
| 0:12–0:25 | Problem | Single-slot diagram; red X over "write over running system" | "Most embedded systems overwrite the only copy — one power cut and it's dead." |
| 0:25–0:40 | Solution diagram | Animated A/B slots, journal, rollback loop | "TwinSlot stages a signed update into the inactive slot, journals every step, and only switches after the new version proves itself." |
| 0:40–1:10 | **Happy path** | Terminal + Pi LEDs: `otactl update --wait`; verify/stage/activate transcripts; reboot; `demoapp` prints 2.0.0 | "Signed bundle verified. Staged to slot B. Trial boot confirmed. The fleet is now on 2.0.0." |
| 1:10–1:45 | **POWER CUT** | Hand unplugs the Pi mid-write (countdown overlay); plug back; boot; `otactl history` shows ABORT; `demoapp` prints 1.0.0 | "Now the part every embedded engineer fears: power loss during an update. Watch. The device boots the untouched slot — zero corruption, full audit trail." |
| 1:45–2:10 | **Bad update rollback** | `selftest` fails 3×; next boot rolls back automatically; history shows SELFTEST_FAIL ×3 + ROLLBACK | "A bad release that passes signature checks but fails self-test is rolled back automatically. No truck roll." |
| 2:10–2:35 | **Fleet** | `fleetctl rollout` across 4 Pis; one host rolls back; table converges | "One command updates a fleet, with canary and automatic abort." |
| 2:35–2:55 | Close | Repo URL, license, evidence export | "Signed, crash-proof, auditable updates for QNX. TwinSlot — open source." |
| 2:55–3:00 | End card | QNX logo, "Built for QNX 8.0 on Raspberry Pi 4" | — |

## Recording checklist

- [ ] 4 Pis labeled, network stable, SSH keys ready
- [ ] Screens enlarged (`stty cols` / terminal font), dark theme
- [ ] `demoapp` banner visible on the Pi's HDMI or over SSH with `watch`
- [ ] Power cut demonstrated with a switchable power strip for drama + safety
- [ ] Backup SD cards at hand (one card per take)
- [ ] Record 4K or 1080p60; microphone separate if possible
- [ ] No third-party trademarks/music (rules §4). QNX logo usage in submission
      is fine as organizer; avoid car brand logos on props
- [ ] YouTube upload: public, title "TwinSlot — Crash-Proof A/B OTA Updates for QNX 8.0"
- [ ] Link pasted into Devpost submission field

## Terminal presets (use these exact commands)

```bash
# status
otactl status
# update (happy path)
otactl update /data/twinslot/inbox/2.0.0.tsb --wait
# after reboot
otactl status && cat /data/demoapp.version
# history
otactl history --limit 10
# power-cut aftermath
otactl history --limit 10
# rollback proof
otactl status
# fleet (host)
fleetctl rollout bundles/2.0.0.tsb --hosts pi1,pi2,pi3,pi4 --canary pi1
```

## Fallbacks

- If the RPi power-cut take fails 3 times: cut the video at the staging step
  and use a screen-recorded QEMU SIGKILL take (label it "QEMU power-loss
  simulation") — never fake the RPi shot.
- If fleet is flaky: show 2 Pis + `--dry-run` for the other 2.
- If the boot hook isn't ready: demo manual `otactl rollback` and state the
  automatic path as "shown on QEMU" with a clip.

## YouTube metadata

- Title: TwinSlot — Crash-Proof A/B OTA Updates for QNX 8.0
- Description: one paragraph + repo URL + build/run instructions link
- Visibility: Public (required)
- Category: Science & Technology
