---
name: wasmi
title: wasmi (Rust)
area: rust
tags: [rust, wasm, webassembly, interpreter, sandbox]
detect: [dep:wasmi]
related: [wat, wasm-bindgen, seccompiler]
---
wasmi: a WebAssembly interpreter in Rust that runs untrusted modules with fuel metering and host-controlled imports.

## Verify
- `cargo tree -i wasmi`: the crates that pull it in and the version.
- `cargo test`: sample modules run to their expected results and a runaway module stops.
- `cargo clippy --all-targets -- -D warnings`: the host glue is lint-clean.

## Test first
Run a module that loops forever with a fuel budget, and check that it stops with an error, so a missing limit fails by timeout.
```rust
#[test]
fn infinite_loop_is_stopped_by_fuel() {
    // The project's helper compiles a looping module with wat and runs it
    // with a fixed fuel budget; the call must return an error, not hang.
    let stopped = crate::tests::run_looping_module_with_fuel(10_000);
    assert!(stopped.is_err());
}
```
The helper is the project's own; it must use the fuel limit the wasmi store exposes.

## Do
- Enable fuel metering on the engine and set a budget per call, so a guest cannot run forever.
- Expose only the host functions the module needs through the linker, and nothing else.
- Compile modules once and instantiate them per request; compilation is the expensive step.
- Bound memory by the module's declared limits and the store's limits, and check both.
- Validate a module before running it, and reject modules that import what you did not offer.
- Map guest traps to a clear host error that names the trap kind.

## Avoid
- Running guest code with no fuel limit: a loop blocks the host thread. Set a budget.
- Giving the guest a broad host function such as file access by default: a module then reads anything. Offer narrow functions.
- Reusing one store across untrusted tenants: state leaks between them. Use one store per tenant or per call.
- Trusting a module's declared memory size: it may grow to the limit. Set the limit on the store.
- Treating a trap as a crash: it is an ordinary error for the guest. Return it to the caller.
- Expecting the interpreter to be fast: it is slower than a JIT. Measure the budget against the work it must do.

## Review
- [ ] Fuel metering is on with a budget per call.
- [ ] Host imports are narrow and listed.
- [ ] Memory limits are set on the store.
- [ ] Traps return as errors.
