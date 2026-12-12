# TwinSlot — Architecture Decision Records

Format: Context / Decision / Consequences. Append-only.

---

## ADR-001 — Directory slots for v1, IFS slots as v2 stretch
**Date:** 2026-12-11 · **Status:** accepted

**Context.** The RPi4 QSTI boots a stock IFS from the FAT partition; the exact
slot-selection mechanism is unknown until the boot spike. A wrong bet on
bootloader-level A/B could consume the whole schedule.

**Decision.** v1 updates a *software tree* (`/data/twinslot/slots/{A,B}`)
selected at boot by `bootcheck`; the OS IFS stays immutable. The bundle format
carries `slot_kind`, so an IFS backend can be added without format changes.

**Consequences.** Guaranteed-viable demo; the "A/B boot" story still holds at
the software-slot level. Whole-OS updates are a documented v2 feature. Judges
may ask about kernel updates — answer: bootloader slot switching is stubbed in
`docs/BOOTCHAIN.md` as v2 with a concrete design.

---

## ADR-002 — Vendored TweetNaCl instead of OpenSSL
**Date:** 2026-12-11 · **Status:** accepted

**Context.** QNX 8.0 ships OpenSSL, but linking it complicates cross-builds and
host unit tests; the crypto surface we need is three calls (Ed25519 verify,
SHA-512, signing tool-side).

**Decision.** Vendor TweetNaCl (public domain, 1 C file) for Ed25519 + SHA-512
on target and in host C tests. Python uses `cryptography` for signing; RFC 8032
vectors validate compatibility.

**Consequences.** Zero target dependencies; tests compile anywhere; auditable
crypto. Small risk: TweetNaCl is slow (irrelevant at our payload sizes).

---

## ADR-003 — SHA-512 everywhere, no SHA-256
**Date:** 2026-12-11 · **Status:** accepted

**Context.** TweetNaCl provides SHA-512 (`crypto_hash`) but not SHA-256.
Adding a second hash implementation doubles vendored code.

**Decision.** Use SHA-512 for manifest and payload digests; domain-separated
Ed25519 message (FORMATS §2.2). CRC-32 remains for journal/state integrity.

**Consequences.** One crypto dependency; hashes are 128 hex chars (slightly
longer logs, irrelevant).

---

## ADR-004 — Binary journal and state formats
**Date:** 2026-12-11 · **Status:** accepted

**Context.** Text logs are easier to eyeball but harder to make crash-safe and
CRC-clean in C; a small model is more likely to get fixed-size binary records
right.

**Decision.** Fixed 128-byte journal records, fixed 64-byte state records, both
with CRC-32 and monotonic sequence numbers. Human-readable views live in the CLI.

**Consequences.** Strict parsing rules required (partial tails, CRC flips).
CLI owns presentation; formats are frozen in `docs/FORMATS.md`.

---

## ADR-005 — One resource manager owns state
**Date:** 2026-12-11 · **Status:** accepted

**Context.** Multiple writers to state/journal invite corruption.

**Decision.** `otad` is the only process that writes the journal and state
during normal operation. `otactl` is a client of `/dev/twinslot`; `bootcheck`
writes only at boot, before `otad` starts.

**Consequences.** Clear ownership; testable. `bootcheck` and `otad` must agree
on file formats (shared lib). CLI cannot bypass the daemon.

---

## ADR-006 — Fleet rollout over SSH, no server
**Date:** 2026-12-11 · **Status:** accepted

**Context.** A cloud fleet server is a product feature, not a hackathon demo
feature; TLS/RBAC/tenancy would eat the schedule.

**Decision.** `fleetctl.py` orchestrates devices over SSH: scp bundle, run
`otactl`, poll status. Transport is abstracted (`Transport` interface) so a
real server can replace it later.

**Consequences.** Demo works with 4 Pis on a LAN; no cloud dependency; honest
security posture documented as roadmap.

---

## ADR-007 — Python host tooling, C target
**Date:** 2026-12-11 · **Status:** accepted

**Context.** Signing/bundling is host-side and best expressed with a mature
Ed25519 library. On-target crypto must be self-contained.

**Decision.** Python 3.11 + `cryptography` for `tsb.py`; C11 + TweetNaCl on
target. Bundle format is the shared contract, tested cross-implementation via
fixtures.

**Consequences.** Small model writes two languages but each has tight scope.
Cross-implementation tests catch format drift early.

---

## ADR-008 — CI covers host-only tests
**Date:** 2026-12-11 · **Status:** accepted

**Context.** QNX SDP requires a license and cannot run in GitHub Actions.

**Decision.** CI runs C unit tests (host gcc) + Python tests. QNX builds and
integration scenarios run locally; results recorded in `docs/TRANSCRIPT.md`.

**Consequences.** Red CI until M1 is expected and explained in README; after M1
CI must stay green.

---

## ADR-009 — No bootloader writes in v1
**Date:** 2026-12-11 · **Status:** accepted

**Context.** Writing the FAT boot partition during an update risks bricking the
one recovery path; the spike may not finish in time.

**Decision.** v1 never writes the FAT boot partition or the IFS. All update
artifacts live under `/data/twinslot/`. Boot hook provisioning is a one-time
manual step documented in `docs/BOOTCHAIN.md`.

**Consequences.** The demo cannot brick the OS image; power-cut tests are safe.
v2 design (tryboot/IFS slots) documented but not enabled.
