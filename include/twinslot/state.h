#ifndef TWINSLOT_STATE_H
#define TWINSLOT_STATE_H

#include <stddef.h>
#include "twinslot/format.h"

#define TS_STATE_DIR_MAX 256

/* Parse one 64-byte state buffer (validates magic + CRC + slot ranges).
 * Returns TS_OK or TS_E_STATE. */
int ts_state_parse(const uint8_t *buf, size_t len, ts_state_t *out);

/* Load the valid copy with the highest seq from <dir>/state.a|state.b.
 * Returns TS_E_STATE if neither copy is valid (caller runs RECOVERY). */
int ts_state_load(const char *dir, ts_state_t *out);

/* Fresh state: active=A, trial=none, boots=0, max=3, seq=1; writes one copy. */
int ts_state_init(const char *dir, ts_state_t *out);

/* Save: computes seq = max(valid seq)+1, writes to the copy with the lower
 * seq (or an invalid/absent one), fsyncs file + directory. Never writes both
 * copies with the same seq. On success *out (if non-NULL) has the saved state. */
int ts_state_save(const char *dir, const ts_state_t *in, ts_state_t *out);

#endif /* TWINSLOT_STATE_H */
