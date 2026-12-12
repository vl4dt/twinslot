#include <string.h>

#include "tweetnacl.h"
#include "twinslot/ed25519_verify.h"

/* T03: wrap TweetNaCl crypto_sign_open. See docs/FORMATS.md §2.2. */
int ts_ed25519_verify(const uint8_t *msg, size_t msg_len,
                      const uint8_t sig[64], const uint8_t pk[32])
{
    unsigned char sm[64 + 256];
    unsigned char m[256];
    unsigned long long mlen = 0;

    if (msg == NULL || sig == NULL || pk == NULL || msg_len > 256) {
        return 0;
    }
    memcpy(sm, sig, 64);
    memcpy(sm + 64, msg, msg_len);
    if (crypto_sign_open(m, &mlen, sm,
                         64ull + (unsigned long long)msg_len, pk) != 0) {
        return 0;
    }
    return mlen == msg_len;
}