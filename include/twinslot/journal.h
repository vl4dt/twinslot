#ifndef TWINSLOT_JOURNAL_H
#define TWINSLOT_JOURNAL_H

#include <stddef.h>
#include <stdint.h>
#include "twinslot/format.h"

#define TS_JOURNAL_PATH_MAX 256

typedef struct {
    int      fd;
    uint64_t next_seq;
    char     path[TS_JOURNAL_PATH_MAX];
} ts_journal_t;

/* Open (creating if needed). On success next_seq = last valid seq + 1. */
int ts_journal_open(ts_journal_t *j, const char *path);
void ts_journal_close(ts_journal_t *j);

/* Append one record, fsync it, return TS_OK. version/detail may be NULL.
 * Rotation: when the file would exceed TS_JOURNAL_MAX_BYTES, rename to
 * "<path>.1" (replacing) and start a new file; seq keeps increasing. */
int ts_journal_append(ts_journal_t *j, uint16_t event, uint8_t slot,
                      uint8_t result, const char *version, const char *detail);

/* Parse up to max records. Stops at the first invalid/partial record.
 * Returns TS_OK, sets *count (0 allowed). */
int ts_journal_read(const char *path, ts_journal_record_t *out, size_t max,
                    size_t *count);

/* Convenience: last valid seq, or 0 if none/invalid. Returns TS_OK. */
int ts_journal_last_seq(const char *path, uint64_t *seq_out);

#endif /* TWINSLOT_JOURNAL_H */
