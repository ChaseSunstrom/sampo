---
name: tower
title: Tower
area: rust
tags: [rust, middleware, service, layers, timeouts, async]
detect: [dep:tower]
related: [tower-http, tokio, axum, tonic]
---
Tower: the Service and Layer abstractions for composable async middleware: timeouts, concurrency limits, retries and load shedding.

## Verify
- `cargo tree -i tower -e features`: which middleware features are enabled (timeout, limit, retry, buffer).
- `cargo test`: service tests call `ready().await` before `call`.
- `git grep -nE "poll_ready|\.ready\(\)" -- '*.rs'`: every `call` follows a readiness check.

## Test first
Compose a service with a timeout and assert a slow call fails with the timeout error.
```rust
use std::time::Duration;
use tower::{service_fn, Service, ServiceBuilder, ServiceExt};

#[tokio::test(start_paused = true)]
async fn slow_call_times_out() {
    let inner = service_fn(|_: ()| async {
        tokio::time::sleep(Duration::from_secs(60)).await;
        Ok::<_, tower::BoxError>(())
    });
    let mut svc = ServiceBuilder::new()
        .timeout(Duration::from_secs(1))
        .service(inner);
    assert!(svc.ready().await.unwrap().call(()).await.is_err());
}
```
The `timeout` layer needs the `timeout` feature; `start_paused` needs tokio's `test-util`.

## Do
- Call `ready().await` on a service before every `call`, or use `ServiceExt::oneshot` for a single request.
- Build stacks with `ServiceBuilder`, outermost layer first.
- Put a `timeout` around every outbound call and a `concurrency_limit` around expensive work.
- Make errors `BoxError` at the boundary, and map them to a response in one place.
- Keep layers stateless where you can; stateful ones (rate limit, buffer) belong on one shared service.
- Clone a service only with the readiness swap in Avoid: `std::mem::replace(&mut self.inner, clone)`.

## Avoid
- Calling `call` without `poll_ready` or `ready()`: some services panic or misbehave when not ready.
- Cloning a service that is ready and then using the clone: the readiness belongs to the original. Use `std::mem::replace` to take the ready one.
- Unbounded concurrency on an expensive service: add `concurrency_limit` or `load_shed`.
- Retrying non-idempotent requests: the second call may run the side effect twice.
- Putting the timeout inside the retry layer, so each attempt gets a new budget you did not intend.
- Forgetting the feature flag: the layer is missing at compile time, and the error points at the wrong place.
- Ignoring the error from `ready()`: it means the service has failed and must be replaced.

## Review
- [ ] Every `call` is preceded by `ready()` or uses `oneshot`.
- [ ] Outbound calls have a timeout.
- [ ] Expensive services have a concurrency or load limit.
- [ ] Retries only wrap idempotent operations.
- [ ] Clones of a service are taken with the readiness pattern.
