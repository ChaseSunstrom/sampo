"""T-10530 (c2 of T-10492): per-connector, per-action permissions with a read and act split.

A rule says allow, ask or deny for one connector, one action and one actor. Its action is an action name, `*` (every
action) or `access:read|act|send` (every action of that access). Its actor is `*` (anyone), `role:NAME` or `task:T-N`,
matched exactly. allowed() answers for a call with the most conservative matching effect: deny beats ask, ask beats
allow, and a call no rule names asks a person. An allow whose connector needs a secret that is not set is refused by name
(the call would fail later with a worse message). Rules are stored under the connector in connectors.json, next to its
config; they hold names and words only, never a secret value. See sampo connect allow, ask, deny, revoke and who.

Trust: the rules gate the Sampo code paths that call a connector (Connector.call), and the actor is the identity that code
passes. They are a policy gate, not a sandbox: an agent that can run arbitrary code can bypass them. The editing verbs check
lane identity and session markers, and the guard refuses an agent's add, allow, ask, deny and revoke (USER_ONLY_FM, T-11583)."""
import fcntl
import json
import os
import re

from sampo import core as c
from sampo.connectors import registry
from sampo.connectors.registry import ConnectorError

EFFECTS = ("allow", "ask", "deny")
DEFAULT = "ask"  # what no rule names: a person decides
MAX_RULES = 200  # per connector: the store is read whole, so its size is bounded by these, not by the rules' wording
ROLE = re.compile(r"role:[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
TASK = re.compile(r"task:T-[0-9]{1,7}")


def _actor(actor):
    if not isinstance(actor, str) or not (actor == "*" or ROLE.fullmatch(actor) or TASK.fullmatch(actor)):
        raise ConnectorError(f"an actor is *, role:NAME or task:T-N, not {registry._shown(actor)}")
    if registry._holds_secret("actor", actor):  # a rule holds names, never a secret: the value is never echoed
        raise ConnectorError("an actor is a role or a task id, and this one looks like a secret; it is not stored")
    return actor


def _selector(conn, action):
    """A rule's action: `*`, `access:<read|act|send>`, or one action the connector's kind has."""
    if action == "*":
        return action
    if isinstance(action, str) and action.startswith("access:"):
        if action[len("access:"):] in registry.ACCESS:
            return action
        raise ConnectorError(f"an access is one of {', '.join(registry.ACCESS)}, not {registry._shown(action)}")
    if action in conn.actions:
        return action
    failed = registry.listing_failure(conn.name)  # T-13960: an empty list that is a failed listing says so, and why
    raise ConnectorError(f"connector {conn.name!r} (kind {conn.kind}) has no action {registry._shown(action)} "
                         f"(actions: {', '.join(sorted(conn.actions)) or 'none'})"
                         + (f"; its listing failed: {failed}" if failed else ""))


def _stored(entry, connector):
    """The rules one connector's entry holds, checked: a malformed rule (or a perms value that is not a list) is refused
    by name, never read as a missing one and never written back."""
    perms = entry.get("perms")
    if perms is None:  # no rules yet; a falsy value that is not a list ("", 0, {}) is malformed, never read as none
        perms = []
    if not isinstance(perms, list):
        raise ConnectorError(f"connector {connector!r} in {registry.FILE} has a malformed permission rule")
    out = []
    for r in perms:
        if not (isinstance(r, dict) and r.get("effect") in EFFECTS and isinstance(r.get("action"), str)
                and isinstance(r.get("actor"), str)):
            raise ConnectorError(f"connector {connector!r} in {registry.FILE} has a malformed permission rule")
        out.append({"effect": r["effect"], "action": r["action"], "actor": r["actor"]})
    return out


def _full(connector):
    return (f"connector {connector!r} holds {MAX_RULES} rules at most; replace one with sampo connect allow or deny for the "
            f"same action and actor, or remove one from {registry.FILE} by hand")


def _rules(path, connector):
    """The stored rules of one connector, checked: a malformed one is refused, never read as a missing one."""
    conn = registry.get(path, connector)  # an unknown connector is refused by name
    entry = registry._load(path).get("connectors", {}).get(conn.name, {})
    return _stored(entry, connector)


def _update(path, connector, change, *, expected=None):
    """Apply `change(rules)` to one connector's rule list under the store's lock and write the store back. A refusal
    inside change writes nothing."""
    fd = registry.lock_open(path)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)  # two rule changes at once each keep the other's
        data = registry._load(path)
        entry = data.get("connectors", {}).get(connector)
        if entry is None:
            raise ConnectorError(f"no connector named {registry._shown(connector)}")
        if expected is not None and registry._parse(connector, entry) != expected:
            raise ConnectorError("connector settings changed before recording the rule")
        rules = _stored(entry, connector)
        if len(rules) > MAX_RULES:  # a store hand-edited past the cap is refused, not written back bigger
            raise ConnectorError(_full(connector))
        out = change(rules)
        if len(rules) > MAX_RULES:
            raise ConnectorError(_full(connector))
        entry["perms"] = rules
        c.write_atomic(path, json.dumps(data, indent=2, sort_keys=True) + "\n", mode=0o600)
    finally:
        os.close(fd)
    return out


def update_notify(path, connector, previous, save, *, expected=None, action=None):
    """T-12661. Called under the project lock. Retire previous notification allows before editing the
    target, then persist any new allow last. An interrupted replacement may require setting the target again."""
    actor = "role:notify"
    if action is not None:
        guard_grant("allow")
        if (expected is None or expected.name != connector or not registry.NAME.fullmatch(action)
                or expected.declared_action(action).access != "send"):
            raise ConnectorError("a notify target needs a declared send action")
        if any(not isinstance(a, str) or not registry.NAME.fullmatch(a) for a in previous):
            raise ConnectorError("invalid previous notification action, remove the target before replacing it")
    elif connector not in registry._load(path).get("connectors", {}):
        save()  # a removed connector has no remaining rules
        return

    def check(rules):
        if action is not None and any(r["effect"] != "allow" and _matches(r, action, "send", actor) for r in rules):
            raise ConnectorError("the notification action has a stricter rule")

    # Never let edited metadata select wildcards, access rules, another actor or a restrictive policy.
    old = {a for a in previous if isinstance(a, str) and registry.NAME.fullmatch(a) and a != action}
    if old:
        def retire(rules):
            check(rules)
            rules[:] = [r for r in rules if not (r["actor"] == actor and r["action"] in old and r["effect"] == "allow")]
        _update(path, connector, retire, expected=expected)
    if action is None:
        save()
        return

    def grant(rules):
        check(rules)
        rule = {"effect": "allow", "action": action, "actor": actor}
        if rule not in rules:
            if len(rules) >= MAX_RULES:
                raise ConnectorError(_full(connector))
            rules.append(rule)
        save()  # while the connector is still pinned and before _update writes its grant
    _update(path, connector, grant, expected=expected)


def set_rule(path, connector, effect, action, actor="*"):
    """Make the rule for (action, actor) say `effect`, replacing the one there. Returns the rule."""
    if effect not in EFFECTS:
        raise ConnectorError(f"an effect is one of {', '.join(EFFECTS)}, not {registry._shown(effect)}")
    conn = registry.get(path, connector)
    rule = {"effect": effect, "action": _selector(conn, action), "actor": _actor(actor)}

    def change(rules):
        rules[:] = [r for r in rules if (r["action"], r["actor"]) != (rule["action"], rule["actor"])]
        rules.append(rule)
        return rule

    return _update(path, connector, change)


def revoke(path, connector, action, actor="*"):
    """Remove the rule for (action, actor). A connector with no such rule is refused by name."""
    conn = registry.get(path, connector)
    sel, who = _selector(conn, action), _actor(actor)

    def change(rules):
        left = [r for r in rules if (r["action"], r["actor"]) != (sel, who)]
        if len(left) == len(rules):
            raise ConnectorError(f"connector {connector!r} has no rule for {registry._shown(action)} ({who})")
        rules[:] = left

    _update(path, connector, change)


def rules(path, connector):
    return _rules(path, connector)


def _matches(rule, action, access, actor):
    sel = rule["action"]
    return (rule["actor"] == "*" or rule["actor"] == actor) and \
        (sel == "*" or sel == action or sel == f"access:{access}")


def _caller(actor):
    """A caller is a role or a task. `*` is a rule's wildcard (every actor), never a caller's own identity."""
    if actor == "*":
        raise ConnectorError("a caller is role:NAME or task:T-N, not * (a rule's * covers every caller)")
    return _actor(actor)


def _answer(path, connector, action, who_is, expected=None):
    # Use one snapshot. Rules for a newly configured server must not authorize
    # the previous server, and deciding a rule must never start either one.
    entry = registry._load(path).get("connectors", {}).get(connector)
    if entry is None:
        raise ConnectorError(f"no connector named {registry._shown(connector)}")
    conn = registry._parse(connector, entry)
    if expected is not None and expected != conn:
        raise ConnectorError(f"connector {connector!r} changed: reload it before calling")
    access = conn.declared_action(action).access
    effects = {r["effect"] for r in _stored(entry, connector) if _matches(r, action, access, who_is)}
    for effect in ("deny", "ask", "allow"):  # the most conservative matching effect wins
        if effect in effects:
            return effect
    return DEFAULT


def decide(path, connector, action, actor, *, expected=None):
    """The answer for a call from `actor` to `action` on `connector`: deny, else ask, else allow, else ask (the default).
    No secret is read: this is the rule table alone."""
    return _answer(path, connector, action, _caller(actor), expected)


def in_lane():
    """True in a lane's session (the pilot's child or a builder's session): an agent there must not grant itself."""
    sid = os.environ.get("FOREMAN_SESSION_ID") or ""
    return bool(os.environ.get("SAMPO_LANE_CHILD") or os.environ.get("FOREMAN_LANE_CHILD") or sid.startswith("lane-"))


def guard_grant(effect):
    """Replacing a deny with ask or revoking it can expose a broader allow. Only deny always tightens."""
    if effect in ("allow", "ask", "revoke") and (in_lane() or c.caller_is_lane() or c.caller_is_builder()):
        raise ConnectorError(f"connect {effect} needs a person at the main checkout and cannot run from a lane{c.as_builder()}")


def allowed(path, connector, action, actor, environ=None, *, expected=None):
    """The answer for a call (allow, ask or deny). An allow is refused by name when a secret the connector needs is not
    set (`environ` is the mapping to read it from; None reads the process environment, then secrets.env)."""
    answer = decide(path, connector, action, actor, expected=expected)
    if answer == "allow":
        conn = expected or registry.get(path, connector)
        for ref in conn.secret_refs:
            if not registry._secret(ref, environ):
                raise ConnectorError(f"connector {conn.name!r} needs the secret {ref}, and it is not set")
    return answer


def who(path, connector, action, actor=None):
    """{actor: answer} for `action`: for the one actor given, else for every actor a rule names and for `*`."""
    actors = [_actor(actor)] if actor is not None else sorted({r["actor"] for r in _rules(path, connector)} | {"*"})
    return {a: _answer(path, connector, action, a) for a in actors}


# ---- sampo connect allow | ask | deny | revoke | who ----------------------------------------------------------------------------------
# The subcommands go through cmd's parser, so --json and -p work after them; a refused rule is a ConnectorError.

def _verb(effect):
    def run(args, words):
        from sampo.connectors import cmd
        from sampo import cli
        ns = cmd.parse(effect, words, args, _rule_args)
        guard_grant(effect)
        data = {"connector": ns.name, "action": ns.action, "actor": ns.actor}
        if effect == "revoke":
            revoke(cmd._path(args), ns.name, ns.action, ns.actor)
            data["revoked"] = True
        else:
            set_rule(cmd._path(args), ns.name, effect, ns.action, ns.actor)
            data["effect"] = effect
        cli.out(args, data, f"{effect}: {c.plain(ns.action)} on {c.plain(ns.name)} for {c.plain(ns.actor)}")
        return 0
    return run


def _rule_args(ap):
    ap.add_argument("name")
    ap.add_argument("action")
    ap.add_argument("--for", dest="actor", default="*", help="role:NAME or task:T-N; * for anyone (the default)")


def _who_args(ap):
    ap.add_argument("name")
    ap.add_argument("action", nargs="?", default=None, help="an action; none lists the connector's rules")
    ap.add_argument("--for", dest="actor", default=None, help="one actor: role:NAME, task:T-N or *")


def cmd_who(args, words):
    from sampo.connectors import cmd
    from sampo import cli
    ns = cmd.parse("who", words, args, _who_args)
    path = cmd._path(args)
    if ns.action is None:  # the table: every rule the connector holds, and what no rule answers
        table = rules(path, ns.name)
        data = {"connector": ns.name, "rules": table, "default": DEFAULT}
        lines = [f"{c.plain(r['effect'])}: {c.plain(r['action'])} for {c.plain(r['actor'])}" for r in table] \
            or [f"no rules: every call asks ({DEFAULT})"]
        cli.out(args, data, "\n".join(lines))
        return 0
    answers = who(path, ns.name, ns.action, ns.actor)
    data = {"connector": ns.name, "action": ns.action, "answers": answers}
    lines = [f"{c.plain(ns.action)} on {c.plain(ns.name)}: {c.plain(actor)} {answer}"
             for actor, answer in sorted(answers.items())]
    cli.out(args, data, "\n".join(lines))
    return 0


SUBCOMMANDS = {**{effect: _verb(effect) for effect in (*EFFECTS, "revoke")}, "who": cmd_who}
