---
name: nix-rust
title: nix (Rust crate)
area: rust
tags: [rust, unix, posix, libc, syscalls]
detect: [dep:nix]
related: [rustix, libcgroups, caps]
---
nix: safe Rust wrappers over Unix system calls (signals, files, processes, sockets), returning Result with an errno type instead of raw libc values.

## Verify
- `cargo tree -i nix`: the crates that pull it in and the version.
- `cargo test`: the system-call wrappers pass on the target platform.
- `cargo build --target x86_64-unknown-linux-gnu`: build for the platform you ship (adjust the target to the project's).

## Test first
Call a wrapper that must fail with a known errno, so a wrong error mapping fails the test.
```rust
#[test]
fn missing_file_gives_enoent() {
    use nix::errno::Errno;
    let err = nix::unistd::access("/definitely/not/here", nix::unistd::AccessFlags::F_OK)
        .unwrap_err();
    assert_eq!(err, Errno::ENOENT);
}
```

## Do
- Enable only the Cargo features for the modules you use; nix gates each module behind one.
- Match on `Errno` values for expected failures (EINTR, EAGAIN) and retry or handle them explicitly.
- Use the typed wrappers (`Signal`, `Pid`, `Mode`) instead of raw integers, so a wrong argument fails to compile.
- Restart system calls that return EINTR, or use the wrapper that does.
- Keep unsafe blocks out of application code; if nix covers the call, use it.
- Gate platform-specific modules with `cfg(target_os)`, since many calls exist on Linux only.

## Avoid
- Enabling every feature: the build grows and the platform surface widens. Enable what you use.
- Treating every error as fatal: EINTR and EAGAIN are normal on signals and non-blocking fds. Retry them.
- Comparing an errno with a number: names are stable across platforms and the numbers are not. Compare `Errno` values.
- Forking a multi-threaded process and then calling non-async-signal-safe code in the child: the child can deadlock. Exec immediately.
- Assuming the same call exists on macOS and Linux: some are Linux only. Gate them.
- Using a `Pid` you did not check: a stale pid may name a new, unrelated process. Hold the child handle while you act on it.

## Review
- [ ] Only the needed features are enabled.
- [ ] EINTR and EAGAIN are handled, not treated as fatal.
- [ ] Platform-specific calls sit behind cfg gates.
- [ ] Child processes are not used after fork without exec.
