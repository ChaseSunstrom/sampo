---
name: blake3
title: blake3 (Rust)
area: rust
tags: [rust, hash, blake3, checksum, keyed-hash]
detect: [dep:blake3]
related: [sha2, sha1, hmac]
---
blake3: a fast cryptographic hash with a keyed mode and a key-derivation mode, plus an incremental Hasher for large inputs.

## Verify
- `cargo tree -i blake3`: the crates that depend on it and the version in use.
- `cargo test`: digests of fixed inputs match the stored values.
- `cargo clippy --all-targets -- -D warnings`: the hashing code is lint-clean.

## Test first
Pin the digest of the empty input, so a changed implementation or a wrong call fails.
```rust
#[test]
fn empty_input_digest() {
    let h = blake3::hash(b"");
    assert_eq!(
        h.to_hex().as_str(),
        "af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262"
    );
}
```

## Do
- Use `blake3::hash` for one buffer and `Hasher::new()` with `update` and `finalize` for streams.
- Use `keyed_hash` for a MAC with a 32-byte key; it serves the role HMAC plays for other hashes.
- Use `derive_key` with a fixed, specific context string to derive subkeys from one secret.
- Compare digests as values (`Hash` implements equality) and use `to_hex` for display only.
- Stream big files through `Hasher::update_reader` with a buffered reader.
- Store digests with the algorithm name or a version prefix so a later switch is detectable.

## Avoid
- Using a plain hash as a password hash: it is too fast for passwords. Use Argon2 or scrypt.
- Reusing one derive_key context string for two purposes: the derived keys then collide in meaning. Use a distinct context per purpose.
- Hashing a whole large file into memory: it spikes resident memory. Stream it through update.
- Treating hash output as a random ID: it is deterministic. Use a random UUID or nonce for IDs.
- Comparing a keyed MAC with a timing-sensitive check: use constant-time equality from the subtle crate.
- Mixing keyed and unkeyed digests in one table: their values never match. Keep one mode per column.

## Review
- [ ] Digests in tests are pinned to known values.
- [ ] Keys for keyed hashing come from the OS RNG.
- [ ] Context strings for derive_key are unique per purpose.
- [ ] Large inputs stream, not buffer.
