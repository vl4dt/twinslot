# TweetNaCl (vendored)

- Source: https://tweetnacl.cr.yp.to/20140427/tweetnacl.c and `.h`
- Author: Daniel J. Bernstein et al.
- License: public domain
- Why: self-contained Ed25519 + SHA-512 for the QNX target. No OpenSSL.
- Local changes: none. Compiled with `-w` (third-party code, not modified).
- Used by: `firmware/lib/src/ed25519_verify.c` (T03).

The host reference implementation lives in `host/twinslot_host/bundle.py`
(Python `cryptography`), and RFC 8032 vectors in
`firmware/lib/test/test_ed25519.c` keep both sides honest.
