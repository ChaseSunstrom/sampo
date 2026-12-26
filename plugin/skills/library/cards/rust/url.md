---
name: url
title: url (Rust)
area: rust
tags: [rust, url, parsing, whatwg, http]
detect: [dep:url]
related: [ureq, reqwest, hyper]
---
url: the WHATWG URL parser for Rust, with the Url type for parsing, joining, editing and comparing URLs.

## Verify
- `cargo tree -i url`: the crates that pull it in and the version.
- `cargo test`: parse and join cases pass, including the rejected inputs.
- `cargo clippy --all-targets -- -D warnings`: the URL handling code is lint-clean.

## Test first
Parse a relative and an absolute reference and check the joined result, so a wrong base or a join bug fails.
```rust
#[test]
fn join_replaces_last_path_segment() {
    use url::Url;
    let base = Url::parse("https://example.com/api/v1/items").unwrap();
    let joined = base.join("widgets").unwrap();
    assert_eq!(joined.as_str(), "https://example.com/api/v1/widgets");
}
```

## Do
- Parse with `Url::parse` and handle the error; a relative string has no base and fails.
- Join relative references with `Url::join` against a base, never with string concatenation.
- Read query parameters with `query_pairs()` and build them with `query_pairs_mut()` so escaping is correct.
- Compare origins with `origin()` when checking whether two URLs share a security boundary.
- Keep the normalised `as_str()` form for storage and comparison.
- Check the scheme against an allow list before you fetch a URL that came from a user.

## Avoid
- Building URLs by string concatenation: a path segment with a slash or a question mark changes the target. Use join or the builder.
- Trusting the scheme or host from user input without an allow list: `file:` and internal hosts become reachable. Check both.
- Comparing URL strings directly: trailing slashes and default ports make equal URLs unequal. Compare parsed values.
- Forgetting that join drops the last path segment when the base has no trailing slash: the result loses a segment. Add the slash to a directory base.
- Decoding percent-escapes twice: a value escaped twice then decoded once still holds escapes. Decode exactly once.
- Logging full URLs that carry tokens in the query: the token lands in logs. Strip the query before logging.

## Review
- [ ] URLs are built with join or the query builder.
- [ ] Schemes and hosts are checked against an allow list for user input.
- [ ] Comparisons use parsed values or origins.
- [ ] Query strings with tokens are not logged.
