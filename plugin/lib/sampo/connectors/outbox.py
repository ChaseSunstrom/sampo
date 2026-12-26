"""T-10534 (c6 of T-10492): the outbox. A send action whose mode is draft is held here and never delivered: a person lists the
held drafts, edits or discards them, and sends each one with `sampo connect outbox send`, which delivers it once. A send
whose mode is auto is delivered at once and recorded. The mode is per action, in the connector's config under mode.ACTION.
submit() is the hook the gateway's send path (c3) hands a send to; nothing else reaches the service. Drafts live in
outbox.json beside connectors.json, in the project's state folder, and hold only the arguments of the action (a secret
value is refused before anything is stored)."""
import contextlib
import datetime
import fcntl
import json
import os
import re
import uuid

from sampo import core as c
from sampo.connectors import perms, registry
from sampo.connectors.registry import ConnectorError

FILE = "outbox.json"
MODES = ("draft", "auto")
HELD, SENDING, SENT, DISCARDED, FAILED = "held", "sending", "sent", "discarded", "failed"
TERMINAL = (SENT, DISCARDED, FAILED)  # records kept for the history; SENDING is never pruned: it blocks a second send
MAX_HELD = 500  # drafts waiting for a person; past it a send is refused until some are sent or discarded
MAX_TERMINAL = 200  # finished drafts kept for the record; older ones are dropped on the next write
ID = re.compile(r"[0-9a-f]{12}")


def outbox_path(path):
    """The outbox file beside the connectors.json at `path`."""
    return os.path.join(os.path.dirname(path) or ".", FILE)


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load(op):
    """The stored drafts as they are, {} when there is none. A file that is not a JSON object of drafts is refused."""
    try:
        with open(op, encoding="utf-8") as f:
            text = f.read(registry.MAX_BYTES + 1)
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeDecodeError) as e:
        raise ConnectorError(f"{FILE} can't be read ({e.__class__.__name__}); fix or remove {op}") from None
    if len(text) > registry.MAX_BYTES:
        raise ConnectorError(f"{FILE} is over {registry.MAX_BYTES} bytes; fix or remove {op}")  # pruning keeps it well under
    try:
        data = json.loads(text)
    except ValueError:
        raise ConnectorError(f"{FILE} isn't valid JSON; fix or remove {op}") from None
    drafts = data.get("drafts", {}) if isinstance(data, dict) else None
    if not isinstance(drafts, dict) or not all(isinstance(r, dict) for r in drafts.values()):
        raise ConnectorError(f"{FILE} isn't a JSON object of drafts; fix or remove {op}")
    return data


@contextlib.contextmanager
def _locked(op):
    """Hold an exclusive lock on the outbox: two sends of one draft at once cannot both deliver it."""
    os.makedirs(os.path.dirname(op) or ".", exist_ok=True)
    try:
        fd = os.open(op + ".lock", os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600)
    except OSError as e:
        raise ConnectorError(f"{FILE}'s lock can't be opened ({e.__class__.__name__}); fix the folder's permissions") from None
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def _save(op, data):
    """Write the drafts. Finished records (sent, discarded, failed) past MAX_TERMINAL are dropped, oldest first: a dropped
    draft is refused by name when it is sent again, so keeping fewer of them never allows a second delivery. A write that
    would pass registry.MAX_BYTES is refused before the file changes, so _load can always read what was saved."""
    drafts = data.setdefault("drafts", {})
    done = sorted((r for r in drafts.values() if r.get("status") in TERMINAL), key=lambda r: (r.get("updated", ""), r["id"]))
    for r in done[:max(0, len(done) - MAX_TERMINAL)]:
        drafts.pop(r["id"], None)
    data.setdefault("schema", 1)
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    if len(text.encode("utf-8")) > registry.MAX_BYTES:
        raise ConnectorError(f"the outbox would be over {registry.MAX_BYTES} bytes; send or discard some held drafts first")
    c.write_atomic(op, text, mode=0o600)


def _refuse_in_lane(what):
    """A send or an edit is a person's act: a lane's session (a builder, a pilot) cannot do it through any of the functions."""
    if perms.in_lane():
        raise ConnectorError(f"{what} by a person, not from a lane; run it from the main checkout")


def _find(data, draft_id):
    if not isinstance(draft_id, str) or not ID.fullmatch(draft_id):
        raise ConnectorError(f"a draft id is 12 hex digits (sampo connect outbox list shows them), not {registry._shown(draft_id)}")
    rec = data.get("drafts", {}).get(draft_id)
    if rec is None:
        raise ConnectorError(f"no draft {draft_id!r} in the outbox")
    return rec


def _send_action(path, conn, action, actor, environ, *, draft):
    """A static draft can wait for a rule. Dynamic validation starts a server and needs a grant even for a draft."""
    name = conn.name
    spec = conn.declared_action(action)
    if spec.access != "send":
        raise ConnectorError(f"the outbox holds send actions; {name}.{action} is a {spec.access} action")
    dynamic = registry.kind(conn.kind).dynamic
    answer = perms.allowed(path, name, action, actor, environ, expected=conn)
    if answer == "deny":
        raise ConnectorError(f"connector {name!r} may not {action} for {registry._shown(actor)}: its rules deny it")
    if answer != "allow" and (dynamic or not draft):
        raise ConnectorError(f"connector {name!r} may not {action} for {registry._shown(actor)}: no rule allows it, so a "
                             f"person must grant it (sampo connect allow {name} {action} --for {registry._shown(actor)})")
    return conn.checked_action(action, conn._known_env(environ)) if dynamic else spec


def _check_args(spec, name, action, args):
    """The arguments of a send: a mapping of exactly the action's params, with no secret value in any of them."""
    if not isinstance(args, dict):
        raise ConnectorError(f"the arguments of {name}.{action} are a mapping")
    missing = [p for p in spec.params if p not in args]
    extra = [k for k in args if k not in spec.params]
    if missing or extra:
        raise ConnectorError(f"{name}.{action} takes {', '.join(spec.params) or 'no arguments'}"
                             + (f"; missing {', '.join(missing)}" if missing else "")
                             + (f"; not {', '.join(registry._shown(k) for k in extra)}" if extra else ""))
    for k, v in args.items():
        if registry._holds_secret(k, v):
            raise ConnectorError(f"argument {k} holds what looks like a secret; a draft is stored, so it never holds one")


def _record(name, action, actor, args, mode, status, now):
    return {"id": uuid.uuid4().hex[:12], "connector": name, "action": action, "actor": actor, "args": dict(args),
            "mode": mode, "status": status, "created": now, "updated": now}


def _durable(conn):
    return bool(getattr(registry.kind(conn.kind), "send_modes", ()))


def _check_binding(conn, rec, draft_id):
    if (_durable(conn) or "binding" in rec) and (
            not _durable(conn) or rec.get("id") != draft_id or rec.get("binding") != registry.message_binding(conn, rec)):
        raise ConnectorError("draft or connector changed; discard it and submit a new draft")


def _check_values(conn, action, args, environ):
    registry.kind(conn.kind).validate_send(action, args)
    # Configured secret values may be too short or ordinary to trigger the generic scanner.
    if any(sec in str(v) for sec in conn._known_env(environ).values() for v in args.values()):
        raise ConnectorError("a draft must not contain a connector secret")


def submit(path, name, action, args, actor, environ=None, *, expected=None, draft_only=False):
    """The gateway's send path hands a send here. Mode draft: the send is stored as a held draft and nothing is delivered.
    Mode auto: it is delivered now, through the connector's own call (its rules still apply) and recorded as sent. Returns
    the record. Refused by name, with nothing stored: an action that is not a send, a mode that is neither draft nor auto,
    arguments that are not the action's or hold a secret, a deny rule, a full outbox."""
    conn = registry.get(path, name)
    if expected is not None and conn != expected:
        raise ConnectorError("connector settings changed before the draft was stored")
    mode = conn.config.get(f"mode.{action}")
    if _durable(conn):
        from sampo.connectors import gateway
        mode = gateway.mode(conn, action)
        if mode == "ask":
            mode = "draft"
    if mode not in MODES:
        raise ConnectorError(f"{name}.{action} needs mode draft or auto (sampo connect add {name} --kind {conn.kind} --set mode.{action}=draft), "
                             f"not {registry._shown(mode)}")
    if draft_only:
        mode = "draft"
    if mode == "auto":
        _refuse_in_lane("an auto-mode send is delivered")
    spec = _send_action(path, conn, action, actor, environ, draft=mode == "draft")
    _check_args(spec, name, action, args)
    if _durable(conn):
        _check_values(conn, action, args, environ)
        if mode == "auto":
            gateway._required_env(conn, environ)
    now = _now()
    if mode == "auto":
        rec = _record(name, action, actor, args, mode, SENDING, now)
        op = outbox_path(path)
        with _locked(op):
            data = _load(op)
            data.setdefault("drafts", {})[rec["id"]] = rec
            _save(op, data)
            out = _deliver(path, conn, op, data, rec, environ)
        return {**rec, "result": out}
    op = outbox_path(path)
    with _locked(op):
        data = _load(op)
        drafts = data.setdefault("drafts", {})
        if sum(1 for r in drafts.values() if r.get("status") == HELD) >= MAX_HELD:
            raise ConnectorError(f"the outbox holds {MAX_HELD} drafts; send or discard some first")
        rec = _record(name, action, actor, args, mode, HELD, now)
        if _durable(conn):
            rec["binding"] = registry.message_binding(conn, rec)
        drafts[rec["id"]] = rec
        _save(op, data)
    return rec


def held(path):
    """The drafts waiting for a person, oldest first."""
    drafts = _load(outbox_path(path)).get("drafts", {}).values()
    return sorted((dict(r) for r in drafts if r.get("status") == HELD), key=lambda r: (r.get("created", ""), r["id"]))


def edit(path, draft_id, changes):
    """Change some arguments of a held draft before it is sent: `changes` (a mapping) is merged over its arguments, and
    the result is checked as a send's arguments again. A draft that is no longer held is refused."""
    _refuse_in_lane("a draft is edited")
    if not isinstance(changes, dict):
        raise ConnectorError("the changes to a draft are a mapping of argument to value")
    op = outbox_path(path)
    with _locked(op):
        data = _load(op)
        rec = _find(data, draft_id)
        if rec.get("status") != HELD:
            raise ConnectorError(f"draft {draft_id} is {rec.get('status')}: only a held draft can be edited")
        conn = registry.get(path, rec["connector"])
        _check_binding(conn, rec, draft_id)
        spec = _send_action(path, conn, rec["action"], rec["actor"], None, draft=True)
        merged = {**rec["args"], **changes}
        _check_args(spec, rec["connector"], rec["action"], merged)
        if _durable(conn):
            _check_values(conn, rec["action"], merged, None)
            # An earlier signed yes names the old content. An edit gets a fresh ID.
            del data["drafts"][draft_id]
            rec["id"] = uuid.uuid4().hex[:12]
            data["drafts"][rec["id"]] = rec
        rec["args"], rec["updated"] = merged, _now()
        if _durable(conn):
            rec["binding"] = registry.message_binding(conn, rec)
        _save(op, data)
    return dict(rec)


def _deliver(path, conn, op, data, rec, environ):
    """Call the kind once for a draft already stored as sending, then record the outcome. The sending record is written
    before the call, so a delivery whose record cannot be written (or a crash) leaves the draft sending, which every later
    send refuses: nothing is ever delivered twice. A kind that fails, answers badly or is interrupted marks it failed."""
    try:
        if _durable(conn):
            out = conn._call(rec["action"], rec["args"], environ, path=path, actor=rec["actor"], delivery=True)
        else:
            out = conn.call(rec["action"], rec["args"], environ, path=path, actor=rec["actor"])
        if not registry.delivery_confirmed(out, expected=rec["args"]):
            raise ConnectorError("message delivery was not confirmed")
    except BaseException as e:
        rec["status"], rec["updated"] = FAILED, _now()
        with contextlib.suppress(Exception):  # a write that fails leaves the draft sending, which is refused as well
            _save(op, data)
        if isinstance(e, ConnectorError):
            raise
        if isinstance(e, Exception):
            raise ConnectorError(f"draft {rec['id']} failed in {rec['connector']}.{rec['action']} ({e.__class__.__name__}); "
                                 "it is marked failed and is not sent again") from None
        raise
    rec["status"], rec["updated"] = SENT, _now()
    try:
        _save(op, data)
    except OSError as e:
        raise ConnectorError(f"draft {rec['id']} was delivered but its record could not be saved ({e.__class__.__name__}); "
                             "it stays sending and is not sent again") from None
    return out


def _not_held(draft_id, rec):
    if rec.get("status") == SENDING:
        return (f"draft {draft_id} is sending: an earlier send started and its outcome is not recorded; a person checks "
                "the service before anything else")
    return f"draft {draft_id} is {rec.get('status')}: a draft is sent once"


def send(path, draft_id, environ=None, *, person=None):
    """Deliver a held draft once, through its connector's call. A draft that is not held is refused: a sent one is never
    sent again, and a sending one (a send that started and has no recorded outcome) is refused until a person checks the
    service. A refusal before the kind runs (no rule, a missing secret) leaves the draft held. Returns the record."""
    _refuse_in_lane("a draft is sent")
    op = outbox_path(path)
    with _locked(op):
        data = _load(op)
        rec = _find(data, draft_id)
        if rec.get("status") != HELD:
            raise ConnectorError(_not_held(draft_id, rec))
        conn = registry.get(path, rec["connector"])
        _check_binding(conn, rec, draft_id)
        if _durable(conn):
            from sampo.connectors import gateway
            if gateway.mode(conn, rec["action"]) == "off":
                raise ConnectorError("delivery is off")
            if person is None or person() is not True:
                raise ConnectorError(f"review this draft, then type yes {draft_id} yourself before sending")
        spec = _send_action(path, conn, rec["action"], rec["actor"], environ, draft=False)
        _check_args(spec, conn.name, rec["action"], rec["args"])
        if _durable(conn):
            gateway._required_env(conn, environ)
            _check_values(conn, rec["action"], rec["args"], environ)
        rec["status"], rec["updated"] = SENDING, _now()
        _save(op, data)
        out = _deliver(path, conn, op, data, rec, environ)
    return {**rec, "result": out}


def discard(path, draft_id):
    """Drop a held draft: it is never sent. A draft that is not held is refused."""
    op = outbox_path(path)
    with _locked(op):
        data = _load(op)
        rec = _find(data, draft_id)
        if rec.get("status") != HELD:
            raise ConnectorError(f"draft {draft_id} is {rec.get('status')}: only a held draft can be discarded")
        rec["status"], rec["updated"] = DISCARDED, _now()
        _save(op, data)
    return dict(rec)


# ---- sampo connect outbox [list | send ID | discard ID | edit ID --set KEY=VALUE] -----------------------------------
# A person sends and edits drafts: from a lane's session those two are refused, as an allow is.

def cmd_outbox(args, words):
    from sampo import cli
    from sampo.connectors import cmd

    def build(ap):
        ap.add_argument("op", nargs="?", default="list", choices=("list", "send", "discard", "edit"))
        ap.add_argument("id", nargs="?", default=None, help="a draft id (sampo connect outbox list shows them)")
        ap.add_argument("--set", dest="sets", action="append", default=[], metavar="KEY=VALUE",
                        help="for edit: one argument's new value (repeatable)")

    ns = cmd.parse("outbox", words, args, build)
    path = cmd._path(args)
    if ns.op == "list":
        rows = held(path)
        lines = [f"{c.plain(r['id'])} {c.plain(r['connector'])}.{c.plain(r['action'])} for {c.plain(r['actor'])}: "
                 f"{c.plain(json.dumps(r['args'], sort_keys=True))[:200]}" for r in rows] or ["no drafts are held"]
        cli.out(args, {"drafts": rows}, "\n".join(lines))
        return 0
    if ns.id is None:
        raise ConnectorError(f"outbox {ns.op} needs a draft id (sampo connect outbox list shows them)")
    if ns.op == "send":
        from sampo.connectors import gateway
        rec = send(path, ns.id, person=lambda: gateway._signed_yes(cli.resolve(args), ns.id))
        cli.out(args, rec, f"sent: {c.plain(rec['connector'])}.{c.plain(rec['action'])} ({c.plain(rec['id'])})")
    elif ns.op == "discard":
        rec = discard(path, ns.id)
        cli.out(args, rec, f"discarded: {c.plain(rec['id'])}")
    else:
        changes = {}
        for pair in ns.sets:
            key, sep, value = pair.partition("=")
            if not sep:
                raise ConnectorError(f"--set takes KEY=VALUE, and {registry._shown(pair)} has no =")
            changes[key] = value
        rec = edit(path, ns.id, changes)
        cli.out(args, rec, f"edited: {c.plain(rec['id'])}")
    return 0


SUBCOMMANDS = {"outbox": cmd_outbox}
