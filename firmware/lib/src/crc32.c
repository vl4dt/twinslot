#include "twinslot/crc32.h"

/* T07: implement IEEE 802.3 CRC-32. See docs/FORMATS.md §3. */
uint32_t ts_crc32(const void *data, size_t len)
{
    (void)data;
    (void)len;
    return 0u;
}
