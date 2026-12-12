#define _POSIX_C_SOURCE 200809L

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include "twinslot/state.h"
#include "twinslot/error.h"

#include "harness.h"

static void make_tmp_dir(char *out, size_t cap)
{
    snprintf(out, cap, "/tmp/twinslot-s-XXXXXX");
    if (mkdtemp(out) == NULL) {
        perror("mkdtemp");
        ts_test_failures++;
        out[0] = '\0';
    }
}

static void cleanup(const char *dir)
{
    char path[512];

    snprintf(path, sizeof path, "%s/state.a", dir);
    remove(path);
    snprintf(path, sizeof path, "%s/state.b", dir);
    remove(path);
    rmdir(dir);
}

static int read_file(const char *path, uint8_t *buf, size_t cap, size_t *len)
{
    FILE *f = fopen(path, "rb");
    size_t n;

    if (f == NULL) {
        return -1;
    }
    n = fread(buf, 1, cap, f);
    fclose(f);
    *len = n;
    return 0;
}

static void test_init_defaults(void)
{
    char dir[256];
    ts_state_t s;

    make_tmp_dir(dir, sizeof dir);
    CHECK(ts_state_init(dir, &s) == TS_OK);
    CHECK(s.magic == TS_STATE_MAGIC);
    CHECK(s.seq == 1u);
    CHECK(s.active_slot == TS_SLOT_A);
    CHECK(s.trial_slot == TS_SLOT_NONE);
    CHECK(s.max_trial_boots == 3u);
    CHECK(strcmp(s.version_active, "") == 0);
    CHECK(ts_state_load(dir, &s) == TS_OK);
    CHECK(s.active_slot == TS_SLOT_A);
    cleanup(dir);
}

static void test_save_and_load(void)
{
    char dir[256];
    ts_state_t s;
    ts_state_t saved;

    make_tmp_dir(dir, sizeof dir);
    CHECK(ts_state_init(dir, &s) == TS_OK);

    s.active_slot = TS_SLOT_B;
    s.trial_slot = TS_SLOT_A;
    s.trial_boots = 1;
    snprintf(s.version_active, sizeof s.version_active, "2.0.0");
    snprintf(s.version_trial, sizeof s.version_trial, "1.0.0");

    CHECK(ts_state_save(dir, &s, &saved) == TS_OK);
    CHECK(saved.seq == 2u);
    CHECK(ts_state_load(dir, &s) == TS_OK);
    CHECK(s.seq == 2u);
    CHECK(s.active_slot == TS_SLOT_B);
    CHECK(s.trial_slot == TS_SLOT_A);
    CHECK(s.trial_boots == 1u);
    CHECK(strcmp(s.version_active, "2.0.0") == 0);

    CHECK(ts_state_save(dir, &s, &saved) == TS_OK);
    CHECK(saved.seq == 3u);
    cleanup(dir);
}

static void test_corrupt_newest_copy_falls_back(void)
{
    char dir[256];
    char path[512];
    ts_state_t s;
    ts_state_t a;
    ts_state_t b;
    uint8_t raw[128];
    size_t len = 0;
    int have_a;
    int have_b;
    const char *victim;
    FILE *f;

    make_tmp_dir(dir, sizeof dir);
    CHECK(ts_state_init(dir, &s) == TS_OK);
    s.active_slot = TS_SLOT_B;
    CHECK(ts_state_save(dir, &s, &s) == TS_OK);

    snprintf(path, sizeof path, "%s/state.a", dir);
    have_a = read_file(path, raw, sizeof raw, &len) == 0 && len == TS_STATE_FILE_SIZE &&
             ts_state_parse(raw, len, &a) == TS_OK;
    snprintf(path, sizeof path, "%s/state.b", dir);
    have_b = read_file(path, raw, sizeof raw, &len) == 0 && len == TS_STATE_FILE_SIZE &&
             ts_state_parse(raw, len, &b) == TS_OK;
    CHECK(have_a && have_b);

    victim = (a.seq > b.seq) ? "state.a" : "state.b";
    snprintf(path, sizeof path, "%s/%s", dir, victim);
    CHECK(read_file(path, raw, sizeof raw, &len) == 0);
    raw[60] ^= 0xFF; /* CRC of the newest copy */
    f = fopen(path, "wb");
    CHECK(f != NULL);
    CHECK(fwrite(raw, 1, TS_STATE_FILE_SIZE, f) == TS_STATE_FILE_SIZE);
    CHECK(fclose(f) == 0);

    CHECK(ts_state_load(dir, &s) == TS_OK);
    CHECK(s.seq == 1u); /* only the init copy is valid */
    cleanup(dir);
}

static void test_both_copies_corrupt(void)
{
    char dir[256];
    char path[512];
    ts_state_t s;
    FILE *f;

    make_tmp_dir(dir, sizeof dir);
    CHECK(ts_state_init(dir, &s) == TS_OK);

    snprintf(path, sizeof path, "%s/state.a", dir);
    f = fopen(path, "wb");
    CHECK(f != NULL);
    CHECK(fwrite("garbage", 1, 7, f) == 7);
    CHECK(fclose(f) == 0);

    snprintf(path, sizeof path, "%s/state.b", dir);
    f = fopen(path, "wb");
    CHECK(f != NULL);
    CHECK(fwrite("garbage", 1, 7, f) == 7);
    CHECK(fclose(f) == 0);

    CHECK(ts_state_load(dir, &s) == TS_E_STATE);
    cleanup(dir);
}

static void test_parse_rejects_bad_crc(void)
{
    ts_state_t s;
    uint8_t raw[TS_STATE_FILE_SIZE];

    memset(&s, 0, sizeof s);
    s.magic = TS_STATE_MAGIC;
    s.seq = 1;
    s.active_slot = TS_SLOT_A;
    s.trial_slot = TS_SLOT_NONE;
    s.max_trial_boots = 3;

    memcpy(raw, &s, sizeof raw);
    /* Compute no CRC: zero is almost certainly wrong for this payload. */
    CHECK(ts_state_parse(raw, sizeof raw, &s) == TS_E_STATE);
}

int main(void)
{
    RUN_TEST(test_init_defaults);
    RUN_TEST(test_save_and_load);
    RUN_TEST(test_corrupt_newest_copy_falls_back);
    RUN_TEST(test_both_copies_corrupt);
    RUN_TEST(test_parse_rejects_bad_crc);
    TEST_MAIN_END;
}
