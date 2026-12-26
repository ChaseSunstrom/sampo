"""T-11208: the live map. A recorded event stream folds into the map's state (machines, lanes, workers, trains, costs); each
new event applies to that state in place, so the live view and a replay agree; each zoom (org, machine, project, lane)
is a list of declarative panels, each a spec the panel kit checks and draws. An agent adds or changes a panel with
`extend`, which refuses a spec the kit rejects and names the field.

Events are JSON objects with a kind and the fields that kind names (lane events may carry a ts, which the lane timeline shows):
  machine.report {machine, load, mem, disk}   lane.new {lane, project, machine, task, stage}
  lane.stage {lane, stage, machine}           lane.land {lane, machine}
  worker.start {worker, lane, machine, model} worker.stop {worker, machine}
  (machine is the server's machine id: a lane or worker is its machine's, so another machine's event for it is refused)
  train.gate {train, gate, result, lanes}     cost.accrue {project, machine, usd}
  machine.now {machine, name, load, tests, allowance, tasks, queue, sessions, trains, gates, ...}: a machine's newest report
What only the present tells (who is in a session, the queue, the test slots and classes, usage, jobs and big tasks) is
recorded by no event: now() lays each machine's newest report over the folded state for one request (T-11208, T-11284).
Anything else, or a field of the wrong type, is counted in state["ignored"] and never fatal. Stdlib plus the panel kit;
the page is web/factory/map."""
import copy
import json
import math
import os
import re
from urllib.parse import urlencode

from sampo import panels

ZOOMS = ("org", "machine", "project", "lane")
STAGES = ("brief", "plan", "build", "review", "fix", "train", "land")
STYLES = ("board", "blueprint", "paper")
SCHEMES = ("dark", "light")
WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "web", "factory", "map")
COLS = {"org": 3, "machine": 2, "project": 3, "lane": 2}  # panels per row: each level fills its grid, no empty slot
TOP = 6  # the most lanes one lane board lists: 6 rails at most
TOP_COSTS = 10  # the most bars of a waterfall before the rest is left out of the picture
TILE_CAP = 36  # the panel kit's most tiles; a tiles panel past it keeps the first 35 and says how many were left out
TRANS_CAP = 20  # the panel kit's most transitions in one statemachine; the most frequent hops are kept
COST_CAP = 1e8  # usd the map will hold of one machine: its gross spend, every accrual added up
TOTAL_CAP = 1e9  # ... and of all of them, for each sum it draws: the kit's NUM(-1e9, 1e9)
COST_NOISE = 1e-9  # float noise a refund that exactly reverses an accrual may leave below zero; a real refund past zero is larger
GATES_KEPT = TILE_CAP  # the most gates one train keeps; the panel shows the latest
SHA = re.compile(r"[0-9a-fA-F]{7,40}")
COMMITS_KEPT = 50  # the most commits one lane keeps (T-10619); the tree draws the latest
SUBJECT_CAP = 120
DIFF_CAP = 20000  # the most characters of one commit's unified diff the hub shows (T-10618); a longer one is cut and says so
NOTES_KEPT = 40  # the most evidence, finding and test notes one lane keeps
NOTE_CAP = 300
NOTE_KINDS = ("evidence", "finding", "test")
NOTE_RESULTS = ("pass", "fail", "open")
CHANGE_KINDS = ("task", "lane", "commit", "train")
TREE_TASKS = 200  # the most tasks one tree draws; the counts still say the whole (T-10619)
TREE_LANES = 20  # the most lanes drawn under one task
TREE_STATES = ("queued", "running", "review", "train", "landed", "failed")  # the colour classes (factory.css state-*)
LINE_CAP = 1 << 16 # the most characters one recorded line may hold; a longer line is skipped whole
_kit = panels.kit()


def read_events(path):
    """The recorded stream: one JSON object per line. A line that is not JSON (a torn last line from a write in progress,
    say) is skipped, so one bad line never fails the whole read. Bytes that are not UTF-8 (a torn multi-byte character)
    decode to U+FFFD, a leading byte-order mark is dropped, and a line too deep or too long for json (RecursionError, the
    int digit limit) fails that line's parse and nothing more. A line of more than LINE_CAP characters (its newline counted) is read off and skipped."""
    out = []
    try:
        f = open(path, encoding="utf-8-sig", errors="replace")  # a stream not recorded yet is no events, not an error
    except FileNotFoundError:
        return out
    with f:
        while True:
            ln = f.readline(LINE_CAP + 1)
            if not ln:
                break
            if len(ln) > LINE_CAP:  # over the cap: the rest of the line is read past, never parsed
                while ln and not ln.endswith("\n"):
                    ln = f.readline(LINE_CAP)
                continue
            if not ln.strip():
                continue
            try:
                out.append(json.loads(ln))
            except (ValueError, RecursionError):  # JSONDecodeError is a ValueError
                continue
    return out


def empty():
    return {"machines": {}, "lanes": {}, "workers": {}, "trains": {},
            "train_owner": {},  # train -> the machine that named it first (see _runs)
            "costs": {"total": 0.0, "gross": 0.0, "projects": {}, "machines": {}, "spent": {}, "cells": {}, "refused": 0},
            "edits": {},  # an agent's panel edits per level, kept here so the served map shows them (see edit)
            "ignored": 0}


def fold(events):
    """The state a whole stream makes: the same as applying each event in order."""
    s = empty()
    for e in events:
        apply(s, e)
    return s


def at(events, n):
    """The state after the first n events (T-10619: the work tree's scrubber replays a stream to any cut). A count that
    is not a whole number from 0 up reads as 0: the state before anything happened."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        n = 0
    return fold(list(events)[:n])


_OPEN_ORDER = ("failed", "running", "review", "train", "queued")  # which open lane colours its task


def _lane_node_state(L, train_failed):
    if L["landed"]:
        return "landed"
    if train_failed:
        return "failed"
    return {"brief": "queued", "plan": "queued", "build": "running", "fix": "running", "review": "review",
            "train": "train"}.get(L["stage"], "running")


def _train_node(state, tid, landed):
    gates = [dict(g) for g in state["trains"].get(tid, {}).get("gates", [])]
    failed = any(g["result"] == "fail" for g in gates)
    done = bool(gates) and not failed and landed and all(g["result"] == "pass" for g in gates)
    return {"kind": "train", "id": tid, "label": tid, "gates": gates,
            "state": "failed" if failed else "landed" if done else "train", "children": []}


def tree(state):
    """The work tree of a folded state (T-10619): one request holds its tasks, a task its lanes, a lane its commits and
    the train that gates it; the trunk stands beside it with the lanes that landed. Every node has a kind, an id, a label,
    a state (one of TREE_STATES, the colour class) and children. The drawing keeps the latest TREE_TASKS tasks and
    TREE_LANES lanes under a task; `counts` still says the whole and `cut` is true when anything was left out. Nothing is
    invented: a lane with no commit event has no commit node, and a stream with no lanes is a request with no children."""
    by_task, trains = {}, set()
    for lane, L in state["lanes"].items():
        by_task.setdefault(L["task"] or lane, []).append((lane, L))
    n_lanes = n_commits = 0
    cut = False
    tasks = []
    for task, group in by_task.items():
        nodes = []
        for lane, L in group:
            tid = L.get("train")
            tnode = _train_node(state, tid, L["landed"]) if tid else None
            if tid:
                trains.add(tid)
            lstate = _lane_node_state(L, tnode is not None and tnode["state"] == "failed")
            kids = [{"kind": "commit", "id": c["sha"], "label": c["sha"][:7], "subject": c["subject"], "ts": c["ts"],
                     "state": "landed" if L["landed"] else "running", "children": []} for c in L.get("commits", [])]
            n_commits += len(kids)
            if tnode:
                kids.append(tnode)
            nodes.append({"kind": "lane", "id": lane, "label": lane, "stage": L["stage"], "state": lstate,
                          "project": L["project"], "machine": L["machine"], "path": list(L["path"]),
                          "when": list(L["when"]), "children": kids})
        n_lanes += len(nodes)
        if len(nodes) > TREE_LANES:
            cut = True
            nodes = nodes[-TREE_LANES:]
        open_ = [n["state"] for n in nodes if n["state"] != "landed"]
        tstate = next((s for s in _OPEN_ORDER if s in open_), "landed")
        tasks.append({"kind": "task", "id": task, "label": task, "state": tstate, "children": nodes})
    n_tasks = len(tasks)
    if n_tasks > TREE_TASKS:
        cut = True
        tasks = tasks[-TREE_TASKS:]
    landed = [lane for lane, L in state["lanes"].items() if L["landed"]]
    rstate = "queued" if not tasks else "landed" if all(t["state"] == "landed" for t in tasks) else "running"
    return {"root": {"kind": "request", "id": "request", "label": "request", "state": rstate, "children": tasks},
            "trunk": {"kind": "trunk", "id": "trunk", "label": "trunk", "state": "landed" if landed else "queued",
                      "landed": landed[-TREE_TASKS:], "children": []},
            "counts": {"tasks": n_tasks, "lanes": n_lanes, "commits": n_commits, "trains": len(trains)},
            "cut": cut}


def strip_diffs(events):
    """The stream without the diff text of its commits: the tree and the map fold a stream of any size, and only the
    change page (change) reads a diff, so the fold never holds one (T-10618)."""
    return [{k: v for k, v in e.items() if k != "diff"} if isinstance(e, dict) and "diff" in e else e for e in events]


def shown_diff(d):
    """A recorded unified diff as (text, cut): a string cut at DIFF_CAP, else empty."""
    if not isinstance(d, str):
        return "", False
    return d[:DIFF_CAP], len(d) > DIFF_CAP


def _descend(node):
    out = []
    for k in node.get("children", []):
        out.append(k)
        out.extend(_descend(k))
    return out


def change_inputs(events):
    """Fold once and keep the last recorded diff separately for each commit still on a lane."""
    events = list(events)
    state = fold(strip_diffs(events))
    kept = {(lane, c["sha"]): c["by"] for lane, row in state["lanes"].items() for c in row.get("commits", ())}
    diffs = {}
    for e in events:
        if isinstance(e, dict) and e.get("kind") == "lane.commit" and _s(e.get("lane")) and _s(e.get("sha")):
            key = e["lane"], e["sha"].lower()
            # the machine whose commit it is, and no other's diff of it; a tip that moved to it (a report's event) carries none
            if kept.get(key) == (_s(e.get("machine")) or "") and ("diff" in e or key not in diffs):
                diffs[key] = shown_diff(e.get("diff"))
    return state, diffs


def change(events, kind, id_):
    """The page of one change (T-10618): a task, a lane, a commit or a train, read from the recorded lane events. It
    carries what the stream recorded and nothing invented: the change's state, its place in the tree (crumbs), its
    lanes (a task, a train), its commits with their unified diff (a lane, a commit), its gates (a train) and the
    evidence, findings and tests noted on its lanes. A change the stream does not know is None; a commit is found by
    its full sha or any prefix of 7 or more characters."""
    if kind not in CHANGE_KINDS or not isinstance(id_, str) or not id_:
        return None
    return change_page(*change_inputs(events), kind, id_)


def change_page(state, diffs, kind, id_):
    """Build a fresh response from the shared inputs without changing the folded state."""
    nodes = {}  # (kind, id) -> (the tree node, its chain of parents)

    def walk(node, chain):
        nodes.setdefault((node["kind"], node["id"]), (node, chain))
        for k in node.get("children", []):
            walk(k, chain + [node])
    walk(tree(state)["root"], [])
    key = (kind, id_.lower() if kind == "commit" else id_)
    if kind == "commit" and key not in nodes and len(id_) >= 7:
        hit = [k for k in nodes if k[0] == "commit" and k[1].startswith(id_.lower())]
        key = hit[0] if len(hit) == 1 else key
    if key not in nodes:
        return None
    node, chain = nodes[key]
    if kind == "commit":
        lanes = {c["id"] for c in chain if c["kind"] == "lane"}
    elif kind == "train":  # a train holds every lane that names it, wherever it hangs in the tree
        lanes = {k for k, L in state["lanes"].items() if L.get("train") == key[1]}
    else:
        lanes = {n["id"] for n in [node] + _descend(node) if n["kind"] == "lane"}
    one = {key[1]} if kind == "commit" else None
    out = {"kind": kind, "id": key[1], "label": node["label"], "state": node["state"],
           "crumbs": [{"kind": c["kind"], "id": c["id"], "label": c["label"]} for c in chain if c["kind"] != "request"]}
    out["lanes"] = [] if kind == "commit" else [
        {"id": k, "task": L["task"], "stage": L["stage"], "state": _lane_node_state(L, False), "project": L["project"],
         "machine": L["machine"], "train": L.get("train")} for k in sorted(lanes) for L in [state["lanes"][k]]]
    commits = []
    for k in sorted(lanes):
        for c in state["lanes"][k].get("commits", []):
            if one is not None and c["sha"] not in one:
                continue
            text, cut = diffs.get((k, c["sha"]), ("", False))
            row = {"sha": c["sha"], "subject": c["subject"], "ts": c["ts"], "lane": k, "has_diff": bool(text)}
            if kind in ("lane", "commit"):  # a task's or a train's list names its commits; the diff is one click on
                row.update(diff=text, cut=cut)
            commits.append(row)
    out["commits"] = commits
    if kind == "train":
        out["gates"] = [dict(g) for g in state["trains"].get(key[1], {}).get("gates", [])]
    out["notes"] = [dict(n, lane=k) for k in sorted(lanes) for n in state["lanes"][k].get("notes", [])]
    return out


def apply(state, e):
    """Apply one event to state, in place, and return it. An event the map cannot place is ignored, never raised on."""
    kind = e.get("kind") if isinstance(e, dict) else None
    handler = _HANDLERS.get(kind) if isinstance(kind, str) else None
    if handler is None or not handler(state, e):
        state["ignored"] += 1
    return state


def _s(v):
    """A name from an event: a non-empty string, or None."""
    return v if isinstance(v, str) and v else None


def _num(v):
    """A finite number from an event as a float, or None (a huge int overflows float, so it is refused here too)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        f = float(v)
    except OverflowError:
        return None
    return f if math.isfinite(f) else None


def _pct(f):
    """A percentage, clamped to 0..100 before it is rounded: a machine's huge number times 100 is infinite, which no int holds."""
    return int(round(max(0, min(100, f))))


def _machine(s, name):
    return s["machines"].setdefault(name, {"load": 0, "mem": 0, "disk": 0, "reported": False})


def _report(s, e):
    m = _s(e.get("machine"))
    fields = [f for f in ("load", "mem", "disk") if f in e]
    if m is None or not fields or any(_num(e[f]) is None for f in fields):
        return False  # a field of the wrong type refuses the whole report, and a report with no field says nothing
    M = _machine(s, m)
    for field in fields:  # a field the report leaves out keeps its last value
        M[field] = _pct(_num(e[field]))
    M["reported"] = True  # a machine seen only through lane or cost events has no load to show
    return True


def _now(s, e):
    """What a machine's newest report says of it now: its name, load, test slots and running test classes, its week's usage,
    its queue, its agent sessions (the map's workers), its running trains and their newest gates. A field that is not its
    shape is left out."""
    m = _s(e.get("machine"))
    if m is None:
        return False
    M = _machine(s, m)
    M["name"] = _s(e.get("name")) or m
    get = lambda k, t: e[k] if isinstance(e.get(k), t) else t()  # noqa: E731
    load, tests = get("load", dict), get("tests", dict)
    for field, key in (("load", "cpu"), ("mem", "mem"), ("disk", "disk")):
        if _num(load.get(key)) is not None:
            M[field], M["reported"] = _pct(_num(load[key])), True
    M["slots"], M["used"], M["private"] = (_count(tests.get(k)) for k in ("slots", "used", "private"))
    rows = tests["running"] if isinstance(tests.get("running"), list) else []
    M["tests"] = [(_s(r.get("class")), _s(r.get("on")) or "here") for r in rows if isinstance(r, dict) and _s(r.get("class"))]
    M["queue"] = [_s(q.get("id")) for q in get("queue", list) if isinstance(q, dict) and _s(q.get("id"))]
    M["queued"] = max(len(M["queue"]), _count(get("tasks", dict).get("queued")))
    for x in get("sessions", list):
        if isinstance(x, dict):
            _worker_start(s, {"worker": x.get("id"), "machine": m, "lane": x.get("task"), "model": x.get("model")})
    for g in get("gates", list):
        if isinstance(g, dict):
            _gate(s, dict(g, machine=m))  # the reporting machine's word, whatever the row says
    for t in get("trains", list):  # running now: no gate of it has ended yet
        if isinstance(t, dict) and _s(t.get("id")) and t.get("id") not in s["trains"]:
            _gate(s, {"train": t["id"], "gate": "running", "result": "running", "machine": m})
    return True


def now(state, reports, costs=(), window=""):
    """The map as it stands: the folded events with each machine's newest report (a machine.now event) and the spend of
    `window` (cost.accrue events) on top. The fold is shared between requests, so the parts these change are copied. The
    reports stay under "now" ({machine id: report}) for the panels that list their rows; one that is only a name (a
    machine that fell silent) is not there, so its panels say that nothing is reported, never a count of 0."""
    out = dict(state, now={}, **{k: copy.deepcopy(state[k]) for k in ("machines", "workers", "trains", "train_owner", "costs")})
    for e in reports:
        apply(out, dict(e, kind="machine.now"))
        if _s(e.get("machine")) and set(e) - {"machine", "name"}:
            out["now"][e["machine"]] = e
    for e in costs:
        apply(out, dict(e, kind="cost.accrue"))
    out["costs"]["window"] = window
    return out


def _owned(L, e):
    """A lane's events come from the machine that owns it. An event that names another machine is refused; an event with
    no machine, or a lane with no owner (one recorded before owners), is not checked."""
    m = _s(e.get("machine"))
    return not (m and L.get("owner") and m != L["owner"])


def _runs(s, train, e):
    """A train runs on the machine that named it first, on a lane or by a gate. An event of another machine is not that
    train's, as with a lane (_owned); one with no machine is not checked."""
    m = _s(e.get("machine"))
    return not m or s["train_owner"].setdefault(train, m) == m


def _open(L):
    """A lane still in progress: neither landed nor dropped. Another machine may take over a lane that is not open."""
    return not L.get("landed") and not L.get("dropped")


def _lane_new(s, e):
    lane, stage = _s(e.get("lane")), e.get("stage", "brief")
    if lane is None or stage not in STAGES:
        return False
    project, machine = _s(e.get("project")) or "", _s(e.get("machine")) or ""
    if lane in s["lanes"] and _open(s["lanes"][lane]) and not _owned(s["lanes"][lane], {"machine": machine}):
        return False  # another machine's open lane: a report can't take it over (a landed one reopens for any machine)
    L = s["lanes"].setdefault(lane, {"project": "", "machine": "", "task": "", "stage": stage, "landed": False, "path": [], "when": []})
    L.update(project=project, machine=machine, task=_s(e.get("task")) or lane, stage=stage, landed=False, dropped=False)  # new work reopens it
    if machine:
        L["owner"] = machine
    L["path"].append(stage)
    L["when"].append(_s(e.get("ts")) or "")
    if machine:
        _machine(s, machine)
    return True


def _lane_stage(s, e):
    L, stage = s["lanes"].get(_s(e.get("lane"))), e.get("stage")
    if L is None or stage not in STAGES or not _owned(L, e):
        return False
    L.update(stage=stage, landed=False, dropped=False)  # a lane staged again is open again
    L["path"].append(stage)
    L["when"].append(_s(e.get("ts")) or "")
    if _s(e.get("train")) and _runs(s, e["train"], e):  # the train that gates this lane (T-10619): the tree hangs the train under the lane
        L["train"] = _s(e.get("train"))
    return True


def _lane_commit(s, e):
    """A commit on a lane (T-10619): its short or full hex sha, when it came and its subject. A lane keeps its latest
    COMMITS_KEPT; a sha that is not hex, a lane not known or another machine's, or no sha is ignored."""
    L, sha = s["lanes"].get(_s(e.get("lane"))), _s(e.get("sha"))
    if L is None or sha is None or not SHA.fullmatch(sha) or not _owned(L, e):
        return False
    commits, by, subject = L.setdefault("commits", []), _s(e.get("machine")) or "", (_s(e.get("subject")) or "")[:SUBJECT_CAP]
    seen = next((c for c in commits if c["sha"] == sha.lower() and c["by"] == by), None)
    if seen is not None:  # the report said that the tip moved to it, then its subject and diff came (commits.py): one commit
        seen["subject"] = subject or seen["subject"]
        return True
    commits.append({"sha": sha.lower(), "ts": _s(e.get("ts")) or "", "subject": subject, "by": by})
    del commits[:-COMMITS_KEPT]
    return True


def _lane_note(s, e):
    """A piece of evidence, a review finding or a test result on a lane (T-10618: the change page lists them). The kind
    is one of NOTE_KINDS and the result one of NOTE_RESULTS (open when absent); an unknown lane, kind or an empty text is ignored."""
    L, kind, text = s["lanes"].get(_s(e.get("lane"))), e.get("note"), _s(e.get("text"))
    if L is None or kind not in NOTE_KINDS or text is None or not _owned(L, e):
        return False
    result = e.get("result") if e.get("result") in NOTE_RESULTS else "open"
    notes, ts = L.setdefault("notes", []), _s(e.get("ts")) or ""
    seen = next((n for n in notes if n["note"] == kind and n["text"] == text[:NOTE_CAP]), None)
    if seen is not None:  # told again with what became of it (commits.py): a finding that was fixed is not open beside itself
        seen.update(result=result, ts=ts)
        return True
    notes.append({"note": kind, "text": text[:NOTE_CAP], "result": result, "ts": ts})
    del notes[:-NOTES_KEPT]
    return True


def _lane_land(s, e):
    L = s["lanes"].get(_s(e.get("lane")))
    if L is None or not _owned(L, e):
        return False
    L.update(landed=True, stage="land")  # the owner stays: a later lane.new from another machine reopens it (_open)
    L["path"].append("land")
    L["when"].append(_s(e.get("ts")) or "")
    return True


def _lane_drop(s, e):
    """A lane that left its machine's report before its train: closed, not landed. Its owner stays until it reopens."""
    L = s["lanes"].get(_s(e.get("lane")))
    if L is None or not _owned(L, e):
        return False
    L["dropped"] = True
    return True


def _machine_gone(s, e):
    """A machine that went offline or was revoked reports no more: its workers stop here, not stay running for good
    (its report is the only source of worker.stop, and it cannot send one now)."""
    mid = _s(e.get("id"))
    if mid is None:
        return False
    for W in s["workers"].values():
        if W.get("machine") == mid:
            W["running"] = False
    return True


def _worker_key(machine, w):
    """A worker's key on the map: its machine and its id. The same id on two machines is two workers, so one machine's
    stop can't stop another's."""
    return json.dumps([machine, w])


def _worker_start(s, e):
    w, machine = _s(e.get("worker")), _s(e.get("machine"))
    if w is None or machine is None:
        return False
    s["workers"][_worker_key(machine, w)] = {"worker": w, "lane": _s(e.get("lane")) or "", "machine": machine,
                                             "model": _s(e.get("model")) or "", "running": True}
    _machine(s, machine)
    return True


def _worker_stop(s, e):
    w, machine = _s(e.get("worker")), _s(e.get("machine"))
    W = s["workers"].get(_worker_key(machine, w)) if w is not None and machine is not None else None
    if W is None:
        return False
    W["running"] = False
    return True


def _gate(s, e):
    """A gate's result per train. The lanes it names are accepted (the event's shape) but not kept: no panel reads them."""
    train, gate = _s(e.get("train")), _s(e.get("gate"))
    if train is None or gate is None or not _runs(s, train, e):
        return False
    T = s["trains"].setdefault(train, {"gates": []})
    T["gates"].append({"gate": gate, "result": _s(e.get("result")) or "?"})
    del T["gates"][:-GATES_KEPT]  # a train that gates forever keeps its latest gates only
    return True


def _cost(s, e):
    """One accrual, a refund when usd is negative. The map refuses one that would take its machine's gross spend past COST_CAP (so a
    machine that lies uses up its own part, not the others'), a sum past TOTAL_CAP, or one below zero (a refund for a cost the
    map never booked): the refusal is counted and shown."""
    usd, p, m = _num(e.get("usd")), _s(e.get("project")), _s(e.get("machine"))
    if usd is None or p is None or m is None:
        return False
    c = s["costs"]
    moved = (c["total"], c["projects"].get(p, 0), c["machines"].get(m, 0), c["cells"].get(m, {}).get(p, 0))
    fits = all(-COST_NOISE <= v + usd <= TOTAL_CAP for v in moved)  # unrounded: a sub-micro refund past zero is refused too
    spends = usd <= 0 or c["spent"].get(m, 0) + usd <= COST_CAP  # a machine's gross counts accruals only, so a refund cannot hide one
    if not (fits and spends):
        c["refused"] += 1  # counted and shown on the org panel, so a capped map says so
        return True  # handled as a refusal, so it is not also counted in ignored
    # sums are kept as added, unrounded: rounding is for display only, so many small accruals never vanish
    if usd > 0:
        c["gross"] += usd
        c["spent"][m] = c["spent"].get(m, 0) + usd
    c["total"] += usd
    c["projects"][p] = c["projects"].get(p, 0) + usd
    c["machines"][m] = c["machines"].get(m, 0) + usd
    cells = c["cells"].setdefault(m, {})
    cells[p] = cells.get(p, 0) + usd
    _machine(s, m)
    return True


_HANDLERS = {"machine.report": _report, "machine.now": _now, "lane.new": _lane_new,
             "lane.stage": _lane_stage, "lane.land": _lane_land,
             "lane.drop": _lane_drop, "lane.commit": _lane_commit, "lane.note": _lane_note,
             "machine.offline": _machine_gone, "machine.revoked": _machine_gone,
             "worker.start": _worker_start, "worker.stop": _worker_stop, "train.gate": _gate, "cost.accrue": _cost}


# ---------------------------------------------------------------- what the machines report now (T-11284)

def _feed(s, name, kind, machine=None):
    """The values of one report field over the machines in view; [] when none of them reports it."""
    return [r[name] for m, r in sorted(s.get("now", {}).items())
            if (machine is None or m == machine) and isinstance(r.get(name), kind)]


def _rows(s, name, machine=None, project=None):
    """The rows (objects) of one list field over the machines in view, or None when none of them reports it."""
    got = _feed(s, name, list, machine)
    if not got:
        return None
    return [r for v in got for r in v if isinstance(r, dict) and (project is None or r.get("project") == project)]


def _panel(title, stat, tiles, foot=""):
    """A tiles panel; tiles None: no machine in view reports it, which the panel says in words, never as a count of 0."""
    if tiles is None:
        return {"kind": "tiles", "title": title, "stat": "", "empty": "not reported yet"}
    return {"kind": "tiles", "title": title, "stat": _lab(stat, 24), "foot": foot[:70], "data": {"tiles": _tiles(tiles)}}


def _count(v):
    n = _num(v)
    return int(n) if n is not None and 0 <= n <= 1e9 else 0


def _now_panels(s, machine=None, project=None):
    """Sessions, agents, queue, reviews, jobs and big tasks of what is in view; a machine or the org also gets its test
    slots, test classes and usage, which belong to a machine and not to one project."""
    sessions, queue = _rows(s, "sessions", machine, project), _rows(s, "queue", machine, project)
    jobs, bigs = _rows(s, "jobs", machine, project), _rows(s, "bigs", machine, project)
    queued = sum(M.get("queued", 0) for m, M in s["machines"].items() if machine is None or m == machine)
    models = {}
    for r in sessions or ():
        name = (_s(r.get("model")) or "unknown model").removeprefix("claude-")
        models[name] = models.get(name, 0) + 1
    lanes = [(k, L) for k, L in s["lanes"].items() if _open(L) and L["stage"] in ("review", "fix")
             and (machine is None or L["machine"] == machine) and (project is None or L["project"] == project)]
    found = sum(1 for _, L in lanes for n in L.get("notes", []) if n["note"] == "finding" and n["result"] != "pass")
    out = [
        _panel("SESSIONS", _n(len(sessions or ()), "session"), None if sessions is None else
               [{"label": _lab(_s(r.get("task")) or _s(r.get("project")) or _s(r.get("id")) or "session", 20),
                 "state": "warn" if (_num(r.get("context_pct")) or 0) >= 80 else "busy" if _s(r.get("task")) else "idle"}
                for r in sessions], "warn: its context is 80% full"),
        _panel("AGENTS", _n(len(models), "model"), None if sessions is None else
               [{"label": _lab(f"{n} {name}", 20), "state": "busy"} for name, n in sorted(models.items(), key=lambda kv: (-kv[1], kv[0]))]),
        _panel("QUEUE", f"{len(queue or ())} next" if project is not None else f"{queued} queued", None if queue is None else
               [{"label": _lab(_s(r.get("id")) or "task", 20), "state": "idle"} for r in queue], "the next tasks, in run order"),
        _panel("REVIEWS", f"{len(lanes)} in review", [{"label": _lab(k if L["path"].count("review") < 2 else f"{k} round {L['path'].count('review')}", 20),
                                                       "state": "warn" if L["stage"] == "fix" else "busy"} for k, L in lanes],
               f"{_n(found, 'open finding')}; warn: being fixed"),
        _panel("JOBS", f"{len(jobs or ())} running", None if jobs is None else [_job_tile(r) for r in jobs],
               "warn: past 1.5 times its typical time"),
        _panel("BIG TASKS", _n(len(bigs or ()), "big task"), None if bigs is None else [_big_tile(r) for r in bigs],
               "; ".join(f"{r['id']} at wave {_count(r['wave'])}" for r in bigs or () if _s(r.get("id")) and r.get("wave"))),
    ]
    return out if project is not None else out + _machine_now(s, machine)


def _job_tile(r):
    """One running job: its kind and how far it is (a percentage, else the minutes it has run)."""
    p = r.get("progress") if isinstance(r.get("progress"), dict) else {}
    done, total, ratio = _num(p.get("done")), _num(p.get("total")), _num(r.get("ratio"))
    far = f"{_pct(100 * done / total)}%" if done is not None and total else f"{_count(r.get('elapsed')) // 60} min"
    return {"label": _lab(f"{_lab(_s(r.get('kind')) or _s(r.get('name')) or 'job', 11)} {far}", 20),
            "state": "warn" if ratio is not None and ratio > 1.5 else "busy"}


def _big_tile(r):
    """One big task and its children done of all."""
    done, total = _count(r.get("done")), _count(r.get("total"))
    return {"label": _lab(f"{_s(r.get('id')) or 'task'} {done}/{total}", 20),
            "state": "ok" if total and done >= total else "busy" if done else "idle"}


def day_money(d):
    """(spent, assumed) of a machine's spend_day: its usd holds both, the second for runs that told no cost. The hub's own copy of
    dayMoney in web/factory/pages.js, for a map drawn here; test_factory_ui holds the two to one answer."""
    usd, assumed = (max(0.0, _num(d.get(k)) or 0.0) for k in ("usd", "assumed"))
    assumed = min(usd, assumed)
    return usd - assumed, assumed


def _machine_now(s, machine):
    """What belongs to a machine and to no one project: the running test classes and where each runs, the failing ones,
    and the use of the week and the day."""
    tests = _feed(s, "tests", dict, machine)
    failing = [n for v in tests for n in (v.get("failing") if isinstance(v.get("failing"), list) else ()) if _s(n)]
    week = [_num(v.get("used")) for v in _feed(s, "allowance", dict, machine) if _num(v.get("used")) is not None]
    days = [v for v in _feed(s, "spend_day", dict, machine) if _num(v.get("usd")) is not None]
    # one login's machines each report the login's whole use, so the fullest reading stands and never a sum
    tanks = [{"label": "week", "value": _pct(max(week))}] if week else []
    caps = [_pct(100 * _num(v["usd"]) / cap) for v in days if (cap := _num(v.get("cap"))) and cap > 0]  # the cap holds what is assumed too
    tanks += [{"label": "day's cap", "value": max(caps)}] if caps else []
    spent, assumed = day_money(max(days, key=lambda v: _num(v["usd"]))) if days else (0.0, 0.0)
    usage = {"kind": "tanks", "title": "USAGE", "stat": f"{min(COST_CAP, spent):.2f} usd today" if days else ""}
    if assumed >= 0.005:  # the words of fmt.assumed in pages.js, but for what the stat says
        usage["foot"] = f"${min(COST_CAP, assumed):,.2f} assumed for runs that told no cost"
    usage.update({"data": {"tanks": tanks}} if tanks else {"empty": "no usage reading yet"})
    return [
        _tests_panel(s, sorted(s["now"]) if machine is None else [machine]) if tests else _panel("TESTS", "", None),
        _panel("TEST CLASSES", f"{len(failing)} failing", None if not tests else
               [{"label": _lab(n.removeprefix("test_"), 20), "state": "fail"} for n in failing],
               f"{_n(sum(_count(v.get('green')) for v in tests), 'module')} green"),
        usage,
    ]


def _guard_panel(s, machine):
    """The guard's last hour on one machine: the rules that refused most (it also keeps the sheet's last row full)."""
    got = _feed(s, "guard", dict, machine)
    rules = [r for v in got for r in (v.get("rules") if isinstance(v.get("rules"), list) else ()) if isinstance(r, dict)]
    return _panel("GUARD", f"{sum(_count(v.get('refused')) for v in got)} refused", None if not got else
                  [{"label": _lab(f"{_count(r.get('n'))} {_s(r.get('rule')) or 'rule'}", 20), "state": "warn"} for r in rules],
                  "the last hour, by rule")


# ---------------------------------------------------------------- zooms: the panels of each level

def _projects(state):
    """Every project the map knows: one a lane names, or one with a cost."""
    return {L["project"] for L in state["lanes"].values()} - {""} | set(state["costs"]["projects"])


def _check_zoom(state, zoom, focus):
    if zoom not in ZOOMS:
        raise ValueError(f"zoom {zoom!r} isn't one of {list(ZOOMS)}")
    if zoom == "org":
        return
    if focus is None:
        raise ValueError(f"a {zoom} zoom needs a {zoom} name as its focus")
    if not isinstance(focus, str):
        raise ValueError(f"a {zoom} focus is a name, not {type(focus).__name__}")
    known = {"machine": state["machines"], "lane": state["lanes"], "project": _projects(state)}[zoom]
    if focus not in known:
        raise ValueError(f"no {zoom} {focus!r} in the map yet; the {zoom}s are {sorted(known)[:12]}")


def _lab(v, n):
    """A label of at most n characters: a blank one is "?", since the kit takes no empty label."""
    return str(v)[:n].strip() or "?"


def _clock(ts):
    """The HH:MM or HH:MM:SS of an event's ts (an ISO stamp or a bare clock), or '' when the ts has none (a date only, an
    epoch number): seconds keep two stages in one minute apart, and with a stage name the label stays within 20 characters."""
    m = re.search(r"\d{1,2}:\d{2}(?::\d{2})?", str(ts))
    return m.group(0) if m else ""


def _n(count, word):
    """A count with its noun, singular for one: '1 train', '2 trains'."""
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def _tiles(items):
    """Tile items, capped at the kit's TILE_CAP: an empty list gets one idle placeholder (a tiles panel needs one tile),
    and a longer one keeps the first TILE_CAP - 1 and a '+N more' tile for the rest."""
    if not items:
        return [{"label": "none yet", "state": "idle"}]
    if len(items) > TILE_CAP:
        return items[:TILE_CAP - 1] + [{"label": f"+{len(items) - TILE_CAP + 1} more", "state": "idle"}]
    return items


def _latest(items):
    """Tile items keeping the last ones listed: past TILE_CAP the first are folded into one '+N earlier' tile. A lane's
    timeline is in time order, so this keeps its latest stages. The gates are listed train by train, so this keeps the
    latest gates of the stream across trains, not only the last train's."""
    if len(items) > TILE_CAP:
        return [{"label": f"+{len(items) - TILE_CAP + 1} earlier", "state": "idle"}] + items[-(TILE_CAP - 1):]
    return items


def _lane_state(L):
    return "ok" if L["landed"] else "idle" if L.get("dropped") else "warn" if L["stage"] == "fix" else "busy"


def _mname(s, m):
    """A machine's name; its id where no report named it."""
    return (s["machines"].get(m) or {}).get("name") or m


FLOW_CLASSES, FLOW_BOXES = 6, 3  # the most test classes and test workers the flow names; the rest share one box each


def _tests_panel(s, ids):
    """The test classes running now, each flowing to the machine or test worker that runs it."""
    rows = [(k, _mname(s, m) if on == "here" else on) for m in ids for k, on in s["machines"][m].get("tests", ())]
    private = sum(s["machines"][m].get("private", 0) for m in ids)
    slots, used = (int(sum(s["machines"][m].get(k, 0) for m in ids)) for k in ("slots", "used"))
    if not rows:
        nodes = [{"id": "c0", "label": "no test class", "column": 0}, {"id": "w0", "label": "workers", "column": 2}]
        edges = [{"from": "c0", "to": "w0", "calls": 0}]
    else:
        boxes = list(dict.fromkeys(on for _, on in rows))
        at = {on: f"w{min(i, FLOW_BOXES - 1)}" for i, on in enumerate(boxes)}
        nodes = []
        for i, (k, _) in enumerate(rows[:FLOW_CLASSES]):
            mod, _, cls = k.partition(".")
            nodes.append({"id": f"c{i}", "label": _lab(cls or mod, 16), "sub": mod[:22] if cls else "", "column": 0})
        flow = {(f"c{i}", at[on]): 1 for i, (_, on) in enumerate(rows[:FLOW_CLASSES])}
        if rest := rows[FLOW_CLASSES:]:
            nodes.append({"id": "more", "label": f"+{len(rest)} more", "column": 0})
            flow.update({("more", at[on]): 1 for _, on in rest})
        for i, on in enumerate(boxes[:FLOW_BOXES]):
            past = len(boxes) - FLOW_BOXES if i == FLOW_BOXES - 1 else 0
            nodes.append({"id": f"w{i}", "label": _lab(on, 16) if past <= 0 else f"{past + 1} more workers", "column": 2,
                          "sub": f"running {sum(at[w] == f'w{i}' for _, w in rows)}"})
        edges = [{"from": a, "to": b} for a, b in flow]
    return {"kind": "arch", "title": "TESTS", "stat": f"{len(rows) + private} running",
            "foot": f"{used} of {_n(slots, 'local test slot')} in use" if slots else "", "data": {"nodes": nodes, "edges": edges}}


def _lane_tiles(lanes):
    """The open lanes first, each kind newest first: past the cap it is old closed lanes that are left out."""
    lanes = sorted(reversed(lanes), key=lambda kv: not _open(kv[1]))
    return _tiles([{"label": _lab(k, 20), "state": _lane_state(L)} for k, L in lanes])


def _worker_tiles(workers):
    workers = sorted(workers, key=lambda kv: not kv[1]["running"])  # past the cap the stopped ones are left out
    return _tiles([{"label": _lab(W.get("worker", k), 20), "state": "busy" if W["running"] else "idle"} for k, W in workers])


def _lanes_board(lanes):
    """A lanes panel's data: every stage as a rail, each lane at its stage; an empty board gets one lane at brief."""
    return {"stages": list(STAGES),
            "lanes": [{"label": _lab(k, 16), "at": STAGES.index(L["stage"])} for k, L in lanes] or [{"label": "none", "at": 0}]}


def _waterfall(pairs):
    """Bars from start to a closing total. Past TOP_COSTS the smallest are folded into one 'other' bar, so the bars always
    add up to the total the stat shows."""
    pairs = sorted(pairs, key=lambda kv: -kv[1])
    if len(pairs) > TOP_COSTS:
        rest = round(sum(v for _, v in pairs[TOP_COSTS - 1:]), 2)
        pairs = pairs[:TOP_COSTS - 1] + [("other", rest)]
    total = round(sum(v for _, v in pairs), 2)
    steps = [{"label": "start", "value": 0, "total": True}]
    steps += [{"label": _lab(k, 12), "value": v} for k, v in pairs]
    return {"steps": steps + [{"label": "total", "value": total, "total": True}]}


def _gate_state(result):
    """pass is ok, fail is fail; anything still running, or not said, is busy."""
    return {"pass": "ok", "fail": "fail"}.get(result, "busy")


def _load_state(v):
    return "fail" if v >= 95 else "warn" if v >= 80 else "busy" if v >= 50 else "ok"


def _org(s):
    machines = sorted(s["machines"].items())
    active = [(k, L) for k, L in s["lanes"].items() if not L["landed"] and not L.get("dropped")]
    gates = [(f"{t}/{g['gate']}", g) for t, T in s["trains"].items() for g in T["gates"]]
    return [
        {"kind": "tiles", "title": "MACHINES", "stat": _n(len(machines), "machine"),
         "data": {"tiles": _tiles([{"label": _lab(_mname(s, m), 20), "state": _load_state(v["load"]) if v["reported"] else "idle"}
                                   for m, v in machines])}},
        {"kind": "waterfall", "title": "COST BY PROJECT", "stat": f"{s['costs']['total']:.2f} usd",
         "foot": f"{_n(s['costs']['refused'], 'cost')} refused: over the cap, or a refund past zero" if s["costs"]["refused"]
                 else s["costs"].get("window", ""),
         "data": _waterfall(s["costs"]["projects"].items())},
        {"kind": "lanes", "title": "LANES", "stat": f"{len(active)} active", "data": _lanes_board(active[-TOP:])},
        {"kind": "tiles", "title": "TRAIN GATES", "stat": _n(len(s["trains"]), "train"),
         "data": {"tiles": _tiles(_latest([{"label": k[-20:], "state": _gate_state(g["result"])} for k, g in gates]))}},  # its gate and
        #                                                                                 the end of its train's id, which tells trains apart
        {"kind": "tiles", "title": "WORKERS", "stat": f"{sum(W['running'] for W in s['workers'].values())} running",
         "foot": "the agent sessions on every machine", "data": {"tiles": _worker_tiles(sorted(s["workers"].items()))}},
        {"kind": "tiles", "title": "LANE STATES", "stat": _n(len(s["lanes"]), "lane"),
         "data": {"tiles": _lane_tiles(list(s["lanes"].items()))}},
    ] + _now_panels(s)


def _machine_panels(s, m):
    M = s["machines"][m]
    lanes = [(k, L) for k, L in s["lanes"].items() if L["machine"] == m]
    workers = [(k, W) for k, W in sorted(s["workers"].items()) if W["machine"] == m]
    tanks = [{"label": "load", "value": M["load"]}, {"label": "memory", "value": M["mem"]}, {"label": "disk", "value": M["disk"]}]
    return [
        {"kind": "tanks", "title": "LOAD", "stat": f"{M['load']}%" if M["reported"] else "no report",
         "foot": _lab(_mname(s, m), 70), "data": {"tanks": tanks}},
        {"kind": "tiles", "title": "LANES", "stat": _n(len(lanes), "lane"), "data": {"tiles": _lane_tiles(lanes)}},
        {"kind": "tiles", "title": "WORKERS", "stat": _n(len(workers), "worker"), "data": {"tiles": _worker_tiles(workers)}},
        {"kind": "waterfall", "title": "COST BY PROJECT",
         "stat": f"{round(sum(s['costs']['cells'].get(m, {}).values()), 2):.2f} usd",
         "foot": s["costs"].get("window", ""), "data": _waterfall(s["costs"]["cells"].get(m, {}).items())},
    ] + _now_panels(s, machine=m) + [_guard_panel(s, m)]


def _project_panels(s, p):
    lanes = [(k, L) for k, L in s["lanes"].items() if L["project"] == p]
    by_machine = [(_mname(s, m), cells[p]) for m, cells in s["costs"]["cells"].items() if p in cells]
    return [
        {"kind": "lanes", "title": "LANES", "stat": _n(len(lanes), "lane"), "data": _lanes_board(lanes[-TOP:])},
        {"kind": "tiles", "title": "LANE STATES", "stat": _n(len(lanes), "lane"), "data": {"tiles": _lane_tiles(lanes)}},
        {"kind": "waterfall", "title": "COST BY MACHINE", "stat": f"{round(sum(v for _, v in by_machine), 2):.2f} usd",
         "data": _waterfall(by_machine)},
    ] + _now_panels(s, project=p)


def _lane_panels(s, k):
    L = s["lanes"][k]
    counts = {}  # each stage hop the lane made, counted
    for hop in zip(L["path"], L["path"][1:]):
        counts[hop] = counts.get(hop, 0) + 1
    transitions = [{"from": a, "to": b, "count": c} for (a, b), c in counts.items()] or [
        {"from": STAGES[0], "to": STAGES[1], "count": 0}]  # a lane that has not moved yet still draws one arrow
    transitions = sorted(transitions, key=lambda t: -t["count"])[:TRANS_CAP]  # the kit takes 20; the commonest stay
    workers = [(w, W) for w, W in sorted(s["workers"].items()) if W["lane"] == k]
    timeline = [{"label": _lab(f"{stage} {_clock(when)}" if _clock(when) else stage, 20),
                 "state": _lane_state(L) if i == len(L["path"]) - 1 else "busy"}
                for i, (stage, when) in enumerate(zip(L["path"], L["when"]))]  # each stage entry, with its event ts's clock
    return [
        {"kind": "tiles", "title": "LANE", "stat": "landed" if L["landed"] else "open",
         "foot": _lab(f"task {L['task']} on {L['project'] or 'no project'} at {_mname(s, L['machine']) or 'no machine'}", 70),
         "data": {"tiles": _tiles([{"label": _lab(v or "none", 20), "state": _lane_state(L)}
                                   for v in (L["task"], L["project"], _mname(s, L["machine"]))])}},
        {"kind": "statemachine", "title": "STAGES", "stat": f"at {L['stage']}",
         "data": {"states": list(STAGES), "current": L["stage"], "final": ["land"], "transitions": transitions}},
        {"kind": "tiles", "title": "TIMELINE", "stat": _n(len(L["path"]), "stage"),
         "data": {"tiles": _tiles(_latest(timeline))}},
        {"kind": "tiles", "title": "WORKERS", "stat": _n(len(workers), "worker"), "data": {"tiles": _worker_tiles(workers)}},
    ]


def panels(state, zoom="org", focus=None):
    """The panels of one zoom level: each {kind, title, stat, data}. A focus names the machine, project or lane."""
    _check_zoom(state, zoom, focus)
    if zoom == "org":
        return _org(state)
    if zoom == "machine":
        return _machine_panels(state, focus)
    if zoom == "project":
        return _project_panels(state, focus)
    return _lane_panels(state, focus)


def links(state, zoom="org", focus=None):
    """Where a reader can go from this level: one zoom down into each thing it shows, and up to the org."""
    _check_zoom(state, zoom, focus)
    out = []
    if zoom == "org":
        out += [{"label": _mname(state, m), "zoom": "machine", "focus": m} for m in sorted(state["machines"])]
        out += [{"label": p, "zoom": "project", "focus": p} for p in sorted(_projects(state))]  # the projects _check_zoom accepts
    elif zoom == "machine":
        out += [{"label": k, "zoom": "lane", "focus": k} for k, L in state["lanes"].items() if L["machine"] == focus]
    elif zoom == "project":
        out += [{"label": k, "zoom": "lane", "focus": k} for k, L in state["lanes"].items() if L["project"] == focus]
    else:
        L = state["lanes"][focus]
        if L["machine"]:
            out.append({"label": _mname(state, L["machine"]), "zoom": "machine", "focus": L["machine"]})
        if L["project"]:
            out.append({"label": L["project"], "zoom": "project", "focus": L["project"]})
    if zoom != "org":
        out.append({"label": "org", "zoom": "org", "focus": None})
    return out


def spec(state, zoom="org", focus=None, style="board"):
    """The level as one panel-kit spec: the level's own panels with the agent's kept edits applied in order, so the
    page, the poll and render all serve them. An edit whose panel is gone after new events is skipped, not fatal."""
    ps = [_drawable(p, style) for p in panels(state, zoom, focus)]
    title = "Sampo live map" if zoom == "org" else _lab(f"Sampo live map: {zoom} {focus}", 80)  # the kit's spec title cap
    sp = {"name": f"factory-map-{zoom}", "title": title, "style": style, "panels": ps}
    for op in state.get("edits", {}).get(_edit_key(zoom, focus), []):
        try:
            sp = _apply_op(sp, op)
        except ValueError:
            continue
    return sp


def _drawable(panel, style):
    """The panel, or its empty form when the kit refuses it alone: what one machine reported costs its panel, never the sheet."""
    if not _kit.check_spec({"name": "factory-map-panel", "title": panel["title"], "style": style, "panels": [panel]}):
        return panel
    return {"kind": "tiles", "title": panel["title"], "stat": "", "empty": "a report could not be drawn"}


def _edit_key(zoom, focus):
    return f"{zoom}:{focus or ''}"


_OP_ARITY = {"extend": 2, "replace": 3, "remove": 2}


def _apply_op(sp, op):
    verb = op[0] if isinstance(op, (tuple, list)) and op else None
    if verb in _OP_ARITY and len(op) != _OP_ARITY[verb]:
        raise ValueError(f"a {verb} edit has {_OP_ARITY[verb] - 1} argument(s), not {len(op) - 1}")
    if verb == "extend":
        return extend(sp, op[1])
    if verb == "replace":
        return replace_panel(sp, op[1], op[2])
    if verb == "remove":
        return remove_panel(sp, op[1])
    raise ValueError(f"an edit is extend, replace or remove, not {verb!r}")


def edit(state, zoom, focus, op):
    """Keep one agent panel edit for a level, so the server serves it on the next poll or page. op is ("extend", panel),
    ("replace", title, panel) or ("remove", title). The edit is checked against the level as it stands; a refused one
    raises ValueError and is not kept. The level's panels are still computed from the events, so the edit stays live."""
    op = copy.deepcopy(tuple(op))  # kept by value: a caller's later change to its panel dict is not the kept edit
    _apply_op(spec(state, zoom, focus), op)
    state.setdefault("edits", {}).setdefault(_edit_key(zoom, focus), []).append(op)
    return state


def _panel_ok(panel):
    """The checks every agent panel edit makes before the kit sees it: an object, of a kind the kit draws. An unhashable
    kind (a list) is refused by name, not a TypeError."""
    if not isinstance(panel, dict):
        raise ValueError(f"a panel is an object with kind, title and data, not {type(panel).__name__}")
    kind = panel.get("kind")
    if not isinstance(kind, str) or kind not in _kit.KINDS:
        raise ValueError(f"kind {kind!r} isn't one of {list(_kit.KINDS)}")


def _titles(spec_):
    return [p.get("title") if isinstance(p, dict) else None for p in spec_["panels"]]


def _checked(out):
    errs = _kit.check_spec(out)
    if errs:
        raise ValueError("; ".join(errs))
    return out


def _titled(spec_, title, verb):
    """The index of the panel titled `title`, or a ValueError naming the titles there are."""
    idx = [i for i, p in enumerate(_titles(spec_)) if isinstance(title, str) and p == title]
    if not idx:
        raise ValueError(f"no panel titled {title!r} to {verb}; the titles are {_titles(spec_)}")
    return idx[0]


def extend(spec_, panel):
    """A copy of spec with one more panel. A panel of an unknown kind, or one the kit's schema refuses, raises ValueError
    naming the field, so an agent's edit is either valid or says why not."""
    _panel_ok(panel)
    out = copy.deepcopy(spec_)
    out["panels"].append(copy.deepcopy(panel))
    return _checked(out)


def replace_panel(spec_, title, panel):
    """A copy of spec with the panel titled `title` swapped for `panel`: the change half of an agent's edit, checked the
    same way as `extend`. No panel with that title, or a spec the kit refuses, raises ValueError."""
    _panel_ok(panel)
    i = _titled(spec_, title, "change")
    out = copy.deepcopy(spec_)
    out["panels"][i] = copy.deepcopy(panel)
    return _checked(out)


def remove_panel(spec_, title):
    """A copy of spec with the panel titled `title` taken out. No such panel, or a spec the kit refuses without it,
    raises ValueError (a spec with no panels is refused by the kit)."""
    i = _titled(spec_, title, "remove")
    out = copy.deepcopy(spec_)
    del out["panels"][i]
    return _checked(out)


def render_spec(sp, scheme="dark", cols=3):
    """Any spec (a level's, or one an agent extended with `extend`) as one svg: the panel kit's contact sheet, `cols` wide."""
    _check_style(sp.get("style", "board"), scheme)
    errs = _kit.check_spec(sp)
    if errs:
        raise ValueError("; ".join(errs))
    return _kit.sheet_svg(sp["panels"], _kit.theme(sp["style"], scheme), cols=cols)


def render(state, zoom="org", focus=None, style="board", scheme="dark"):
    """The level as one svg: the panel kit's contact sheet in the chosen style and scheme."""
    return render_spec(spec(state, zoom, focus, style), scheme, COLS[zoom])


def _check_style(style, scheme):
    if style not in STYLES or scheme not in SCHEMES:
        raise ValueError(f"style isn't one of {list(STYLES)}, scheme isn't one of {list(SCHEMES)}")


def _query(zoom, focus, style, scheme, fmt=None):
    q = {"zoom": zoom, "style": style, "scheme": scheme}
    if focus:
        q["focus"] = focus
    if fmt:
        q["format"] = fmt
    return urlencode(q)


def page(state, zoom="org", focus=None, style="board", scheme="dark", live=None):
    """The level as a page: its svg, a zoom bar (one level down into each thing shown, and up to org), and the poller that
    keeps the sheet live. The poller reads the same level as svg from the page's own URL with format=svg, or from live
    (a URL the hub serves the sheet at, T-11208) when given."""
    _check_style(style, scheme)
    with open(os.path.join(WEB, "map.html"), encoding="utf-8") as f:
        tmpl = f.read()
    # T-11427: the nav holds at most TILE_CAP links, and the last one stays (the org link, up from a lower level)
    shown = links(state, zoom, focus)
    kept = shown if len(shown) <= TILE_CAP else shown[:TILE_CAP - 1] + shown[-1:]
    here = _mname(state, focus) if zoom == "machine" else focus
    nav = f'<b aria-current="page">{_kit.esc(zoom if zoom == "org" else f"{zoom}: {here}")}</b>'  # T-11480: the level the reader is at
    nav += "".join(f'<a href="{_kit.esc("?" + _query(x["zoom"], x["focus"], style, scheme))}">'
                  f'{_kit.esc(x["zoom"])}: {_kit.esc(x["label"])}</a>'
                  for x in kept)
    if len(shown) > len(kept):
        nav += f'<span class="more">+{len(shown) - len(kept)} more</span>'  # counted, not drawn: the page stays small
    vals = {"title": _kit.esc(spec(state, zoom, focus, style)["title"]), "scheme": scheme,
            "live_url": _kit.esc((live or "") + "?" + _query(zoom, focus, style, scheme, "svg")), "nav": nav,
            "sheet": render(state, zoom, focus, style, scheme)}
    # one pass: a value that happens to contain a placeholder name is never filled in a second time
    return re.sub(r"\{\{(\w+)\}\}", lambda m: vals[m.group(1)], tmpl)


def route(state, query, live=None):
    """One request to the map, given the current state and the query as a dict: (status, content type, body). The hub
    holds the state and applies each live event to it; a poll asks format=svg and gets the sheet alone. live: the path
    the page polls for its sheet (T-11208), beside the page; None polls its own URL."""
    zoom, focus = query.get("zoom", "org"), query.get("focus") or None
    style, scheme = query.get("style", "board"), query.get("scheme", "dark")
    try:
        _check_style(style, scheme)
    except ValueError as e:
        return 400, "text/plain; charset=utf-8", str(e)
    try:
        if query.get("format") == "svg":
            return 200, "image/svg+xml", render(state, zoom, focus, style, scheme)
        return 200, "text/html; charset=utf-8", page(state, zoom, focus, style, scheme, live=live)
    except ValueError as e:
        return 404, "text/plain; charset=utf-8", str(e)
    except OSError as e:  # the page's template is read from disk: a missing or unreadable one is said, not a crash
        return 500, "text/plain; charset=utf-8", "the map page is unavailable"  # the path stays out of the reply
