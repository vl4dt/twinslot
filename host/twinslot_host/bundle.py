"""Bundle format reference implementation (docs/FORMATS.md §2).

FROZEN CONTRACT. Implement these functions exactly; the tests in
host/tests/test_bundle.py are the acceptance criteria.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import struct
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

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
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def manifest_hash(manifest: dict) -> bytes:
    """SHA-512 over the canonical manifest bytes (32/64 bytes, no hex)."""
    return hashlib.sha512(canonical_json(manifest)).digest()


def key_id(pubkey: bytes) -> bytes:
    """First 8 bytes of SHA-512(pubkey)."""
    return hashlib.sha512(pubkey).digest()[:8]


_SEMVER_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


def _semver_tuple(version: str) -> tuple[int, int, int]:
    """Parse a strict x.y.z version; raise BundleError on anything else."""
    if not isinstance(version, str) or not _SEMVER_RE.match(version):
        raise BundleError("BAD_VERSION", f"invalid semver: {version!r}")
    major, minor, patch = (int(part) for part in version.split("."))
    return (major, minor, patch)


def keygen(seed: bytes | None = None) -> dict:
    """Create an Ed25519 keypair.

    Returns {"seed_hex", "public_key_hex", "key_id_hex"}. When seed is given
    (32 bytes), the result is deterministic; this is how test fixtures are
    generated. Production callers pass seed=None.
    """
    if seed is None:
        seed = os.urandom(32)
    if len(seed) != 32:
        raise BundleError("BAD_SEED", f"seed must be 32 bytes, got {len(seed)}")
    private = Ed25519PrivateKey.from_private_bytes(seed)
    public = private.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    return {
        "seed_hex": seed.hex(),
        "public_key_hex": public.hex(),
        "key_id_hex": key_id(public).hex(),
    }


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
    if len(payload) > PAYLOAD_MAX:
        raise BundleError("PAYLOAD_TOO_LARGE", f"{len(payload)} > {PAYLOAD_MAX}")
    if slot_kind != "dir":
        raise BundleError("BAD_SLOT_KIND", f"unsupported slot_kind: {slot_kind!r}")
    ver = _semver_tuple(version)
    floor = _semver_tuple(min_version)
    if ver <= floor:
        raise BundleError(
            "BAD_VERSION", f"version {version} must be > min_version {min_version}"
        )
    if created is None:
        created = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "format": FORMAT_VERSION,
        "product": product,
        "version": version,
        "min_version": min_version,
        "hw": hw,
        "slot_kind": slot_kind,
        "payload_name": "payload.tar",
        "payload_size": len(payload),
        "payload_sha512": hashlib.sha512(payload).hexdigest(),
        "created": created,
        "key_id": key_id_hex,
    }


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
