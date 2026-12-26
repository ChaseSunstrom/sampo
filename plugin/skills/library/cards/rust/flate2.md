---
name: flate2
title: flate2 (Rust)
area: rust
tags: [rust, compression, gzip, zlib, deflate]
detect: [dep:flate2]
related: [miniz-oxide, tar]
---
flate2: gzip, zlib and raw deflate streams through Read and Write adapters, with the encoder finished explicitly.

## Verify
- `cargo tree -i flate2`: the backend (miniz_oxide or zlib) and every crate that pulls it in.
- `cargo test`: round trips of compressed and decompressed data pass.
- `cargo clippy --all-targets -- -D warnings`: the stream code is lint-clean.

## Test first
Round-trip a payload and check that it shrinks, so a silent no-op fails.
```rust
#[test]
fn gzip_round_trip() {
    use flate2::{read::GzDecoder, write::GzEncoder, Compression};
    use std::io::{Read, Write};
    let data = b"hello hello hello hello".repeat(50);
    let mut enc = GzEncoder::new(Vec::new(), Compression::default());
    enc.write_all(&data).unwrap();
    let packed = enc.finish().unwrap();
    assert!(packed.len() < data.len());
    let mut out = Vec::new();
    GzDecoder::new(&packed[..]).read_to_end(&mut out).unwrap();
    assert_eq!(out, data);
}
```

## Do
- Call `finish()` on an encoder and handle its result; dropping an encoder may hide a write error.
- Use `MultiGzDecoder` when the input may hold several concatenated gzip members.
- Pick the wrapper for the format: `GzEncoder` for gzip, `ZlibEncoder` for zlib, `DeflateEncoder` for raw deflate.
- Wrap files in `BufReader` and `BufWriter`; the codec does many small reads and writes.
- Set `Compression::fast()` for hot paths and `best()` only for archives written once.
- Stream large files through the adapters instead of reading them whole.

## Avoid
- Forgetting `finish()`: the output is truncated and the reader fails at the end. Finish every encoder and check the result.
- Decompressing untrusted input without a size limit: a small zip bomb expands to gigabytes. Wrap the reader in `Read::take` with a cap.
- Assuming `GzDecoder` reads all members: it stops after the first. Use `MultiGzDecoder` for concatenated streams.
- Mixing up the formats: a gzip stream given to a zlib decoder fails with a header error. Match the producer's format.
- Unbuffered file I/O: byte-at-a-time syscalls. Add `BufReader` or `BufWriter`.
- Ignoring the backend: a zlib build changes output bytes. Do not compare compressed bytes across builds as a checksum.

## Review
- [ ] Every encoder is finished and its result checked.
- [ ] Decompression of untrusted data has a size cap.
- [ ] The right decoder (single or multi member) is used.
- [ ] Tests compare decoded bytes, not compressed bytes.
