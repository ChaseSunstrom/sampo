"""T-10533 (c4 of T-10492): the generic http connector kind. A connector sets `url` (the base), `hosts` (an allowlist of
host names; default: the url's host), and optionally `allow_private`, `token_header` (default Authorization), `token_prefix`
(default "Bearer "), `max_bytes` and `timeout`. Its first secret ref is the token. `get` (read) fetches a path under the url;
`post` (send) sends a JSON or text body to one. Reject paths and bodies needing local redaction before sending.

Every request is checked before it leaves: http or https only, no user name in the url, the host on the allowlist, and no
loopback, private, link-local, multicast, reserved or unspecified address unless allow_private is set. The check runs twice:
before the request, and again on each connection, which dials the address it checked (so a name cannot answer a public
address to the check and a private one to the request: DNS rebinding). Bodies are capped at max_bytes both ways, a response
past the cap is cut and marked truncated, the whole answer must arrive within the timeout, and at most REDIRECTS redirects
are followed, each to the same scheme and host (a redirect elsewhere is refused, so the token never follows one; a post is
never redirected). Proxies from the environment are not used: they would route around those checks. The token is sent only
in its header, is redacted from every result, and no line here logs, so it reaches no log."""
import http.client
import io
import json
import re
import socket
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

from sampo import concerns, core
from sampo.connectors import registry
from sampo.connectors.registry import Action, ConnectorError

DEFAULT_MAX_BYTES = 65536
MAX_BYTES_CAP = 1_000_000
DEFAULT_TIMEOUT = 10.0
MAX_TIMEOUT = 60.0
REDIRECTS = 3
CHUNK = 65536
HEADER = re.compile(r"[A-Za-z0-9-]{1,64}")
TRUE = ("true", "yes", "1")


def _flag(cfg, key):
    v = cfg.get(key, False)
    return v is True or (isinstance(v, str) and v.strip().lower() in TRUE)


def _number(cfg, key, default, lo, hi, cast):
    v = cfg.get(key, default)
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        raise ConnectorError(f"config {key} is a number from {lo} to {hi}")
    try:
        n = cast(v)
    except (ValueError, OverflowError):
        raise ConnectorError(f"config {key} is a number from {lo} to {hi}, not {str(v)[:20]!r}") from None
    if not lo <= n <= hi:
        raise ConnectorError(f"config {key} is a number from {lo} to {hi}, not {n}")
    return n


def _parse(text, what):
    """urlsplit, with a bad port (or any other unparseable url) as a named refusal rather than a ValueError."""
    try:
        parts = urllib.parse.urlsplit(text)
        _ = parts.port
    except ValueError:
        raise ConnectorError(f"{what} does not parse (a bad host or port)") from None
    return parts


def _url(cfg):
    base = cfg.get("url")
    if not isinstance(base, str) or not base:
        raise ConnectorError("an http connector needs a url in its config (the base it calls)")
    parts = _parse(base, "an http connector's url")
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ConnectorError(f"an http connector's url is http or https with a host (its scheme here is {parts.scheme[:20]!r})")
    return parts


def _allowed_hosts(cfg, url):
    raw = cfg.get("hosts")
    if raw in (None, ""):
        return {url.hostname.lower().rstrip(".")}
    if not isinstance(raw, str):
        raise ConnectorError("config hosts is a comma-separated list of host names")
    return {h.strip().lower().rstrip(".") for h in raw.split(",") if h.strip()}


def _port(parts):
    return parts.port or (443 if parts.scheme == "https" else 80)


def _resolve(host, port):
    """The addresses a name answers with, from concerns._resolve (the proofs' check, with its RESOLVE_TIMEOUT). A name that
    does not resolve, or does not answer in time, is a refusal."""
    try:
        addrs = concerns._resolve(host, port)
    except (OSError, ValueError):
        addrs = []
    if not addrs:
        raise ConnectorError(f"host {host!r} does not resolve (or not in time)")
    return addrs


def _blocked(addr, allow_private):
    """concerns._public is the one public-address test: it also refuses 6to4 and NAT64, which carry private IPv4 addresses."""
    return not allow_private and not concerns._public(addr)


def _check_url(target, allowed, allow_private):
    """Refuse a url before it is sent: scheme, user name, allowlist, then every address its host resolves to."""
    parts = _parse(target, "a request url")
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ConnectorError("a request goes to http or https only")
    if parts.username is not None or parts.password is not None:
        raise ConnectorError("a url with a user name in it is refused")
    host = parts.hostname.lower().rstrip(".")
    if host not in allowed:
        raise ConnectorError(f"host {host!r} is not on the allowlist of this connector (hosts: {', '.join(sorted(allowed))})")
    if any(_blocked(addr, allow_private) for addr in _resolve(host, _port(parts))):
        raise ConnectorError(f"host {host!r} resolves to a loopback or private address, which this connector does not allow")


def _pinned(allowed, allow_private, socks):
    """Handlers whose connections resolve their host again, refuse unless every address it answers is allowed, and dial the
    address they checked. The same check as _check_url, made at the moment of the connection, so a name that changed its
    answer since the check is still refused (DNS rebinding). Every socket dialed is appended to socks, for the watchdog."""
    def dial(host, port, timeout, source):
        host = host.rstrip(".").lower()
        if host not in allowed:
            raise ConnectorError(f"host {host!r} is not on the allowlist of this connector")
        addrs = _resolve(host, port)
        if any(_blocked(addr, allow_private) for addr in addrs):
            raise ConnectorError(f"host {host!r} resolves to a loopback or private address, which this connector does not allow")
        # every address was checked above: try them in order, so a refused or unroutable first address falls through to the next
        last = None
        for addr in addrs:
            try:
                sock = socket.create_connection((str(addr), port), timeout, source)
            except OSError as e:
                last = e
                continue
            socks.append(sock)
            return sock
        raise last

    class Plain(http.client.HTTPConnection):
        def connect(self):
            self.sock = dial(self.host, self.port, self.timeout, self.source_address)

    class Tls(http.client.HTTPSConnection):
        def connect(self):
            self.sock = self._context.wrap_socket(dial(self.host, self.port, self.timeout, self.source_address),
                                                  server_hostname=self.host)

    class PlainHandler(urllib.request.HTTPHandler):
        def http_open(self, req):
            return self.do_open(Plain, req)

    class TlsHandler(urllib.request.HTTPSHandler):
        def https_open(self, req):
            return self.do_open(Tls, req, context=self._context)

    return PlainHandler(), TlsHandler()


class _SameOriginRedirects(urllib.request.HTTPRedirectHandler):
    """Follows at most REDIRECTS redirects, each to the same scheme and host as the request and past the same checks. A
    post is never redirected: urllib would turn it into a GET and report that GET's status as the send's."""
    max_redirections = REDIRECTS

    def __init__(self, origin, allowed, allow_private):
        self.origin, self.allowed, self.allow_private = origin, allowed, allow_private

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if req.get_method() == "POST":
            raise ConnectorError(f"a post is not redirected (the answer was a redirect, status {code})")
        new = _parse(newurl, "a redirect")
        if (new.scheme, new.netloc.lower()) != self.origin:
            raise ConnectorError("a redirect to another scheme or host is refused (the connector follows redirects on its own origin only)")
        _check_url(newurl, self.allowed, self.allow_private)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _read(src, cap, deadline, host):
    """Up to cap bytes from src, read in chunks; an answer still arriving past the deadline is a refusal, so a server that
    trickles bytes cannot hold the call open past the connector's timeout."""
    buf = bytearray()
    while len(buf) < cap:
        if time.monotonic() > deadline:
            raise ConnectorError(f"the answer from {host} ran past the connector's timeout")
        chunk = src.read1(min(CHUNK, cap - len(buf)))
        if not chunk:
            break
        buf += chunk
    return bytes(buf)


def _shut(socks, expired):
    """The watchdog: at the call's timeout every socket the call opened is shut down, which ends any read at once, whether
    it is waiting on the status line, the headers, the body or a redirect hop. The call's budget is one timeout in all."""
    expired.set()
    for s in list(socks):
        try:
            s.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass


def _fetch(opener, req, timeout, cap, deadline, host):
    """(status, raw): the answer's status and up to cap bytes of its body. A status answer (4xx, 5xx, or a redirect loop) is
    a result, not a refusal."""
    try:
        with opener.open(req, timeout=timeout) as resp:
            return resp.status, _read(resp, cap, deadline, host)
    except urllib.error.HTTPError as e:
        with e:
            src = e.fp if e.fp is not None else io.BytesIO()
            return e.code, _read(src, cap, deadline, host)
    except urllib.error.URLError as e:
        raise ConnectorError(f"the request to {host} failed ({type(e.reason).__name__})") from None
    except http.client.HTTPException as e:
        raise ConnectorError(f"the answer from {host} is not HTTP ({type(e).__name__})") from None
    except OSError as e:  # a timeout or a reset while reading
        raise ConnectorError(f"the request to {host} failed ({type(e).__name__})") from None


def _redact(text, token):
    """The token, and the form a JSON echo writes it in, become [redacted]."""
    if not token:
        return text
    for form in {token, json.dumps(token)[1:-1]}:
        text = text.replace(form, "[redacted]")
    return text


def _check_request_text(path, data, structured):
    """Apply Sampo's outward text policy before sending. Changing an API path or payload can change the operation."""
    try:
        terms = core.private_terms()
    except core.PrivateTermsUnreadable:
        raise ConnectorError("cannot check private terms for the http request") from None

    def check(text):
        if core.redact_local(core.redact(text), terms) != text:
            raise ConnectorError("the http request contains private text, edit the path or body before sending")

    check(path)
    decoded = urllib.parse.unquote_plus(path)
    if decoded != path:
        check(decoded)
    if data:
        # Inspect the serialized request too. JSON escapes can hide a configured term in a field name or value.
        text = data.decode("utf-8")
        check(text)
        if structured:
            check(json.dumps(json.loads(text), ensure_ascii=False))


class Http(registry.Kind):
    name = "http"
    actions = {"get": Action("read", ("path",)), "post": Action("send", ("path", "body"))}

    def call(self, action, args, cfg, env):
        url = _url(cfg)
        allowed = _allowed_hosts(cfg, url)
        allow_private = _flag(cfg, "allow_private")
        max_bytes = _number(cfg, "max_bytes", DEFAULT_MAX_BYTES, 1, MAX_BYTES_CAP, int)
        timeout = _number(cfg, "timeout", DEFAULT_TIMEOUT, 0.1, MAX_TIMEOUT, float)
        path = args.get("path", "/")
        if not isinstance(path, str) or not path.startswith("/") or path.startswith("//"):
            raise ConnectorError("the path of an http call is a path under the connector's url, starting with one /")
        base = urllib.parse.urlunsplit((url.scheme, url.netloc, url.path, "", ""))
        target = base.rstrip("/") + path
        origin = (url.scheme, url.netloc.lower())

        token = str(next(iter(env.values()), "") or "")
        headers = {"Accept": "application/json, text/plain;q=0.9, */*;q=0.5", "User-Agent": "sampo-connector"}
        if token:
            name = cfg.get("token_header", "Authorization")
            if not isinstance(name, str) or not HEADER.fullmatch(name):
                raise ConnectorError("config token_header is one header name (letters, digits and -)")
            if "\r" in token or "\n" in token:
                raise ConnectorError("the secret for this connector holds a line break, which a header cannot carry")
            headers[name] = str(cfg.get("token_prefix", "Bearer ")) + token

        data, method = None, "GET"
        if action == "post":
            method = "POST"
            body = args.get("body", "")
            if isinstance(body, (dict, list)):
                data, headers["Content-Type"] = json.dumps(body, sort_keys=True).encode("utf-8"), "application/json"
            elif isinstance(body, str):
                data, headers["Content-Type"] = body.encode("utf-8"), "text/plain; charset=utf-8"
            else:
                raise ConnectorError("a post body is a mapping, a list or text")
            if len(data) > max_bytes:
                raise ConnectorError(f"the body is {len(data)} bytes, over this connector's max_bytes ({max_bytes})")

        _check_request_text(path, data, headers.get("Content-Type") == "application/json")
        _check_url(target, allowed, allow_private)
        socks, expired = [], threading.Event()
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}), *_pinned(allowed, allow_private, socks),
            _SameOriginRedirects(origin, allowed, allow_private))
        req = urllib.request.Request(target, data=data, headers=headers, method=method)
        deadline = time.monotonic() + timeout
        # a token that starts inside the cap is whole in the read, so the redaction below sees all of it; the escaped
        # form is the one a JSON echo writes, and it can be longer than the token's own bytes
        escaped = json.dumps(token)[1:-1].encode("utf-8")
        cap = max_bytes + 1 + max(len(token.encode("utf-8")), len(escaped))
        watchdog = threading.Timer(timeout, _shut, (socks, expired))
        watchdog.daemon = True
        watchdog.start()
        # the watchdog cuts the sockets at the timeout: a cut read looks like an early end, so the flag decides, not the read
        timed_out = f"the request to {url.hostname} ran past the connector's timeout"
        try:
            status, raw = _fetch(opener, req, timeout, cap, deadline, url.hostname)
        except (ConnectorError, OSError, http.client.HTTPException):
            if expired.is_set():
                raise ConnectorError(timed_out) from None
            raise
        finally:
            watchdog.cancel()
        if expired.is_set():
            raise ConnectorError(timed_out)

        text = _redact(raw.decode("utf-8", "replace"), token).encode("utf-8")
        body = text[:max_bytes].decode("utf-8", "ignore")
        truncated = len(raw) > max_bytes or len(text) > max_bytes
        return {"ok": 200 <= status < 300, "status": status, "body": body, "truncated": truncated}


registry.register(Http())
