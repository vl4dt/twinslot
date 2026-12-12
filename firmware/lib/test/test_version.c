#include "twinslot/version.h"

#include "harness.h"

static void test_valid_versions(void)
{
    CHECK(ts_version_valid("1.2.3") == 1);
    CHECK(ts_version_valid("0.0.0") == 1);
    CHECK(ts_version_valid("10.20.30") == 1);
}

static void test_invalid_versions(void)
{
    CHECK(ts_version_valid("1.2") == 0);
    CHECK(ts_version_valid("1.2.3.4") == 0);
    CHECK(ts_version_valid("a.b.c") == 0);
    CHECK(ts_version_valid("") == 0);
    CHECK(ts_version_valid(NULL) == 0);
}

static void test_compare(void)
{
    CHECK(ts_version_cmp("1.2.3", "1.2.3") == 0);
    CHECK(ts_version_cmp("1.2.3", "1.10.0") < 0);
    CHECK(ts_version_cmp("2.0.0", "1.9.9") > 0);
    CHECK(ts_version_cmp("1.2.3", "1.2.4") < 0);
}

int main(void)
{
    RUN_TEST(test_valid_versions);
    RUN_TEST(test_invalid_versions);
    RUN_TEST(test_compare);
    TEST_MAIN_END;
}
