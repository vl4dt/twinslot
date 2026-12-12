#include "twinslot/journal.h"
#include "twinslot/error.h"

int ts_journal_open(ts_journal_t *j, const char *path)
{
    (void)j;
    (void)path;
    return TS_E_NOTIMPL;
}

void ts_journal_close(ts_journal_t *j)
{
    (void)j;
}

int ts_journal_append(ts_journal_t *j, uint16_t event, uint8_t slot,
                      uint8_t result, const char *version, const char *detail)
{
    (void)j;
    (void)event;
    (void)slot;
    (void)result;
    (void)version;
    (void)detail;
    return TS_E_NOTIMPL;
}

int ts_journal_read(const char *path, ts_journal_record_t *out, size_t max,
                    size_t *count)
{
    (void)path;
    (void)out;
    (void)max;
    (void)count;
    return TS_E_NOTIMPL;
}

int ts_journal_last_seq(const char *path, uint64_t *seq_out)
{
    (void)path;
    (void)seq_out;
    return TS_E_NOTIMPL;
}
