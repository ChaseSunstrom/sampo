---
name: chacha20poly1305
title: chacha20poly1305 (Rust)
area: rust
tags: [rust, crypto, aead, chacha20, poly1305]
detect: [dep:chacha20poly1305]
related: [aes, ed25519-dalek, zeroize]
---
chacha20poly1305: the RustCrypto AEAD (ChaCha20-Poly1305 and XChaCha20-Poly1305) for encrypting data with an integrity tag.

## Verify
- `cargo tree -i chacha20poly1305`: the crates that pull it in and the version.
- `cargo test`: round trips and the tamper test pass.
- `cargo audit`: no advisory for the RustCrypto crates in use.

## Test first
Check that a flipped ciphertext byte is refused, so a missing tag check fails the test.
```rust
#[test]
fn tampered_ciphertext_is_refused() {
    use chacha20poly1305::{aead::{Aead, KeyInit, OsRng}, ChaCha20Poly1305, Nonce};
    use rand::RngCore;
    let key = ChaCha20Poly1305::generate_key(&mut OsRng);
    let cipher = ChaCha20Poly1305::new(&key);
    let mut nonce = [0u8; 12];
    OsRng.fill_bytes(&mut nonce);
    let mut ct = cipher.encrypt(Nonce::from_slice(&nonce), b"secret".as_ref()).unwrap();
    ct[0] ^= 1;
    assert!(cipher.decrypt(Nonce::from_slice(&nonce), ct.as_ref()).is_err());
}
```

## Do
- Generate keys and nonces from the OS RNG.
- Prefer XChaCha20-Poly1305 when nonces are random per message: its 24-byte nonce makes collisions negligible.
- Store the nonce next to the ciphertext and send the associated data (`Payload`) that binds it to its context.
- Keep keys in a zeroizing type and drop them when a session ends.
- Return one generic error on any decrypt failure, so attackers learn nothing about which check failed.
- Version the format (a leading byte) so the algorithm can change later.

## Avoid
- Reusing a nonce under one key with ChaCha20-Poly1305: it breaks both confidentiality and the tag key. Track nonces or use XChaCha.
- Encrypting without associated data when the context matters: a ciphertext can be moved to another record. Bind the record id.
- Hand-rolled tag comparison: use the crate's decrypt, which compares in constant time.
- Keys derived from passwords without a KDF: a short password is guessable. Derive with Argon2 first.
- Long-lived keys with no rotation: one leak exposes all past data. Rotate and version keys.
- Encrypting streams as one huge message: it holds the whole plaintext in memory. Use a chunked format with per-chunk nonces.

## Review
- [ ] Nonces are unique per key, from the OS RNG or a counter with persistence.
- [ ] Associated data binds the ciphertext to its record.
- [ ] Decrypt failures return one generic error.
- [ ] Keys are zeroized and rotated.
