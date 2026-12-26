---
name: hyper-util
title: hyper-util (Rust)
area: rust
tags: [rust, http, hyper, tokio, adapters]
detect: [dep:hyper-util]
related: [hyper, http-body-util, tokio]
---
hyper-util: the adapters and builders that sit beside hyper 1.x: TokioIo for sockets, the auto connection builder and the pooled legacy client.

## Verify
- `cargo tree -i hyper-util`: the versions in use and their dependants.
- `cargo test`: server and client tests pass under the project's runtime.
- `cargo clippy --all-targets -- -D warnings`: the adapter code is lint-clean.

## Test first
Serve a connection through the auto builder and check a response, so a wrong IO adapter fails the test.
```rust
#[tokio::test]
async fn auto_builder_serves_one_request() {
    use hyper_util::{rt::{TokioExecutor, TokioIo}, server::conn::auto::Builder};
    use tokio::net::{TcpListener, TcpStream};
    let listener = TcpListener::bind("127.0.0.1:0").await.unwrap();
    let addr = listener.local_addr().unwrap();
    tokio::spawn(async move {
        let (sock, _) = listener.accept().await.unwrap();
        let _ = Builder::new(TokioExecutor::new())
            .serve_connection(TokioIo::new(sock), hyper::service::service_fn(ok))
            .await;
    });
    let _ = TcpStream::connect(addr).await.unwrap();
}
```
The helper `ok` is a `service_fn` handler the test defines.

## Do
- Wrap every Tokio socket in `TokioIo::new` before handing it to hyper.
- Use `rt::TokioExecutor` with the auto builder so HTTP/1 and HTTP/2 both work on one listener.
- Build outbound calls on the pooled legacy client, and keep one client for the process.
- Set the builder's timeouts for headers and keep-alive, which the defaults leave open.
- Serve HTTP/2 only where the peer negotiates it; test both protocol paths when you enable it.
- Keep the executor and runtime the same as the rest of the app, so tasks are not split across two.

## Avoid
- Passing a raw Tokio socket to hyper without `TokioIo`: it does not compile, and wrapping it wrongly hides the real error.
- Mixing two Tokio runtimes: a connection spawned on one stops when that runtime stops.
- One builder per connection: rebuilding the config each time wastes work. Build once and reuse.
- Assuming the auto builder picks the protocol safely for untrusted peers: a plain-text h2 preface can reach HTTP/1 handlers. Limit what each path accepts.
- Ignoring the serve_connection result: a peer's reset looks like success. Log errors except normal disconnects.
- Using the legacy client's default settings for public APIs: there is no timeout. Set one on each request.

## Review
- [ ] Sockets are wrapped in TokioIo.
- [ ] One runtime and one executor are used.
- [ ] Outbound requests have timeouts.
- [ ] Connection errors are logged, not dropped.
