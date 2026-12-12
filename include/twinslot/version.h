#ifndef TWINSLOT_VERSION_H
#define TWINSLOT_VERSION_H

#include <stddef.h>

/* Basic "major.minor.patch" validation (digits + exactly two dots).
 * Returns 1 valid, 0 invalid. */
int ts_version_valid(const char *v);

/* Compare semver triples numerically: <0, 0, >0. Invalid versions compare
 * as 0.0.0. */
int ts_version_cmp(const char *a, const char *b);

#endif /* TWINSLOT_VERSION_H */
