---
name: hex
title: hex (Rust)
area: rust
tags: [rust, hex, encoding, codec, bytes]
detect: [dep:hex]
related: [base64, blake3, sha2]
---
hex: encode bytes to hexadecimal text and decode it back, with errors that say which character failed.

## Verify
- `cargo tree -i hex`: which crates pull hex in and at which version.
- `cargo test`: encode and decode round trips and the error cases pass.
- `cargo clippy --all-targets -- -D warnings`: no warnings from the conversion code.

## Test first
Pin the lower-case output and the error on an odd-length or non-hex input, so a silent change fails.
```rust
#[test]
fn encodes_lower_case_and_rejects_bad_input() {
    assert_eq!(hex::encode([0xde, 0xad]), "dead");
    assert!(hex::decode("abc").is_err());
    assert!(hex::decode("zz").is_err());
}
```

## Do
- Use `hex::encode` for lower-case output and `hex::encode_upper` only where an upper-case format is required.
- Use `hex::decode_to_slice` when the output length is fixed, such as a 32-byte digest.
- Use the `FromHex` and `ToHex` traits to convert arrays directly, without an intermediate `Vec`.
- Decode external input inside an error path that reports the input source, not the raw value.
- Compare digests as bytes after decoding, not as hex strings with a case that may differ.
- Keep the same case convention across the whole system and write it into the format docs.

## Avoid
- Comparing hex strings from two sources without normalising case: `DEAD` and `dead` are equal bytes but unequal strings.
- Decoding into a `Vec` and then checking the length: a huge input allocates first. Check the length before decoding.
- Hex as a security control: it is an encoding, with no secrecy and no integrity.
- Storing hex in a fixed-width column without checking the length: a two-character-per-byte mismatch truncates data silently.
- Printing secret bytes in hex to logs: a hex dump of a key is the key. Log a fingerprint instead.
- Assuming an odd length is padded: `hex` rejects it. Fix the producer.

## Review
- [ ] One case convention is used across the system.
- [ ] Fixed-length values are decoded into fixed-size buffers.
- [ ] Input length is checked before decoding.
- [ ] Secret bytes are never logged as hex.
