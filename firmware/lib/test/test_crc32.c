#include "twinslot/crc32.h"

#include "harness.h"

static void test_known_check_value(void)
{
    CHECK(ts_crc32("123456789", 9) == 0xCBF43926u);
}

static void test_empty_input(void)
{
    CHECK(ts_crc32("", 0) == 0u);
    CHECK(ts_crc32(NULL, 0) == 0u);
}

int main(void)
{
    RUN_TEST(test_known_check_value);
    RUN_TEST(test_empty_input);
    TEST_MAIN_END;
}
