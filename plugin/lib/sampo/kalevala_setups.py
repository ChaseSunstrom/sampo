"""Kalevala setups (T-5331, slice of T-4339 Depth): a setup is one generation process a level may vary, its knobs k
(towers at once), share (the fraction of the day cap), caps_max (the newest CAPS_MAX seed entries) and stage_model (the
model a tower exam answers on). A setup's id is the hash of its knobs and its parent's id, so the same knobs under the
same parent are the same setup. variants() moves one knob to a neighbouring allowed value and skips any knob content
already known. adopt() makes a setup the live process of a level as a kalevala act whose undo (undo()) restores the
parent; every adoption and undo appends one span to kalevala/setups.jsonl, so history() reads them back in order and
live() gives the last one, or the defaults when none. trial() makes a candidate live for a while without choosing it
(T-4339: the only way a setup gets results of its own): home() is the chosen setup it goes back to. Nothing here changes what kalevala.step runs: the wiring is T-5338."""
import hashlib
import json
import os

from sampo import core as c
from sampo import kalevala

KNOBS = {
    "k": (1, 2, 3, 4, 5, 6, 8),
    "share": (0.1, 0.2, 0.3, 0.4, 0.5),
    "caps_max": (10, 20, 30, 45, 60),
    "stage_model": ("haiku", "sonnet", "opus"),
}
# the values kalevala uses today: k as the step default, share as half the day cap (kalevala.share), caps_max as
# kalevala.CAPS_MAX, stage_model as the model the exam runs on by default
DEFAULTS = {"k": 4, "share": 0.5, "caps_max": 30, "stage_model": "sonnet"}


def _refuse(knobs):
    """The knobs with every default filled in and each value its allowed one. An unknown knob, or a value that is not
    one of its allowed values (a bool is never one), raises ValueError."""
    if not isinstance(knobs, dict):
        raise ValueError("knobs must be a mapping of knob name to value")
    bad = sorted(str(n) for n in set(knobs) - set(KNOBS))
    if bad:
        raise ValueError(f"unknown knob(s): {', '.join(bad)}")
    out = {}
    for n in KNOBS:
        v = knobs.get(n, DEFAULTS[n])
        if isinstance(v, bool) or v not in KNOBS[n]:
            raise ValueError(f"{n}={v!r} is outside its allowed values {list(KNOBS[n])}")
        out[n] = KNOBS[n][KNOBS[n].index(v)]  # the canonical allowed value (4.0 is 4)
    return out


def _key(knobs):
    return json.dumps(knobs, sort_keys=True)


def setup_id(knobs, parent):
    body = json.dumps({"knobs": knobs, "parent": parent}, sort_keys=True)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()[:12]


def make(knobs=None, parent=None):
    """A setup: its knobs (defaults filled in, others refused), the parent's id (None for a root), and the id."""
    if parent is not None and (not isinstance(parent, str) or not parent):
        raise ValueError("parent must be a setup id or None")
    k = _refuse(knobs or {})
    return {"id": setup_id(k, parent), "parent": parent, "knobs": k}


def check(s):
    """The setup as it must be to be adopted: valid knobs given in full and in their canonical form (5 not 5.0), an id
    that is the hash of them and its parent. Returns a fresh {id, parent, knobs} with nothing else in it."""
    if not isinstance(s, dict):
        raise ValueError("a setup is a mapping with id, parent and knobs")
    k = _refuse(s.get("knobs"))
    if _key(s["knobs"]) != _key(k):
        raise ValueError("knobs must be given in full and in their canonical values")
    if s.get("id") != setup_id(k, s.get("parent")):
        raise ValueError(f"id {s.get('id')!r} is not the hash of its knobs and parent")
    return {"id": s["id"], "parent": s.get("parent"), "knobs": k}


def variants(s, known=()):
    """Each setup one knob away from s: every knob moved to its lower and its higher neighbouring allowed value (where
    there is one), in knob order. Knob content already in s or in known is skipped, so no variant repeats a known one.
    A setup's identity for that check is its knob content: the same knobs under another parent are the same process to
    measure. Callers pass known(p, level) so an undone setup is not offered again."""
    s = check(s)
    seen = {_key(s["knobs"])} | {_key(check(k)["knobs"]) for k in known}
    out = []
    for n, allowed in KNOBS.items():
        i = allowed.index(s["knobs"][n])
        for j in (i - 1, i + 1):
            if 0 <= j < len(allowed):
                v = make(dict(s["knobs"], **{n: allowed[j]}), parent=s["id"])
                if _key(v["knobs"]) not in seen:
                    seen.add(_key(v["knobs"]))
                    out.append(v)
    return out


def _level(level):
    if isinstance(level, bool) or not isinstance(level, int) or level < 1:
        raise ValueError("level must be a whole number of 1 or more")


def _path(p):
    return os.path.join(kalevala.home(p), "setups.jsonl")


def _rows(p, level):
    """The spans of a level in file order. A torn last line (a crash mid-append, no newline) is ignored; any other
    unreadable line raises, since a live setup read past it would be a guess."""
    _level(level)
    try:
        with open(_path(p), encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        return []
    lines = text.splitlines()
    rows = []
    for i, x in enumerate(lines):
        if not x.strip():
            continue
        try:
            rows.append(json.loads(x))
        except ValueError:
            if i == len(lines) - 1 and not text.endswith("\n"):
                break
            raise
    return [r for r in rows if r["level"] == level]


def history(p, level):
    """The spans of a level, oldest first: each with its setup, its time, its act id (None for an undo) and its reason."""
    return _rows(p, level)


def known(p, level, chosen=False):
    """Each setup that has ever been live at a level, once each, in the order they were first live. chosen: only the ones
    that were more than a trial, so a candidate that is being tried stays a candidate."""
    seen, out = set(), []
    for r in _rows(p, level):
        if chosen and r.get("trial"):
            continue
        if r["setup"]["id"] not in seen:
            seen.add(r["setup"]["id"])
            out.append(r["setup"])
    return out


def live(p, level):
    """The setup live at a level: the last span's, or the defaults when none has been adopted."""
    rows = _rows(p, level)
    return dict(rows[-1]["setup"]) if rows else make({})


def home(p, level):
    """The chosen setup of a level: the live one, or during a trial the one it goes back to."""
    rows = [r for r in _rows(p, level) if not r.get("trial")]
    return dict(rows[-1]["setup"]) if rows else make({})


def trial(p, level, setup, reason):
    """Make a child of the chosen setup live until the next choice (setup None: end the trial). The span says it is a trial:
    it chooses nothing, writes no act, and undo() ends it too. True when what is live changed."""
    _level(level)
    s = None if setup is None else check(setup)
    with c.lock(p.dir):
        base, cur = home(p, level), live(p, level)
        if s is not None and s["parent"] != base["id"]:
            raise ValueError(f"setup {s['id']} is a child of {s['parent']}, not of the chosen setup {base['id']}")
        if cur["id"] == (s or base)["id"]:
            return False
        _span(p, level, s or base, reason, act=None, undo=False, trial=s is not None)
    return True


def _span(p, level, s, reason, act, undo, trial=False):
    """Append one span. A torn tail (a crash mid-append, never a complete span) is dropped first, by an atomic rewrite
    of the file; callers hold the project lock."""
    row = c.redact_obj({"level": level, "setup": s, "at": c.now(), "act": act, "undo": undo, "reason": reason,
                        **({"trial": True} if trial else {})})
    os.makedirs(kalevala.home(p), exist_ok=True)
    try:
        with open(_path(p), encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        text = ""
    if text and not text.endswith("\n"):
        text = text[: text.rfind("\n") + 1]
    c.write_atomic(_path(p), text + json.dumps(row, sort_keys=True) + "\n")
    return row


# the act's undo line: T-4339 wired it to the verb `sampo kalevala undo --level N`, which calls undo below
UNDO_LINE = "sampo kalevala undo --level {level} restores this level's parent setup"


def adopt(p, level, setup, reason):
    """Make a setup the live process of a level: it must be valid and a child of the chosen setup, so that undo can
    restore its parent. Writes a 'setup' act (its undo is UNDO_LINE) and the live span."""
    _level(level)
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("adopt needs a reason")
    s = check(setup)
    with c.lock(p.dir):  # read the live setup, check, and write the act and span as one step
        cur = home(p, level)
        if s["parent"] != cur["id"]:
            raise ValueError(f"setup {s['id']} is a child of {s['parent']}, not of the live setup {cur['id']}")
        act = kalevala._act(p, "setup", f"level {level}", reason, undo=UNDO_LINE.format(level=level),
                            level=level, setup=s["id"], parent=s["parent"])
        _span(p, level, s, reason, act=act["id"], undo=False)
    return act


def undo(p, level):
    """Restore the parent of the live setup at a level: appends its span as the live one (the defaults when the parent
    is the root). The span's reason says what the setup was adopted on. Refused when nothing was adopted at the level."""
    _level(level)
    with c.lock(p.dir):
        rows = _rows(p, level)
        if not rows:
            raise ValueError(f"no setup adopted at level {level}: nothing to undo")
        cur = rows[-1]["setup"]
        if cur["parent"] is None:
            raise ValueError(f"level {level} is already at the defaults: nothing to undo")
        parent = next((s for s in [make({})] + known(p, level) if s["id"] == cur["parent"]), None)
        if parent is None:
            raise ValueError(f"the parent {cur['parent']} of live setup {cur['id']} is not known at level {level}")
        why = next((r["reason"] for r in reversed(rows) if r.get("act") and r["setup"]["id"] == cur["id"]), "")
        told = "it was on trial" if rows[-1].get("trial") else f"adopted because {why}" if why else ""
        return _span(p, level, parent, f"undo of {cur['id']}" + (f": {told}" if told else ""), act=None, undo=True)
