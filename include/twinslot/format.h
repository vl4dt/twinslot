#ifndef TWINSLOT_FORMAT_H
#define TWINSLOT_FORMAT_H

#include <stdint.h>

#define TS_BUNDLE_MAGIC0   'T'
#define TS_BUNDLE_MAGIC1   'S'
#define TS_BUNDLE_MAGIC2   'B'
#define TS_BUNDLE_MAGIC3   '1'
#define TS_BUNDLE_HDR_SIZE 104u
#define TS_MANIFEST_MAX    65536u
#define TS_PAYLOAD_MAX     (512ull * 1024ull * 1024ull)

#define TS_JOURNAL_MAGIC       0x314A5354u /* "TSJ1" LE */
#define TS_JOURNAL_RECORD_SIZE 128u
#define TS_JOURNAL_MAX_BYTES   (1u << 20)
#define TS_HISTORY_MAX         4096u

#define TS_STATE_MAGIC      0x31535354u /* "TSS1" LE */
#define TS_STATE_FILE_SIZE  64u

#define TS_KEY_ID_SIZE 8u
#define TS_VERSION_MAX 16u

enum ts_slot {
    TS_SLOT_A    = 0,
    TS_SLOT_B    = 1,
    TS_SLOT_NONE = 0xFF
};

enum ts_event {
    TS_EV_BOOT_START       = 1,
    TS_EV_UPDATE_RECEIVED  = 2,
    TS_EV_VERIFY_OK        = 3,
    TS_EV_VERIFY_FAIL      = 4,
    TS_EV_STAGE_BEGIN      = 5,
    TS_EV_STAGE_OK         = 6,
    TS_EV_STAGE_ABORT      = 7,
    TS_EV_COMMIT           = 8,
    TS_EV_BOOT_TRY         = 9,
    TS_EV_BOOT_CONFIRMED   = 10,
    TS_EV_SELFTEST_FAIL    = 11,
    TS_EV_ROLLBACK         = 12,
    TS_EV_RECOVERY         = 13
};

typedef struct __attribute__((packed)) {
    char     magic[4];         /* "TSB1" */
    uint16_t format_version;   /* 1 */
    uint16_t flags;            /* 0 */
    uint64_t manifest_len;
    uint64_t payload_len;
    uint8_t  signature[64];
    uint8_t  key_id[TS_KEY_ID_SIZE];
    uint8_t  reserved[8];
} ts_bundle_header_t;

typedef struct __attribute__((packed)) {
    uint32_t magic;            /* "TSJ1" */
    uint64_t seq;
    uint64_t time_ms;
    uint16_t event;
    uint8_t  slot;
    uint8_t  result;           /* 0 ok, 1 fail */
    char     version[24];
    char     detail[64];
    uint8_t  reserved[12];
    uint32_t crc32;
} ts_journal_record_t;

typedef struct __attribute__((packed)) {
    uint32_t magic;            /* "TSS1" */
    uint64_t seq;
    uint8_t  active_slot;
    uint8_t  trial_slot;
    uint8_t  trial_boots;
    uint8_t  max_trial_boots;
    char     version_active[TS_VERSION_MAX];
    char     version_trial[TS_VERSION_MAX];
    uint32_t flags;
    uint8_t  reserved[8];
    uint32_t crc32;
} ts_state_t;

_Static_assert(sizeof(ts_bundle_header_t) == TS_BUNDLE_HDR_SIZE, "bundle header size");
_Static_assert(sizeof(ts_journal_record_t) == TS_JOURNAL_RECORD_SIZE, "journal record size");
_Static_assert(sizeof(ts_state_t) == TS_STATE_FILE_SIZE, "state size");

#endif /* TWINSLOT_FORMAT_H */
