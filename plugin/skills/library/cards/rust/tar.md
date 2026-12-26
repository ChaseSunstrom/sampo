---
name: tar
title: tar (Rust crate)
area: rust
tags: [rust, archive, tar, unpack, streams, filesystem]
detect: [dep:tar]
related: [path-traversal, upload-security, tokio, rust-unsafe]
---
Rust tar crate: read and write tar archives over any reader or writer, with a safe per-entry unpack for untrusted input.

## Verify
- `git grep -nE "\.unpack\(|unpack_in" -- '*.rs'`: an archive from outside is unpacked only with `unpack_in` or behind a path check.
- `cargo test`: the archive tests pass, including the traversal case below.
- `git grep -nE "set_preserve_(permissions|ownerships)" -- '*.rs'`: permissions and owners are set on purpose, not left at a default that does not fit.

## Test first
Build an archive whose entry tries to escape the target folder, and assert it does not.
```rust
#[test]
fn does_not_unpack_outside_target() {
    let tmp = tempfile::tempdir().unwrap();
    let archive = build_tar_with_entry("../escape.txt", b"x"); // helper: writes the raw tar bytes
    let mut ar = tar::Archive::new(archive.as_slice());
    for entry in ar.entries().unwrap() {
        let mut entry = entry.unwrap();
        let _ = entry.unpack_in(tmp.path());
    }
    assert!(!tmp.path().parent().unwrap().join("escape.txt").exists());
}
```
`build_tar_with_entry` is a test helper you write. The header path must be set raw, because `Builder` rejects `..` on purpose.

## Do
- Use `Archive::new(reader)` over a buffered reader, and iterate `entries()` for control.
- Call `entry.unpack_in(dest)` for each entry of an untrusted archive, and log the entries it skips.
- Set a size limit on the total unpacked bytes, and on the entry count.
- Compose with `flate2::read::GzDecoder` for `.tar.gz`, so the decoder is the streamed input.
- Use `Builder::append_dir_all` for trees you create, and set the mode and mtime on purpose for reproducible output.
- Close the `Builder` with `finish()` and check the result before publishing the file.

## Avoid
- `Archive::unpack` on an archive you did not create: it trusts the paths inside. Iterate and use `unpack_in`.
- Extracting symlinks or hard links from untrusted archives without checking their targets; a link can point outside the folder.
- No size limit on a gzip stream: a small file can expand to gigabytes. Cap the bytes read.
- Forgetting `finish()` on `Builder`: the archive is truncated and no error appears.
- Preserving owners when running as root from an untrusted archive; that sets arbitrary file ownership.
- Writing into the source folder while reading the same archive.
- Assuming `entries()` order matches what the archive author intended; sort or validate if order matters.

## Review
- [ ] Untrusted archives are extracted with `unpack_in`, not `unpack`.
- [ ] Symlink and hard-link entries are rejected or checked.
- [ ] Total size and entry count are capped.
- [ ] `Builder::finish()` is called and its result checked.
- [ ] Ownership is not preserved from untrusted input.
