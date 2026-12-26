---
name: log
title: log (Rust)
area: rust
tags: [rust, logging, facade, macros, diagnostics]
detect: [dep:log]
related: [tracing, tokio]
---
log: the logging facade: macros (error, warn, info, debug, trace) that a separate logger implementation receives.

## Verify
- `cargo tree -i log`: which crates use the facade and which logger backend is wired in.
- `cargo test`: a test logger captures the expected records.
- `RUST_LOG=debug cargo run`: only when the project's logger reads that variable; confirm with the code first.

## Test first
Install a capturing logger in the test and assert the record, so a missing macro or wrong level fails.
```rust
#[test]
fn warn_is_recorded() {
    struct Capture(std::sync::Mutex<Vec<String>>);
    impl log::Log for Capture {
        fn enabled(&self, _: &log::Metadata) -> bool { true }
        fn log(&self, r: &log::Record) { self.0.lock().unwrap().push(r.args().to_string()); }
        fn flush(&self) {}
    }
    static CAP: Capture = Capture(std::sync::Mutex::new(Vec::new()));
    let _ = log::set_logger(&CAP);
    log::set_max_level(log::LevelFilter::Trace);
    log::warn!("disk almost full");
    assert!(CAP.0.lock().unwrap().iter().any(|m| m.contains("disk")));
}
```

## Do
- Log with structured fields where the backend supports them, and keep the message a fixed string.
- Use `target:` on a record to name the module or subsystem it came from.
- Choose the level by who must act: error for an operator, warn for a degraded path, info for lifecycle, debug and trace for developers.
- Install exactly one logger, early in `main`, before any thread starts logging.
- Check `log_enabled!` before building an expensive message.
- Log an error once at the boundary that handles it, not at every layer it passes through.

## Avoid
- Logging secrets, tokens or personal data in the message: logs outlive the process. Redact at the call site.
- Calling `set_logger` twice: the second call fails and the records go nowhere. Install once.
- Formatting heavy values eagerly in debug calls: the work runs even when the level is off. Use the macro's lazy arguments or check the level first.
- Using log in a library to choose a backend: the app picks the backend. Libraries only emit records.
- The same error logged at three layers: the noise hides the real one. Log at the handling point.
- Relying on log for ordered tracing of async tasks: records carry no span context. Use tracing when spans matter.

## Review
- [ ] One logger is installed at startup.
- [ ] No secrets or personal data appear in messages.
- [ ] Levels match who acts on the record.
- [ ] Each error is logged once, at the handler.
