---
name: rust-embed
title: rust-embed
area: rust
tags: [rust, embed, assets, static-files, compile-time, derive]
detect: [dep:rust-embed]
related: [axum, cargo, path-traversal, upload-security]
---
rust-embed: bake a folder of files into the binary with a derive macro, and look them up by relative path at runtime.

## Verify
- `cargo build --release && ls -la target/release/`: the binary grows by the size of the embedded assets.
- `cargo test`: lookups of known paths return the expected bytes.
- `git grep -nE "\.get\(" -- '*.rs'`: every lookup key comes from a fixed list or a validated path, not raw request input.

## Test first
Assert that a known asset is present and an unknown one is absent.
```rust
use rust_embed::RustEmbed;

#[derive(RustEmbed)]
#[folder = "tests/fixtures/assets/"]
struct Assets;

#[test]
fn serves_known_asset_and_misses_unknown() {
    assert!(Assets::get("index.html").is_some());
    assert!(Assets::get("../secret.txt").is_none());
}
```
The `#[folder]` path is relative to the crate's `Cargo.toml`.

## Do
- Put assets under a folder the crate owns, and set `#[folder]` relative to the manifest.
- Enable the `debug-embed` feature if debug builds must also embed. By default, debug builds read the folder from disk at runtime.
- Use `Assets::iter()` to list files at build time when you need a route table.
- Set a correct `Content-Type` from the path's extension, using a MIME helper (see `mime-guess`).
- Keep the embedded set small: large media belongs on a CDN or disk, not in the binary.
- Add a content hash to file names for cache busting, and emit the hashed names in templates.

## Avoid
- Passing request paths straight to `get`. Reject `..`, absolute paths and backslashes first, even though keyed lookup is safe.
- Relying on debug-build behaviour in production: the release build embeds, debug may read the disk. Test the release path.
- Embedding secrets or `.env` files: anyone with the binary can read them.
- Forgetting to rebuild after changing assets: Cargo only tracks the derive's folder when the crate is rebuilt. Use `cargo clean -p` or touch the source.
- Serving embedded files without a `Cache-Control` header: each request re-downloads them.
- Treating the `EmbeddedFile.data` as a copy-free string: it is a `Cow<[u8]>`; use `from_utf8` only where text is needed.
- Adding a huge folder without checking the binary size: measure it.

## Review
- [ ] Asset folder is inside the crate and set relative to the manifest.
- [ ] Request paths are validated before lookup.
- [ ] Release build serves the same files as the tests.
- [ ] No secrets in the embedded folder.
- [ ] Content types and cache headers are set.
- [ ] Binary size change is measured.
