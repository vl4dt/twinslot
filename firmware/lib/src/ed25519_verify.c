#include "twinslot/ed25519_verify.h"

/* T03: wrap TweetNaCl crypto_sign_open. See docs/FORMATS.md §2.2. */
int ts_ed25519_verify(const uint8_t *msg, size_t msg_len,
                      const uint8_t sig[64], const uint8_t pk[32])
{
    (void)msg;
    (void)msg_len;
    (void)sig;
    (void)pk;
    return 0;
}
