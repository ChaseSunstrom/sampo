---
name: miniz-oxide
title: miniz-oxide (Rust)
area: rust
tags: [rust, compression, deflate, inflate, zlib]
detect: [dep:miniz-oxide]
related: [flate2, zstandard]
---
miniz-oxide: a pure-Rust DEFLATE and zlib codec (inflate and deflate) with no C dependency, usually reached through flate2.

## Verify
- `cargo tree -i miniz_oxide`: which crates pull it in, directly or through flate2.
- `cargo test`: compress-then-decompress round trips pass.
- `cargo clippy --all-targets -- -D warnings`: the codec calls are lint-clean.

## Test first
Round-trip a payload through the raw API and check it decodes to the same bytes.
```rust
#[test]
fn deflate_round_trip() {
    let data = b"abcabcabcabc".repeat(20);
    let packed = miniz_oxide::deflate::compress_to_vec(&data, 6);
    let out = miniz_oxide::inflate::decompress_to_vec(&packed).unwrap();
    assert_eq!(out, data);
}
```

## Do
- Use the zlib variants (`compress_to_vec_zlib`, `decompress_to_vec_zlib`) when the format has a zlib header.
- Use the size-limited decompress function for untrusted input, so a small stream cannot expand without bound.
- Pick a compression level from 0 to 10 for the workload; 6 is the usual default.
- Keep the whole buffer in memory only for small payloads; stream larger ones through flate2's adapters.
- Check the result of every call; decompression reports corrupt input as an error.
- Prefer flate2 in application code, since it offers the streaming API and the backend choice.

## Avoid
- Unlimited decompression of network input: a zip bomb turns a few KB into gigabytes. Use the limited call.
- Mixing raw deflate and zlib framing: the decoder fails on the header. Match the producer's format.
- Assuming output bytes stay the same across versions: the compressor may change its choices. Compare decoded data, not compressed bytes.
- Ignoring errors and using a partial output buffer: the truncated data looks valid. Stop on the first error.
- Calling the codec in a hot loop with fresh buffers: allocation dominates. Reuse buffers where the API allows.
- Treating compression as a security boundary: it hides nothing and can leak data size through its output length.

## Review
- [ ] Untrusted input goes through the size-limited decoder.
- [ ] The raw or zlib framing matches the producer.
- [ ] Every result is checked.
- [ ] Tests compare decoded bytes, not compressed bytes.
