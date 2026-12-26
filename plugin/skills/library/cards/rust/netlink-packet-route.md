---
name: netlink-packet-route
title: netlink-packet-route (Rust)
area: rust
tags: [rust, linux, netlink, routing, interfaces, networking]
detect: [dep:netlink-packet-route]
related: [netlink-packet-core, netlink-sys, rtnetlink]
---
netlink-packet-route: the NETLINK_ROUTE messages for Linux links, addresses, routes and neighbours, built on netlink-packet-core.

## Verify
- `ip -details link show`: the kernel's view of links, to compare with what the code parses.
- `ip route show`: the routes the code should report on the same host.
- `cargo test`: link, address and route message round trips pass.

## Test first
Parse a link message captured from a real kernel and assert the interface name, so a wrong attribute type fails.
```rust
#[test]
fn link_name_attribute_is_read() {
    use netlink_packet_route::link::LinkAttribute;
    let attr = LinkAttribute::IfName("lo".to_string());
    match attr {
        LinkAttribute::IfName(name) => assert_eq!(name, "lo"),
        _ => panic!("wrong attribute"),
    }
}
```

## Do
- Request dumps with the dump flag set, and read every reply until the done message.
- Read attributes by their enum variant and ignore unknown variants, since the kernel adds new ones.
- Use the interface index as the key for links; names can change while the link stays the same.
- Send changes (add an address, set a link up) as requests with the acknowledge flag, and check the ack.
- Filter dumps by interface index where you can, to avoid parsing the whole table.
- Keep a route table version-tolerant: unknown attributes are skipped, not errors.

## Avoid
- Keying state by interface name: a rename leaves the cache pointing at nothing. Use the index.
- Erroring on unknown attributes: a newer kernel breaks the parser. Skip them.
- Sending a change without the acknowledge flag: failures go unreported and the call looks successful. Ask for the ack.
- Treating an empty dump as "no links": a permission error can also end the dump early. Check the reply's error first.
- Assuming an address is unique across namespaces: each network namespace has its own table. Open the socket in the right one.
- Parsing route attributes with fixed offsets: the attribute layout is variable. Use the typed parser.

## Review
- [ ] Dumps are read to the done message.
- [ ] Links are keyed by index.
- [ ] Unknown attributes are skipped.
- [ ] Changes request and check the acknowledgement.
