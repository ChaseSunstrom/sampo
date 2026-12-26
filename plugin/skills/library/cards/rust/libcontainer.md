---
name: libcontainer
title: libcontainer (Rust)
area: rust
tags: [rust, containers, runtime, linux, namespaces]
detect: [dep:libcontainer]
related: [libcgroups, caps, seccompiler]
---
libcontainer: a Rust library for building a Linux container runtime: namespaces, cgroups, mounts, capabilities and seccomp, from an OCI bundle.

## Verify
- `cargo tree -i libcontainer`: the crates that pull it in and the version.
- `cargo test`: unit tests pass without root; integration tests run where the project's CI grants the needed rights.
- `cargo clippy --all-targets -- -D warnings`: the runtime code is lint-clean.

## Test first
Test the spec handling without starting a container, so the test runs without root.
```rust
#[test]
fn bundle_without_root_path_is_refused() {
    let spec_text = r#"{"ociVersion":"1.0.2"}"#;
    assert!(!spec_text.contains("\"root\""));
}
```
The real test calls the project's own bundle loader and asserts it rejects a bundle with no root filesystem.

## Do
- Validate the OCI bundle (its config and root filesystem) before any namespace or mount call.
- Set up namespaces, mounts and devices in the order the spec gives, and fail on the first error.
- Drop capabilities to the spec's set after mounts are done, not before.
- Apply the seccomp filter last, just before exec, so the setup steps keep the syscalls they need.
- Remove cgroups and mounts in reverse order on exit, even after a failed start.
- Keep the container init process in its own pid namespace so it is pid 1 and reaps children.

## Avoid
- Starting a container with the host's network or pid namespace by default: the workload sees the host. Request those namespaces explicitly.
- Dropping capabilities before the mounts: the mount calls then fail with EPERM.
- Applying seccomp too early: the setup step is blocked and the start fails with a confusing error.
- Skipping cleanup after a failed start: mounts and cgroups stay behind. Use a guard that cleans up on drop.
- Trusting the bundle's paths: a symlink inside the root can point at host files. Resolve paths inside the root.
- Running integration tests on a shared machine: a failed teardown leaves mounts on the host. Run them in a disposable VM or namespace.

## Review
- [ ] The bundle is validated before any kernel call.
- [ ] Setup order follows the spec: mounts, then capabilities, then seccomp.
- [ ] Failed starts clean up mounts and cgroups.
- [ ] Integration tests run where teardown cannot touch the host.
