---
name: saphyr-parser
title: saphyr-parser (Rust)
area: rust
tags: [rust, yaml, parser, events, serialization]
detect: [dep:saphyr-parser]
related: [serde, schemars]
---
saphyr-parser: an event-based YAML 1.2 parser in pure Rust, yielding a stream of events with source spans for each token.

## Verify
- `cargo tree -i saphyr-parser`: the crates that pull it in and the version.
- `cargo test`: fixture documents produce the expected event sequences.
- `cargo clippy --all-targets -- -D warnings`: the parser glue is lint-clean.

## Test first
Parse a small document and count its scalar events, so a dropped event fails the test.
```rust
#[test]
fn counts_scalars_in_a_mapping() {
    use saphyr_parser::{Event, Parser};
    let doc = "a: 1\nb: two\n";
    let scalars = Parser::new_from_str(doc)
        .filter(|e| matches!(e, Ok((Event::Scalar(..), _))))
        .count();
    assert_eq!(scalars, 4);
}
```
The count covers the two keys and the two values.

## Do
- Read events in a loop and build your own typed structure from them; the parser does not build a tree.
- Keep the source span of each node so errors can point at the line and column.
- Set a depth or size limit in your loader for untrusted documents.
- Reject documents that use features your subset does not accept (anchors, tags) with a clear error.
- Test with fixtures that cover quoting styles, multi-line strings and flow collections.
- Keep the parser and the schema in step; a new YAML feature needs a test before it is accepted.

## Avoid
- Assuming YAML 1.1 rules: the parser follows 1.2, where `yes` and `on` are plain strings. Check the expected types.
- Unbounded alias or anchor expansion from untrusted input: a small document can expand into a very large one. Reject aliases or cap them.
- Parsing with string splitting on colons: quoted keys and values break it. Use the event stream.
- Ignoring the error event mid-stream: the events after it are unreliable. Stop at the first error.
- Mixing tab indentation into YAML: YAML forbids tabs for indentation, so the parse fails at a confusing spot. Convert tabs in the source.
- Dropping spans when converting events to values: the errors lose their location. Keep the span with each value.

## Review
- [ ] Untrusted input has a depth and size limit.
- [ ] Aliases and tags are rejected or capped.
- [ ] Errors carry a source location.
- [ ] Fixtures cover quoting and flow styles.
