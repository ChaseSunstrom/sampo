---
name: sha1
title: sha1 (RustCrypto)
area: rust
tags: [rust, hashing, sha1, digest, checksums, legacy]
detect: [dep:sha1]
related: [sha2, crypto-usage, password-hashing, secrets-management]
---
RustCrypto sha1: the SHA-1 digest for Rust. Collisions are practical, so use it only for checksums and legacy formats.

## Verify
- `git grep -nE "sha1::|Sha1::" -- ':!*test*'`: every use is a checksum, a legacy format, or a documented exception.
- `cargo tree -i sha1`: the crate's dependents, so you know what pulls it in.
- `cargo test`: the known-answer test for the empty string passes.

## Test first
Pin a known-answer vector so an accidental change is caught.
```rust
use sha1::{Digest, Sha1};

#[test]
fn known_answer_for_abc() {
    let mut h = Sha1::new();
    h.update(b"abc");
    let hex = format!("{:x}", h.finalize());
    assert_eq!(hex, "a9993e364706816aba3e25717850c26c9cd0d89d");
}
```
The `Digest` trait must be in scope, or `update` and `finalize` do not resolve.

## Do
- Use it only where the format requires SHA-1, such as git object IDs or an existing protocol.
- Hash in streaming chunks with `update` for large files, then `finalize` once.
- Compare the output with a fixed known-answer vector in tests.
- Say in a comment which format needs it, so nobody reuses it for security.
- Prefer SHA-256 for any new checksum or identifier: see the sha2 card.
- Keep the hex formatting in one helper so the case and width are consistent.

## Avoid
- SHA-1 for signatures, certificates, or integrity against an attacker. Collisions are practical; use SHA-256 or better.
- SHA-1 for password storage. Use a password hash such as Argon2 (see the password-hashing card).
- Comparing digests of secrets with `==`. Use a constant-time comparison such as `subtle::ConstantTimeEq`.
- Forgetting `use sha1::Digest`: the methods are trait methods and will not resolve.
- Using `Sha1::digest` and `new` interchangeably without checking the output type.
- Hashing untrusted data of unbounded size in one buffer; stream it.
- Treating a matching SHA-1 as proof the content is authentic; it proves only that bytes are equal.

## Review
- [ ] SHA-1 is used only for checksums or a required legacy format.
- [ ] No security decision depends on a SHA-1 match.
- [ ] Digests of secrets are compared in constant time.
- [ ] Known-answer tests pin the output.
- [ ] A comment names the format that needs SHA-1.
