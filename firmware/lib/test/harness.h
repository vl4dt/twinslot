#ifndef TS_TEST_HARNESS_H
#define TS_TEST_HARNESS_H

#include <stdio.h>

static int ts_test_failures = 0;

#define CHECK(cond)                                                        \
    do {                                                                   \
        if (!(cond)) {                                                     \
            fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond); \
            ts_test_failures++;                                            \
            return;                                                        \
        }                                                                  \
    } while (0)

#define RUN_TEST(fn)                                                       \
    do {                                                                   \
        int before_ = ts_test_failures;                                    \
        printf("RUN  %s\n", #fn);                                          \
        fn();                                                              \
        if (ts_test_failures == before_) {                                 \
            printf("ok   %s\n", #fn);                                      \
        }                                                                  \
    } while (0)

#define TEST_MAIN_END return ts_test_failures ? 1 : 0

#endif /* TS_TEST_HARNESS_H */
