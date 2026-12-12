#ifndef TWINSLOT_ED25519_VERIFY_H
#define TWINSLOT_ED25519_VERIFY_H

#include <stddef.h>
#include <stdint.h>

/* Verify an Ed25519 signature (64 bytes) over msg with pk (32 bytes).
 * Returns 1 valid, 0 invalid (including malformed inputs). */
int ts_ed25519_verify(const uint8_t *msg, size_t msg_len,
                      const uint8_t sig[64], const uint8_t pk[32]);

#endif /* TWINSLOT_ED25519_VERIFY_H */
