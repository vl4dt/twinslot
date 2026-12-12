#include <string.h>

#include "twinslot/manifest.h"
#include "twinslot/error.h"

#include "harness.h"

static const char *JSON =
    "{\"format\":1,\"product\":\"twinslot-demo\",\"version\":\"2.0.0\","
    "\"min_version\":\"1.0.0\",\"payload_size\":123,"
    "\"payload_sha512\":\"deadbeef\"}";

static void test_get_string(void)
{
    char buf[16];

    CHECK(ts_manifest_get_str(JSON, strlen(JSON), "version", buf, sizeof buf) == TS_OK);
    CHECK(buf[0] == '2' && buf[4] == '\0');
    CHECK(ts_manifest_get_str(JSON, strlen(JSON), "product", buf, sizeof buf) == TS_OK);
    CHECK(buf[0] == 't');
}

static void test_get_u64(void)
{
    uint64_t v = 0;

    CHECK(ts_manifest_get_u64(JSON, strlen(JSON), "payload_size", &v) == TS_OK);
    CHECK(v == 123u);
    CHECK(ts_manifest_get_u64(JSON, strlen(JSON), "format", &v) == TS_OK);
    CHECK(v == 1u);
}

static void test_missing_and_errors(void)
{
    char buf[8];
    uint64_t v = 0;

    CHECK(ts_manifest_get_str(JSON, strlen(JSON), "nope", buf, sizeof buf) == TS_E_NOT_FOUND);
    CHECK(ts_manifest_get_u64(JSON, strlen(JSON), "nope", &v) == TS_E_NOT_FOUND);
    CHECK(ts_manifest_get_str(JSON, strlen(JSON), "version", buf, 4) == TS_E_ARGUMENT);
    CHECK(ts_manifest_get_u64(JSON, strlen(JSON), "version", &v) == TS_E_ARGUMENT);
}

int main(void)
{
    RUN_TEST(test_get_string);
    RUN_TEST(test_get_u64);
    RUN_TEST(test_missing_and_errors);
    TEST_MAIN_END;
}
