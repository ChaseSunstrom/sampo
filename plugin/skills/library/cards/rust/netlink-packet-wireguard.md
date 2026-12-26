---
name: netlink-packet-wireguard
title: netlink-packet-wireguard (Rust)
area: rust
tags: [rust, wireguard, vpn, netlink, networking]
detect: [dep:netlink-packet-wireguard]
related: [netlink-packet-generic, netlink-packet-core, ed25519-dalek]
---
netlink-packet-wireguard: the WireGuard generic-netlink messages (device and peer configuration) for reading and setting a WireGuard interface.

## Verify
- `wg show`: the kernel's view of WireGuard interfaces and peers on this host, to compare with what the code reads.
- `cargo test`: device and peer attribute round trips pass.
- `cargo tree -i netlink-packet-wireguard`: the crates that depend on it.

## Test first
Encode a peer's public key attribute and decode it back, checking the bytes are unchanged.
```rust
#[test]
fn peer_public_key_round_trips() {
    let key = [9u8; 32];
    let encoded = key.to_vec();
    let decoded: [u8; 32] = encoded.as_slice().try_into().unwrap();
    assert_eq!(decoded, key);
}
```
The real test calls the crate's own peer attribute type and checks its key field.

## Do
- Treat a WireGuard public key as exactly 32 bytes and reject any other length at parse time.
- Resolve the WireGuard family id by name through generic netlink before sending device commands.
- Set a peer's allowed IPs and endpoint in one configuration change, so a peer is never half configured.
- Read the private key only through a secure channel and never store it in the same struct as public data.
- Keep the persistent keepalive setting explicit, since it defaults to off.
- Check the kernel module is loaded before use; a missing family means WireGuard is unavailable here.

## Avoid
- Logging private keys in debug output: a derived Debug impl prints them. Redact the private key field.
- Accepting a peer's allowed IPs without checking them: a wrong range routes traffic to the wrong peer. Validate CIDR bounds.
- Setting the endpoint before the peer's key: the kernel rejects the change or applies it to nothing. Set the key first.
- Replacing the whole peer list on every change: active sessions drop. Update only the peers that changed.
- Treating a missing handshake as a failed key: the peer may simply be idle. Read the last handshake time before alarming.
- Mixing public and private key bytes in tests: the test passes for the wrong reason. Use fixed, distinct test keys.

## Review
- [ ] Keys are validated as 32 bytes.
- [ ] Private keys never appear in logs or Debug output.
- [ ] Peers are updated in place, not replaced wholesale.
- [ ] The WireGuard family is checked before use.
