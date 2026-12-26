---
name: caps
title: caps (Rust)
area: rust
tags: [rust, linux, capabilities, security, privileges]
detect: [dep:caps]
related: [nix, seccompiler, libcontainer]
---
caps: read and change Linux capability sets (effective, permitted, inheritable, bounding, ambient) for a thread or process.

## Verify
- `cargo tree -i caps`: the crates that pull it in.
- `cargo test`: capability checks pass on the Linux target the project ships to.
- `getpcaps $$`: shell-level view of the current process's capability sets, to compare with what the code reports (Linux only).

## Test first
Read the current capability set on a test run, then assert the call reports a state it can actually observe.
```rust
#[test]
fn reports_effective_set_without_error() {
    use caps::CapSet;
    let set = caps::read(None, CapSet::Effective).expect("read effective set");
    assert!(set.len() <= caps::all().len());
}
```

## Do
- Drop privileges as early as possible: after the sockets and files that need root are open.
- Drop from the bounding set and the effective set together, so no later step can regain the capability.
- Check a capability with `caps::has_cap` before a call that needs it, and fail with a message that names it.
- Keep the capability list small: request only the ones the operation uses.
- Clear the ambient set when you switch users, so child processes do not inherit privileges.
- Gate the whole module behind a Linux `cfg`, since the crate only means something on Linux.

## Avoid
- Dropping effective but not permitted: a later call can raise the capability again. Drop both.
- Running the whole service as root because one step needs a port: bind first, then drop.
- Treating a capability check as proof of safety: it says the kernel allows the call, not that the call is wise.
- Testing on a developer machine that runs as root: every check passes. Run the tests as an unprivileged user as well.
- Ignoring the thread argument: capability sets are per thread on Linux, so `None` means the calling thread only.
- Using capabilities inside containers without checking the container runtime's bounding set: the call fails with a permission error that looks like a bug.

## Review
- [ ] Privileges are dropped right after the step that needs them.
- [ ] Both effective and permitted sets are reduced.
- [ ] The tests also run unprivileged.
- [ ] The module is gated to Linux.
