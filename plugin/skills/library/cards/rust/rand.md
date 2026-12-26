---
name: rand
title: rand
area: rust
tags: [rust, random, rng, seeding, cryptography, sampling]
detect: [dep:rand]
related: [proptest, rust-unsafe, cargo-deny, tokio]
---
rand: random numbers for Rust. Use a seeded RNG in tests, a cryptographic RNG for secrets, and the current API names.

## Verify
- `cargo tree -i rand -e features`: which rand version and features are enabled, and by whom.
- `git grep -nE "thread_rng|gen_range" -- '*.rs'`: on rand 0.9 these are old names (`rng`, `random_range`); a hit means a migration is pending.
- `git grep -nE "SmallRng|StdRng" -- ':!*test*'`: non-test code uses a CSPRNG for secrets, not a fast PRNG.

## Test first
Seed the RNG so the test is repeatable.
```rust
use rand::rngs::StdRng;
use rand::{Rng, SeedableRng};

#[test]
fn shuffle_is_repeatable_with_seed() {
    let mut a = StdRng::seed_from_u64(42);
    let mut b = StdRng::seed_from_u64(42);
    let x: u32 = a.random_range(0..1000);
    let y: u32 = b.random_range(0..1000);
    assert_eq!(x, y);
}
```
Seeding is for tests and simulations. Do not seed the RNG that makes keys or tokens.

## Do
- Use `rand::rng()` (0.9) or `thread_rng()` (0.8) for ordinary randomness, not both in one crate.
- Seed with `SeedableRng::seed_from_u64` in tests so failures reproduce.
- Use a CSPRNG (`StdRng::from_os_rng()` on 0.9, `OsRng` on 0.8) for tokens, keys and nonces.
- Use `SliceRandom::shuffle` and `choose` rather than hand-written index math.
- Choose the distribution explicitly when sampling weighted values; do not divide by a modulus.
- Keep `rand` as the only RNG crate in a project; mixing several makes the source hard to audit.

## Avoid
- `SmallRng` or a seeded RNG for keys, tokens, salts or session IDs: they are predictable. Use a CSPRNG.
- `rand::random()` with a modulus (`% n`): it biases the result. Use `random_range`.
- Seeding from time (`SystemTime::now()`) for anything security-relevant.
- Calling the RNG in a hot path after building it per call: build once and reuse the handle.
- Forgetting that `thread_rng` is per thread: sharing it across threads needs no special care, but do not store it in a long-lived static.
- Using `gen_range` on 0.9: it is renamed to `random_range` and the old name is deprecated.
- Changing the seed or call order in a test and expecting the same numbers: pin the version.

## Notes
- rand 0.9 renamed `thread_rng` to `rng`, `gen_range` to `random_range`, and `from_entropy` to `from_os_rng`. Check the installed version before editing.

## Review
- [ ] Secrets and tokens come from a CSPRNG.
- [ ] Tests seed their RNG and pass repeatedly.
- [ ] No `% n` on random values; ranges use `random_range`.
- [ ] One RNG crate, one version in the tree.
- [ ] Names match the pinned rand version.
