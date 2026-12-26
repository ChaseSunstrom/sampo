"""T-10570 (k7 of T-10493): pins. A higher layer (the machine or an organization) fixes a setting; narrower layers may only
tighten it. Nothing is clamped silently: a write that would loosen a pinned setting is refused, naming who pinned it and why,
and a value that was already looser when the pin was set stays as it is (pin() reports it, explain() shows it).

How a setting tightens is part of its pin: "lower" (a cap: a lower number is tighter), "higher" (a floor), "order" (a choice:
an earlier choice is tighter) or "none" (the default: fixed exactly, a narrower layer may only repeat the pinned value).
The pins live in state/config/pins.json, one record per key (layer, value, tighten, who, why, at, org); every pin and unpin is
one line in state/config/pins.log.jsonl. layers.set and layers.unset call check() before they write; the pinned layer itself
changes only through pin() and unpin(), and an unreadable pins file refuses every write rather than letting one through.
Stdlib only; a secret_ref's value is never echoed."""
import json
import os

from sampo import core
from sampo.knobs import layers as L
from sampo.knobs import registry

TIGHTEN = ("lower", "higher", "order", "none")
PIN_LAYERS = ("org", "machine")  # a pin sits on a layer above the ones it binds


class Pinned(L.Refused):
    """A write the pins refuse: layers.set turns it into a Refused."""


def _path():
    return os.path.join(core.state_dir(), "config", "pins.json")


def _read():
    path = _path()
    try:
        data = L._read_file(path)
    except L.Refused as e:
        raise Pinned("the pins file cannot be read, so no setting is written until it is fixed: %s" % e) from None
    for key, rec in data.items():
        try:
            knob = L._knob(key)
            _check_pin_args(knob, key, rec["layer"], rec["org"], rec["tighten"], rec["who"], rec["why"])
            rec["value"] = L.validate(key, rec["value"])
        except (ValueError, KeyError, TypeError):
            raise Pinned("invalid pins record, refusing settings changes") from None
    return data


def pins():
    """Every pin: key -> its record."""
    return _read()


def get(key):
    return _read().get(key)


def _tighter(tighten, knob, new, pinned):
    """Is new as tight as pinned, or tighter, under this way of tightening?"""
    if tighten == "lower":
        return new <= pinned
    if tighten == "higher":
        return new >= pinned
    if tighten == "order":
        ch = list(knob.choices)
        return new in ch and pinned in ch and ch.index(new) <= ch.index(pinned)
    return new == pinned


def _shown(knob, value):
    return "(not shown)" if knob.type == "secret_ref" else json.dumps(value)


def _why_text(key, rec, knob):
    how = {"lower": "a narrower layer may only go lower", "higher": "a narrower layer may only go higher",
           "order": "a narrower layer may only move toward the first choice",
           "none": "it is fixed exactly: a narrower layer may only repeat it"}[rec.get("tighten", "none")]
    return ("%s is pinned on the %s layer to %s by %s (%s): %s" %
            (key, rec["layer"], _shown(knob, rec.get("value")), rec.get("who") or "?", rec.get("why") or "no reason given", how))


def check(layer, key, value, reg, unsetting=False, org=None):
    """Raise Pinned when writing value (or unsetting) key on layer would loosen, or change, the pin on key."""
    rec = _read().get(key)
    if rec is None:
        return
    knob = reg.get(key)
    if layer == rec["layer"] == "org" and org and rec.get("org") != org:
        return
    if layer == rec["layer"]:
        raise Pinned("%s: change it with pin, or unpin it first" % _why_text(key, rec, knob))
    if L.LAYERS.index(layer) > L.LAYERS.index(rec["layer"]):
        return  # a layer above the pin: the pin does not bind it
    if unsetting:
        return  # the layer falls back to a value that is as tight as the pin or tighter
    if not _tighter(rec.get("tighten", "none"), knob, value, rec.get("value")):
        raise Pinned("%s; this write would loosen it. Ask %s or unpin it" % (_why_text(key, rec, knob), rec.get("who") or "its owner"))


def _check_pin_args(knob, key, layer, org, tighten, who, why):
    if layer not in PIN_LAYERS:
        raise L.Refused("a pin sits on the %s layer, not %r" % (" or ".join(PIN_LAYERS), layer))
    if layer == "org":
        L._want_name(org, "organization", L._NAME, "lowercase letters, digits, _ . - ; no slash")
    elif org is not None:
        raise L.Refused("a machine pin has no organization")
    if tighten not in TIGHTEN:
        raise L.Refused("tighten is one of %s" % ", ".join(TIGHTEN))
    ok = {"lower": ("int", "float"), "higher": ("int", "float"), "order": ("choice",)}
    if tighten in ok and knob.type not in ok[tighten]:
        raise L.Refused("%s is a %s setting: tighten %s fits only %s" % (key, knob.type, tighten, " or ".join(ok[tighten])))
    if not (isinstance(who, str) and who.strip()) or not (isinstance(why, str) and why.strip()):
        raise L.Refused("a pin names who pins it and why (who, why)")


def _locked_pins():
    return L._locked(_path())


def _event(kind, key, rec):
    path = os.path.join(core.state_dir(), "config", "pins.log.jsonl")
    L._mkdirs(os.path.dirname(path))
    # T-10858 post-merge review: the same appender as the settings log (callers hold _locked_pins), so a torn event is
    # cut back and an earlier fragment never swallows the next event
    L._append_line(path, (json.dumps(dict(rec, event=kind, key=key, at=core.now()), sort_keys=True) + "\n").encode("utf-8"))


def pin(key, value, layer, tighten="none", who=None, why=None, org=None, p=None, task=None, by_agent=False):
    """Pin key to value on layer (org or machine): records the pin and writes the layer under one lock. Returns the record plus
    conflicts: the narrower layers (read with p, task and org) that already hold a looser value, left as they are.
    by_agent: a pin that stands may only be repeated or made tighter; a looser one over it is what unpin keeps for the user."""
    knob = L._knob(key)
    _check_pin_args(knob, key, layer, org, tighten, who, why)
    who, why = L._log_text(who), L._log_text(why)
    L._names(p, task, org)
    try:
        clean = L.REG.validate(key, value)
    except registry.BadValue as e:
        raise L.Refused(str(e)) from None
    with _locked_pins():
        data = _read()
        current = data.get(key)
        if current and (current["layer"], current["org"]) != (layer, org):
            raise L.Refused("unpin the current layer first")
        if current and by_agent:
            was = current.get("tighten", "none")
            if tighten not in (was, "none") or not _tighter(was, knob, clean, current.get("value")):
                raise L.Refused("%s. This pin would loosen it, which is the user's to do: they type sampo config unpin %s, or "
                                "this pin, in a terminal of their own" % (_why_text(key, current, knob), key))
        conflicts = []
        for narrower in L.LAYERS[:L.LAYERS.index(layer)]:
            v = L._stored(narrower, key, p, task, org)
            if v is not L.MISSING and not _tighter(tighten, knob, v, clean):
                conflicts.append({"layer": narrower, "value": v if knob.type != "secret_ref" else None})
        L._chain(key, None, None, org)
        old = L._stored(layer, key, None, None, org)
        L._log_folder()
        rec = {"layer": layer, "value": clean, "tighten": tighten, "who": who, "why": why, "at": core.now(), "org": org}
        L._write_file(_path(), {**data, key: rec})
        try:
            L._write(layer, key, clean, None, None, org)
        except Exception:
            L._write_file(_path(), data)
            raise
        # The pin and its value are both durable at this point. The two audit
        # sinks are independent and failure in one must not suppress the other.
        warnings = []
        uncertain = False
        try:
            L._log_change(knob, layer, key, old, clean, None, None, org, who, why, {})
        except L.WrittenNotLogged as e:
            warnings.append(str(e))
            uncertain = e.may_be_recorded
        try:
            _event("pin", key, dict(rec, value=L._loggable(knob, clean)))
        except (OSError, L.Refused):
            warnings.append("Check state/config/pins.log.jsonl for the pin event.")
            uncertain = True
        if warnings:
            raise L.WrittenNotLogged(f"The {key} pin is active. " + " ".join(warnings), uncertain)
    return dict(rec, key=key, conflicts=conflicts)


def unpin(key, who=None, why=None):
    """Drop the pin on key. The pinned layer keeps the value it holds (now an ordinary value)."""
    L._knob(key)
    with _locked_pins():
        data = _read()
        if key not in data:
            raise L.Refused("%s is not pinned" % key)
        rec = data.pop(key)
        L._write_file(_path(), data)
        # T-10858 review: the unpin has applied once pins.json is written, so an event-log failure reports that state,
        # like pin() does, and is raised after the except so no OSError rides along on __context__
        logged = True
        try:
            _event("unpin", key, {"layer": rec.get("layer"), "who": L._log_text(who), "why": L._log_text(why)})
        except (OSError, L.Refused):
            logged = False
        if not logged:
            raise L.WrittenNotLogged(f"The {key} pin is removed. Check state/config/pins.log.jsonl for the unpin event.",
                                     True)


def explain(key, p=None, task=None, org=None):
    """layers.explain's rows, the pin on key (or None) and loosening: the layers narrower than the pin whose value is
    looser than it (value None for a secret_ref)."""
    knob = L._knob(key)
    rows = L.explain(key, p=p, task=task, org=org)
    rec = get(key)
    if rec and rec["layer"] == "org" and org and rec["org"] != org:
        rec = None
    loosening = []
    if rec is not None:
        narrower = L.LAYERS[:L.LAYERS.index(rec["layer"])]
        for layer, v, is_set in rows:
            if is_set and layer in narrower and not _tighter(rec.get("tighten", "none"), knob, v, rec.get("value")):
                loosening.append({"layer": layer, "value": None if knob.type == "secret_ref" else v})
    return {"rows": rows, "pin": rec, "loosening": loosening}


def render(key, p=None, task=None, org=None):
    """explain() as text: one line per layer, then the pin in words and what loosens it."""
    knob = L._knob(key)
    got = explain(key, p=p, task=task, org=org)
    lines = ["%-8s %s" % (layer, _shown(knob, v) if is_set or layer == L.DEFAULT_LAYER else "-") for layer, v, is_set in got["rows"]]
    if got["pin"]:
        lines.append("pinned: " + _why_text(key, got["pin"], knob) + " (tighten %s)" % got["pin"].get("tighten", "none"))
        lines += ["  loosens the pin: %s layer holds %s (kept as set; the next write there must tighten)"
                  % (x["layer"], "a hidden value" if x["value"] is None else json.dumps(x["value"])) for x in got["loosening"]]
    return "\n".join(lines)
