---
name: netlink-sys
title: netlink-sys (Rust)
area: rust
tags: [rust, linux, netlink, sockets, kernel]
detect: [dep:netlink-sys]
related: [netlink-packet-core, netlink-packet-route, nix]
---
netlink-sys: the socket layer for Linux netlink: open a netlink socket for a protocol, bind it, send and receive raw buffers.

## Verify
- `cargo tree -i netlink-sys`: the crates that pull it in and the version.
- `cargo test`: socket open and send tests pass on Linux.
- `ls -l /proc/$$/fd`: lists open descriptors, useful to confirm a socket closes on drop.

## Test first
Open a route socket, check it is a netlink socket, and let it close on drop, so a leaked descriptor shows up.
```rust
#[test]
fn route_socket_opens_and_closes() {
    use netlink_sys::{protocols::NETLINK_ROUTE, Socket};
    let socket = Socket::new(NETLINK_ROUTE);
    assert!(socket.is_ok());
}
```
Socket creation can fail in a restricted sandbox; the test should say so rather than pass silently.

## Do
- Choose the protocol constant for the subsystem you talk to (route, generic, audit) and state it in the code.
- Bind before sending when you need replies addressed to your port, and let the kernel assign the port id.
- Set the socket non-blocking for event loops and handle the would-block result.
- Read into a buffer sized for the largest message you expect, and loop over the bytes returned.
- Close the socket explicitly on error paths; the descriptor is a finite resource.
- Use the same socket for a request and its reply, since replies come back on the sender's port.

## Avoid
- Sending on an unbound socket and expecting replies: the port is unset and the reply has nowhere to go. Bind first.
- Reading a fixed-size buffer and assuming one message per read: several messages can arrive together. Loop over the buffer.
- Blocking forever on a read with no timeout: a silent kernel path stalls the thread. Use non-blocking reads with a deadline.
- Sharing one socket between threads without a lock: replies interleave. Give each thread its own socket.
- Ignoring EPERM on sensitive protocols such as audit: some operations need CAP_NET_ADMIN or root. Report the capability, not a generic error.
- Forgetting to set the sequence number: replies cannot be matched to requests. Set it and check it on the reply.

## Review
- [ ] The protocol constant is named and matches the payload.
- [ ] Sockets are bound before replies are expected.
- [ ] Reads loop over all messages in a buffer.
- [ ] Sockets close on every error path.
