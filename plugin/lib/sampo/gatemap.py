"""T-3278: sampo gatemap FILES forecasts which self-change gates a change will hit, from past refusals, with one smallest
fix each. learn() turns refusals (self-change holds, merge refusals, guard blocks, failed closes) into per-gate records
of trigger (file, rule or command) and count; predict() names the gates a file list will likely hit, with confidence
h/(h+1) from the history it matched. Read-only, and it runs no gate: selfgate.gate is minutes of bench. Proof decides;
this only advises. T-8896: pass_rate(feats, rows) forecasts a lane's first-pass probability from the recorded first-finish
verdicts of tasks of its kind, tier, area and builder model; the review queue (lanepilot._awaiting) weighs a review's size by it."""
import collections
import json
import os
import re
import time

from sampo import core as c
from sampo import selfgate

SHA = re.compile(r"^[0-9a-f]{7,40}$")  # a ledger sha reaches git's argv: a leading '-' would read as an option
SHIM = re.compile(r"plugin/lib/fm[^/]*\.py$")  # an fm shim aliases its sampo module, which owes the test
LEARN_EVENTS = 5000  # the newest ledger events learn() reads
SHAS = 50  # distinct self-change shas, newest first, whose changed files learn() looks up (a git call each, timeout 5 s)
MAX_FILES = 200
SELF_GATES = ("footprint", "verbs", "timing", "guard case")  # what selfgate.gate holds on, from history

FIX = {
    "footprint": "cut one always-on line or hook elsewhere in the same change, so the growth has a cut to pay for it",
    "verbs": "remove one fm verb in the same change, or fold it into an existing one",
    "timing": "move the new work off the hook's path: a lazy import, or after the hook has answered",
    "guard case": "keep the guard case's text; add the new case beside it rather than changing it",
    "changelog": "give one CHANGELOG line in your report, in the style of the existing entries",
    "merge refused": "fix what the merge refusal named, then merge again",
    "close failed": "run the failing command shown in its tail, fix it, then finish",
    "guard block": "use the allowed route for this command, or ask for its category with sampo ask",
}


def row_gate(row):
    """The self-change gate a selfgate refusal row belongs to (its text starts the way selfgate.gate writes it)."""
    if row.startswith("footprint "):
        return "footprint"
    if row.startswith("verbs "):
        return "verbs"
    if row.startswith("hook "):
        return "timing"
    if row.startswith(("guard: ", "guard case ")):
        return "guard case"
    return None  # "the self-change gate couldn't run" and anything new: not a gate to learn from


def clean(f):
    """A repo-relative path from a CLI arg or a git line, or None: no absolute path, no '..' escape, no NUL."""
    f = str(f or "").strip()
    if not f or "\x00" in f or os.path.isabs(f):
        return None
    f = os.path.normpath(f).replace(os.sep, "/")
    return None if f == "." or f == ".." or f.startswith("../") else f


def _files_of(p, sha):
    """The files a commit changed, or None when git can't list them (predict then counts its refusal for every change)."""
    if not SHA.match(sha):
        return []
    names = c.git_paths(c._git(p.root, "diff-tree", "--no-commit-id", "--name-only", "-r", "-z", sha, timeout=5, fail=None))
    if names is None:
        return None
    return [f for f in (clean(x) for x in names) if f][:MAX_FILES]


def learn(p, gates=None):
    """[{gate, count, triggers: [{kind, value, count}]}], most refused first. gates limits what is learned (None: all);
    predict asks for the self-change gates only, so the other ledger sources are not read. kind is file (a changed file
    of a refused commit), command (a failed close or a guard block) or rule (a merge refusal's reason). count is
    refusals: a refusal event counts once for a gate however many of its rows name it; a trigger counts once per
    refusal it was part of."""
    def wanted(gate):
        return gates is None or gate in gates

    records = {}

    def add(gate, pairs):
        g = records.setdefault(gate, {"count": 0, "triggers": collections.Counter(), "unreadable": 0})
        g["count"] += 1
        for kind, value in pairs:
            g["triggers"][(kind, value)] += 1

    kinds = tuple(k for k, on in (
        ("self_change_refused", any(wanted(g) for g in SELF_GATES)),
        ("enforce", wanted("merge refused")),
        ("first_brief_close_failed", wanted("close failed"))) if on)
    events = c.ledger_events(p, kinds)[-LEARN_EVENTS:][::-1] if kinds else []  # newest first
    files_of = {}
    for e in events:
        d, ev = e.get("data") or {}, e.get("event")
        if ev == "self_change_refused":
            sha = str(d.get("sha") or "")
            if sha not in files_of and len(files_of) < SHAS:
                files_of[sha] = _files_of(p, sha)
            files = files_of.get(sha, [])
            for gate in _refusals(e):  # the one reading of a refusal event's gates, once per gate
                if gate and wanted(gate):
                    if files is None:  # git could not list the commit's files: the gate applies to every change (predict)
                        add(gate, [])
                        records[gate]["unreadable"] += 1
                    else:
                        add(gate, [("file", f) for f in files] or [("rule", "files unknown")])
        elif ev == "enforce" and d.get("kind") == "merge_refused":
            add("merge refused", [("rule", c.fit(re.sub(r"\d+", "N", c.plain(str(d.get("reason") or "?"))), 60))])
        elif ev == "first_brief_close_failed":
            add("close failed", [("command", c.fit(c.plain(str(d.get("cmd") or "?")), 80))])
    if wanted("guard block"):
        for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), 30000):
            if e.get("kind") == "guard_block" and e.get("project") == p.slug and not c.probe_row(e):
                add("guard block", [("command", c.fit(c.plain(str(e.get("cmd") or e.get("category") or "?")), 80))])
    return [{"gate": k, "count": v["count"], "unreadable": v["unreadable"],  # unreadable: refusals of commits git couldn't list
             "triggers": [{"kind": kind, "value": val, "count": n} for (kind, val), n in v["triggers"].most_common(20)]}
            for k, v in sorted(records.items(), key=lambda kv: (-kv[1]["count"], kv[0]))]


def _base(p):
    """The diff base a lane's change is measured from: the closest of its merge-bases with main or master, local or
    remote, and (from a lane) the main checkout's HEAD. T-4060: the closest, because a local main is often stale (ship
    pushes the work branch to origin/main) and a stale base made every module since read as new. HEAD when none."""
    refs = ["origin/main", "main", "origin/master", "master"]
    main = c.main_worktree(p.root)
    if main and os.path.realpath(main) != os.path.realpath(p.root):
        refs.append(c._git(main, "rev-parse", "HEAD", timeout=5).strip())
    bases = {b for b in (c._git(p.root, "merge-base", "HEAD", r, timeout=5, fail="").strip() for r in refs if r) if b}
    return min(bases, key=lambda b: int(c._git(p.root, "rev-list", "--count", f"{b}..HEAD", timeout=10,
                                                fail="").strip() or 10 ** 9), default="HEAD")


def _new_since(p, f, base):
    """True when f is not in the base: a module committed on this branch is new to the change too. A git that timed
    out (124) or couldn't run (127) says nothing about the file (T-4060: load made the old 2 s default read as new)."""
    return c._git(p.root, "cat-file", "-e", f"{base}:{f}", timeout=10, proc=True).returncode not in (0, 124, 127)


def _shim(p, f):
    """An fm shim: plugin/lib/fmX.py that aliases its sampo module (sys.modules[__name__] = ...), so it owes no test."""
    if p is None or not SHIM.match(f):
        return False
    try:
        with open(os.path.join(p.root, f), encoding="utf-8", errors="replace") as fh:
            return "sys.modules[__name__]" in fh.read(4096)
    except OSError:
        return False


def _cached_map(p):
    try:
        with open(os.path.join(p.dir, "hook-modules.json"), encoding="utf-8") as fh:
            m = json.load(fh).get("map")
        return m if isinstance(m, dict) else None
    except (OSError, ValueError, AttributeError):
        return None


def predict(files, p=None, records=None):
    """[{gate, confidence, fix, why}] the gates a change to these files will likely hit, most confident first. Rules
    (tests, the docs of a new module, the changelog) are certain; self-change gates need history on a changed file
    (confidence h/(h+1), h the refusals that named the most-refused changed file); the timing bench is named by the hook
    map when one is cached. p adds history and new-file detection; without it, rules only."""
    files = [f for f in (clean(x) for x in files) if f][:MAX_FILES]
    rows = []

    def row(gate, conf, why, fix=None):
        rows.append({"gate": gate, "confidence": round(conf, 2), "fix": fix or FIX[gate], "why": why})

    owed = [f"plugin/tests/test_{os.path.basename(f)[:-3]}.py" for f in files
            if f.startswith("plugin/lib/") and f.endswith(".py") and not _shim(p, f)]
    if owed:
        # T-6432: foreman's runner is named only in a repo that has it (kith sessions got 'No such file' from it)
        runner = "nice -n 10 python3 plugin/tests/run.py <name>" if p is not None and os.path.isfile(
            os.path.join(p.root, "plugin", "tests", "run.py")) else "your repo's own test command for <name>"
        row("tests", 1.0, "rule: a changed module owes its test file",
            f"add or update {c.joinmore(owed, 3)} and run it niced: {runner}")
    if p is not None:
        base = _base(p)
        new = [f for f in files[:20] if f.startswith("plugin/lib/") and f.endswith(".py") and _new_since(p, f, base)]
        if new:
            row("docs", 1.0, "rule: a new module owes its shim, a MASTER.md bullet and a docs/map line",
                "run sampo module new NAME (it writes the fm shim, the MASTER.md bullet and the docs/map line) for " + c.joinmore(new, 3))
    if files:
        row("changelog", 1.0, "rule: every change gets a CHANGELOG line")
    judged = any(selfgate._judged(f) or selfgate._benched(f) for f in files)
    hmap = _cached_map(p) if p is not None else None
    timing_on = selfgate.needs_timing(files, hmap) if hmap is not None else None
    if timing_on:
        row("timing", 1.0, "hook map: a hook imports a changed module, so the timing bench runs")
    if judged and p is not None:
        for rec in records if records is not None else learn(p, gates=SELF_GATES):
            gate = rec["gate"]
            if gate not in SELF_GATES or gate == "timing" and timing_on is not None:
                continue  # the cached hook map already decided timing, yes or no
            h = max((t["count"] for t in rec["triggers"] if t["kind"] == "file" and t["value"] in files), default=0)
            h = max(h, rec.get("unreadable", 0))  # fail closed: a refusal whose commit git couldn't list counts for every change
            if h:
                row(gate, h / (h + 1), f"{h} past refusal{'s' if h > 1 else ''} on a changed file")
    return sorted(rows, key=lambda r: (-r["confidence"], r["gate"]))


REFUSAL_EVENTS = ("gate_refused", "plan_gate_refused", "enforce", "self_change_refused", "first_brief_close_failed",
                  "finding")  # T-6049: what carries a refusal or a review finding
# a plan edit or a file edit on the task, by the names the verbs log (cli.task_plan/task_step/task_ac/task_set, second's
# dissent, split, the edit hooks): a list from memory missed ac_edit, ac_add, step_add and task_set, and read a fixed gate
# as one that moved nothing. T-14347: the rule is the verb's event is the change; each plan_edit is its record, which
# accompanies a verb listed here, so it is not counted again, and plan_approved is an approval, not a change (recall's
# _ECHOED agrees).
CHANGE_EVENTS = ("task_plan", "task_set", "ac_add", "ac_edit", "ac_remove", "step_add", "step_reword", "step_remove",
                 "step_edit", "step_unchanged", "dissent", "task_split", "touched")
WINDOW = 50000  # ledger lines read, newest: a gate table is a recent view and the ledger only grows (as cost's tails are)
MAX_DAYS = 36500
PASS_EVENTS = ("lane_landed", "task_done")  # the task passed: a change after it answers no refusal
RED_EVENTS = ("lane_red_after_merge", "lane_revert_conflict")  # and an older ledger's enforce merge_refused whose reason starts "red after merge"
THRESHOLD = 0.2  # a gate whose refusals were followed by a change or a red less often than this is a removal candidate
FLOOR = 5  # refusals a gate needs before it can be one: under it the sample says nothing
UNMEASURED = "(no gate id)"


def _refusals(e):
    """[gate id or None] for each refusal one ledger event stands for (None: it carries no id), one per gate: an event
    naming a gate twice refused it once. A review finding is a refusal of its lens; a red after merge is no refusal (it
    is the outcome). `learn` reads its self-change refusals through this too."""
    return list(dict.fromkeys(_event_gates(e)))


def _event_gates(e):
    d, ev = e.get("data") or {}, e.get("event")
    if not isinstance(d, dict):
        return []
    if ev == "gate_refused":
        return [c.plain(str(d["gate"]))[:60] if isinstance(d.get("gate"), str) and d["gate"].strip() else None]
    if ev == "plan_gate_refused":
        kinds = d.get("kinds") if isinstance(d.get("kinds"), list) else []
        return [f"plan:{k}" if k in c.GAP_KINDS else None for k in kinds]
    if ev == "self_change_refused":
        return [row_gate(str(r)) for r in d.get("rows") or []] or [None]
    if ev == "enforce":
        return [] if d.get("kind") != "merge_refused" or str(d.get("reason") or "").startswith("red after merge") \
            else ["merge refused"]
    if ev == "first_brief_close_failed":
        return ["close failed"]
    if ev == "finding":
        if d.get("verdict") != "reported":  # confirmed/rejected judge a finding already counted; no verdict asks for nothing
            return []
        who = d.get("lens") if d.get("kind") != "tripwire" else "tripwire"
        return [f"review:{c.plain(str(who))[:30]}"] if isinstance(who, str) and who.strip() else [None]
    return []


def _is_red(e):
    d = e.get("data") or {}
    return e.get("event") in RED_EVENTS or (e.get("event") == "enforce" and isinstance(d, dict)
                                            and d.get("kind") == "merge_refused"
                                            and str(d.get("reason") or "").startswith("red after merge"))


def evidence(p, since="", threshold=THRESHOLD, floor=FLOOR):
    """T-6049: {gates: [{gate, refusals, changed, red, rate, candidate, unjoined}], unmeasured: {refusals}} from the
    ledger, most refused first. Each refusal (a plan gate, close gate, merge or self-change refusal, or a review
    finding) is joined, by its task, to the events after it in ledger order: changed is a plan or file edit on the task
    before the task passed (every refusal logged before that edit shares it: a batch of findings, or a refusal repeated
    with no edit between, is one episode, so the window is the task's, not the event's); red is a merge of the task that
    went red later. rate is the share of refusals followed by a change or a red (a refusal that had both counts once:
    counted twice it could hide a gate that moves nothing behind one that moved a refusal twice); a gate with at least
    `floor` refusals and a rate under `threshold` is a removal candidate. A refusal with no task cannot be joined
    (unjoined: counted, never a change).
    Reads the last WINDOW ledger lines, at or after `since` (a ts): never the whole ledger.
    Read-only: it writes nothing, and it advises (proof decides)."""
    events = [e for e in c.ledger_tail(p, WINDOW, kinds=REFUSAL_EVENTS + CHANGE_EVENTS + PASS_EVENTS + RED_EVENTS)
              if str(e.get("ts") or "") >= since]
    changes, passes, reds, found = {}, {}, {}, []
    for i, e in enumerate(events):
        ev, tasks = e.get("event"), [t for t in str(e.get("task") or "").split(",") if t]
        if ev in CHANGE_EVENTS:
            for t in tasks:
                changes.setdefault(t, []).append(i)
        if ev in PASS_EVENTS:
            for t in tasks:
                passes.setdefault(t, []).append(i)
        if _is_red(e):
            for t in tasks:
                reds.setdefault(t, []).append(i)
        for gate in _refusals(e):
            found.append((i, gate, tasks[0] if tasks else None))
    rows, unmeasured = {}, 0
    for i, gate, t in found:
        if gate is None:
            unmeasured += 1
            continue
        r = rows.setdefault(gate, {"gate": gate, "refusals": 0, "changed": 0, "red": 0, "moved": 0, "unjoined": 0})
        r["refusals"] += 1
        if t is None:
            r["unjoined"] += 1
            continue
        end = next((j for j in passes.get(t, []) if j > i), len(events))  # the task's window, not the event's
        ch = any(i < j < end for j in changes.get(t, []))
        rd = any(j > i for j in reds.get(t, []))
        r["changed"] += ch
        r["red"] += rd
        r["moved"] += ch or rd
    out = []
    for r in sorted(rows.values(), key=lambda r: (-r["refusals"], r["gate"])):
        r["rate"] = round(r.pop("moved") / r["refusals"], 3)
        r["candidate"] = r["refusals"] >= floor and r["rate"] < threshold
        out.append(r)
    return {"gates": out, "unmeasured": {"refusals": unmeasured}, "threshold": threshold, "floor": floor}


PRIOR = 0.5  # T-8896: a lane's first-pass rate when no recorded verdict matches any of its features


def features(b):
    """T-8896: a brief's features for the first-pass forecast: its kind, its tier, the area of its first scoped path (the
    first two parts) and its builder model when one is recorded. A feature without a value is left out."""
    scope = b.meta.get("scope") or []
    area = "/".join(str(scope[0]).split("/")[:2]) if scope else ""  # not a list: a path prefix, never a cut
    feats = {"kind": b.type, "tier": b.tier, "area": area, "model": str(b.meta.get("builder_model") or "")}
    return {k: v for k, v in feats.items() if v}


def first_pass_rows(p):
    """T-8896: (features, passed) for each brief whose first finish is recorded (outcomes._first_finish). The first
    verdict is the one that counts: a later pass or fail does not change it. Imported lazily: outcomes reads the ledger."""
    from sampo import outcomes
    first = outcomes._first_finish(p)
    return [(features(b), first[b.id]) for b in c.load_briefs(p, include_archive=True) if b.id in first]


def pass_rate(feats, rows):
    """T-8896: the forecast first-pass probability for a lane with features `feats`: for each feature value that has
    recorded verdicts, the Laplace-smoothed rate (passed + 1) / (n + 2), averaged over those values. No matching verdict
    gives PRIOR, so a kind and tier that passed more score above one that failed more."""
    rates = []
    for name, value in feats.items():
        seen = [passed for f, passed in rows if f.get(name) == value]
        if seen:
            rates.append((sum(seen) + 1) / (len(seen) + 2))
    return sum(rates) / len(rates) if rates else PRIOR


def cmd_evidence(args):
    """sampo gates --evidence: the cry-wolf table, one row per gate."""
    from sampo import cli
    p = cli.resolve(args)
    threshold = THRESHOLD if getattr(args, "threshold", None) is None else args.threshold
    if not 0 < threshold <= 1:  # nan and inf fail this too
        raise cli.UsageError("sampo gates --evidence: --threshold is a share above 0 and at most 1 (the default is 0.2)")
    days, since = getattr(args, "days", None), ""
    if days is not None:
        if not 1 <= days <= MAX_DAYS:
            raise cli.UsageError(f"sampo gates --evidence: --days is a count of days, 1 to {MAX_DAYS}")
        since = c.iso(time.time() - days * 86400)
    got = evidence(p, since=since, threshold=threshold)
    rows = got["gates"]
    lines = [f"gate evidence{f' (last {days} days)' if days else ''}: {sum(r['refusals'] for r in rows)} refusals over {len(rows)} gates "
             f"(removal candidate: at least {got['floor']} refusals and under {round(got['threshold'] * 100)}% followed "
             "by a change or a red)"]
    if rows:
        lines.append(f"  {'gate':<28} {'refused':>7} {'changed':>7} {'red':>4} {'moved':>6}")
    lines += [f"  {c.fit(c.plain(r['gate']), 28):<28} {r['refusals']:>7} {r['changed']:>7} {r['red']:>4} "
              f"{round(r['rate'] * 100):>5}%" + ("  removal candidate" if r["candidate"] else "") for r in rows]
    if not rows:
        lines.append("  no gate refusal in the ledger carries a gate id yet")
    if got["unmeasured"]["refusals"]:
        lines.append(f"  {UNMEASURED:<28} {got['unmeasured']['refusals']:>7}  unmeasured: a refusal with no gate id")
    return cli.out(args, got, "\n".join(lines))


def _worktree_files(p):
    """The changed files: tracked changes against the merge-base (deleted ones owe nothing), plus untracked ones."""
    tracked = c.git_paths(c._git(p.root, "diff", "-z", "--name-only", "--diff-filter=d", _base(p), timeout=10, fail=None))
    untracked = c.git_paths(c._git(p.root, "ls-files", "-z", "--others", "--exclude-standard", timeout=10, fail=None))
    if tracked is None or untracked is None:  # decides which gates a change needs: unreadable refuses, never a short list
        raise c.PolicyError(f"{p.slug}: git could not list the changed files for the gate map. Retry.")
    names = tracked + untracked
    seen = []
    for f in (clean(x) for x in names):
        if f and f not in seen:
            seen.append(f)
    return seen[:MAX_FILES]


def cmd_gatemap(args):
    from sampo import cli
    p = cli.resolve(args)
    raw = list(getattr(args, "files", None) or [])
    files = [f for f in (clean(x) for x in raw) if f]
    if raw and not files:
        raise cli.UsageError("gatemap takes repo-relative paths, e.g. plugin/lib/sampo/friction.py")
    if not raw:
        files = _worktree_files(p)
    rows = predict(files, p=p)
    head = (f"gatemap: {len(files)} changed file{'s' if len(files) != 1 else ''}: "
            + ", ".join(c.plain(f) for f in files[:3]) + (" …" if len(files) > 3 else "")) if files else "gatemap: no changed files"
    lines = [head] + [f"  {r['gate']:<12} {round(r['confidence'] * 100):>3}%  {c.fit(c.plain(r['fix']), 90)}" for r in rows[:10]]
    if len(rows) > 10:
        lines.append(f"  … {len(rows) - 10} more")
    if not rows:
        lines.append("  no self-change gate predicted from history or rules")
    return cli.out(args, {"files": files[:50], "gates": rows}, "\n".join(lines))
