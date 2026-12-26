"""T-10541 (c12 of T-10492): a task uses a connector, with rights its brief narrows.

A brief's `connectors` line names what the task may touch: NAME (every action of that connector), NAME:read, NAME:act or
NAME:send (every action of that access) or NAME:ACTION. What is not on it is refused for the task; what is on it still passes the
connector's rules (perms), the action's mode and the outward stage.

An entry counts for the task only when the person gave it: at their own terminal (sampo connect use), or by their yes to a plan
that shows the line (a plan file may propose one). Until then every call waits for a person, as for a task with no line, since
with an entry the person's allow rules run at once: writing it widens. brief key connectors_ok holds the entries given, and
meta.json holds them again (GIVEN): a brief is a file the code a worker runs can write, meta.json is not, so an entry counts only
when both have it. A lane never adds one; taking one off is free.

An unattended worker (a run's, a pilot's, any claude -p) has nobody to ask, and `sampo mcp` runs its call outside its sandbox: it
may call only what a person gave the very task it was started for (worker_refusal). The PreToolUse hook asks the same (refusal).

Which task calls is read from the checkout the caller runs in, never from an id it passes: the active task of its lane, or of
the main checkout. The rules made for that task then count as they are; another task's id is a claim, and a claim asks a person
(gateway.call trusted=False). As in perms, this is a policy gate and no sandbox: code that can run anything can go round it."""
import os

from sampo import core as c
from sampo.connectors import gateway, perms, registry
from sampo.connectors.registry import ConnectorError

MAX_LINE = 20  # entries on one brief's line
GIVEN = "connector_tasks"  # meta.json: task id -> the entries a person gave it
MAX_GIVEN = 300  # tasks kept there, the newest: one that fell out asks a person again


def parse(entry):
    """(connector, what) of one entry; what is "*", an access word or an action name."""
    name, sep, what = str(entry).strip().partition(":")
    if not registry.NAME.fullmatch(name) or sep and not registry.NAME.fullmatch(what):
        raise ConnectorError(f"a connectors entry is NAME, NAME:read|act|send or NAME:ACTION, not {registry._shown(entry)}")
    return name, what or "*"


def line_of(b):
    """The brief's connectors entries, [(connector, what)]. One that can't be read gives nothing: it narrows to none."""
    raw = b.meta.get("connectors") or []
    out = []
    for entry in (raw if isinstance(raw, list) else str(raw).split(","))[:MAX_LINE]:
        try:
            out.append(parse(entry))
        except ConnectorError:
            continue
    return out


def covers(b, conn, action, given=None):
    """Whether the brief's line lets the task call this action of this connector. given: only by these entries of it (given_to:
    what the person gave); an entry somebody else wrote narrows, and frees nothing."""
    access = conn.declared_action(action).access
    return any(name == conn.name and what in ("*", access, action) and (given is None or _text(name, what) in given)
               for name, what in line_of(b))


def give(meta, tid, entries):
    """Set the entries a person gave this task in the project's meta (the caller holds the lock and saves it); none ends them."""
    rec = {k: v for k, v in (meta.get(GIVEN) or {}).items() if k != tid}
    if entries:
        rec[tid] = list(entries)
    meta[GIVEN] = {k: rec[k] for k in sorted(rec, key=lambda k: (len(k), k))[-MAX_GIVEN:]}
    if not rec:
        del meta[GIVEN]


def given_to(p, b):
    """The entries a person gave this task (at their terminal, or by their yes to a plan that showed them)."""
    ok, rec = b.meta.get("connectors_ok"), c.read_meta(p).get(GIVEN)
    ok = set(ok if isinstance(ok, list) else str(ok or "").split(","))
    return ok & set((rec if isinstance(rec, dict) else {}).get(b.id) or ())


def worker_refusal(p, own, connector, action):
    """Why an unattended worker may not make this call, or "". own: the active task of the checkout it runs in."""
    drive = os.environ.get("FOREMAN_DRIVE_TASK")
    if own is None or drive and own.id != drive:
        return (f"an unattended worker calls a connector only for its own task ({drive or 'none is known'}), and the active task "
                f"here is {own.id if own else 'none'}")
    what = f"{registry._shown(connector)}:{registry._shown(action)}"
    try:
        if covers(own, registry.get(registry.store_path(p), connector), action, given_to(p, own)):
            return ""
    except ConnectorError:
        pass  # one that can't be read was given to nobody
    return (f"no person gave {own.id} {what}, and an unattended worker has nobody to ask: finish without it and say so in the "
            f"report. The user gives it with sampo connect use {own.id} {what}, or by a yes to a plan that names it")


def _texts(v):
    if isinstance(v, dict):
        return [t for k, x in v.items() for t in (str(k), *_texts(x))]
    return [t for x in v for t in _texts(x)] if isinstance(v, list) else [str(v)]


def refusal(p, connector, action, args):
    """The PreToolUse hook's word on a connector_call, or "": judged as an upload is. What the rules, the mode and the outward
    stage say of it is the gateway's (call)."""
    from sampo import kinds
    if not isinstance(connector, str) or not isinstance(action, str) or not isinstance(args, dict):
        return "the guard can't read this connector call: connector and action are names, args is an object"
    if c.read_meta(p).get("sensitive"):
        return "this repo is marked sensitive (sampo sensitive on), so a connector can't send its content off the machine"
    own = own_task(p)
    if c.unattended_worker() and (why := worker_refusal(p, own, connector, action)):
        return why
    if any(registry._holds_secret("arg", t) for t in _texts(args)):
        return "the arguments hold what looks like a secret: a connector takes one by its name in its secret refs, never in a call"
    if own is None or kinds.get(own.type) is None:
        return ""
    try:
        conn = registry.get(registry.store_path(p), connector)
        free = conn.declared_action(action).access != "read" and gateway.mode(conn, action) in ("auto", "notify")
    except ConnectorError:
        return ""  # the server refuses it by name
    return (f"{own.id} is a {own.type} task, so it can't send from here with no yes, and {conn.name}.{action} runs without asking. "
            "A held draft goes out through `sampo connect outbox send ID`, after a person's yes") if free else ""


def _text(name, what):
    return name if what == "*" else f"{name}:{what}"


def plan_problem(entries):
    """What is wrong with the connectors a plan file names for a task, or ""."""
    if perms.in_lane() or c.caller_is_lane() or c.caller_is_builder():
        return f"a lane adds no connector to a plan{c.as_builder()}"
    if not isinstance(entries, list) or len(entries) > MAX_LINE:
        return f"connectors is a list of at most {MAX_LINE} entries"
    try:
        for entry in entries:
            parse(entry)
    except ConnectorError as e:
        return str(e)
    return ""


def propose(b, entries):
    """The connectors line of a plan (sampo task plan --file, checked by plan_problem). It gives nothing by itself: the plan's ask
    shows it, and the person's yes to that plan gives it (hitl._answer_in). The caller saves the brief."""
    b.meta["connectors"] = list(dict.fromkeys(_text(*parse(e)) for e in entries))


def own_task(p):
    """The task whose checkout this process runs in: the active task of its lane, or of the main checkout."""
    return c.active_brief_fast(p, lane=getattr(p, "lane", None))


def call(p, task, connector, action, args, *, timeout=gateway.DEFAULT_TIMEOUT, notifier=None):
    """One call for a task (its id; None: the caller's own task), as the gateway's Result. Refused in a sensitive project, for a
    task whose line does not cover it, and wherever the gateway refuses; held for a person when the task has no line."""
    from sampo import hitl
    from sampo.connectors import cmd
    cmd._load()  # sampo mcp comes here without the connect verb, which is what registers the kinds
    if c.read_meta(p).get("sensitive"):
        return gateway.Result("denied", error="a sensitive project's tasks use no connector")
    own = own_task(p)
    b = own if task is None else c.find_brief(p, task)
    if b is None and task is None:
        return gateway.Result("denied", error="no active task here: a connector is called for a task")
    tid = b.id if b else task
    path, actor = registry.store_path(p), f"task:{tid}"
    lined = b is not None and "connectors" in b.meta
    if c.unattended_worker() and (why := worker_refusal(p, own if own is None or own.id == tid else None, connector, action)):
        return gateway.Result("denied", error=why)
    try:
        conn = registry.get(path, connector)
        if lined and not covers(b, conn, action):
            return gateway.Result("denied", error=f"{conn.name}.{action} is not on {tid}'s connectors line; only the user adds it")
        given = lined and covers(b, conn, action, given_to(p, b))
    except ConnectorError as e:
        return gateway.Result("failed", error=str(e))
    res = gateway.call(path, connector, action, args, actor, notifier=notifier, ledger=gateway._ledger_for(p, actor),
                       timeout=timeout, trusted=given and own is not None and own.id == tid, expected=conn,
                       outward=hitl.outward_mode(p, actor))
    if res.status == "done":
        hitl.outward_passed(p, res, conn, action, tid)
    return res


# ---- sampo connect use T-N [ENTRY...] ---------------------------------------------------------------------------------------

def _use_args(ap):
    ap.add_argument("task", help="the task whose connectors line to show or change")
    ap.add_argument("entries", nargs="*", help="NAME, NAME:read|act|send or NAME:ACTION")
    ap.add_argument("--off", action="store_true", help="take these entries off the line (none named: all of them)")


def _note_given(p, tid, known, off):
    """Put what the person just gave (or somebody took off) in meta.json, beside what they gave before."""
    with c.lock(p.dir):
        meta = c.read_meta(p)
        had = list((meta.get(GIVEN) or {}).get(tid) or [])
        now = [e for e in had if known and e not in known] if off else list(dict.fromkeys(had + known))
        if now == had:
            return
        give(meta, tid, now)
        try:
            c.write_meta(p, meta)
        except OSError:
            if not off:  # taken off by a worker, which can't write meta.json: the brief no longer has it, and both must
                raise


def cmd_use(args, words):
    """Which connectors a task may use. Adding an entry is the person's, in their own terminal: from then on their allow rules for
    the task run without asking. Taking one off is anybody's."""
    from sampo import cli, hitl
    from sampo.connectors import cmd
    ns = cmd.parse("use", words, args, _use_args)
    p = cli.resolve(args, create=False)
    b = c.find_brief(p, ns.task.upper())
    if b is None:
        raise ConnectorError(f"no task {registry._shown(ns.task)}")
    if ns.entries and not ns.off and (why := hitl._person_here(p)):
        raise c.PolicyError(f"only the user gives a task a connector, in their own terminal ({why}); a plan may name one, and their "
                            "yes to that plan gives it", then="name the connector in the task's plan, or leave this call to the user")
    path, known = registry.store_path(p), []
    for entry in ns.entries:
        name, what = parse(entry)
        if not ns.off:
            conn = registry.get(path, name)  # an unknown connector or action is refused by name
            if what != "*" and what not in registry.ACCESS:
                conn.declared_action(what)
        known.append(_text(name, what))
    if known or ns.off:
        def change(rb):
            old, ok = [_text(*e) for e in line_of(rb)], rb.meta.get("connectors_ok") or []
            new = [e for e in old if known and e not in known] if ns.off else list(dict.fromkeys(old + known))
            if len(new) > MAX_LINE:
                raise ConnectorError(f"a task's connectors line holds {MAX_LINE} entries at most")
            for key, value in (("connectors", new), ("connectors_ok", [e for e in new if e in ok or not ns.off and e in known])):
                rb.meta[key] = value
                if not value:
                    del rb.meta[key]
        b, _ = cli.mutate(p, b.id, change, "task_connectors", {"entries": known, "off": ns.off})
        _note_given(p, b.id, known, ns.off)
    line = [_text(*e) for e in line_of(b)]
    cli.out(args, {"task": b.id, "connectors": line}, f"{b.id} may use {', '.join(line)}" if line else f"{b.id} uses no connector")
    return 0


SUBCOMMANDS = {"use": cmd_use}
