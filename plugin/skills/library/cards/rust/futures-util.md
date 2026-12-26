---
name: futures-util
title: futures-util (Rust)
area: rust
tags: [rust, async, futures, streams, combinators]
detect: [dep:futures-util]
related: [tokio, tokio-rustls, hyper]
---
futures-util: the stream and future combinators (StreamExt, SinkExt, TryStreamExt) that async Rust code composes with.

## Verify
- `cargo tree -i futures-util`: which crates bring it in and at which version.
- `cargo test`: the async tests pass under the runtime the project uses.
- `cargo clippy --all-targets -- -D warnings`: no unused-future or must-use warnings.

## Test first
Drive a stream to completion inside a runtime test, so a stalled combinator fails by timeout.
```rust
#[tokio::test]
async fn buffered_stream_keeps_order() {
    use futures_util::{stream, StreamExt};
    let out: Vec<u32> = stream::iter(1..=5u32)
        .map(|n| async move { n * 2 })
        .buffered(3)
        .collect()
        .await;
    assert_eq!(out, vec![2, 4, 6, 8, 10]);
}
```

## Do
- Import the extension traits you use: `use futures_util::{StreamExt, SinkExt};`. Methods do not resolve without them.
- Bound concurrency with `buffered(n)` (ordered) or `buffer_unordered(n)` (fastest first).
- Use `TryStreamExt` for streams of `Result`, with `try_next` or `try_collect` so errors stop the flow.
- Pin `!Unpin` futures with `Box::pin` or `futures_util::pin_mut` before polling them by reference.
- Use `future::try_join_all` for a fixed set of fallible futures and report the first error.
- Split a socket into sink and stream with `StreamExt::split` before handing halves to different tasks.

## Avoid
- Calling `next` in a loop on a stream you also map elsewhere: items disappear between the two. Own the stream in one place.
- Unbounded `join_all` over thousands of futures: it runs all of them at once. Cap with `buffer_unordered`.
- Dropping a sink without closing or flushing it: buffered frames are lost. Flush before dropping.
- Holding a mutex guard across an await point inside a stream closure: a deadlock under load. Clone the data out first.
- Racing futures with select without cancelling the loser: its side effects may still run. Make the cancel path explicit.
- Blocking calls inside map closures: they stall the executor. Move them to a blocking-task spawn.

## Review
- [ ] Stream concurrency has an explicit bound.
- [ ] Errors stop the flow through the Try combinators.
- [ ] Sinks are flushed or closed before drop.
- [ ] No lock is held across an await point.
