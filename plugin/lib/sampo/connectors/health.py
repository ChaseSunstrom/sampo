"""T-10536 (c13 of T-10492): `sampo connect test NAME` runs a connector's safe probe, `sampo connect history [NAME]` lists its
recent calls from the ledger, and doctor's connectors check (check_connectors in doctor.py) warns on a connector whose last
three calls all failed.

The probe is read-only by construction: it runs the kind's first read action (a read looks, it never changes the service)
with every parameter set to a placeholder, through gateway.call, so perms and the mode still apply and its call is logged
like any other. A kind with no read action is refused before anything runs, so no send is ever made by a probe. A probe
with no perms rule is held for a person like any other call (sampo connect answer)."""
from sampo.connectors import gateway, registry
from sampo.connectors.registry import ConnectorError

PROBE_ACTOR = "role:connect-test"  # the probe's caller: perms rules name it like any role
PROBE_VALUE = "sampo-probe"  # every parameter of the probed read gets this placeholder
HISTORY_LIMIT = 20
FAILS_IN_A_ROW = 3  # doctor warns on this many failed calls in a row for one connector


def probe_action(conn):
    """The read action a probe runs: the first (by name) whose access is read, or None when the kind has none."""
    acts = registry.kind(conn.kind).actions
    reads = sorted(n for n, a in acts.items() if a.access == "read")
    return reads[0] if reads else None


def probe(path, name, *, environ=None, ledger=None, notifier=None, timeout=gateway.DEFAULT_TIMEOUT):
    """Run the probe of connector `name` through the gateway. Refused (ConnectorError) when it has no read action: then
    nothing runs and nothing is logged."""
    conn = registry.get(path, name)
    action = probe_action(conn)
    if action is None:
        raise ConnectorError(f"connector {name!r} (kind {conn.kind}) has no read action to probe, so nothing was sent")
    params = registry.kind(conn.kind).actions[action].params
    args = {p: PROBE_VALUE for p in params}
    return gateway.call(path, name, action, args, PROBE_ACTOR, environ=environ, ledger=ledger, notifier=notifier,
                        timeout=timeout)


def history(events, name=None, limit=HISTORY_LIMIT):
    """The recent connector calls, newest first, from ledger envelopes (oldest first, as the ledger keeps them): one row
    each, with the connector, action, status, reason (the call's error, redacted by the gateway) and caller."""
    rows = []
    for e in reversed(events):
        if e.get("event") != "connector_call":
            continue
        d = e.get("data") or {}
        if name and d.get("connector") != name:
            continue
        rows.append({"ts": e.get("ts", ""), "connector": d.get("connector"), "action": d.get("action"),
                     "status": d.get("status"), "reason": d.get("error") or "", "actor": d.get("actor")})
        if len(rows) >= limit:
            break
    return rows


def failing_connectors(events):
    """The connectors whose last FAILS_IN_A_ROW calls all failed, from ledger envelopes oldest first. Only calls that ran
    count: a success clears the streak, while a held (pending) or refused (denied) call is skipped, as it never reached
    the service."""
    last = {}
    for e in events:
        if e.get("event") != "connector_call":
            continue
        d = e.get("data") or {}
        name = d.get("connector")
        if d.get("status") not in ("done", "failed"):
            continue
        last[name] = (last.get(name, []) + [d.get("status")])[-FAILS_IN_A_ROW:]
    return sorted(n for n, st in last.items() if len(st) == FAILS_IN_A_ROW and all(s == "failed" for s in st))


def cmd_test(args, words):
    from sampo import cli
    from sampo.connectors import cmd
    def build(ap):
        ap.add_argument("name", help="the connector to probe")
        ap.add_argument("--timeout", type=float, default=gateway.DEFAULT_TIMEOUT, help=f"seconds, up to {gateway.MAX_TIMEOUT:g}")
    ns = cmd.parse("test", words, args, build)
    p = cli.resolve(args)
    notices = []
    res = probe(registry.store_path(p), ns.name, ledger=gateway._ledger_for(p, PROBE_ACTOR), notifier=notices.append,
                timeout=ns.timeout)
    res.notice = " ".join(notices)
    return gateway._report(args, res, "test", ns.name)


def cmd_history(args, words):
    from sampo import cli
    from sampo import core as c
    from sampo.connectors import cmd
    def build(ap):
        ap.add_argument("name", nargs="?", default=None, help="only this connector's calls (all when omitted)")
        ap.add_argument("--limit", type=int, default=HISTORY_LIMIT, help=f"how many calls, newest first (default {HISTORY_LIMIT})")
    ns = cmd.parse("history", words, args, build)
    if ns.limit < 1:
        raise ConnectorError(f"--limit is 1 or more, not {ns.limit}")
    p = cli.resolve(args)
    if ns.name:
        registry.get(registry.store_path(p), ns.name)  # an unknown name is refused by name
    rows = history(c.ledger_events(p, kinds=["connector_call"]), ns.name, ns.limit)
    lines = [f"{r['ts']}  {r['connector']}.{r['action']}  {r['status']}  {r['reason']}".rstrip() for r in rows] \
        or ["no connector calls yet"]
    cli.out(args, {"history": rows}, "\n".join(c.plain(x) for x in lines))
    return 0


SUBCOMMANDS = {"test": cmd_test, "history": cmd_history}
