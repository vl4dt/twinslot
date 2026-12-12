#!/bin/sh
# Provision the QNX boot hook that starts bootcheck (task T14).
# This is a deliberately fail-fast stub: it must never modify a target until
# docs/BOOTCHAIN.md records the chosen mechanism and a backup exists.
#
# Usage: scripts/provision-boot-hook.sh qnxuser@<host>
set -eu

HOST="${1:-}"
if [ -z "$HOST" ]; then
    echo "usage: $0 qnxuser@<host>" >&2
    exit 2
fi

echo "provision-boot-hook.sh is a T14 stub: not implemented yet." >&2
echo "First complete T02 and fill docs/BOOTCHAIN.md §1–§3." >&2
exit 1
