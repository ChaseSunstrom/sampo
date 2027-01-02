"""Sampo Factory security (T-10509): the exposure gate, the response headers, the per-token rate limit, the factory
tree id that a review record must name. Stdlib only.

Gate: a bind on a non-loopback address needs TLS or a trusted proxy, and a review record (docs/factory-security.md)
whose `Code id:` line equals the current tree id of the serve path: the factory package, the sampo package it imports,
bin/sampo and the web files (SERVE_DIRS, SERVE_FILES; T-12196). Any edit to those changes the tree id, so a record
reviewed for older code refuses until someone reviews the new code and records its id. The serve verb lifts its refusal
through serve_reasons(): a non-loopback bind also needs a trusted_proxy setting, since the hub has no TLS of its own, and a
loopback hub set up for a proxy on the same machine (exposed) is held to the record too.
pin_imports() then holds the running hub to that record: a module it loads later must still be the reviewed file (T-11325).
peer_allowed is the per-client check that runs while serving."""
import fnmatch
import hashlib
import importlib.machinery
import ipaddress
import math
import os
import re
import stat
import sys
import threading
import time
from collections import deque
from datetime import date

from sampo.base.text import ON_WORDS

RECORD = os.path.join("docs", "factory-security.md")
SOURCE = os.path.join("plugin", "lib", "sampo", "factory")
# T-12196: the serve path, hashed with the factory package. A non-loopback serve runs the sampo package the factory imports
# (sampo.cli reaches most of it), the entry script, and the web files the hub serves. Folders are walked whole, so a new
# module is covered without a list to keep in step; ServePathCovered checks the serve's import closure against these.
SERVE_FILES = ("plugin/bin/sampo", "plugin/cards/_lib/panelkit.py")  # the kit: panels.kit runs it by its path (livemap)
SERVE_DIRS = ("plugin/lib/sampo", "plugin/web/factory")  # the factory package is inside plugin/lib/sampo
HUB_DIRS = ("plugin/lib/sampo/factory", "plugin/web/factory")  # T-15897: the hub's own code, which hub_id covers
SERVE_LIB = "plugin/lib/fm*.py"  # fmguard.py and the fm*.py names beside the package: it loads some of them on first use
REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
_CODE_ID = re.compile(r"^Code id:\s*([0-9a-fA-F]{64})\s*$", re.MULTILINE)  # either case: compared lowercase (T-11325)
_HUB_ID = re.compile(r"^Hub code id:\s*([0-9a-fA-F]{64})\s*$", re.MULTILINE)
_IPV4_MAPPED = ipaddress.ip_network("::ffff:0:0/96")

_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Strict-Transport-Security": "max-age=31536000",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}


def _host(bind):
    """The host of a bind string: "host:port", "[v6]:port", "[v6]", "host" or a bare address, or a (host, port) pair."""
    if isinstance(bind, (tuple, list)):
        bind = bind[0] if bind else ""
    bind = str(bind or "").strip()
    if bind.startswith("["):
        return bind[1:bind.find("]")] if "]" in bind else bind[1:]
    if bind.count(":") == 1:
        return bind.split(":", 1)[0]
    return bind


def binds_loopback(bind):
    """True only for localhost or a literal loopback address. Stricter than sampo.models.is_loopback: here an empty host
    (all interfaces), 0.0.0.0, ::, *.localhost and short numeric forms are not loopback."""
    host = _host(bind).lower()
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def covered_path(rel):
    """True for a repo-relative path the tree id covers: a file under a SERVE_DIRS folder (the factory package is one),
    a SERVE_FILES entry (T-12196), or a SERVE_LIB file."""
    rel = str(rel).replace(os.sep, "/")
    folder, _, name = rel.rpartition("/")
    return (rel in SERVE_FILES or any(rel.startswith(d + "/") for d in SERVE_DIRS)
            or f"{folder}/" == SERVE_LIB.rpartition("/")[0] + "/" and fnmatch.fnmatchcase(name, SERVE_LIB.rpartition("/")[2]))


def cache_fault():
    """T-11325: why this process may read bytecode the review never saw, "" when it can't: bin/sampo started it with a
    bytecode cache folder (-X pycache_prefix) that is this user's, private and empty, in a private folder. The folder itself
    is judged, never a mark that says it was made. bin/sampo asks the same before it imports anything."""
    folder = sys.pycache_prefix
    if not folder:
        return "the hub was not started with its own bytecode cache folder: start it with sampo factory serve"
    try:
        for path in (folder, os.path.dirname(folder)):
            st = os.lstat(path)
            if not stat.S_ISDIR(st.st_mode) or stat.S_IMODE(st.st_mode) != 0o700 or st.st_uid != os.getuid():
                return "sys.pycache_prefix (%s) is not a private folder of this user (mode 0700): start it with sampo factory serve" % path
        if os.listdir(folder):
            return "sys.pycache_prefix (%s) is not empty, so bytecode could run in the source's place: start it with sampo factory serve" % folder
    except OSError as e:
        return "sys.pycache_prefix (%s) cannot be read: %s" % (folder, e)
    return ""


def _walk(root, rel_dir):
    """Repo-relative path -> absolute path for every file under rel_dir. Refused: a symlink on the folder's own path,
    a symlink or bytecode anywhere below it, a non-regular file, an empty folder. A __pycache__ folder is left out where
    this process can't read it (cache_fault): every test run makes one, and a hub must start beside it."""
    unread = not cache_fault()
    folder = os.path.join(root, rel_dir.replace("/", os.sep))
    if _through_link(root, rel_dir):  # isdir would follow a link and hash its target
        raise ValueError("the source folder (%s) is a symlink or reached through one, not reviewable" % folder)
    if not os.path.isdir(folder):
        raise FileNotFoundError("source folder not found at %s" % folder)
    found = {}

    def unreadable(err):
        raise err  # a directory the walk cannot list is an error, never a silent skip

    for dirpath, dirnames, filenames in os.walk(folder, onerror=unreadable):
        for name in dirnames + filenames:  # a symlink named __pycache__ is a symlink first
            full = os.path.join(dirpath, name)
            if os.path.islink(full):
                raise ValueError("a symlink in the source (%s) is not reviewable" % full)
        for name in dirnames:
            if name.lower() == "__pycache__" and not unread:  # case-insensitive filesystems (APFS, NTFS) fold __PyCache__ too
                raise ValueError("bytecode cache %s is not reviewable: delete it and set PYTHONDONTWRITEBYTECODE=1, "
                                 "CPython would run it in place of the source" % os.path.join(dirpath, name))
        dirnames[:] = sorted(n for n in dirnames if n.lower() != "__pycache__")
        for name in filenames:
            full = os.path.join(dirpath, name)
            if name.lower().endswith((".pyc", ".pyo")):
                raise ValueError("bytecode %s is not reviewable: delete it and set PYTHONDONTWRITEBYTECODE=1, "
                                 "CPython would run it in place of the source" % full)
            if not os.path.isfile(full):  # a FIFO or socket would block the read below
                raise ValueError("%s is not a regular file, not reviewable" % full)
            found[os.path.relpath(full, root).replace(os.sep, "/")] = full
    if not found:
        raise ValueError("the source folder (%s) holds no files, not reviewable" % folder)
    return found


def _through_link(root, rel):
    """True when the repo-relative path is a symlink or reaches one: its real path leaves the repo's real path."""
    path = os.path.join(root, rel.replace("/", os.sep))
    real = os.path.join(os.path.realpath(root), rel.replace("/", os.sep))
    return os.path.islink(path) or os.path.realpath(path) != real


def _serve_file(root, rel):
    """The absolute path of one SERVE_FILES entry, refused unless it is a regular file reached without a symlink."""
    full = os.path.join(root, rel.replace("/", os.sep))
    if _through_link(root, rel):
        raise ValueError("the serve file %s is a symlink or reached through one, not reviewable" % rel)
    if not os.path.isfile(full):
        raise FileNotFoundError("serve file not found at %s" % full)
    return full


def tree_id(root, pins=None):
    """sha256 over every file the hub serves: the factory package, the serve path (SERVE_DIRS and SERVE_FILES, T-12196),
    sorted by repo-relative path, each path and body length-prefixed so no two file sets can stream alike. Raises
    FileNotFoundError when a folder or serve file is missing, OSError when a file or folder cannot be read, and ValueError
    on a symlink, a non-regular file, an empty folder, or bytecode (a .pyc/.pyo file, and a __pycache__ folder unless this
    process reads none of it, cache_fault): CPython runs a cached .pyc in place of its source, so it is refused, not hashed.
    pins: a dict that gets {the file's real path: sha256 of the bytes this id was made from}."""
    root = str(root)
    found = {}
    for rel_dir in SERVE_DIRS:
        found.update(_walk(root, rel_dir))
    beside = os.path.join(root, *SERVE_LIB.split("/")[:-1])
    named = [n for n in os.listdir(beside) if covered_path(SERVE_LIB.rpartition("/")[0] + "/" + n)]
    for rel in (*SERVE_FILES, *(SERVE_LIB.rpartition("/")[0] + "/" + n for n in named)):
        found[rel] = _serve_file(root, rel)
    return _digest(found, pins)


def hub_id(root):
    """T-15897: the same digest over the hub's own files alone (HUB_DIRS). The suite holds the record's `Hub code id:` line
    to it, so a change to the hub is reviewed when it is made, while a change elsewhere in plugin/lib/sampo is not red on
    every merge. An exposed hub still needs the whole `Code id:` (gate): what it refuses does not change."""
    found = {}
    for rel_dir in HUB_DIRS:
        found.update(_walk(str(root), rel_dir))
    return _digest(found)


def _digest(found, pins=None):
    digest = hashlib.sha256()
    for rel in sorted(found):
        with open(found[rel], "rb") as f:
            body = f.read()
        path = rel.encode("utf-8")
        digest.update(len(path).to_bytes(8, "big") + path + len(body).to_bytes(8, "big") + body)
        if pins is not None:
            pins[os.path.realpath(found[rel])] = hashlib.sha256(body).hexdigest()
    return digest.hexdigest()


class _ReviewedLoader(importlib.machinery.SourceFileLoader):
    """Compiles the very bytes it checked against the pin, and never reads a cached .pyc."""

    def __init__(self, name, path, pin):
        super().__init__(name, path)
        self.pin = pin

    def get_code(self, fullname):
        path = self.get_filename(fullname)
        body = self.get_data(path)
        if hashlib.sha256(body).hexdigest() != self.pin:
            raise ImportError("%s is not a file the security review recorded: it was added or changed after the review, or "
                              "the review does not cover it. Review it, record the code id and start the hub again" % path,
                              name=fullname, path=path)
        return self.source_to_code(body, path)


class _ReviewedImports:
    """The first finder on sys.meta_path of an exposed hub. A module anywhere in the checkout loads only as the review
    recorded it, so a file dropped into plugin/lib or plugin/bin, which stand before the standard library on sys.path, can't
    answer for `secrets` or another name the hub imports on first use. What was imported before, pin_imports judges by its file.
    Outside the pins: modules from outside the checkout (the standard library and site-packages), which belong to whoever
    installed Python; plugin/web is read as data, never imported."""

    def __init__(self, root, pins):
        self.pins = pins
        self.roots = tuple({os.path.join(r, "") for r in (os.path.abspath(str(root)), os.path.realpath(str(root)))})

    def in_checkout(self, path):
        """As written and resolved: a link inside the checkout that points out of it is still a file of the checkout."""
        written = os.path.abspath(path)
        real = (os.path.realpath(written), os.path.join(os.path.realpath(os.path.dirname(written)), os.path.basename(written)))
        return any(p.startswith(self.roots) for p in (written, *real))

    def find_spec(self, name, path=None, target=None):
        spec = importlib.machinery.PathFinder.find_spec(name, path, target)
        if spec is None or not spec.has_location or not spec.origin:
            return None
        if not self.in_checkout(spec.origin):
            return None  # the standard library and what is installed beside it: the usual finders answer
        # a file added since, a bare .pyc or an extension module has no pin or no source to check: "" matches no hash
        source = isinstance(spec.loader, importlib.machinery.SourceFileLoader)
        spec.loader = _ReviewedLoader(name, spec.origin, self.pins.get(os.path.realpath(spec.origin), "") if source else "")
        spec.cached = None
        return spec


def pin_imports(root=REPO_ROOT):
    """T-11325: hold this process to the reviewed tree. The gate reads the files once at start, while the hub imports some
    modules on first use, so a file changed in between would run unreviewed. ValueError when the tree is no longer the
    recorded one (it changed since the gate read it), when this process may have read bytecode instead of source
    (cache_fault), when a module it has already loaded comes from a file of the checkout that is not in the record (a
    plugin/lib/json.py that bin/sampo's first imports took for the standard one), or when something else that could have run
    unrecorded lies in the two folders on sys.path (_unrecorded). Code that ran before this and took its own file away again
    is past any check made here.
    Returns the finder it put on sys.meta_path."""
    if fault := cache_fault():
        raise ValueError(fault)
    pins = {}
    code = tree_id(root, pins)
    if code != _recorded_code_id(root):
        raise ValueError("the served files changed while the hub was starting (code id %s is not the recorded one)" % code)
    finder = _ReviewedImports(root, pins)
    early = sorted({f for f in (getattr(m, "__file__", None) for m in list(sys.modules.values()))
                    if isinstance(f, str) and finder.in_checkout(f) and os.path.realpath(f) not in pins})
    if early:
        raise ValueError("%s was loaded before the review could be checked, and the review does not cover it: remove it, or "
                         "review it and record the code id" % ", ".join(early[:3]))
    if loose := _unrecorded(root, pins):
        raise ValueError("%s could have run before the review was checked, and the review does not cover it: remove it, "
                         "or review it and record the code id" % ", ".join(loose[:3]))
    sys.meta_path.insert(0, finder)
    return finder


def _unrecorded(root, pins):
    """What the imports before pin_imports could have run from plugin/lib and plugin/bin, which stand before the standard
    library on sys.path, without the record holding it: a module or package (a source, a bare .pyc or an extension; it can
    put the standard module back in sys.modules under its name). A __pycache__ is no part of it: cache_fault answers for that."""
    out = []
    for rel in ("plugin/lib", "plugin/bin"):
        folder = os.path.join(str(root), *rel.split("/"))
        for name in sorted(os.listdir(folder)):
            full = os.path.join(folder, name)
            if os.path.isdir(full):
                if name.lower() != "__pycache__" and any(n.partition(".")[0] == "__init__" for n in os.listdir(full)) and not any(
                        pin.startswith(os.path.join(os.path.realpath(full), "")) for pin in pins):
                    out.append(full)
            elif name.endswith(tuple(importlib.machinery.all_suffixes())) and os.path.realpath(full) not in pins:
                out.append(full)
    return out


def _filled(value):
    """Real content: a non-blank string, True or a number other than 0, or a list or dict holding one. [""], [None], 0
    and {} are not (T-11298: a cert and a key of 0 read as tls being on)."""
    if isinstance(value, str):
        return value.strip() != ""
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, (list, tuple)):
        return any(_filled(v) for v in value)
    return value is not None and value != 0  # False is 0 too


def _on(value):
    """A TLS setting that is on: one of the words in ON_WORDS, True, a dict holding a cert and a key, both with real
    content, and no "enabled": false; or a list holding one of these. The number 1 is on too. Anything else, including an unknown word or type,
    is off, and a cert without a key (or the reverse) is off: a bind must not pass on a guess."""
    if isinstance(value, str):
        return value.strip().lower() in ON_WORDS
    if isinstance(value, dict):
        return _on(value.get("enabled", True)) and _filled(value.get("cert")) and _filled(value.get("key"))
    if isinstance(value, (list, tuple)):
        return any(_on(v) for v in value)
    # T-11301: only a bool or an int; bytes, floats, Decimal and Fraction are off even when they compare equal to 1
    return isinstance(value, int) and value == 1


def _proxy_on(value):
    """A trusted proxy setting is on when it names one: an address or network written as text ("10.0.0.1",
    "10.0.0.0/8", "::1"), or a list holding one. Words, booleans and blanks are not addresses, so they are off; so
    is a match-all network or an unspecified address ("0.0.0.0/0", "::"), which would trust every client."""
    if isinstance(value, str):
        try:
            net = ipaddress.ip_network(value.strip(), strict=False)
        except ValueError:
            return False
        if net.prefixlen < (8 if net.version == 4 else 16):  # a broader network trusts most of the internet
            return False
        if net.version == 6:
            if _IPV4_MAPPED.subnet_of(net):  # this network holds every IPv4 client on a dual-stack bind
                return False
            if net.subnet_of(_IPV4_MAPPED) and net.prefixlen - 96 < 8:  # wider than an IPv4 /8, counted in IPv4 bits
                return False
        addr = net.network_address
        if addr.version == 6 and addr.ipv4_mapped is not None:
            addr = addr.ipv4_mapped
        return not addr.is_unspecified
    if isinstance(value, (list, tuple)):
        return any(_proxy_on(v) for v in value)
    return False


def peer_allowed(peer, trusted_proxy):
    """True when a client address may reach the listener: loopback, or inside a trusted_proxy network or address that
    _proxy_on accepts. A match-all or broad setting adds nothing, so it cannot admit the internet."""
    try:
        addr = ipaddress.ip_address(str(peer).split("%", 1)[0])
    except ValueError:
        return False
    if addr.version == 6 and addr.ipv4_mapped is not None:
        addr = addr.ipv4_mapped
    if addr.is_loopback:
        return True
    items = [trusted_proxy] if isinstance(trusted_proxy, str) else trusted_proxy
    if not isinstance(items, (list, tuple)):
        return False
    for item in items:
        if isinstance(item, str) and _proxy_on(item) and addr in ipaddress.ip_network(item.strip(), strict=False):
            return True
    return False


def recorded_hub_id(root):
    """T-15897: the id of the hub's own files that the review record names, or None without a record or that line."""
    return _recorded_code_id(root, _HUB_ID)


def _recorded_code_id(root, line=_CODE_ID):
    """The code id the review record names, or None when there is no record or no Code id line."""
    path = os.path.join(str(root), RECORD)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8-sig") as f:  # a byte-order mark some editors add is not content
        found = line.search(f.read())  # OSError or UnicodeDecodeError: the caller refuses with a reason
    return found.group(1).lower() if found else None


def gate(bind, config, root):
    """Reasons the bind is refused, [] when it passes. A loopback bind always passes."""
    if binds_loopback(bind):
        return []
    config = {} if config is None else config
    if not isinstance(config, dict):  # fail closed: a list or a string cannot say whether tls or a proxy is set
        return ["the factory config is not a mapping (%s), so its tls and trusted_proxy settings cannot be read"
                % type(config).__name__]
    reasons = []
    try:
        if not _on(config.get("tls")) and not _proxy_on(config.get("trusted_proxy")):
            reasons.append("a non-loopback bind (%s) needs tls or a trusted_proxy setting" % (bind,))
    except RecursionError:  # a list that holds itself
        reasons.append("the factory config's tls or trusted_proxy setting is nested too deeply to read")
    return reasons + _record_reasons(root)


def _record_reasons(root):
    """Why the review record does not cover the code this process serves, [] when it does."""
    reasons = []
    if sys.pycache_prefix and (fault := cache_fault()):  # CPython then runs bytecode from outside the hashed tree
        reasons.append(fault)
    try:
        code = tree_id(root)
    except (OSError, ValueError) as e:
        return reasons + ["no reviewable serve path: %s" % e]
    try:
        recorded = _recorded_code_id(root)
    except (OSError, ValueError) as e:
        return reasons + ["the review record at %s cannot be read: %s" % (RECORD, e)]
    if recorded is None:
        if os.path.isfile(os.path.join(str(root), RECORD)):
            reasons.append("the review record at %s has no 'Code id:' line" % RECORD)
        else:
            reasons.append("no review record at %s for code id %s" % (RECORD, code))
    elif recorded != code:
        reasons.append("the review record's code id does not match the current factory tree id %s" % code)
    return reasons


def exposed(bind, config, allow_hosts=()):
    """Whether other machines may reach a hub with this bind and these settings: it listens off loopback, or a proxy on this
    machine is meant to stand in front of it. The hub can't see such a proxy, which connects from 127.0.0.1, so the settings
    that one needs say it: any trusted_proxy, or a Host name (allowed_hosts, --allow-host) that is not this machine's own."""
    if not binds_loopback(bind) or not isinstance(config or {}, dict):
        return True
    named = (config or {}).get("allowed_hosts")
    named = [named] if isinstance(named, str) else named if isinstance(named, (list, tuple)) else []
    return _filled((config or {}).get("trusted_proxy")) or any(
        isinstance(n, str) and n.strip() and not binds_loopback(n) for n in (*named, *(allow_hosts or ())))


_HOST_NAME = re.compile(r"[a-z0-9._-]+")


def host_of(value):
    """The lowercase host name of a Host header or setting ("Name:8080", "[::1]:80", "10.0.0.5", "name."), or None when
    it is not a plausible one (blank, a space, a path or userinfo character, an unclosed bracket, a non-numeric port)."""
    value = str(value or "").strip().lower()
    if value.startswith("["):
        name, bracket, rest = value[1:].partition("]")
        if not bracket or (rest and not re.fullmatch(r":[0-9]+", rest)):
            return None
        try:
            ipaddress.IPv6Address(name)
        except ValueError:
            return None
        return name
    name, colon, port = value.partition(":")
    if colon and not re.fullmatch(r"[0-9]+", port):
        return None
    name = name.rstrip(".")
    return name if _HOST_NAME.fullmatch(name) else None


def _host_reasons(bind, config, allow_hosts):
    """Why the Host names the hub is to answer to can't be used: one that is no host name would be dropped, and a hub off
    loopback that has none checks no Host at all."""
    listed = config.get("allowed_hosts") if isinstance(config, dict) else None
    listed = [] if listed is None else [listed] if isinstance(listed, str) else listed
    if not isinstance(listed, list):
        return ["allowed_hosts in the factory config must be a list of host names"]
    names = listed + list(allow_hosts or [])
    bad = ["%r in allowed_hosts is no host name: write it as hub.example, with no https:// and no path" % (n,)
           for n in names if not isinstance(n, str) or host_of(n) is None]
    if not names and not binds_loopback(bind):
        bad.append('a non-loopback bind (%s) needs allowed_hosts, the names its proxy serves it under: put "allowed_hosts": ["hub.example"] '
                   "in config.json in the data folder, or start it with --allow-host hub.example" % (bind,))
    return bad


def serve_reasons(bind, config, root=REPO_ROOT, allow_hosts=()):
    """Reasons `sampo factory serve` refuses to start so, [] when it may listen (T-12196). A hub only this machine reaches
    passes. One that a proxy on this machine stands before (exposed) needs the review record to match its code. A
    non-loopback bind needs a trusted_proxy setting too, the TLS terminator in front: the hub serves plain HTTP and has no
    TLS of its own, so a tls setting alone does not open it. gate() then checks the record against the tree id of the whole
    serve path. The Host names must be names, for any hub (_host_reasons)."""
    hosts = _host_reasons(bind, config, allow_hosts)
    return hosts + _exposed_reasons(bind, config, root) if exposed(bind, config, allow_hosts) else hosts


def _exposed_reasons(bind, config, root):
    if binds_loopback(bind):
        return _record_reasons(root)
    if isinstance(config, dict) and not _proxy_on(config.get("trusted_proxy")):
        return ["a non-loopback bind (%s) needs a trusted_proxy setting: the hub serves plain HTTP and has no TLS of its "
                "own, so a tls setting alone is refused" % (bind,)]
    return gate(bind, config, root)


def headers():
    """The security headers for every response: a fresh copy, so a caller's edit never reaches the next response."""
    return dict(_HEADERS)


def _hop(text):
    """The address one entry of X-Forwarded-For names, with a port or in brackets too; None when it names none."""
    text = text.strip()
    if text.startswith("["):
        text = text[1:].partition("]")[0]
    elif text.count(":") == 1:
        text = text.partition(":")[0]
    try:
        ip = ipaddress.ip_address(text)
    except ValueError:
        return None
    return getattr(ip, "ipv4_mapped", None) or ip


def client_key(peer, forwarded_for=(), trusted_proxy=None):
    """What a request is counted under: the last address of its X-Forwarded-For (`forwarded_for`: that header's values) that
    is not a trusted proxy's own, else the TCP peer. Each proxy adds the address it was reached from, so that one is its
    word; what stands before it is the client's. An IPv6 client is its /64, since one host can use all of it. For counting
    only, never for what a request may do: behind a proxy that passes the header on as it came, the client chooses it."""
    if peer_allowed(peer, trusted_proxy):
        for text in reversed(",".join(forwarded_for).split(",")):
            ip = _hop(text)
            if ip is None:
                break
            if not peer_allowed(str(ip), trusted_proxy):
                return str(ip) if ip.version == 4 else "%s/64" % ipaddress.IPv6Address(int(ip) >> 64 << 64)
    return str(peer)


class RateLimiter:
    """A sliding window per token: at most `limit` allowed in any `per_seconds` span, each token counted alone.
    It counts tokens, not clients: it does not slow guessing across many tokens (the auth child's job). Idle tokens
    are swept once per window once more than SWEEP_AT are held, so memory follows the tokens active in one window;
    a new token arriving while MAX_TOKENS are held takes the place of the one seen longest ago, so a flood of distinct tokens
    neither grows the map nor shuts a new client out."""

    SWEEP_AT = 10000
    MAX_TOKENS = 100000
    MAX_TOKEN_CHARS = 512  # T-14049: a longer token is no id or address of ours: refused, never kept as a key

    def __init__(self, limit, per_seconds):
        if int(limit) < 1 or not (0 < float(per_seconds) < math.inf):
            raise ValueError("limit must be >= 1 and per_seconds a finite number > 0")
        self.limit = int(limit)
        self.per_seconds = float(per_seconds)
        self._hits = {}
        self._next_sweep = 0.0
        self._lock = threading.Lock()

    def _sweep(self, now):
        if len(self._hits) <= self.SWEEP_AT or now < self._next_sweep:
            return
        for key in [k for k, q in self._hits.items() if not q or now - q[-1] >= self.per_seconds]:
            del self._hits[key]
        self._next_sweep = now + self.per_seconds

    def allow(self, token, now=None):
        now = time.monotonic() if now is None else float(now)
        if len(token) > self.MAX_TOKEN_CHARS:
            return False
        with self._lock:
            self._sweep(now)
            hits = self._hits.pop(token, None)
            if hits is None:
                hits = deque()
                if len(self._hits) >= self.MAX_TOKENS:
                    del self._hits[next(iter(self._hits))]
            self._hits[token] = hits  # last in the map: the one seen longest ago is first
            while hits and now - hits[0] >= self.per_seconds:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            return True

    def give_back(self, token):
        """Take the token's last hit off its count: what it asked for turned out not to be what is limited."""
        with self._lock:
            if self._hits.get(token):
                self._hits[token].pop()


_RESTAMP_ENTRY = re.compile(r"^- (\d{4}-\d\d-\d\d) \((T-\d+)\):.*(?:\n(?!- |#).*)*", re.MULTILINE)


def _code_id_of(text, line=_CODE_ID):
    found = line.search(text or "")
    return found.group(1).lower() if found else None


def _restamps(text):
    """The entries of the record's `## Re-stamps` section, in file order (each a dated, task-named bullet)."""
    # Only the first exact section counts. A later section or fenced example is not a review.
    body, fence = None, None
    for line in (text or "").splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence:
            if marker and marker[1].startswith(fence) and not line[marker.end():].strip():
                fence = None
        elif marker:
            fence = marker[1]
        elif body is None:
            if line.rstrip() == "## Re-stamps":
                body = []
        elif re.match(r"^ {0,3}#{1,2}(?:[ \t]|$)", line):
            break
        else:
            body.append(line)
    return [m.group(0).rstrip() for m in _RESTAMP_ENTRY.finditer("\n".join(body or []))]


def record_edit_reason(old_text, new_text, new_tree, new_hub=None):
    """Why an edit to the review record (docs/factory-security.md) is refused, or None (T-11290, T-12254). The gate
    proves the record was written for this code, not that anyone reviewed it, and a lane that changes the factory
    source can also change the `Code id:` line. This is the pre-merge check on the record, run by
    test_factory_security.RecordEditsAreReviewed against the lane's base: the id may move only
      - to the tree id of the code as the lane leaves it (an id moved beside covered code names nothing), and
      - with a new `## Re-stamps` entry, dated and naming its task, that carries the first 12 characters of the new id,
        so the edit says what was reviewed and by which task.
    T-15897: the `Hub code id:` line follows the same rules, against hub_id (new_hub). Code that merged under an older
    `Code id:` is reviewed later, so a change to the record alone may renew it.
    An edit that leaves both lines alone passes. It checks the record's shape, not who approved it: the
    protected merge still needs the designated reviewer in .github/CODEOWNERS."""
    return (_moved_id_reason("Code id", _CODE_ID, old_text, new_text, new_tree)
            or _moved_id_reason("Hub code id", _HUB_ID, old_text, new_text, new_hub))


def _moved_id_reason(name, line, old_text, new_text, new_tree):
    """record_edit_reason's rules for one of the record's two id lines."""
    old_id, new_id = _code_id_of(old_text, line), _code_id_of(new_text, line)
    if new_id == old_id:
        return None
    if new_id is None:
        return "the `%s:` line was removed from the review record" % name
    if new_id != new_tree:
        return ("the `%s:` line names %s, which is not the tree id of the factory source as this change leaves it "
                "(%s): an id moved beside covered code names nothing" % (name, new_id[:12], (new_tree or "none")[:12]))
    before, after = _restamps(old_text), _restamps(new_text)
    if len(after) <= len(before) or after[: len(before)] != before:
        return "the `%s:` line moved without a new entry under `## Re-stamps` (date, task id, what was reviewed)" % name
    try:
        for entry in after[len(before):]:
            date.fromisoformat(_RESTAMP_ENTRY.match(entry).group(1))
    except ValueError:
        return "each new `## Re-stamps` entry needs a valid calendar date"
    if new_id[:12] not in after[-1]:
        return "the newest `## Re-stamps` entry does not carry the first 12 characters of the new code id (%s)" % new_id[:12]
    return None
