#!/bin/sh
# Deploy TwinSlot target binaries to a QNX device.
# Task T17 implements the real copy; this fail-fast stub prevents accidents.
#
# Usage: scripts/deploy.sh qnxuser@<host> aarch64
set -eu

HOST="${1:-}"
TARGET="${2:-aarch64}"

if [ -z "$HOST" ]; then
    echo "usage: $0 qnxuser@<host> [aarch64|x86_64]" >&2
    exit 2
fi

echo "deploy.sh is a T17 stub: not implemented yet." >&2
echo "It must copy build/$TARGET/bin/* to $HOST:/data/twinslot/bin/ atomically" >&2
echo "and restart otad. Write a BLOCKERS.md entry if T17 is blocked." >&2
exit 1
