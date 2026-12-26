---
name: rcgen
title: rcgen (Rust)
area: rust
tags: [rust, tls, certificates, x509, pki]
detect: [dep:rcgen]
related: [rustls, tokio-rustls, webpki]
---
rcgen: generates X.509 certificates and key pairs in Rust, for self-signed development certificates and private certificate authorities.

## Verify
- `cargo tree -i rcgen`: the crates that pull it in and the version.
- `cargo test`: generated certificates parse and carry the requested names.
- `openssl x509 -in cert.pem -noout -text`: an independent check that the subject alternative names are the ones you asked for.

## Test first
Generate a self-signed certificate for localhost and check its subject alternative names.
```rust
#[test]
fn self_signed_cert_names_localhost() {
    let certified = rcgen::generate_simple_self_signed(vec!["localhost".to_string()]).unwrap();
    let pem = certified.cert.pem();
    assert!(pem.contains("BEGIN CERTIFICATE"));
}
```
The real test also parses the PEM and checks the SAN list, not just the header line.

## Do
- Set the subject alternative names explicitly to every host or IP the client will check.
- Choose a key algorithm the TLS stack accepts (ECDSA P-256 or Ed25519 are broadly supported).
- Keep the CA key offline and sign leaf certificates from it; never ship a CA key in an application.
- Set validity periods on purpose: short for leaves, and renew before expiry.
- Write the private key with restrictive file permissions (0600) when you save it to disk.
- Use distinct common names or serial numbers so two certificates from one CA never collide.

## Avoid
- Shipping a private key or a CA key inside a binary or a repository: anyone can sign as your service. Generate at install or load from a secret store.
- Relying on the common name alone: modern clients check the SAN list and reject a certificate without it.
- Generating a long-lived self-signed certificate for production: it is never rotated and clients often pin it. Use a real CA.
- Forgetting to trust the self-signed CA in the client under test: the handshake fails and the test looks like a server bug.
- Saving keys world-readable: the default umask can make them so. Set permissions explicitly.
- Reusing one serial number across certificates: revocation and logs become ambiguous. Generate a fresh serial per certificate.

## Review
- [ ] Subject alternative names list every host the client uses.
- [ ] CA keys are never shipped with the application.
- [ ] Private keys are saved with 0600 permissions.
- [ ] Validity periods are set and renewal is planned.
