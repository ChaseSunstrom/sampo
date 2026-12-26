---
name: tempfile
title: tempfile
area: rust
tags: [rust, temp-files, tempdir, filesystem, cleanup, testing]
detect: [dep:tempfile]
related: [cargo, rust-unsafe, path-traversal, tokio]
---
tempfile: create unpredictable temporary files and directories that are removed when their handle drops.

## Verify
- `cargo test`: tests pass when run in parallel, so no fixed paths collide.
- `git grep -nE "temp_dir\(\)|/tmp/" -- '*.rs'`: no hand-built temp paths; each one comes from tempfile.
- `git grep -nE "persist\(|keep\(|into_path\(" -- '*.rs'`: each persisted file has a reason and a cleanup path.

## Test first
Make a temp directory, write into it, and assert the directory is gone after the handle drops.
```rust
#[test]
fn temp_dir_is_removed_on_drop() {
    let path = {
        let dir = tempfile::tempdir().unwrap();
        std::fs::write(dir.path().join("a.txt"), b"hi").unwrap();
        dir.path().to_path_buf()
    };
    assert!(!path.exists());
}
```
Keep the handle alive for as long as the files are needed. Dropping it deletes them.

## Do
- Use `tempfile::tempdir()` for a working folder and `NamedTempFile::new()` for a single file.
- Use `tempfile()` for an anonymous file that never gets a name.
- Keep the handle in a variable for the whole use; a `TempDir` deletes its folder when dropped.
- Write to the temp file, flush, and only then `persist` it to the final path.
- Set the directory with `tempdir_in(dir)` when the final path must be on the same filesystem.
- Clean up on error paths too; the drop does this if you keep the handle in scope.

## Avoid
- `std::env::temp_dir()` plus a fixed name: two runs collide and an attacker can pre-create the path. Use tempfile.
- Holding only the `PathBuf` and dropping the handle: the file is deleted before you use it.
- `persist` across filesystems: a rename fails. Create the temp file in the destination folder with `tempdir_in`.
- Leaving secrets in temp files on shared machines. Use a memory-backed location or delete as soon as used.
- Relying on temp files for locking: they do not lock anything.
- Calling `keep` or `into_path` by accident and leaking files; each persisted file needs a removal step.
- Using a temp file name as a database key; it is random and meant to vanish.

## Notes
- Newer tempfile releases name the persist-without-delete call `keep`; older ones use `into_path`. Check the installed version before editing.

## Review
- [ ] Every temp path comes from tempfile, not a fixed name.
- [ ] Handles stay in scope until their files are no longer needed.
- [ ] `persist` targets the same filesystem as the temp file.
- [ ] Persisted files have a removal path.
- [ ] Secrets are not left in temp files.
