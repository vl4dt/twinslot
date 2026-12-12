#ifndef TWINSLOT_ERROR_H
#define TWINSLOT_ERROR_H

/* Portable library error codes. otad maps these to FORMATS §7 wire codes. */
#define TS_OK              0
#define TS_E_ARGUMENT     -1
#define TS_E_NOT_FOUND    -2
#define TS_E_VERIFY       -3
#define TS_E_VERSION      -4
#define TS_E_BUSY         -5
#define TS_E_IO           -6
#define TS_E_STATE        -7
#define TS_E_ROLLBACK     -8
#define TS_E_NOTIMPL     -99

#endif /* TWINSLOT_ERROR_H */
