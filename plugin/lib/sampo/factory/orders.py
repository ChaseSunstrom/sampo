"""Orders from the Factory to a machine (T-12761): raise or lower a task in the queue, hold or release it, merge its lane, pause
or resume what the machine runs unattended.

The hub keeps the orders and decides who may give one; it never runs anything. The machine asks for its own at each tick, over
the agent's job route (targets.agent_tick: each job runs at most once, and its result is journaled before it is posted). The
machine has the last word: it takes only the orders its owner listed in factory-orders.json in its state folder, and with no
such file it takes none. An order is a fixed `sampo` verb on a task this machine reported, run with no shell; every gate and
audit that the verb has at a terminal stands. An order nobody fetched within TTL is not run later. Stdlib only."""
import fcntl
import json
import logging
import os
import re
import subprocess
import sys
import time
import types

from sampo.factory import authn, authz, orgs
from sampo.factory import store as st
from sampo.factory import targets
from sampo.factory.report import shown_text

log = logging.getLogger("sampo.factory.orders")
MODULE = "orders"
VERSION = 1
SCHEMA = """CREATE TABLE IF NOT EXISTS machine_orders (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    id TEXT NOT NULL UNIQUE,
    org_id TEXT NOT NULL,
    machine_id TEXT NOT NULL,
    action TEXT NOT NULL,
    project TEXT NOT NULL,
    task TEXT NOT NULL,
    member_id TEXT NOT NULL,
    token_id TEXT NOT NULL,
    at REAL NOT NULL,
    state TEXT NOT NULL DEFAULT 'waiting',
    output TEXT NOT NULL DEFAULT '',
    done_at REAL);
CREATE INDEX IF NOT EXISTS machine_orders_machine ON machine_orders (machine_id, state, seq);
CREATE INDEX IF NOT EXISTS machine_orders_org ON machine_orders (org_id, seq);
CREATE INDEX IF NOT EXISTS machine_orders_member ON machine_orders (member_id, at);"""
# {action: (the scope the hub asks for besides the route's deploy:run, the sampo verb; TASK stands for the task's id)}. The scopes
# are ones that every role has had: a token's scopes are fixed when it is issued, so a new one would be in none that is in use
TASK = object()
ACTIONS = {
    "raise": (None, ("task", "set", TASK, "priority=urgent")),
    "lower": (None, ("task", "set", TASK, "priority=normal")),
    "hold": (None, ("task", "block", TASK, "held from the Factory")),
    "release": (None, ("task", "unblock", TASK)),
    "merge": ("orgs:write", ("lane", "merge", TASK)),
    "pause": (None, ("pause", "on")),
    "resume": (None, ()),  # no verb: _go_on lifts the pause that "pause" set, and no other
}
PAUSED_BY = "sampo-factory"  # the session that the record of the Factory's pause names
TTL = 600  # seconds an order waits for its machine: one that was off for longer does not act on what was true then
SHOWN = 50  # the newest orders of an org that the page reads
PER_MEMBER_MINUTE = 30
OUTPUT_MAX = 500
RUN_SECONDS = 60  # one order; a merge runs on by itself (_start_merge)
MERGE_SECONDS = 86400  # a merge whose end was not heard of by then is said to have no answer
LOGS_KEPT, HELD_MAX = 20, 100  # the logs of ended merges, and the held tasks a report names
KIND = "sampo"  # the job kind on the agent's job route
RESULT_PATH = targets.JOBS_PATH + "/{id}/result"
ANONYMOUS = {("POST", targets.JOBS_PATH), ("POST", RESULT_PATH)}  # the member authenticator can't read a machine's token: _machine does

_TASK_ID = re.compile(r"[A-Za-z][A-Za-z0-9]{0,11}-\d{1,9}")


# ---- the hub ----

def ensure_schema(store):
    from sampo.factory import deploy
    store.ensure(MODULE, VERSION, SCHEMA)
    deploy.ensure(store)  # the steps of a deployment ride on this module's routes


def _error(status, code, message):
    return status, {"error": {"code": code, "message": message}}


def _row(r, now):
    """One order as the API shows it. A machine that never fetched it, or never answered, is said as such."""
    from sampo.factory import machines
    oid, machine, name, action, project, task, member, at, state, output, done_at, presence, seen = r
    if presence == "online" and (seen or 0) <= now - machines.ONLINE_WINDOW:
        presence = "offline"  # silent, and nothing has noted it yet
    if at < now - {"waiting": TTL, "sent": TTL * 6, "started": MERGE_SECONDS}.get(state, now):
        state = "not taken" if state == "waiting" else "no answer"
    return {"id": oid, "machine": machine, "machine_name": name or machine, "machine_state": presence or "gone", "action": action, "project": project or None, "task": task or None,
            "by": member, "at": _iso(at), "state": state, "output": output or None, "done_at": _iso(done_at)}


def _iso(at):
    return None if at is None else time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(at))


_SELECT = ("SELECT o.id, o.machine_id, m.name, o.action, o.project, o.task, COALESCE(p.name, o.member_id), o.at, o.state, o.output, o.done_at, m.presence, m.last_seen "
           "FROM machine_orders o LEFT JOIN machines m ON m.id = o.machine_id LEFT JOIN members p ON p.id = o.member_id ")


def _list(ctx, params, body):
    """GET /api/v1/orgs/{org}/orders: the newest SHOWN orders of the org, newest first."""
    now = time.time()
    return 200, {"orders": [_row(r, now) for r in ctx.store.query(_SELECT + "WHERE o.org_id = ? ORDER BY o.seq DESC LIMIT ?", (params["org"], SHOWN))]}


def _folder_name(text):
    """A registered project's or repo's name as core.natural_slug spells the folder it is in."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _project_refusal(store, org, member, project):
    """None when the member's role on the project lets them steer its tasks, else the refusal (T-10617). A machine names a project by
    its folder and six characters of its path (natural_slug), so each project of the org with that name, or with a repo of that
    name, is asked. No such project is registered: it has no roles, and the org's scope alone decides."""
    folder = re.sub(r"-[0-9a-f]{6}$", "", project)
    ids = {i for i, *names in store.query("SELECT p.id, p.name, r.name FROM projects p LEFT JOIN repos r ON r.project_id = p.id WHERE p.org_id = ?", (org,))
           if project == i or {project, folder} & {_folder_name(n) for n in names if n}}
    for pid in sorted(ids):
        refused = orgs.check_project_action(store, types.SimpleNamespace(member_id=member), org, pid, "merge")
        if refused:
            return refused
    return None


def _may_still(store, org, member, token, action, project):
    """Whether whoever gave an order may give it now: the token it came with lives, and the member and their role are what it needs."""
    scopes = {"deploy:run", ACTIONS[action][0] or "deploy:run"}
    return (all(authz._check_actor(store, token, s, org)[0] is None for s in scopes) and authn._ancestry_live(store, token)
            and scopes <= (authn.Members(store).held_scopes(member, org) or frozenset())
            and not (project and _project_refusal(store, org, member, project)))


def _give(ctx, params, body):
    """POST /api/v1/orgs/{org}/machines/{id}/orders {action, project, task}: queue one order for a machine. Its task must be one
    that the machine reported, and the machine must take that order."""
    from sampo.factory import machines
    body = body if isinstance(body, dict) else {}
    org, action, now = params["org"], body.get("action"), time.time()
    if not isinstance(action, str) or action not in ACTIONS:
        return _error(400, "invalid", "action must be one of %s" % ", ".join(ACTIONS))
    scope, verb = ACTIONS[action]
    if scope and not ctx.actor.can(scope, org_id=org):
        return _error(403, "scope_missing", "this token lacks %s for this org" % scope)
    row = ctx.store.query("SELECT report FROM machines WHERE id = ? AND org_id = ? AND presence != 'revoked'", (params["id"], org))
    if not row:
        return _error(404, "not_found", "no such machine in this org")
    report = machines._stored_report(row[0][0])
    if action not in (report.get("orders") or ()):
        return _error(409, "not_taken", "this machine does not take this order: its owner lists the ones it takes in factory-orders.json there")
    project = task = ""
    if TASK in verb:
        project, task = body.get("project"), body.get("task")
        known = {(r.get("project"), r["task"]) for r in report.get("lanes") or ()} | {
            (r.get("project"), r["id"]) for k in ("queue", "held") if k == "queue" or action == "release" for r in report.get(k) or ()}
        if not (isinstance(task, str) and isinstance(project, str) and _TASK_ID.fullmatch(task) and (project, task) in known):
            return _error(404, "not_found", "this machine's last report has no such task")
        refused = _project_refusal(ctx.store, org, ctx.actor.member_id, project)
        if refused:
            return refused
    with ctx.store.tx() as db:
        if db.execute("SELECT COUNT(*) FROM machine_orders WHERE member_id = ? AND at > ?", (ctx.actor.member_id, now - 60)).fetchone()[0] >= PER_MEMBER_MINUTE:
            return _error(429, "rate_limited", "too many orders of this member: wait a minute and try again")
        oid = st.new_id()
        db.execute("INSERT INTO machine_orders (id, org_id, machine_id, action, project, task, member_id, token_id, at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   (oid, org, params["id"], action, project, task, ctx.actor.member_id, ctx.actor.token_id, now))
        ctx.audit("machine.order", params["id"], {"order": oid, "action": action, "project": project, "task": task})
        ctx.emit("machine.order", {"id": oid, "machine": params["id"], "state": "waiting"}, org_id=org)
    return 201, {"order": _row(ctx.store.query(_SELECT + "WHERE o.id = ?", (oid,))[0], now)}


def _machine(ctx):
    """The machine (id, org) whose live token the request carries, else None."""
    from sampo.factory import machines
    try:
        actor = machines.Machines(ctx.store).authenticate(machines._secret(ctx.bearer))
    except machines.Denied:
        return None
    return actor.machine_id, actor.org_id


def _pull(ctx, params, body):
    """POST targets.JOBS_PATH, with a machine's token: its waiting orders as jobs, oldest first. One that was fetched is given
    again until its result is in: the agent's journal keeps it from running twice. Whoever gave an order is asked again here: one who
    left, was given a lower role or signed out since has it withdrawn, or, once it was fetched, not given again."""
    who = _machine(ctx)
    if who is None:
        return _error(401, "unauthorized", "a machine token is required")
    which = ("SELECT id, seq, action, project, task, state, member_id, token_id FROM machine_orders WHERE machine_id = ? AND state IN ('waiting', 'sent') "
             "AND at > ? ORDER BY seq", (who[0], time.time() - TTL))
    from sampo.factory import deploy_jobs
    if not ctx.store.query(*which) and not deploy_jobs.waiting(ctx.store, who[0]):
        return 200, {"jobs": []}  # as at almost every tick: nothing is written
    jobs = []
    with ctx.store.tx() as db:
        for oid, seq, action, project, task, state, member, token in db.execute(*which).fetchall():
            if len(jobs) == targets.MAX_JOBS:
                break
            may = _may_still(ctx.store, who[1], member, token, action, project)
            if may:
                jobs.append({"id": oid, "seq": seq, "op": action, "kind": KIND, "spec": {"project": project, "task": task}})
            if state == "waiting":
                now = "sent" if may else "withdrawn"
                db.execute("UPDATE machine_orders SET state = ?, output = ? WHERE id = ?", (now, "" if may else "whoever gave it may no longer give it", oid))
                if not may:
                    ctx.store.audit("machine:" + who[0], "machine.order.withdrawn", who[0], {"order": oid, "member": member})
                    ctx.emit("machine.order", {"id": oid, "machine": who[0], "state": now}, org_id=who[1])
    if len(jobs) < targets.MAX_JOBS:
        jobs += deploy_jobs.jobs(ctx, *who, targets.MAX_JOBS - len(jobs))
    return 200, {"jobs": jobs}


def _result(ctx, params, body):
    """POST targets.JOBS_PATH/{id}/result {ok, output}: what came of an order. Only the machine it was for can say, and once. A merge
    says {started: true} first, and how it ended when it has (agent_tick)."""
    who = _machine(ctx)
    if who is None:
        return _error(401, "unauthorized", "a machine token is required")
    started = isinstance(body, dict) and body.get("started") is True
    if not started and not (isinstance(body, dict) and isinstance(body.get("ok"), bool)):
        return _error(400, "invalid", "a result needs ok: true or false")
    said = body.get("output")
    said = shown_text(said).strip()[-OUTPUT_MAX:] if isinstance(said, str) else ""
    state = "started" if started else "done" if body["ok"] else "failed"
    with ctx.store.tx() as db:
        if db.execute("UPDATE machine_orders SET state = ?, output = ?, done_at = ? WHERE id = ? AND machine_id = ? AND state IN ('sent', ?)",
                      (state, said, None if started else time.time(), params["id"], who[0], "sent" if started else "started")).rowcount:
            ctx.store.audit("machine:" + who[0], "machine.order.result", who[0], {"order": params["id"], "state": state})
            ctx.emit("machine.order", {"id": params["id"], "machine": who[0], "state": state}, org_id=who[1])
        elif not db.execute("SELECT 1 FROM machine_orders WHERE id = ? AND machine_id = ?", (params["id"], who[0])).fetchone() and (
                started or not _deployed(ctx, who, params["id"], body)):
            return _error(404, "not_found", "no such order for this machine")
    return 200, {"ok": True}


def _deployed(ctx, who, job, body):
    """The same for a step of a deployment, whose log keeps its lines."""
    from sampo.factory import deploy_jobs
    out = body.get("output") if isinstance(body.get("output"), str) else ""
    return deploy_jobs.result(ctx, *who, job, body["ok"], "\n".join(shown_text(line) for line in out[-targets.OUTPUT_TAIL:].splitlines()).strip())


def _budget(store, params, bearer):
    """The agent asks at every tick: counted for its machine, as its reports are, not for the address it shares (api.py limit_key)."""
    from sampo.factory import machines
    rows = store.query("SELECT id FROM machines WHERE token_hash = ? AND presence != 'revoked' AND expires_at > ?",
                       (machines._hash(machines._secret(bearer)), time.time()))
    return "machine:" + rows[0][0] if rows else None


_pull.limit_key = _result.limit_key = _budget


def routes():
    return [("GET", "/api/v1/orgs/{org}/orders", "orgs:read", _list),
            ("POST", "/api/v1/orgs/{org}/machines/{id}/orders", "deploy:run", _give),
            ("POST", targets.JOBS_PATH, None, _pull),
            ("POST", RESULT_PATH, None, _result)]


# ---- the machine ----

ORDERS_NAME = "factory-orders.json"  # the orders this machine takes from its hub, kept by its owner: {"take": ["raise", "lower", …]}


def orders_path():
    from sampo import core
    return os.path.join(core.state_dir(), ORDERS_NAME)


def takes():
    """The orders this machine takes, in ACTIONS' order. No file: none. ValueError for a file that is not one: then none runs."""
    path = orders_path()
    got = targets._owner_list(path, "orders this machine takes")
    if not got:
        return []
    listed = got.get("take")
    if set(got) != {"take"} or not isinstance(listed, list) or not all(isinstance(a, str) and a in ACTIONS for a in listed):
        raise ValueError('%s must be {"take": [...]} with any of %s' % (path, ", ".join(ACTIONS)))
    return [a for a in ACTIONS if a in listed]


def reported():
    """takes() for the report: a file that can't be read is logged, and no order is offered."""
    try:
        return takes()
    except (OSError, ValueError) as e:
        log.warning("factory orders: %s: this machine takes none", e)
        return []


def _argv(job):
    """The command of one order. ValueError for an order this machine does not take, or a project it would not report."""
    from sampo import core
    action, spec = job.get("op"), job.get("spec")
    if not isinstance(action, str) or action not in takes():
        raise ValueError("this machine does not take this order: its owner lists the ones it takes in %s" % orders_path())
    verb, argv = ACTIONS[action][1], [sys.executable, os.path.join(core.PLUGIN_ROOT, "bin", "sampo")]
    if TASK not in verb:
        return [*argv, *verb]
    spec = spec if isinstance(spec, dict) else {}
    task, project = spec.get("task"), spec.get("project")
    if not isinstance(task, str) or not _TASK_ID.fullmatch(task):
        raise ValueError("this order names no task")
    if not any(p.slug == project and not meta.get("sensitive") for p, meta in core.all_projects()):
        raise ValueError("this machine has no such project")
    return [*argv, "-p", project, *(task if w is TASK else w for w in verb)]  # before the verb: `sampo task` takes it nowhere else


def _merges_dir():
    from sampo import core
    return os.path.join(core.state_dir(), "factory-merges")


_started = []  # the merges this process started, until they are reaped (agent_tick)


def _start_merge(job, argv, env):
    """A merge runs its gates for minutes, longer than a tick may take, and a restart of the agent must not end it: it runs in a
    scope of its own beside the agent's unit (core.worker_scope_argv), under _keep, which writes how it ended. A file ID.json says
    that an end is still to be posted (agent_tick); the lock on ID.log is held while anything of the merge runs."""
    from sampo import core
    if not isinstance(job.get("id"), str) or not targets._JOB_ID.fullmatch(job["id"]):
        raise ValueError("this order has no id")
    base = os.path.join(_merges_dir(), job["id"])
    os.makedirs(_merges_dir(), mode=0o700, exist_ok=True)
    plain = core.module_argv("sampo.factory.orders", base + ".json", *argv)
    scoped = core.worker_scope_argv(plain)
    with open(base + ".log", "ab", opener=core.lock_opener) as out:
        fcntl.flock(out.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        core.write_atomic(base + ".json", "{}")
        try:
            _started.append(subprocess.Popen(scoped, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True, env=env))
        except OSError as e:
            os.unlink(base + ".json")
            return targets.Result(False, None, "the merge could not be started: %s" % e)
    said = "the merge has started: how it ends is shown here"
    return targets.Result(None, None, said if scoped != plain else said + ". This machine has no scope for it: a restart of the agent stops it")


def going_on(oid):
    """The result of an order whose merge was started and whose end is still to be posted, for an agent that ended before it had noted
    the start; else None."""
    if os.path.exists(os.path.join(_merges_dir(), oid + ".json")):
        return {"started": True, "output": "the merge has started: how it ends is shown here"}
    return None


def _keep(marker, argv):
    """What runs a merge (_start_merge): it waits for the command and writes its exit code."""
    from sampo import core
    try:
        code = subprocess.run(argv, stdin=subprocess.DEVNULL).returncode
    except OSError as e:
        print(e, flush=True)
        code = 126
    core.write_atomic(marker, json.dumps({"code": code}))


def _end_of(base):
    """How the merge of an order ended, as a result body; None while it runs."""
    from sampo import core

    def code():
        with open(base + ".json", encoding="utf-8") as f:
            return json.load(f).get("code")
    with open(base + ".log", "rb", opener=core.lock_opener) as f:
        got = code()
        if got is None:
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return None
            got = code()  # it may have ended between the two looks
        f.seek(max(0, f.seek(0, os.SEEK_END) - 8000))
        said = targets._tail(targets._secret_masked(f.read().decode("utf-8", "replace")))
    if got is None:
        said += "\nthe merge was cut short here, by a restart or by hand: the lane's stage shows how far it came"
    return {"ok": got == 0, "code": got, "output": said}


def agent_tick(client, snapshot):
    """Post how each merge ended, until the hub has it. Never raises."""
    _started[:] = [p for p in _started if p.poll() is None]
    folder = _merges_dir()
    try:
        names = os.listdir(folder)
    except OSError:
        return  # no merge was ever ordered here
    for oid in sorted(n[:-5] for n in names if n.endswith(".json")):
        base = os.path.join(folder, oid)
        try:
            body = _end_of(base)
            if body is not None:
                if not targets._post_result(client, oid, body):
                    return
                os.unlink(base + ".json")
        except (OSError, ValueError, AttributeError) as e:
            log.warning("factory orders: how the merge of order %s ended can't be read: %s", oid, e)
    try:
        ended = [os.path.join(folder, n) for n in names if n.endswith(".log") and n[:-4] + ".json" not in names]
        for path in sorted(ended, key=os.path.getmtime)[:-LOGS_KEPT]:
            os.unlink(path)
    except OSError as e:
        log.warning("factory orders: old logs of merges stay: %s", e)


def _held_path():
    from sampo import core
    return os.path.join(core.state_dir(), "factory-held.json")  # [[project, task]]: what was held from the Factory


def _load_held():
    try:
        with open(_held_path(), encoding="utf-8") as f:
            got = json.load(f)
    except (OSError, ValueError):
        return []
    return [r for r in got if isinstance(r, list) and len(r) == 2 and all(isinstance(x, str) for x in r)] if isinstance(got, list) else []


def _save_held(rows):
    from sampo import core
    core.write_atomic(_held_path(), json.dumps(rows[-HELD_MAX:]))


def held():
    """The tasks held from the Factory and still blocked, for the report: a held task with no lane is in neither the queue nor the
    lanes, so nothing else would name it to the page that must release it. One that was let go here is forgotten. Never raises."""
    from sampo import core
    rows, out = _load_held(), []
    if not rows:
        return out
    try:
        projects = {p.slug: p for p, meta in core.all_projects() if not meta.get("sensitive")}
        for project, task in rows:
            brief = core.find_brief(projects[project], task) if project in projects else None
            if brief is not None and brief.status == "blocked":
                out.append({"id": task, "title": brief.title, "project": project})
        if len(out) != len(rows):
            _save_held([[r["project"], r["id"]] for r in out])
    except (OSError, ValueError) as e:
        log.warning("factory orders: the held tasks can't be read: %s", e)
    return out


def _pause_is_ours(info):
    """None when nothing is paused here, else whether that pause (core.pause_info) came from the Factory. An emergency stop never did:
    one that an agent sets of its own over the Factory's pause keeps the record it finds (core.set_panic), and is hard."""
    return None if info is None else info["session"] == PAUSED_BY and not info["hard"]


def _go_on():
    """Lift the Factory's own pause and nothing else. The verb that a person types lifts more: their emergency stop, each project's
    own pause and a hold for a reboot."""
    from sampo import core
    info = core.pause_info()
    ours = _pause_is_ours(info)
    if ours is None:
        return targets.Result(False, None, "nothing is paused here")
    if not ours:
        return targets.Result(False, None, "this pause was set at the machine: it is lifted there")
    if core.set_panic(False, expected=info) is None:
        return targets.Result(False, None, "the pause changed at the machine just now: nothing was lifted")
    more = core.panicked() or core.projects_paused()
    return targets.Result(True, 0, "the Factory's pause is lifted" + (": another one, set at the machine, still holds" if more else ""))


def run(job, deadline=None):
    """One order as a targets.Result, whose ok is None for a merge that runs on. ValueError when this machine refuses it; nothing has run then."""
    from sampo import core
    argv, op, kept = _argv(job), job["op"], {k: os.environ[k] for k in core.STATE_NAMES if k in os.environ}
    if op == "merge":
        return _start_merge(job, argv, targets._child_env(kept))
    if op == "resume":
        try:
            return _go_on()
        except (OSError, core.PolicyError) as e:
            return targets.Result(False, None, str(e))
    if op == "pause":
        ours = _pause_is_ours(core.pause_info())
        if ours is not None:
            return targets.Result(True, 0, "it is paused already" if ours else "it is paused already, from the machine itself: it is lifted there")
        kept.update(CLAUDE_CODE_SESSION_ID=PAUSED_BY, FOREMAN_SESSION_ID=PAUSED_BY)  # the pause's record then says whose it is
    left = RUN_SECONDS if deadline is None else min(RUN_SECONDS, deadline - time.monotonic())
    if left <= 0:
        return targets.Result(False, None, "the tick's time is spent: this order was not run")
    code, out = targets._execute(targets.Step(argv, kept, False), left)
    if code == 0 and op in ("hold", "release"):
        row = [job["spec"]["project"], job["spec"]["task"]]
        _save_held([r for r in _load_held() if r != row] + ([row] if op == "hold" else []))
    return targets.Result(code == 0, code, targets._tail(out))


if __name__ == "__main__":
    _keep(sys.argv[1], sys.argv[2:])
