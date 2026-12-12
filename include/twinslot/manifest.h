#ifndef TWINSLOT_MANIFEST_H
#define TWINSLOT_MANIFEST_H

#include <stddef.h>
#include <stdint.h>

/* Minimal, schema-specific JSON field extraction for the canonical manifest
 * (docs/FORMATS.md §2.1). Keys are top-level and never nested. This is NOT a
 * general JSON parser: it accepts exactly the manifest schema. */

/* Extract a string value for "key". Copies up to cap-1 bytes + NUL.
 * Returns TS_OK, TS_E_NOT_FOUND, TS_E_ARGUMENT (bad/oversize value). */
int ts_manifest_get_str(const char *json, size_t len, const char *key,
                        char *out, size_t cap);

/* Extract a non-negative integer value for "key". */
int ts_manifest_get_u64(const char *json, size_t len, const char *key,
                        uint64_t *out);

#endif /* TWINSLOT_MANIFEST_H */
