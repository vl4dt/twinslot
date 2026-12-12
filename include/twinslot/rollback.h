#ifndef TWINSLOT_ROLLBACK_H
#define TWINSLOT_ROLLBACK_H

#include "twinslot/format.h"

typedef enum {
    TS_ACTION_NONE          = 0,
    TS_ACTION_CONFIRM       = 1,
    TS_ACTION_SELFTEST_FAIL = 2,
    TS_ACTION_ROLLBACK      = 3
} ts_action_t;

typedef enum {
    TS_BOOT_OK            = 0,
    TS_BOOT_SELFTEST_FAIL = 1
} ts_boot_outcome_t;

/* Call once per boot before selftest, when a trial is pending:
 * increments trial_boots (saturating at max_trial_boots+1). No-op otherwise. */
void ts_rollback_on_trial_boot(ts_state_t *s);

/* Pure decision, evaluated AFTER ts_rollback_on_trial_boot:
 *   trial == NONE                   -> NONE
 *   trial_boots > max_trial_boots   -> ROLLBACK   (decision precedes selftest)
 *   outcome == OK                   -> CONFIRM
 *   outcome == SELFTEST_FAIL        -> SELFTEST_FAIL
 *
 * With max_trial_boots = 3, boots 1..3 may each attempt the selftest; the
 * fourth boot rolls back without running it.
 */
ts_action_t ts_rollback_step(const ts_state_t *s, ts_boot_outcome_t outcome);

#endif /* TWINSLOT_ROLLBACK_H */
