---
name: http-body-util
title: http-body-util (Rust)
area: rust
tags: [rust, http, hyper, body, streaming]
detect: [dep:http-body-util]
related: [hyper, hyper-util, futures-util]
---
http-body-util: body helpers for hyper 1.x (BodyExt to collect, Full and Empty bodies, Limited to cap the size).

## Verify
- `cargo tree -i http-body-util`: which crates pull it in and which hyper they target.
- `cargo test`: body collection and limit tests pass.
- `cargo clippy --all-targets -- -D warnings`: no unused-body or must-use warnings.

## Test first
Check that a body over the limit is refused, so a missing cap fails the test.
```rust
#[tokio::test]
async fn limit_refuses_large_body() {
    use http_body_util::{BodyExt, Full, Limited};
    let body = Full::new(bytes::Bytes::from_static(b"0123456789"));
    let limited = Limited::new(body, 4);
    assert!(limited.collect().await.is_err());
}
```

## Do
- Collect a body with `BodyExt::collect().await?.to_bytes()` when the whole body is needed.
- Wrap any body from a client or peer in `Limited::new(body, max)` before collecting it.
- Use `Full::new(bytes)` for a fixed response and `Empty::new()` for a response with no body.
- Stream large bodies frame by frame with `BodyExt::frame` instead of collecting them.
- Map the body error into your own error type at the edge, with the status code it implies.
- Keep the body type generic in library code and fix it to `Incoming` only at the server edge.

## Avoid
- Collecting an unlimited body from a request: one client can exhaust memory. Always wrap in Limited.
- Calling collect on a streaming response to log it: the whole stream loads first. Log the length from the frames instead.
- Ignoring the error from collect: a truncated body reads as valid. Propagate it as a 400 or 413.
- Mixing hyper 0.14 body types with hyper 1.x helpers: they do not match. Check the hyper version in cargo tree.
- Reading a body twice: the second read gets nothing. Collect once and keep the bytes.
- Forgetting trailers: `collect` keeps them only if you ask for the trailers. Check the frames when they matter.

## Review
- [ ] Every body from the network is wrapped in a size limit.
- [ ] Collect errors map to a client error, not a panic.
- [ ] Streaming bodies are not collected in full.
- [ ] The hyper version matches the body crate.
