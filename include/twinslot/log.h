#ifndef TWINSLOT_LOG_H
#define TWINSLOT_LOG_H

/* Minimal portable logging. Target builds redirect stderr to slog2 later if
 * needed; v1 writes to stderr. */
void ts_log(int level, const char *fmt, ...);

#define TS_LOG_INFO(...) ts_log(1, __VA_ARGS__)
#define TS_LOG_ERR(...)  ts_log(2, __VA_ARGS__)

#endif /* TWINSLOT_LOG_H */
