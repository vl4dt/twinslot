---
name: crypto
description: Implement and test Ed25519 verification with vendored TweetNaCl plus SHA-512 hashing for TwinSlot bundles. Use for task T03 and whenever signatures, hashes, or crypto test vectors are involved.
---

# Crypto (TweetNaCl)

All target crypto is vendored TweetNaCl. Never link OpenSSL (ADR-002).

## 1. Ed25519 verification wrapper

TweetNaCl verifies a *signed message*: `sm = signature(64) || message`.
Our bundle message is 147 bytes (`19 + 64 + 64`); cap the wrapper at 256.

```c
#include <string.h>
#include "tweetnacl.h"
#include "twinslot/ed25519_verify.h"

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
    if (crypto_sign_open(m, &mlen, sm, 64ull + (unsigned long long)msg_len, pk) != 0) {
        return 0;
    }
    return mlen == msg_len;
}
```

`crypto_sign_open` returns 0 on success, -1 on any failure. It is constant-time
enough for verification; do not invent your own comparison.

## 2. SHA-512

```c
#include "tweetnacl.h"

uint8_t digest[64];
crypto_hash(digest, data, (unsigned long long)len);   /* SHA-512 */
```

## 3. Bundle signature message (FORMATS §2.2)

```c
/* "TWINSLOT-BUNDLE-V1" is 18 chars; sizeof includes the NUL = 19 bytes. */
static const uint8_t DOMAIN[] = "TWINSLOT-BUNDLE-V1";

uint8_t msg[sizeof DOMAIN + 64 + 64];
memcpy(msg, DOMAIN, sizeof DOMAIN);
crypto_hash(msg + sizeof DOMAIN, manifest_bytes, manifest_len);
crypto_hash(msg + sizeof DOMAIN + 64, payload_bytes, payload_len);
/* ts_ed25519_verify(msg, sizeof msg, header.signature, trusted_pk) */
```

`memcmp` is correct for comparing hashes and key ids; **never** `strcmp` on
binary data.

## 4. Tests

```bash
make test-ed25519     # RFC 8032 test 1 + negative cases
make test-bundle      # after fixtures exist (T06)
```

The RFC 8032 vector in `firmware/lib/test/test_ed25519.c` must pass before you
touch bundle verification. If it fails, the wrapper or the vendored file is
wrong — stop and write `BLOCKERS.md`.

## 5. Failure rules

- Return `0` for invalid signatures; never assert or exit inside the library.
- `ts_bundle_verify_file` maps a failed signature to `TS_E_VERIFY`.
- Do not log key material, seeds, or full signatures. Key ids are public.
