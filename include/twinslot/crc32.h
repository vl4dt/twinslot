#ifndef TWINSLOT_CRC32_H
#define TWINSLOT_CRC32_H

#include <stddef.h>
#include <stdint.h>

/* IEEE 802.3 reflected CRC-32.
 * Check: ts_crc32("123456789", 9) == 0xCBF43926u. */
uint32_t ts_crc32(const void *data, size_t len);

#endif /* TWINSLOT_CRC32_H */
