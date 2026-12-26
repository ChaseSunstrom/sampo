---
name: schemars
title: schemars (Rust)
area: rust
tags: [rust, json-schema, serde, schema, validation]
detect: [dep:schemars]
related: [serde, saphyr-parser]
---
schemars: generates JSON Schema documents from Rust types, using a derive on types that already use serde.

## Verify
- `cargo tree -i schemars`: the crates that pull it in and the version.
- `cargo test`: the generated schema matches a stored snapshot.
- `cargo clippy --all-targets -- -D warnings`: the schema code is lint-clean.

## Test first
Generate the schema for a type and check a required property, so a changed serde attribute fails the test.
```rust
#[test]
fn required_field_is_in_schema() {
    use schemars::JsonSchema;
    #[derive(JsonSchema, serde::Deserialize)]
    struct Node { name: String, port: Option<u16> }
    let schema = schemars::schema_for!(Node);
    let json = serde_json::to_value(&schema).unwrap();
    let required = json["required"].as_array().unwrap();
    assert!(required.iter().any(|v| v == "name"));
    assert!(!required.iter().any(|v| v == "port"));
}
```

## Do
- Derive `JsonSchema` next to `Serialize` and `Deserialize`, and keep the serde attributes as the single source of truth.
- Snapshot the generated schema into the repository and diff it in review; a silent change to a public type shows up there.
- Use `#[schemars(...)]` attributes only for what serde cannot express, such as bounds or descriptions.
- Generate the schema from the same type the code deserializes, so the two cannot drift.
- Add the schema's `$id` or version so consumers can tell which contract they hold.
- Validate sample documents against the generated schema in a test.

## Avoid
- Hand-writing a schema beside a Rust type: the two drift apart within a release. Derive it.
- Forgetting `skip_serializing_if` and `default` when a field is optional: the schema marks it required and clients break.
- Deriving the schema for a type with a custom serde implementation without checking the output: the derive does not see the custom logic.
- Regenerating the snapshot without reading the diff: a renamed field then ships silently. Review every change.
- Treating the schema as validation of the Rust code: it describes the JSON shape only. Keep runtime checks.
- Using `serde(flatten)` without checking the output: the generated schema can list the wrong properties. Test it.

## Review
- [ ] The schema derives from the serde types, not a copy.
- [ ] The snapshot is in the repository and changes are reviewed.
- [ ] Optional fields are optional in the schema.
- [ ] Sample documents validate in a test.
