"""T-10529 (c1 of T-10492): `sampo connect`, the one verb of the connector layer, with subcommands. add, list, show and kinds
are here; every later child puts its subcommands in a module of its own, listed in MODULES up front: a module that is not
there yet is skipped, and one that is there adds the names in its SUBCOMMANDS ({name: fn(args, words)}) and may register
kinds when imported. No later child edits cli.py or this file."""
import argparse
import importlib
import json

from sampo import core as c
from sampo.connectors import registry

MODULES = (
    "sampo.connectors.fake",  # the in-memory kind
    "sampo.connectors.perms",  # c2: allow, ask, deny, revoke, who
    "sampo.connectors.gateway",  # c3: call
    "sampo.connectors.http",  # c4: the http kind
    "sampo.connectors.outbox",  # c6: outbox
    "sampo.connectors.mcpclient",  # c7: MCP servers
    "sampo.connectors.inbound",  # c8: listen
    "sampo.connectors.chat",  # c9
    "sampo.connectors.issues",  # c9
    "sampo.connectors.mail",  # c10
    "sampo.connectors.calendar",  # c10
    "sampo.connectors.docs",  # c11
    "sampo.connectors.storage",  # c11
    "sampo.connectors.cipipeline",  # c11
    "sampo.connectors.taskuse",  # c12
    "sampo.connectors.health",  # c13: test, history
    "sampo.serve",  # c5: notify-to (this module's other verbs are untouched)
)


def _load():
    """The modules in MODULES that exist, imported. Only the module's own absence is skipped: one that is there and
    fails (or whose own import is missing) raises, so a broken connector module is never silently a missing one."""
    mods = []
    for name in MODULES:
        try:
            mods.append(importlib.import_module(name))
        except ModuleNotFoundError as e:
            if e.name != name:
                raise
    return mods


def subcommands():
    """{name: fn(args, words)}: the built-in ones, then each module's SUBCOMMANDS. A name taken twice is refused."""
    subs = dict(BUILTIN)
    for mod in _load():
        for name, fn in (getattr(mod, "SUBCOMMANDS", None) or {}).items():
            if name in subs:
                raise registry.ConnectorError(f"connect subcommand {name!r} is defined twice ({mod.__name__})")
            subs[name] = fn
    return subs


def parse(prog, words, args, build=None):
    """The one place a subcommand reads its words: `build(parser)` adds its arguments; --json and -p work after the
    subcommand too. A bad call is a UsageError, never argparse's own exit."""
    from sampo import cli

    class Parser(argparse.ArgumentParser):
        def error(self, message):
            raise cli.UsageError(f"sampo connect {prog}: {message}")

    ap = Parser(prog=f"sampo connect {prog}")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("-p", "--project", default=argparse.SUPPRESS)
    if build:
        build(ap)
    ns = ap.parse_args(words)
    if ns.json:
        args.json = True
    if getattr(ns, "project", None):
        args.project = ns.project
    return ns


def _path(args):
    from sampo import cli
    return registry.store_path(cli.resolve(args))


def describe(conn, spawn=True):
    """The connector as data: what list and show print. Names of secrets only. spawn=False lists no actions of a dynamic
    kind, so no stored command starts (add uses it; T-10535)."""
    return {"name": conn.name, "kind": conn.kind, "config": dict(conn.config), "secret_refs": [*conn.secret_refs],
            "registered": conn.kind in registry.kinds(),
            "actions": {n: {"access": a.access, "params": [*a.params]}
                        for n, a in sorted(conn.listed_actions(spawn=spawn).items())}}


def _t(x):
    return c.plain(str(x))  # a hand-edited store can't put escape codes on the screen


def _value(text):
    """A --set value: a number, true, false or null as that; anything else (a JSON list too) as the text."""
    try:
        v = json.loads(text)
    except ValueError:
        return text
    return v if v is None or isinstance(v, (bool, int, float)) else text


def cmd_add(args, words):
    def build(ap):
        ap.add_argument("name")
        ap.add_argument("--kind", required=True, help="the service kind (sampo connect kinds)")
        ap.add_argument("--secret", action="append", default=[], metavar="NAME", help="the NAME of an environment variable or "
                        "secrets.env key holding a credential (never its value; repeatable)")
        ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", dest="sets",
                        help="a plain config value (repeatable)")
    ns = parse("add", words, args, build)
    config = {}
    for item in ns.sets:
        key, eq, val = item.partition("=")
        if not eq:
            raise registry.ConnectorError(f"--set takes KEY=VALUE, and {_t(key)!r} has no =")
        config[key] = _value(val)
    conn = registry.add(_path(args), ns.name, ns.kind, config, ns.secret)
    from sampo import cli
    refs = f"; secrets by name: {', '.join(conn.secret_refs)} (set each in the environment or secrets.env)" if conn.secret_refs else ""
    cli.out(args, describe(conn, spawn=False), f"Added connector {conn.name} ({conn.kind}){refs}.")
    return 0


def cmd_list(args, words):
    parse("list", words, args)
    from sampo import cli
    conns = registry.list_all(_path(args))
    rows = [describe(x) for x in conns]
    lines = [f"{_t(r['name'])}  {_t(r['kind'])}{'' if r['registered'] else ' (kind not registered)'}  "
             f"{', '.join(f'{n}:{a['access']}' for n, a in r['actions'].items())}"
             f"{'  secrets: ' + ', '.join(map(_t, r['secret_refs'])) if r['secret_refs'] else ''}" for r in rows]
    cli.out(args, {"connectors": rows}, "\n".join(lines) if lines else "No connectors: sampo connect add NAME --kind KIND.")
    return 0


def cmd_show(args, words):
    ns = parse("show", words, args, lambda ap: ap.add_argument("name"))
    from sampo import cli
    d = describe(registry.get(_path(args), ns.name))
    lines = [f"{_t(d['name'])}: kind {_t(d['kind'])}" + ("" if d["registered"] else " (not registered: its actions are unknown)")]
    lines += [f"  config {_t(k)} = {_t(v)}" for k, v in sorted(d["config"].items())]
    lines += [f"  secret {_t(r)} (a name: the value is read when a call runs)" for r in d["secret_refs"]]
    lines += [f"  action {n}: {a['access']}({', '.join(a['params'])})" for n, a in d["actions"].items()]
    cli.out(args, d, "\n".join(lines))
    return 0


def cmd_kinds(args, words):
    parse("kinds", words, args)
    from sampo import cli
    data = {n: {a: {"access": x.access, "params": [*x.params]} for a, x in sorted(k.actions.items())}
            for n, k in registry.kinds().items()}
    lines = [f"{n}: {', '.join(f'{a}:{x['access']}' for a, x in acts.items())}" for n, acts in data.items()]
    cli.out(args, {"kinds": data}, "\n".join(lines) if lines else "No kinds are registered.")
    return 0


BUILTIN = {"add": cmd_add, "list": cmd_list, "show": cmd_show, "kinds": cmd_kinds}


def cmd_connect(args):
    from sampo import cli
    try:
        subs = subcommands()
        sub = args.sub
        if sub is None:
            cli.out(args, {"subcommands": sorted(subs)}, "sampo connect SUBCOMMAND: " + ", ".join(sorted(subs)))
            return 0
        if sub not in subs:
            raise registry.ConnectorError(f"unknown connect subcommand {sub!r} (known: {', '.join(sorted(subs))})")
        return subs[sub](args, list(args.words))
    except registry.ConnectorError as e:
        raise cli.UsageError(str(e)) from None
