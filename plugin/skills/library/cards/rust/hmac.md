---
name: hmac
title: hmac (Rust)
area: rust
tags: [rust, crypto, hmac, mac, signing]
detect: [dep:hmac]
related: [sha2, blake3, chacha20poly1305]
---
hmac: the RustCrypto HMAC construction over any digest, used to authenticate messages with a shared secret.

## Verify
- `cargo tree -i hmac`: the crates that pull it in and the digest pairing.
- `cargo test`: RFC 4231 test vectors pass.
- `cargo audit`: no advisory for the RustCrypto crates in use.

## Test first
Pin an RFC 4231 vector and check verification of a tampered tag, so a broken comparison fails.
```rust
#[test]
fn verify_rejects_wrong_tag() {
    use hmac::{Hmac, Mac};
    use sha2::Sha256;
    let mut mac = <Hmac<Sha256>>::new_from_slice(b"key").unwrap();
    mac.update(b"message");
    let tag = mac.finalize().into_bytes();
    let mut check = <Hmac<Sha256>>::new_from_slice(b"key").unwrap();
    check.update(b"message");
    assert!(check.verify_slice(&tag).is_ok());
    let mut bad = <Hmac<Sha256>>::new_from_slice(b"key").unwrap();
    bad.update(b"messagE");
    assert!(bad.verify_slice(&tag).is_err());
}
```

## Do
- Verify tags with `verify_slice` (constant time), never by comparing the bytes of `finalize` with `==`.
- Pick a digest with a security margin, such as SHA-256 or SHA-512, through the `Hmac<D>` type parameter.
- Build a new `Hmac` per message, or call `reset`, so state from one message never leaks into the next.
- Use a key at least as long as the digest output, generated from the OS RNG.
- Add a purpose or version prefix to the signed bytes so one tag cannot pass for another use.
- Store tags in a fixed encoding (hex or base64) and decode before verifying.

## Avoid
- Comparing tags with `==` or `memcmp`: the early exit leaks timing. Use `verify_slice`.
- Using a raw hash in place of HMAC for authentication: it is open to length extension. Use HMAC.
- Verifying a truncated tag without a length check: a short tag can match a prefix. Require the full output length.
- Reusing one key for signing and for encryption: a flaw in one use breaks the other. Derive a key per purpose.
- Treating HMAC as encryption: the message stays readable. Pair it with a cipher or use an AEAD.
- Keys that are short human passwords: HMAC is fast, so they are guessable offline. Use a KDF first.

## Review
- [ ] Tags are verified with verify_slice.
- [ ] The full tag length is required.
- [ ] Keys are generated from the OS RNG and kept in a secret store.
- [ ] Signed bytes carry a purpose prefix.
