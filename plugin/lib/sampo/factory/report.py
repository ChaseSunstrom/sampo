"""The one shape a machine's report may have (the browser reading of 2026-12-22): rebuild() makes every session, lane, train, task count
and feed row anew from the fields listed here, each with its type, length or range, and each list with its cap. A report is
the word of one machine and every member's page draws it, so what is not listed never reaches the store, a page or the map.
machines.py runs it when a report comes in and again when a stored one is read, so a row an older build stored is judged by
the same rule. What it leaves out is counted under "dropped", which the Machines page shows: nothing goes missing in silence.
Stdlib only."""
import datetime
import math
import re
import time

from sampo.factory import collab

DEPTH_MAX = 8  # the deepest a report may be nested; its own fields need 6
NAME_MAX = 64
NOTED_MAX = 8  # the places "dropped" names; its counts are of all of them
OTHER = "other"  # a stage this build does not know: its lane is drawn and counted under this one name
STAGES = frozenset((
    "captured", "planning", "ready", "executing", "building", "verifying", "verify", "review", "documenting", "auditing", "closing",
    "in train", "gating", "landing", "landed", "trunk", "blocked", "deferred", "parked", "queued", "brief", "plan", "build", "fix", "train",
    "land", OTHER))
# what live.report also sends and the hub does not keep: no view reads it, so leaving it out is no news
UNKEPT = frozenset(("at", "projects", "replies", "commitments", "usage", "verify_store", "machine_id", "name", "dropped"))
_TIME = re.compile(r"[0-9T:.+Z -]{4,40}")
_HIDDEN = collab._CONTROL  # terminal controls, direction marks and characters that hide text; a tab and a newline are spaces here


def shown_text(v):
    """Text as a page may show it: on one line, with nothing in it that hides or reorders what is read."""
    return _HIDDEN.sub("", re.sub(r"[\t\n]", " ", v)).encode("utf-8", "ignore").decode("utf-8")


class _Bad(Exception):
    """A value that is not its field's: the field is left out."""


def _text(cap, key=False):
    """Text of at most `cap` characters. A longer one is cut; a key (an id, a name rows are matched by) is refused instead,
    since a cut one would be another's."""
    def check(v, note):
        if not isinstance(v, str):
            raise _Bad
        out = shown_text(v)
        if key and (not out.strip() or len(out) > cap):
            raise _Bad
        if len(out) != len(v) or len(out) > cap:
            note(1)
        return out[:cap]
    return check


def _number(low, high, whole=False):
    def check(v, note):
        if isinstance(v, bool) or not isinstance(v, int if whole else (int, float)) or not low <= v <= high:  # NaN fails both
            raise _Bad
        return v
    return check


def _when(v, note):
    """A time: an ISO stamp as text, or epoch seconds."""
    if isinstance(v, str) and _TIME.fullmatch(v):
        return v
    return _number(0, 1e11)(v, note)


def too_far(v):
    """Whether a time is more than a day ahead of this hub's clock. A stamp that can't be read is not: a page draws none for it."""
    if isinstance(v, str):
        try:
            when = datetime.datetime.fromisoformat(v.strip().replace("Z", "+00:00"))
            v = (when if when.tzinfo else when.replace(tzinfo=datetime.timezone.utc)).timestamp()
        except OverflowError:
            return True
        except ValueError:
            return False
    return v > time.time() + 86400


def _past(v, note):
    """A time of something that has happened. One far in the future is a wrong clock's, and it would sort before all others."""
    if too_far(_when(v, note)):
        raise _Bad
    return v


def _flag(v, note):
    if not isinstance(v, bool):
        raise _Bad
    return v


def _stage(v, note):
    text = _text(32, key=True)(v, note)
    if text.lower() in STAGES:
        return text
    note(1)
    return OTHER


def _sha(v, note):
    if not isinstance(v, str) or not re.fullmatch(r"[0-9a-f]{40}", v):
        raise _Bad
    return v


def _obj(fields, need=()):
    """An object of `fields` ({name: check}); one without the `need`ed ones is refused. None stands for "not known"."""
    def check(v, note, at=""):
        if not isinstance(v, dict):
            raise _Bad
        out = {}
        for k in v:
            if k not in fields:
                note(1, at + _shown(k))
            elif v[k] is None:
                out[k] = None
            else:
                try:
                    out[k] = _run(fields[k], v[k], note, at + k)
                except _Bad:
                    note(1, at + k)
        if any(out.get(k) is None for k in need):
            raise _Bad
        return out
    check.nested, check.holds = True, fields  # holds: what it reads, for the test that compares it with a whole report
    return check


def _rows(item, cap):
    """A list of at most `cap` items: the first ones, each its own check's; an item that is not is left out."""
    def check(v, note, at=""):
        if not isinstance(v, list):
            raise _Bad
        out = []
        for x in v[:cap]:
            try:
                out.append(_run(item, x, note, at))
            except _Bad:
                note(1, at, row=True)
        if len(v) > cap:
            note(len(v) - cap, at, row=True)
        return out
    check.nested, check.holds = True, item
    return check


def _run(check, value, note, at):
    if getattr(check, "nested", False):
        return check(value, note, at + "." if at and not at.endswith(".") else at)
    return check(value, lambda n: note(n, at.rstrip(".")))


def _shown(key):
    """A field's name as a note may carry it."""
    return key if isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_ -]{1,40}", key) else "?"


_id, _name, _title, _word = _text(NAME_MAX, key=True), _text(NAME_MAX), _text(300), _text(32)
_model = _text(120)
_n, _usd, _pc, _secs = _number(0, 10 ** 7, whole=True), _number(0, 1e8), _number(0, 100), _number(0, 1e9)

_train = _obj({"id": _id, "state": _word, "started": _past, "round": _n, "gates": _obj({"done": _n, "total": _n})}, ("id",))
FIELDS = {
    "sessions": _rows(_obj({"id": _id, "project": _name, "task": _name, "model": _model, "context_pct": _pc, "seen": _past}, ("id",)), 300),
    "lanes": _rows(_obj({"task": _id, "title": _title, "project": _name, "stage": _stage, "model": _model, "started": _past, "step": _n,
                         "steps": _n, "head": _sha, "why": _title, "train": _train}, ("task",)), 1000),  # an older agent sends the whole train with the lane
    "trains": _rows(_train, 60),
    "tasks": _obj({"active": _n, "queued": _n, "blocked": _n, "done_today": _n, "done": _n}),
}
# T-13761: the overview feeds a report may carry (live.feeds): what landed on the trunk in 24 h, today's spend against the
# day's cap, the weekly allowance, the task in focus, the guard's last hour and the queue's next tasks. T-11284, T-11481: the
# live map also draws the load, the test slots and classes, the running jobs and the big tasks. T-2740: the newest `sampo code`
# runs, for a task's page; T-10555: what waits for a yes. Each is optional.
FEEDS = {
    "landed": _obj({"window_h": _number(1, 168), "lanes": _n, "trains": _n, "left_out": _n, "min_per_lane": _number(0, 1e6),
                    "landings": _rows(_obj({"at": _past, "tasks": _rows(_id, 20)}, ("at", "tasks")), 120),
                    "recent_trains": _rows(_obj({"at": _past, "lanes": _n, "left_out": _n, "seconds": _secs, "gate_s": _secs}, ("at",)), 24)}),
    "spend_day": _obj({"day": _text(16), "usd": _usd, "assumed": _usd, "cap": _usd, "pooled": _number(1, 1000, whole=True), "hourly": _rows(_usd, 48),
                       "hour0": _past}),
    "allowance": _obj({"used": _number(0, 1000), "gone": _number(0, 1), "projected": _number(0, 1e5), "resets_at": _when, "full_at": _when,
                       "read_at": _past, "series": _rows(_number(0, 1000), 120)}),
    "focus": _obj({"project": _name, "id": _id, "title": _title, "type": _word, "tier": _word, "stage": _stage,
                   "steps_done": _number(0, 1000, whole=True), "steps_total": _number(0, 1000, whole=True), "step_text": _title,
                   "criteria_done": _number(0, 1000, whole=True), "criteria_total": _number(0, 1000, whole=True),
                   "criteria": _rows(_obj({"text": _title, "ok": _flag}, ("text",)), 20)}, ("id",)),
    "guard": _obj({"window_s": _secs, "allowed": _number(0, 10 ** 9, whole=True), "refused": _number(0, 10 ** 9, whole=True),
                   "rules": _rows(_obj({"rule": _text(80), "n": _number(0, 10 ** 9, whole=True)}, ("rule",)), 20)}),
    "queue": _rows(_obj({"id": _id, "title": _title, "type": _word, "tier": _word, "status": _word, "step": _word, "stage": _stage,
                         "project": _name}, ("id",)), 120),
    "load": _obj({"cpu": _pc, "mem": _pc, "disk": _pc}),
    "tests": _obj({"slots": _n, "used": _n, "private": _n, "green": _n, "failing": _rows(_text(200, key=True), 120),
                   "running": _rows(_obj({"class": _text(200, key=True), "on": _name}, ("class",)), 120)}),
    "jobs": _rows(_obj({"project": _name, "kind": _name, "name": _text(80), "since": _past, "elapsed": _secs, "typical": _secs,
                        "ratio": _number(0, 1e6), "last": _title,
                        "progress": _obj({"done": _number(0, 1e12), "total": _number(0, 1e12), "eta_s": _secs})}), 60),
    "bigs": _rows(_obj({"project": _name, "id": _id, "title": _title, "tier": _word, "done": _n, "total": _n, "wave": _n, "waves": _n,
                        "children": _rows(_obj({"id": _id, "status": _word}, ("id",)), 120)}, ("id",)), 40),
    "gates": _rows(_obj({"train": _text(80, key=True), "gate": _name, "result": _word}, ("train", "gate")), 60),
    "runs": _rows(_obj({"task": _id, "at": _past, "state": _word, "steps": _n, "fixes": _n, "refused": _n, "checks": _n, "passed": _n},
                       ("task",)), 60),
    "asks": _rows(_obj({"id": _id, "text": _text(400), "expires": _when, "note": _text(400)}, ("id",)), 60),
}
KINDS = {k: list if k in ("queue", "jobs", "bigs", "gates", "runs", "asks") else dict for k in FEEDS}  # what a page reads each as
WORDS = {"os": _id, "version": _id,  # T-12776: the machine's system and Sampo's version
         "orders": _rows(_word, 10),  # T-12761: the orders this machine takes from the hub (orders.takes)
         "held": _rows(_obj({"id": _id, "title": _title, "project": _name}, ("id",)), 120),  # what was held from there (orders.held)
         "targets": _rows(_obj({"name": _id, "kind": _word, "project": _name}, ("name", "kind", "project")), 60)}  # T-12211: where it deploys for the hub (deploy_jobs.listed)
_ALL = {**FIELDS, **FEEDS, **WORDS}


def too_deep(value, limit=DEPTH_MAX):
    """Whether a value read from JSON is nested deeper than `limit`, without recursion."""
    level = [value]
    for _ in range(limit + 1):
        level = [y for x in level if isinstance(x, (dict, list)) for y in (x.values() if isinstance(x, dict) else x)]
        if not level:
            return False
    return True


def rebuild(report):
    """The report this hub keeps and shows of `report`, an object: its known fields and nothing else, always with sessions, lanes,
    trains and tasks. "dropped" says how many fields and rows were left out, in all and since it was stored, and where."""
    count, names = {"fields": 0, "rows": 0}, []
    before = report.get("dropped")
    if isinstance(before, dict):
        for k in count:
            count[k] = before[k] if isinstance(before.get(k), int) and 0 <= before[k] <= 10 ** 9 else 0
        names = [n for n in before.get("names", ()) if _shown_at(n)][:NOTED_MAX] if isinstance(before.get("names"), list) else []

    def note(n, at="", row=False):
        count["rows" if row else "fields"] += n
        at = at.rstrip(".")
        if at not in names and len(names) < NOTED_MAX:
            names.append(at)
    out = {k: {} if k == "tasks" else [] for k in FIELDS}
    for k, v in report.items():
        if k in UNKEPT or v is None:
            continue
        if k not in _ALL:
            note(1, _shown(k))
            continue
        try:
            got = _run(_ALL[k], v, note, k)
            if got or not v or k not in FEEDS:  # a feed that had something and has nothing left was not reported
                out[k] = got
        except _Bad:
            note(1, k)
    if any(count.values()):
        out["dropped"] = dict(count, names=names)
    return out


def _shown_at(name):
    return isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_ .?-]{1,120}", name)
