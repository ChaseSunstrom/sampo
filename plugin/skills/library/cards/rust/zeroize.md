---
name: zeroize
title: zeroize (Rust)
area: rust
tags: [rust, security, memory, secrets, zeroize]
detect: [dep:zeroize]
related: [aes, chacha20poly1305, ed25519-dalek]
---
zeroize: overwrites secret memory with zeros reliably before it is freed, using volatile writes the optimiser cannot remove.

## Verify
- `cargo tree -i zeroize`: the crates that pull it in and the version.
- `cargo test`: a zeroized value reads back as zeros after its zeroize call.
- `cargo clippy --all-targets -- -D warnings`: no warnings from the secret types.

## Test first
Zeroize a buffer in place and check it is all zeros, so a no-op call fails the test.
```rust
#[test]
fn zeroize_clears_buffer() {
    use zeroize::Zeroize;
    let mut secret = vec![0xAAu8; 32];
    secret.zeroize();
    assert!(secret.iter().all(|&b| b == 0));
}
```

## Do
- Derive `ZeroizeOnDrop` on structs that hold secrets, so the fields clear when the value is dropped.
- Wrap a single secret value in `Zeroizing<T>` when it lives in a local variable.
- Zeroize temporary copies too: a decoded key, an intermediate buffer and a clone.
- Keep secrets in fixed-size arrays where you can, so there is no reallocation that leaves an old copy.
- Use the `Zeroize` trait's `zeroize` method for an explicit clear before a long wait.
- Pair it with a constant-time comparison from the subtle crate when secrets are compared.

## Avoid
- Assuming zeroize protects against swapping or core dumps: it clears the memory, not the copies the OS may have written. Use memory locking or no-dump settings where that matters.
- Clearing a `Vec` with `clear`: that sets the length to zero and leaves the bytes. Call zeroize on the contents.
- Reallocating a growing buffer that held a secret: the old allocation keeps its bytes. Reserve the full size up front.
- Cloning a secret into a String for a log or a format call: the copy is not zeroed. Avoid the copy.
- Deriving Debug on a secret type: a debug print shows the bytes. Implement Debug to redact.
- Trusting zeroize across a panic without drop: the drop still runs during unwinding, but not during an abort. Use panic=unwind for secret-holding code.

## Review
- [ ] Secret-holding structs derive ZeroizeOnDrop.
- [ ] Temporary copies of secrets are zeroized.
- [ ] Debug output of secret types is redacted.
- [ ] Buffers holding secrets are sized up front.
