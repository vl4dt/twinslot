#define _POSIX_C_SOURCE 200809L

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "twinslot/bundle.h"
#include "twinslot/error.h"

#include "harness.h"

#define FIXTURES "firmware/lib/test/fixtures"

/* RFC 8032 test 1 public key; matches fixtures/test_key.json. */
static const uint8_t TEST_PK[32] = {
    0xd7, 0x5a, 0x98, 0x01, 0x82, 0xb1, 0x0a, 0xb7,
    0xd5, 0x4b, 0xfe, 0xd3, 0xc9, 0x64, 0x07, 0x3a,
    0x0e, 0xe1, 0x72, 0xf3, 0xda, 0xa6, 0x23, 0x25,
    0xaf, 0x02, 0x1a, 0x68, 0xf7, 0x07, 0x51, 0x1a
};

static int read_file(const char *path, uint8_t **data, size_t *len)
{
    FILE *f = fopen(path, "rb");
    long size;
    uint8_t *buf;

    if (f == NULL) {
        return -1;
    }
    if (fseek(f, 0, SEEK_END) != 0) {
        fclose(f);
        return -1;
    }
    size = ftell(f);
    if (size < 0 || fseek(f, 0, SEEK_SET) != 0) {
        fclose(f);
        return -1;
    }
    buf = malloc((size_t)size);
    if (buf == NULL && size > 0) {
        fclose(f);
        return -1;
    }
    if (size > 0 && fread(buf, 1, (size_t)size, f) != (size_t)size) {
        free(buf);
        fclose(f);
        return -1;
    }
    fclose(f);
    *data = buf;
    *len = (size_t)size;
    return 0;
}

static void test_valid_fixture(void)
{
    ts_bundle_info_t info;

    memset(&info, 0, sizeof info);
    CHECK(ts_bundle_verify_file(FIXTURES "/valid.tsb", TEST_PK, &info) == TS_OK);
    CHECK(strcmp(info.version, "2.0.0") == 0);
    CHECK(strcmp(info.min_version, "1.0.0") == 0);
    CHECK(info.format_version == 1);
    CHECK(info.payload_len > 0u);
}

static void test_bad_signature_rejected(void)
{
    ts_bundle_info_t info;

    CHECK(ts_bundle_verify_file(FIXTURES "/bad_sig.tsb", TEST_PK, &info) == TS_E_VERIFY);
}

static void test_bad_payload_rejected(void)
{
    ts_bundle_info_t info;

    CHECK(ts_bundle_verify_file(FIXTURES "/bad_payload.tsb", TEST_PK, &info) == TS_E_VERIFY);
}

static void test_truncated_rejected(void)
{
    ts_bundle_info_t info;

    CHECK(ts_bundle_verify_file(FIXTURES "/truncated.tsb", TEST_PK, &info) != TS_OK);
}

static void test_version_policy(void)
{
    ts_bundle_info_t info;

    memset(&info, 0, sizeof info);
    CHECK(ts_bundle_verify_file(FIXTURES "/valid.tsb", TEST_PK, &info) == TS_OK);
    CHECK(ts_bundle_check_version(&info, "1.0.0") == TS_OK);
    CHECK(ts_bundle_check_version(&info, "2.0.0") == TS_E_VERSION);
    CHECK(ts_bundle_check_version(&info, "3.0.0") == TS_E_VERSION);
}

static void test_downgrade_rejected(void)
{
    ts_bundle_info_t info;

    memset(&info, 0, sizeof info);
    CHECK(ts_bundle_verify_file(FIXTURES "/downgrade.tsb", TEST_PK, &info) == TS_OK);
    CHECK(strcmp(info.version, "0.9.0") == 0);
    CHECK(ts_bundle_check_version(&info, "1.0.0") == TS_E_VERSION);
}

static void test_tampered_copy_rejected(void)
{
    uint8_t *data = NULL;
    size_t len = 0;
    ts_bundle_info_t info;
    FILE *f;

    CHECK(read_file(FIXTURES "/valid.tsb", &data, &len) == 0);
    CHECK(len > 0u);
    data[len - 1] ^= 0xFF;
    f = fopen("/tmp/twinslot-tampered.tsb", "wb");
    CHECK(f != NULL);
    CHECK(fwrite(data, 1, len, f) == len);
    CHECK(fclose(f) == 0);
    CHECK(ts_bundle_verify_file("/tmp/twinslot-tampered.tsb", TEST_PK, &info) == TS_E_VERIFY);
    remove("/tmp/twinslot-tampered.tsb");
    free(data);
}

int main(void)
{
    RUN_TEST(test_valid_fixture);
    RUN_TEST(test_bad_signature_rejected);
    RUN_TEST(test_bad_payload_rejected);
    RUN_TEST(test_truncated_rejected);
    RUN_TEST(test_version_policy);
    RUN_TEST(test_downgrade_rejected);
    RUN_TEST(test_tampered_copy_rejected);
    TEST_MAIN_END;
}
