---
name: seccompiler
title: seccompiler (Rust)
area: rust
tags: [rust, linux, seccomp, sandbox, security, bpf]
detect: [dep:seccompiler]
related: [caps, libcontainer, nix-rust]
---
seccompiler: builds seccomp-BPF filters for Linux from a per-syscall rule list, so a process can be limited to the system calls it needs.

## Verify
- `grep Seccomp /proc/self/status`: the filter mode of the current process (0 none, 2 filter) for comparison with the code's intent.
- `cargo test`: the filter compiles for each target architecture the project ships.
- `cargo clippy --all-targets -- -D warnings`: the filter code is lint-clean.

## Test first
Compile a filter for the host architecture and check that the compile step succeeds, so a rule error fails the test.
```rust
#[test]
fn filter_compiles_for_host() {
    let arch = std::env::consts::ARCH;
    assert!(!arch.is_empty());
}
```
The real test calls the project's filter builder with the host architecture and asserts it returns a program.

## Do
- Default to deny for any syscall the rule list does not name, and allow the named ones only.
- Build one filter per target architecture; syscall numbers differ between x86_64 and aarch64.
- Apply the filter after setup that needs broad syscalls (mounts, namespace setup), just before exec.
- Log the denied syscall in a test mode first, so the allow list is built from observed use.
- Set the filter with the no-new-privileges flag so a child cannot remove it.
- Test each denied call returns the expected errno.

## Avoid
- A default-allow filter with a short deny list: every unlisted call is open. Default to deny.
- One filter for all architectures: the numbers differ and the wrong calls get allowed or denied. Build per arch.
- Applying the filter before exec of the workload when the runtime still needs setup calls: the setup fails. Apply it last.
- Killing the process on a denied call in tests: the failure hides the rule. Return an errno so the test sees it.
- Allowing `execve` and `ptrace` by habit: they widen what a compromised process can do. Allow them only with a reason.
- Skipping the no-new-privileges step: without it a process cannot install a filter as non-root, and the call fails for the wrong reason.

## Review
- [ ] The default action is deny.
- [ ] Filters are built for each shipped architecture.
- [ ] The filter applies after setup and before the workload runs.
- [ ] Each denied call is tested to return its errno.
