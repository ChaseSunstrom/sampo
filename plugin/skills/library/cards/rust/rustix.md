---
name: rustix
title: rustix (Rust)
area: rust
tags: [rust, unix, linux, syscalls, io]
detect: [dep:rustix]
related: [nix, libcgroups, caps]
---
rustix: safe Rust bindings to Unix and Linux system calls (files, processes, I/O, sockets), returning Result with an Errno and avoiding libc in application code.

## Verify
- `cargo tree -i rustix`: the crates that pull it in and the version.
- `cargo test`: the system-call wrappers pass on the target platform.
- `cargo build --release`: confirms the build on the shipped target.

## Test first
Call a wrapper that must fail with a known errno, so a wrong mapping fails the test.
```rust
#[test]
fn stat_missing_path_is_enoent() {
    use rustix::io::Errno;
    let err = rustix::fs::stat("/definitely/not/here").unwrap_err();
    assert_eq!(err, Errno::NOENT);
}
```

## Do
- Use the typed flags and modes the crate provides instead of raw integers.
- Handle Errno values explicitly; retry EINTR where the call can be interrupted.
- Prefer the `*at` variants with a directory descriptor when a path is resolved under a known directory.
- Gate Linux-only calls behind `cfg(target_os = "linux")` and provide a fallback elsewhere.
- Use the crate's `OwnedFd` type for descriptors so they close on drop.
- Keep unsafe code out of application code; if rustix covers the call, use it.

## Avoid
- Mixing rustix and libc calls on the same descriptor without checking the state: the two layers track nothing about each other. Pick one per resource.
- Opening a path then acting on it: the file can be replaced in between. Use `openat` relative to a directory fd.
- Ignoring the Errno on close: some filesystems report write errors only at close. Check the result.
- Assuming the same flags exist on every Unix: some are Linux only. Gate them.
- Using raw file descriptor integers after the owner has dropped them: the number may now name another file. Keep the OwnedFd.
- Treating EAGAIN as a failure on non-blocking descriptors: it means try again later.

## Review
- [ ] Typed flags and modes are used.
- [ ] Interrupted calls are retried.
- [ ] Descriptors are owned types that close on drop.
- [ ] Linux-only calls are gated.
