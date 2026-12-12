#!/bin/sh
# Cross-compile TwinSlot target binaries. Requires a sourced QNX SDP
# environment (scripts/qnx-env.sh).
#
# Usage: scripts/build-target.sh [aarch64|x86_64]
set -eu

TARGET="${1:-aarch64}"

case "$TARGET" in
    aarch64) QNX_VARIANT=gcc_ntoaarch64le ;;
    x86_64)  QNX_VARIANT=gcc_ntox86_64 ;;
    *) echo "unknown target: $TARGET (use aarch64 or x86_64)" >&2; exit 2 ;;
esac

if ! command -v qcc >/dev/null 2>&1; then
    echo "qcc not found; run: . scripts/qnx-env.sh" >&2
    exit 1
fi

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"

CFLAGS="-V$QNX_VARIANT -std=c11 -Wall -Wextra -Werror -O2 -Iinclude -Ifirmware/third_party/tweetnacl"
OUT="build/$TARGET"
mkdir -p "$OUT/bin" "$OUT/lib"

OBJS=""
for src in firmware/lib/src/*.c; do
    obj="$OUT/lib/$(basename "${src%.c}").o"
    qcc $CFLAGS -c "$src" -o "$obj"
    OBJS="$OBJS $obj"
done

# TweetNaCl is third-party; don't fail the build on its warnings.
qcc -V$QNX_VARIANT -std=c11 -w -O2 -Iinclude -Ifirmware/third_party/tweetnacl \
    -c firmware/third_party/tweetnacl/tweetnacl.c -o "$OUT/lib/tweetnacl.o"
OBJS="$OBJS $OUT/lib/tweetnacl.o"

for app in otad otactl bootcheck demoapp; do
    APP_SRCS=$(find "firmware/target/$app" -maxdepth 1 -name '*.c' 2>/dev/null | sort)
    if [ -n "$APP_SRCS" ]; then
        # shellcheck disable=SC2086
        qcc $CFLAGS $APP_SRCS $OBJS -o "$OUT/bin/$app"
        echo "built $OUT/bin/$app"
    else
        echo "skip $app (no firmware/target/$app/*.c yet)"
    fi
done
