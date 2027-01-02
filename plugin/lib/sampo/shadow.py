"""T-3117/T-4168: the local shadow build. When a Claude lane returns for an S task, a local model builds the same brief once in
a throwaway clone, niced: never merged, never waited on. The shadow is graded by the lane's own named tests and logged
as one local_build_parity event (the model as family and size only). The lane's verdict never depends on it: models advise,
proof decides. A keyed LAN server is reached through the watcher's loopback relay (T-10937): the key is added on the
relay's upstream leg only and never enters the build child's env or home."""
import collections
import contextlib
import datetime
import fcntl
import glob
import json
import math
import os
import re
import shlex
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from sampo import core as c
from sampo import killsafe

SPRT_P0, SPRT_P1 = 0.6, 0.9  # T-8991: agreement rates the sequential test tells apart: 'no match' against 'a match'
SPRT_ALPHA = SPRT_BETA = 0.1  # its two error risks: a false match, a missed match
MATCH_MIN = 5  # local_build_parity rows a class needs before a local model is said to match Claude on it
MATCH_RATE = 0.8  # the share of those rows where the local tests verdict agrees with Claude's
PROBE_S = 2.0  # seconds a local endpoint gets to answer GET /models before the server counts as busy
DEADLINE_S = 1800  # the brief's ceiling on one shadow build: timeout ends the child past it
DUTY_WINDOW_S = 600  # T-8197: the loopback duty window: a loopback shadow may hold the box for DUTY_SHARE of any such window
DUTY_SHARE = 0.5  # the share of DUTY_WINDOW_S a loopback shadow may run in; a start gets only the time left under it
GRADE_S = 900  # ponytail: the named tests' ceiling on the shadow's tree; a timeout grades the build as failed
# an open duty record older than this has no live watcher left (a crash): it is dropped. The watcher holds the record through
# the child and both grades (T-8500 review), so the bound covers the build's ceiling plus two grades and a margin.
DUTY_STALE_S = DEADLINE_S + 2 * GRADE_S + 60
RELAY_TIMEOUT_S = 120  # T-10937: the relay's timeout on its upstream leg, per socket operation as models' calls are
TAIL_BYTES = 1 << 20  # the child's output tail read for its last tokens event
LOCAL_MODEL = "local"  # the profile the shadow runs on: a local server only, never a keyed cloud model
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """T-8500: a 3xx is the probe's answer, never followed: the bearer key goes to the URL the user set and no other."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # urllib raises HTTPError for the 3xx: probe_state reads that as busy


_OPEN = urllib.request.build_opener(_NoRedirect, urllib.request.ProxyHandler({}))  # a local URL never goes through HTTP_PROXY
_SIZE = re.compile(r"(\d+(?:\.\d+)?)b\b", re.I)
_FAMILY = re.compile(r"^([a-z]+)")
_SAFE = re.compile(r"[^A-Za-z0-9_-]")
FAMILIES = ("qwen", "llama", "gemma", "mistral", "phi", "deepseek", "granite", "smollm", "codestral", "devstral")  # public names


def model_label(name):
    """The public label of a local model: its family and its size (qwen3:27b-q4 is qwen, 27b). A name the labels do not
    read is 'local' with no size: the model's own name never reaches a shadow row."""
    if not isinstance(name, str) or not name.strip():
        return {}  # T-9275. A missing model has no label. Private names still map to the public "local".
    s = name.lower()
    m = _FAMILY.match(s)
    size = _SIZE.search(s)
    if not m or m.group(1) not in FAMILIES:
        return {"family": "local", "size": ""}
    return {"family": m.group(1), "size": size.group(1) + "b" if size else ""}


def _measure():
    """T-14506: only the operator can opt into additional measured shadows."""
    return os.environ.get("FOREMAN_SHADOW_MEASURE") == "1" and not os.environ.get("FOREMAN_NO_BACKGROUND")


_SELECTOR = re.compile(r"test_[A-Za-z0-9_]+(?:\.[A-Za-z_]\w*){0,2}")


def _named_args(verify):
    """Read one named run.py invocation. Never turn a filter, option or second command into a test."""
    text = str(verify or "").strip()
    if not text or len(text) > 4096 or any(ch in text for ch in "\0\n;&|<>"):
        return [], []
    # Quoted runner paths and selectors were never eligible by default.
    if not _measure() and (not any(w.endswith("tests/run.py") for w in text.split())
                           or not any(w.startswith("test_") for w in text.split())):
        return [], []
    try:
        words = shlex.split(text)
    except ValueError:
        return [], []
    if words and words[0] in ("python3", "python", "/usr/bin/python3"):
        words = words[1:]
    if not words or words[0] not in ("plugin/tests/run.py", "./plugin/tests/run.py"):
        return [], []
    names, i = [], 1
    while i < len(words):
        w = words[i]
        if _SELECTOR.fullmatch(w):
            names.append(w)
        elif w in ("-k", "--deadline", "-j", "--timeout") and i + 1 < len(words):
            i += 1
            value = words[i]
            if (not value or value.startswith("-") or (w != "-k" and not value.isdecimal())
                    or (w == "-j" and words.count("-j") != 1)):
                return [], []
        else:
            return [], []
        i += 1
    args = words[1:]
    if _measure():
        # Extra measurements share one test slot. A brief cannot request more.
        if "-j" in args:
            args[args.index("-j") + 1] = "1"
        else:
            args.extend(["-j", "1"])
    return args, names


def test_modules(verify):
    return _named_args(verify)[1]


def _verification(b):
    """Default: only the first nonempty check. In measured mode use the first explicit
    test selector, including exact unittest names translated to the trusted runner."""
    extended = _measure()
    for _, cmd in b.verify_cmds():
        if not cmd:
            continue
        if not extended or test_modules(cmd):
            return cmd
        words = cmd.split()
        if (len(cmd) <= 4096 and len(words) > 3 and words[0] in ("python3", "python")
                and words[1:3] == ["-m", "unittest"] and "\n" not in cmd):
            names = [name.removeprefix("plugin.tests.") for name in words[3:]]
            if all(_SELECTOR.fullmatch(name) for name in names):
                return "python3 plugin/tests/run.py " + " ".join(names)
    return ""


KEYED_SKIP = "skipped: keyed server (its key would reach the build)"


def _server_skip(server):
    if server in ("none", "absent"):
        return "no shadow model"
    if server == "busy":
        return "skipped: busy"
    return None


def skip_reason(tier, verify, server="idle"):
    """None when a shadow build runs for this lane, else the reason it is logged with: S (M/L by opt-in), a verify that names
    a test module, and a model server that is up and idle (never queued behind lanes). 'none' (pick: no server answered,
    or loopback is off) is 'no shadow model': no tree is made and no test runs."""
    if tier != "S" and not (tier in ("M", "L") and _measure()):
        return "not an S task"
    if not test_modules(verify):
        return "its command selects no test class"
    if reason := _server_skip(server):
        return reason
    if not (shutil.which("timeout") and shutil.which("nice")):
        return "skipped: no timeout or nice"
    return None


def lan_servers(profiles=None):
    """(name, base_url, key_env) of the user's own servers that are not on this machine (T-8197): the profiles marked own
    whose host is not loopback, in profile order. key_env is None for an unkeyed server."""
    from sampo import models
    if models.local_only():
        return []
    out = []
    for p in (models.profiles() if profiles is None else profiles):
        url = str(p.get("base_url") or "")
        host = (urllib.parse.urlsplit(url).hostname or "") if url else ""
        if p.get("own") and url and not models._loopback(host):  # every loopback spelling is this machine (T-5884)
            out.append((str(p.get("name") or ""), url, p.get("key_env") or None))
    return out


def _allowed_endpoint(url, key=None):
    """Recheck endpoints supplied separately from the registry, including previously selected ones."""
    from sampo import models
    return not models.local_only() or (not key and models._allowed({"kind": "openai", "base_url": url}))


def pick(lan=None, loopback=None, local_on=None, probe=None):
    """T-8197: the server a shadow runs on, tried in order: the user's own LAN servers first, then the loopback endpoints
    only while local models are on. Returns {who, url, key_env, loopback, state}: the first idle server (state 'idle'), else
    'busy' when one answered but is busy, else 'none' (no shadow model). The loopback endpoints are never probed while local
    models are off, and a LAN server that answers stops the probing (loopback is not touched)."""
    from sampo import models
    lan = lan_servers() if lan is None else lan
    if local_on is None:
        local_on = not models.local_off()
    if loopback is None:
        loopback = [u for _, u in models.LOCAL] if local_on else []
    elif not local_on:
        loopback = []
    probe = probe_state if probe is None else probe
    # a LAN name that resolves to this machine is local (T-8500 review): with local models off it is not probed or run, and
    # with them on it is a loopback server, so its build holds the duty share like one
    cands = []
    for who, url, key in lan:
        if not _allowed_endpoint(url, key):
            continue
        here = models.local_only() or models._names_loopback({"base_url": url})
        if here and not local_on:
            continue
        cands.append((who, url, key, here))
    cands += [(LOCAL_MODEL, u, None, True) for u in loopback if _allowed_endpoint(u)]
    state = "none"
    for who, url, key, loop in cands:
        secret = None
        if key:  # a keyed server is probed with its key, so a server that wants one answers idle rather than refusing (T-8500)
            secret = models.secret(key)
            if not secret:  # its key is not set: a build on it could never start, so it is not picked
                continue
            try:  # the key goes only where models would send it: https, or a loopback or no-key host (T-8500)
                models._check_url({"name": who, "key_env": key}, url, secret)
            except models.ModelError:
                continue
        st = probe(url) if secret is None else probe(url, secret)
        if st == "idle":
            return {"who": who, "url": url, "key_env": key, "loopback": loop, "state": "idle"}
        if st == "busy":
            state = "busy"
    return {"who": None, "url": None, "key_env": None, "loopback": False, "state": state}


def probe_state(url, key=None):
    """'idle' when the endpoint answers GET /models, 'busy' when it answers late or with an error (a server still generating
    a reply), 'absent' when nothing listens. key, when given, is sent as the bearer token the server asks for. The proxy
    environment is ignored (_OPEN): a local server reads as up."""
    from sampo import models
    if not _allowed_endpoint(url, key):
        return "absent"
    req = urllib.request.Request(url.rstrip("/") + "/models", headers={"Authorization": f"Bearer {key}"} if key else {})
    try:
        opener = models._open_probe if models.local_only() else _OPEN.open
        opener(req, timeout=PROBE_S).close()
        return "idle"
    except models.ModelError:
        return "absent"
    except urllib.error.HTTPError:  # the server answered: it is up, but not free to take a build
        return "busy"
    except urllib.error.URLError as e:
        return "busy" if isinstance(e.reason, (TimeoutError, socket.timeout)) else "absent"
    except (TimeoutError, OSError):  # a timeout on the body read, or a refused connection
        return "absent"


def server_state(urls=None, probe=None):
    """'idle' when an endpoint is up and free, else 'busy' when one is up but busy, else 'absent'. The endpoints
    (models.LOCAL) are probed with probe_state; a probe returns one of those three words."""
    if probe is None:
        from sampo import models
        urls = urls or [u for _, u in models.LOCAL]
        probe = probe_state
    states = [probe(u) for u in urls if _allowed_endpoint(u)]
    return "idle" if "idle" in states else "busy" if "busy" in states else "absent"


def served_model(urls=None, opener=None):
    """The name of the first model the first endpoint that lists one serves (GET /models, its first id), '' when none does.
    The automatic loopback child uses this id. A shadow row carries family and size only."""
    from sampo import models
    if opener is None or models.local_only():
        urls = [u for _, u in models.LOCAL] if urls is None else urls  # an empty list asks nothing (no fallback to loopback)
        opener = models._open_probe if models.local_only() else _OPEN.open
    for u in urls:
        if not _allowed_endpoint(u):
            continue
        try:
            r = opener(u.rstrip("/") + "/models", timeout=PROBE_S)
            try:
                data = json.loads(r.read(65536).decode("utf-8", "replace"))
            finally:
                r.close()
            model = data["data"][0]["id"]
            if isinstance(model, str) and model.strip():
                return model
        except Exception:  # an endpoint that is down or lists no model: the next one answers for the label
            continue
    return ""


_RELAY_ENDPOINTS = ("/models", "/chat/completions", "/api/chat", "/embeddings", "/systemone")  # the model calls a child makes


def _relay_path_ok(path, prefix):
    """T-10937: the relay forwards one request only when its decoded path is the profile's base path plus one listed
    model endpoint. Dot segments (raw or percent-encoded) and backslashes are refused before the prefix is compared,
    so no path can climb out of the base path on the upstream, and any other endpoint on the box gets no key."""
    if "\\" in path:
        return False
    dec = urllib.parse.unquote(path)
    if "\\" in dec or any(seg in (".", "..") for seg in dec.split("/")):
        return False
    if not dec.startswith(prefix):
        return False
    return dec[len(prefix):] in _RELAY_ENDPOINTS


class _RelayHandler(BaseHTTPRequestHandler):
    """T-10937: one relayed request. Forwards the method, body, Content-Type and Accept to the upstream origin under
    the profile's base path only, with the relay's own bearer key added and the client's Authorization dropped; the
    upstream's status and body go back as they are (a redirect included, never followed: _OPEN's _NoRedirect raises
    for it, so the key goes to the URL the user set and no other). The config (origin, prefix, secret) rides on the
    server instance. Nothing is logged: a query string may carry a token."""

    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        self._proxy("GET")

    def do_POST(self):
        self._proxy("POST")

    def do_PUT(self):
        self._proxy("PUT")

    def do_PATCH(self):
        self._proxy("PATCH")

    def do_DELETE(self):
        self._proxy("DELETE")

    def do_HEAD(self):
        self._proxy("HEAD")

    def do_OPTIONS(self):
        self._proxy("OPTIONS")

    def _proxy(self, method):
        if c.env_get("SAMPO_LOCAL_ONLY") == "1":  # a relay started before the restriction changed
            self.send_error(403, "local-only mode forbids keyed relays")
            return
        origin, prefix, secret = self.server.relay_cfg
        path, _, _ = self.path.partition("?")
        if not _relay_path_ok(path, prefix):
            self.send_error(404, "outside the profile's base path")  # only the profile's base path and its model calls go
            return
        want = 0
        try:
            want = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            want = 0
        body = self.rfile.read(want) if want > 0 else b""
        req = urllib.request.Request(origin + self.path, data=body or None, method=method)
        for h in ("Content-Type", "Accept"):  # the client's own Authorization is never forwarded: the key is the relay's
            v = self.headers.get(h)
            if v:
                req.add_header(h, v)
        req.add_header("Authorization", f"Bearer {secret}")
        try:
            with _OPEN.open(req, timeout=RELAY_TIMEOUT_S) as r:
                self._reply(r.status, r.headers, r, method)
        except urllib.error.HTTPError as e:  # a redirect or an error upstream: its status and body go back as they are
            try:
                payload = e.read()
            except Exception:  # noqa: BLE001 — an unreadable error body is an empty one
                payload = b""
            finally:
                e.close()
            self._reply(e.code, e.headers, None, method, payload)
        except (urllib.error.URLError, OSError, TimeoutError):
            self.send_error(502, "upstream unreachable")  # the box is gone: the child's client sees a failed call

    def _reply(self, status, headers, stream, method, payload=None):
        self.send_response(status)
        for h in ("Content-Type", "Content-Length"):  # the framing the client needs; hop-by-hop headers stay here
            v = headers.get(h)
            if v:
                self.send_header(h, v)
        self.end_headers()
        if method == "HEAD":
            return
        if payload is not None:
            self.wfile.write(payload)
        elif stream is not None:
            try:
                shutil.copyfileobj(stream, self.wfile)  # streamed: a long generation reaches the child as it is produced
            except OSError:
                pass  # the client went away mid-stream: there is nothing more to send it


def relay(base_url, secret):
    """T-10937: a keyless loopback relay in front of a keyed server, so the shadow build runs on the LAN box without
    the key ever reaching it. The upstream is checked first (models._check_url, with the relay's own key): plain http
    to a non-loopback host, a link-local address, a URL carrying a password and a missing key are all refused with a
    ModelError whose message never echoes base_url, and nothing is bound. The handler forwards only the profile's base
    path (_RelayHandler); redirects are never followed. Bound to 127.0.0.1 on an ephemeral port, served on a daemon
    thread. Returns (url, stop): the relay's base URL (origin + the profile's base path, what the child's models.json
    is pointed at) and an idempotent shutdown."""
    from sampo import models
    base = str(base_url or "").rstrip("/")
    key = str(secret or "").strip()
    if not key:
        raise models.ModelError("relay: no key to add on the upstream leg")
    models._check_url({"name": "shadow-relay", "key_env": "relay"}, base, key)
    u = urllib.parse.urlsplit(base)
    origin, prefix = f"{u.scheme}://{u.netloc}", (u.path or "").rstrip("/")
    server = ThreadingHTTPServer(("127.0.0.1", 0), _RelayHandler)
    server.relay_cfg = (origin, prefix, key)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True, name="shadow-relay").start()

    def stop():
        """Shut the relay down, idempotently: the serve loop ends, the listening socket closes, and the daemon
        handler threads die with the watcher."""
        with contextlib.suppress(Exception):
            server.shutdown()
        with contextlib.suppress(Exception):
            server.server_close()

    return f"http://127.0.0.1:{server.server_port}{prefix}", stop


def argv(tid, python, plugin_root, model=LOCAL_MODEL, deadline=DEADLINE_S):
    """The shadow's command: `sampo code --task ID --lane` on the picked profile (model), under nice (the lowest priority)
    and timeout's deadline (seconds; a loopback start gets only its duty budget, T-8197). The profile is pinned: without it
    the child would take whatever model `sampo code` picks by default."""
    return ["timeout", "-k", "30", f"{deadline:g}", "nice", "-n", "19", python, os.path.join(plugin_root, "bin", "sampo"), "code",  # T-14434: -k: a TERM-ignoring child dies too
            "--task", tid, "--model", model, "--lane", "--json"]  # --json: the child's tokens events reach the watcher


# T-14881 review: what the build may not read beside sandbox.CREDENTIALS, as patterns in each home: the folders of the coding
# agents named here, whole (logins, session transcripts and, under .claude, Sampo's state of every project), Claude Code's
# settings file with its leftover copies, Tailscale's folder and the notes of the unattended runs
HIDDEN = (".claude", ".claude.json*", ".codex", ".gemini", ".copilot", ".hermes", ".local/share/opencode", ".config/anthropic",
          ".config/tailscale", ".cache/claude-ops")


def _walled(cmd, wt, home):
    """T-14881: cmd inside the job sandbox: it writes only its clone and its temp home, and what the lists name of the
    account's credentials, agent folders and transcripts (sandbox.CREDENTIALS and JOB_SECRETS, HIDDEN, as they are when the
    build starts) reads as empty, whatever path the model's code opens. Every other file of the account stays readable (shell
    history, another project's .env, an agent not named), and the network stays on, for the model on loopback or its relay.
    nest: `sampo code` puts each of the model's own commands in a second sandbox with no network."""
    from sampo import accounts, sandbox
    clone = os.path.join(os.path.dirname(wt), CLONE)
    # T-10937: the build's own commit goes into its private clone, and only a commit's parts of it: the clone's config, hooks
    # and attributes stay read-only, since the grader's git runs there
    parts = [os.path.join(clone, ".git", *x) for x in (("objects",), ("refs",), ("logs",), ("worktrees", os.path.basename(wt)))]
    a = sandbox.argv(cmd, wt, writes=(home, *(parts if os.path.isdir(clone) else ())), net="on", cwd=wt, nest=True,
                     reads=(c.PLUGIN_ROOT, clone))
    named = [p for h in sandbox._homes() for x in (*HIDDEN, *sandbox.JOB_SECRETS) for p in glob.glob(os.path.join(glob.escape(h), x))]
    named += [r["config_dir"] for r in accounts.accounts()]  # each Claude account's own login and transcripts
    named += [os.environ[v] for v in ("CLAUDE_CONFIG_DIR", "CODEX_HOME") if os.environ.get(v)]
    plugin, masks = os.path.realpath(c.PLUGIN_ROOT), []
    for p in sorted({os.path.realpath(x) for x in named if os.path.exists(x)}):
        if any(sandbox._under(os.path.realpath(x), p) for x in (wt, home)):
            raise ValueError(f"the build's own folder lies in {p}, which it may not read")
        masks += ["--tmpfs", p] if os.path.isdir(p) else ["--ro-bind", "/dev/null", p]
        if sandbox._under(plugin, p):  # Sampo's own code, read-only, back under the empty folder
            masks += ["--ro-bind", plugin, plugin]
    at = a.index("--chdir")
    return a[:at] + masks + a[at:]


def _pointers(wt):
    """T-14881 review: why the clone a build leaves is not graded: a commondir or gitdir in its git folder, which makes every
    later git there take a config, and so programs, the build wrote. "" for a clone git reads as its own."""
    from sampo import sandbox
    try:
        sandbox._no_pointers(os.path.join(wt, ".git"))
    except (sandbox.Unavailable, OSError):
        return "the build left a git pointer"
    return ""


def _isolated_clone(path, sources):
    """T-8006. A shallow local clone of exactly the commits needed for one build or grade.
    Borrow the object stores only while repacking. No transport, origin, linked worktree or shared objects
    remain at checkout time. Only the grader may borrow the reference tests after the builder exits."""
    from sampo import lanepilot

    def git(root, *args):
        result = lanepilot._g(root, *args, proc=True, fresh=True)
        if result.returncode:
            from sampo import train
            raise OSError(f"shadow clone failed: git {args[0]} ({train.git_words(result)})")
        return result.stdout.rstrip("\n")

    revisions, stores = [], []
    for repo, rev in sources:
        oid = git(repo, "rev-parse", "--verify", "--end-of-options", f"{rev}^{{commit}}")
        store = git(repo, "rev-parse", "--path-format=absolute", "--git-path", "objects")
        if not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", oid) or not os.path.isabs(store) or "\n" in store:
            raise OSError("invalid shadow clone source")
        revisions.append(oid)
        stores.append(store)
    fmt = "sha256" if len(revisions[0]) == 64 else "sha1"
    git(os.path.dirname(path), "init", "--quiet", "--template=", f"--object-format={fmt}", path)
    metadata = os.path.join(path, ".git")
    with open(os.path.join(metadata, "shallow"), "x", encoding="ascii") as fh:
        fh.writelines(oid + "\n" for oid in revisions)
    alternate = os.path.join(metadata, "objects", "info", "alternates")
    with open(alternate, "x", encoding="utf-8") as fh:
        fh.writelines(store + "\n" for store in dict.fromkeys(stores))
    try:
        for index, oid in enumerate(revisions):
            git(path, "update-ref", f"refs/shadow/input-{index}", oid)
        git(path, "repack", "-a", "--quiet", "--threads=1", "--window=0")
    finally:
        os.remove(alternate)
    git(path, "checkout", "--quiet", "--detach", revisions[0])


def throwaway(lane_dir, tid, rev="HEAD", *, reference=None, build=False):
    """Create one private clone. A failed clone leaves neither a registered worktree nor a temp directory. build: the path
    is a worktree of that clone, for the build to work in (_build_tree)."""
    safe = _SAFE.sub("_", str(tid or "")) or "x"
    folder = tempfile.mkdtemp(prefix=f"shadow-{safe}-")
    path = os.path.join(folder, CLONE if build else "wt")
    try:
        inputs = [(lane_dir, rev)]
        if reference is not None:
            inputs.append(reference)
        _isolated_clone(path, inputs)
        return _build_tree(path) if build else path
    except BaseException:
        shutil.rmtree(folder, ignore_errors=True)
        raise


def _builder_tokens(p, tid, start, until):
    """Raw input + output and their input-equivalent cost, from this lane's tagged Claude receipts only."""
    from sampo import budget, cost
    raw, equiv, seen = 0, 0.0, set()
    # The spend log uses local dates. Include the boundary days and filter by UTC timestamps.
    for row in budget.ledger((until - start).days + 2, limit=None):
        if (not isinstance(row, dict) or row.get("project") != p.slug
                or row.get("task") != tid or row.get("role") != "builder"):
            continue
        stamp = c.parse_ts(row.get("ts"))
        if not stamp or not start <= stamp <= until or row.get("local"):
            continue
        model = str(row.get("model") or "").lower()
        if model in ("", "<synthetic>") or (
                model not in ("opus", "sonnet", "haiku") and cost.model_family(model)[0] == "local"):
            continue
        key = row.get("session_hash") or row.get("builder_receipt")
        use = row.get("use")
        if not isinstance(use, dict) or (key and (not isinstance(key, str) or key in seen)):
            continue
        usage = {src: _count(use.get(name)) for src, name in budget.CHILD_USE}
        if not any(usage.values()):
            continue
        if key:
            seen.add(key)
        hour = min(usage["cache_creation_input_tokens"], _count(row.get("cache_write_1h")))
        usage["cache_creation"] = {"ephemeral_1h_input_tokens": hour}
        raw += usage["input_tokens"] + usage["output_tokens"]
        equiv += cost.weighted(usage)
    return raw or None, round(equiv) if equiv else None


def claude_side(p, b, tip, at):
    """T-8005. Reference measurements as of shadow launch. Never scan transcripts or infer a missing verdict."""
    meta = getattr(b, "meta", {}) or {}
    start, end = c.parse_ts(meta.get("lane_started")), c.parse_ts(meta.get("builder_returned"))
    until = c.parse_ts(c.iso(at))
    wall = (end - start).total_seconds() if start and end and start <= end <= until else None
    side = {"wall_s": wall, "tokens": None, "equiv_tokens": None, "review": None}
    if p is None:
        return side
    # Bound optional history reads. A partial spend window is not the build's total.
    since = c.iso(at - 30 * 86400)
    if start and c.parse_ts(since) <= start <= until:
        since = meta["lane_started"]
        with contextlib.suppress(OSError, TypeError, ValueError, OverflowError):
            side["tokens"], side["equiv_tokens"] = _builder_tokens(p, b.id, start, until)
    if not c.full_sha(tip):
        return side
    latest = {}
    with contextlib.suppress(OSError, TypeError, ValueError):
        for e in c.ledger_events(p, ["pilot_lens"], since=since):
            if not isinstance(e, dict) or e.get("task") != b.id:
                continue
            data, stamp = e.get("data"), c.parse_ts(e.get("ts"))
            if not isinstance(data, dict) or data.get("tip") != tip[:12]:
                continue
            if not stamp or stamp > until or (start and stamp < start):
                continue
            lens, verdict = data.get("lens"), data.get("verdict")
            if lens in c.AUDIT_LENSES and verdict in ("ok", "changes needed"):
                latest[lens] = verdict
    side["review"] = ", ".join(f"{lens}: {result}" for lens, result in sorted(latest.items())) or None
    return side


def event_data(task, cls, model, tests_pass, review, wall_s, tokens, files_overlap, claude_pass=None, week="", why="",
               claude=None):
    """The data of one local_build_parity event: the grades a Claude lane's own record carries, next to the model's label.
    claude_pass is Claude's measured verdict on the same named tests (claude_grade), None when it was not measured; week
    keys the weekly rollup; why names a failed grade (no commit, timeout) and is '' otherwise."""
    claude = claude or {}
    return {"task": task, "class": cls, "model": model_label(model), "tests_pass": bool(tests_pass),
            "claude_wall_s": claude.get("wall_s"), "claude_tokens": claude.get("tokens"),
            "claude_equiv_tokens": claude.get("equiv_tokens"), "claude_review": claude.get("review"),
            "claude_pass": None if claude_pass is None else bool(claude_pass), "graded": claude_pass is not None,
            "week": str(week or ""), "review": str(review or ""),
            "wall_s": round(float(wall_s or 0), 1), "tokens": int(tokens or 0),
            "files_overlap": None if files_overlap is None else round(float(files_overlap or 0), 3), "why": str(why or "")}


def record(p, data):
    """Append one local_build_parity event for a finished shadow build (the ledger chain, as every event)."""
    return c.log_event(p, "local_build_parity", task=data.get("task"), data=data)


def parity_rows(p):
    """The data of every local_build_parity event on the ledger, oldest first (the rows every rollup reads)."""
    return [dict(e["data"]) for e in c.ledger_events(p, kinds=["local_build_parity"])
            if isinstance(e, dict) and isinstance(e.get("data"), dict)]


def ran(r):
    """True when a shadow row is a build that ran: it spent tokens and names its model. A row with 0 tokens or no model
    never ran (T-8197). A malformed record returns None so the status gauge can also count invalid records."""
    if not isinstance(r, dict) or type(r.get("tokens", 0)) is not int:
        return None
    model = r.get("model")
    if model is not None and not isinstance(model, dict):
        return None
    family = (model or {}).get("family")
    return r.get("tokens", 0) > 0 and isinstance(family, str) and bool(family.strip())


def not_run(rows):
    """How many shadow rows never ran (ran() is False): counted apart, never as matched or differed."""
    return sum(1 for r in rows if not ran(r))


def class_key(cls):
    """The rollup key of a row's class: the tier as written, the type lowercased. A brief's type is uppercase (S/FEATURE)
    and the rollup's readers speak S/feature, so both spellings of one class must land on one key."""
    tier, _, kind = str(cls or "").partition("/")
    return f"{tier}/{kind.lower()}" if kind else str(cls or "")


def rollup(rows):
    """{class: {n, matched, rate, failed, reworked, causes}} over local_build_parity rows. Only a row whose Claude verdict was
    measured (claude_pass is not None) and whose build ran (ran) counts: matched is the rows where the local tests verdict
    agrees with Claude's own. failed counts the local builds whose tests failed, causes says why (the grade's why, or 'tests
    fail'); reworked counts the rows the local reviewer sent back ('changes needed'). A row counts only when its Claude verdict
    was written by the grade ('graded'): rows written before that carried an assumed verdict and count nowhere. A shadow is
    never merged, so there is no landed figure here."""
    out = {}
    for r in rows:
        if (not ran(r) or r.get("graded") is not True or not isinstance(r.get("claude_pass"), bool)
                or not isinstance(r.get("tests_pass"), bool)):
            continue
        s = out.setdefault(class_key(r.get("class")), {"n": 0, "matched": 0, "failed": 0, "reworked": 0, "causes": {}})
        s["n"] += 1
        s["matched"] += bool(r.get("tests_pass")) == bool(r.get("claude_pass"))
        if not r.get("tests_pass"):
            s["failed"] += 1
            cause = str(r.get("why") or "tests fail")
            s["causes"][cause] = s["causes"].get(cause, 0) + 1
        s["reworked"] += str(r.get("review") or "") == "changes needed"
    for s in out.values():
        s["rate"] = round(s["matched"] / s["n"], 3) if s["n"] else None
    return out


def per_model(rows):
    """{model label: rollup(rows)} where the label is the family and size ('qwen 27b'): a 27B row and an 8B row never pool."""
    by = collections.defaultdict(list)
    for r in rows:
        if not ran(r) or not isinstance(r.get("class"), str) or not r["class"].strip():
            continue
        m = r["model"]
        by[f"{m.get('family') or 'local'} {m.get('size') or ''}".strip()].append(r)
    return {k: rollup(v) for k, v in sorted(by.items())}


def _matched(s):
    """True when a class's rollup is a match: MATCH_MIN or more rows and MATCH_RATE or more of them agree."""
    return s["n"] >= MATCH_MIN and s["matched"] / s["n"] >= MATCH_RATE


def model_verdicts(by_model):
    """T-7026: eligibility and agreement are per family and size. Several small samples never make one large one."""
    eligible, matched = set(), set()
    for roll in by_model.values():
        for key, stats in roll.items():
            if stats["n"] >= MATCH_MIN:
                eligible.add(key)
            if _matched(stats):
                matched.add(key)
    return {"matches": sorted(matched), "trailing": sorted(eligible - matched)}


def sprt(matched, n, p0=SPRT_P0, p1=SPRT_P1, alpha=SPRT_ALPHA, beta=SPRT_BETA):
    """T-8991: Wald's sequential probability ratio test of a class's parity. H0: the local tests verdict agrees with Claude's at
    rate p0 (no match); H1: at rate p1 (a match). alpha is the risk of calling a match that is not, beta of missing one that is.
    The log likelihood ratio of `matched` agreements in `n` rows is read against ln((1-beta)/alpha) ('accept': it matches)
    and ln(beta/(1-alpha)) ('reject'); between them it is 'continue': the evidence has not decided. Two misses in a row decide
    and a clean run decides in a handful of rows, either way."""
    if isinstance(matched, bool) or isinstance(n, bool) or not isinstance(matched, int) or not isinstance(n, int):
        raise ValueError("sprt counts are whole numbers")
    if not 0 <= matched <= n:
        raise ValueError(f"sprt needs 0 <= matched <= n, got {matched} of {n}")
    if not 0 < p0 < p1 < 1:
        raise ValueError("sprt needs 0 < p0 < p1 < 1")
    if not (0 < alpha < 1 and 0 < beta < 1 and alpha + beta < 1):
        raise ValueError("sprt needs alpha and beta positive with sum below 1")
    llr = matched * math.log(p1 / p0) + (n - matched) * math.log((1 - p1) / (1 - p0))
    if llr >= math.log((1 - beta) / alpha):
        return "accept"
    if llr <= math.log(beta / (1 - alpha)):
        return "reject"
    return "continue"


def decide(s):
    """The sequential verdict ('accept', 'reject' or 'continue') for one class's rollup stats."""
    return sprt(s["matched"], s["n"])


RULES_NAME = "shadow-parity-1"  # T-12826: new numbers below take a new name here, so no week is judged by two sets of rules


def rules_moved():
    """The comparison's rules are written down before its first build and read back before each later one: "" while they are
    the same, else why nothing is built."""
    from sampo import examhard
    return examhard.fixed_rules(RULES_NAME, {"arms": ["Claude's lane", "the local model's shadow build"], "p0": SPRT_P0, "p1": SPRT_P1,
                                             "alpha": SPRT_ALPHA, "beta": SPRT_BETA, "match_min": MATCH_MIN, "match_rate": MATCH_RATE,
                                             "stop": "the sequential test decides a class for the week"})


def sequential(p, b, model):
    """First decision in this UTC week, for the same project, public family/size and class.
    One grade per task. The separate historical 5/80 report is not a sampling rule."""
    label, cls = model_label(model), class_key(f"{b.tier}/{b.type}")
    if not label.get("size") or not getattr(p, "dir", None):
        return "continue"
    now = c.clock()
    week = week_of(now.timestamp())
    start = now.replace(hour=0, minute=0, second=0, microsecond=0) - datetime.timedelta(days=now.weekday())
    events = c.ledger_events(p, kinds=["local_build_parity"], since=c.iso(start.timestamp()))
    seen, matched = set(), 0
    for event in events:
        # A mislabeled or future row must not stop this week's builds, even if it names the right week.
        if not isinstance(event, dict) or event.get("project") != getattr(p, "slug", None):
            continue
        stamp = c.parse_ts(event.get("ts"))
        if stamp is None or not start <= stamp <= now:
            continue
        r = event.get("data")
        if (not isinstance(r, dict) or r.get("week") != week or r.get("model") != label
                or class_key(r.get("class")) != cls or r.get("graded") is not True
                or type(r.get("tokens")) is not int or r["tokens"] <= 0
                or type(r.get("claude_pass")) is not bool or type(r.get("tests_pass")) is not bool):
            continue
        task = r.get("task")
        if not isinstance(task, str) or not task.strip() or task != event.get("task") or task in seen:
            continue
        seen.add(task)
        matched += r["tests_pass"] == r["claude_pass"]
        verdict = sprt(matched, len(seen))
        if verdict != "continue":
            return verdict
    return "continue"


def weekly(rows):
    """{week: rollup} over local_build_parity rows keyed by their 'week' (week_of at the event): one rollup per week, so a
    class's match is read week by week. Each class's stats carry 'match', whether it matches Claude in that week."""
    by = {}
    for r in rows:
        by.setdefault(str(r.get("week") or ""), []).append(r)
    out = {}
    for w, rs in sorted(by.items()):
        roll = rollup(rs)
        matched = set(matches(rs))
        for key, s in roll.items():
            s["match"] = key in matched
            s["sprt"] = decide(s)  # aggregate snapshot, independent of the per-model stopping decision
        out[w] = roll
    return out


def matches(rows):
    """The classes a local model matches Claude on: MATCH_MIN or more rows and MATCH_RATE or more of them agree."""
    return model_verdicts(per_model(rows))["matches"]


def week_of(ts=None):
    """ISO year-week of a time (the weekly rollup's key)."""
    return time.strftime("%G-W%V", time.gmtime(c.clock().timestamp() if ts is None else ts))


def _seed(home, lane_dir, tid, checkout=None):
    """T-7026, T-7981: one brief and a fresh, non-driving project record for the private child home.
    Never inherit a project's grants or unknown metadata. A missing or ambiguous brief skips this comparison."""
    if not isinstance(tid, str) or not re.fullmatch(r"T-[0-9]+", tid):
        return False
    try:
        p = c.find_project(lane_dir)
        if p is None or p.slug in ("", ".", "..") or p.slug != os.path.basename(p.slug):
            return False
        tasks = os.path.join(p.dir, "tasks")
        if os.path.islink(tasks):
            return False
        names = [name for name in os.listdir(tasks) if re.fullmatch(rf"{tid}(?:-.+)?\.md", name)]
        if len(names) != 1:
            return False
        with c.open_regular(os.path.join(p.dir, "meta.json")) as fh:
            meta = json.load(fh)
        if not isinstance(meta, dict) or meta.get("paused"):
            return False
        install = os.path.join(home, ".claude", "foreman")
        root = os.path.realpath(c.main_worktree(checkout) or checkout) if checkout else c.main_worktree(p.root) or p.root
        # The clone is an independent project. Its private brief and guard evidence must resolve from its own cwd.
        slug = c.natural_slug(root) if checkout or os.path.exists(os.path.join(root, ".git")) else p.slug
        dst = os.path.join(install, "state", "projects", slug)
        now = c.now()
        stub = {"slug": slug, "path": root, "created": now, "last_active": now,
                "last_tidy": None, "session": {}, "next_id": 1, "drive": False, "autonomy": "slow",
                "sensitive": meta.get("sensitive") is not False}
        with c.open_regular(os.path.join(tasks, names[0])) as src:
            os.makedirs(os.path.join(dst, "tasks"))
            with open(os.path.join(dst, "tasks", names[0]), "xb") as out:
                shutil.copyfileobj(src, out)
        with open(os.path.join(dst, "meta.json"), "x", encoding="utf-8") as fh:
            fh.write(c.meta_text(stub))
        models_json = os.path.join(c.foreman_home(), "models.json")
        if os.path.isfile(models_json):
            with c.open_regular(models_json) as src, open(os.path.join(install, "models.json"), "xb") as out:
                shutil.copyfileobj(src, out)
        return True
    except (OSError, ValueError, AttributeError, RecursionError):
        return False


def _relay_seed(home, who, relay_url, model=None):
    """T-10937: point the child's own models.json at the relay: the profile the build is pinned to (who) gets the
    relay's loopback URL and no key_env, so the child never names a key it cannot read and the key never enters its
    home; the profile's other fields (the model it serves, its kind) are kept. The file is created when _seed copied
    none. For a direct local probe, model is the server's id and replaces any copied local entry."""
    path = os.path.join(home, ".claude", "foreman", "models.json")
    data = {}
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError, AttributeError, TypeError):
            data = {}  # an unreadable copy is replaced by the relay's one profile
    if not isinstance(data, dict):
        data = {}
    profs = data.get("profiles")
    profs = dict(profs) if isinstance(profs, dict) else {}
    # The automatic local profile must describe exactly the endpoint and model probed.
    # It must never inherit e.g. a CLI fallback or a stale cloud profile of the same name.
    entry = profs.get(who) if model is None else None
    profs[who] = (dict(entry, base_url=relay_url, key_env=None) if isinstance(entry, dict)
                  else {"kind": "openai", "base_url": relay_url, "model": model or "", "key_env": None})
    data["profiles"] = profs
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh)


DUTY_FILE = "shadow-duty.json"  # T-8197: the loopback duty records under the state folder: [[start, end or null], ...]


_DUTY_ERRORS = (OSError, ValueError, OverflowError, RecursionError)
_DUTY_SKIP = "skipped: shadow duty state unavailable"


def _duty_load():
    """Only a missing ledger starts empty. A damaged ledger must never give the next build a fresh allowance."""
    try:
        with c.open_regular(os.path.join(c.state_dir(), DUTY_FILE)) as fh:
            raw = fh.read((1 << 20) + 1)
    except FileNotFoundError:
        return []
    if len(raw) > 1 << 20:
        raise ValueError("oversized shadow duty ledger")
    rows = json.loads(raw)
    if not isinstance(rows, list):
        raise ValueError("invalid shadow duty ledger")
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("invalid shadow duty row")
        start, end = row
        if any(type(v) not in (int, float) or not math.isfinite(v) for v in row if v is not None):
            raise ValueError("invalid shadow duty timestamp")
        if start is None or start < 0 or (end is not None and end < start):
            raise ValueError("invalid shadow duty interval")
    return [(s, e) for s, e in rows]


def _duty_save(rows, now):
    """Under the duty lock, remove expired records and fail the claim if the write fails."""
    keep = [(s, e) for s, e in rows if (now - s <= DUTY_STALE_S if e is None else now - e <= DUTY_WINDOW_S)]
    c.write_atomic(os.path.join(c.state_dir(), DUTY_FILE), json.dumps(keep, allow_nan=False))


@contextlib.contextmanager
def _duty_lock():
    """T-8500. Every read-modify-write requires an exclusive lock in the state directory."""
    state = c.state_dir()
    os.makedirs(state, exist_ok=True)
    fd = os.open(os.path.join(state, DUTY_FILE + ".lock"), os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("invalid shadow duty lock")
        # Shadow work is optional. Never leave a watcher waiting on a suspended lock owner.
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def _duty_claim(now):
    """Check and reserve under one lock. A loopback build cannot start without a persisted reservation."""
    try:
        with _duty_lock():
            rows = _duty_load()
            budget, reason = duty_budget(now, rows)
            if reason:
                return budget, reason, None
            _duty_save(rows + [(now, None)], now)
    except _DUTY_ERRORS:
        return 0.0, _DUTY_SKIP, None
    return budget, "", now


def _duty_close(start, now):
    """A failed close leaves the previous reservation intact until it goes stale."""
    try:
        with _duty_lock():
            rows = [(s, max(s, now) if (s == start and e is None) else e) for s, e in _duty_load()]
            _duty_save(rows, now)
    except _DUTY_ERRORS:
        return False
    return True


def duty_budget(now, rows=None):
    """T-8197: (seconds, reason) a loopback shadow started at now may run: the share (DUTY_SHARE) of DUTY_WINDOW_S left once the
    loopback shadows' busy time in the window ending now is taken out, capped at DEADLINE_S. (0.0, reason) when one is still
    running ('skipped: one at a time') or the share is spent ('skipped: duty cap'). An open record older than DUTY_STALE_S has
    no watcher left (a crash) and is ignored."""
    if rows is None:
        try:
            rows = _duty_load()
        except _DUTY_ERRORS:
            return 0.0, _DUTY_SKIP
    live = [(s, e) for s, e in rows if e is not None or now - DUTY_STALE_S <= s <= now + 5]  # a future start is a clock fault, not a run
    if any(e is None for _, e in live):
        return 0.0, "skipped: one at a time"
    lo = now - DUTY_WINDOW_S
    busy = sum(max(0.0, min(e, now) - max(s, lo)) for s, e in live)
    left = DUTY_SHARE * DUTY_WINDOW_S - busy
    if left <= 0:
        return 0.0, "skipped: duty cap"
    return min(left, DEADLINE_S), ""


def _check_child(root, env, timeout=60):
    """The fresh HOME has no guard history. Run the actual labelled corpus there before unattended code.
    The code command independently validates the resulting ledger and refuses missing, stale or red evidence."""
    cmd = ["nice", "-n", "19", sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), "replay", "--cases"]
    try:
        return subprocess.run(cmd, cwd=root, env=env, timeout=timeout, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, start_new_session=True).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _busy_in_window(rows, now):
    """T-14503: the seconds of the window ending now that the duty records took up; an open record counts up to now."""
    lo = now - DUTY_WINDOW_S
    return sum(max(0.0, min(e if e is not None else now, now) - max(s, lo)) for s, e in rows)


def loopback_admit(now=None):
    """T-14503: True when a loopback model call may run now: the loopback time in the window (the shadow builds' and every
    other loopback call's, one record file) is under DUTY_SHARE of DUTY_WINDOW_S. An open record stale past DUTY_STALE_S
    has no watcher left and is not counted. A damaged ledger admits nothing (the shadow rule: no fresh allowance)."""
    now = time.time() if now is None else now
    try:
        rows = [(s, e) for s, e in _duty_load() if e is not None or now - DUTY_STALE_S <= s <= now + 5]  # a read: writes rename whole files
    except _DUTY_ERRORS:
        return False
    return _busy_in_window(rows, now) < DUTY_SHARE * DUTY_WINDOW_S


def loopback_record(start, end):
    """T-14503: a loopback model call that ran from start to end, closed, so it counts toward the share until the window
    passes. The call has already run, so a ledger that cannot be written loses this record and raises nothing."""
    if not os.path.isdir(c.state_dir()):  # no state folder: no record is kept, and the folder is not made here (the GPU
        return  # ledger reads a folder that exists as the install's state, so a made one changes the model turns)
    try:
        with _duty_lock():
            _duty_save(_duty_load() + [(start, end)], end)
    except _DUTY_ERRORS:
        return


def run(tid, lane_dir, tier, verify, server, rev="HEAD", out=None, who=LOCAL_MODEL, key=None, deadline=DEADLINE_S,
        relay=None, url=None, served=""):
    """Launch the niced shadow for a returned eligible lane, its cwd a throwaway clone of rev (the lane's commit, never the
    lane's own tree): (Popen, None) when started, or (None, reason) when skipped (the reason is logged by the caller). The
    child runs in its own session, so a stopped caller does not take it down through the lane's group. out, a file the
    child's stdout goes to (its tokens events), else nothing is kept. who is the profile the child runs on (pick's), key
    the name of that profile's key, relay the watcher's loopback relay in front of the keyed server (T-10937): with a
    relay the child is seeded to run on the relay's loopback URL with no key_env, and the key never enters its env or
    home; without one a keyed server is still skipped (its key would reach the unsandboxed build). deadline its timeout."""
    reason = skip_reason(tier, verify, server)
    if reason:
        return None, reason
    if c.env_get("SAMPO_LOCAL_ONLY") == "1":
        from sampo import models
        if key or relay or models.local_off():
            return None, "skipped: local-only mode requires an enabled local model without a relay"
    if key and not relay:
        return None, KEYED_SKIP
    local = who == LOCAL_MODEL and url is not None and not relay
    if local:
        from sampo import models
        try:
            models._local_pin(url)
        except models.ModelError:
            return None, "skipped: loopback model disabled or endpoint refused"
        if (not isinstance(served, str) or not served.strip() or len(served) > 512
                or not served.isprintable() or models._cloud_tag(served)):
            return None, "skipped: no usable loopback model id"
    from sampo import sandbox  # T-14881: a model-written test runs only inside the job sandbox, so no sandbox, no shadow
    ok, why = sandbox.available()
    if not ok:
        return None, f"skipped: the job sandbox is not here ({why})"
    until = time.monotonic() + deadline
    try:
        wt = throwaway(lane_dir, tid, rev, build=True)
    except (OSError, subprocess.SubprocessError):
        return None, "skipped: no throwaway clone"
    home = None
    try:
        try:
            home = tempfile.mkdtemp(prefix="shadow-home-")  # T-7829: the child's HOME and XDG dirs, a fresh redirect, never the user's home
        except OSError:
            _drop(lane_dir, wt)
            return None, "skipped: no temp home"
        seeded = _seed(home, lane_dir, tid, checkout=wt)
        try:  # the env is read before the child: a failure there is the env's, named as such, never a child that never started
            env = _child_env(home, _git_identity(lane_dir))
        except OSError:
            _drop(lane_dir, wt, home)
            return None, "skipped: no child env"
        available = until - time.monotonic()
        clone = os.path.join(os.path.dirname(wt), CLONE)  # the guard's replay runs in a main checkout: the same project
        if not seeded or available <= 0 or not _check_child(clone if os.path.isdir(clone) else wt, env, timeout=min(c.load_scaled(60), available)):  # T-16034: niced, it waits for every other process
            _drop(lane_dir, wt, home)
            return None, "skipped: guard replay failed" if seeded else "skipped: project seed missing"
        deadline = int(until - time.monotonic())
        if deadline < 1:  # timeout 0 would disable the limit entirely
            _drop(lane_dir, wt, home)
            return None, "skipped: no budget after guard replay"
        if relay or local:
            try:
                _relay_seed(home, who, relay or url, served if local else None)
            except (OSError, ValueError):
                _drop(lane_dir, wt, home)
                return None, "skipped: relay seed failed"
        try:
            build = _walled(argv(tid, sys.executable, c.PLUGIN_ROOT, model=who, deadline=deadline), wt, home)
            proc = subprocess.Popen(build, cwd=wt, env=env,
                                    stdin=subprocess.DEVNULL,
                                    stdout=out if out is not None else subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    start_new_session=True)
        except (OSError, ValueError):  # no child, or no walls for it: its tree and temp home are dropped here, not left for a reaper
            _drop(lane_dir, wt, home)
            return None, "skipped: no child"
    except BaseException:  # T-7853: any other failure drops the tree and the home too, then propagates; nothing is left behind
        _drop(lane_dir, wt, home)
        raise
    proc.worktree = wt  # the shadow's tree, read back by the watcher that grades it
    proc.home = home  # the child's temp home, removed with the tree once graded
    return proc, None


CLONE = "clone"  # beside the build's own tree, in the same temp folder


def _build_tree(clone):
    """T-10937: the tree the build works in: a linked worktree of its private clone, as a lane is one of its repo. A confined
    worker is refused in a plain checkout (T-7978), so each build that started in the clone itself ended before one question
    to the model, and read as the model's failure. Returns its path, in a folder with nothing but the two."""
    from sampo import lanepilot
    folder = os.path.dirname(clone)
    path = os.path.join(folder, "wt")
    made = lanepilot._g(clone, "worktree", "add", "--quiet", "--detach", path, "HEAD", proc=True, fresh=True)
    if made.returncode:
        raise OSError("the build's worktree was not made")
    return path


def _built(wt):
    """(tree, why): the clone with the build's own commit checked out, for the grader; why it can't be graded, else "". The
    build could write the clone's git folder, so a planted pointer is looked for before any git runs there, and its HEAD is
    read as text: a commit id, or a branch of the clone."""
    from sampo import lanepilot
    clone = os.path.join(os.path.dirname(wt), CLONE)
    if not os.path.isdir(clone):
        return wt, _pointers(wt)
    if why := _pointers(clone):
        return clone, why
    try:
        with c.open_regular(os.path.join(clone, ".git", "worktrees", os.path.basename(wt), "HEAD")) as fh:
            head = fh.read(400).decode("ascii", "replace").strip().removeprefix("ref: ")
    except (OSError, ValueError):
        return clone, "the build left no HEAD"
    if not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?|refs/heads/[A-Za-z0-9][\w./-]{0,200}", head):
        return clone, "the build left no HEAD"
    got = lanepilot._g(clone, "checkout", "--quiet", "--detach", head, "--", proc=True, fresh=True)
    return clone, "the build's commit could not be checked out" if got.returncode else ""


def _drop(lane_dir, wt, home=None):
    """The private clone has no registration in the lane. Never ask the parent repo to clean it up."""
    try:
        shutil.rmtree(os.path.dirname(wt), ignore_errors=True)
    finally:
        if home:
            shutil.rmtree(home, ignore_errors=True)


def tokens_used(path):
    """Measured cumulative tokens. A missing count is never estimated."""
    return _child_result(path, None)[0]


def _child_result(path, rc):
    """Read a bounded tail once. Keep a reason code for empty runs, never text from a child."""
    reason = f"exit {rc}" if type(rc) is int else "unknown"
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            fh.seek(max(0, fh.tell() - TAIL_BYTES))
            lines = fh.read(TAIL_BYTES).decode("utf-8", "replace").splitlines()
    except OSError:
        return 0, "unreadable"
    total = 0
    for line in lines:
        try:
            e = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if not isinstance(e, dict):
            continue
        event = e.get("event")
        if event == "tokens":
            # Totals are cumulative. A malformed or partial trailer cannot erase an earlier measurement.
            total = max(total, _count(e.get("total_in")) + _count(e.get("total_out")))
        elif event in c.RUN_ENDS:
            reason = "already passes" if "already passes before any work" in str(e.get("text")) else event
    return total, "timeout" if rc in (124, 137, -9) else reason  # T-14434: with -k a KILLed child reads 137, or -9 when timeout's group takes it too


def _count(v):
    """A token count the child reported: a positive whole number, else 0."""
    return v if isinstance(v, int) and not isinstance(v, bool) and v > 0 else 0


def _clean_env():
    """Carry the local-only restriction into the fresh home without inheriting any credentials or state paths."""
    env = {k: os.environ[k] for k in ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR") if k in os.environ}
    if c.env_get("SAMPO_LOCAL_ONLY") == "1":
        env["SAMPO_LOCAL_ONLY"] = "1"
    return env


def _home_env(home):
    """_clean_env with HOME and the XDG config, cache and data dirs under home, a fresh temp folder (T-7829). That is a
    redirect of the env vars, not a sandbox: code that asks the passwd database or opens an absolute path goes past it. The
    OS sandbox closes that (T-14881): run() skips a shadow when it is not here, starts the build inside it (_walled), and
    the shadow's grades (_run_named) run inside it too, net off, with writes only to their temp home."""
    return dict(_clean_env(), HOME=home, XDG_CONFIG_HOME=os.path.join(home, ".config"),
                XDG_CACHE_HOME=os.path.join(home, ".cache"), XDG_DATA_HOME=os.path.join(home, ".local", "share"))


_IDENTITY_KEYS = (("user.name", "NAME"), ("user.email", "EMAIL"))


def _git_identity(lane_dir):
    """T-7834 review: the name and email the child's git commit needs. Its HOME is a temp folder, so the user's ~/.gitconfig
    is gone; the identity is read here instead, from the lane's repo config (global included), and passed as GIT_AUTHOR_* and
    GIT_COMMITTER_* unless the caller's environment already sets them. A repo that cannot be asked gives none."""
    ident = {}
    for role in ("AUTHOR", "COMMITTER"):
        for var in ("NAME", "EMAIL"):
            if f"GIT_{role}_{var}" in os.environ:
                ident[f"GIT_{role}_{var}"] = os.environ[f"GIT_{role}_{var}"]
    for key, var in _IDENTITY_KEYS:
        val = c._git(lane_dir, "config", "--get", key, fail="").strip()  # core's git runner: no repo or a timeout reads as no value
        for role in ("AUTHOR", "COMMITTER"):
            if val:
                ident.setdefault(f"GIT_{role}_{var}", val)
    return ident


def _child_env(home, ident=None):
    """The build child's environment: _home_env, plus the git identity _git_identity read (ident), so its commit still
    carries the user's name. Only HOME and the XDG dirs are redirected. FOREMAN_HOME and FOREMAN_STATE are not set and no
    link to the real state is made (T-7834 review: a link let model code reach the real trust record): the child's foreman
    home resolves under its temp HOME, where _seed (run) copies in the one project and brief it needs (T-7981).
    This redirects, it does not confine: the sandbox run() starts the child in does (_walled, T-14881)."""
    return dict(_home_env(home), **(ident or {}))


def _rm_at(dfd, name):
    """Remove name under the open folder dfd. Every step is relative to dfd and no link is followed: a link is unlinked,
    its target never touched, so a path swapped for a link after a check cannot redirect the delete (review, T-7026)."""
    if not stat.S_ISDIR(os.stat(name, dir_fd=dfd, follow_symlinks=False).st_mode):
        os.unlink(name, dir_fd=dfd)
        return
    sub = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=dfd)
    try:
        for entry in os.listdir(sub):
            _rm_at(sub, entry)
    finally:
        os.close(sub)
    os.rmdir(name, dir_fd=dfd)


def _clear_tests(wt):
    """Remove the build's plugin/tests from the shadow's tree without ever following a link: a plugin or tests the build
    committed as a symlink is unlinked, its target (a folder outside the tree) never touched; a real folder goes whole.
    Each step is taken through the folder's open descriptor, so a link swapped in mid-way is never followed."""
    try:
        root = os.open(wt, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)  # T-14434: a symlinked tree root is refused, not followed
    except OSError:
        return
    try:
        try:
            plugin = os.open("plugin", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root)
        except FileNotFoundError:
            return
        except OSError:  # a link or a file where plugin should be: unlinked whole
            try:
                _rm_at(root, "plugin")
            except OSError:
                pass
            return
        try:
            _rm_at(plugin, "tests")
        except OSError:  # a missing tests folder is nothing to clear (ignore_errors, as before)
            pass
        finally:
            os.close(plugin)
    finally:
        os.close(root)


def lane_tests(wt, tip):
    """Put the lane's own test runner and test modules back in the shadow's tree, from tip (the lane's commit): a build's
    edits or new files under plugin/tests never grade it. False when git cannot restore them (the build is not graded)."""
    from sampo import lanepilot
    _clear_tests(wt)  # every file the build left there, tracked or not
    return lanepilot._g(wt, "checkout", tip, "--", "plugin/tests", proc=True).returncode == 0


def _ancestor(root, older, newer):
    """Git status 1 proves non-ancestry. An unavailable history proves neither direction."""
    from sampo import lanepilot
    rc = lanepilot._g(root, "merge-base", "--is-ancestor", older, newer, proc=True).returncode
    return rc == 0 if rc in (0, 1) else None


def grade(wt, verify, tip, base=None, *, reference=None):
    """(tests_pass, why): the verify's named test modules, run in the shadow's own tree with a clean environment in a
    the offline job sandbox (past GRADE_S bwrap ends with every child). A build without its own commit on the starting base fails, and so
    does one whose tests cannot be put back from the lane's commit (lane_tests): the runner it edited never grades it.
    Both test suites require the offline job sandbox."""
    from sampo import lanepilot
    head = lanepilot._g(wt, "rev-parse", "HEAD", proc=True).stdout.strip()
    if not head or head in (tip, base):
        return False, "no commit"
    if base:
        related = _ancestor(wt, base, head)
        if related is None:
            return False, "candidate ancestry unavailable"
        if not related:
            return False, "different base"
    return _grade_commit(wt, head, verify, tip, reference=reference)


def _grade_commit(repo, revision, verify, tip, *, reference=None):
    """The builder's uncommitted changes and the previous test's output cannot contribute to either grade."""
    try:
        tests = (reference or repo, tip) if revision != tip else None
        clean = throwaway(repo, "grade", revision, reference=tests)
    except (OSError, subprocess.SubprocessError):
        return False, "grade checkout unavailable"
    try:
        return _run_named(clean, verify, tip)
    finally:
        _drop(repo, clean)


def claude_grade(main, verify, tip):
    """The reference in its own temporary checkout with the same tests. Only a measured outcome counts."""
    ok, why = _grade_commit(main, tip, verify, tip)
    return None if why else ok


def _run_named(wt, verify, tip):
    """(tests_pass, why): the verify's named test modules run in wt from the lane's tip's runner, with a clean environment in
    the offline job sandbox (past GRADE_S bwrap ends with every child). Used for the shadow's build and for Claude's tip alike."""
    args, names = _named_args(verify)
    if not names:
        return False, "no test command"
    if not lane_tests(wt, tip):
        return False, "tests not restored"
    from sampo import sandbox
    # T-11142: the outer runner can itself exit 1 before launching a test. Only the inner
    # launcher maps test success/failure to the two reserved codes. Everything else is unmeasured.
    # T-14507: run.py returns 1 for an empty selection too. Keep only its
    # bounded stderr tail, inside the jail. Setup errors never grade a build.
    launch = r"""
import pathlib, re, subprocess, sys
for module in sys.argv[1].split():
    path = pathlib.Path("plugin/tests") / (module + ".py")
    if not path.is_file() or path.is_symlink():
        sys.exit(73)
with subprocess.Popen([sys.executable, *sys.argv[2:]], stderr=subprocess.PIPE) as runner:
    tail = b""
    for block in iter(lambda: runner.stderr.read(8192), b""):
        tail = (tail + block)[-16384:]
    rc = runner.wait()
summary = re.search(rb"(?m)^Ran [1-9][0-9]* tests in [0-9.]+s [^\n]*\n\n(OK|FAILED \([^\n]*\))\s*\Z", tail)
if not summary or rc not in (0, 1) or (rc == 0) != (summary[1] == b"OK"):
    sys.exit(73)
sys.exit(71 if rc == 0 else 72)
"""
    modules = [name.partition(".")[0] for name in names]
    cmd = [sys.executable, "-I", "-c", launch, " ".join(modules), "plugin/tests/run.py", *args]
    try:
        with tempfile.TemporaryDirectory(prefix="shadow-home-") as home:
            proc = sandbox.run(cmd, wt, net="off", writes=(home,), cwd=wt, env=_home_env(home), fallback=False,
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               start_new_session=True, timeout=GRADE_S)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    except (sandbox.Unavailable, OSError, ValueError, subprocess.SubprocessError):
        return False, "sandbox unavailable"
    if proc.returncode not in (71, 72):
        return False, "unmeasured test run"
    return proc.returncode == 71, ""


def review(b, wt, tip):
    """The local reviewer's verdict on the shadow's diff against its starting commit (T-6089's lens path), '' when no local model
    settles it or the diff is past the reviewer's prompt cap. Fails toward '': a verdict only ever comes from a local answer."""
    from sampo import lanepilot
    try:
        diff = lanepilot._g(wt, "diff", tip, "HEAD", proc=True).stdout
        if not diff.strip() or len(diff) > lanepilot.LOCAL_PROMPT_CAP:
            return ""
        verdict, _ = lanepilot.local_review(f"Task {b.id}: the shadow build of this lane's brief.", "correctness", diff)
        return str(verdict or "")
    except Exception:  # noqa: BLE001 — an unreachable reviewer is no verdict, never a failure of the shadow
        return ""


def files_overlap(main, tip, wt, base=""):
    """The share of the lane's files the shadow also touched; None when either diff cannot be read (never a 0.0 that
    reads as no overlap), 0.0 when the lane's diff is empty."""
    from sampo import lanepilot
    lane, _ = lanepilot.lane_diff(main, tip, since=base)
    if lane is None:
        return None
    if not lane:
        return 0.0
    got = lanepilot._g(wt, "diff", "--name-only", "-z", base or tip, "HEAD", proc=True)
    names = c.git_paths(got.stdout) if got.returncode == 0 else None
    if names is None:
        return None
    return len(set(names) & set(lane)) / len(set(lane))


def skip_log(p, b, reason):
    """The skip's one line: local_build_skipped with the reason (a busy or absent server, a lane that is not an S task)."""
    return c.log_event(p, "local_build_skipped", task=b.id, data={"reason": reason, "class": f"{b.tier}/{b.type}"})


PR_SET_DUMPABLE = 4  # prctl(2)'s dumpable flag: the same number on every Linux arch


def _non_dumpable():
    """T-10937: the watcher's dumpable flag off (PR_SET_DUMPABLE 0), best effort: a failure is ignored. The watcher
    holds the relay's key in memory and inherits the pilot's environ; with the flag off, same-uid processes -- the
    build child above all -- cannot read /proc/<watcher>/environ or /proc/<watcher>/mem. The flag is inherited across
    fork and reset by exec; the pilot's own environ is the residual this cannot close (the brief's Risks)."""
    try:
        import ctypes
        ctypes.CDLL(None).prctl(PR_SET_DUMPABLE, 0, 0, 0, 0)
    except Exception:  # noqa: BLE001 — no ctypes or no prctl on this host: the reach stays, the shadow still runs
        pass


def launch(p, b, main, tip, server=None):
    """Start the shadow for a lane the pilot has just accepted (T-3117). The caller never waits: a skip is logged as
    local_build_skipped with its reason; a start forks a detached watcher that runs the niced child in a throwaway clone
    of the lane's starting base, waits for it, grades both commits with the reference tests, and logs local_build_parity.
    Returns the skip reason, or '' when the watcher started."""
    verify = _verification(b)
    reason = skip_reason(b.tier, verify, server)
    if not reason:  # T-8996: no model discovery when the payback meter has already ruled this run out
        from sampo import budget as spend
        reason = spend.turned_down("shadow_lanes", p)
    if reason:
        skip_log(p, b, reason)
        return reason
    budget, t0 = DEADLINE_S, None
    # T-9275. For automatic selection, even resolving a configured name can stall. Defer discovery and
    # its reservation to the detached watcher. An explicit server state retains the pre-fork check.
    if server is not None:
        budget, reason, t0 = _duty_claim(time.time())  # the check and the parent's record, under one lock (T-8500)
        if reason:
            skip_log(p, b, reason)
            return reason
    try:
        pid = os.fork()
    except OSError:
        if t0 is not None:
            _duty_close(t0, time.time())
        raise
    if pid:  # the caller: the watcher is its child's problem, not the lane's
        return ""
    try:  # the watcher: a session of its own, no stdio shared with the lane's caller
        os.setsid()
        _non_dumpable()  # T-10937: before _watch_build reads the key: /proc/<watcher> stays out of the build child's reach
        devnull = os.open(os.devnull, os.O_RDWR)
        for fd in (0, 1, 2):
            os.dup2(devnull, fd)
        # the lane's open files (a project lock is an flock on one) must not stay held for the whole build: close them all
        os.closerange(3, 65536)
        _watch(p, b, main, tip, verify, budget=budget, duty=t0, discover=server is None)
    except Exception:  # noqa: BLE001 — a failing watcher is no lane's failure: the verdict never depends on the shadow
        if t0 is not None:  # it failed before _watch could close the parent's record: close it here (idempotent) (T-8500)
            _duty_close(t0, time.time())
    finally:
        os._exit(0)


def _kill_group(pid):
    """SIGKILL the shadow's session (its group id is the child's pid); none left is fine. A stubbed pid is never signalled."""
    if not (isinstance(pid, int) and pid > 1):
        return
    try:
        killsafe.killpg(pid, signal.SIGKILL)  # T-5900: the one kill path; the helper refuses a pid this process did not start
    except OSError:
        pass


def _reap_group(proc):
    """Wait for the shadow's child, then kill whatever its session still runs, so a process the build left behind never
    writes into the tree the grade runs in (review, T-7026). With waitid the child is waited for without reaping (WNOWAIT),
    so its pid, the group's id, cannot be reused before the kill. A stubbed or non-int pid is never signalled."""
    pid = proc.pid
    if not (isinstance(pid, int) and pid > 1):
        proc.wait()
        return
    if hasattr(os, "waitid"):
        os.waitid(os.P_PID, pid, os.WEXITED | os.WNOWAIT)
        _kill_group(pid)
        proc.wait()
    else:
        proc.wait()
        _kill_group(pid)


def _watch(p, b, main, tip, verify, budget=DEADLINE_S, duty=None, discover=False):
    """The watcher's whole job: start the niced build (run), wait for it, grade it, log the event, drop the throwaway tree.
    budget is the child's deadline (a loopback start's duty share); duty, the launch's open duty record, is closed last."""
    picked = pick() if discover else None
    if picked is not None:
        reason = _server_skip(picked["state"])
        if reason:
            return skip_log(p, b, reason)
        if picked["loopback"]:
            budget, reason, duty = _duty_claim(time.time())
            if reason:
                return skip_log(p, b, reason)
    try:
        return _watch_build(p, b, main, tip, verify, budget, time.time(), loop=duty is not None, picked=picked)
    finally:
        if duty is not None:
            _duty_close(duty, time.time())


def _comparison_base(main, b, tip):
    """Exclude the reference answer and any stacked parent's work. Skip ambiguous histories."""
    from sampo import lanepilot
    base = lanepilot.trunk_base(main, tip)
    if not base:
        return None
    for fork in c.lane_bases(b):
        if fork == tip or not _ancestor(main, fork, tip):
            return None
        forward = _ancestor(main, base, fork)
        if forward is None:
            return None
        if forward:
            base = fork
        elif not _ancestor(main, fork, base):
            return None
    return base


SHADOW_TEMP_PREFIXES = ("shadow-home-", "shadow-T-", "shadow-out-")  # the temp items a shadow run makes (throwaway, home, out)
SHADOW_TEMP_GRACE_S = 2 * (DEADLINE_S + GRADE_S)  # T-7980: a run's items are younger than any build's ceiling, so they stay


def sweep_stale_temps(now=None, held=None):
    """T-7980: remove this user's shadow temp items that runs left behind: owned by this user, older than
    SHADOW_TEMP_GRACE_S, and held open by no process (lanes._held_paths, read here when `held` is None; an unreadable
    table removes nothing). Returns the names removed."""
    from sampo import lanes
    root, now = tempfile.gettempdir(), time.time() if now is None else now
    names = [n for n in os.listdir(root) if n.startswith(SHADOW_TEMP_PREFIXES)]
    if not names:
        return []
    if held is None:
        held = lanes._held_paths()
    if held is None:
        return []
    removed = []
    for n in names:
        path = os.path.join(root, n)
        try:
            st = os.lstat(path)
        except OSError:
            continue
        if st.st_uid != os.getuid() or stat.S_ISLNK(st.st_mode) or now - st.st_mtime < SHADOW_TEMP_GRACE_S:
            continue
        if lanes._holds(held, path):
            continue
        try:
            shutil.rmtree(path) if stat.S_ISDIR(st.st_mode) else os.remove(path)
        except OSError:
            continue
        removed.append(n)
    return removed


def _watch_build(p, b, main, tip, verify, budget, t0, loop=False, picked=None):
    with contextlib.suppress(Exception):  # T-7980: a stale temp item is a leftover, never a reason a shadow does not start
        sweep_stale_temps()
    if picked is None:  # an explicit server state still needs a fresh probe in the watcher
        picked = pick()
    if picked["state"] == "idle" and not _allowed_endpoint(picked.get("url"), picked.get("key_env")):
        return skip_log(p, b, "skipped: local-only mode refused the selected endpoint")
    # loop: the kind launch picked (a loopback start holds a duty record). An idle server of the other kind has no duty record
    # and no budget for it, so the build is skipped, never run (T-8500)
    if picked["state"] == "idle" and picked["loopback"] != loop:
        return skip_log(p, b, "skipped: server changed since launch")
    base = _comparison_base(main, b, tip) if picked["state"] == "idle" else None
    if picked["state"] == "idle":
        from sampo import sandbox
        if not base:
            return skip_log(p, b, "skipped: no independent lane base")
        if not sandbox.available()[0]:
            return skip_log(p, b, "skipped: no sandbox for the comparison tests")
    relay_url, stop = None, None
    if picked["state"] == "idle" and picked["key_env"]:
        # T-10937: the keyed server is reached through the watcher's loopback relay: the key is read here (the watcher
        # is already non-dumpable, launch), rides the relay's upstream leg only, and never enters the build child. A
        # relay that cannot start leaves run()'s keyed skip, logged as such.
        from sampo import models
        try:
            relay_url, stop = relay(picked["url"], models.secret(picked["key_env"]))
        except Exception:  # noqa: BLE001 — a relay that cannot start is the keyed skip, never a watcher crash
            relay_url, stop = None, None
        if not relay_url:
            return skip_log(p, b, KEYED_SKIP)
    # the probe goes through the relay when there is one: it answers with the key, so the box names its model (T-10937)
    probe = [relay_url] if relay_url else ([picked["url"]] if picked["url"] else [])
    served = served_model(probe)  # the name it serves: the child's profile model, and labelled only (never a row's name)
    model = served  # a profile alias is not evidence of the served model
    fd, out = tempfile.mkstemp(prefix="shadow-out-")  # the child's stdout: its tokens events, read after it ends
    try:
        with os.fdopen(fd, "w") as fh:
            if picked["state"] == "idle":
                if why := rules_moved():
                    return skip_log(p, b, f"skipped: {why}")
                verdict = sequential(p, b, model)
                if verdict != "continue":
                    return skip_log(p, b, f"skipped: weekly shadow parity decided ({verdict})")
            proc, why = run(b.id, main, b.tier, verify, picked["state"], rev=base, out=fh, who=picked["who"] or LOCAL_MODEL,
                            key=picked["key_env"], deadline=budget if picked["loopback"] else DEADLINE_S, relay=relay_url,
                            url=picked["url"] if picked["loopback"] else None, served=served)
        if proc is None:
            return skip_log(p, b, why)
        wt = proc.worktree
        try:
            _reap_group(proc)
        finally:
            if stop is not None:
                stop()  # the child is reaped: the relay has served its last request (stop is idempotent)
        try:
            tokens, reason = _child_result(out, getattr(proc, "returncode", None))
            wt, left = _built(wt)  # it looks for a planted pointer before any git runs in the clone
            if left:
                ok, why, rev, overlap, claude = False, left, "", 0.0, None
            elif not tokens:  # T-8197: excluded from agreement. Avoid a reviewer call and a full reference test run.
                ok, why, rev, overlap, claude = False, "no token evidence: " + reason, "", 0.0, None
            elif not model:
                ok, why, rev, overlap, claude = False, "no model evidence", "", 0.0, None
            else:
                ok, why = grade(wt, verify, tip, base=base, reference=main)
                if why and why != "no commit":
                    rev, overlap, claude = "", 0.0, None  # no measured pair on a setup failure
                else:
                    rev = review(b, wt, base)
                    overlap = files_overlap(main, tip, wt, base=base)
                    claude = claude_grade(main, verify, tip)
            data = event_data(task=b.id, cls=f"{b.tier}/{b.type}", model=model, tests_pass=ok, review=rev,
                              wall_s=time.time() - t0, tokens=tokens, files_overlap=overlap,
                              claude_pass=claude, week=week_of(), why=why,
                              claude=claude_side(p, b, tip, t0) if tokens else None)
            data.update(base=base, reference=tip)
            return record(p, data)
        finally:
            _drop(main, wt, proc.home)
    finally:
        if stop is not None:
            stop()  # the skip and failure paths too: the relay never outlives the watcher
        try:
            os.remove(out)
        except OSError:
            pass
