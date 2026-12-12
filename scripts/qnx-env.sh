#!/bin/sh
# Source this file in a shell before QNX cross-builds:
#   . scripts/qnx-env.sh
#
# Override QNX_ROOT if the SDP is installed elsewhere.

: "${QNX_ROOT:=$HOME/qnx800}"

if [ ! -f "$QNX_ROOT/qnxsdp-env.sh" ]; then
    echo "QNX SDP not found at $QNX_ROOT" >&2
    echo "Install QNX SDP 8.0 and set QNX_ROOT, or write a BLOCKERS.md entry." >&2
    return 1 2>/dev/null || exit 1
fi

# shellcheck disable=SC1090
. "$QNX_ROOT/qnxsdp-env.sh"

echo "QNX SDP ready: $(command -v qcc)"
