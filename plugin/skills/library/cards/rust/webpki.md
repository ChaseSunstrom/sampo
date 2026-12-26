---
name: webpki
title: webpki (Rust)
area: rust
tags: [rust, tls, x509, certificates, validation]
detect: [dep:webpki]
related: [rustls, tokio-rustls, rcgen]
---
webpki: X.509 certificate chain and name validation for TLS. The crate on crates.io under this name is the older line that rustls-webpki replaced.

## Verify
- `cargo tree -i webpki`: which crates still depend on the older crate and which use rustls-webpki.
- `cargo test`: chain validation tests pass for a trusted and an untrusted chain.
- `openssl verify -CAfile ca.pem leaf.pem`: an independent check that a chain validates against your CA (replace the file names).

## Test first
Validate a chain against a CA you generated, and check that a chain from a different CA is refused.
```rust
#[test]
fn chain_from_other_ca_is_refused() {
    // The project's test helper generates two CAs; a leaf from CA-B must not
    // validate against CA-A as the only trust anchor.
    let accepted = crate::tests::validate_leaf_against_other_ca();
    assert!(!accepted);
}
```
The helper is the project's own test fixture.

## Do
- Check the dependency tree and move to the rustls-webpki line when the code still uses the old crate.
- Validate chains against an explicit trust anchor set; never against an empty set that accepts nothing by accident.
- Check the server name separately from the chain, and pass the name the client expects.
- Reject certificates outside their validity period at the time of the check, not at build time.
- Keep the trust anchor file under version control with its source and expiry noted.
- Test with a chain that is expired, one with a wrong name and one from another CA.

## Avoid
- Assuming a valid chain means the right host: the name check is separate and must run too.
- Validating against the system store by default in tests: results depend on the machine. Use fixed anchors.
- Accepting any certificate when validation fails, to keep a connection up: this removes the protection. Fail closed.
- Using the old crate in new code: it has known gaps the newer line fixed. Use rustls-webpki.
- Ignoring expiry in long-running processes: a chain checked at startup can expire during the run. Check at each handshake.
- Leaving a test CA in the production trust store: anyone holding its key can impersonate any host. Scope test anchors to tests.

## Review
- [ ] The dependency is on the rustls-webpki line or the old use is planned away.
- [ ] Trust anchors are explicit and versioned.
- [ ] Name checks run separately from chain checks.
- [ ] Expiry is checked at each handshake.
