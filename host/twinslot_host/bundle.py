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
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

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


def _sign_message(manifest_bytes: bytes, payload: bytes) -> bytes:
    """DOMAIN || SHA512(manifest) || SHA512(payload)  (FORMATS §2.2)."""
    return (
        SIGN_DOMAIN
        + hashlib.sha512(manifest_bytes).digest()
        + hashlib.sha512(payload).digest()
    )


def pack(payload: bytes, manifest: dict, seed: bytes, out_path: Path) -> None:
    """Write a signed .tsb container to out_path.

    Validates that manifest payload_size/payload_sha512 match `payload`.
    Writes atomically via a temporary file in the same directory.
    """
    if manifest.get("payload_size") != len(payload):
        raise BundleError(
            "MANIFEST_MISMATCH",
            f"payload_size {manifest.get('payload_size')} != {len(payload)}",
        )
    if manifest.get("payload_sha512") != hashlib.sha512(payload).hexdigest():
        raise BundleError("MANIFEST_MISMATCH", "payload_sha512 does not match payload")

    private = Ed25519PrivateKey.from_private_bytes(seed)
    public = private.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    # FORMATS §2.1: pack() MUST reject a manifest whose key_id does not match
    # the signing key.
    if manifest.get("key_id") != key_id(public).hex():
        raise BundleError("KEY_ID_MISMATCH", "manifest key_id != signing key id")

    manifest_bytes = canonical_json(manifest)
    if len(manifest_bytes) > MANIFEST_MAX:
        raise BundleError("MANIFEST_TOO_LARGE", f"{len(manifest_bytes)} > {MANIFEST_MAX}")
    if len(payload) > PAYLOAD_MAX:
        raise BundleError("PAYLOAD_TOO_LARGE", f"{len(payload)} > {PAYLOAD_MAX}")

    signature = private.sign(_sign_message(manifest_bytes, payload))
    header = _HEADER.pack(
        MAGIC,
        FORMAT_VERSION,
        0,
        len(manifest_bytes),
        len(payload),
        signature,
        key_id(public),
        b"\x00" * 8,
    )

    out_path = Path(out_path)
    tmp_path = out_path.with_name(out_path.name + ".tmp")
    with open(tmp_path, "wb") as f:
        f.write(header)
        f.write(manifest_bytes)
        f.write(payload)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, out_path)


def _parse_container(data: bytes) -> tuple[dict, bytes, bytes]:
    """Parse a container into (header dict, manifest_bytes, payload).

    Raises BundleError on any structural violation. No crypto checks here.
    """
    if len(data) < HEADER_SIZE:
        raise BundleError("TRUNCATED", f"file smaller than {HEADER_SIZE}-byte header")
    (
        magic,
        format_version,
        _flags,
        manifest_len,
        payload_len,
        signature,
        hdr_key_id,
        _reserved,
    ) = _HEADER.unpack_from(data, 0)
    if magic != MAGIC:
        raise BundleError("BAD_MAGIC", f"magic {magic!r} != {MAGIC!r}")
    if format_version != FORMAT_VERSION:
        raise BundleError(
            "BAD_FORMAT", f"format_version {format_version} != {FORMAT_VERSION}"
        )
    if not 1 <= manifest_len <= MANIFEST_MAX:
        raise BundleError("BAD_MANIFEST_LEN", f"manifest_len {manifest_len}")
    if payload_len > PAYLOAD_MAX:
        raise BundleError("PAYLOAD_TOO_LARGE", f"payload_len {payload_len}")
    if len(data) != HEADER_SIZE + manifest_len + payload_len:
        raise BundleError(
            "BAD_SIZE",
            f"file size {len(data)} != {HEADER_SIZE} + {manifest_len} + {payload_len}",
        )
    manifest_bytes = data[HEADER_SIZE : HEADER_SIZE + manifest_len]
    payload = data[HEADER_SIZE + manifest_len :]
    header = {
        "format_version": format_version,
        "manifest_len": manifest_len,
        "payload_len": payload_len,
        "key_id": hdr_key_id.hex(),
        "signature": signature,
    }
    return header, manifest_bytes, payload


def verify(path: Path, pubkey: bytes) -> dict:
    """Fully verify a bundle. Returns the parsed manifest dict.

    Checks magic, format version, exact file size, manifest size cap, payload
    size cap, canonical JSON, payload hash, key id, Ed25519 signature, and
    version fields. Raises BundleError on any failure.
    """
    data = Path(path).read_bytes()
    header, manifest_bytes, payload = _parse_container(data)

    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BundleError("BAD_MANIFEST_JSON", str(exc)) from exc
    if not isinstance(manifest, dict):
        raise BundleError("BAD_MANIFEST_JSON", "manifest is not a JSON object")
    if canonical_json(manifest) != manifest_bytes:
        raise BundleError("NON_CANONICAL_MANIFEST", "manifest bytes are not canonical")

    if manifest.get("payload_sha512") != hashlib.sha512(payload).hexdigest():
        raise BundleError("PAYLOAD_HASH_MISMATCH", "payload SHA-512 != manifest")
    if manifest.get("payload_size") != len(payload):
        raise BundleError("PAYLOAD_SIZE_MISMATCH", "payload_size != actual payload")

    expected_key_id = key_id(pubkey).hex()
    if header["key_id"] != expected_key_id:
        raise BundleError("KEY_ID_MISMATCH", "header key_id != trusted key id")
    if manifest.get("key_id") != expected_key_id:
        raise BundleError("KEY_ID_MISMATCH", "manifest key_id != trusted key id")

    message = _sign_message(manifest_bytes, payload)
    try:
        public = Ed25519PublicKey.from_public_bytes(pubkey)
        public.verify(header["signature"], message)
    except Exception as exc:  # InvalidSignature or malformed key
        raise BundleError("BAD_SIGNATURE", str(exc)) from exc

    check_version(manifest, None)
    return manifest


def inspect(path: Path) -> dict:
    """Return header + manifest without cryptographic verification.

    {"format_version", "manifest_len", "payload_len", "key_id",
     "signature_hex", "manifest"}
    """
    data = Path(path).read_bytes()
    header, manifest_bytes, _payload = _parse_container(data)
    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BundleError("BAD_MANIFEST_JSON", str(exc)) from exc
    return {
        "format_version": header["format_version"],
        "manifest_len": header["manifest_len"],
        "payload_len": header["payload_len"],
        "key_id": header["key_id"],
        "signature_hex": header["signature"].hex(),
        "manifest": manifest,
    }


def check_version(manifest: dict, current_version: str | None) -> None:
    """Anti-rollback policy (SPEC FR-1): version > min_version and, when given,
    version != current_version and version > current_version."""
    ver = _semver_tuple(str(manifest.get("version", "")))
    floor = _semver_tuple(str(manifest.get("min_version", "")))
    if ver <= floor:
        raise BundleError(
            "BAD_VERSION",
            f"version {manifest.get('version')} must be > "
            f"min_version {manifest.get('min_version')}",
        )
    if current_version is not None:
        cur = _semver_tuple(current_version)
        if cur >= ver:
            raise BundleError(
                "ROLLBACK", f"version {manifest.get('version')} must be > current {current_version}"
            )


def load_keyfile(path: Path) -> dict:
    """Load a keygen() JSON file. Validates the public key against the seed."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BundleError("BAD_KEYFILE", str(exc)) from exc
    if not isinstance(data, dict) or "seed_hex" not in data or "public_key_hex" not in data:
        raise BundleError("BAD_KEYFILE", "missing seed_hex or public_key_hex")
    try:
        seed = bytes.fromhex(data["seed_hex"])
    except ValueError as exc:
        raise BundleError("BAD_KEYFILE", f"seed_hex is not hex: {exc}") from exc
    derived = keygen(seed)
    if derived["public_key_hex"] != data["public_key_hex"]:
        raise BundleError("BAD_KEYFILE", "public_key_hex does not match seed_hex")
    return data
