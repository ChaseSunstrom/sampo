"""T-10568 (k6 of T-10493): history, undo and diff over state/config/log.jsonl.

layers.set and layers.unset append one row per change: who, when (at), layer, key, the project, task or organization it was
for, the value before (old, was) and after (value), and why. rows() reads them newest first, each with n, its 1-based line in
the log (the number undo rows name in undo_of). A row of a secret_ref key holds no value at all: it says secret, so the log can
never leak a secret and its change cannot be undone from the log. Rows that share a batch are one entry (a preset applied, an
undo of one): entries() groups them, and undo() reverses the newest entry that is not yet undone.

undo() goes through layers.set and layers.unset, the same write path as the change, so a pinned key or a store that refuses
(a raised cap) refuses the undo with its own reason and nothing is written. It also refuses when the layer no longer holds
the value the row set (something outside the log changed it) unless force. Stdlib only."""
import json
import os
import uuid

from sampo import core
from sampo.knobs import layers as L, pins


def _path():
    return os.path.join(core.state_dir(), "config", "log.jsonl")


def _all(strict=False):
    """List readable history. Any gap blocks undo since it could hide a newer change."""
    try:
        with open(_path(), "rb") as f:
            lines = f.readlines()
    except FileNotFoundError:
        return []
    out = []
    for n, line in enumerate(lines, 1):
        try:
            rec = json.loads(line)
            if not isinstance(rec, dict) or not isinstance(rec.get("key"), str):
                raise ValueError
            if rec.get("batch") is not None and not isinstance(rec["batch"], str):
                raise ValueError
            scope = rec.get("p"), rec.get("task"), rec.get("org")
            L._names(*scope)
            L._check_layer(rec.get("layer"), *scope)
        except (ValueError, TypeError, RecursionError):
            if strict:
                raise L.Refused("incomplete settings history at row #%d" % n) from None
            continue
        try:
            knob = L._knob(rec["key"])
        except L.Refused:
            knob = None
        # Older releases did not mark reference rows. Never display an unrecognized value.
        if rec.get("secret") or knob is None or knob.type == "secret_ref":
            rec.update(secret=True, old=None, value=None)
        else:
            for field in ("old", "value"):
                if rec.get(field) is not None:
                    rec[field] = L._loggable(knob, rec[field])
                    if rec[field] is None:
                        rec["invalid"] = True
        for field in ("who", "why"):
            if field in rec:
                rec[field] = L._log_text(rec[field])
        out.append(dict(rec, n=n))
    return out


def rows(key=None, layer=None, limit=None):
    """The change rows newest first, optionally of one key or layer, at most limit."""
    out = [r for r in reversed(_all()) if (key is None or r["key"] == key) and (layer is None or r["layer"] == layer)]
    return out[:limit] if limit else out


def _undone(allrows):
    return {r["undo_of"] for r in allrows if isinstance(r.get("undo_of"), int)}


def entries(key=None):
    """Newest first: each entry is the list of rows one change made (rows with one batch id are one entry), the rows of an
    undo included. Entries with every row undone are left in; see pending()."""
    return _entries(_all(), key)


def _entries(records, key):
    allrows = [r for r in records if key is None or r["key"] == key]
    groups, order = {}, []
    for r in allrows:
        gid = r.get("batch") or ("n", r["n"])
        if gid not in groups:
            groups[gid] = []
            order.append(gid)
        groups[gid].append(r)
    return [groups[g] for g in reversed(order)]


def pending(key=None, *, strict=False):
    """The entries undo may still reverse, newest first: no undo row of its own, and some row not yet undone."""
    records = _all(strict)
    done = _undone(records)
    out = []
    for entry in _entries(records, key):
        if any(isinstance(r.get("undo_of"), int) for r in entry):
            continue  # an undo is not itself undone: undo again goes further back
        todo = [r for r in entry if r["n"] not in done]
        if todo:
            out.append(todo)
    return out


def _shown(row, field):
    if row.get("secret"):
        return "(secret)"
    if field == "old" and not row.get("was", True):
        return "(unset)"
    v = row.get(field)
    return "(unset)" if v is None and field == "value" else json.dumps(v)


def _scope(row):
    return " ".join(s for s in ("p=%s" % row["p"] if row.get("p") else "", "task=%s" % row["task"] if row.get("task") else "",
                                "org=%s" % row["org"] if row.get("org") else "") if s)


def render(rs):
    """One line per row: #n, when, who, layer (and its scope), key, old -> new, why."""
    lines = []
    for r in rs:
        head = "#%d %s %s %s%s %s" % (r["n"], r.get("at", "?"), r.get("who") or "?", r["layer"],
                                      (" " + _scope(r)) if _scope(r) else "", r["key"])
        why = "  (%s)" % r["why"] if r.get("why") else ""
        undo = "  [undo of #%d]" % r["undo_of"] if isinstance(r.get("undo_of"), int) else ""
        lines.append("%s  %s -> %s%s%s" % (head, _shown(r, "old"), _shown(r, "value"), why, undo))
    return "\n".join(lines) if lines else "no settings changes yet"


def _now_value(row):
    return L._stored(row["layer"], row["key"], row.get("p"), row.get("task"), row.get("org"))


def _same(now, row):
    if row.get("value") is None:
        return now is L.MISSING
    return now is not L.MISSING and now == row["value"]


def _check_row(row, force):
    if row.get("secret"):
        raise L.Refused("%s is a secret setting: the history holds no secret value, so it cannot be undone from the log; "
                        "set it again by hand" % row["key"])
    if "was" not in row:
        raise L.Refused("row #%d predates the old value being logged: it has no old value to restore; "
                        "set %s by hand" % (row["n"], row["key"]))
    if (type(row["was"]) is not bool or row.get("invalid") or "value" not in row
            or (row["was"] and row.get("old") is None)):
        raise L.Refused("incomplete value in settings row #%d" % row["n"])
    layer, key = row["layer"], row["key"]
    old = L.validate(key, row["old"]) if row["was"] else L.MISSING
    pins.check(layer, key, old, L.REG, unsetting=old is L.MISSING, org=row.get("org"))
    L._chain(key, row.get("p"), row.get("task"), row.get("org"))
    L._check_store(layer, key, old, row.get("p"))
    now = _now_value(row)
    # T-10858 review: a reversal that was written but not logged leaves its row pending with the layer already holding
    # the row's old value; undoing it again only records that undo (the same value is written), so it is not refused as
    # changed. Any other value set outside the log is still refused without force.
    restored = now is L.MISSING if old is L.MISSING else (now is not L.MISSING and now == old)
    if not force and not restored and not _same(now, row):
        raise L.Refused("%s on the %s layer has changed since row #%d (something outside this log set it): "
                        "undo is refused so it does not overwrite that; use force to put the old value back anyway"
                        % (row["key"], row["layer"], row["n"]))


def _restore(row, who, batch):
    extra = {"undo_of": row["n"], "batch": batch}
    clean = L.validate(row["key"], row["old"]) if row["was"] else L.MISSING
    now = _now_value(row)
    # Review: a layer already back at the old value (an unlogged reversal, or put back by hand) is recorded as such, so
    # the undo row never reads as a change this command made
    held = now is L.MISSING if clean is L.MISSING else (now is not L.MISSING and now == clean)
    why = "undo of #%d" % row["n"] + (" (the layer already held its old value)" if held else "")
    if clean is L.MISSING and now is L.MISSING:
        # T-10858 review: an unset reversal written earlier without its audit row; nothing is left to write (an absent
        # value is no change), so record the undo row itself, or the row would stay pending for good
        prior = L.validate(row["key"], row["value"]) if row.get("value") is not None else L.MISSING
        L._log_change(L._knob(row["key"]), row["layer"], row["key"], prior, clean, row.get("p"), row.get("task"),
                      row.get("org"), who, why, extra)
    else:
        L._change_locked(row["layer"], row["key"], clean, row.get("p"), row.get("task"), row.get("org"), who, why, extra)
    return {"n": row["n"], "layer": row["layer"], "key": row["key"], "restored": row["old"] if row["was"] else None,
            "unset": not row["was"]}


def undo(key=None, who=None, force=False, *, guard=None):
    """Reverse the newest change that is not undone (of key, when given): one row, or a whole batch (newest row first).
    Returns one dict per row restored (n, layer, key, restored, unset). Refused as L.Refused, nothing written, when there is
    nothing to undo, a row is a secret's or predates old values, the layer changed since, or the write path refuses (a pin)."""
    with pins._locked_pins():
        return _undo_locked(key, who, force, guard)


def _undo_locked(key, who, force, guard):
    todo = pending(key, strict=True)
    if not todo:
        raise L.Refused("nothing to undo%s" % (" for %s" % key if key else ""))
    entry = list(reversed(todo[0]))  # a batch is reversed newest row first, so a key set twice ends at its first old value
    seen = set()
    for row in entry:  # every row is checked before one is written; a key set twice in a batch is checked at its newest row
        if guard is not None:
            guard(row)
        ident = (row["layer"], row["key"], row.get("p"), row.get("task"), row.get("org"))
        _check_row(row, force or ident in seen)
        seen.add(ident)
    batch = uuid.uuid4().hex if len(entry) > 1 else None
    done = []
    for i, row in enumerate(entry):
        # Each failure is turned into its message inside the except and raised after it, so no cause rides along on
        # __context__ (post-merge review); a stop before the last row names the rows that remain (undo again for them)
        failure = None
        try:
            done.append(_restore(row, who, batch))
        except L.WrittenNotLogged as e:
            restored = ", ".join("#%d" % n for n in [d["n"] for d in done] + [row["n"]])
            rest = ", ".join("#%d" % r["n"] for r in entry[i + 1:])
            failure = L.WrittenNotLogged(f"{e} (rows already reversed: {restored}"
                                         + (f"; undo again for the rest: {rest})" if rest else ")"), e.may_be_recorded)
        except L.Refused as e:
            if not done:
                raise
            failure = L.Refused("%s (rows already reversed: %s; undo again for the rest)"
                                % (e, ", ".join("#%d" % d["n"] for d in done)))
        except OSError as e:  # a store write failed (a full disk): name the rows already reversed, never the error's text
            if not done:
                raise
            failure = L.Refused("writing row #%d failed (%s) (rows already reversed: %s; undo again for the rest)"
                                % (row["n"], type(e).__name__, ", ".join("#%d" % d["n"] for d in done)))
        if failure is not None:
            raise failure
    return done


def diff(since=0, until=None, key=None):
    """The net change per (layer, scope, key) over the rows numbered above since (and up to until): the value before the
    first row and after the last; a key that ends where it began is left out, and a secret's value is never shown.
    One dict per change: layer, key, p, task, org, old, new, secret."""
    seen, order = {}, []
    for r in _all():
        if r["n"] <= since or (until is not None and r["n"] > until) or (key and r["key"] != key):
            continue
        ident = (r["layer"], r["key"], r.get("p"), r.get("task"), r.get("org"))
        if ident not in seen:
            seen[ident] = [r, r]
            order.append(ident)
        else:
            seen[ident][1] = r
    out = []
    for ident in order:
        first, last = seen[ident]
        old, new = first.get("old"), last.get("value")
        secret = bool(first.get("secret") or last.get("secret"))
        if not secret and old == new and bool(first.get("was")) == (last.get("value") is not None):
            continue
        out.append({"layer": ident[0], "key": ident[1], "p": ident[2], "task": ident[3], "org": ident[4],
                    "old": None if secret else old, "new": None if secret else new, "secret": secret})
    return out
