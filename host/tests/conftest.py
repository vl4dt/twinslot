from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "host"))

# RFC 8032 test vector 1 key material. PUBLIC test data — never use for real
# signing. Kept in sync with firmware/lib/test/fixtures/test_key.json.
TEST_SEED = bytes.fromhex(
    "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
)
TEST_PUBKEY = bytes.fromhex(
    "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
)


@pytest.fixture
def seed() -> bytes:
    return TEST_SEED


@pytest.fixture
def pubkey() -> bytes:
    return TEST_PUBKEY


@pytest.fixture
def payload() -> bytes:
    return b"twinslot fixture payload\n"
