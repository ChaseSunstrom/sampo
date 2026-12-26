---
name: minijinja
title: minijinja (Rust)
area: rust
tags: [rust, templates, jinja, rendering, minijinja]
detect: [dep:minijinja]
related: [url, schemars]
---
minijinja: a Jinja2-compatible template engine for Rust, with an Environment that holds named templates and renders them against a context.

## Verify
- `cargo tree -i minijinja`: the crates that pull it in and the version.
- `cargo test`: every template renders to its expected output in the tests.
- `cargo clippy --all-targets -- -D warnings`: the rendering code is lint-clean.

## Test first
Render one template with a known context and assert the exact output, so a missing variable shows up as a failed test.
```rust
#[test]
fn renders_greeting() {
    let mut env = minijinja::Environment::new();
    env.add_template("hi", "Hello {{ name }}!").unwrap();
    let out = env.get_template("hi").unwrap()
        .render(minijinja::context! { name => "kith" })
        .unwrap();
    assert_eq!(out, "Hello kith!");
}
```

## Do
- Build one `Environment` at startup, add templates to it, and reuse it across requests.
- Turn on auto-escaping for HTML and other markup output through the environment's escape callback.
- Set strict undefined behaviour in tests, so a typo in a variable name fails instead of rendering empty.
- Pass data with the `context!` macro or a serializable struct, not with hand-built maps.
- Load templates from embedded strings or a checked folder, not from a path a request controls.
- Name templates in the environment and look them up by name, so a missing template is an error at lookup.

## Avoid
- Rendering user-supplied template source: the template language can read values and loop heavily. Render only templates you ship.
- Building a new Environment per render: the parse cost repeats each time. Build once.
- Auto-escaping off for HTML: user input reaches the page as markup. Escape by default.
- Lenient undefined values in production tests: a renamed field renders as an empty string and nothing fails. Make it strict in tests.
- Mixing escaped and raw output without a `safe` filter review: an unescaped value is an injection point.
- Assuming Jinja2 features from Python work the same way: check filters and tests against the Rust crate's docs for the version in use.

## Review
- [ ] One Environment is built and reused.
- [ ] Auto-escaping is on for markup templates.
- [ ] Tests run with strict undefined behaviour.
- [ ] Only shipped templates are rendered.
