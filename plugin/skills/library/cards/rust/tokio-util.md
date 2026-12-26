---
name: tokio-util
title: tokio-util
area: rust
tags: [rust, tokio, codec, framing, cancellation, async-io]
detect: [dep:tokio-util]
related: [tokio, tower, tonic, tracing]
---
tokio-util: codecs for framing byte streams, stream and reader adapters, and CancellationToken and TaskTracker for shutdown.

## Verify
- `cargo tree -i tokio-util -e features`: which feature flags (codec, io, rt, time) are enabled.
- `cargo clippy --all-targets -- -D warnings`: no lint about a missed `await` or an unused future.
- `cargo test`: framing tests pass, including one with a frame over the limit.

## Test first
Feed a frame larger than the limit and assert it is rejected, not buffered.
```rust
use tokio_util::codec::{Decoder, LengthDelimitedCodec};
use bytes::BytesMut;

#[test]
fn rejects_frame_over_limit() {
    let mut codec = LengthDelimitedCodec::builder().max_frame_length(16).new_codec();
    let mut buf = BytesMut::from(&[0, 0, 0, 32][..]); // announces a 32-byte frame
    assert!(codec.decode(&mut buf).is_err());
}
```
The test needs the `bytes` crate in dev-dependencies.

## Do
- Use `Framed::new(io, codec)` and drive it with `StreamExt::next` in a loop.
- Set `max_frame_length` on `LengthDelimitedCodec` for any input from outside.
- Use `LinesCodec::new_with_max_length` for text protocols, so one line cannot grow without bound.
- Stop reading loops on a `CancellationToken` with `tokio::select!`, and make each branch cancel-safe.
- Use `TaskTracker` to wait for spawned tasks at shutdown: close it, then `wait().await`.
- Adapt readers with `ReaderStream` and `StreamReader` instead of copying bytes by hand.

## Avoid
- `LengthDelimitedCodec::new()` on untrusted input: the default cap is large, so one client can make the server allocate it. Set the limit.
- `LinesCodec::new()` with no limit: a line with no newline grows the buffer forever.
- Ignoring `Err` from `next()`: after an error the framed stream is unusable; close the connection.
- Cancelling a `select!` branch that is not cancel-safe, such as a partial read, and losing data.
- Dropping a `CancellationToken` clone and expecting cancellation; the token stays live until all clones are dropped or cancelled.
- Calling `TaskTracker::wait()` before `close()`: it returns immediately or never, depending on use.
- Mixing blocking reads into the framed loop; they stall the runtime.

## Review
- [ ] Every codec on untrusted input has a frame or line limit.
- [ ] Framed errors close the connection.
- [ ] Shutdown cancels the token, closes the tracker, and waits.
- [ ] `select!` branches in the loop are cancel-safe.
- [ ] Streams are adapted, not hand-copied.
