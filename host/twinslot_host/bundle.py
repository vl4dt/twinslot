"""Bundle format reference implementation (docs/FORMATS.md §2).

FROZEN CONTRACT. Implement these functions exactly; the tests in
host/tests/test_bundle.py are the acceptance criteria.
"""

from __future__ import annotations

import hashlib
import json
import os
import struct
from pathlib import Path

MAGIC = b"TSB1"
FORMAT_VERSION = 1
HEADER_SIZE = 104
MANIFEST_MAX = 65_536
PAYLOAD_MAX = 512 * 1024 * 1024
SIGN_DOMAIN = b"TWINSLOT-BUNDLE-V1\x00"

_HEADER = struct.Struct("<4sHHQQ64s8s8s")


class BundleError(Exception):
    """Raised for any invalid bundle. .reason is a short stable string."""

    def __init__(self, reason: str, detail: str = "") -> None:
        self.reason = reason
        super().__init__(f"{reason}: {detail}" if detail else reason)


def canonical_json(obj: dict) -> bytes:
    """Canonical manifest bytes: sorted keys, no whitespace, UTF-8.

    Must match:
      json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    """
    raise NotImplementedError("T04: implement canonical_json")


def manifest_hash(manifest: dict) -> bytes:
    """SHA-512 over the canonical manifest bytes (32/64 bytes, no hex)."""
    raise NotImplementedError("T04: implement manifest_hash")


def key_id(pubkey: bytes) -> bytes:
    """First 8 bytes of SHA-512(pubkey)."""
    raise NotImplementedError("T04: implement key_id")


def keygen(seed: bytes | None = None) -> dict:
    """Create an Ed25519 keypair.

    Returns {"seed_hex", "public_key_hex", "key_id_hex"}. When seed is given
    (32 bytes), the result is deterministic; this is how test fixtures are
    generated. Production callers pass seed=None.
    """
    raise NotImplementedError("T04: implement keygen")


def build_manifest(
    payload: bytes,
    *,
    version: str,
    min_version: str = "0.0.0",
    product: str = "twinslot-demo",
    hw: str = "rpi4",
    slot_kind: str = "dir",
    created: str | None = None,
    key_id_hex: str = "",
) -> dict:
    """Build the manifest dict described in FORMATS §2.1.

    `key_id_hex` is the 16-hex-char id of the signing key (see key_id()).
    pack() requires it to match the signing seed. Raises BundleError for
    invalid semver, version <= min_version, unsupported slot_kind, or
    oversize payload.
    """
    raise NotImplementedError("T04: implement build_manifest")


def pack(payload: bytes, manifest: dict, seed: bytes, out_path: Path) -> None:
    """Write a signed .tsb container to out_path.

    Validates that manifest payload_size/payload_sha512 match `payload`.
    Writes atomically via a temporary file in the same directory.
    """
    raise NotImplementedError("T05: implement pack")


def verify(path: Path, pubkey: bytes) -> dict:
    """Fully verify a bundle. Returns the parsed manifest dict.

    Checks magic, format version, exact file size, manifest size cap, payload
    size cap, canonical JSON, payload hash, key id, Ed25519 signature, and
    version fields. Raises BundleError on any failure.
    """
    raise NotImplementedError("T05: implement verify")


def inspect(path: Path) -> dict:
    """Return header + manifest without cryptographic verification.

    {"format_version", "manifest_len", "payload_len", "key_id",
     "signature_hex", "manifest"}
    """
    raise NotImplementedError("T05: implement inspect")


def check_version(manifest: dict, current_version: str | None) -> None:
    """Anti-rollback policy (SPEC FR-1): version > min_version and, when given,
    version != current_version and version > current_version."""
    raise NotImplementedError("T05: implement check_version")


def load_keyfile(path: Path) -> dict:
    """Load a keygen() JSON file. Validates the public key against the seed."""
    raise NotImplementedError("T05: implement load_keyfile")
