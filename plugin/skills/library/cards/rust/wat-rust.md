---
name: wat-rust
title: wat (Rust crate)
area: rust
tags: [rust, wasm, webassembly, text-format, wat]
detect: [dep:wat]
related: [wasmi, wasm-bindgen]
---
wat: converts the WebAssembly text format (WAT) into binary WASM modules, so tests and tools can write modules as readable text.

## Verify
- `cargo tree -i wat`: the crates that pull it in and the version.
- `cargo test`: text modules parse and produce the expected binary.
- `cargo clippy --all-targets -- -D warnings`: the conversion code is lint-clean.

## Test first
Convert a tiny module from text and check its magic bytes, so a broken parse fails.
```rust
#[test]
fn text_module_starts_with_wasm_magic() {
    let bytes = wat::parse_str("(module)").unwrap();
    assert_eq!(&bytes[..4], b"\0asm");
}
```

## Do
- Use `wat::parse_str` for inline text in tests and `wat::parse_file` for files you ship.
- Keep test modules in named `.wat` files beside the tests, so they are readable in review.
- Check the parse error: it names the line and column of the bad token.
- Convert at build or test time, and commit the generated binaries only when a runtime needs them without the crate.
- Compare the output of a conversion against a stored binary when the format matters to a consumer.
- Pin the crate version, since the text format grows new features over time.

## Avoid
- Parsing WAT at runtime in production paths: it adds a parser to the hot path and a text input to the trust boundary. Convert ahead of time.
- Using the text format for untrusted input: a text module can be large and nested. Limit the size before parsing.
- Assuming every proposal is supported: newer WebAssembly features may fail to parse. Check the feature list in the crate docs.
- Ignoring the parse error and running an empty buffer: the run then fails with a confusing error. Stop at the parse.
- Hand-editing the binary output: the next conversion overwrites it. Edit the text.
- Mixing the wat crate with the wast test runner: they serve different purposes and disagree on some directives.

## Review
- [ ] Modules live as text next to the tests.
- [ ] Parse errors are propagated, not ignored.
- [ ] Untrusted text input is size limited.
- [ ] Generated binaries are not edited by hand.
