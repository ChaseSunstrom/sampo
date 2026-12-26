---
name: base64
title: base64 (Rust)
area: rust
tags: [rust, base64, encoding, codec, engine]
detect: [dep:base64]
related: [hex, url, zeroize]
---
base64: encode and decode with an explicit engine, so the alphabet and padding are a decision, never an accident.

## Verify
- `cargo tree -i base64`: which crates pull base64 in and which version wins.
- `cargo test`: round trips and known vectors pass.
- `cargo clippy --all-targets -- -D warnings`: no warnings from the encoding code.

## Test first
Pin the RFC 4648 vectors so an engine change shows up as a red test.
```rust
#[test]
fn decodes_rfc4648_vector() {
    use base64::{engine::general_purpose::STANDARD, Engine as _};
    assert_eq!(STANDARD.decode("Zm9vYmFy").unwrap(), b"foobar");
    assert_eq!(STANDARD.encode(b"foobar"), "Zm9vYmFy");
}
```

## Do
- Choose the engine per format: `STANDARD` for MIME-style data, `URL_SAFE_NO_PAD` for tokens and URLs.
- Use `Engine::encode` and `Engine::decode` from `base64::engine::general_purpose`, not the deprecated top-level helpers.
- Size buffers with the engine's length helpers, or encode into one `String` with a single allocation.
- Decode untrusted input with the error handled: `DecodeError` names the bad byte and its offset, useful in logs.
- Keep decoded secrets in a type that zeroes on drop (see `zeroize`) when they must not linger.
- Use `Engine::decode_vec` or `decode_slice` when the output size is known, to avoid reallocations.

## Avoid
- Mixing alphabets: a standard-alphabet string sent to a URL-safe decoder fails on the plus and slash characters. Pick one alphabet per protocol and test both directions.
- Padding assumptions: a `NO_PAD` string given to a padded engine fails. Match the producer's padding exactly.
- Base64 read as encryption: it is an encoding with no secrecy. Pair secrets with an AEAD cipher.
- Decoding without a size cap: a giant input allocates a giant buffer. Check the length before decoding.
- Re-encoding in a loop for every field: encode once and reuse the string.
- Logging raw base64 payloads: they often carry credentials or personal data. Log the length instead.

## Review
- [ ] The engine (alphabet and padding) is named at each call site.
- [ ] Known vectors and a round trip are tested.
- [ ] Input length is capped before decoding untrusted data.
- [ ] Secrets are not logged in encoded form.
