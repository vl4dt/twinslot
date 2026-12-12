#include "twinslot/manifest.h"
#include "twinslot/error.h"

/* T09 helper: schema-specific extraction from canonical manifest JSON. */
int ts_manifest_get_str(const char *json, size_t len, const char *key,
                        char *out, size_t cap)
{
    (void)json;
    (void)len;
    (void)key;
    (void)out;
    (void)cap;
    return TS_E_NOTIMPL;
}

int ts_manifest_get_u64(const char *json, size_t len, const char *key,
                        uint64_t *out)
{
    (void)json;
    (void)len;
    (void)key;
    (void)out;
    return TS_E_NOTIMPL;
}
