"""T-10571 (k10 of T-10493): presets and share codes: many settings at once, previewed first.

A preset is a name and a table of registered keys with values (PRESETS; a test holds every key registered and every value valid).
apply(name, layer) writes them to one layer through layers.set, so a pin, a store that refuses a raise, and the registry's own
checks all still apply: such a key is skipped with its reason and the rest are applied. With dry_run it writes nothing and
returns the same rows (old, new, status) for render() to print as a diff. Every applied row carries one batch id, so the history
shows one entry and one undo reverses all of it.

A share code ("sampo1:" and url-safe base64 of a JSON object of key -> value) carries the values a layer holds and nothing about
who or when. import_code() decodes it, checks every key is registered and every value valid BEFORE writing anything, then applies
it like a preset. Stdlib only; a refusal never echoes a value."""
import base64
import binascii
import contextlib
import json
import uuid

from sampo.knobs import layers as L
from sampo.knobs import pins
from sampo.knobs import registry

PRESETS = {
    "cautious": {"autonomy.level": "standard", "drive.on": False, "budget.day": 5.0, "budget.run": 2.0,
                 "budget.stop_percent": 60, "risk.cap": 3.0},
    "frugal": {"budget.day": 8.0, "budget.run": 3.0, "budget.stop_percent": 70, "risk.cap": 4.0},
    "full-auto": {"autonomy.level": "full", "drive.on": True},
}
PREFIX = "sampo1:"
CODE_MAX = 65_536  # characters of a share code
KEY_SHOWN = 64  # characters of a key named in a refusal


def names():
    return sorted(PRESETS)


def keys(name):
    """The keys one preset sets, key -> value (a copy)."""
    if name not in PRESETS:
        raise L.Refused("no preset named %r: want one of %s" % (str(name)[:KEY_SHOWN], ", ".join(names())))
    return json.loads(json.dumps(PRESETS[name]))


def encode(values):
    raw = json.dumps(values, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return PREFIX + base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def decode(code):
    """A share code's key -> value object; anything else is refused."""
    if not isinstance(code, str) or not code.startswith(PREFIX):
        raise L.Refused("not a share code: it starts with %s" % PREFIX)
    body = code[len(PREFIX):].strip()
    if not body or len(code) > CODE_MAX:
        raise L.Refused("not a share code: it is empty or longer than %d characters" % CODE_MAX)
    def distinct(items):
        obj = dict(items)
        if len(items) != len(obj):
            raise ValueError("duplicate field")
        return obj
    try:
        raw = base64.b64decode(body.replace("-", "+").replace("_", "/") + "=" * (-len(body) % 4), validate=True)
        data = json.loads(raw, object_pairs_hook=distinct)
    except (binascii.Error, ValueError, RecursionError):
        raise L.Refused("not a share code: its body cannot be read") from None
    if not isinstance(data, dict) or not data or not all(isinstance(k, str) for k in data):
        raise L.Refused("not a share code: it holds no settings")
    return data


def _clean(values):
    """Every key registered and every value valid, or Refused: nothing has been written yet."""
    out = {}
    for key, value in values.items():
        knob = L._knob(key) if len(key) <= KEY_SHOWN else None
        if knob is None:
            raise L.Refused("a key in the code is too long to be a setting")
        if knob.type == "secret_ref":
            raise L.Refused("a share code cannot contain a secret reference")
        try:
            out[key] = L.REG.validate(key, value)
        except registry.BadValue as e:
            raise L.Refused(str(e)) from None
    return out


def _run(values, label, layer, p, task, org, who, why, dry_run):
    L._check_layer(layer, p, task, org)
    L._names(p, task, org)
    clean = _clean(values)
    with contextlib.nullcontext() if dry_run else pins._locked_pins():
        return _apply(clean, label, layer, p, task, org, who, why, dry_run)


def _apply(clean, label, layer, p, task, org, who, why, dry_run):
    rows = []
    for key, new in clean.items():
        old = L._stored(layer, key, p, task, org)
        row = {"key": key, "old": L._loggable(L._knob(key), old), "was": old is not L.MISSING, "new": new,
               "status": "change", "reason": ""}
        if row["was"] and row["old"] is None:
            row.update(status="skipped", reason="existing value cannot be validated")
        elif old is not L.MISSING and old == new:
            row["status"] = "same"
        else:
            try:
                pins.check(layer, key, new, L.REG, org=org)
                L._check_store(layer, key, new, p)
            except L.Refused as e:
                row["status"], row["reason"] = "skipped", str(e)
        rows.append(row)
    batch = None
    if not dry_run:
        batch = "preset-" + uuid.uuid4().hex
        audit_failed = False
        for row in rows:
            if row["status"] != "change":
                continue
            if audit_failed:
                row.update(status="not-attempted", reason="An earlier change could not be audited.")
                continue
            try:
                L._change_locked(layer, row["key"], row["new"], p, task, org, who, why or label, {"batch": batch})
            except L.WrittenNotLogged as e:  # T-10858: the value is on the layer; only its audit row is missing or unsure
                row["status"], row["reason"] = "written-unlogged", str(e)
                audit_failed = True
            except L.Refused as e:
                row["status"], row["reason"] = "skipped", str(e)
    return {"preset": label, "layer": layer, "dry_run": bool(dry_run), "batch": batch, "rows": rows,
            "applied": 0 if dry_run else sum(1 for x in rows if x["status"] in ("change", "written-unlogged"))}


def apply(name, layer, p=None, task=None, org=None, who=None, why=None, dry_run=False):  # noqa: A001 (the presets verb)
    """Apply preset name to one layer (see the module); returns {preset, layer, dry_run, batch, rows, applied}."""
    return _run(keys(name), "preset %s" % name, layer, p, task, org, who, why, dry_run)


def import_code(code, layer, p=None, task=None, org=None, who=None, why=None, dry_run=False):
    """Apply a share code to one layer: every key and value is checked first; the result is apply()'s."""
    return _run(decode(code), "share code", layer, p, task, org, who, why, dry_run)


def export_code(layer, p=None, task=None, org=None, keys=None):  # noqa: A002 (the verb's word)
    """A share code of the values this layer holds (of just keys, when given); Refused when it holds none. A setting that is
    only shown here (its store takes no write, `read_only`) stays out: no import could set it, and it can name a machine."""
    L._check_layer(layer, p, task, org)
    L._names(p, task, org)
    L._load_catalogue()
    want = list(keys) if keys else [k.key for k in L.REG.all()]
    stores = {"machine": L.ADAPTERS, "project": L.PROJECT_ADAPTERS}.get(layer, {})
    out = {}
    for key in want:
        L._knob(key)
        if getattr(stores.get(key), "read_only", False):
            if keys:
                raise L.Refused("%s is read-only here: a share code cannot set it" % str(key)[:KEY_SHOWN])
            continue
        v = L._stored(layer, key, p, task, org)
        if v is not L.MISSING:
            out[key] = v
        elif keys:
            raise L.Refused("the %s layer does not set %s: nothing to export for it" % (layer, str(key)[:KEY_SHOWN]))
    if not out:
        raise L.Refused("the %s layer sets nothing: there is nothing to export" % layer)
    result = encode(_clean(out))
    if len(result) > CODE_MAX:
        raise L.Refused("too many settings for one share code")
    return result


def render(res):
    """A run's rows as text: one line per key (old -> new, status, and the reason when skipped), a header saying dry run."""
    def show(row, v, was=True):
        return json.dumps(v) if was else "(unset)"
    head = "%s on the %s layer%s" % (res["preset"], res["layer"], " (dry run: nothing written)" if res["dry_run"] else "")
    lines = [head]
    for row in res["rows"]:
        line = "  %-22s %s -> %s  [%s]" % (row["key"], show(row, row["old"], row["was"]), show(row, row["new"]), row["status"])
        lines.append(line + ("  " + row["reason"] if row["reason"] else ""))
    return "\n".join(lines)
