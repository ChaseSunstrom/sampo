---
name: tokio-rustls
title: tokio-rustls (Rust)
area: rust
tags: [rust, tls, tokio, async, https]
detect: [dep:tokio-rustls]
related: [rustls, tokio, webpki]
---
tokio-rustls: the Tokio adapter for rustls, with TlsConnector for clients and TlsAcceptor for servers over async streams.

## Verify
- `cargo tree -i tokio-rustls`: the versions of rustls and tokio-rustls in use.
- `openssl s_client -connect HOST:PORT -servername HOST </dev/null`: a handshake against your server, from outside the process.
- `cargo test`: client and server handshake tests pass with a test certificate.

## Test first
Run a handshake between a local acceptor and connector, so a mismatched name or config fails the test.
```rust
#[tokio::test]
async fn handshake_completes_with_test_cert() {
    // The project's test helper builds a matching server and client config
    // from a generated certificate for "localhost".
    let ok = crate::tests::handshake_localhost().await;
    assert!(ok.is_ok());
}
```
The helper name is the project's own; the test must fail when the handshake fails.

## Do
- Share one `Arc<ClientConfig>` or `Arc<ServerConfig>` and clone the Arc into each connector or acceptor.
- Connect with the expected server name as a `ServerName`, and let the handshake check it.
- Set a timeout around `connect` and `accept`; a silent peer otherwise holds the task forever.
- Accept in a loop and spawn each handshake, so one slow client does not block the rest.
- Wrap the acceptor's stream in a read limit before parsing application data.
- Shut down with `shutdown` on the stream to send close_notify before dropping it.

## Avoid
- Connecting with a server name taken from a request: the check then matches whatever the peer claims. Use the expected name.
- Accepting TLS handshakes inline in the accept loop: a single stalled client stops every new connection. Spawn them.
- No timeout on the handshake: a peer that opens and stalls holds a file descriptor indefinitely. Add one.
- Dropping the stream without shutdown: the peer sees an abrupt close and may report a truncation error.
- Building a config per connection: the handshake cost and resumption are lost. Share one.
- Assuming a completed handshake means an authorised peer: TLS authenticates the server by default, but client authentication is off unless you require it.

## Review
- [ ] Config is shared through an Arc.
- [ ] Handshakes run in spawned tasks with a timeout.
- [ ] Expected server names are passed explicitly.
- [ ] Streams shut down cleanly.
