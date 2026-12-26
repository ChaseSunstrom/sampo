"""Small stdlib HTTP helpers shared by the probes, the bench and the gateway tests."""
import http.client
import ipaddress
import json
import ssl
from urllib.parse import urlsplit


def connect(endpoint, timeout=30):
    """An HTTP(S) connection to the host in `endpoint` plus the path prefix of its URL ("" when there is none)."""
    u = urlsplit(endpoint)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise ValueError(f"not an http(s) endpoint: {endpoint!r}")
    if u.scheme == "https":
        return http.client.HTTPSConnection(u.hostname, u.port or 443, timeout=timeout, context=ssl.create_default_context()), u.path.rstrip("/")
    return http.client.HTTPConnection(u.hostname, u.port or 80, timeout=timeout), u.path.rstrip("/")


def request(endpoint, method, path, body=None, headers=None, timeout=30):
    """One whole request; returns (status, body bytes). Raises OSError/HTTPException/ValueError on a transport failure."""
    conn, prefix = connect(endpoint, timeout)
    try:
        h = dict(headers or {})
        data = None
        if body is not None:
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            h.setdefault("content-type", "application/json")
        conn.request(method, prefix + path, body=data, headers=h)
        r = conn.getresponse()
        return r.status, r.read()
    finally:
        conn.close()


def is_loopback(host):
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:  # "" (every interface) or a name we cannot vouch for
        return False


def check_key_transport(endpoint):
    """Raise ValueError when a key sent to `endpoint` would cross a network in the clear: plain http beyond loopback."""
    u = urlsplit(endpoint)
    if u.scheme == "http" and not is_loopback(u.hostname or ""):
        raise ValueError(f"refusing to send an API key over plain http to {u.hostname}: use an https url (plain http is allowed on loopback only)")


def auth_headers(api_key, endpoint):
    """The headers for a key; empty when there is none. Raises ValueError rather than put a key on plain http beyond
    loopback: every caller names the endpoint the headers are for, so none can skip the check. The key is passed on,
    never logged by this package."""
    if not api_key:
        return {}
    check_key_transport(endpoint)
    return {"authorization": "Bearer " + api_key, "x-api-key": api_key}
