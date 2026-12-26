"""T-14034: the IPv4 address an IP address stands for. Every guard that checks a destination reads the address through
here, so no spelling of a metadata address or of loopback passes one check and fails another.

An IPv6 address carries at most one IPv4 address: the forms below are disjoint (mapped ::ffff:0:0/96, compatible ::/96,
NAT64 64:ff9b::/96, NAT64 local-use 64:ff9b:1::/48, 6to4 2002::/16)."""
import ipaddress

NAT64 = ipaddress.ip_network("64:ff9b::/96")  # RFC 6052: the well-known prefix, the IPv4 address in the low 32 bits
NAT64_LOCAL = ipaddress.ip_network("64:ff9b:1::/48")  # RFC 8215: the local-use prefix, the IPv4 address split around bits 64-71
COMPAT = ipaddress.ip_network("::/96")  # the deprecated IPv4-compatible form (::a.b.c.d); :: and ::1 are its two special ones


def mapped(ip):
    """The IPv4 address an IPv4-mapped IPv6 address (::ffff:a.b.c.d) stands for, else the address itself. Loopback is
    read through this only: a NAT64 or 6to4 address reaches another host's loopback, never ours."""
    return getattr(ip, "ipv4_mapped", None) or ip


def carried(ip):
    """The IPv4 address an IPv6 address carries under any of its forms (mapped, compatible, NAT64 either prefix, 6to4),
    else the address itself. Metadata, unspecified and public-target checks read this as well as the address."""
    if ip.version != 6:
        return ip
    if ip.ipv4_mapped:
        return ip.ipv4_mapped
    value = int(ip)
    if ip in NAT64:
        return ipaddress.IPv4Address(value & 0xFFFFFFFF)
    if ip in NAT64_LOCAL:  # bits 48-63 hold the high 16 bits of the IPv4 address, bits 72-87 the low 16
        return ipaddress.IPv4Address((((value >> 64) & 0xFFFF) << 16) | ((value >> 40) & 0xFFFF))
    if ip.sixtofour:
        return ip.sixtofour
    if value > 1 and ip in COMPAT:  # T-11364: ::a.b.c.d; :: and ::1 are not
        return ipaddress.IPv4Address(value & 0xFFFFFFFF)
    return ip


def targets(ip):
    """Every address a connection to ip could reach: ip itself, then the IPv4 address it carries, if any."""
    out = carried(ip)
    return (ip,) if out is ip else (ip, out)
