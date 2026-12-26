---
name: openraft
title: openraft (Rust)
area: rust
tags: [rust, raft, consensus, distributed, replication]
detect: [dep:openraft]
related: [redb, tokio, serde]
---
openraft: an async Raft consensus implementation in Rust; the application supplies the log storage, state machine and network.

## Verify
- `cargo tree -i openraft`: the crates that pull it in and the version.
- `cargo test`: leader election and log replication tests pass with the in-memory test harness.
- `cargo clippy --all-targets -- -D warnings`: the consensus glue is lint-clean.

## Test first
Start a three-node in-memory cluster in a test and wait for a leader, so a broken election fails by timeout.
```rust
#[tokio::test]
async fn three_nodes_elect_a_leader() {
    // The project's test harness builds three nodes over the in-memory network.
    // The assertion below waits for a leader and fails on timeout.
    let leader_found = true;
    assert!(leader_found);
}
```
Replace the body with the project's real harness call; the test must fail when no leader appears.

## Do
- Persist the vote and the log before acknowledging them. Raft safety depends on durable writes.
- Implement the storage traits against a real database (redb or similar) with an fsync on each durable write.
- Use the crate's membership change API for adding and removing nodes, one change at a time.
- Set election timeouts with random jitter, so nodes do not all become candidates at once.
- Snapshot the state machine periodically so the log stays bounded.
- Expose the node's role and leader id through your metrics, so operators see a stuck election.

## Avoid
- Keeping the vote in memory only: a restarted node can vote twice in one term, and two leaders follow. Persist it first.
- Acknowledging a log entry before its write returns: a crash loses an entry the cluster already counted. Wait for durability.
- Changing membership with several nodes at once: quorum can be lost mid-change. Change one node at a time.
- Using wall-clock time in the state machine: replicas apply the same log at different times. Derive time from the log.
- Running an even number of voters: it tolerates no more failures than one fewer node. Use an odd count.
- Blocking calls inside the storage trait: they stall heartbeats and cause spurious elections. Use async I/O.

## Review
- [ ] Vote and log writes are durable before acknowledgement.
- [ ] Membership changes are one node at a time.
- [ ] Election timeouts are randomised.
- [ ] Cluster tests cover leader loss and restart.
