#include <string.h>

#include "twinslot/rollback.h"

#include "harness.h"

static ts_state_t make_state(uint8_t trial, uint8_t boots, uint8_t max)
{
    ts_state_t s;

    memset(&s, 0, sizeof s);
    s.magic = TS_STATE_MAGIC;
    s.active_slot = TS_SLOT_A;
    s.trial_slot = trial;
    s.trial_boots = boots;
    s.max_trial_boots = max;
    return s;
}

static void test_no_trial_is_noop(void)
{
    ts_state_t s = make_state(TS_SLOT_NONE, 0, 3);

    ts_rollback_on_trial_boot(&s);
    CHECK(s.trial_boots == 0u);
    CHECK(ts_rollback_step(&s, TS_BOOT_OK) == TS_ACTION_NONE);
    CHECK(ts_rollback_step(&s, TS_BOOT_SELFTEST_FAIL) == TS_ACTION_NONE);
}

static void test_trial_boot_increments(void)
{
    ts_state_t s = make_state(TS_SLOT_B, 0, 3);

    ts_rollback_on_trial_boot(&s);
    CHECK(s.trial_boots == 1u);
}

static void test_pass_confirms(void)
{
    ts_state_t s = make_state(TS_SLOT_B, 0, 3);

    ts_rollback_on_trial_boot(&s);
    CHECK(ts_rollback_step(&s, TS_BOOT_OK) == TS_ACTION_CONFIRM);
}

static void test_selftest_fail_below_limit(void)
{
    ts_state_t s = make_state(TS_SLOT_B, 0, 3);

    ts_rollback_on_trial_boot(&s);
    CHECK(ts_rollback_step(&s, TS_BOOT_SELFTEST_FAIL) == TS_ACTION_SELFTEST_FAIL);
}

static void test_boot_limit_forces_rollback(void)
{
    ts_state_t s = make_state(TS_SLOT_B, 3, 3);

    ts_rollback_on_trial_boot(&s);
    CHECK(s.trial_boots == 4u);
    /* Limit exceeded: rollback wins even if the selftest would pass. */
    CHECK(ts_rollback_step(&s, TS_BOOT_OK) == TS_ACTION_ROLLBACK);
    CHECK(ts_rollback_step(&s, TS_BOOT_SELFTEST_FAIL) == TS_ACTION_ROLLBACK);
}

static void test_third_boot_may_still_self_test(void)
{
    ts_state_t s = make_state(TS_SLOT_B, 2, 3);

    ts_rollback_on_trial_boot(&s);
    CHECK(s.trial_boots == 3u);
    CHECK(ts_rollback_step(&s, TS_BOOT_SELFTEST_FAIL) == TS_ACTION_SELFTEST_FAIL);
    CHECK(ts_rollback_step(&s, TS_BOOT_OK) == TS_ACTION_CONFIRM);
}

static void test_counter_saturates(void)
{
    ts_state_t s = make_state(TS_SLOT_B, 4, 3);

    ts_rollback_on_trial_boot(&s);
    CHECK(s.trial_boots <= 4u);
    CHECK(s.trial_boots >= 3u);
}

int main(void)
{
    RUN_TEST(test_no_trial_is_noop);
    RUN_TEST(test_trial_boot_increments);
    RUN_TEST(test_pass_confirms);
    RUN_TEST(test_selftest_fail_below_limit);
    RUN_TEST(test_third_boot_may_still_self_test);
    RUN_TEST(test_boot_limit_forces_rollback);
    RUN_TEST(test_counter_saturates);
    TEST_MAIN_END;
}
