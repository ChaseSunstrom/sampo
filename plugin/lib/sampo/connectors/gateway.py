"""T-10531 (c3 of T-10492): the call gateway, the one door to a connector.

gateway.call runs one action in this order: the rules (perms: deny refuses, a call no rule names asks a person), the
action's mode (off refuses; ask holds the call as pending until a person says yes; notify runs it and then tells; auto runs
it), the call itself in a child process with a timeout (a call past it is killed), and then every result, error and ledger
line redacted: the secret values the call was given are replaced by name-free [REDACTED] text, as are secret-shaped keys and
values. One ledger event is written per call, whatever its outcome. A held call is stored in pending.json next to
connectors.json with its arguments, and only when those hold no secret; answer() runs it after a yes and drops it after a no.

Mode is per action, in the connector's config under mode.ACTION (auto, ask, notify or off); the default is by access: read
auto, act ask, send ask. Messaging kinds opt into a durable draft before delivery. Connector modes are set with sampo connect add
NAME --kind KIND --set mode.ACTION=MODE; their settings page is T-10493's. Who answers a held call (a terminal, a page, a phone) is T-10494's: asker and
notifier are the hooks it plugs into, and the pending store is the queue they read."""
import fcntl
import json
import multiprocessing
import os
import re
import signal
import time
import uuid
from dataclasses import asdict, dataclass, field

from sampo import killsafe

from sampo import core as c
from sampo.connectors import perms, registry
from sampo.connectors.registry import ConnectorError

MODES = ("auto", "ask", "notify", "off")
DEFAULT_MODE = {"read": "auto", "act": "ask", "send": "ask"}
DEFAULT_TIMEOUT = 30.0
MAX_TIMEOUT = 600.0
PENDING = "pending.json"
REDACTED = "[REDACTED]"
_YES = re.compile(r"\b(?:yes|approve|approved)\b", re.I)  # the affirmative words a signed yes may carry (T-12619)


@dataclass
class Result:
    """One call's outcome. status is done, draft (in the outbox), pending (held for a person), denied (its rules or its mode refuse
    it, or a person said no) or failed (refused, timed out, or the kind raised). data is what the kind answered, redacted."""
    status: str
    data: dict = field(default_factory=dict)
    event_id: str = ""
    error: str = ""
    notified: bool = False
    notice: str = ""

    def to_json(self):
        return asdict(self)


def mode(conn, action):
    """The mode of one action of a connector: its config key mode.ACTION, else the default for the action's access."""
    access = conn.declared_action(action).access
    modes = getattr(registry.kind(conn.kind), "send_modes", ()) if access == "send" else ()
    value = str(conn.config.get(f"mode.{action}", "draft" if modes else DEFAULT_MODE[access]))
    if value not in (modes or MODES):
        raise ConnectorError(f"a mode is one of {', '.join(modes or MODES)}, not {registry._shown(value)}")
    return value


def _clean(text, ctx):
    """A string for a result or the ledger: the redactors, then each secret value the call was given, by value."""
    text = c.redact(str(text))
    for value in ctx["secrets"]:
        text = text.replace(value, REDACTED)
    return text


def _scrub(obj, ctx):
    obj = c.redact_obj(obj)

    def walk(x):
        if isinstance(x, str):
            return _clean(x, ctx)
        if isinstance(x, list):
            return [walk(v) for v in x]
        if isinstance(x, dict):
            return {walk(k): walk(v) for k, v in x.items()}
        return x

    return walk(obj)


def _child(conn, action, args, env, out):
    """The kind's call, in the child process: its answer, or the error it raised, goes back up the pipe."""
    try:
        os.setpgid(0, 0)  # its own process group: a timeout can take down whatever the kind started too
    except OSError:
        pass
    try:
        answer = ("ok", registry.kind(conn.kind).call(action, dict(args), dict(conn.config), env))
    except ConnectorError as e:
        answer = ("err", str(e))
    except Exception as e:  # the kind is third-party code: any failure is its result, reported by type
        answer = ("err", f"{conn.name}.{action} raised {type(e).__name__}")
    try:
        out.send(answer)
    except Exception:  # an answer that cannot be pickled is a failure of the call, not a crash of the gateway
        out.send(("err", f"{conn.name}.{action} answered something that could not be sent back"))


def _kill_group(proc):
    """SIGKILL the child's process group: the child leads it (see _child), so its grandchildren go too. A group that is
    gone already is fine. Call it before the child is reaped: until then its pid, which is the group id, is still held.
    ponytail: a grandchild that makes its own session (setsid) escapes this; cgroups would catch it."""
    pid = proc.pid
    if isinstance(pid, int) and pid > 1:
        try:
            killsafe.killpg(pid, signal.SIGKILL)  # the one kill guard: the unreaped child is ours by /proc's ppid
        except OSError:
            pass


def _bounded(conn, action, args, env, timeout):
    """Run the kind's call in a child process and wait `timeout` seconds for it. However the call ends, the child's process
    group is killed, so nothing the kind started in its group keeps running (a process that leaves the group with setsid
    is not reached; see _kill_group); the child is terminated, and killed if it ignores that. A pipe or process the system
    refuses (EAGAIN, EMFILE) is a failed call, not an exception. The child is forked, so the parent should be
    single-threaded (the verbs are): a lock another thread held at the fork can hang the child, and then the timeout is
    what ends it."""
    ctx = multiprocessing.get_context("fork")  # the kinds are registered in this process: the child inherits them
    try:
        rx, tx = ctx.Pipe(duplex=False)
    except OSError as e:
        return ("err", f"{conn.name}.{action} could not start ({e.__class__.__name__}: no pipe)")
    try:
        proc = ctx.Process(target=_child, args=(conn, action, args, env, tx), daemon=True)
        proc.start()
    except OSError as e:
        rx.close()
        tx.close()
        return ("err", f"{conn.name}.{action} could not start ({e.__class__.__name__}: no process)")
    tx.close()
    try:
        if not rx.poll(timeout):
            return ("err", f"timeout: {conn.name}.{action} ran past {timeout:g} s and was stopped")
        try:
            return rx.recv()
        except EOFError:
            return ("err", f"{conn.name}.{action} ended without an answer")
    finally:
        _kill_group(proc)  # first, and before is_alive reaps the child: a call that answered may have left processes running
        if proc.is_alive():
            proc.terminate()
            proc.join(2)
        if proc.is_alive():  # a child that ignores SIGTERM is killed, so nothing outlives its timeout
            proc.kill()
        proc.join(5)
        rx.close()


def pending_path(path):
    return os.path.join(os.path.dirname(path), PENDING)


def _read_pending(path):
    try:
        with open(pending_path(path), encoding="utf-8") as f:
            rows = json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        raise ConnectorError(f"{PENDING} isn't valid JSON; fix or remove {pending_path(path)}") from None
    except OSError as e:
        raise ConnectorError(f"{PENDING} can't be read ({e.__class__.__name__}); fix {pending_path(path)}") from None
    if not isinstance(rows, list) or not all(isinstance(r, dict) and isinstance(r.get("id"), str) for r in rows):
        raise ConnectorError(f"{PENDING} isn't a list of held calls; fix or remove {pending_path(path)}")
    return rows


def _store(path, change):
    """Apply change(rows) to the held calls under the store's lock and write them back. A refusal inside change writes
    nothing; the list it returns is what the caller gets."""
    fd = registry.lock_open(path)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        rows = _read_pending(path)
        out = change(rows)
        try:
            c.write_atomic(pending_path(path), json.dumps(rows, indent=2, sort_keys=True) + "\n", mode=0o600)
        except OSError as e:
            raise ConnectorError(f"{PENDING} can't be written ({e.__class__.__name__}); fix {pending_path(path)}") from None
    finally:
        os.close(fd)
    return out


def pending(path):
    """The calls held for a person, oldest first: id, connector, action, actor and arguments."""
    return _read_pending(path)


def _take(rows, call_id):
    for i, row in enumerate(rows):
        if row["id"] == call_id:
            return rows.pop(i)
    raise ConnectorError(f"no held call with id {call_id!r}; it was answered already or never held")


def _required_env(conn, environ):
    env = conn._known_env(environ)
    for ref in conn.secret_refs:
        if ref not in env:
            raise ConnectorError(f"connector {conn.name!r} needs the secret {ref}, and it is not set")
    return env


def _route(path, connector, action, args, actor, environ, asker, notifier, timeout, ctx, event_id, approved=False,
           trusted=True, expected=None, binding=None, outward=None):
    conn = registry.get(path, connector)
    if expected is not None and conn != expected:
        raise ConnectorError("connector settings changed after validation")
    if not isinstance(args, dict):
        raise ConnectorError(f"the arguments of {conn.name}.{action} are a mapping")
    if isinstance(timeout, bool) or not (isinstance(timeout, (int, float)) and 0 < timeout <= MAX_TIMEOUT):
        raise ConnectorError(f"a timeout is seconds from 0 to {MAX_TIMEOUT:g}, not {registry._shown(timeout)}")
    ctx["mode"] = m = mode(conn, action)
    messaging = conn.declared_action(action).access == "send" and bool(getattr(registry.kind(conn.kind), "send_modes", ()))
    if approved and (messaging or binding is not None):
        review = {"id": event_id, "action": action, "actor": actor, "args": args}
        if not messaging or binding != registry.message_binding(conn, review):
            raise ConnectorError("held message or connector changed; discard it and submit a new request")
    answer = perms.decide(path, conn.name, action, actor, expected=conn)
    if answer == "deny":
        return Result("denied", error=f"connector {conn.name!r} may not {action} for {registry._shown(actor)}: its rules deny it")
    if answer == "allow" and not trusted:  # a caller's claimed identity (the CLI's --as) earns no skip of the human ask
        answer = "ask"
    if m == "off":
        return Result("denied", error=f"{conn.name}.{action} is off: its mode is off, so it never runs")
    if outward is not None and conn.declared_action(action).access != "read":  # T-10554: the outward stage only tightens here
        if outward == "off":
            return Result("denied", error=f"{conn.name}.{action} goes outward, and the outward stage is off (sampo gate explain outward)")
        if outward == "ask" and m != "draft":  # a draft waits for a person as it is
            answer = "ask"
    # A held call must still reject missing secrets and values pasted into
    # its arguments. Read them once after denial checks, without discovery.
    env = _required_env(conn, environ)
    ctx["secrets"] = list(env.values())
    if messaging:
        from sampo.connectors import outbox
        outbox._check_args(conn.declared_action(action), conn.name, action, args)
        outbox._check_values(conn, action, args, env)
    if not approved and (answer == "ask" or m == "ask"):
        if any(registry._holds_secret("arg", str(v)) or any(sec in str(v) for sec in ctx["secrets"])
               for v in list(args.keys()) + list(args.values())):
            raise ConnectorError(f"the arguments of {conn.name}.{action} hold what looks like a secret; a held call stores "
                                 f"none, so give the secret by its name in the connector instead")
        entry = {"id": event_id, "connector": conn.name, "action": action, "actor": actor, "args": dict(args)}
        if messaging:
            entry["binding"] = registry.message_binding(conn, entry)
        _store(path, lambda rows: rows.append(entry))
        try:
            verdict = asker(dict(entry)) if asker is not None else None
        except Exception as e:  # the asker is a delivery hook: its failure leaves the call held, reported by type
            return Result("pending", error=f"the asker failed ({type(e).__name__}); the call stays held: the person types "
                                           f"yes {event_id} in chat, then sampo connect answer {event_id} yes")
        if verdict is None:
            return Result("pending", error=f"{conn.name}.{action} waits for a yes: the person types yes {event_id} in chat, "
                                           f"then sampo connect answer {event_id} yes")
        _store(path, lambda rows: _take(rows, event_id))
        if verdict is False:
            return Result("denied", error="a person said no")
        if perms.decide(path, conn.name, action, actor, expected=conn) == "deny":
            return Result("denied", error="the rules now deny this call")
        env = _required_env(conn, environ)
        ctx["secrets"].extend(env.values())
    conn.checked_action(action, env)
    if messaging:
        # Only a trusted, already allowed auto call can deliver now. A pending yes approves drafting.
        if m != "auto" or approved or answer == "ask":
            rec = outbox.submit(path, connector, action, args, actor, environ, expected=conn, draft_only=True)
            return Result("draft", data={"draft": True, "id": rec["id"]}, event_id=event_id)
        outbox._refuse_in_lane("an auto-mode send is delivered")
    status, value = _bounded(conn, action, args, env, timeout)
    if status == "err":
        return Result("failed", error=_clean(value, ctx))
    if not isinstance(value, dict):
        return Result("failed", error=f"kind {conn.kind} answered {conn.name}.{action} with a {type(value).__name__}, not a mapping")
    data = _scrub(value, ctx)
    failed = not registry.delivery_confirmed(value) if messaging else value.get("ok") is False
    res = Result("failed" if failed else "done", data=data, event_id=event_id)
    if m == "notify":
        res.notice = _clean(f"{conn.name}.{action} {'ran' if res.status == 'done' else 'failed'} for "
                            f"{registry._shown(actor)}", ctx)
        if notifier is not None:
            try:
                notifier(res.notice)
                res.notified = True
            except Exception as e:  # the act ran; only its notice failed
                res.error = f"notice not delivered ({type(e).__name__}); the call itself ran"
    return res


def _ledger_event(connector, action, actor, res, ctx, event_id, kind):
    return {"event": "connector_call", "kind": kind, "call": event_id, "connector": connector, "action": action,
            "actor": actor, "mode": ctx.get("mode"), "status": res.status, "notified": res.notified,
            "error": c.sender_error(res.error, None) if res.error else res.error}  # the caller's own copy keeps the words


def _ledger_write(ledger, event, res):
    """Write one ledger line. A line that cannot be written (a read-only project, a full disk) is said in the result and never
    raised: the call's own outcome stands."""
    try:
        ledger(event)
    except OSError as e:
        res.error = "; ".join(x for x in (res.error, f"ledger not written ({e.__class__.__name__})") if x)


def call(path, connector, action, args, actor, *, environ=None, asker=None, notifier=None, ledger=None,
         timeout=DEFAULT_TIMEOUT, trusted=True, expected=None, outward=None):
    """Run `action` of `connector` for `actor` (role:NAME or task:T-N) with `args` (a mapping). Never raises for a refusal:
    the Result says what happened. ledger, when given, takes one event dict per call (redacted); asker(entry) answers a held
    call at once (True runs it, False drops it, None leaves it pending for answer()); notifier(text) tells a person of a
    notify-mode run. environ maps secret names to values (None reads them from the environment or secrets.env). trusted=False
    says the actor is an unverified claim (the CLI's --as): an allow rule then asks a person instead of running the call.
    expected pins settings validated by the caller. All permission and mode checks still apply. outward: the mode of the
    project's outward stage (hitl.outward_mode), which can hold or refuse a call that acts or sends, never free one."""
    event_id, ctx = uuid.uuid4().hex[:12], {"mode": None, "secrets": []}
    try:
        res = _route(path, connector, action, args, actor, environ, asker, notifier, timeout, ctx, event_id,
                     trusted=trusted, expected=expected, outward=outward)
    except ConnectorError as e:
        res = Result("failed", error=_clean(e, ctx))
    res.event_id, res.error, res.notice = event_id, _clean(res.error, ctx), _clean(res.notice, ctx)
    if ledger is not None:
        _ledger_write(ledger, _scrub(_ledger_event(connector, action, actor, res, ctx, event_id, "call"), ctx), res)
    return res


def _signed_yes(p, call_id):
    """T-12619: whether the user's own yes to this held call is on the ledger. True only when a genuine prompt of the user's
    (core.genuine_prompts: MAC-signed by the prompt hook, not headless) has one sentence that names call_id and an
    affirmative word, with no question mark, no negation, at most hitl.PLAIN_MAX characters and a ts within hitl.GRANT_TTL.
    The agent cannot type that line itself: it has no signed prompt, so a yes it writes does not verify."""
    from sampo import hitl
    want = str(call_id).lower()
    try:
        prompts = c.genuine_prompts(p)
    except OSError:  # an unreadable ledger proves no yes: the call stays held, refused by name, not a traceback
        return False
    for e in reversed(prompts):  # newest first
        data = e.get("data") or {}
        text, flag = data.get("text"), data.get("headless")
        if not isinstance(text, str) or flag is True:
            continue
        norm = " ".join(text.split())
        if len(norm) > hitl.PLAIN_MAX or "?" in norm or hitl._NEGATION.search(norm):
            continue
        if not any(re.search(rf"\b{re.escape(want)}\b", s) and _YES.search(s) for s in hitl._sentences(text)):
            continue
        at = c.parse_ts(e.get("ts"))
        if at is None or time.time() - at.timestamp() > hitl.GRANT_TTL:
            continue
        return True
    return False


def answer(path, call_id, yes, *, environ=None, notifier=None, ledger=None, timeout=DEFAULT_TIMEOUT, person=None):
    """A person's answer to a held call: yes runs it (its rules still apply: a deny refuses), no drops it. A held call is
    answered once; a second answer, or an unknown id, is a failure. A yes is a person's grant, so a lane cannot give one,
    and a yes runs only when person() (a callable returning True when the person's own signed yes names this call, see
    _signed_yes) confirms it. No person means refused: a yes with no proof of the person is never a grant (T-12619)."""
    ctx, held = {"mode": None, "secrets": []}, {"connector": "", "action": "", "actor": ""}
    try:
        if yes:
            perms.guard_grant("allow")
            if person is None or not person():
                raise ConnectorError("a yes must come from a person: type it yourself, naming this call's id, "
                                     "so the held call can run; the call stays held")
        entry = _store(path, lambda rows: _take(rows, call_id))
        held = {"connector": entry["connector"], "action": entry["action"], "actor": entry["actor"]}
        if not yes:
            res = Result("denied", error="a person said no")
        else:
            try:
                res = _route(path, entry["connector"], entry["action"], entry["args"], entry["actor"], environ, None,
                             notifier, timeout, ctx, call_id, approved=True, binding=entry.get("binding"))
            except ConnectorError:  # refused before it ran (a missing secret): the yes did not run it, so it stays held
                _store(path, lambda rows: rows.append(entry))
                raise
    except ConnectorError as e:
        res = Result("failed", error=_clean(e, ctx))
    res.event_id, res.error = call_id, _clean(res.error, ctx)
    if ledger is not None:
        _ledger_write(ledger, _scrub(_ledger_event(held["connector"], held["action"], held["actor"], res, ctx, call_id,
                                                   "answer"), ctx), res)
    return res


# ---- sampo connect call | answer | pending -----------------------------------------------------------------------------
# The verbs go through cmd's parser (so --json and -p work after them). Each call writes its ledger event to the project's
# ledger; a notify-mode notice is printed under the result, since a verb has no other channel for it.

def _ledger_for(p, actor):
    task = actor[len("task:"):] if isinstance(actor, str) and actor.startswith("task:") else None
    return lambda ev: c.log_event(p, "connector_call", task=task, data=ev)


def _pairs(words):
    out = {}
    for w in words:
        key, sep, value = w.partition("=")
        if not sep or not key:
            raise ConnectorError(f"an argument is KEY=VALUE, not {registry._shown(w)}")
        out[key] = value
    return out


def _call_args(ap):
    ap.add_argument("name")
    ap.add_argument("action")
    ap.add_argument("--as", dest="actor", required=True, help="the caller: role:NAME or task:T-N")
    ap.add_argument("--arg", dest="pairs", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help=f"seconds, up to {MAX_TIMEOUT:g}")


def _report(args, res, verb, subject):
    from sampo import cli
    data = res.to_json()
    lines = [f"{res.status}: {c.plain(verb)} {c.plain(subject)}"]
    if res.status == "draft":
        lines.append(f"Held as {res.data['id']}. Review with sampo connect outbox list.")
    if res.error:
        lines.append(c.plain(res.error))
    if res.notice:
        lines.append(f"notice: {c.plain(res.notice)}")
    cli.out(args, data, "\n".join(lines))
    return 0 if res.status in ("done", "pending", "draft") else 1


def cmd_call(args, words):
    from sampo.connectors import cmd, taskuse
    from sampo import cli, hitl
    ns = cmd.parse("call", words, args, _call_args)
    p = cli.resolve(args)
    path = registry.store_path(p)
    notices = []
    if perms.TASK.fullmatch(ns.actor):  # T-10541: a task calls what its brief's connectors line names
        res = taskuse.call(p, ns.actor[len("task:"):], ns.name, ns.action, _pairs(ns.pairs), timeout=ns.timeout, notifier=notices.append)
    else:
        res = call(path, ns.name, ns.action, _pairs(ns.pairs), ns.actor, notifier=notices.append,
                   ledger=_ledger_for(p, ns.actor), timeout=ns.timeout, trusted=False,  # --as is a claim, not a verified identity
                   outward=hitl.outward_mode(p, ns.actor))
        if res.status == "done":
            hitl.outward_passed(p, res, registry.get(path, ns.name), ns.action)
    res.notice = " ".join(notices)
    return _report(args, res, "call", f"{ns.name}.{ns.action}")


def _answer_args(ap):
    ap.add_argument("call_id", help="the held call's id, from sampo connect pending")
    ap.add_argument("choice", choices=("yes", "no"))
    ap.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help=f"seconds, up to {MAX_TIMEOUT:g}")


def cmd_answer(args, words):
    from sampo.connectors import cmd
    from sampo import cli
    ns = cmd.parse("answer", words, args, _answer_args)
    p = cli.resolve(args)
    path = registry.store_path(p)
    res = answer(path, ns.call_id, ns.choice == "yes", ledger=_ledger_for(p, None), timeout=ns.timeout,
                 person=lambda: _signed_yes(p, ns.call_id))
    return _report(args, res, "answer", f"{ns.call_id} {ns.choice}")


def cmd_pending(args, words):
    from sampo.connectors import cmd
    from sampo import cli
    cmd.parse("pending", words, args, None)
    rows = pending(registry.store_path(cli.resolve(args)))
    lines = [f"{c.plain(r['id'])}: {c.plain(r['connector'])}.{c.plain(r['action'])} for {c.plain(r['actor'])}"
             for r in rows] \
        or ["no held calls"]
    cli.out(args, {"pending": rows}, "\n".join(lines))
    return 0


SUBCOMMANDS = {"call": cmd_call, "answer": cmd_answer, "pending": cmd_pending}
