"""T-10566. Local settings, with explicit destinations and a bounded view of the audit trail."""
import json
import os

from sampo import budget, cli, core, hitl
from sampo.knobs import history, layers as L, pins, presets

_WRITES = ("set", "unset", "preset", "undo", "pin", "unpin", "import")
_ARITY = {"set": (2,), "get": (1,), "unset": (1,), "explain": (1,), "preset": (1,),
          "history": (0, 1), "list": (0, 1), "undo": (0, 1), "pin": (2,), "unpin": (1,), "import": (1,), "export": (0,)}
WHO = "sampo config"  # the name a pin or unpin records as its author (T-10570)


def _scope(args):
    op = args.action
    if op != "export" and len(args.words) not in _ARITY.get(op, (0,)):  # export takes any keys to share (T-10571)
        raise L.Refused("wrong argument count. See sampo config --help")
    if args.dry_run and op not in ("preset", "import"):
        raise L.Refused("--dry-run is for preset and import only")
    if args.limit is not None and (op != "history" or not 1 <= args.limit <= 1000):
        raise L.Refused("--limit takes 1 to 1000 history rows")
    if args.why is not None and op not in ("set", "unset", "preset", "pin", "unpin", "import"):
        raise L.Refused("--why requires set, unset, preset, pin, unpin or import")
    if getattr(args, "tighten", None) is not None and op != "pin":  # T-10570: a verb without --tighten has no such attribute
        raise L.Refused("--tighten requires pin")
    layer = args.layer
    if op in _WRITES:
        if not layer:
            raise L.Refused("choose a destination with --layer")
        if (args.task and layer != "task") or (args.org and layer != "org"):
            raise L.Refused("use --task or --org only for its own destination layer")
    elif op == "export":  # T-10571: a share code of one layer's own values
        if not layer:
            raise L.Refused("choose the layer to export with --layer")
    elif layer and op != "history":
        raise L.Refused("--layer is for writes, export and history")
    if args.project or layer == "project" or os.environ.get("FOREMAN_PROJECT"):
        try:
            p = cli.resolve(args, create=False)
        except cli.UsageError:
            if not args.project:
                raise
            # resolve includes the supplied project in ambiguous and unknown-name errors.
            raise L.Refused("Specify one known project by its exact slug. See state/registry.md") from None
    elif op in _WRITES or op in ("history", "export"):
        p = None
    else:
        p = core.find_project(os.getcwd(), create=False)
    scope = dict(p=p.slug if p else None, task=args.task, org=args.org)
    L._names(**scope)
    if op in _WRITES:
        L._check_layer(layer, **scope)
    return scope


def _stored_only(key, layer):
    return (layer not in ("default", "machine", "project")
            or layer == "machine" and key not in L.ADAPTERS
            or layer == "project" and key not in L.PROJECT_ADAPTERS)


def _checked(key, value, *, default=False):
    if key == "budget.horizon" and value == "reset":
        return value
    # An empty reference is legal only as an unset default. A stored name must pass syntax
    # and credential checks before display. Never dereference the name here.
    if default and value == "" and L._knob(key).type == "secret_ref":
        return ""
    return L.validate(key, value)


def _describe(key, scope, detail=False):
    k = L._knob(key)
    result = L.resolve(key, **scope)
    item = dict(key=key, layer=result.layer, value=_checked(key, result.value, default=result.layer == L.DEFAULT_LAYER),
                default=_checked(key, result.default, default=True), stored_only=_stored_only(key, result.layer), help=k.doc)
    if detail:
        values = {layer: _checked(key, value) for layer, value, present in L.explain(key, **scope) if present}
        item["layers"] = values
        pin = pins.get(key)
        if pin and (pin["layer"] != "org" or not scope["org"] or pin["org"] == scope["org"]):
            pinned = None if k.type == "secret_ref" else _checked(key, pin["value"])
            item["pin"] = dict(layer=pin["layer"], value=pinned, tighten=pin["tighten"])
            item["conflicts"] = [layer for layer, value in values.items()
                                 if L.LAYERS.index(layer) < L.LAYERS.index(pin["layer"])
                                 and not pins._tighter(pin["tighten"], k, value, pin["value"])]
    return item


def _line(item):
    label = " (stored only)" if item["stored_only"] else ""
    text = "{} = {} [{}{}] default {}".format(item["key"], json.dumps(item["value"]), item["layer"], label,
                                               json.dumps(item["default"]))
    for field in ("layers", "pin", "conflicts"):
        if field in item:
            text += "\n  " + field + " " + json.dumps(item[field])
    return text


def _native(layer, key):
    return not _stored_only(key, layer) and key not in ("budget.day", "budget.run", "budget.stop_percent")


ONE_WRITER = {"autonomy.level"}  # T-12773: `sampo autonomy` is its one writer at every layer, org and task included


def _allow(layer, key):
    # Existing commands own changes to live authority, risk, and the time-based pacing rules.
    if _native(layer, key) or key in ONE_WRITER:
        raise L.Refused(f"change {key} through its own command. " + L._knob(key).doc)
    if L._knob(key).type == "secret_ref":
        raise L.Refused("private references cannot be edited here")


def _history(args, key, scope):
    rows = []
    for row in history.rows(key, args.layer):
        if any(value and row.get(name) != value for name, value in scope.items()):
            continue
        safe = {name: row[name] for name in ("n", "at", "layer", "p", "task", "org", "key", "was", "old", "value",
                                               "secret", "invalid", "undo_of", "batch") if name in row}
        for name in ("who", "why"):
            safe[name] = core.redact(core.plain(str(row.get(name) or "")))[:200]
        rows.append(safe)
        if len(rows) >= (args.limit or 20):
            break
    return cli.out(args, rows, history.render(rows))


def _write(args, key, scope):
    layer = args.layer
    why = core.redact(core.plain(args.why))[:200] if args.why else None
    if args.action == "pin":  # T-10570: a pin refuses a narrower layer that loosens it, until unpin lifts it
        if key in ONE_WRITER or _native(layer, key):  # F8 (T-10570): a pin writes the same store `config set` refuses
            raise L.Refused(f"change {key} through its own command. " + L._knob(key).doc)
        # a pin's scope names no project, so the caller's own says whether it is confined (a lane's folder); outside one, the process
        here = core.find_project(os.getcwd(), create=False)
        rec = pins.pin(key, args.words[1], layer, tighten=args.tighten or "none", who=WHO, why=why, org=scope["org"], p=scope["p"],
                       task=scope["task"], by_agent=bool(hitl.agent_session() or hitl.confinement(here)))
        return cli.out(args, rec, f"pinned {key} on the {layer} layer ({rec['tighten']}): {rec['why']}")
    if args.action == "unpin":
        current = pins._read().get(key)
        if current is None:
            raise L.Refused(f"{key} is not pinned")
        if current["layer"] != layer:
            raise L.Refused(f"{key} is pinned on the {current['layer']} layer, not {layer}")
        pins.unpin(key, who=WHO, why=why)
        return cli.out(args, {"key": key, "layer": layer, "unpinned": True}, f"unpinned {key} from the {layer} layer")
    if args.action == "undo":
        def guard(row):
            if row["layer"] != layer or any(row.get(k) != v for k, v in scope.items() if k != "p" or layer == "project"):
                raise L.Refused("the latest change has a different destination. Inspect config history first")
            _allow(layer, row["key"])
        rows = history.undo(key, guard=guard)
        return cli.out(args, rows, "\n".join(f"restored {r['key']} from row #{r['n']}" for r in rows))
    if args.action in ("preset", "import"):  # T-10571: a share code applies like a preset, checked key by key
        values = presets.keys(key) if args.action == "preset" else presets.decode(key)
        if not args.dry_run:
            for name in values:
                _allow(layer, name)
        apply = presets.apply if args.action == "preset" else presets.import_code
        result = apply(key, layer, **scope, why=why, dry_run=args.dry_run)
        native = sorted(name for name in values if _native(layer, name))
        result["requires_native"] = native
        for row in result["rows"]:
            row["stored_only"] = _stored_only(row["key"], layer)
        stored = [r["key"] for r in result["rows"] if r["stored_only"]]
        suffix = "\nstored only — " + ", ".join(stored) if stored else ""
        if native:
            suffix += "\npreview only. Use the dedicated commands for " + ", ".join(native)
        cli.out(args, result, presets.render(result) + suffix)
        return 1 if any(r["status"] == "written-unlogged" for r in result["rows"]) else 0
    _allow(layer, key)
    if args.action == "set":
        L.set(layer, key, args.words[1], **scope, why=why)
    else:
        L.unset(layer, key, **scope, why=why)
    item = _describe(key, scope)
    return cli.out(args, item, _line(item))


def _check_storage(scope):
    raw = budget._raw_or_refuse()
    for k in budget.DEFAULTS:
        if k in raw and budget._cap(raw, k) is None:
            raise L.Refused(f"invalid budget.{k} in the budget file")
    history._all(strict=True)
    tables = [L._read_file(L._config("machine.json"))]
    if scope["org"]:
        tables.append(L.org_provider.read(scope["org"]))
    for name, folder in (("p", "project"), ("task", "task")):
        if scope[name]:
            tables.append(L._read_file(L._config(folder, scope[name] + ".json")))
    known = {k.key for k in L.REG.all()}
    for table in tables:
        if table.keys() - known:
            raise L.Refused("unknown setting in the selected configuration files")
        for key, value in table.items():
            L.validate(key, value)


def _run(args):
    scope = _scope(args)
    L._load_catalogue()
    op = args.action
    key = args.words[0] if args.words else None
    if op == "serve":
        if args.task or args.org or getattr(args, "json", False):
            raise L.Refused("serve takes only an optional project")
        from sampo.knobs import page
        return page.run(scope["p"])
    if op == "presets":
        data = {name: presets.keys(name) for name in presets.names()}
        return cli.out(args, data, json.dumps(data, indent=2))
    if key and op not in ("preset", "list", "import") and key not in {k.key for k in L.REG.all()}:
        raise L.Refused("unknown setting. See sampo config list")
    if op == "export":  # T-10571: the share code `config import` takes, for the same layer; KEY... shares only those
        code = presets.export_code(args.layer, keys=list(args.words) or None, **scope)
        return cli.out(args, {"code": code, "layer": args.layer}, code)
    if op in _WRITES:
        return _write(args, key, scope)
    if op == "history":
        return _history(args, key, scope)
    if op in ("get", "explain"):
        item = _describe(key, scope, detail=op == "explain")
        return cli.out(args, item, _line(item))
    if op == "check":
        _check_storage(scope)
    rows = [_describe(k.key, scope, detail=op == "check") for k in L.REG.all() if not key or k.area == key]
    if not rows:
        raise L.Refused("unknown area. See sampo config list")
    if op == "diff":
        rows = [row for row in rows if row["value"] != row["default"]]
    if op == "check":
        if any(row.get("conflicts") for row in rows):
            raise L.Refused("settings conflict with a pin. See config explain KEY")
        return cli.out(args, {"ok": True, "checked": len(rows)}, f"checked {len(rows)} registered settings")
    return cli.out(args, rows, "\n".join(map(_line, rows)) or "no differences from defaults")


def cmd(args):
    try:
        return _run(args)
    except (L.Refused, budget.BudgetError) as e:
        raise cli.UsageError(core.redact(str(e))) from None
