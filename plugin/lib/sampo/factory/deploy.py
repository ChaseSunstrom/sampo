"""Sampo Factory deployments (T-10511): environments per project, the gate, the status state machine, rollback and logs.

Stdlib only. The tables live in the Factory store under the "deploy" module (schema version 1). Every row is keyed by
its org: environments by (org, project, name), deployments carry org and are only ever read or written through it, so a
path naming another org cannot reach a row. Whether a project id exists in the org is the orgs module's check, not this.

A deploy walks queued -> gating -> building -> deploying -> live, or ends failed (a red gate fails it before build).
Only one deploy is in flight per environment (queued, gating, building or deploying); a second one is refused.

A rollback walks queued -> deploying -> live through Runner.rollback. It does not run the gate or the build, because the
old ref was live. Its target is the newest live ref older than the serving one that no rollback has taken out of
service since (a ref rolled back stays out until a new deploy of it goes live). The serving row moves to rolled_back only
after the rollback is live, so a failed rollback leaves the current deploy serving.

The serving ref of an environment is its newest live row. Older live rows stay live as history, because
live -> rolled_back is the only move out of live.

A pipeline that raises (an interrupt, a bug) moves its in-flight row to failed before the exception continues, so no
row is left blocking its environment. An operator can also abandon a stuck row (abandon()); that asserts the old runner
is gone. Event listeners cannot abort a deploy: their errors are logged, not raised.

Every move is audited (one row per move) and emitted as deploy.updated; a move into live, failed or rolled_back also
emits deploy.finished. The runner is any object with build(spec), deploy(spec) and rollback(spec), each returning log
text, and logs(spec, since) for live tailing (not used by the pipeline: the stored log is the record). spec is
{"org", "project", "env", "kind", "target", "ref"}."""
import contextlib
import logging
import re
import sqlite3

from sampo.factory import store as st
from sampo.factory.targets import agent_tick  # noqa: F401  (T-10517: the machine agent's "deploy" hook runs queued jobs)

MODULE = "deploy"
VERSION = 1
KINDS = ("docker", "compose", "systemd")
STATUSES = ("queued", "gating", "building", "deploying", "live", "failed", "rolled_back")
IN_FLIGHT = ("queued", "gating", "building", "deploying")
FINISHED = ("live", "failed", "rolled_back")
MOVES = {
    "queued": ("gating", "deploying"),
    "gating": ("building", "failed"),
    "building": ("deploying", "failed"),
    "deploying": ("live", "failed"),
    "live": ("rolled_back",),
}
LOG_SHOWN = 2000  # the end of a log that the list of deployments carries; the logs route has all of it
LOG_CAP = 1000000  # characters kept per deployment log; the newest text is kept

_SQL = """CREATE TABLE environments (
    org TEXT NOT NULL, project TEXT NOT NULL, name TEXT NOT NULL,
    target_kind TEXT NOT NULL CHECK (target_kind IN ('docker', 'compose', 'systemd')),
    target_ref TEXT NOT NULL, PRIMARY KEY (org, project, name));
CREATE TABLE deployments (
    id TEXT PRIMARY KEY, org TEXT NOT NULL, project TEXT NOT NULL, env TEXT NOT NULL, ref TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('queued', 'gating', 'building', 'deploying', 'live', 'failed', 'rolled_back')),
    gate TEXT NOT NULL DEFAULT '', log TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (org, project, env) REFERENCES environments (org, project, name));
CREATE INDEX deployments_env ON deployments (org, project, env);"""

_log = logging.getLogger(__name__)


JOBS_SQL = """CREATE TABLE IF NOT EXISTS environment_machines (
    org TEXT NOT NULL,
    project TEXT NOT NULL,
    env TEXT NOT NULL,
    machine_id TEXT NOT NULL,
    target TEXT NOT NULL,
    PRIMARY KEY (org, project, env),
    UNIQUE (machine_id, target));
CREATE TABLE IF NOT EXISTS machine_deployments (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    id TEXT NOT NULL UNIQUE,
    org TEXT NOT NULL,
    machine_id TEXT NOT NULL,
    target TEXT NOT NULL,
    replaces TEXT NOT NULL DEFAULT '',
    given TEXT NOT NULL DEFAULT '',
    member_id TEXT NOT NULL,
    token_id TEXT NOT NULL,
    at REAL NOT NULL,
    moved_at REAL NOT NULL);
CREATE INDEX IF NOT EXISTS machine_deployments_machine ON machine_deployments (machine_id, seq);"""


class DeployError(Exception):
    pass


class NotFound(DeployError):
    pass


class Taken(DeployError):
    """The target of a machine serves another environment (deploy_jobs.bind)."""


class NotLive(DeployError):
    """A rollback was asked for a deployment that no longer serves."""


def _ensure(store):
    store.ensure(MODULE, VERSION, _SQL)
    store.ensure("deploy_jobs", 1, JOBS_SQL)  # the environments that belong to a machine, and what runs there (T-12211)


def ensure(store):
    """The environments and deployments tables, for a caller that serves the routes (web.py)."""
    _ensure(store)


# A name, ref or target goes to a runner's argv, so it must not look like a flag or carry whitespace or control bytes:
# no leading "-" (--privileged, -v), no spaces, no ";" or quotes. Letters, digits and . _ / : @ + - only.
_SAFE = re.compile(r"[A-Za-z0-9/][A-Za-z0-9._/:@+-]{0,199}\Z")


def _text(value, what):
    if not isinstance(value, str) or not _SAFE.match(value):
        raise DeployError("%s must be 1-200 characters of letters, digits and . _ / : @ + - (no leading '-'): %r"
                          % (what, value))
    return value


def _clean(text):
    """Log text as stored: bytes decoded, anything else made a string, and secret assignments redacted (the same
    rule the evidence and gate records use, T-6300). Output is shown to anyone who can read the deployment."""
    from sampo.core import redact  # lazy: the factory's store and schema stay importable without the whole core
    if isinstance(text, bytes):
        text = text.decode("utf-8", "replace")
    elif not isinstance(text, str):
        text = "" if text is None else str(text)
    return redact(text)


def _rollback_target(history, current_id, current_ref):
    """history: (id, ref, status) newest first. The newest live ref older than the serving row that no rollback has
    taken out of service since. A ref whose newer row was rolled back stays out until a new deploy of it goes live."""
    burned, past = set(), False
    for rid, ref, status in history:
        if rid == current_id:
            past = True
            continue
        if not past:
            if status == "rolled_back":
                burned.add(ref)
            continue
        if status == "live" and ref != current_ref and ref not in burned:
            return ref
        if status == "rolled_back":
            burned.add(ref)
    return None


def create_environment(store, org, project, name, target_kind, target_ref, actor="system"):
    """Add an environment to a project of an org. target_kind is docker, compose or systemd; target_ref names the thing
    on the machine that the runner acts on (a container, a compose file, a unit)."""
    _ensure(store)
    org, project = _text(org, "org"), _text(project, "project")
    name, target_ref = _text(name, "environment"), _text(target_ref, "target_ref")
    if any(part == ".." for part in target_ref.split("/")):
        raise DeployError("target_ref may not climb out of its path with '..': %r" % target_ref)
    if target_kind not in KINDS:
        raise DeployError("target_kind must be one of %s: %r" % (", ".join(KINDS), target_kind))
    try:
        with store.tx() as db:
            db.execute("INSERT INTO environments (org, project, name, target_kind, target_ref) VALUES (?, ?, ?, ?, ?)",
                       (org, project, name, target_kind, target_ref))
            store.audit(actor, "deploy.environment", "%s/%s/%s" % (org, project, name),
                        {"kind": target_kind, "target": target_ref})
    except sqlite3.IntegrityError as e:
        raise DeployError("environment %s/%s/%s already exists" % (org, project, name)) from e


class Deployer:
    def __init__(self, store, runner, gate=None, emit=None):
        """gate(project, env, ref) -> (ok, reasons): a red gate fails the deploy before any build. None means no gate.
        emit(event_type, data) receives deploy.updated and deploy.finished; its errors are logged, never raised."""
        _ensure(store)
        self.store = store
        self.runner = runner
        self.gate = gate
        self.emit = emit
        # ponytail: in-process registry of runs, the only runner this Deployer can see; a deploy in another process
        # needs a heartbeat on the row, upgrade when the API and the pipeline split into processes.
        self._running = set()

    # -- rows -----------------------------------------------------------------------------------------------------

    def get(self, org, dep_id):
        """One deployment of org. Another org's id answers NotFound, the same as a missing one."""
        rows = self.store.query("SELECT id, org, project, env, ref, status, gate, log FROM deployments "
                                "WHERE id = ? AND org = ?", (dep_id, org))
        if not rows:
            raise NotFound("no deployment %s" % dep_id)
        keys = ("id", "org", "project", "env", "ref", "status", "gate", "log")
        return dict(zip(keys, rows[0]))

    def _spec(self, dep):
        rows = self.store.query("SELECT target_kind, target_ref FROM environments "
                                "WHERE org = ? AND project = ? AND name = ?", (dep["org"], dep["project"], dep["env"]))
        if not rows:
            raise NotFound("no environment %s/%s/%s" % (dep["org"], dep["project"], dep["env"]))
        kind, target = rows[0]
        return {"org": dep["org"], "project": dep["project"], "env": dep["env"], "kind": kind, "target": target,
                "ref": dep["ref"]}

    def _emit(self, kind, data):
        if self.emit is None:
            return
        try:
            self.emit(kind, data)
        except Exception:  # events are best effort: the audit rows are the record, and a listener cannot stop a deploy
            _log.warning("deploy event listener failed for %s", kind, exc_info=True)

    def _append_log(self, dep_id, text):
        text = _clean(text)
        if text:
            with self.store.tx() as db:
                db.execute("UPDATE deployments SET log = substr(log || ?, -?) WHERE id = ?", (text, LOG_CAP, dep_id))

    # -- moves ----------------------------------------------------------------------------------------------------

    def move(self, dep_id, to, actor="system"):
        """Move a deployment to a new status. Only the MOVES pairs are allowed; anything else raises DeployError and
        changes nothing. Internal: the API reaches a deployment only through get(), logs(), abandon() and the pipeline."""
        if to not in STATUSES:
            raise DeployError("unknown status %r" % (to,))
        with self.store.tx() as db:
            rows = db.execute("SELECT status FROM deployments WHERE id = ?", (dep_id,)).fetchall()
            if not rows:
                raise NotFound("no deployment %s" % dep_id)
            frm = rows[0][0]
            if to not in MOVES.get(frm, ()):
                raise DeployError("%s -> %s is not a move" % (frm, to))
            db.execute("UPDATE deployments SET status = ? WHERE id = ?", (to, dep_id))
            self.store.audit(actor, "deploy.move", dep_id, {"from": frm, "to": to})
        self._emit("deploy.updated", {"id": dep_id, "from": frm, "to": to})
        if to in FINISHED:
            self._emit("deploy.finished", {"id": dep_id, "status": to})

    def _abandon_row(self, dep_id, actor, reason):
        """Move an in-flight row to failed, if it is still in flight. Returns the status it had, or None."""
        with self.store.tx() as db:
            rows = db.execute("SELECT status FROM deployments WHERE id = ?", (dep_id,)).fetchall()
            if not rows or rows[0][0] not in IN_FLIGHT:
                return None
            frm = rows[0][0]
            db.execute("UPDATE deployments SET status = 'failed' WHERE id = ?", (dep_id,))
            self.store.audit(actor, "deploy.move", dep_id, {"from": frm, "to": "failed", "reason": reason})
        self._emit("deploy.updated", {"id": dep_id, "from": frm, "to": "failed"})
        self._emit("deploy.finished", {"id": dep_id, "status": "failed"})
        return frm

    @contextlib.contextmanager
    def _settled(self, dep_id, actor):
        """A pipeline that raises leaves no row in flight: the row is failed, then the exception goes on."""
        try:
            yield
        except BaseException:
            self._abandon_row(dep_id, actor, "interrupted")
            raise

    def abandon(self, org, dep_id, actor="system"):
        """Fail an in-flight deploy of org by hand: the way out of a row a crash left behind. Only do this when the
        old runner is gone, or it may still be deploying."""
        self.get(org, dep_id)  # NotFound for another org's id
        if dep_id in self._running:
            raise DeployError("%s is still deploying in this process; its runner has not stopped" % dep_id)
        if self._abandon_row(dep_id, actor, "abandoned") is None:
            raise DeployError("%s is not in flight, so there is nothing to abandon" % dep_id)
        return dep_id

    def create(self, org, project, env, ref, actor="system"):
        """A queued deployment of ref to an existing environment of org. Nothing runs until run() or deploy()."""
        org, project = _text(org, "org"), _text(project, "project")
        env, ref = _text(env, "environment"), _text(ref, "ref")
        dep_id = st.new_id()
        with self.store.tx() as db:
            if not db.execute("SELECT 1 FROM environments WHERE org = ? AND project = ? AND name = ?",
                              (org, project, env)).fetchall():
                raise NotFound("no environment %s/%s/%s" % (org, project, env))
            # one deploy at a time per environment: creation order is then the order runs go live, so the newest live
            # row is the one serving.
            busy = db.execute("SELECT id FROM deployments WHERE org = ? AND project = ? AND env = ? AND status IN (%s)"
                              % ", ".join("?" * len(IN_FLIGHT)), (org, project, env) + IN_FLIGHT).fetchall()
            if busy:
                raise DeployError("a deploy of %s/%s/%s is already in flight (%s)" % (org, project, env, busy[0][0]))
            db.execute("INSERT INTO deployments (id, org, project, env, ref, status) VALUES (?, ?, ?, ?, ?, 'queued')",
                       (dep_id, org, project, env, ref))
            self.store.audit(actor, "deploy.create", dep_id,
                             {"org": org, "project": project, "env": env, "ref": ref})
        return dep_id

    # -- pipeline -------------------------------------------------------------------------------------------------

    def _run_step(self, dep_id, method, spec, to, actor):
        """Run one runner method, log its output, and move to `to`; a runner error moves the deploy to failed."""
        try:
            out = getattr(self.runner, method)(spec)
        except Exception as e:  # the runner's own failure, recorded in the log, not raised past the deploy
            self._append_log(dep_id, "%s failed: %s\n" % (method, e))
            self.move(dep_id, "failed", actor)
            return False
        self._append_log(dep_id, out or "")
        self.move(dep_id, to, actor)
        return True

    def run(self, dep_id, org, actor="system"):
        """Drive a queued deployment of org through gate, build and deploy to live or failed."""
        self._running.add(dep_id)
        try:
            with self._settled(dep_id, actor):
                return self._drive(dep_id, org, actor)
        finally:
            self._running.discard(dep_id)

    def _drive(self, dep_id, org, actor):
        dep = self.get(org, dep_id)
        spec = self._spec(dep)
        self.move(dep_id, "gating", actor)
        if self.gate is not None:
            try:
                ok, reasons = self.gate(dep["project"], dep["env"], dep["ref"])
            except Exception as e:  # a gate that cannot answer fails closed
                ok, reasons = False, ["gate error: %s" % e]
            if isinstance(reasons, (list, tuple)):
                reasons = list(reasons)
            else:  # a single reason, or a falsy non-answer (None, False, "") that reads as no reasons
                reasons = [reasons] if reasons else []
            gate_text = "ok" if ok else ("; ".join(str(r) for r in reasons) or "red")
        else:
            ok, gate_text = True, "no gate"
        with self.store.tx() as db:
            db.execute("UPDATE deployments SET gate = ? WHERE id = ?", (_clean(gate_text), dep_id))
        if not ok:
            self.move(dep_id, "failed", actor)
            return "failed"
        self.move(dep_id, "building", actor)
        if not self._run_step(dep_id, "build", spec, "deploying", actor):
            return "failed"
        if not self._run_step(dep_id, "deploy", spec, "live", actor):
            return "failed"
        return "live"

    def deploy(self, org, project, env, ref, actor="system"):
        dep_id = self.create(org, project, env, ref, actor)
        self.run(dep_id, org, actor)
        return dep_id

    def back_to(self, org, project, env, shown=None):
        """(the id of the deployment that serves, the ref a rollback of it puts back). `shown` is the deployment the caller was
        looking at: when another one serves by now, nothing is rolled back (NotLive). Call it in the transaction that creates
        the rollback."""
        history = self.store.query("SELECT id, ref, status FROM deployments "
                                   "WHERE org = ? AND project = ? AND env = ? ORDER BY rowid DESC", (org, project, env))
        current = next((r for r in history if r[2] == "live"), None)
        if shown is not None and (current is None or current[0] != shown):
            raise NotLive("this deployment is no longer the live one of %s/%s: refresh and look again" % (project, env))
        if current is None:
            raise NotFound("nothing is live in %s/%s/%s" % (org, project, env))
        target = _rollback_target(history, current[0], current[1])
        if target is None:
            raise DeployError("no earlier live ref in %s/%s/%s to roll back to" % (org, project, env))
        return current[0], target

    def rollback(self, org, project, env, actor="system", shown=None):
        """Redeploy the rollback target of an environment of org, then move the serving row to rolled_back (back_to)."""
        # read the history and create the rollback in one transaction, so a concurrent deploy or rollback cannot slip
        # between them (create refuses while another deploy is in flight)
        with self.store.tx():
            current_id, target = self.back_to(org, project, env, shown)
            dep_id = self.create(org, project, env, target, actor)
        with self._settled(dep_id, actor):
            self.move(dep_id, "deploying", actor)
            spec = self._spec(self.get(org, dep_id))
            if not self._run_step(dep_id, "rollback", spec, "live", actor):
                return dep_id
            self.move(current_id, "rolled_back", actor)
        return dep_id

    # -- logs -----------------------------------------------------------------------------------------------------

    def logs(self, org, dep_id, since=0):
        """The deployment's log from character offset `since`: (text, next_offset). Read again with next_offset. The
        log keeps its newest LOG_CAP characters, so an offset from before the cut reads from the start."""
        if not isinstance(since, int) or isinstance(since, bool) or since < 0:
            raise DeployError("since must be an offset >= 0: %r" % (since,))
        log = self.get(org, dep_id)["log"]
        return log[since:], len(log)


# -- HTTP routes: the T-6407 interface, (method, pattern, scope, handler(ctx, params, body)) -------------------------

_ENV = "/api/v1/orgs/{org}/projects/{project}/environments"
_DEP = "/api/v1/orgs/{org}/projects/{project}/deployments"


def _error(status, code, message):
    return status, {"error": {"code": code, "message": message}}


def _unavailable(runner):
    """Writes need a runner (and a deploy needs a gate, see routes). A deploy with no gate would go live unchecked."""
    if runner is None:
        return _error(503, "no_runner", "this hub has no deploy runner")
    return _error(503, "no_gate", "this hub has no deploy gate: a deploy is refused without one")


def _guard(fn):
    """Map the module's errors onto the API's error shape."""
    try:
        return fn()
    except NotFound as e:
        return _error(404, "not_found", str(e))
    except NotLive as e:
        return _error(409, "not_live", str(e))
    except Taken as e:
        return _error(409, "target_taken", str(e))
    except DeployError as e:
        return _error(400, "invalid", str(e))


def routes(runner=None, gate=None):
    """The deploy routes. Scopes are checked by the router before a handler runs; every handler takes the org from
    the path and passes it down, so no lookup crosses orgs. Without a runner the write routes answer 503; deploys
    also need a gate. Rollback needs only the runner: it runs no gate."""

    def writer(ctx):
        return Deployer(ctx.store, runner, gate=gate, emit=ctx.emit)

    def create_env(ctx, params, body):
        body = body if isinstance(body, dict) else {}

        def go():
            if body.get("machine") is not None:  # T-12211: it belongs to a machine and to a target of that machine's own list
                from sampo.factory import deploy_jobs
                kind = deploy_jobs.bind(ctx.store, params["org"], params["project"], body.get("name"), body["machine"], body.get("target_ref"),
                                        ctx.actor.member_id)
                return 201, {"name": body.get("name"), "target_kind": kind, "machine": body["machine"]}
            create_environment(ctx.store, params["org"], params["project"], body.get("name"),
                               body.get("target_kind"), body.get("target_ref"), actor=ctx.actor.member_id)
            return 201, {"name": body.get("name"), "target_kind": body.get("target_kind")}
        return _guard(go)

    def list_envs(ctx, params, body):
        rows = ctx.store.query("SELECT name, target_kind, target_ref FROM environments "
                               "WHERE org = ? AND project = ? ORDER BY name", (params["org"], params["project"]))
        return 200, {"environments": [{"name": n, "target_kind": k, "target_ref": t} for n, k, t in rows]}

    def on_machine(ctx, params, body):
        """T-12211: whether this environment belongs to a machine, which then runs the gate and the deploy itself."""
        from sampo.factory import deploy_jobs
        return isinstance(body.get("env"), str) and deploy_jobs.bound(ctx.store, params["org"], params["project"], body["env"]) is not None

    def deploy(ctx, params, body):
        body = body if isinstance(body, dict) else {}
        if on_machine(ctx, params, body):
            from sampo.factory import deploy_jobs
            return _guard(lambda: (201, deploy_jobs.start(ctx, params["org"], params["project"], body["env"], body.get("ref"))))
        if runner is None or gate is None:
            return _unavailable(runner)

        def go():
            d = writer(ctx)
            dep = d.deploy(params["org"], params["project"], body.get("env"), body.get("ref"),
                           actor=ctx.actor.member_id)
            return 201, d.get(params["org"], dep)
        return _guard(go)

    def rollback(ctx, params, body):
        body = body if isinstance(body, dict) else {}
        if on_machine(ctx, params, body):
            from sampo.factory import deploy_jobs
            return _guard(lambda: (201, deploy_jobs.rollback(ctx, params["org"], params["project"], body["env"], body.get("deployment"))))
        if runner is None:
            return _unavailable(runner)

        def go():
            d = writer(ctx)
            dep = d.rollback(params["org"], params["project"], body.get("env"), actor=ctx.actor.member_id, shown=body.get("deployment"))
            return 201, d.get(params["org"], dep)
        return _guard(go)

    def list_deps(ctx, params, body):
        from sampo.factory import deploy_jobs
        deploy_jobs.expire(ctx, params["org"])
        rows = ctx.store.query("SELECT d.id, d.env, d.ref, d.status, d.gate, substr(d.log, -?), m.at FROM deployments d LEFT JOIN machine_deployments m "
                               "ON m.id = d.id WHERE d.org = ? AND d.project = ? ORDER BY d.rowid DESC LIMIT 100", (LOG_SHOWN, params["org"], params["project"]))
        return 200, {"deployments": [{"id": i, "env": e, "ref": r, "status": s, "gate": g, "log": text or None, "at": at} for i, e, r, s, g, text, at in rows]}

    def get_dep(ctx, params, body):
        return _guard(lambda: (200, writer(ctx).get(params["org"], params["id"])))

    def get_logs(ctx, params, body):
        try:
            since = int((params.get("query") or {}).get("since", 0))  # ?since=, as api.py hands a query string on
        except (TypeError, ValueError):
            return _error(400, "invalid", "since must be an integer offset")

        def go():
            text, nxt = writer(ctx).logs(params["org"], params["id"], since)
            return 200, {"log": text, "next": nxt}
        return _guard(go)

    def abandon(ctx, params, body):
        def go():
            d = writer(ctx)
            dep = d.abandon(params["org"], params["id"], actor=ctx.actor.member_id)
            return 200, d.get(params["org"], dep)
        return _guard(go)

    return [
        ("POST", _ENV, "projects:write", create_env),
        ("GET", _ENV, "orgs:read", list_envs),
        ("POST", _DEP, "deploy:run", deploy),
        ("POST", _DEP + "/rollback", "deploy:run", rollback),
        ("GET", _DEP, "orgs:read", list_deps),
        ("GET", "/api/v1/orgs/{org}/deployments/{id}", "orgs:read", get_dep),
        ("GET", "/api/v1/orgs/{org}/deployments/{id}/logs", "orgs:read", get_logs),
        ("POST", "/api/v1/orgs/{org}/deployments/{id}/abandon", "deploy:run", abandon),
    ]
