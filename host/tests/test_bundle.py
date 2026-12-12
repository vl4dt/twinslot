from __future__ import annotations

import json
import struct
from pathlib import Path

import pytest

from twinslot_host import bundle
from twinslot_host.bundle import BundleError

from conftest import TEST_PUBKEY, TEST_SEED


def make_manifest(payload: bytes, **overrides) -> dict:
    fields = dict(
        version="2.0.0",
        min_version="1.0.0",
        product="twinslot-demo",
        hw="rpi4",
        slot_kind="dir",
        created="2026-12-11T18:00:00Z",
        key_id_hex=bundle.key_id(TEST_PUBKEY).hex(),
    )
    fields.update(overrides)
    return bundle.build_manifest(payload, **fields)


def pack(tmp_path: Path, payload: bytes, name: str = "2.0.0.tsb", **overrides) -> Path:
    out = tmp_path / name
    bundle.pack(payload, make_manifest(payload, **overrides), TEST_SEED, out)
    return out


# ---------------------------------------------------------------- canonical

def test_canonical_json_sorted_and_compact() -> None:
    assert bundle.canonical_json({"b": 1, "a": "x"}) == b'{"a":"x","b":1}'
    assert bundle.canonical_json({"z": [1, 2], "a": {"y": True, "x": None}}) == (
        b'{"a":{"x":null,"y":true},"z":[1,2]}'
    )


def test_manifest_hash_is_sha512_of_canonical_bytes() -> None:
    import hashlib

    m = {"a": 1}
    assert bundle.manifest_hash(m) == hashlib.sha512(b'{"a":1}').digest()


# --------------------------------------------------------------------- keys

def test_keygen_is_deterministic_from_seed() -> None:
    k = bundle.keygen(TEST_SEED)
    assert k["public_key_hex"] == TEST_PUBKEY.hex()
    assert k["seed_hex"] == TEST_SEED.hex()
    assert k["key_id_hex"] == bundle.key_id(TEST_PUBKEY).hex()


def test_key_id_matches_sha512_prefix() -> None:
    import hashlib

    assert bundle.key_id(TEST_PUBKEY) == hashlib.sha512(TEST_PUBKEY).digest()[:8]
    assert len(bundle.key_id(TEST_PUBKEY)) == 8


def test_load_keyfile_roundtrip(tmp_path: Path) -> None:
    k = bundle.keygen(TEST_SEED)
    path = tmp_path / "dev.json"
    path.write_text(json.dumps(k), encoding="utf-8")
    loaded = bundle.load_keyfile(path)
    assert loaded["public_key_hex"] == TEST_PUBKEY.hex()


# ----------------------------------------------------------------- manifest

def test_build_manifest_fields(payload: bytes) -> None:
    m = make_manifest(payload)
    assert m["format"] == 1
    assert m["product"] == "twinslot-demo"
    assert m["version"] == "2.0.0"
    assert m["min_version"] == "1.0.0"
    assert m["payload_size"] == len(payload)
    assert m["payload_sha512"] == __import__("hashlib").sha512(payload).hexdigest()
    assert m["key_id"] == bundle.key_id(TEST_PUBKEY).hex()


def test_build_manifest_uses_current_time_when_created_omitted(payload: bytes) -> None:
    m = bundle.build_manifest(
        payload,
        version="2.0.0",
        min_version="1.0.0",
        key_id_hex=bundle.key_id(TEST_PUBKEY).hex(),
    )
    assert m["created"].endswith("Z")


def test_build_manifest_rejects_version_not_above_min(payload: bytes) -> None:
    with pytest.raises(BundleError):
        make_manifest(payload, version="1.0.0", min_version="1.0.0")


def test_build_manifest_rejects_bad_semver(payload: bytes) -> None:
    with pytest.raises(BundleError):
        make_manifest(payload, version="v2")
    with pytest.raises(BundleError):
        make_manifest(payload, version="2.0")


def test_build_manifest_rejects_unknown_slot_kind(payload: bytes) -> None:
    with pytest.raises(BundleError):
        make_manifest(payload, slot_kind="ifs")


# --------------------------------------------------------------------- pack

def test_pack_verify_roundtrip(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    manifest = bundle.verify(path, TEST_PUBKEY)
    assert manifest == make_manifest(payload)
    assert path.stat().st_size == (
        bundle.HEADER_SIZE
        + len(bundle.canonical_json(manifest))
        + len(payload)
    )


def test_inspect_reads_header_and_manifest(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    info = bundle.inspect(path)
    assert info["format_version"] == 1
    assert info["payload_len"] == len(payload)
    assert info["key_id"] == bundle.key_id(TEST_PUBKEY).hex()
    assert info["manifest"]["version"] == "2.0.0"
    assert info["signature_hex"] == info["signature_hex"].lower()
    assert len(info["signature_hex"]) == 128


def test_pack_rejects_manifest_payload_mismatch(tmp_path: Path, payload: bytes) -> None:
    other = b"different payload\n"
    manifest = make_manifest(other)
    with pytest.raises(BundleError):
        bundle.pack(payload, manifest, TEST_SEED, tmp_path / "bad.tsb")


# ------------------------------------------------------------------- verify

def test_verify_rejects_bad_magic(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    data = bytearray(path.read_bytes())
    data[0:4] = b"XXXX"
    path.write_bytes(data)
    with pytest.raises(BundleError):
        bundle.verify(path, TEST_PUBKEY)


def test_verify_rejects_tampered_signature(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    data = bytearray(path.read_bytes())
    data[24] ^= 0x01
    path.write_bytes(data)
    with pytest.raises(BundleError):
        bundle.verify(path, TEST_PUBKEY)


def test_verify_rejects_tampered_manifest(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    data = bytearray(path.read_bytes())
    data[104 + 5] ^= 0x01
    path.write_bytes(data)
    with pytest.raises(BundleError):
        bundle.verify(path, TEST_PUBKEY)


def test_verify_rejects_tampered_payload(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    data = bytearray(path.read_bytes())
    data[-1] ^= 0x01
    path.write_bytes(data)
    with pytest.raises(BundleError):
        bundle.verify(path, TEST_PUBKEY)


def test_verify_rejects_wrong_public_key(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    other = bundle.keygen(b"\x00" * 32)
    with pytest.raises(BundleError):
        bundle.verify(path, bytes.fromhex(other["public_key_hex"]))


def test_verify_rejects_trailing_bytes(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    path.write_bytes(path.read_bytes() + b"x")
    with pytest.raises(BundleError):
        bundle.verify(path, TEST_PUBKEY)


def test_verify_rejects_truncation(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    path.write_bytes(path.read_bytes()[:-5])
    with pytest.raises(BundleError):
        bundle.verify(path, TEST_PUBKEY)


def test_verify_rejects_header_size_mismatch(tmp_path: Path, payload: bytes) -> None:
    path = pack(tmp_path, payload)
    data = bytearray(path.read_bytes())
    # manifest_len is at offset 8, little-endian u64
    (mlen,) = struct.unpack_from("<Q", data, 8)
    struct.pack_into("<Q", data, 8, mlen + 1)
    path.write_bytes(data)
    with pytest.raises(BundleError):
        bundle.verify(path, TEST_PUBKEY)


# ------------------------------------------------------------ anti-rollback

def test_check_version_accepts_newer(payload: bytes) -> None:
    m = make_manifest(payload)
    bundle.check_version(m, "1.0.0")
    bundle.check_version(m, None)


def test_check_version_rejects_current_and_downgrade(payload: bytes) -> None:
    m = make_manifest(payload)
    with pytest.raises(BundleError):
        bundle.check_version(m, "2.0.0")
    with pytest.raises(BundleError):
        bundle.check_version(m, "3.0.0")


def test_check_version_rejects_below_min_floor(payload: bytes) -> None:
    m = make_manifest(payload, version="1.5.0", min_version="1.2.0")
    broken = dict(m)
    broken["min_version"] = "1.9.0"
    with pytest.raises(BundleError):
        bundle.check_version(broken, "1.0.0")
