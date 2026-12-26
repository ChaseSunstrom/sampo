---
name: russh
title: russh
area: rust
tags: [rust, ssh, async, tokio, client, server, cryptography]
detect: [dep:russh]
related: [tokio, tls, secrets-management, rust-unsafe]
---
russh: a pure-Rust SSH2 client and server on tokio. The main risk is accepting a host key you never checked.

## Verify
- `cargo tree -i russh -e features`: which crypto backend and features are enabled.
- `git grep -nE "check_server_key" -- '*.rs'`: every host-key check does real verification, and none returns `Ok(true)` unconditionally.
- `cargo test`: the handshake and auth tests pass against a local test server.

## Test first
Test that an unknown host key is rejected, not accepted.
```rust
#[tokio::test]
async fn rejects_unknown_host_key() {
    let handler = KnownHostsHandler::new(empty_known_hosts());
    let key = test_public_key();
    let ok = handler.check_server_key_for("example.com", &key).await;
    assert!(!ok);
}
```
`KnownHostsHandler` and `test_public_key` are your own helpers. The point is that the test fails if verification is skipped.

## Do
- Implement `client::Handler::check_server_key` against a known-hosts store, and fail closed on mismatch.
- Authenticate with a key file or agent, not a password in source code.
- Load private keys from a secret store, with permissions checked on the file.
- Set timeouts on connect and on each channel operation; wrap them in `tokio::time::timeout`.
- Close sessions explicitly and join the task that drives them.
- Pin the russh version and read its changelog before upgrading; the API changes between releases.

## Avoid
- `check_server_key` that returns `Ok(true)` for everything: any host can impersonate the server. Verify against known hosts.
- Trusting the first key seen (trust on first use) without telling the user and recording it.
- Passwords or keys hard-coded in source or logs. Load them at runtime and redact them.
- Running the server on a public interface without an allow-list of users and keys.
- Ignoring channel errors: a closed channel looks like an empty result.
- Sharing one handle across tasks without a lock or channel; treat each session as owned by one task.
- Enabling legacy algorithms (old ciphers, DSA) for convenience; keep the defaults.

## Review
- [ ] Host keys are checked against a store and mismatches fail.
- [ ] No unconditional `Ok(true)` in host-key handling.
- [ ] Credentials come from a secret store, not source.
- [ ] Connect and operation timeouts exist.
- [ ] Sessions are closed and their tasks joined.
- [ ] The server, if any, has an explicit user and key allow-list.
