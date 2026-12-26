"""Sampo Factory providers (T-10512): one provider per name in each org, of one of the KINDS. A provider's key is
write-only: it is written 0600 into the volume's keys/ folder under a random key id, and is never returned, logged,
audited or put in the database. A health probe sends one GET to the provider's model list; it reports the status of a
public address, and only ok for a private one, this machine's own (loopback) among them.

routes() is the API route table: (method, pattern, scope, handler); handler(ctx, params, body) -> (status, body).
ctx carries store, actor (with member_id and can(scope, org_id)) and root, the volume folder.
The HTTP server that will mount routes() is the API child's (T-10507, api.MODULES); the harness half of the task (wiring
providers into harness runs) is deferred; nothing here calls a provider from a harness."""
import contextlib
import http.client
import ipaddress
import json
import logging
import os
import re
import socket
import sqlite3
import ssl
import stat
import threading
import time
import unicodedata
import urllib.parse
from collections import namedtuple

from sampo import ipembed, models
from sampo.factory import security
from sampo.factory import store as st

log = logging.getLogger("sampo.factory.providers")

SCHEMA_VERSION = 1
MAX_KEY = 512
PROBE_TIMEOUT = 5.0
MAX_BASE = 2048  # characters of base_url the table holds
ORPHAN_KEY_GRACE = 600  # seconds: a live create owns its key file for far less than this
_COMPAT = ipaddress.ip_network("::/96")  # the deprecated IPv4-compatible form (::a.b.c.d); :: and ::1 are its two special ones
_COLS = "id, org_id, name, kind, base_url, key_id, created_at, last_probe_at, last_probe_ok"

Kind = namedtuple("Kind", "default_base models_path auth_header")
OPTIONAL_KEY = frozenset({"llamacpp", "vllm", "compatible"})  # an auth-header kind that a keyless server also serves

KINDS = {
    "anthropic": Kind("https://api.anthropic.com", "/v1/models", "x-api-key"),
    "openai": Kind("https://api.openai.com", "/v1/models", "Authorization"),
    "openrouter": Kind("https://openrouter.ai/api", "/v1/models", "Authorization"),
    "litellm": Kind(None, "/v1/models", "Authorization"),
    "ollama": Kind(None, "/api/tags", None),  # no default: inside the hub's container, loopback is not the host's
    "llamacpp": Kind(None, "/v1/models", "Authorization"),
    "vllm": Kind(None, "/v1/models", "Authorization"),
    "compatible": Kind(None, "/v1/models", "Authorization"),
}

SCHEMA = """CREATE TABLE providers (
    id TEXT PRIMARY KEY,
    org_id TEXT NOT NULL,
    name TEXT NOT NULL,
    kind TEXT NOT NULL,
    base_url TEXT NOT NULL,
    key_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_probe_at TEXT,
    last_probe_ok INTEGER,
    UNIQUE (org_id, name)
);
CREATE INDEX providers_org ON providers (org_id)"""


class ProviderError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


_now = st.now  # one clock for the factory's tables


def _ensure(store):
    store.ensure("providers", SCHEMA_VERSION, SCHEMA)


def _keys_dir(root):
    return os.path.join(root, "keys")


_KEY_ID = re.compile(r"[a-z2-7]{12}")  # store.new_id(): 60 bits of lowercase base32


def _check_id(key_id):
    if not isinstance(key_id, str) or not _KEY_ID.fullmatch(key_id):
        raise OSError("invalid provider key id")


def key_path(root, key_id):
    _check_id(key_id)
    return os.path.join(_keys_dir(root), key_id)


def _validate_key(key):
    # the message never echoes the key: it is the secret
    # ASCII: a key goes into an HTTP header, which is latin-1 at the widest
    if not isinstance(key, str) or not key.strip() or len(key) > MAX_KEY or not key.isascii() \
            or any(c in key for c in "\r\n\0"):
        raise ProviderError(400, "bad_request", "key must be one line of ASCII text, 1 to %d characters" % MAX_KEY)
    return key


def _has_control(text):
    # every Unicode control (C0, DEL, C1 such as U+009B) and format character (bidi overrides such as U+202E)
    return any(unicodedata.category(c) in ("Cc", "Cf") for c in text)


def _validate_name(name):
    if not isinstance(name, str) or not name.strip() or len(name) > 80 or _has_control(name):
        raise ProviderError(400, "bad_request", "name must be text, 1 to 80 characters, no control characters")
    return name.strip()


def _profile(name):
    """The shape models._check_url reads: its messages name the profile and the key's home, never the key."""
    return {"name": name, "key_env": "the provider's key"}


# The one bounded name lookup (T-11264): models owns it, so a base_url is looked up once and by one rule
LOOKUP_THREADS, _resolve = models.LOOKUP_THREADS, models.addresses_of
ORG_LOOKUPS = 2  # name lookups one org may have in flight: a stalled one keeps its slot, and the slots are everybody's
_looking = {}  # org -> the places its lookups in flight hold
_looking_lock = threading.Lock()


def _resolve_for(org, host):
    """_resolve within the org's share of the lookup slots. A lookup nobody answers holds its slot long past our wait, so its
    part of the share is given back when the lookup itself ends, not when we stop waiting."""
    place = object()
    with _looking_lock:
        mine = _looking.setdefault(org, set())
        if len(mine) >= ORG_LOOKUPS:
            return "busy", []
        mine.add(place)

    def ended():
        with _looking_lock:
            mine.discard(place)
            if not mine and _looking.get(org) is mine:
                del _looking[org]
    answer = _resolve(host, on_end=ended)
    if answer[0] != "slow":
        ended()
    return answer


def _check_base(name, base, sends_key, org=None):
    """The repo's rules for where a key may go (models._check_url): http or https, no user or password, no link-local
    or cloud-metadata address, and no plain http off loopback when a key goes. The unspecified address (0.0.0.0, ::)
    is refused: it is no destination, yet a connect to it reaches this host. The host is looked up once (T-11270): it
    must resolve in time, and models' rules and those here read that one answer. Returns the checked addresses; the
    probe connects to those and to no other."""
    prof = _profile(name)
    try:
        if models.local_only():
            models._check_url(prof, base, sends_key)  # refused before any lookup
        host = models._url_parts(prof, base)[1]  # no host is refused here, not sent on to a probe (T-13981)
    except models.ModelError as e:
        raise ProviderError(400, "bad_request", str(e)) from None
    answer, addresses = _resolve(host) if org is None else _resolve_for(org, host)
    if answer == "busy":
        raise ProviderError(429, "rate_limited", "this org already has %d name lookups that wait for an answer: try again later" % ORG_LOOKUPS)
    if answer == "slow":
        raise ProviderError(400, "bad_request", "base_url's host does not resolve in time; refused")
    if answer == "failed":
        raise ProviderError(400, "bad_request", "base_url's host does not resolve (no such name); refused")
    if answer == "unavailable":
        raise ProviderError(400, "bad_request", "base_url's host could not be looked up (DNS is unavailable); refused")
    found = [ipaddress.ip_address(a) for a in addresses]
    if any(_carried(a).is_unspecified for a in found):
        raise ProviderError(400, "bad_request",
                            "base_url's host is the unspecified address (0.0.0.0 or ::); use the host's own address")
    try:
        models._check_url(prof, base, sends_key, found)
    except models.ModelError as e:
        raise ProviderError(400, "bad_request", str(e)) from None
    return addresses


def _embedded(ip):
    """The IPv4 address an IPv4-mapped IPv6 address stands for, else the address itself (T-14034: ipembed)."""
    return ipembed.mapped(ip)


def _carried(ip):
    """The IPv4 address an IPv6 address carries: the mapped one, a NAT64 (64:ff9b::/96 or 64:ff9b:1::/48) target or a
    6to4 (2002::/16) one; else the address itself (T-14034: ipembed). The refusals of _check_base read this, so no
    spelling of a metadata address passes."""
    return ipembed.carried(ip)


def _compat(ip):
    """True for an IPv4-compatible address (::a.b.c.d, T-11364): the low 32 bits name an IPv4 target. :: and ::1 are
    not: they are the unspecified and loopback addresses."""
    return ip.version == 6 and int(ip) > 1 and ip in _COMPAT


def _validate_base(name, kind, base_url, sends_key, org=None):
    if base_url is None or base_url == "":
        base_url = KINDS[kind].default_base
        if base_url is None:
            raise ProviderError(400, "bad_request", "base_url is required for kind %s" % kind)
    if not isinstance(base_url, str):
        raise ProviderError(400, "bad_request", "base_url must be text")
    if len(base_url) > MAX_BASE:
        raise ProviderError(400, "bad_request", "base_url is longer than %d characters" % MAX_BASE)
    if "?" in base_url or "#" in base_url:
        raise ProviderError(400, "bad_request", "base_url takes no query or fragment")
    if _has_control(base_url):
        raise ProviderError(400, "bad_request", "base_url has a control character")
    try:
        urllib.parse.urlsplit(base_url).port  # a port outside 0-65535 or not a number
    except ValueError:
        raise ProviderError(400, "bad_request", "base_url has a bad port") from None
    base = base_url.rstrip("/")
    # the plain-http rule applies only when a key goes: not for ollama, nor an optional-key kind given none
    _check_base(name, base, sends_key, org)
    return base


def _tmp_of(path):
    return path + ".tmp"


@contextlib.contextmanager
def _key_folder(root, create=False):
    """Pin the plain keys directory for the entire operation, including cleanup."""
    path = _keys_dir(root)
    if create:
        os.makedirs(path, mode=0o700, exist_ok=True)
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        yield fd
    finally:
        os.close(fd)


def _managed(info, links=1):
    return (stat.S_ISREG(info.st_mode) and info.st_nlink == links and info.st_uid == os.geteuid()
            and stat.S_IMODE(info.st_mode) == 0o600)


def _unlink_owned(folder, name, expected):
    """Recheck the file identity before cleanup under the store writer lock."""
    current = os.stat(name, dir_fd=folder, follow_symlinks=False)
    if not os.path.samestat(current, expected):
        raise OSError("provider key file changed")
    os.unlink(name, dir_fd=folder)


def _write_key(root, key_id, key):
    _check_id(key_id)
    tmp = _tmp_of(key_id)
    with _key_folder(root, create=True) as folder:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=folder)
        published = False
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            owned = os.fstat(fd)
            try:
                os.fchmod(fd, 0o600)
                f.write(key)
                f.flush()
                os.fsync(fd)
                # Publish the complete file atomically without overwriting an existing id.
                os.link(tmp, key_id, src_dir_fd=folder, dst_dir_fd=folder, follow_symlinks=False)
                published = True
                _unlink_owned(folder, tmp, owned)
                os.fsync(folder)
            except BaseException:
                for name in ([key_id, tmp] if published else [tmp]):
                    with contextlib.suppress(OSError):
                        _unlink_owned(folder, name, owned)
                raise
        return owned


def _sweep_orphan_keys(store, root):
    # a kill after _write_key and before the INSERT commits leaves a key file no row names: plaintext with no provider.
    # Sweep the old ones here. T-11336: the sweep holds the store's writer lock, and a create holds it from its key write
    # to its row commit, so a create that stalled for longer than the grace still owns its file: the sweep waits for it
    # (across processes too: BEGIN IMMEDIATE). The grace stays for the rest.
    # ponytail: a full scan of keys/ per create, fine for a handful of providers; index it if that ever grows
    with store.tx():
        rows = store.query("SELECT key_id FROM providers WHERE key_id != ''")
        known = {r[0] for r in rows}
        now = time.time()
        cutoff = now - ORPHAN_KEY_GRACE
        with contextlib.suppress(OSError), _key_folder(root) as folder:
            for name in os.listdir(folder):
                key_id = name.removesuffix(".tmp")
                if not _KEY_ID.fullmatch(key_id) or key_id in known:
                    continue
                with contextlib.suppress(OSError):
                    info = os.stat(name, dir_fd=folder, follow_symlinks=False)
                    if cutoff <= info.st_mtime <= now:  # only a young file is kept; a future-dated one is swept (T-11305)
                        continue
                    if name == key_id and _managed(info, links=2):
                        # Interrupted between publication and unlink: only the exact two names we created.
                        _unlink_owned(folder, _tmp_of(key_id), info)
                    elif not _managed(info):
                        continue
                    _unlink_owned(folder, name, info)


def _remove_key(root, key_id, *, created=None):
    if not key_id:
        return
    _check_id(key_id)
    with contextlib.suppress(FileNotFoundError), _key_folder(root) as folder:
        # Validate both entries before deleting either. Rollback owns only the new file.
        files = {}
        for name in ([key_id] if created is not None else [key_id, _tmp_of(key_id)]):
            with contextlib.suppress(FileNotFoundError):
                info = os.stat(name, dir_fd=folder, follow_symlinks=False)
                if not _managed(info) or (created is not None and not os.path.samestat(info, created)):
                    raise OSError("not a managed provider key file")
                files[name] = info
        for name, info in files.items():
            _unlink_owned(folder, name, info)


def _row(store, org_id, provider_id):
    _ensure(store)
    rows = store.query(f"SELECT {_COLS} FROM providers WHERE id = ? AND org_id = ?", (provider_id, org_id))
    if not rows:
        raise ProviderError(404, "not_found", "no such provider")
    key_id = rows[0][5]
    if key_id and store.query("SELECT 1 FROM providers WHERE key_id = ? AND id != ? LIMIT 1", (key_id, provider_id)):
        raise ProviderError(409, "key_missing", "the provider's key file is ambiguous")
    return rows[0]


def _public(row):
    (pid, org_id, name, kind, base_url, _key_id, created_at, probe_at, probe_ok) = row
    return {"id": pid, "org_id": org_id, "name": name, "kind": kind, "base_url": base_url,
            "created_at": created_at, "last_probe_at": probe_at,
            "last_probe_ok": None if probe_ok is None else bool(probe_ok)}


def read_key(store, root, org_id, provider_id):
    """The key text, for an internal caller (routing, the probe). Never returned by an API route. A kind that takes no
    key (ollama) has no key file and reads as ""."""
    row = _row(store, org_id, provider_id)
    if not row[5]:
        return ""
    try:
        _check_id(row[5])
        with _key_folder(root) as folder:
            fd = os.open(row[5], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
            with os.fdopen(fd, "rb") as f:
                if not _managed(os.fstat(fd)):
                    raise OSError("not a managed provider key file")
                text = f.read(MAX_KEY + 1).decode("ascii")
                if len(text) > MAX_KEY or any(ch in text for ch in "\r\n\0"):
                    raise OSError("invalid provider key file")
    except FileNotFoundError:
        raise ProviderError(409, "key_missing", "the provider's key file is missing") from None
    except (OSError, UnicodeDecodeError):  # a damaged file (a power cut mid-write) is a missing key, not a 500
        raise ProviderError(409, "key_missing", "the provider's key file is unreadable") from None
    if not text:  # a power cut can leave the file empty: that is a missing key, not an empty one
        raise ProviderError(409, "key_missing", "the provider's key file is empty")
    return text


def create(store, root, actor_id, org_id, kind, name, key, base_url=None):
    return _insert(store, root, actor_id, org_id, *_checked(kind, name, key, base_url, org_id))


def _checked(kind, name, key, base_url, org=None):
    """(kind, name, key, keyed, base) of a new provider, checked. It looks the host up, so it runs with no lock held."""
    if not isinstance(kind, str) or kind not in KINDS:
        raise ProviderError(400, "bad_request", "unknown kind; one of: " + ", ".join(sorted(KINDS)))
    name = _validate_name(name)
    # llamacpp, vllm and compatible send a key only when one is given: a keyless local server is accepted
    keyed = KINDS[kind].auth_header is not None and (kind not in OPTIONAL_KEY or key not in (None, ""))
    if keyed:
        key = _validate_key(key)
    elif key not in (None, ""):
        raise ProviderError(400, "bad_request", "kind %s sends no key, so it takes none; leave the key out" % kind)
    return kind, name, key, keyed, _validate_base(name, kind, base_url, keyed, org)


def _insert(store, root, actor_id, org_id, kind, name, key, keyed, base):
    _ensure(store)
    pid, key_id = st.new_id(), (st.new_id() if keyed else "")
    if keyed:
        _sweep_orphan_keys(store, root)
    created = None
    try:
        with store.tx() as db:  # one transaction from the key write to the row: a sweep (also one) never sees it orphaned
            if keyed:  # even a provider missing its file still owns the id
                if db.execute("SELECT 1 FROM providers WHERE key_id = ?", (key_id,)).fetchone():
                    raise FileExistsError("provider key id already in use")
                created = _write_key(root, key_id, key)
            db.execute("INSERT INTO providers (id, org_id, name, kind, base_url, key_id, created_at) "
                       "VALUES (?, ?, ?, ?, ?, ?, ?)", (pid, org_id, name, kind, base, key_id, _now()))
            store.audit(actor_id, "provider.create", pid,
                        {"org": org_id, "kind": kind, "name": name, "base_url": base})
    except BaseException as e:
        if created is not None:
            _remove_key(root, key_id, created=created)
        if isinstance(e, sqlite3.IntegrityError):
            raise ProviderError(409, "exists", "a provider named %s already exists in this org" % name) from e
        raise
    log.info("provider %s created in org %s (%s)", pid, org_id, kind)
    return _public(_row(store, org_id, pid))


def list_for_org(store, org_id):
    _ensure(store)
    rows = store.query(f"SELECT {_COLS} FROM providers WHERE org_id = ? ORDER BY name", (org_id,))
    return [_public(r) for r in rows]


def _redact(text, key):
    text = str(text)
    return text.replace(key, "[key]") if key else text


def _connect_first(addresses, port, timeout):
    """A socket to the first of the checked addresses that accepts, within timeout for all of them together; the name
    is never looked up again here."""
    last = OSError("the host has no checked address")
    end = time.monotonic() + timeout
    for ip in addresses:
        left = end - time.monotonic()
        if left <= 0:
            break
        try:
            return socket.create_connection((ip, port), left)
        except OSError as e:
            last = e
    raise last


class _PinnedHTTP(http.client.HTTPConnection):
    def __init__(self, host, port, addresses, timeout):
        super().__init__(host, port, timeout=timeout)
        self.addresses = addresses

    def connect(self):
        self.sock = _connect_first(self.addresses, self.port, self.timeout)


class _PinnedHTTPS(http.client.HTTPSConnection):
    """Verifies the certificate against the name it was asked for, while the bytes go to a checked address."""

    def __init__(self, host, port, addresses, timeout):
        # built directly, not by create_default_context: that one opens SSLKEYLOGFILE from the hub's environment
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.load_default_certs()
        super().__init__(host, port, timeout=timeout, context=context)
        self.addresses = addresses

    def connect(self):
        end = time.monotonic() + self.timeout
        raw = _connect_first(self.addresses, self.port, self.timeout)
        # the handshake gets what the connect left, not another one: CPython bounds the whole handshake by this timeout
        raw.settimeout(max(0.01, end - time.monotonic()))
        self.sock = self._context.wrap_socket(raw, server_hostname=self.host)


def _loopback_told(root):
    """Whether the hub's own config.json says that a probe may tell what this machine's local services answer: "probe_loopback":
    true. Its owner knows whether every org's admins may learn that; the hub does not."""
    try:
        with open(os.path.join(root, "config.json"), encoding="utf-8") as f:
            return json.load(f).get("probe_loopback") is True
    except (OSError, ValueError, AttributeError, TypeError):
        return False


def _may_report(addresses, loopback=False):
    """Whether a probe of these may say its status and timing: public addresses only. On a private one they would let a
    member with providers:write map the hub's network, and on loopback the services of the hub's own machine, unless
    `loopback` says its owner allows that (_loopback_told)."""
    for address in addresses:
        ip = _embedded(ipaddress.ip_address(address))
        if _compat(ip):  # T-11364: ::a.b.c.d carries an IPv4 target and is no public host; never told
            return False
        # NAT64 and 6to4 carry an IPv4 target past the gateway: only a public one is told (its loopback is not ours). The
        # target is _carried's, the one unwrap the refusals of _check_base use too (T-12745).
        carried = _carried(ip)
        if carried is not ip:
            allowed = carried.is_global
        else:
            allowed = ip.is_global or (loopback and ip.is_loopback)
        if not allowed:
            return False
    return True


def _cut(sock):
    # the raw socket's shutdown: SSLSocket.shutdown would also drop the TLS state under the thread that is reading
    with contextlib.suppress(OSError):
        socket.socket.shutdown(sock, socket.SHUT_RDWR)


def _get_status(url, headers, addresses, timeout):
    """The status of one GET of url over a connection to one of the checked addresses. Redirects are not followed (a
    redirect would carry the key to another host) and the body is never read (a server may echo the key in it). No
    proxy is used: http.client reads none from the environment, and an env proxy would carry the key in cleartext.
    timeout bounds the whole exchange: a socket timeout is per read, so a server that drips would never meet it."""
    parts = urllib.parse.urlsplit(url)
    https = parts.scheme == "https"
    cls = _PinnedHTTPS if https else _PinnedHTTP
    conn = cls(parts.hostname, parts.port or (443 if https else 80), addresses, timeout)
    end = time.monotonic() + timeout
    watch = None
    try:
        conn.connect()
        watch = threading.Timer(max(0.0, end - time.monotonic()), _cut, (conn.sock,))
        watch.daemon = True
        watch.start()
        conn.request("GET", parts.path, headers=headers)
        return conn.getresponse().status
    finally:
        if watch:
            watch.cancel()
            watch.join()  # a timer already cutting must finish before the socket is closed and its fd reused
        conn.close()


def probe(store, root, org_id, provider_id, actor_id):
    """One GET of the provider's model list with its key. Returns {ok, status, latency_ms, detail}; the detail is
    redacted and no response body is kept. For a private address only ok is told (_may_report)."""
    return _finish_probe(store, actor_id, provider_id, *_ask(store, root, org_id, provider_id))


def _ask(store, root, org_id, provider_id):
    """The probe itself: (ok, status, latency_ms, detail). It takes up to a lookup and PROBE_TIMEOUT, so it runs with no
    lock held: it reads the row and the key, and writes nothing."""
    row = _row(store, org_id, provider_id)
    kind = KINDS[row[3]]
    try:
        key = read_key(store, root, org_id, provider_id)
    except ProviderError as e:
        return False, None, 0.0, e.message
    path = kind.models_path
    base = row[4]
    if base.endswith("/v1") and path.startswith("/v1/"):  # the SDK form of a base ends in /v1: do not double it
        path = path[3:]
    elif base.endswith("/v1") and path.startswith("/api/"):  # Ollama's native tags sit beside, not under, its /v1
        base = base[:-3]
    url = base + path
    try:
        # again at probe time: a name may now resolve elsewhere. The probe dials only the addresses this check passed.
        addresses = _check_base(row[2], base, bool(key), org_id)
    except ProviderError as e:
        return False, None, 0.0, _redact(e.message, key)
    headers = {"Accept": "application/json", "User-Agent": "sampo-factory-probe"}
    if kind.auth_header == "x-api-key":
        headers["x-api-key"] = key
        headers["anthropic-version"] = "2023-06-01"
    elif kind.auth_header and key:  # an optional-key kind sends the header only with a key
        headers["Authorization"] = "Bearer " + key
    t0 = time.monotonic()
    status, detail, ok = None, "", False
    try:
        status = _get_status(url, headers, addresses, PROBE_TIMEOUT)
        ok = 200 <= status < 300
        detail = "" if ok else "HTTP %d" % status
    except (OSError, ValueError, http.client.HTTPException):
        # the reason text can name the host and port: a probe reports only that it failed
        detail = "unreachable"
    latency = round((time.monotonic() - t0) * 1000, 1)
    if not _may_report(addresses, _loopback_told(root)):
        # the caller has its own clock: a refusal must take as long as a silence
        time.sleep(max(0.0, PROBE_TIMEOUT - (time.monotonic() - t0)))
        status, latency, detail = None, None, "private address: only ok is reported"
    return ok, status, latency, _redact(detail, key)


def _finish_probe(store, actor_id, provider_id, ok, status, latency, detail):
    with store.tx() as db:
        if db.execute("UPDATE providers SET last_probe_at = ?, last_probe_ok = ? WHERE id = ?",
                      (_now(), 1 if ok else 0, provider_id)).rowcount != 1:  # deleted while it was asked
            raise ProviderError(404, "not_found", "no such provider")
        store.audit(actor_id, "provider.probe", provider_id, {"ok": bool(ok), "status": status})
    log.info("provider %s probe ok=%s status=%s", provider_id, bool(ok), status)
    return {"ok": bool(ok), "status": status, "latency_ms": latency, "detail": detail}


def delete(store, root, actor_id, org_id, provider_id):
    with store.tx() as db:
        row = _row(store, org_id, provider_id)
        _sweep_orphan_keys(store, root)
        _remove_key(root, row[5])  # on failure the row stays, and a retry can finish the job
        db.execute("DELETE FROM providers WHERE id = ?", (provider_id,))
        store.audit(actor_id, "provider.delete", provider_id, {"org": org_id, "name": row[2], "kind": row[3]})
    return {"deleted": provider_id}


# --- API routes ---

def _need(ctx, scope, org_id):
    if not ctx.actor.can(scope, org_id):
        raise ProviderError(403, "scope_missing", "the token lacks %s" % scope)


def _guard(fn):
    """Turns a ProviderError into its status and code; an OS error becomes a fixed 500 (its text may name paths)."""
    def handler(ctx, params, body):
        try:
            return fn(ctx, params, body)
        except ProviderError as e:
            return e.status, {"error": {"code": e.code, "message": e.message}}
        except (OSError, sqlite3.Error):
            log.exception("provider route failed")
            return 500, {"error": {"code": "internal", "message": "the provider store failed; see the hub log"}}
    return handler


# Each create looks a name up and each probe sends a request, on a thread of the hub, for whoever asks: one org's admins
# get this many of the two together a minute. Counted in this process, like the other in-memory limits.
OUTBOUND_PER_MINUTE = 20
_outbound = security.RateLimiter(OUTBOUND_PER_MINUTE, 60)


def _spend(org):
    if not _outbound.allow(org):
        raise ProviderError(429, "rate_limited", "this org added or probed %d providers in the last minute: wait and try again"
                            % OUTBOUND_PER_MINUTE)


def _in_two(fn):
    """A handler whose slow part holds no lock: fn does that part and returns the rest, which api.py runs inside the
    request's transaction (outside_lock). Called as a plain handler it does both."""
    guarded = _guard(fn)

    def first(ctx, params, body):
        rest = guarded(ctx, params, body)
        return (lambda: _guard(lambda *_: rest())(ctx, params, body)) if callable(rest) else lambda: rest

    def handler(ctx, params, body):
        return first(ctx, params, body)()
    handler.outside_lock = first
    return handler


@_in_two
def _h_create(ctx, params, body):
    org = params["org"]
    _need(ctx, "providers:write", org)
    if not isinstance(body, dict):
        raise ProviderError(400, "bad_request", "body must be a JSON object")
    _spend(org)
    checked = _checked(body.get("kind"), body.get("name"), body.get("key"), body.get("base_url"), org)

    def rest():
        _need(ctx, "providers:write", org)  # again: the token may have ended while the name was looked up
        return 201, _insert(ctx.store, ctx.root, ctx.actor.member_id, org, *checked)
    return rest


@_guard
def _h_list(ctx, params, body):
    org = params["org"]
    _need(ctx, "orgs:read", org)
    rows = list_for_org(ctx.store, org)
    if "providers:write" not in ctx.actor.scopes:  # T-11352: a reader who cannot manage providers does not see the endpoint
        # the token's own scopes, not can(): can() writes a denial row to the audit log for every reader's page load
        for r in rows:
            r["base_url_hidden"] = bool(r.get("base_url"))
            r["base_url"] = None
    return 200, {"providers": rows}


@_in_two
def _h_probe(ctx, params, body):
    org, pid = params["org"], params["id"]
    _need(ctx, "providers:write", org)
    _spend(org)
    answer = _ask(ctx.store, ctx.root, org, pid)

    def rest():
        _need(ctx, "providers:write", org)
        return 200, _finish_probe(ctx.store, ctx.actor.member_id, pid, *answer)
    return rest


@_guard
def _h_delete(ctx, params, body):
    org = params["org"]
    _need(ctx, "providers:write", org)
    return 200, delete(ctx.store, ctx.root, ctx.actor.member_id, org, params["id"])


def routes():
    return [
        ("POST", "/api/v1/orgs/{org}/providers", "providers:write", _h_create),
        ("GET", "/api/v1/orgs/{org}/providers", "orgs:read", _h_list),
        ("POST", "/api/v1/orgs/{org}/providers/{id}/probe", "providers:write", _h_probe),
        ("DELETE", "/api/v1/orgs/{org}/providers/{id}", "providers:write", _h_delete),
    ]
