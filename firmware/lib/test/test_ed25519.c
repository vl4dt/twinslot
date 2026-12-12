#include <stddef.h>
#include <stdint.h>

#include "twinslot/ed25519_verify.h"

#include "harness.h"

static const char *PK_HEX =
    "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a";

/* RFC 8032 §7.1 TEST 1: signature over the empty message. */
static const char *SIG_HEX =
    "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
    "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b";

static int hexval(char c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static int from_hex(const char *hex, uint8_t *out, size_t out_len)
{
    size_t i;

    for (i = 0; i < out_len; i++) {
        int hi = hexval(hex[i * 2]);
        int lo = hexval(hex[i * 2 + 1]);
        if (hi < 0 || lo < 0) {
            return -1;
        }
        out[i] = (uint8_t)((hi << 4) | lo);
    }
    return 0;
}

static void test_rfc8032_vector1(void)
{
    uint8_t pk[32];
    uint8_t sig[64];

    CHECK(from_hex(PK_HEX, pk, sizeof pk) == 0);
    CHECK(from_hex(SIG_HEX, sig, sizeof sig) == 0);
    CHECK(ts_ed25519_verify((const uint8_t *)"", 0, sig, pk) == 1);
}

static void test_flipped_signature_rejected(void)
{
    uint8_t pk[32];
    uint8_t sig[64];

    CHECK(from_hex(PK_HEX, pk, sizeof pk) == 0);
    CHECK(from_hex(SIG_HEX, sig, sizeof sig) == 0);
    sig[0] ^= 0x01;
    CHECK(ts_ed25519_verify((const uint8_t *)"", 0, sig, pk) == 0);
}

static void test_wrong_message_rejected(void)
{
    uint8_t pk[32];
    uint8_t sig[64];

    CHECK(from_hex(PK_HEX, pk, sizeof pk) == 0);
    CHECK(from_hex(SIG_HEX, sig, sizeof sig) == 0);
    CHECK(ts_ed25519_verify((const uint8_t *)"x", 1, sig, pk) == 0);
}

int main(void)
{
    RUN_TEST(test_rfc8032_vector1);
    RUN_TEST(test_flipped_signature_rejected);
    RUN_TEST(test_wrong_message_rejected);
    TEST_MAIN_END;
}
