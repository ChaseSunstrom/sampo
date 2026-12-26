---
name: oci-client
title: oci-client (Rust)
area: rust
tags: [rust, containers, oci, registry, images]
detect: [dep:oci-client]
related: [oci-spec, rustls, ureq]
---
oci-client: an async client for OCI distribution registries (Docker Hub, GHCR and others): pull and push image manifests and layers with an auth choice.

## Verify
- `cargo tree -i oci-client`: the crates that pull it in and the TLS backend in use.
- `cargo test`: reference parsing and manifest handling tests pass offline.
- `skopeo inspect docker://REGISTRY/REPO:TAG`: a cross-check of a manifest against an independent client (replace the placeholders).

## Test first
Parse an image reference and check its registry, repository and tag, so a wrong default registry fails.
```rust
#[test]
fn reference_keeps_registry_repo_and_tag() {
    use oci_client::Reference;
    let r: Reference = "ghcr.io/example/app:1.2.3".parse().unwrap();
    assert_eq!(r.registry(), "ghcr.io");
    assert_eq!(r.repository(), "example/app");
    assert_eq!(r.tag(), Some("1.2.3"));
}
```

## Do
- Parse image references with the crate's `Reference` type and keep the digest when you have it.
- Pin images by digest in production manifests, not by a mutable tag.
- Pass registry credentials through the crate's auth type, read from a secret store.
- Verify the manifest digest after a pull before you trust any layer.
- Set a timeout and a retry limit on the client, since registries throttle.
- Stream layers to disk rather than holding them in memory.

## Avoid
- Pulling by a mutable tag in automation: the image changes under you. Use the digest.
- Anonymous pulls against private registries: they fail with a 401 that looks like a missing image. Check the auth first.
- Trusting a layer without its digest check: a compromised mirror can serve different bytes. Verify every blob.
- Logging credentials in the reference or the error chain: a failed auth can print the token. Redact.
- Assuming the default registry is Docker Hub: a bare name resolves there, but a team registry needs its full host.
- Pushing without a manifest check: a partial push leaves a tag pointing at missing layers. Verify after push.

## Review
- [ ] Production pulls use digests.
- [ ] Blob digests are verified.
- [ ] Credentials come from a secret store and are redacted in errors.
- [ ] Timeouts and retry limits are set.
