#define _POSIX_C_SOURCE 200809L

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include "twinslot/journal.h"
#include "twinslot/error.h"

#include "harness.h"

static void make_tmp_dir(char *out, size_t cap)
{
    snprintf(out, cap, "/tmp/twinslot-j-XXXXXX");
    if (mkdtemp(out) == NULL) {
        perror("mkdtemp");
        ts_test_failures++;
        out[0] = '\0';
    }
}

static void cleanup(const char *dir, const char *name)
{
    char path[512];

    snprintf(path, sizeof path, "%s/%s", dir, name);
    remove(path);
    rmdir(dir);
}

static void test_append_and_read(void)
{
    char dir[256];
    char path[512];
    ts_journal_t j;
    ts_journal_record_t recs[8];
    size_t n = 0;

    make_tmp_dir(dir, sizeof dir);
    snprintf(path, sizeof path, "%s/journal.log", dir);

    CHECK(ts_journal_open(&j, path) == TS_OK);
    CHECK(j.next_seq == 1u);
    CHECK(ts_journal_append(&j, TS_EV_UPDATE_RECEIVED, TS_SLOT_NONE, 0,
                            "1.0.0", "received") == TS_OK);
    CHECK(ts_journal_append(&j, TS_EV_STAGE_BEGIN, TS_SLOT_B, 0,
                            "2.0.0", "begin") == TS_OK);
    CHECK(ts_journal_append(&j, TS_EV_STAGE_OK, TS_SLOT_B, 0,
                            "2.0.0", "ok") == TS_OK);
    ts_journal_close(&j);

    CHECK(ts_journal_read(path, recs, 8, &n) == TS_OK);
    CHECK(n == 3u);
    CHECK(recs[0].seq == 1u && recs[1].seq == 2u && recs[2].seq == 3u);
    CHECK(recs[0].event == TS_EV_UPDATE_RECEIVED);
    CHECK(recs[1].event == TS_EV_STAGE_BEGIN);
    CHECK(recs[1].slot == TS_SLOT_B);
    CHECK(strcmp(recs[1].version, "2.0.0") == 0);
    CHECK(strcmp(recs[2].detail, "ok") == 0);

    cleanup(dir, "journal.log");
}

static void test_corrupt_record_stops_parse(void)
{
    char dir[256];
    char path[512];
    ts_journal_t j;
    ts_journal_record_t recs[8];
    size_t n = 0;
    FILE *f;
    long pos = (long)TS_JOURNAL_RECORD_SIZE + 40;

    make_tmp_dir(dir, sizeof dir);
    snprintf(path, sizeof path, "%s/journal.log", dir);

    CHECK(ts_journal_open(&j, path) == TS_OK);
    CHECK(ts_journal_append(&j, TS_EV_BOOT_START, TS_SLOT_A, 0, "1.0.0", "a") == TS_OK);
    CHECK(ts_journal_append(&j, TS_EV_UPDATE_RECEIVED, TS_SLOT_NONE, 0, "2.0.0", "b") == TS_OK);
    CHECK(ts_journal_append(&j, TS_EV_VERIFY_OK, TS_SLOT_NONE, 0, "2.0.0", "c") == TS_OK);
    ts_journal_close(&j);

    f = fopen(path, "r+b");
    CHECK(f != NULL);
    CHECK(fseek(f, pos, SEEK_SET) == 0);
    CHECK(fputc(0xFF, f) != EOF);
    CHECK(fclose(f) == 0);

    CHECK(ts_journal_read(path, recs, 8, &n) == TS_OK);
    CHECK(n == 1u); /* first record valid, second corrupted, parse stops */

    cleanup(dir, "journal.log");
}

static void test_partial_tail_ignored(void)
{
    char dir[256];
    char path[512];
    ts_journal_t j;
    ts_journal_record_t recs[8];
    size_t n = 0;
    FILE *f;

    make_tmp_dir(dir, sizeof dir);
    snprintf(path, sizeof path, "%s/journal.log", dir);

    CHECK(ts_journal_open(&j, path) == TS_OK);
    CHECK(ts_journal_append(&j, TS_EV_BOOT_START, TS_SLOT_A, 0, "1.0.0", "a") == TS_OK);
    CHECK(ts_journal_append(&j, TS_EV_BOOT_CONFIRMED, TS_SLOT_A, 0, "1.0.0", "b") == TS_OK);
    ts_journal_close(&j);

    f = fopen(path, "ab");
    CHECK(f != NULL);
    CHECK(fwrite("partial!!", 1, 9, f) == 9);
    CHECK(fclose(f) == 0);

    CHECK(ts_journal_read(path, recs, 8, &n) == TS_OK);
    CHECK(n == 2u);

    cleanup(dir, "journal.log");
}

static void test_last_seq(void)
{
    char dir[256];
    char path[512];
    ts_journal_t j;
    uint64_t seq = 0;

    make_tmp_dir(dir, sizeof dir);
    snprintf(path, sizeof path, "%s/journal.log", dir);

    CHECK(ts_journal_open(&j, path) == TS_OK);
    CHECK(ts_journal_append(&j, TS_EV_BOOT_START, TS_SLOT_A, 0, NULL, NULL) == TS_OK);
    CHECK(ts_journal_append(&j, TS_EV_BOOT_TRY, TS_SLOT_A, 0, NULL, NULL) == TS_OK);
    ts_journal_close(&j);

    CHECK(ts_journal_last_seq(path, &seq) == TS_OK);
    CHECK(seq == 2u);

    cleanup(dir, "journal.log");
}

int main(void)
{
    RUN_TEST(test_append_and_read);
    RUN_TEST(test_corrupt_record_stops_parse);
    RUN_TEST(test_partial_tail_ignored);
    RUN_TEST(test_last_seq);
    TEST_MAIN_END;
}
