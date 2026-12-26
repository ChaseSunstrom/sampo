---
name: hyper
title: hyper (Rust)
area: rust
tags: [rust, http, hyper, server, client, async]
detect: [dep:hyper]
related: [hyper-util, http-body-util, tokio]
---
hyper: the low-level HTTP/1 and HTTP/2 implementation under many Rust servers and clients, in its 1.x API with connections driven by the caller.

## Verify
- `cargo tree -i hyper`: the version in use and the crates that depend on it.
- `cargo test`: request and response handler tests pass.
- `curl -sv http://127.0.0.1:PORT/health`: a running server answers with the expected status (replace PORT).

## Test first
Serve one request in a test and check the status, so a wiring mistake in the service fails.
```rust
#[tokio::test]
async fn health_handler_returns_ok() {
    use http::{Request, StatusCode};
    let req = Request::get("/health").body(()).unwrap();
    let res = handle(req).await;
    assert_eq!(res.status(), StatusCode::OK);
}
```
The `handle` function is the project's own service function, returning a `Response`.

## Do
- Serve connections with `hyper::server::conn::http1` (or `auto` from hyper-util) and `service_fn` for each request.
- Use `hyper_util::rt::TokioIo` to adapt a Tokio socket to hyper's IO traits.
- Set timeouts on header reads and idle connections; hyper does not impose them for you.
- Cap request body sizes before collecting them (see http-body-util's Limited).
- Use one shared client for outbound calls so connections pool, rather than one per request.
- Spawn each connection task and log its error; one bad peer should not stop the accept loop.

## Avoid
- Using 0.14 examples (`Server::bind`, `hyper::Client::new`): the 1.x API removed them. Check the version first.
- No header or idle timeouts: a slow client holds a connection and a task forever. Set them explicitly.
- Blocking the accept loop with a slow handler: spawn the connection instead of awaiting it inline.
- Building a new client per request: the pool is per client, so each call pays a new handshake.
- Returning raw internal errors in responses: they leak paths and state. Map them to a status and a generic body.
- Ignoring the `Connection` header on proxied responses: hop-by-hop headers pass through to the wrong peer. Strip them.

## Review
- [ ] Timeouts are set on connections and headers.
- [ ] The accept loop never awaits a single connection.
- [ ] Bodies are limited before they are read.
- [ ] One shared client is reused for outbound requests.
