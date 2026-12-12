#include "twinslot/rollback.h"

void ts_rollback_on_trial_boot(ts_state_t *s)
{
    (void)s;
}

ts_action_t ts_rollback_step(const ts_state_t *s, ts_boot_outcome_t outcome)
{
    (void)s;
    (void)outcome;
    return TS_ACTION_NONE;
}
