#include "twinslot/state.h"
#include "twinslot/error.h"

int ts_state_parse(const uint8_t *buf, size_t len, ts_state_t *out)
{
    (void)buf;
    (void)len;
    (void)out;
    return TS_E_NOTIMPL;
}

int ts_state_load(const char *dir, ts_state_t *out)
{
    (void)dir;
    (void)out;
    return TS_E_NOTIMPL;
}

int ts_state_init(const char *dir, ts_state_t *out)
{
    (void)dir;
    (void)out;
    return TS_E_NOTIMPL;
}

int ts_state_save(const char *dir, const ts_state_t *in, ts_state_t *out)
{
    (void)dir;
    (void)in;
    (void)out;
    return TS_E_NOTIMPL;
}
