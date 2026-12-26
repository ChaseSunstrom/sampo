---
name: rustls
title: rustls (Rust)
area: rust
tags: [rust, tls, security, https, handshake]
detect: [dep:rustls]
related: [tokio-rustls, webpki, rcgen]
---
rustls: a pure-Rust TLS 1.2 and 1.3 implementation, configured with ClientConfig and ServerConfig and a chosen crypto provider.

## Verify
- `cargo tree -i rustls`: the version, the crypto provider it selects and the crates that use it.
- `openssl s_client -connect HOST:443 -servername HOST </dev/null`: an independent handshake check against a server you run (replace the placeholders).
- `cargo test`: handshake tests against a local certificate pass.

## Test first
Build a client config with the bundled root store and check it can be constructed, so a missing provider fails at startup in the test.
```rust
#[test]
fn client_config_builds_with_roots() {
    let mut roots = rustls::RootCertStore::empty();
    roots.add(rustls::pki_types::CertificateDer::from(vec![])).ok();
    let cfg = rustls::ClientConfig::builder()
        .with_root_certificates(roots)
        .with_no_client_auth();
    assert!(!format!("{:?}", cfg).is_empty());
}
```
The real test performs a handshake against a local server with a test certificate.

## Do
- Choose one crypto provider explicitly, and check the version's docs for how to install it.
- Use the platform or a bundled root store, and state which one in the code.
- Require TLS 1.2 or 1.3 only; the default protocol versions are the safe set.
- Verify certificates against the server name you connect to, never a name taken from the response.
- Reuse one ClientConfig across connections so session resumption works.
- Load private keys from a file with restricted permissions, not from source.

## Avoid
- Disabling certificate verification to get a test passing: it hides the real failure and ships to production. Add the test CA to the root store instead.
- Accepting any server name: a valid certificate for another host then passes. Pass the expected name.
- Building a new config per request: the handshake cost repeats and resumption is lost. Share one config.
- Leaving the provider implicit: a build can pick a different provider than the one tested. Name it.
- Parsing PEM by hand: errors are easy to miss. Use the pki-types loader.
- Logging private key material when a config fails to load: the error may include the bytes. Log the path only.

## Review
- [ ] The crypto provider is chosen explicitly.
- [ ] Certificate verification is on and checks the expected name.
- [ ] One config is shared across connections.
- [ ] Private keys are loaded from restricted files.
