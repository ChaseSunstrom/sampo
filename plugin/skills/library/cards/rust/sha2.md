---
name: sha2
title: sha2 (RustCrypto)
area: rust
tags: [rust, hashing, sha256, sha512, digest, integrity]
detect: [dep:sha2]
related: [sha1, crypto-usage, password-hashing, secure-cookies]
---
RustCrypto sha2: SHA-2 digests (SHA-256, SHA-512) for Rust, for integrity checks, content addressing and building HMACs.

## Verify
- `git grep -nE "Sha256|Sha512" -- ':!*test*'`: every use is an integrity check, an identifier, or inside an HMAC.
- `cargo tree -i sha2 -e features`: which features (and which digest version) are enabled.
- `cargo test`: known-answer tests for the empty input pass.

## Test first
Pin a known-answer vector for the algorithm you use.
```rust
use sha2::{Digest, Sha256};

#[test]
fn sha256_of_empty_input() {
    let out = Sha256::digest(b"");
    assert_eq!(
        format!("{:x}", out),
        "e3b0c44298fc1c149afbf4c8996fb92427ae2e419b934ca495991b7852b855"
    );
}
```
The known-answer literal is the SHA-256 of the empty input; a wrong value here means the wrong algorithm is in use.

## Do
- Use `Sha256::digest(bytes)` for one-shot hashing and `new`/`update`/`finalize` for streams.
- Use SHA-256 as the default for checksums and content IDs; use SHA-512 where the spec asks for it.
- Build keyed MACs with the `hmac` crate over sha2, never by hashing `key || message` yourself.
- Hash files in fixed-size chunks so memory stays flat.
- Store digests as lowercase hex or raw bytes consistently, and document which.
- Pin the crate version; the `digest` trait family changes between majors.

## Avoid
- Plain SHA-256 for password storage. Use Argon2 or bcrypt (see the password-hashing card): a fast hash is cheap to brute-force.
- `SHA-256(key || message)` as a MAC. Use HMAC: the construction is vulnerable to length extension.
- Comparing a digest of a secret with `==`. Use constant-time comparison.
- Trusting a checksum that came from the same server as the file; it proves transfer integrity, not origin. Verify a signature.
- Hashing with `Digest::digest` on an enormous input read into memory. Stream it.
- Mixing hex and base64 digests in one field.
- Using a truncated digest as a unique ID without measuring the collision risk for your volume.

## Review
- [ ] SHA-2 is used for integrity, IDs, or inside HMAC, not for passwords.
- [ ] MACs use the `hmac` crate.
- [ ] Digests of secrets are compared in constant time.
- [ ] Large inputs are streamed.
- [ ] The encoding (hex or raw) is one choice across the code.
