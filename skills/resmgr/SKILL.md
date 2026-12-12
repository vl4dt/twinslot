---
name: resmgr
description: Build QNX resource managers for TwinSlot, including /dev/twinslot/status, /history, and /control with read/write handlers and dispatch loop. Use for tasks T11–T13 or whenever QNX IPC, dispatch, OCB offsets, or resmgr_attach behavior is involved.
---

# QNX Resource Manager Pattern (canonical skeleton)

Three paths, three attrs, one dispatch loop. No custom OCB needed: identify the
file via `ocb->attr`. This pattern is known-good; adapt names, not structure.

```c
#include <sys/iofunc.h>
#include <sys/dispatch.h>
#include <sys/neutrino.h>
#include <string.h>
#include <stdio.h>
#include <errno.h>

static resmgr_connect_funcs_t connect_funcs;
static resmgr_io_funcs_t     io_funcs;
static iofunc_attr_t         attr_status, attr_history, attr_control;

/* Return text for status/history; return length. */
static int build_status(char *buf, size_t n);
static int build_history(char *buf, size_t n, int limit);

static int io_read(resmgr_context_t *ctp, io_read_t *msg, RESMGR_OCB_T *ocb)
{
    int st = iofunc_read_verify(ctp, msg, ocb, NULL);
    if (st != EOK) return st;
    if (msg->i.nbytes == 0) return EOK;

    char buf[2048];
    int len = (ocb->attr == &attr_history) ? build_history(buf, sizeof buf, 50)
                                            : build_status(buf, sizeof buf);
    if (ocb->offset >= (off_t)len) return EOK;              /* EOF */

    int avail  = len - (int)ocb->offset;
    int nbytes = avail < msg->i.nbytes ? avail : msg->i.nbytes;
    MsgReply(ctp->rcvid, nbytes, buf + ocb->offset, nbytes);
    ocb->offset += nbytes;
    return _RESMGR_NOREPLY;
}

static int handle_control(const char *cmd);   /* your job dispatch */

static int io_write(resmgr_context_t *ctp, io_write_t *msg, RESMGR_OCB_T *ocb)
{
    int st = iofunc_write_verify(ctp, msg, ocb, NULL);
    if (st != EOK) return st;

    char buf[512];
    int n = msg->i.nbytes;
    if (n <= 0 || n >= (int)sizeof buf) return EINVAL;
    if (resmgr_msgread(ctp, buf, n, sizeof(msg->i)) != n) return EFAULT;
    buf[n] = '\0';

    int rc = (ocb->attr == &attr_control) ? handle_control(buf) : EACCES;
    if (rc != EOK) return rc;
    MsgReply(ctp->rcvid, n, NULL, 0);
    return _RESMGR_NOREPLY;
}

int main(void)
{
    dispatch_t *dpp = dispatch_create();
    if (!dpp) return 1;

    iofunc_funcs_set(&connect_funcs);            /* defaults */
    iofunc_funcs_set(&io_funcs);
    io_funcs.read  = io_read;
    io_funcs.write = io_write;

    iofunc_attr_init(&attr_status,  S_IFCHR | 0444, NULL, 0);
    iofunc_attr_init(&attr_history, S_IFCHR | 0444, NULL, 0);
    iofunc_attr_init(&attr_control, S_IFCHR | 0222, NULL, 0);

    resmgr_attr_t rattr;
    memset(&rattr, 0, sizeof rattr);
    rattr.nparts_max = 1;
    rattr.msg_max_size = 2048;

    if (resmgr_attach(dpp, &rattr, "/dev/twinslot/status",  _FTYPE_ANY, 0,
                      &connect_funcs, &io_funcs, &attr_status) < 0) return 2;
    if (resmgr_attach(dpp, &rattr, "/dev/twinslot/history", _FTYPE_ANY, 0,
                      &connect_funcs, &io_funcs, &attr_history) < 0) return 2;
    if (resmgr_attach(dpp, &rattr, "/dev/twinslot/control", _FTYPE_ANY, 0,
                      &connect_funcs, &io_funcs, &attr_control) < 0) return 2;

    dispatch_context_t *ctp = dispatch_context_alloc(dpp);
    for (;;) {
        if (dispatch_block(ctp) < 0) return 3;
        dispatch_handler(ctp);
    }
}
```

## Rules for this codebase

- Worker thread for staging; dispatch thread never blocks on I/O.
- `control` verbs: `update <path>`, `rollback`, `confirm`, `abort`.
  Reply **after parsing**, not after the update finishes (async model).
- Status text format is fixed in `docs/SPEC.md` §6. Do not invent fields.
- `MsgReply` to a read that produced 0 bytes = EOF; use `ocb->offset`.
- Use `resmgr_msgread`, never `MsgRead` (the data is part of the message).
- One mutex protects the job + status structs. Copy strings under the lock.

## Debugging

```bash
ls -la /dev/twinslot/
cat /dev/twinslot/status
echo 'rollback' > /dev/twinslot/control
pidin | grep otad
slog2info -w | grep -i twinslot
```

If `cat` hangs: the handler did not reply and did not return
`_RESMGR_NOREPLY`. If `open` fails: attach path missing or permissions wrong.
