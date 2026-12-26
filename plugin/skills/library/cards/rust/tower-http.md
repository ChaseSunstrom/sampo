---
name: tower-http
title: tower-http
area: rust
tags: [rust, http, middleware, cors, compression, static-files, tracing]
detect: [dep:tower-http]
related: [tower, axum, security-headers, cors]
---
tower-http: HTTP middleware for tower services: tracing, CORS, compression, request limits, timeouts and static file serving.

## Verify
- `cargo tree -i tower-http -e features`: which layers are compiled in (cors, compression-gzip, limit, fs, trace).
- `git grep -nE "CorsLayer::(permissive|very_permissive)" -- '*.rs'`: no permissive CORS outside tests and local dev.
- `cargo test`: a request over the body limit gets the rejection, not a full read.

## Test first
Assert that an oversized body is refused by the limit layer.
```rust
use axum::{body::Body, http::Request, routing::post, Router};
use tower::ServiceExt;
use tower_http::limit::RequestBodyLimitLayer;

#[tokio::test]
async fn refuses_body_over_limit() {
    let app = Router::new()
        .route("/", post(|| async { "ok" }))
        .layer(RequestBodyLimitLayer::new(8));
    let req = Request::post("/").body(Body::from(vec![0u8; 64])).unwrap();
    let res = app.oneshot(req).await.unwrap();
    assert_eq!(res.status(), 413);
}
```
The example uses axum for routing. The `limit` feature must be on.

## Do
- Put `TraceLayer` outermost so every request, including rejected ones, is logged.
- Set `RequestBodyLimitLayer` on any route that reads a body.
- Use `CorsLayer` with explicit origins, methods and headers.
- Serve static files with `ServeDir`, and add `ServeFile` for single-page fallbacks.
- Use `TimeoutLayer` with a status code on slow handlers.
- Enable `CompressionLayer` for text responses; leave it off for responses that echo secrets.

## Avoid
- `CorsLayer::permissive()` or `very_permissive()` in production: any site can call the API with the user's cookies.
- `ServeDir` on a folder with secrets or source code, or with symlinks it should not follow.
- Compression on responses that mix attacker input with secrets; it leaks through response size (BREACH-style).
- No body limit: one request can fill memory.
- Logging full request bodies or `Authorization` headers from `TraceLayer`; restrict the fields.
- Assuming the middleware order is commutative: a layer added last runs first on the request.
- Forgetting the cargo feature for a layer; add it to the features list, not just the code.

## Review
- [ ] CORS origins are an explicit list.
- [ ] Every body-reading route has a size limit.
- [ ] Static serving covers only the intended folder.
- [ ] Compression is off for secret-bearing responses.
- [ ] Trace logging excludes bodies and auth headers.
- [ ] Layer order is written down where the router is built.
