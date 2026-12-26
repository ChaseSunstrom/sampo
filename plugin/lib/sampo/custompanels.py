"""T-5001: custom Board panels, the backend (T-3740's first slice; no UI here). A person defines a panel by a panel-kit kind
(sampo panels kinds), a title, a source and a cadence; this module loads the defs, reads each source on its cadence, has the
kit check what came back and draws it to SVG, dark and light, with the same code `sampo panels render` runs.

Defs live in two files, {"panels": [{name, kind, title, source, cadence, ...}]}:
  PROJECT  <repo>/.sampo/panels.json      travels with the repo, so it is the repo's text, not the person's
  USER     <config>/sampo/panels.json     the person's own ($XDG_CONFIG_HOME, else ~/.config)
A source is exactly one of
  {"file": "data.json"}                   a JSON file: a project def's must lie inside the repo (symlinks resolved)
  {"url": "http://127.0.0.1:PORT/path"}   plain http to 127.0.0.1 only, no redirects, no proxy
  {"cmd": ["prog", "arg"]}                a command printing JSON; a USER def only: a repo's own file never runs a command
                                           (the def is refused and named), and a user's runs at nice 19, in its own process
                                           group, stopped at its timeout (10 s; 1 to 60) or at 1 MB of output
Each reply is JSON of at most 1 MB, kept for the def's cadence (5 s to a day, default 60 s) so the Board asking more often
costs nothing; a failure is kept the same time so a dead source isn't asked again at once. sampo board panel add|list|rm|
preview is the person's verb; preview NAME --sample draws the kind's sample data without reading the source."""
import html
import http.client
import json
import os
import re
import shlex
import shutil
import signal
import socket
import stat as _stat
import subprocess
import tempfile
import threading
import time
import urllib.parse

from sampo import core as c
from sampo import killsafe  # imported before the Popen below: it records the child's pid (T-5900)
from sampo import panels

MAX_BYTES = 1_000_000  # a reply, a file or a command's output; past it the source is an error, never a truncated read
DEFAULT_CADENCE, CADENCE = 60, (5, 86400)
DEFAULT_TIMEOUT, TIMEOUT = 10, (1, 60)
URL_TIMEOUT = 5  # T-14124: a url panel's default read limit in seconds, shorter than a command's DEFAULT_TIMEOUT
CACHE_MAX = 64
MAX_PANELS = 64  # defs read from one file
NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}\Z")
FIELDS = ("name", "kind", "title", "stat", "foot", "n", "accent", "w", "h", "source", "cadence", "timeout")
SHAPE = ("kind", "title", "stat", "foot", "n", "accent", "w", "h")  # the fields the kit's own panel schema checks
_flight = {}  # key -> Event, set when the read in flight ends
_lock, _cache = threading.Lock(), {}  # key -> (time, result)


# ---------------------------------------------------------------- where defs live

def config_dir():
    return os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config"), "sampo")


def user_file():
    return os.path.join(config_dir(), "panels.json")


def project_file(root):
    return os.path.join(root, ".sampo", "panels.json")


def _file(root, scope):
    return user_file() if scope == "user" else project_file(root)


# ---------------------------------------------------------------- defs

def check_url(url):
    """'' when url is plain http to 127.0.0.1 (a port and a path allowed, no credentials), else what is wrong."""
    why = "a url source must be plain http to 127.0.0.1 (http://127.0.0.1:PORT/path), not " + repr(_line(url, 60))
    if not isinstance(url, str) or not url or len(url) > 500 or re.search(r"[\x00-\x20\x7f-\x9f\\]", url):
        return why
    try:
        u = urllib.parse.urlsplit(url)
        u.port  # noqa: B018  (a bad port raises here)
    except ValueError:
        return why
    return "" if u.scheme == "http" and u.hostname == "127.0.0.1" and not u.username and not u.password else why


def _source(src, label, errs):
    """The source, checked: errs gets what is wrong."""
    if not isinstance(src, dict) or len(src) != 1 or next(iter(src)) not in ("file", "url", "cmd"):
        errs.append(f'{label}.source must be exactly one of {{"file": PATH}}, {{"url": "http://127.0.0.1:PORT/…"}}, {{"cmd": [ARGV]}}')
        return
    kind, v = next(iter(src.items()))
    if kind == "file" and not (isinstance(v, str) and 0 < len(v) <= 500 and not re.search(r"[\x00-\x1f\x7f-\x9f]", v)):
        errs.append(f"{label}.source.file must be a path of 1 to 500 characters, none a control character")
    elif kind == "url" and check_url(v):
        errs.append(f"{label}.source.url: " + check_url(v))
    elif kind == "cmd":
        ok = (isinstance(v, str) and 0 < len(v) <= 2000) or (isinstance(v, list) and 0 < len(v) <= 32 and all(
            isinstance(x, str) and 0 < len(x) <= 500 and "\x00" not in x for x in v))
        if not ok:
            errs.append(f"{label}.source.cmd must be a command line or a list of 1 to 32 words")


def check_def(d, scope, where="panel"):
    """(def, problems, why-refused): def is the checked copy (scope and defaults added) or None. A command in a project
    def is the one refusal: it is named in why-refused, not listed as a problem."""
    k = panels.kit()
    name = d.get("name") if isinstance(d, dict) else None
    label = name if isinstance(name, str) and NAME.match(name) else where
    if not isinstance(d, dict):
        return None, [f"{where} must be an object, not {type(d).__name__}"], None
    src = d.get("source")
    if scope == "project" and isinstance(src, dict) and "cmd" in src:  # named first: whatever else is wrong with it, it never runs
        return None, [], (f"panel {label!r} in the repo's {os.path.join('.sampo', 'panels.json')} has a command source: a repo's "
                          f"own file never runs a command; put it in {user_file()} (sampo board panel add --user)")
    errs = []
    if label == where:
        errs.append(f"{where}.name {_line(name, 30)!r} must be 1 to 32 characters of a-z, 0-9, - and _, starting with a letter or digit")
    errs += [f"{label}.{f} isn't a panel field ({', '.join(FIELDS)})" for f in d if f not in FIELDS]
    kind = d.get("kind")
    if isinstance(kind, str) and kind not in k.KINDS:
        errs.append(k.check_data(kind, {})[0].replace(f"kind {kind!r}", f"{label}.kind {kind!r}", 1))
    elif not isinstance(kind, str):
        errs.append(f"{label}.kind " + ("is required" if kind is None else "must be a string") + f": one of {list(k.KINDS)}")
    shape = {f: d[f] for f in SHAPE if f in d}  # the kit's own panel schema checks the rest, a good kind standing in for a bad one
    if not isinstance(kind, str) or kind not in k.KINDS:
        shape["kind"] = next(iter(k.KINDS))
    k.validate(dict(shape, data={}), k.PANEL, label, errs)
    for f, (lo, hi) in (("cadence", CADENCE), ("timeout", TIMEOUT)):
        if f in d:
            k.validate(d[f], k.NUM(lo, hi), f"{label}.{f}", errs)
    _source(src, label, errs)
    if errs:
        return None, errs, None
    out = {f: d[f] for f in FIELDS if f in d}
    out.update(scope=scope, cadence=d.get("cadence", DEFAULT_CADENCE))
    if "cmd" in d["source"]:
        out["timeout"] = d.get("timeout", DEFAULT_TIMEOUT)
    return out, [], None


def _read_defs(path):
    """([raw defs], problem or None): the file's list, nothing when it is absent."""
    try:
        # as _file_data opens: a FIFO or a tty would block a plain open or read, so it is opened without blocking and must be a file
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOCTTY", 0))
        with os.fdopen(fd, "rb") as f:
            if not _stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                return [], f"can't read {path}: not a regular file"
            raw = f.read(MAX_BYTES + 1)
    except FileNotFoundError:
        return [], None
    except OSError as e:
        return [], f"can't read {path}: {e.strerror or e}"
    try:
        if len(raw) > MAX_BYTES:
            raise ValueError(f"over {MAX_BYTES} bytes")
        got = json.loads(raw.decode("utf-8"))
        if not (isinstance(got, dict) and isinstance(got.get("panels"), list)):
            raise ValueError('want {"panels": [...]}')
    except (ValueError, RecursionError) as e:
        return [], f"can't read {path}: {e}"
    return got["panels"], None


def load_defs(root):
    """{panels, refused, problems}: the project's and the user's defs, checked. refused are project defs with a command
    ({name, scope, why, def}); problems are strings naming the panel and field. A name both files define stays the
    user's. Nothing here reads a source."""
    out = {"panels": [], "refused": [], "problems": []}
    seen = {}
    for scope in ("user", "project"):  # the user's first: it wins a shared name
        raw, bad = _read_defs(_file(root, scope))
        if bad:
            out["problems"].append(bad)
        if len(raw) > MAX_PANELS:
            out["problems"].append(f"{_file(root, scope)}: {len(raw)} panels; only the first {MAX_PANELS} are read")
            raw = raw[:MAX_PANELS]
        for i, r in enumerate(raw):
            d, errs, why = check_def(r, scope, f"panels[{i}]")
            out["problems"] += [f"{scope}: {e}" for e in errs]
            name = r.get("name") if isinstance(r, dict) else None
            if why:
                out["refused"].append({"name": name, "scope": scope, "why": why, "def": dict(r, scope=scope)})
            if not d:
                continue
            if name in seen:
                out["problems"].append(f"{name}: the {scope} file defines it too; the {seen[name]} one is drawn")
                continue
            seen[name] = scope
            out["panels"].append(d)
    out["panels"].sort(key=lambda p: p["scope"] != "project")  # the repo's first, as listed
    return out


def _local_text(v):
    """T-8434: the first string in a def (nested too) that c.redact_local would rewrite (a home path, a private address,
    a private term), else ''. Keys are never looked at: only values can name this machine.
    Strict reader of the private-term list (test_private_terms STRICT): add() of a project def calls it, so an unreadable
    list refuses the write instead of letting a private term into the repo's panels file."""
    if isinstance(v, str):
        return v if c.redact_local(v) != v else ""
    for x in (v.values() if isinstance(v, dict) else v if isinstance(v, list) else ()):
        hit = _local_text(x)
        if hit:
            return hit
    return ""


def _edit(root, user, fn):
    """Read-modify-write one defs file under a lock: fn(list of raw defs) returns the new list."""
    path = _file(root, "user" if user else "project")
    locks = os.path.join(c.state_dir(), "locks")  # beside Sampo's own state, never as litter in the repo or the config
    try:
        os.makedirs(locks, exist_ok=True)
        held = c.lock_hold(os.path.join(locks, "custompanels-" + re.sub(r"\W", "_", path)[-80:]))
    except OSError:
        held = None
    if held is None:  # T-8741: an unlocked edit can overwrite another writer's complete panel list
        raise ValueError("cannot lock panel definitions. Check the Sampo state directory and retry")
    with held:
        raw, bad = _read_defs(path)
        if bad:
            raise ValueError(bad + " (fix or move it first)")
        c.write_atomic(path, json.dumps({"panels": fn(raw)}, indent=2, ensure_ascii=False) + "\n")  # as typed: a value is never rewritten here
    return path


def add(root, d, user=False, replace=False):
    """Put the def into the project's file (the user's with user=True); ValueError says why not: a bad def, a command in
    the project's, a name already taken. The defs already there are kept as they are, even one that doesn't load."""
    # Refuse before validation can echo a bad field. The matched value and
    # even the panel's name can themselves be private.
    if c.sensitive_output(d):
        raise ValueError("panel contains sensitive text: remove credentials and email addresses")
    if not user and _local_text(d):
        raise ValueError("panel names this machine and would be committed to the repo's file: "
                         "use --user for it, or give a path that is not local")
    clean, errs, why = check_def(d, "user" if user else "project")
    if why or errs:
        raise ValueError(why or "; ".join(errs))
    keep = {f: d[f] for f in FIELDS if f in d}

    def put(raw):
        names = [r.get("name") if isinstance(r, dict) else None for r in raw]
        if clean["name"] in names:
            if not replace:
                raise ValueError(f"panel {clean['name']!r} is already defined in {_file(root, 'user' if user else 'project')}: --replace")
            raw = [keep if n == clean["name"] else r for r, n in zip(raw, names)]
            return raw
        return raw + [keep]
    return _edit(root, user, put)


def remove(root, name, user=False):
    def drop(raw):
        left = [r for r in raw if not (isinstance(r, dict) and r.get("name") == name)]
        if len(left) == len(raw):
            raise ValueError(f"no panel {name!r} in {_file(root, 'user' if user else 'project')}")
        return left
    return _edit(root, user, drop)


# ---------------------------------------------------------------- sources

def command_argv(cmd):
    """The argv for a command source: nice -n 19, then the words (a string is split as a shell would, never run by one)."""
    words = shlex.split(cmd) if isinstance(cmd, str) else list(cmd)
    nice = shutil.which("nice")
    if not nice:
        raise ValueError("nice isn't installed, so the command isn't run")
    return [nice, "-n", "19", *words]


def _line(s, n=400):
    """One printable line: every control character (an escape, a newline) becomes a space."""
    return c.cmd_for_log(s, n).strip()


def _json(raw, what):
    if len(raw) > MAX_BYTES:
        raise ValueError(f"{what} is over {MAX_BYTES} bytes")
    try:
        return json.loads(raw.decode("utf-8"))
    except (ValueError, RecursionError) as e:
        bad = f"{what} is not JSON: {_line(str(e), 80)}"
    raise ValueError(bad)  # after the block: no chain to the decoder's error


def _open_no_links(p):
    """T-8740: open the resolved path p with O_NOFOLLOW on every component, walked from the root by dir_fd, so a link
    swapped into the path after realpath is refused, not followed (O_NOFOLLOW on the last component alone was not enough)."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    # T-8740: a folder on the way needs search permission, not read: O_PATH opens it that way where the system has it
    dir_flags = os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_PATH", os.O_RDONLY)
    dfd = os.open(os.sep, os.O_RDONLY)
    try:
        parts = [x for x in p.split(os.sep) if x]
        if not parts:
            raise ValueError(f"the path {p!r} names no file")
        for name in parts[:-1]:
            nfd = os.open(name, dir_flags, dir_fd=dfd)
            os.close(dfd)
            dfd = nfd
        return os.open(parts[-1], flags | os.O_NONBLOCK | getattr(os, "O_NOCTTY", 0), dir_fd=dfd)
    finally:
        os.close(dfd)


def _file_data(root, d):
    f = d["source"]["file"]
    if d["scope"] == "project":
        base = os.path.realpath(root)
        p = os.path.realpath(os.path.join(base, f))
        if os.path.commonpath([base, p]) != base:
            raise ValueError(f"the file {f!r} is outside the project")
    else:
        p = os.path.realpath(os.path.join(config_dir(), os.path.expanduser(f)))
    fd, bad = None, None
    try:
        # a FIFO would block a plain open; p is resolved, so a link swapped in after the check is refused, not followed
        fd = _open_no_links(p)
    except OSError as e:
        bad = f"can't read {f!r}: {e.strerror}"
    if bad is not None:
        raise ValueError(bad)  # after the block: no chain to the OSError, which names the path
    with os.fdopen(fd, "rb") as h:
        if not _stat.S_ISREG(os.fstat(h.fileno()).st_mode):
            raise ValueError(f"{f!r} is not a regular file")
        return _json(h.read(MAX_BYTES + 1), f"the file {f!r}")


def _url_data(d):
    """One GET over http.client (no proxy, no redirect: a 3xx is an error). The timeout is the whole read's: a timer shuts
    the socket at the deadline, so a server trickling a byte at a time in the headers or the body (a socket timeout alone
    restarts at every byte) can't hold the reader past it. The limit is the def's timeout, else URL_TIMEOUT (5 s)."""
    url = d["source"]["url"]
    if check_url(url):  # again here: a def built by hand skips load_defs
        raise ValueError(check_url(url))
    u = urllib.parse.urlsplit(url)
    limit = float(d.get("timeout", URL_TIMEOUT))
    conn = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=limit)
    late, raw = threading.Event(), b""

    def cut():
        late.set()
        try:
            conn.sock.shutdown(socket.SHUT_RDWR)  # wakes a read blocked on it, which then sees the end
        except (OSError, AttributeError):  # no socket yet (connect has its own timeout) or already closed
            pass
    timer = threading.Timer(limit, cut)
    timer.daemon = True
    timer.start()
    bad = None
    try:
        conn.request("GET", (u.path or "/") + (f"?{u.query}" if u.query else ""), headers={"Accept": "application/json"})
        r = conn.getresponse()
        if r.status >= 300:
            raise ValueError(f"{url} answered {r.status}" + (" (a redirect isn't followed)" if r.status < 400 else ""))
        while len(raw) <= MAX_BYTES and not late.is_set():
            chunk = r.read1(min(65536, MAX_BYTES + 1 - len(raw)))  # what has arrived, not a wait for 64 KB
            if not chunk:
                break
            raw += chunk
    except (OSError, ValueError, http.client.HTTPException) as e:  # a bad status line, a cut reply
        if not late.is_set():
            bad = e.args[0] if isinstance(e, ValueError) else f"{url} didn't answer: {_line(str(getattr(e, 'reason', e)), 80)}"
    finally:
        timer.cancel()
        conn.close()
    if bad is not None:
        raise ValueError(bad)  # after the block: no chain to the socket's or the reply's error
    if late.is_set():
        raise ValueError(f"{url} timed out after {limit:g} s")
    return _json(raw, "the reply")


def _cmd_data(d):
    if d.get("scope") != "user":
        raise PermissionError(f"refused: panel {d.get('name')!r} is a repo's command; only the user's own panels.json runs one")
    argv = command_argv(d["source"]["cmd"])
    limit = float(d.get("timeout", DEFAULT_TIMEOUT))
    cwd = config_dir() if os.path.isdir(config_dir()) else os.path.expanduser("~")
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        bad = None
        try:
            p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err, cwd=cwd, start_new_session=True)
        except OSError as e:
            bad = f"can't run {argv[3] if len(argv) > 3 else '?'}: {e.strerror}"
        if bad is not None:
            raise ValueError(bad)  # after the block: no chain to the OSError's errno
        end, why = time.monotonic() + limit, ""
        try:
            while True:
                try:
                    p.wait(0.05)
                    break
                except subprocess.TimeoutExpired:
                    pass
                if os.fstat(out.fileno()).st_size > MAX_BYTES:
                    why = f"printed over {MAX_BYTES} bytes"
                elif os.fstat(err.fileno()).st_size > MAX_BYTES:  # a flood of errors fills the disk as much as one of output
                    why = f"printed over {MAX_BYTES} bytes of errors"
                elif time.monotonic() >= end:
                    why = f"timed out after {limit:g} s"
                if why:
                    break
        finally:
            try:  # the command and whatever it started, on every path: a background child outlives a normal exit too
                killsafe.killpg(p.pid, signal.SIGKILL)  # the group this Popen leads (start_new_session), never a stub's pid
            except OSError:  # the group is already gone
                pass
            p.wait()
        if why:
            raise ValueError(f"the command {why}")
        err.seek(0)
        if p.returncode:
            raise ValueError(f"the command exited {p.returncode}: {_line(err.read(400).decode('utf-8', 'replace'), 120)}")
        out.seek(0)
        return _json(out.read(MAX_BYTES + 1), "the command's output")


def _read(root, d):
    try:
        src = d["source"]
        data = _file_data(root, d) if "file" in src else _url_data(d) if "url" in src else _cmd_data(d)
    except PermissionError as e:
        return {"ok": False, "data": None, "error": str(e)}
    except ValueError as e:
        return {"ok": False, "data": None, "error": str(e)}
    except OSError as e:  # a temp file that can't be made or read, a full disk: this panel's error, not the Board's
        return {"ok": False, "data": None, "error": _line(e.strerror or str(e), 120)}
    return {"ok": True, "data": data, "error": ""}


def fetch(root, d, now=None, force=False):
    """{ok, data, error, at, cached}: the def's source read, or the reply kept from less than its cadence ago (a failure is
    kept as well). The data is JSON as the source gave it: the kit checks it in draw."""
    now = time.time() if now is None else now
    cadence = d.get("cadence", DEFAULT_CADENCE)
    key = (os.path.realpath(root) if d.get("scope") == "project" else "", d.get("scope"), d.get("name"),
           json.dumps(d.get("source"), sort_keys=True), d.get("timeout"))
    wait = float(d.get("timeout") or DEFAULT_TIMEOUT) + 5
    waited = False
    while True:
        with _lock:
            hit = _cache.get(key)
            if hit and (waited or (not force and 0 <= now - hit[0] < cadence)):
                return dict(hit[1], cached=True)
            ev = _flight.get(key)
            if ev is None or waited:  # first on this source (or the one we waited for left nothing): it reads
                _flight[key] = ev = threading.Event()
                break
        ev.wait(wait)  # another caller is reading this source: reuse its reply
        waited = True
    try:
        res = dict(_read(root, d), at=now, cached=False)
        with _lock:
            _cache[key] = (now, res)
            while len(_cache) > CACHE_MAX:
                del _cache[min(_cache, key=lambda k: _cache[k][0])]
    finally:
        with _lock:
            if _flight.get(key) is ev:
                del _flight[key]
        ev.set()
    return res


# ---------------------------------------------------------------- drawing

def _preview_values(value, terms, schema):
    """Screen complete labels before clipping, retaining the validated controls the kit uses for drawing."""
    if isinstance(value, str):
        # A network host's kind selects its glyph. Any echo in the finished SVG is still screened at write time.
        if "enum" in schema:
            return value
        return c.redact_local(c.redact(value), terms)
    if isinstance(value, dict):
        props = schema.get("properties", {})
        return {k: _preview_values(v, terms, props.get(k, {})) for k, v in value.items()}
    if isinstance(value, list):
        return [_preview_values(v, terms, schema.get("items", {})) for v in value]
    return value


def draw(root, d, data=None, style=None, sample=False, now=None, *, terms=None):
    """{name, ok, svg: {dark, light} | None, errors, sample, cached, at}: the def drawn from data, else from its source. The
    kit checks the data first, then the drawing; nothing is returned drawn when either fails."""
    k = panels.kit()
    res = {"name": d.get("name"), "ok": False, "svg": None, "errors": [], "sample": sample, "cached": False, "at": now}
    if data is None:
        got = fetch(root, d, now=now)
        res.update(cached=got["cached"], at=got["at"])
        if not got["ok"]:
            res["errors"] = [got["error"]]
            return res
        data = got["data"]
    style = style or "board"
    if style not in k.STYLES_NAMES:
        res["errors"] = [f"style {style!r} isn't one of {list(k.STYLES_NAMES)}"]
        return res
    if d.get("kind") not in k.KINDS:
        res["errors"] = k.check_data(str(d.get("kind")), data)
        return res
    errs = k.check_data(d["kind"], data)
    if errs:
        if terms is not None:
            # The kit's diagnostics can quote a clipped JSON value. Check the original strings before echoing it.
            from sampo import readme
            try:
                raw = readme.drawing_text(data)
                if c.redact_local(c.redact(raw), terms) != raw:
                    errs = ["invalid panel data (private details withheld)"]
            except (TypeError, ValueError, RecursionError):
                errs = ["invalid panel data"]
        res["errors"] = errs[:6] + ([f"and {len(errs) - 6} more"] if len(errs) > 6 else [])
        return res
    p = {f: d[f] for f in SHAPE if f in d}
    p["data"] = data
    if terms is not None:
        props = dict(k.PANEL["properties"], data=k.KINDS[d["kind"]]["schema"])
        p = _preview_values(p, terms, {"properties": props})
    try:
        th, _ = panels.themes(root, style)
        svg = {s: k.panel_svg(p, th[s], 1, f"cp-{d['name']}-{s}-") for s in ("dark", "light")}
    except Exception as e:  # a kind's drawing meeting data the schema allows but it can't lay out
        res["errors"] = [f"drawing failed: {type(e).__name__}: {_line(str(e), 100)}"]
        return res
    bad = [f"{s}: {b}" for s, t in svg.items() for b in k.check_svg(t)]
    bad += panels._check([(f"{d['name']}-{s}.svg", t) for s, t in svg.items()])
    if bad:
        res["errors"] = bad[:6]
        return res
    res.update(ok=True, svg=svg)
    return res


def preview(root, d, style=None, *, terms=None):
    """draw with the kind's own sample data: the source is never read, so a def can be seen before its source exists."""
    k = panels.kit()
    if d.get("kind") not in k.KINDS:
        return draw(root, d, data={}, style=style, sample=True, terms=terms)
    d = dict(d, foot=f"sample data: {d.get('name')}"[:70])
    return draw(root, d, data=json.loads(json.dumps(k.KINDS[d["kind"]]["sample"])), style=style, sample=True, terms=terms)


# ---------------------------------------------------------------- sampo board panel

def _def_from(args):
    d = {"name": args.name, "kind": args.kind, "title": args.title}
    for f in ("stat", "foot"):
        if getattr(args, f, None):
            d[f] = getattr(args, f)
    given = [f for f in ("file", "url", "cmd") if getattr(args, f, None)]
    if len(given) != 1:
        raise ValueError("one source: --file PATH, --url http://127.0.0.1:PORT/path or --cmd COMMAND (--user)")
    d["source"] = {"cmd": shlex.split(args.cmd)} if given[0] == "cmd" else {given[0]: getattr(args, given[0])}
    if args.cadence is not None:
        d["cadence"] = args.cadence
    if args.timeout is not None:
        d["timeout"] = args.timeout
    return d


_SVG_TAG = re.compile(r"""(<(?:[^<>"']|"[^"]*"|'[^']*')*>)""")
_SVG_VALUE = re.compile(r"""("[^"]*"|'[^']*')""")


def _redact_svg(svg, terms):
    """T-9983 review: a preview SVG bound for a file, redacted where its text is: between tags and inside quoted
    attribute values. Each piece is unescaped first, so a term holding & ' " < > still matches, and escaped again, so
    the <private> mark stays text; tag and attribute names are never touched, so a term such as fill cannot break the
    markup. A piece with nothing to redact keeps its exact bytes."""
    out = []
    for i, part in enumerate(_SVG_TAG.split(svg)):
        in_tag = i % 2 == 1
        # inside a tag the split leaves names at even places and quoted values at odd ones; outside, it is all text
        parts = _SVG_VALUE.split(part) if in_tag else [part]
        for j, piece in enumerate(parts):
            if in_tag and j % 2 == 0:
                out.append(piece)
                continue
            if in_tag and re.search(r"\sxmlns(?::[\w.-]+)?\s*=\s*$", parts[j - 1]):
                out.append(piece)
                continue
            quote = piece[0] if in_tag else ""
            plain = html.unescape(piece[1:-1] if in_tag else piece)
            if in_tag and plain == "img" and re.search(r"\srole\s*=\s*$", parts[j - 1]):
                out.append(piece)  # the SVG's fixed accessibility role, required by check_svg
                continue
            clean = c.redact_local(plain, terms)
            out.append(piece if clean == plain else quote + html.escape(clean, quote=in_tag) + quote)
    return "".join(out)


def cmd_board(args):
    from sampo import cli, readme
    root = os.path.abspath(args.root) if args.root else readme.repo_root()
    act, name = args.action, args.name
    if act in ("rm", "preview") and not name:
        raise cli.UsageError(f"sampo board panel {act} NAME")
    bad = None
    try:
        if act == "add":
            if not (name and args.kind and args.title):
                raise cli.UsageError("sampo board panel add NAME --kind KIND --title TEXT (--file PATH | --url URL | --cmd COMMAND "
                                     "--user) [--cadence S] [--timeout S] [--user] [--replace]; sampo panels kinds lists the kinds")
            path = add(root, _def_from(args), user=args.user, replace=args.replace)
            cli.out(args, {"added": name, "file": path}, f"sampo board panel: {name} is in {path}")
            return None
        if act == "rm":
            path = remove(root, name, user=args.user)
            cli.out(args, {"removed": name, "file": path}, f"sampo board panel: {name} is out of {path}")
            return None
    except ValueError as e:
        bad = f"sampo board panel {act}: {e}"
    if bad is not None:
        raise cli.UsageError(bad)  # after the block: no chain to the ValueError
    got = load_defs(root)
    if act == "list":
        w = max([len(p["name"]) for p in got["panels"]] + [4])
        lines = [f"{p['name']:<{w}}  {p['scope']:<7} {p['kind']:<10} every {p['cadence']:g}s  {_where(p['source'])}" for p in got["panels"]]
        lines += [f"✗ {_line(r['why'])}" for r in got["refused"]] + [f"✗ {_line(x)}" for x in got["problems"]]
        cli.out(args, got, "\n".join(lines) or "no custom panels (sampo board panel add NAME …)")
        return None
    by = {p["name"]: p for p in got["panels"]}
    d = by.get(name)
    if not d:
        r = next((x for x in got["refused"] if x["name"] == name), None)
        if r and args.sample:
            raw = {f: v for f, v in r["def"].items() if f != "scope"}
            if isinstance(raw.get("source"), dict) and "cmd" in raw["source"]:
                raw["source"] = {"file": "sample.json"}  # never read: a sample draws from the kind's own data
            d, errs, _ = check_def(raw, "user")
            if not d:
                raise cli.UsageError("sampo board panel preview: " + "; ".join(_line(e) for e in errs))
        elif r:
            raise cli.UsageError(f"sampo board panel preview: {_line(r['why'])} (--sample draws it without reading the source)")
        else:
            raise cli.UsageError(f"sampo board panel preview: no panel {name!r}; "
                                 + (f"defined: {', '.join(by)}" if by else "none are defined (sampo board panel add)"))
    terms = None
    if args.out:
        # T-8434: the preview goes where the user says, possibly a repo. The list is read once, before any write, so an
        # unreadable list refuses with the usage line and writes no file (raised after the block). Each SVG is redacted
        # at its write by _redact_svg (text and attribute values, through c.redact_local, so the markup stays valid);
        # --json names the files and leaves out the unredacted drawing.
        try:
            terms = c.private_terms()
        except c.PrivateTermsUnreadable:
            bad = f"sampo board panel preview: {c.PRIVATE_UNREADABLE}"
        if bad is not None:
            raise cli.UsageError(bad)
    res = (preview if args.sample else draw)(root, d, style=args.style, terms=terms)
    note = " (sample data)" if res["sample"] else ""
    if not res["ok"]:
        cli.out(args, res, f"sampo board panel preview: {name} not drawn:\n" + "\n".join(f"  ✗ {_line(e)}" for e in res["errors"]))
        raise SystemExit(1)
    if args.out:
        files = []
        for s, text in res["svg"].items():
            p = os.path.abspath(os.path.join(args.out, f"{name}-{s}.svg"))
            c.write_atomic(p, _redact_svg(text, terms))
            files.append(p)
        shown = {k: v for k, v in res.items() if k != "svg"}
        cli.out(args, dict(shown, files=files), f"sampo board panel preview: {name}{note}:\n" + "\n".join(f"  {f}" for f in files))
    else:
        # a title or field name can carry a C1 control (U+0080 to U+009F): a live escape on some terminals, so it prints escaped
        svg = re.sub(r"[\x7f-\x9f]", lambda m: f"\\u{ord(m.group()):04x}", res["svg"][args.scheme or "dark"].rstrip("\n"))
        cli.out(args, res, svg)
    return None


def _where(src):
    k, v = next(iter(src.items()))
    return _line(f"{k}: {v if isinstance(v, str) else ' '.join(v)}", 80)
