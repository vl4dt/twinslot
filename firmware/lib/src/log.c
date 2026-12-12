#include <stdio.h>
#include <stdarg.h>

#include "twinslot/log.h"

void ts_log(int level, const char *fmt, ...)
{
    va_list ap;

    fprintf(stderr, level == 2 ? "ERROR: " : "INFO:  ");
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fputc('\n', stderr);
}
