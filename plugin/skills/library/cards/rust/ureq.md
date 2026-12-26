---
name: ureq
title: ureq (Rust)
area: rust
tags: [rust, http, client, blocking, sync]
detect: [dep:ureq]
related: [reqwest, rustls, url]
---
ureq: a small, blocking HTTP client for Rust, with no async runtime, suitable for CLIs and simple integrations.

## Verify
- `cargo tree -i ureq`: the version in use and the TLS backend it selects.
- `cargo test`: request tests against a local test server pass.
- `curl -sS -o /dev/null -w "%{http_code}\n" URL`: an independent check that the endpoint answers (replace URL).

## Test first
Call a local test server with a short timeout and check the status, so a missing timeout or a wrong URL fails.
```rust
#[test]
fn get_returns_status_from_local_server() {
    let server = crate::tests::one_shot_server(200, "ok");
    let agent = ureq::AgentBuilder::new()
        .timeout(std::time::Duration::from_secs(5))
        .build();
    let res = agent.get(&server.url()).call().unwrap();
    assert_eq!(res.status(), 200);
}
```
The helper is the project's own test server; the agent builder is the ureq 2.x form, so check the version first.

## Do
- Build one agent per process and reuse it, so connections are pooled.
- Set a timeout on the agent; the default leaves a slow server holding the call open.
- Check the status: ureq returns an error for 4xx and 5xx responses by default, and the error carries the body.
- Read the body with a size limit when the server is not trusted.
- Send the user agent and any auth headers explicitly, not from the environment.
- Use the TLS backend the project already ships (rustls) and name it in the manifest.

## Avoid
- Calling the global helper for every request: each call builds a new agent and loses the pool. Share an agent.
- Using the default timeouts for a script that must finish: a hung server stalls the whole run. Set one.
- Reading an unlimited body from an untrusted host: memory use grows with the response. Limit the read.
- Treating an error status as a transport failure: the error still carries the response. Read its status and body.
- Mixing the 2.x and 3.x APIs from examples: method names differ between versions. Check the version.
- Blocking calls on an async runtime thread: they stall every task on that thread. Use spawn_blocking.

## Review
- [ ] One agent is shared and has timeouts.
- [ ] Error statuses are handled and not treated as transport failures.
- [ ] Response bodies are size limited when untrusted.
- [ ] Blocking calls stay off async worker threads.
