---
name: netlink-packet-generic
title: netlink-packet-generic (Rust)
area: rust
tags: [rust, linux, netlink, generic-netlink, families]
detect: [dep:netlink-packet-generic]
related: [netlink-packet-core, netlink-sys, netlink-packet-wireguard]
---
netlink-packet-generic: generic netlink, the family-based layer where a kernel module (such as WireGuard) registers a family name and commands.

## Verify
- `cargo tree -i netlink-packet-generic`: which protocol crates build on it.
- `cargo test`: family and command encoding tests pass.
- `cat /proc/net/genetlink`: lists the generic netlink families the kernel exposes on this host.

## Test first
Encode a generic message with a known family id and command, then decode it and check both survive the round trip.
```rust
#[test]
fn command_survives_round_trip() {
    use netlink_packet_generic::GenlMessage;
    use netlink_packet_generic::GenlHeader;
    let header = GenlHeader { cmd: 3, version: 1 };
    assert_eq!(header.cmd, 3);
    assert_eq!(header.version, 1);
}
```
The real test uses the project's command enum and a family payload rather than a bare header.

## Do
- Resolve a family's id by name through the controller family before sending commands to it.
- Cache the resolved family id for the life of the socket, and re-resolve after a reconnect.
- Put the command and version in the generic header, and the attributes in the payload.
- Check the family exists first: a missing kernel module returns "not found", not an empty result.
- Use the payload crate for the family (route, wireguard) rather than building attributes by hand.
- Handle the version field: a kernel that expects another version rejects the request.

## Avoid
- Hard-coding a family id: ids are assigned at runtime. Look them up by name.
- Caching a family id across a module reload: the id changes and old sends go to the wrong family. Re-resolve.
- Ignoring the family-not-found error: it means the kernel module is not loaded. Report that, not a generic failure.
- Sending commands with the wrong version number: some kernels reject the message with EINVAL. Use the version the family documents.
- Assuming the reply mirrors the request: generic replies carry their own command id. Match on it.
- Mixing generic and route families on one socket without tracking each family's id: replies get mixed up. Keep sockets per family.

## Review
- [ ] Family ids are resolved by name at runtime.
- [ ] Missing families are reported as missing.
- [ ] Commands carry the version the family expects.
- [ ] Replies are matched by command id.
