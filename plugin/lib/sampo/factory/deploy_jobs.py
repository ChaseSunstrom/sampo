"""Deployments on a machine (T-12211): an environment can belong to one machine and to one of the targets that machine's owner lists
there. The hub queues, the machine checks, builds and deploys; the hub never runs anything.

The hub keeps no command, path or image: a job names a target of the machine's own list and a ref. A deployment walks deploy.py's
states (queued, gating, building, deploying, live or failed), one job of the agent's job route for each step, so each step is
journaled there and runs at most once (targets.agent_tick). The gate is the check that the target names on the machine: a target
without one takes no deployment. Whoever started it is asked again before each step. One that no machine fetched within TTL, or
whose step got no answer within SILENT, has failed and frees its environment.

The machine reads factory-deploys.json in its state folder: {"web-prod": {"project": "web", "kind": "compose", "spec": {"project": "web", "file":
"/srv/web/compose.yml"}, "build": true, "gate": ["/srv/web/check.sh"]}}. Only an environment of that project of the hub can belong to the
target: who may deploy one project must not reach another one's. The machine keeps its own record of what passed (RECORD_NAME): it
builds and deploys no ref that its gate did not pass, and puts back none that was not live here, whatever the hub says. What a target may touch is still held to the owner's other
lists (factory-units.json, factory-docker.json, SAMPO_FACTORY_BIND_ROOTS): this file adds a name, it opens nothing. Stdlib only."""
import json
import logging
import os
import time
import types

from sampo.factory import authn, authz, deploy, orgs, targets

log = logging.getLogger("sampo.factory.deploy_jobs")
KIND = "target"  # the job kind on the agent's job route
TTL = 600  # seconds a deployment waits for its machine: one that was off for longer does not deploy what was wanted then
SILENT = 7200  # seconds a step may go without an answer: the longest one ends with the machine's tick
STEP = {"gating": "gate", "building": "build", "deploying": "deploy"}  # what the machine runs in each state
NEXT = {"gating": "building", "building": "deploying", "deploying": "live"}


# ---- the hub ----

def bound(store, org, project, env):
    """(machine id, target) of an environment that belongs to a machine, else None."""
    rows = store.query("SELECT machine_id, target FROM environment_machines WHERE org = ? AND project = ? AND env = ?", (org, project, env))
    return rows[0] if rows else None


def bind(store, org, project, name, machine, target, actor):
    """Add an environment that a machine serves. The machine must be of this org and have the target in its last report."""
    from sampo.factory import machines
    row = store.query("SELECT report FROM machines WHERE id = ? AND org_id = ? AND presence != 'revoked'",
                      (machine, org)) if isinstance(machine, str) else ()
    if not row:
        raise deploy.NotFound("no such machine in this org")
    names = {project, *(i for i, in store.query("SELECT id FROM projects WHERE org_id = ? AND name = ?", (org, project)))}
    kind = next((t.get("kind") for t in machines._stored_report(row[0][0]).get("targets") or () if t.get("name") == target and t.get("project") in names), None)
    if kind is None:
        raise deploy.DeployError("this machine reports no such target for this project: its owner lists each one with its project in %s there" % TARGETS_NAME)
    with store.tx() as db:
        if db.execute("SELECT 1 FROM environment_machines WHERE machine_id = ? AND target = ?", (machine, target)).fetchone():
            raise deploy.Taken("this target serves another environment already: one target, one environment, or two histories would say what is live there")
        deploy.create_environment(store, org, project, name, kind, target, actor=actor)
        db.execute("INSERT INTO environment_machines (org, project, env, machine_id, target) VALUES (?, ?, ?, ?, ?)", (org, project, name, machine, target))
        store.audit(actor, "deploy.environment_machine", "%s/%s/%s" % (org, project, name), {"machine": machine, "target": target})
    return kind


def _deployer(ctx, org):
    return deploy.Deployer(ctx.store, None, emit=lambda kind, data: ctx.emit(kind, data, org_id=org))


def _fail(d, dep, why, actor="system"):
    """End a deployment that is still in flight, with the reason as the last line of its log."""
    d._append_log(dep, why + "\n")
    return d._abandon_row(dep, actor, why)


def expire(ctx, org):
    """Fail what no machine fetched in time or answered for. Its environment is free again then."""
    now = time.time()
    rows = ctx.store.query("SELECT m.id, d.status FROM machine_deployments m JOIN deployments d ON d.id = m.id WHERE m.org = ? AND "
                           "((d.status = 'queued' AND m.at < ?) OR (d.status IN ('gating', 'building', 'deploying') AND m.moved_at < ?))",
                           (org, now - TTL, now - SILENT))
    for dep, status in rows:
        _fail(_deployer(ctx, org), dep, "its machine did not fetch it within %d minutes: nothing was run" % (TTL // 60) if status == "queued" else
              "its machine gave no answer for this step within %d hours: look at what runs there before you start the next one" % (SILENT // 3600))


def start(ctx, org, project, env, ref):
    """Queue a deployment for the machine of its environment; the machine takes it from there."""
    expire(ctx, org)
    with ctx.store.tx() as db:
        machine, target = bound(ctx.store, org, project, env)
        d = _deployer(ctx, org)
        dep = d.create(org, project, env, ref, actor=ctx.actor.member_id)
        _row(ctx, db, dep, org, machine, target)
    d._emit("deploy.queued", {"id": dep})
    return d.get(org, dep)


def rollback(ctx, org, project, env, shown):
    """Queue the way back to the ref that was live before. The one that serves is `rolled_back` once the machine says it is."""
    expire(ctx, org)
    with ctx.store.tx() as db:
        machine, target = bound(ctx.store, org, project, env)
        d = _deployer(ctx, org)
        current, ref = d.back_to(org, project, env, shown)
        dep = d.create(org, project, env, ref, actor=ctx.actor.member_id)
        _row(ctx, db, dep, org, machine, target, current)
    d._emit("deploy.queued", {"id": dep})
    return d.get(org, dep)


def _row(ctx, db, dep, org, machine, target, replaces=""):
    now = time.time()
    db.execute("INSERT INTO machine_deployments (id, org, machine_id, target, replaces, member_id, token_id, at, moved_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
               (dep, org, machine, target, replaces, ctx.actor.member_id, ctx.actor.token_id, now, now))


def _may_still(store, org, project, member, token):
    """Whether whoever started a deployment may deploy to this project now: the token lives, and the member and their roles allow it."""
    return (authz._check_actor(store, token, "deploy:run", org)[0] is None and authn._ancestry_live(store, token)
            and "deploy:run" in (authn.Members(store).held_scopes(member, org) or ())
            and orgs.project_access(store, types.SimpleNamespace(member_id=member), org, project, "deploy", by_name=True)[1] is None)


_OF_MACHINE = ("SELECT m.id, m.seq, m.target, m.replaces, m.given, m.member_id, m.token_id, d.project, d.ref, d.status FROM machine_deployments m "
               "JOIN deployments d ON d.id = m.id WHERE m.machine_id = ? AND d.status IN ('queued', 'gating', 'building', 'deploying')")
WITHDRAWN = "whoever started it may no longer deploy to this project: it stops here"


def _moved(store, dep):
    with store.tx() as db:
        db.execute("UPDATE machine_deployments SET moved_at = ? WHERE id = ?", (time.time(), dep))


def waiting(store, machine):
    return bool(store.query(_OF_MACHINE + " LIMIT 1", (machine,)))


def jobs(ctx, machine, org, most):
    """The steps this machine is to run now, oldest deployment first. Whoever started a deployment is asked again before each step is
    given out. One that was given is given again until its result is in, whatever has changed since: it may be running, and the agent's
    journal keeps it from running twice."""
    with ctx.store.tx() as db:  # an abandon meanwhile waits: no row moves between the read and the hand-out
        return _give(ctx, db, machine, org, most)


def _give(ctx, db, machine, org, most):
    expire(ctx, org)
    d, out = _deployer(ctx, org), []
    for dep, seq, target, replaces, given, member, token, project, ref, status in ctx.store.query(_OF_MACHINE + " ORDER BY m.seq LIMIT ?", (machine, most)):
        op = "rollback" if replaces else STEP["gating" if status == "queued" else status]
        if given != op:
            if not _may_still(ctx.store, org, project, member, token):
                _fail(d, dep, WITHDRAWN, "machine:" + machine)
                continue
            if status == "queued":
                d.move(dep, "deploying" if replaces else "gating", "machine:" + machine)  # what goes back was live: it is not judged or built again (deploy.py)
            db.execute("UPDATE machine_deployments SET given = ?, moved_at = ? WHERE id = ?", (op, time.time(), dep))
        out.append({"id": "%s-%s" % (dep, op), "seq": seq, "op": op, "kind": KIND, "spec": {"target": target, "ref": ref}})
    return out


def result(ctx, machine, org, job, ok, said):
    """What came of a step: the deployment moves on, or has failed. False: no such job of this machine."""
    dep, _, op = job.rpartition("-")
    with ctx.store.tx():
        rows = ctx.store.query("SELECT m.replaces, d.status FROM machine_deployments m JOIN deployments d ON d.id = m.id "
                               "WHERE m.id = ? AND m.machine_id = ?", (dep, machine))
        if not rows:
            return False
        replaces, status = rows[0]
        d, who = _deployer(ctx, org), "machine:" + machine
        if op != ("rollback" if replaces else STEP.get(status)) or status not in NEXT:  # said before, or it was abandoned meanwhile: the first answer stands
            if status == "failed" and ok and op in ("deploy", "rollback"):
                d._append_log(dep, "the machine says that this step (%s) went through after all: look at what runs there\n" % op)
            return True
        d._append_log(dep, "%s: %s\n%s" % (op, "ok" if ok else "failed", said + "\n" if said else ""))
        if op == "gate":
            with ctx.store.tx() as db:
                db.execute("UPDATE deployments SET gate = ? WHERE id = ?", ("ok" if ok else "red: " + deploy._clean((said.splitlines() or ["no reason given"])[-1])[:200], dep))
        to = NEXT[status] if ok else "failed"
        d.move(dep, to, who)
        _moved(ctx.store, dep)
        if to == "live" and replaces:
            serving = ctx.store.query("SELECT status FROM deployments WHERE id = ?", (replaces,))
            if serving and serving[0][0] == "live":
                d.move(replaces, "rolled_back", who)
    return True


def places(store, org):
    """{(project, environment): (machine id, its name or None)} of the environments that belong to a machine."""
    return {(p, e): (m, n) for p, e, m, n in store.query(
        "SELECT b.project, b.env, b.machine_id, m.name FROM environment_machines b LEFT JOIN machines m ON m.id = b.machine_id WHERE b.org = ?", (org,))}


# ---- the machine ----

TARGETS_NAME = "factory-deploys.json"  # the targets this machine deploys to for its hub, kept by its owner
RECORD_NAME = "factory-deployed.json"  # {target: {"passed": [refs its gate passed], "live": [refs that were put live]}}, newest last
RECORD_KEPT = 50
_FIELDS = {"project", "kind", "spec", "gate", "build"}


def targets_path():
    from sampo import core
    return os.path.join(core.state_dir(), TARGETS_NAME)


def listed():
    """{name: target} from the owner's file. No file: none. ValueError for a file or a row that is not as it should be: then nothing runs."""
    path = targets_path()
    got = targets._owner_list(path, "targets this machine deploys to")
    for name, t in got.items():
        if not (targets._NAME.fullmatch(name) and isinstance(t, dict) and set(t) <= _FIELDS and isinstance(t.get("project"), str) and t["project"] and t.get("kind") in targets.KINDS and isinstance(t.get("spec"), dict)
                and isinstance(t.get("build", False), bool) and isinstance(t.get("gate"), list) and t["gate"]
                and all(isinstance(a, str) and "\0" not in a for a in t["gate"]) and targets._abs(t["gate"][0])):
            raise ValueError('%s: %s must be {"project": "its name or id on the hub", "kind": "docker", "compose" or "systemd", "spec": {…}, "gate": ["/the/check", …]}: the gate is what '
                             "says that a ref may go live, and a target without one takes no deployment" % (path, name))
    return got


def reported():
    """What the report offers the hub's page: each target's name, project and kind, never its paths or its gate."""
    try:
        return [{"name": n, "kind": t["kind"], "project": t["project"]} for n, t in sorted(listed().items())]
    except (OSError, ValueError) as e:
        log.warning("factory deploys: %s: this machine deploys nothing for its hub", e)
        return []


def _record():
    from sampo import core
    try:
        with open(os.path.join(core.state_dir(), RECORD_NAME), encoding="utf-8") as f:
            got = json.load(f)
    except (OSError, ValueError):
        return {}  # nothing is known to have passed: the gate runs again
    return got if isinstance(got, dict) else {}


def _refs(name, what):
    row = _record().get(name)
    got = row.get(what) if isinstance(row, dict) else None
    return [r for r in got if isinstance(r, str)] if isinstance(got, list) else []


def _note(name, what, ref, holds):
    """Set down that a ref passed or was put live here, or that it no longer passes. False, with a line in the log, when it can't be
    written (a full disk): what the step itself came to stands."""
    from sampo import core
    got = _record()
    row = {k: [r for r in _refs(name, k) if k != what or r != ref] for k in ("passed", "live")}
    row[what] = (row[what] + [ref] * bool(holds))[-RECORD_KEPT:]
    try:
        core.write_atomic(os.path.join(core.state_dir(), RECORD_NAME), json.dumps({**got, name: row}), mode=0o600)
    except OSError as e:
        log.warning("factory deploys: the record of %s can't be written: %s", name, e)
        return False
    return True


def _own(what, name, fn):
    """fn(), which reads the owner's entries. Its refusal may name their paths and values, which the hub is not told: they go to the log."""
    try:
        return fn()
    except ValueError as e:
        log.warning("factory deploys: %s of %s: %s", what, name, e)
        raise ValueError("this machine refuses its own entry for this target: the log of its agent says why") from None


def _put(op, t, ref, deadline):
    """Build a target at a ref, or put it live there, by the runner of its kind."""
    kind, full = t["kind"], dict(t["spec"])
    if kind == "docker":
        base = targets._value(full, "image", targets._IMAGE, "image")
        full.update(image="%s:%s" % (base, ref), previous_image="%s:%s" % (base, ref))
    else:
        full.update(tag=ref, previous_tag=ref)
    if op == "rollback" and not (kind == "systemd" and not targets.allowed_units().get(full.get("unit"))):
        op = "deploy"  # the hub says which ref was live before: that one is put in place. A unit with no release folder has none to put
    return targets.runner_for(kind).run(op, full, deadline=deadline)


def run(job, deadline=None):
    """One step of a deployment as a targets.Result. ValueError when this machine refuses it; nothing has run then."""
    spec = job.get("spec") if isinstance(job.get("spec"), dict) else {}
    op, name = job.get("op"), spec.get("target")
    found = _own(op, name, listed)
    if not isinstance(name, str) or name not in found:
        raise ValueError("this machine lists no such target: its owner adds it to %s there" % TARGETS_NAME)
    t, ref = found[name], targets._value(spec, "ref", targets._TAG, "ref")
    if op == "gate":
        left = targets.RUN_SECONDS if deadline is None else min(targets.RUN_SECONDS, deadline - time.monotonic())
        if left <= 0:
            return targets.Result(False, None, "the tick's time is spent: the gate was not run")
        if not _note(name, "passed", ref, False):  # until it has passed this time
            return targets.Result(False, None, "this machine can't write its record of what passed: the gate was not run")
        code, out = targets._execute(targets.Step(t["gate"], {"SAMPO_DEPLOY_REF": ref, "SAMPO_DEPLOY_TARGET": name}, False), left)
        if code == 0:
            _note(name, "passed", ref, True)
        return targets.Result(code == 0, code, targets._tail(targets._secret_masked(out)))  # masked first: a cut key is no key to the mask
    if op not in ("build", "deploy", "rollback"):
        raise ValueError("unknown step %r" % (op,))
    if ref not in _refs(name, "live" if op == "rollback" else "passed"):
        raise ValueError("%s was never live on this target: it is not put back" % ref if op == "rollback" else "this target's gate has not passed %s" % ref)
    if op == "build" and not t.get("build"):
        return targets.Result(True, 0, "this target is built elsewhere")
    res = _own(op, name, lambda: _put(op, t, ref, deadline))
    if op == "deploy":
        _note(name, "passed", ref, False)  # a green is good for one deploy: a branch or tag may name something else the next time
    if res.ok and op != "build":
        _note(name, "live", ref, True)  # a record that can't be written undoes no deploy: the ref runs, and only a roll back to it is refused
    return res
