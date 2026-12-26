---
name: ed25519-dalek
title: ed25519-dalek (Rust)
area: rust
tags: [rust, crypto, signatures, ed25519, signing]
detect: [dep:ed25519-dalek]
related: [aes, chacha20poly1305, zeroize]
---
ed25519-dalek: Ed25519 signing and verification with SigningKey and VerifyingKey, the common choice for signed messages and manifests.

## Verify
- `cargo tree -i ed25519-dalek`: the crates that pull it in and the version.
- `cargo test`: signatures from a fixed test key verify, and a changed message is refused.
- `cargo audit`: no advisory for the signature crates in use.

## Test first
Sign and verify, then check that a changed message is refused, so a verify that always passes fails.
```rust
#[test]
fn changed_message_fails_verification() {
    use ed25519_dalek::{Signer, SigningKey, Verifier};
    let sk = SigningKey::from_bytes(&[7u8; 32]);
    let vk = sk.verifying_key();
    let sig = sk.sign(b"release 1.2.3");
    assert!(vk.verify(b"release 1.2.3", &sig).is_ok());
    assert!(vk.verify(b"release 9.9.9", &sig).is_err());
}
```

## Do
- Use `verify_strict` for new code: it rejects the malleable signature forms that plain `verify` accepts.
- Create keys with `SigningKey::generate` and a cryptographic RNG; keep the 32-byte seed in a secret store.
- Publish the `VerifyingKey` as its 32 bytes and pin it in the verifier, not trusted from the message.
- Sign a domain-separated message (a prefix naming the purpose) so a signature for one use cannot pass for another.
- Zeroize the signing key when it leaves memory (enable the crate's zeroize integration if the project uses it).
- Check the key bytes length on load and fail on any other length.

## Avoid
- Trusting a public key carried inside the message: the attacker supplies their own key. Pin the key out of band.
- Plain verify where strict verification is required: accepts signatures a strict verifier rejects. Use verify_strict.
- Signing raw untrusted user input without a purpose prefix: the signature can be replayed in another context.
- Seeding keys from a fixed value in production: the key is public. Keep fixed seeds to tests only.
- Ignoring the error from verify: a failed check returns an error, and a discarded result passes the bad message on.
- Using one key for several purposes: a flaw in one use compromises the others. Use a key per purpose.

## Review
- [ ] Verification uses verify_strict and a pinned public key.
- [ ] Signed messages carry a purpose prefix.
- [ ] Signing keys come from an RNG or a secret store, never a constant.
- [ ] Verification errors stop the flow.
