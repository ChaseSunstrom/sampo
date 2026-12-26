---
name: libcgroups
title: libcgroups (Rust)
area: rust
tags: [rust, linux, cgroups, containers, resources]
detect: [dep:libcgroups]
related: [libcontainer, caps, nix]
---
libcgroups: manage Linux control groups (v1 and v2) for container runtimes: create groups, set limits, add processes, read stats.

## Verify
- `cat /sys/fs/cgroup/cgroup.controllers`: the unified (v2) hierarchy exposes its controllers here; a missing file means v1 or a hybrid setup.
- `cargo test`: the cgroup tests pass on a host where the test user can create groups, or are skipped there.
- `cargo tree -i libcgroups`: the crates that pull it in.

## Test first
Check the detected hierarchy version in a test, and skip cleanly on hosts without the needed controllers.
```rust
#[test]
fn hierarchy_is_detected_or_skipped() {
    let v2 = std::path::Path::new("/sys/fs/cgroup/cgroup.controllers").exists();
    if !v2 {
        eprintln!("no cgroup v2 here; skipping");
        return;
    }
    assert!(std::fs::read_to_string("/sys/fs/cgroup/cgroup.controllers").is_ok());
}
```

## Do
- Detect the hierarchy version at startup and choose the matching manager; do not assume v2.
- Create each container's group under the parent the runtime owns, and remove it on exit.
- Write limits (memory, cpu, pids) through the manager's typed API, so an invalid value is rejected before the kernel sees it.
- Read stats from the group's files on each poll, not from a cached copy.
- Put a process into its group before it execs its workload, so the limit covers the workload.
- Clean up groups after the last process exits; a leftover group keeps its accounting.

## Avoid
- Writing cgroup files by hand next to the library: the manager's bookkeeping drifts from the kernel. Go through the API.
- Assuming v2 paths on v1 hosts: the path does not exist and the write errors out. Detect first.
- Setting a memory limit below the current usage: the kernel reclaims or OOM-kills the group. Read usage before lowering.
- Forgetting the pids limit: a fork bomb in one container exhausts the host's process table. Set a pids limit.
- Removing a group while processes remain in it: the removal fails with EBUSY. Kill or wait for members first.
- Running cgroup tests without root or delegation: they fail for reasons that look like code bugs. Skip them explicitly.

## Review
- [ ] The hierarchy version is detected, not assumed.
- [ ] Limits go through the typed API.
- [ ] Groups are removed when the workload exits.
- [ ] Tests skip cleanly without delegation.
