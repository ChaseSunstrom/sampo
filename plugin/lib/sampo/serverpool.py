"""T-12796: one queue's workers on several model servers. `sampo run --servers box,desk` (kept with --save) names
models.json profiles that are the user's own servers ("own": true, kind anthropic) with a "slots" count. Each new lane
worker takes a free slot on the first of them that answers and starts with that server's URL, key and model; with none
free it starts as before, on the run's own server. A slot belongs to the worker's process: it is free the moment that
process is gone, whether its run ended well, was killed or took on new code. A server with a price gets no worker: what
runs here is booked as free, so the spending caps would not see it.

Two rules are asked at every start, not once, since both answers can change while a run goes on. A key never travels over
plain http to another machine (models._check_url, asked with the key). A project's work goes to a server on another
machine only when the project is known not to be sensitive (models.project_may_ask, the rule model cards ask too). What
can't be answered is a no. Stdlib only."""
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

from sampo import core as c

PROBE_S = 3.0  # the wait for one answer of a server
VERDICT_S = 60.0  # whether it is up stands this long in this process
DOWN_S = 600.0  # a server whose worker ended with an error gets no other for this long
START_S = 300.0  # a slot taken for a worker that never started is free again after this
_UP = {}  # base url -> (monotonic time, up)
_DOWN = {}  # profile name -> monotonic time until which it gets no worker
_SAID = set()  # why a named server gets no worker, said once per run
# What must not reach the user's own server: the run's login and key are for the run's own server
LOGIN_ENV = ("ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_CUSTOM_HEADERS", "CLAUDE_CODE_OAUTH_TOKEN")
PRIVATE = "this project is sensitive (or its setting can't be read), so its work stays on this machine"


class Refused(RuntimeError):
    """A server was allowed when its slot was taken and is not any more. Not a PolicyError: that would end the whole run,
    and this is one start's: the next try takes no slot there."""


def names(p, args=None):
    """The profile names this run spreads over: --servers, else the kept choice, else none."""
    typed = getattr(args, "servers", None)
    if isinstance(typed, str):
        return [x for x in (s.strip() for s in typed.split(",")) if x and x != "off"]
    kept = c.read_meta(p).get("run_servers")
    return [x for x in kept if isinstance(x, str)] if isinstance(kept, list) else []


def refusal(p, profile):
    """Why this project's worker, with this server's key, may not go to it, or "". Asked again before every use."""
    from sampo import models
    try:
        if models.project_may_ask(p, profile) is not True:
            return PRIVATE
        models._check_url(profile, (profile.get("base_url") or "").rstrip("/"), bool(profile.get("key_env")))
    except models.ModelError as e:
        return c.fit(c.plain(c.redact(str(e))), 200)
    except Exception as e:  # noqa: BLE001 - a rule that can't be asked is a no
        return f"its rules could not be checked ({type(e).__name__})"
    return ""


def profiles(p, wanted):
    """(usable profiles in the order asked, [why another name is not usable])."""
    from sampo import models
    if not wanted:
        return [], []
    try:
        have = models.configured()[1]
    except models.ModelError as e:
        return [], [f"models.json can't be read ({c.fit(c.plain(str(e)), 120)})"]
    good, bad = [], []
    for name in dict.fromkeys(wanted):
        x = have.get(name)
        why = ("no such profile in models.json" if not x else
               "its kind is not anthropic (a claude worker speaks only that)" if x.get("kind") != "anthropic" else
               'it is not marked "own": true' if x.get("own") is not True else
               "it has a price, and a worker's cost there can't be counted" if any((x.get("price") or {}).values()) else
               'it has no "slots" count' if type(x.get("slots")) is not int or x["slots"] < 1 else refusal(p, x))
        if why:
            bad.append(f"{c.fit(c.plain(name), 40)}: {why}")
        else:
            good.append(x)
    return good, bad


def _status(profile, url):
    """The HTTP status one GET of url gets, with the server's own key as the worker sends it: through no proxy, never on to
    where a redirect points, and with a key only to the address the rules just judged (without one the name is asked again)."""
    from sampo import models
    headers = {"anthropic-version": models.ANTHROPIC_VERSION}
    pin = models._check_url(profile, (profile.get("base_url") or "").rstrip("/"), bool(profile.get("key_env")))
    send = models._open_probe
    if key := models.secret(profile["key_env"]) if profile.get("key_env") else "":
        headers["x-api-key"], send = key, models._key_opener(pin).open
    try:
        with send(urllib.request.Request(url, headers=headers), timeout=PROBE_S) as r:
            return r.status
    except urllib.error.HTTPError as e:
        e.close()
        return e.code


def _unfit(profile):
    """Why the server gets no worker now, or "". A 404 or 405 is an answer: not every server lists its models. A redirect
    is refused, also at the path the worker uses: claude may follow one and take the key along, past every rule here."""
    from sampo import models
    base = (profile.get("base_url") or "").rstrip("/")
    try:
        got = _status(profile, base + "/models")
        if got in (401, 403, 429) or got >= 500:
            return f"it answered {got}"
        if 300 <= got < 400 or 300 <= _status(profile, _root(base) + "/v1/messages") < 400:
            return "it answered with a redirect"
    except (models.ModelError, OSError, ValueError, http.client.HTTPException) as e:
        return f"it does not answer ({type(e).__name__})"
    return ""


def up(profile):
    """Whether the server can take a worker: it answered well within the last minute, and no worker failed on it lately."""
    if time.monotonic() < _DOWN.get(c.plain(str(profile.get("name"))), 0.0):
        return False
    base = (profile.get("base_url") or "").rstrip("/")
    seen = _UP.get(base)
    if seen is None or time.monotonic() - seen[0] >= VERDICT_S:
        why = _unfit(profile)
        if why:
            say([f"{c.fit(c.plain(str(profile.get('name'))), 40)}: {why}"])
        seen = _UP[base] = (time.monotonic(), not why)
    return seen[1]


def failed(name):
    """A worker on this server ended with an error: no other one goes there for DOWN_S, whatever a probe says."""
    _DOWN[c.plain(str(name))] = time.monotonic() + DOWN_S


def _folder():
    return os.path.join(c.state_dir(), "server-pool")


def _live(row, now):
    pid, ticks = row.get("pid"), row.get("ticks")
    if type(pid) is not int:  # taken, its worker not started yet
        at = row.get("at")
        return isinstance(at, (int, float)) and 0 <= now - at < START_S
    return bool(ticks) and c.proc_ticks(pid) == ticks  # 0: it had ended before its start time was read


def _change(fn):
    """fn(rows) under the machine's lock. rows is {profile: [live slots]}: what is dead is dropped at each change."""
    path = os.path.join(_folder(), "slots.json")
    os.makedirs(_folder(), exist_ok=True)
    with c.lock(_folder(), timeout=5.0):
        try:
            with open(path, encoding="utf-8") as f:
                got = json.load(f)
        except (OSError, ValueError):
            got = {}
        now = time.time()
        rows = {k: [r for r in v if isinstance(r, dict) and _live(r, now)]
                for k, v in (got.items() if isinstance(got, dict) else ()) if isinstance(v, list)}
        res = fn(rows)
        c.write_atomic(path, json.dumps({k: v for k, v in rows.items() if v}), durable=False)
        return res


def say(bad):
    """Each reason once per run: a project can be marked, or a name start to resolve elsewhere, while the run goes on."""
    for why in bad:
        if why not in _SAID:
            _SAID.add(why)
            print(f"fm run: server left out: {why}", file=sys.stderr, flush=True)


def take(p, args=None):
    """(profile, slot id) for a new worker, or (None, None): the run's own server. Never raises: a pool that can't be read
    is no reason to stop a queue."""
    if getattr(args, "runner", None):  # the fm code worker names its own model
        return None, None
    try:
        good, bad = profiles(p, names(p, args))
    except Exception as e:  # noqa: BLE001 - an unreadable choice or project sends nothing to another server
        good, bad = [], [f"the choice of servers can't be read ({type(e).__name__})"]
    say(bad)
    for x in good:
        if not up(x):
            continue
        slot = uuid.uuid4().hex

        def add(rows, x=x, slot=slot):
            mine = rows.setdefault(x["name"], [])
            if len(mine) >= x["slots"]:
                return False
            mine.append({"id": slot, "at": time.time()})
            return True
        try:
            if _change(add):
                return x, slot
        except (OSError, c.LockTimeout):
            return None, None
    return None, None


def bind(slot, pid):
    """The slot is this process's now, until it ends."""
    if not slot:
        return

    def put(rows):
        for r in (r for v in rows.values() for r in v if r.get("id") == slot):
            r.update(pid=int(pid), ticks=c.proc_ticks(int(pid)))
    try:
        _change(put)
    except (OSError, c.LockTimeout):
        pass  # the unbound slot lapses by itself after START_S


def release(slot):
    """The worker did not start: its slot is free now."""
    if not slot:
        return

    def drop(rows):
        for k in rows:
            rows[k] = [r for r in rows[k] if r.get("id") != slot]
    try:
        _change(drop)
    except (OSError, c.LockTimeout):
        pass


def _straight(env, profile):
    """env with the way to the server straight: the rules judged its own address, so no proxy may stand in between and get
    the key and the work. The host and this machine's names join NO_PROXY and no_proxy (what the user has there stays).
    For a server on this machine the proxies go too; for one elsewhere the worker's own tools may still need them."""
    from sampo import models
    host = urllib.parse.urlsplit(profile.get("base_url") or "").hostname or ""
    had = [x.strip() for k in ("NO_PROXY", "no_proxy") for x in re.split(r"[,\s]+", env.get(k) or "")]
    hosts = [host, f"[{host}]"] if ":" in host else [host]  # an IPv6 address is written both ways
    direct = ",".join(dict.fromkeys(x for x in (*had, "localhost", "127.0.0.1", "[::1]", *hosts) if x))
    env["NO_PROXY"] = env["no_proxy"] = direct
    if models.profile_local(profile):
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
            env.pop(k, None)
            env.pop(k.lower(), None)
    return env


def _root(base):
    return base[:-3] if base.endswith("/v1") else base  # claude appends /v1/messages itself


def worker_env(p, env, profile):
    """env (a worker's, already a copy) pointed at the profile's server, with that server's key and none of the run's.
    Both rules are asked once more right before the key is set: a no raises Refused and this start is asked again."""
    if not profile:
        return env
    from sampo import models
    if why := refusal(p, profile):
        raise Refused(f"no worker on {c.fit(c.plain(str(profile.get('name'))), 40)}: {why}")
    base = (profile.get("base_url") or "").rstrip("/")
    for k in LOGIN_ENV:
        env.pop(k, None)
    env["ANTHROPIC_BASE_URL"] = _root(base)
    env["ANTHROPIC_API_KEY"] = (models.secret(profile["key_env"]) if profile.get("key_env") else "") or "none"
    env["CLAUDE_CODE_DISABLE_1M_CONTEXT"] = "1"
    return _straight(env, profile)


def worker_route(route, tier, profile):
    """The run's model map with this tier on the model the server serves."""
    return {**(route or {}), tier: profile["model"]} if profile and profile.get("model") else route
