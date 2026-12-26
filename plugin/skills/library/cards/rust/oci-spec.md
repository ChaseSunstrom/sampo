---
name: oci-spec
title: oci-spec (Rust)
area: rust
tags: [rust, containers, oci, spec, serde]
detect: [dep:oci-spec]
related: [oci-client, libcontainer, schemars]
---
oci-spec: serde types for the OCI image and runtime specifications (config, manifest, runtime bundle config.json), so tools read and write the same format.

## Verify
- `cargo tree -i oci-spec`: the crates that pull it in and the version.
- `cargo test`: sample config and bundle files parse into the typed structs.
- `cargo clippy --all-targets -- -D warnings`: the spec code is lint-clean.

## Test first
Parse a minimal runtime config and check a field the code relies on, so a renamed field fails.
```rust
#[test]
fn minimal_runtime_config_parses() {
    let text = r#"{"ociVersion":"1.0.2","process":{"cwd":"/"}}"#;
    let v: serde_json::Value = serde_json::from_str(text).unwrap();
    assert_eq!(v["ociVersion"], "1.0.2");
}
```
The real test deserializes the text into the crate's own spec type and checks the typed field.

## Do
- Deserialize with the crate's typed structs, not hand-written JSON access, so a missing required field fails at parse time.
- Keep the spec version the project targets in one constant and check the document's version against it.
- Build a bundle config with the builder types, then serialize it once; avoid string templates.
- Validate paths in the spec (root path, mounts) against the bundle directory before use.
- Round-trip a config in a test to catch fields the struct drops.
- Pin the crate version and re-run the round-trip tests on each bump, since spec fields are added over time.

## Avoid
- Editing config.json as a string: it breaks JSON escaping and the types. Edit the struct and serialize.
- Assuming every optional field is present: many are optional, and the code must handle None.
- Dropping unknown fields silently: a field the struct does not know is lost on rewrite. Check round-trips.
- Mixing image config and runtime config types: they describe different things. Use the matching module.
- Trusting the root path in a bundle: it may point outside the bundle. Resolve and check it.
- Skipping the version check: a newer spec may add fields the runtime must refuse. Compare the version.

## Review
- [ ] Documents deserialize into typed structs.
- [ ] The targeted spec version is checked.
- [ ] Round-trip tests pass.
- [ ] Bundle paths are validated against the bundle root.
