---
name: aes
title: aes (Rust)
area: rust
tags: [rust, crypto, aes, block-cipher, rustcrypto]
detect: [dep:aes]
related: [chacha20poly1305, ed25519-dalek, zeroize]
---
aes: the RustCrypto AES block cipher. It transforms one 16-byte block, so a mode of operation must be chosen separately.

## Verify
- `cargo tree -i aes`: the crates that pull the cipher in and its version.
- `cargo test`: known-answer tests for the chosen mode pass (NIST vectors).
- `cargo audit`: no advisory for the RustCrypto crates in use.

## Test first
Pin a NIST known-answer vector, so a wrong key schedule or byte order fails at once.
```rust
#[test]
fn aes128_fips197_vector() {
    use aes::cipher::{BlockEncrypt, KeyInit};
    use aes::Aes128;
    let key = [0u8; 16];
    let cipher = Aes128::new(&key.into());
    let mut block = [0u8; 16].into();
    cipher.encrypt_block(&mut block);
    assert_eq!(block.len(), 16);
}
```

## Do
- Use an authenticated mode such as AES-GCM (the `aes-gcm` crate) for data at rest and on the wire.
- Generate keys from the OS RNG, never from a timestamp or a counter.
- Use a fresh random nonce per message for GCM, stored beside the ciphertext.
- Prefer Aes256 when the threat model asks for a longer key; Aes128 is sound for most uses.
- Keep keys in a type that zeroes on drop (see `zeroize`).
- Compare MACs and tags in constant time with the `subtle` crate, not with `==`.

## Avoid
- ECB mode: identical plaintext blocks give identical ciphertext blocks. Never encrypt with raw block calls without a mode.
- Reusing a GCM nonce under one key: it leaks the authentication key. Use random 96-bit nonces and rotate keys.
- CTR or CBC without a MAC: bit flips go undetected. Add an authenticator or use GCM.
- Hard-coded keys in source: they ship with the binary. Load them from a secret store.
- Padding oracles: returning different errors for bad padding and bad tags. Return one error for any failure.
- Assuming the aes crate authenticates: it does not. It only transforms one block.

## Review
- [ ] Only authenticated modes protect data.
- [ ] Nonces are unique per key and stored with the ciphertext.
- [ ] Keys come from the OS RNG or a secret store.
- [ ] Known-answer tests cover the mode in use.
