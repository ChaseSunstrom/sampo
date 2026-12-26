---
name: netlink-packet-core
title: netlink-packet-core (Rust)
area: rust
tags: [rust, linux, netlink, networking, serialization]
detect: [dep:netlink-packet-core]
related: [netlink-sys, netlink-packet-route, netlink-packet-generic]
---
netlink-packet-core: the shared message layer for Linux netlink: the header, the message envelope and the serialize and deserialize traits the protocol crates build on.

## Verify
- `cargo tree -i netlink-packet-core`: the protocol crates that depend on it and their versions.
- `cargo test`: encode-then-decode round trips for each message type pass.
- `ip -details link show`: a cross-check against the kernel view on the same host, for the link data a test reads.

## Test first
Round-trip a message through the buffer types and check that the length field matches the bytes written.
```rust
#[test]
fn header_length_matches_buffer() {
    use netlink_packet_core::{NetlinkBuffer, NetlinkHeader};
    let mut bytes = vec![0u8; NetlinkHeader::default().buffer_len()];
    let mut buf = NetlinkBuffer::new(&mut bytes);
    buf.set_length(16);
    assert_eq!(buf.length(), 16);
}
```

## Do
- Check the length field before reading a payload, and reject a message that claims more bytes than the buffer holds.
- Serialize with the buffer length computed first, then write into a buffer of exactly that size.
- Parse multi-part responses until the done message, and treat a missing done as an error.
- Keep the protocol-specific payload in its own crate (route, generic, wireguard) and use core only for the envelope.
- Handle the error message type: a negative error code is a kernel errno, not a crash.
- Match the netlink family you open with the payload type you parse.

## Avoid
- Trusting the length field without a bounds check: a bad length reads past the buffer. Check it first.
- Parsing the payload before checking the message type: a wrong type reads as garbage fields. Dispatch on the type.
- Treating an error message with code 0 as a failure: code 0 is an acknowledgement. Check for nonzero.
- Mixing little-endian and big-endian fields: netlink headers are native-endian and some attributes are network order. Read the protocol's spec for each field.
- Ignoring multi-part flags: a dump split across messages looks complete after the first. Read until done.
- Assuming the kernel sends one message per read: a single read can hold several. Loop over the buffer.

## Review
- [ ] Length fields are checked against the buffer before parsing.
- [ ] Message types are dispatched before the payload is read.
- [ ] Multi-part dumps are read to the done message.
- [ ] Error codes are read as errno values.
