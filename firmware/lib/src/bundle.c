#include "twinslot/bundle.h"
#include "twinslot/error.h"

int ts_bundle_verify_file(const char *path, const uint8_t trusted_pk[32],
                          ts_bundle_info_t *info)
{
    (void)path;
    (void)trusted_pk;
    (void)info;
    return TS_E_NOTIMPL;
}

int ts_bundle_check_version(const ts_bundle_info_t *info,
                            const char *current_version)
{
    (void)info;
    (void)current_version;
    return TS_E_NOTIMPL;
}
