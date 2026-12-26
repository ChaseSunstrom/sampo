"""T-10642: hazard cards. `sampo do foresight-mine` (plugin/macros/foresight-mine.json: `sampo hazards --mine`) reads the
ledger's red events over a WINDOW_D day window and writes one card per file (the classes that went red after it changed,
counts, the last lane, a weight that falls to zero at the window's edge) and one per rule, to hazards.json in the project's
state dir; `sampo hazards PATH` prints a file's card, `--rule ID` a rule's. The events (SCHEMA): lane_train_red (the lane's
own red), lane_train_shape_cull (the lanes a shape bisection parked) and trunk_red_shape (a red on trunk), each with the
`files` the lane changed and the `rule` id T-10636 adds; an old row without them counts in `events` and `unattributed` and
makes no card. mine() is a pure function of (events, now): the clock is the UTC day, weights are rounded, keys are sorted and
no time is written, so a second run is byte identical and writes nothing. Reads the ledger and plugin/data/escape-gaps.json
(T-10629's gap classes: a rule that is a gap class carries its short name) only: no process, no model, no network."""
import json
import os
import re

from sampo import core as c
from sampo import escapegap

FILE = "hazards.json"
WINDOW_D = 14       # an event older than this is not read; its weight falls linearly from 1 (now) to 0 (here)
FILES_PER_EVENT = 40  # T-10636 caps an event's files here too
CARDS_CAP = 400     # file cards kept (the heaviest), so the store stays small whatever the ledger holds
RULES_CAP = 100
LISTED = 8          # classes, files and gaps a card lists
DEDUPE_S = 3600     # a cull's lane with its own red row this soon before is the same red
# the keys each event kind carries, by the role the miner reads them for (a pinned contract with train.py: test_hazard_cards)
SCHEMA = {
    "lane_train_red": {"lane": "task", "classes": "failing", "files": "files", "rule": "rule"},
    "lane_train_shape_cull": {"lane": "parked", "classes": "classes", "files": "files", "rule": "rule"},
    "trunk_red_shape": {"lane": None, "classes": "classes", "files": "files", "rule": "rule"},
}
_PATH = re.compile(r"[\w.+@\-]+(?:/[\w.+@\-]+)*")
_NAME = re.compile(r"[\w.\-]{1,200}")
_RULE = re.compile(r"[\w.:\-]{1,80}")


def _names(v):
    """Class or lane names of a list or a ', '-joined string, once each, in order; anything else is dropped."""
    items = v if isinstance(v, list) else re.split(r"[,\s]+", v) if isinstance(v, str) else []
    return list(dict.fromkeys(x for x in items if isinstance(x, str) and _NAME.fullmatch(x)))


def norm(path):
    """A repo path as a card keys it: no ./, forward slashes, no .. and no absolute part; '' when it is not one."""
    if not isinstance(path, str) or not path or len(path) > 200:
        return ""
    s = path[2:] if path.startswith("./") else path
    return s if _PATH.fullmatch(s) and ".." not in s.split("/") else ""


def _files(v):
    items = v if isinstance(v, list) else []
    return list(dict.fromkeys(f for f in map(norm, items) if f))[:FILES_PER_EVENT]


def _asof(now):
    """The UTC day's start of an epoch: the miner's clock, so two runs on one day weigh the same."""
    return now - now % 86400


def _reds(events, asof):
    """[{"at", "lanes", "classes", "files": {lane or '': [files]}, "rule"}], oldest first: the events inside the window,
    one per red (a cull's lane that already has its own red row just before is left out of it)."""
    own = {}  # lane -> [epoch] of its lane_train_red rows
    ok = []
    for e in events:
        if not isinstance(e, dict) or e.get("event") not in SCHEMA:
            continue
        t = c.parse_ts(e.get("ts"))
        age = (asof - t.timestamp()) / 86400 if t else None
        if age is None or age >= WINDOW_D:
            continue
        ok.append((e["ts"], e["event"], str(e.get("task")), e, max(age, 0.0), t.timestamp()))
        if e["event"] == "lane_train_red" and isinstance(e.get("task"), str):
            own.setdefault(e["task"], []).append(t.timestamp())
    out = []
    for ts, kind, _, e, age, epoch in sorted(ok, key=lambda x: x[:3]):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        keys = SCHEMA[kind]
        if kind == "lane_train_red":
            lanes = [e["task"]] if isinstance(e.get("task"), str) and _NAME.fullmatch(e["task"]) else []
        elif keys["lane"]:
            lanes = [x for x in sorted(_names(d.get(keys["lane"])))
                     if not any(epoch - DEDUPE_S <= o <= epoch for o in own.get(x, ()))] if kind == "lane_train_shape_cull" else []
        else:
            lanes = []
        rule = d.get(keys["rule"])
        rule = rule if isinstance(rule, str) and _RULE.fullmatch(rule) else ""
        raw = d.get(keys["files"])
        if isinstance(raw, dict):  # a cull may name each lane's own files
            files = {k: _files(v) for k, v in sorted(raw.items()) if isinstance(k, str) and (k in lanes or not lanes)}
        else:
            files = {"": _files(raw)}
        deduped = kind == "lane_train_shape_cull" and not lanes and bool(_names(d.get(keys["lane"])))
        out.append({"at": ts, "age": age, "kind": kind, "lanes": lanes, "classes": _names(d.get(keys["classes"])),
                    "files": files, "rule": rule, "deduped": deduped})
    return out


def _lanes(r):
    """The lane(s) a red is credited to: one file list shared by several parked lanes names them all, never one of them."""
    return ", ".join(r["lanes"])


def _last(card, at, lane):
    """The card's last red: its time, and its lane when the red names one (a trunk red names none: the lane stays)."""
    if at >= card["last_at"]:
        card["last_at"] = at
        card["last_lane"] = lane or card["last_lane"]


def _tally(d, name, w, at):
    t = d.setdefault(name, {"count": 0, "weight": 0.0, "last": ""})
    t["count"] += 1
    t["weight"] += w
    t["last"] = max(t["last"], at)


def _top(d, label, n=LISTED):
    rows = sorted(d.items(), key=lambda kv: (-round(kv[1]["weight"], 3), kv[0]))[:n]
    return [{label: k, "count": v["count"], "weight": round(v["weight"], 3), "last": v["last"]} for k, v in rows]


def mine(events, now):
    """The cards of the events inside WINDOW_D days of the day `now` (epoch seconds) falls on: {"asof", "window_days",
    "events", "unattributed", "files": {path: card}, "rules": {id: card}}. Pure: the same events give the same dict."""
    asof = _asof(now)
    reds = _reds(events, asof)
    gaps = {"classes": escapegap.gap_classes(), "sweep": set()}  # T-10629's name patterns: a class a gap names is counted on the card
    files, rules = {}, {}
    seen = unattributed = 0
    for r in reds:
        if r["deduped"]:
            continue
        seen += 1
        w = 1.0 - r["age"] / WINDOW_D
        by_lane = []  # (lane, files) pairs of this red
        for k, fs in r["files"].items():
            by_lane += [(k or _lanes(r), fs)]
        if not r["rule"] and not any(fs for _, fs in by_lane):
            unattributed += 1
            continue
        hit_gaps = {}
        for cls in r["classes"]:
            g = escapegap.classify(cls, None, gaps)
            if g != "unclassified":
                hit_gaps[g] = hit_gaps.get(g, 0) + 1
        for lane, fs in by_lane:
            for f in fs:
                card = files.setdefault(f, {"count": 0, "weight": 0.0, "last_at": "", "last_lane": "", "classes": {},
                                            "rules": {}, "gaps": {}})
                card["count"] += 1
                card["weight"] += w
                _last(card, r["at"], lane)
                for cls in r["classes"]:
                    _tally(card["classes"], cls, w, r["at"])
                if r["rule"]:
                    _tally(card["rules"], r["rule"], w, r["at"])
                for g, n in hit_gaps.items():
                    card["gaps"][g] = card["gaps"].get(g, 0) + n
        if r["rule"]:
            card = rules.setdefault(r["rule"], {"count": 0, "weight": 0.0, "last_at": "", "last_lane": "", "classes": {},
                                                "files": {}})
            card["count"] += 1
            card["weight"] += w
            _last(card, r["at"], _lanes(r))
            for cls in r["classes"]:
                _tally(card["classes"], cls, w, r["at"])
            for _, fs in by_lane:
                for f in fs:
                    _tally(card["files"], f, w, r["at"])
    specs = escapegap.gap_classes()

    def finish(table, cap, rule):
        rows = sorted(table.items(), key=lambda kv: (-round(kv[1]["weight"], 3), kv[0]))[:cap]
        out = {}
        for name, v in sorted(rows):
            card = {"count": v["count"], "weight": round(v["weight"], 3), "last_at": v["last_at"], "last_lane": v["last_lane"],
                    "classes": _top(v["classes"], "class")}
            if rule:
                card["files"] = _top(v["files"], "file")
                if name in specs:
                    card["short"] = specs[name]["short"]
            else:
                card["rules"] = _top(v["rules"], "rule")
                card["gaps"] = dict(sorted(v["gaps"].items(), key=lambda kv: (-kv[1], kv[0]))[:LISTED])
            out[name] = card
        return out

    return {"asof": c.iso(asof)[:10], "window_days": WINDOW_D, "events": seen, "unattributed": unattributed,
            "files": finish(files, CARDS_CAP, False), "rules": finish(rules, RULES_CAP, True)}


def ranked(doc):
    """The file names of a mined document, heaviest first."""
    return [k for k, _ in sorted(doc.get("files", {}).items(), key=lambda kv: (-kv[1]["weight"], kv[0]))]


def render(doc):
    """The document as the text hazards.json holds: sorted keys, one trailing newline (byte-stable)."""
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=True) + "\n"


def mine_ledger(p, now=None):
    """Mine the project's ledger (the window's red events) and write hazards.json when it changed; the document."""
    t = now if now is not None else c.clock().timestamp()
    asof = _asof(t)
    evs = c.ledger_events(p, kinds=tuple(SCHEMA), since=c.iso(asof - WINDOW_D * 86400))
    doc = mine(evs, t)
    path = os.path.join(p.dir, FILE)
    text = render(doc)
    try:
        with open(path, encoding="utf-8") as f:
            same = f.read() == text
    except OSError:
        same = False
    if not same:
        c.write_atomic(path, text, durable=False)
    return doc


def stale(p, now=None):
    """True when there are no stored cards or they were mined on another UTC day (the night tick's check, T-14225). A run
    on the same day writes nothing, so the stored day is the freshness: not the file's mtime."""
    doc = load(p)
    today = c.iso(_asof(c.clock().timestamp() if now is None else now))[:10]
    return doc is None or doc.get("asof") != today


def load(p):
    """The stored document, or None when there is none or it does not read. A card that is not a dict is dropped."""
    try:
        with open(os.path.join(p.dir, FILE), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    if not (isinstance(d, dict) and isinstance(d.get("files"), dict) and isinstance(d.get("rules"), dict)):
        return None
    return {**d, **{k: {n: v for n, v in d[k].items() if isinstance(v, dict)} for k in ("files", "rules")}}


def _clean(s, n=100):
    return c.fit(c.defang(c.plain(c.redact(str(s)))), n)


def _line(label, rows, key):
    return f"  {label}: " + ", ".join(f"{_clean(r.get(key))} x{r.get('count')}" for r in rows if isinstance(r, dict)) \
        if isinstance(rows, list) and rows else f"  {label}: none"


NAMED = 5  # test classes red_before names for a change


def red_before(doc, paths):
    """T-13311: [(class, count)] of the classes that went red after these files changed before, most often first. The plan
    printed them until replay() scored them on this repo (2026-12-23): 161 of 171 plans would have carried the line, and 766 of
    its 774 classes did not go red (99%; a floor of 5 or 20 reds a class did no better). A plan says them again when a
    replay shows they are worth reading."""
    counts = {}
    for f in paths if doc else ():
        for row in (doc["files"].get(f) or {}).get("classes") or ():
            if isinstance(row, dict) and isinstance(row.get("class"), str):
                counts[row["class"]] = counts.get(row["class"], 0) + int(row.get("count") or 0)
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:NAMED]


def replay(events, landed, now):
    """T-13311: the plan line scored on what happened next. Each task that went red or landed ([(ts, task, files)]) in the
    last WINDOW_D days gets the line its plan would have shown, from the cards of the events before its first row. Counts:
    the tasks with files, how many got a line, how many lines named a class that then went red, and the named classes that
    did not: `false_rate`, None while nothing was named. Pure."""
    tasks, first = {}, c.iso(now - WINDOW_D * 86400)
    rows = [(e["ts"], e.get("task"), e["data"].get("files"), _names(e["data"].get("failing"))) for e in events
            if e.get("event") == "lane_train_red" and isinstance(e.get("data"), dict)]
    for ts, task, files, failed in rows + [(*x, ()) for x in landed]:
        if task and ts >= first:
            t = tasks.setdefault(task, {"at": ts, "files": [], "failed": set()})
            t["at"] = min(t["at"], ts)
            t["files"] += _files(files)
            t["failed"].update(failed)
    out = {"days": WINDOW_D, "tasks": 0, "with_line": 0, "hit": 0, "named": 0, "false": 0, "false_rate": None, "examples": []}
    for task, t in sorted(tasks.items(), key=lambda kv: (kv[1]["at"], kv[0])):
        if not t["files"]:
            continue
        out["tasks"] += 1
        before = [e for e in events if str(e.get("ts")) < t["at"]]
        names = [k for k, _ in red_before(mine(before, c.parse_ts(t["at"]).timestamp()), dict.fromkeys(t["files"]))]
        if not names:
            continue
        right = sorted(t["failed"].intersection(names))
        out["with_line"] += 1
        out["hit"] += bool(right)
        out["named"] += len(names)
        out["false"] += len(names) - len(right)
        if right:
            out["examples"] = (out["examples"] + [{"task": task, "at": t["at"], "classes": right}])[-3:]
    if out["named"]:
        out["false_rate"] = round(out["false"] / out["named"], 3)
    return out


def _landings(p, since):
    """[(ts, task, files)] of the lanes that landed since `since`: one git diff each; a landing whose diff git cannot list is left out."""
    out = []
    for e in c.ledger_events(p, kinds=("lane_landed",), since=since):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        base, tip = str(d.get("base") or ""), str(d.get("tip") or "")
        if re.fullmatch(r"[0-9a-f]{40}", base) and re.fullmatch(r"[0-9a-f]{40}", tip):
            files = c.git_names(p.root, "diff", "--name-only", f"{base}...{tip}")
            if files is None:  # git could not list them: this landing is left out of the replay, not counted as file-less
                continue
            out.append((e["ts"], e.get("task"), files))
    return out


def replay_text(r):
    head = f"hazards replay: {r['tasks']} task(s) with files in {r['days']} days"
    if not r["with_line"]:
        return f"{head}; no plan of theirs would have named a class"
    text = (f"{head}; {r['with_line']} plans would have named classes, {r['hit']} of them one that then went red; "
            f"{r['false']} of {r['named']} named classes did not ({r['false_rate']:.0%} false)")
    return "\n".join([text, *(f"  {_clean(x['task'], 20)}: {', '.join(_clean(k, 80) for k in x['classes'])}" for x in r["examples"])])


def text_of(kind, name, card):
    """A card as printed lines (ledger text is plain, redacted and cut)."""
    lines = [f"hazard card, {kind} {_clean(name, 120)}: {card.get('count')} red(s) in {WINDOW_D} days "
             f"(weight {card.get('weight')}), last {_clean(card.get('last_at'), 20)}"
             + (f" in {_clean(card.get('last_lane'), 30)}" if card.get("last_lane") else "")]
    if card.get("short"):
        lines.append(f"  gap: {_clean(card['short'], 160)}")
    lines.append(_line("went red after it changed" if kind == "file" else "classes", card.get("classes"), "class"))
    if kind == "file":
        lines.append(_line("rules", card.get("rules"), "rule"))
        if isinstance(card.get("gaps"), dict) and card["gaps"]:
            lines.append("  gaps: " + ", ".join(f"{_clean(g, 60)} x{n}" for g, n in card["gaps"].items()))
    else:
        lines.append(_line("files", card.get("files"), "file"))
    return lines


def cmd_hazards(args):
    """sampo hazards --mine | --replay | PATH… | --rule ID."""
    from sampo import cli
    p = cli.resolve(args, create=False)
    if args.replay:
        if args.words or args.rule or args.mine:
            raise cli.UsageError("hazards: --replay takes no PATH, --rule or --mine")
        t = c.clock().timestamp()
        evs = c.ledger_events(p, kinds=tuple(SCHEMA), since=c.iso(t - 2 * WINDOW_D * 86400))  # the first task's cards need a window too
        got = replay(evs, _landings(p, c.iso(t - WINDOW_D * 86400)), t)
        return cli.out(args, got, replay_text(got))
    if args.mine:
        if args.words or args.rule:
            raise cli.UsageError("hazards: --mine takes no PATH or --rule; mine first, then ask for a card")
        doc = mine_ledger(p)
        return cli.out(args, doc, f"hazards: {len(doc['files'])} file card(s), {len(doc['rules'])} rule card(s) from "
                                  f"{doc['events']} red event(s) ({doc['unattributed']} without files or rule), as of {doc['asof']}")
    doc = load(p)
    names = list(args.words or [])
    if not names and not args.rule:
        raise cli.UsageError("hazards: name a PATH (or --rule ID), or --mine")
    stored = doc is not None
    doc = doc or {"files": {}, "rules": {}}
    root = os.path.realpath(p.root)
    found, lines = [], []
    for w in names:
        rel = w
        if os.path.isabs(w):
            real = os.path.realpath(w)
            rel = os.path.relpath(real, root) if real == root or real.startswith(root + os.sep) else ""
        key = norm(rel.replace(os.sep, "/"))
        card = doc["files"].get(key) if key else None
        found.append({"file": key or w, "card": card})
        lines += text_of("file", key, card) if card else [f"no hazard card for {_clean(w, 120)}: no red after a change in "
                                                          f"{WINDOW_D} days"]
    if args.rule:
        card = doc["rules"].get(args.rule)
        found.append({"rule": args.rule, "card": card})
        lines += text_of("rule", args.rule, card) if card else [f"no hazard card for rule {_clean(args.rule, 80)}"]
    one = found[0] if len(found) == 1 else {"cards": found}
    return cli.out(args, one, "\n".join(lines) if stored else "no hazard cards yet: run sampo do foresight-mine")
