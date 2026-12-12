#ifndef TWINSLOT_BUNDLE_H
#define TWINSLOT_BUNDLE_H

#include <stddef.h>
#include <stdint.h>
#include "twinslot/format.h"

typedef struct {
    uint16_t format_version;
    uint64_t manifest_len;
    uint64_t payload_len;
    uint8_t  key_id[TS_KEY_ID_SIZE];
    char     version[TS_VERSION_MAX];
    char     min_version[TS_VERSION_MAX];
} ts_bundle_info_t;

/* Parse and fully verify <path> against trusted_pk (32 bytes).
 * Checks: magic/format, exact file size, manifest parse, payload SHA-512,
 * Ed25519 signature (FORMATS §2.2), key_id match, semver validity.
 * On success fills *info. On failure returns TS_E_VERIFY / TS_E_VERSION /
 * TS_E_IO / TS_E_ARGUMENT. Performs no filesystem writes. */
int ts_bundle_verify_file(const char *path, const uint8_t trusted_pk[32],
                          ts_bundle_info_t *info);

/* Same, but also enforces anti-rollback against the current version:
 * info.version must be > info.min_version and != current_version
 * (downgrade to an older version is rejected by the caller per SPEC FR-1;
 * this helper validates the floor). */
int ts_bundle_check_version(const ts_bundle_info_t *info,
                            const char *current_version);

#endif /* TWINSLOT_BUNDLE_H */
