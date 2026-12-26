"""T-10729: the ledger replayed through the runner's and pilot's decisions, dry. Step 1, the core: walk the ledger in chain
order (fm tidy's archives, then the live file) and rebuild each task's state at every decision point the runner or pilot
faced: a queue pick, a brief, a builder return, a review, an accept, a fix round, a land. No git writes, no spawns, no model
calls: the recorded outcomes answer. The divergence report then names each place where what the pilot would have done
(accept, land, stall) disagrees with what the ledger shows happened next, counted by class, each with its event."""
import re

from sampo import core as c

# the ledger kind -> the decision it records; the replay's state changes only on these kinds
DECISIONS = {
    "focus": "queue pick",
    "lane_new": "brief",
    "lane_start": "brief",
    "return_tip": "builder return",
    "pilot_review": "review",
    "accepted": "accept",
    "pilot_fix": "fix round",
    "changes_asked": "changes asked",
    "lane_merge": "land",
    "pilot_done": "pilot done",
    "pilot_outcome": "pilot outcome",
    "ran_red": "red run",
}

CHANGES_LOOP = 3  # changes asked this many times on one task is a loop, not a review
NEW_TIP_KINDS = ("return_tip", "pilot_commit", "lane_start", "lane_new")  # a tip the accept does not cover
PILOT_KINDS = ("pilot_review", "pilot_done", "pilot_outcome", "pilot_fix", "pilot_changes", "pilot_commit")  # the pilot ran


def new_state():
    """The per-task state the replay carries from one decision to the next. piloted: the pilot has handled the task (a
    land it never saw is a hand land, not a divergence)."""
    return {"accepted": False, "merged": False, "piloted": False, "changes": 0, "fix_rounds": 0, "decisions": 0}


def replay(p, since=""):
    """(event, decision, state) for each decision event of the project's ledger, oldest first: the state is the task's
    as the decision found it, before the event changes it. Events come only from the ledger (no caller reads a git repo,
    a lane, or a model), so the same ledger always replays to the same decisions."""
    tasks = {}
    for e in c.ledger_events(p, list(DECISIONS), since=since):
        task = e.get("task")
        if not task:
            continue
        st = tasks.setdefault(task, new_state())
        kind = e.get("event")
        yield e, DECISIONS.get(kind), dict(st)  # a copy: the state as this decision found it, not as the replay ends
        st["decisions"] += 1
        if kind in PILOT_KINDS:
            st["piloted"] = True
        if kind == "accepted":
            st["accepted"] = True
        elif kind == "lane_merge":
            st["merged"] = True
            st["accepted"] = False
        elif kind == "changes_asked":
            st["changes"] += 1
            st["accepted"] = False
        elif kind in NEW_TIP_KINDS:  # a new tip voids the accept of the old one
            st["accepted"] = False
        elif kind == "pilot_fix":
            st["fix_rounds"] += 1


def divergences(events):
    """The divergences in replayed decisions, each {class, task, ts, event, why}: an accept the ledger later reverses (a
    red run or changes asked before the land), a land with no accept behind it, a pilot stall (an exception outcome), a fix
    round the pilot could not make, and a task asked to change CHANGES_LOOP times. events is replay()'s output."""
    out, looped, asked = [], {}, {}
    said = {}  # a reason's digest (pilotsig.exception_key) -> the words some row gave it
    for e, decision, st in events:
        kind, task, ts = e.get("event"), e.get("task"), e.get("ts") or ""
        data = e.get("data") or {}

        def flag(klass, why):
            out.append({"class": klass, "task": task, "ts": ts, "event": kind, "why": why})

        if kind == "ran_red" and st["accepted"] and not st["merged"]:
            flag("accepted_then_red", "a red run after the accept: the pilot would have accepted what the gates reject")
        elif kind == "changes_asked" and st["accepted"] and not st["merged"]:
            flag("accepted_then_changes", "changes asked after the accept: the pilot accepted a tip it later rejected")
        elif kind == "lane_merge" and st["piloted"] and not st["accepted"]:
            flag("land_without_accept", "a land with no accept before it: the pilot would have landed unaccepted work")
        elif kind in ("pilot_done", "pilot_outcome") and data.get("outcome") == "exception":
            why, sig = str(data.get("why") or ""), str(data.get("sig") or "")
            if why and sig:
                said.setdefault(sig, why)
            flag("pilot_exception", why or ("sig " + sig if sig else "no reason recorded"))
        elif kind == "pilot_fix" and data.get("ok") is False:
            flag("fix_round_failed", str(data.get("why") or "the fix round did not make its edit"))
        if kind == "changes_asked":
            asked.setdefault(task, []).append(str(data.get("tree") or ""))
            if st["changes"] + 1 >= CHANGES_LOOP and task not in looped:  # st is before this event
                flag("changes_loop", "")
                looped[task] = out[-1]
    for task, d in looped.items():
        # T-10889: the same finding asked again and a new round of work are two causes: an ask on a tree that was asked
        # about before is the first (the pilot read an unchanged lane again), told from the tree each ask records
        trees = [x for x in asked[task] if x]
        same = len(trees) - len(set(trees))
        d["asks"], d["same_tree"] = len(asked[task]), same
        d["why"] = f"changes asked {len(asked[task])} times on this task, {same} of them on a tree already asked about"
    for d in out:  # T-13912: a sweep's row holds only its reason's digest (T-10438): said in the words a pilot_done gave it
        if d["class"] == "pilot_exception" and d["why"].startswith("sig "):
            d["why"] = said.get(d["why"][4:]) or f"reason {d['why'][4:]}, its words are on the task's brief (pilot_reason)"
    return out


def cmd_ledger_replay(args):
    """sampo ledger-replay: the report, as text or JSON. Reads the ledger only; nothing it finds is acted on."""
    import json
    from sampo import cli
    p = cli.resolve(args)
    rep = report(p, getattr(args, "since", "") or "")
    if getattr(args, "json", False):
        print(json.dumps(rep, indent=2, sort_keys=True))
        return 0
    print(f"{rep['decisions']} decisions replayed, {rep['divergences']} divergences")
    for klass, n in rep["classes"].items():
        ex = rep["examples"][klass]
        print(f"  {n:>6}  {klass}: {ex['task']} at {ex['ts']} ({ex['event']}): {ex['why']}")
    if rep["loop_asks"]:
        print(f"           {rep['loop_same_tree']:>6}  of the {rep['loop_asks']} asks in those loops came on a tree already asked about")
    for reason, n in rep["exception_reasons"].items():
        print(f"           {n:>6}  exception reason: {reason}")
    for cause, n in rep["causes"].items():  # T-8617: the waits and spent rounds, each by its cause, apart from the exceptions
        print(f"           {n:>6}  pilot cause: {cause}")
    w = rep["what_if"]
    print(f"with today's limits: {w['runs']} pilot runs and {w['fix_rounds']} fix rounds would not have started "
          f"(${w['usd']:.2f}, {w['minutes']:.0f} min), and {w['held']} lanes accepted after one would have waited for a person")
    return 0


WHAT_IF_KINDS = ("pilot_done", "pilot_exception", "pilot_fix", "review_cost", "return_tip", "lane_new", "lane_start", "accepted")


def what_if(p, since=""):
    """T-10729: the recorded history put to today's own bounds: which pilot runs and fix rounds would not start now, what they
    cost, and what that would have held back. The rules are the pilot's functions, not copies: a run at a tip whose
    exceptions are spent (pilotsig.exception_stamp and exception_tries), and a fix round past lanepilot.fix_rounds() and its
    one extra. Money is what the ledger recorded, time the runs' own seconds. held: tasks whose next accept came only
    after such a run, with no new tip between: today they wait for a person, so that is the price of the saving. unjudged:
    exceptions recorded without their tip. These bounds only refuse work, so they let no red past that was stopped then.
    The runner's picks are not here: the queue, the usage and the load it read are not on the ledger (shadow-report
    compares those live)."""
    from sampo import lanepilot, pilotsig, train
    out = {"runs": 0, "fix_rounds": 0, "usd": 0.0, "minutes": 0.0, "held": 0, "unjudged": 0}
    tasks, allowed = {}, lanepilot.fix_rounds() + 1
    for e in c.ledger_events(p, list(WHAT_IF_KINDS), since=since):
        kind, d = e.get("event"), e.get("data") if isinstance(e.get("data"), dict) else {}
        if not e.get("task"):
            continue
        st = tasks.setdefault(e["task"], {"meta": {}, "fixes": 0, "usd": 0.0, "skipped": False})
        if kind == "review_cost":
            st["usd"] += lanepilot._money(d.get("usd")) or 0.0
        elif kind in ("return_tip", "lane_new", "lane_start"):
            st.update(fixes=0, usd=0.0, skipped=False)
        elif kind == "accepted":
            out["held"] += st["skipped"]
            st.update(fixes=0, usd=0.0, skipped=False)
        elif kind == "pilot_fix":
            st["fixes"] += 1
            if st["fixes"] > allowed:
                out["fix_rounds"] += 1
                out["usd"] += lanepilot.fix_round_money(d) or 0.0
                st["skipped"] = True
        else:
            paid, st["usd"] = st["usd"], 0.0
            if kind == "pilot_done" and d.get("outcome") != "exception":
                continue
            tip = str(d.get("tip") or "")
            if not tip:
                out["unjudged"] += 1
            elif pilotsig.exception_tries(st["meta"], tip) >= train.EXCEPTION_TRIES:
                out["runs"] += 1
                out["usd"] += paid
                out["minutes"] += (lanepilot._money(d.get("seconds")) or 0.0) / 60
                st["skipped"] = True
            else:
                st["meta"].update(pilotsig.exception_stamp(st["meta"], tip, "", str(d.get("why") or d.get("sig") or ""),
                                                           e.get("ts") or "")[0])
    return dict(out, usd=round(out["usd"], 2), minutes=round(out["minutes"], 1))


WAIT_OUTCOMES = ("waiting", "wait")  # T-8617: the pilot's wait states (lanepilot.WAIT); 'wait' is the older name
CAUSE_KINDS = ("pilot_done", "pilot_sweep_state", "pilot_retry_spent", "resume_capped", "lane_stop", "lane_train_red")


def tally(p, since=""):
    """T-8617: the pilot's states counted apart from its exceptions. waits: each wait by its reason code (not-awaiting-merge,
    builder-running, ...); rounds_spent: changes needed after the fix rounds ran out; causes: those codes again, with the
    retries, resume caps, conflict and refusal stops, and train failures, each as its own cause."""
    waits, spent, causes = {}, 0, {}
    for e in c.ledger_events(p, CAUSE_KINDS, since=since):
        d, kind = e.get("data") or {}, e.get("event")
        if kind in ("pilot_done", "pilot_sweep_state") and d.get("outcome") in WAIT_OUTCOMES + ("rounds-spent",):
            code = str(d.get("code") or d.get("outcome"))
            if d.get("outcome") == "rounds-spent":
                spent += 1
            else:
                waits[code] = waits.get(code, 0) + 1
            key = code
        elif kind == "lane_stop" and d.get("kind") in ("conflict", "refused"):
            key = "lane_stop " + d["kind"]
        elif kind in ("pilot_retry_spent", "resume_capped", "lane_train_red"):
            key = kind
        else:
            continue
        causes[key] = causes.get(key, 0) + 1
    return {"waits": dict(sorted(waits.items(), key=lambda kv: -kv[1])), "rounds_spent": spent,
            "causes": dict(sorted(causes.items(), key=lambda kv: -kv[1]))}


def report(p, since=""):
    """The divergence report for a project's ledger since an ISO time: decisions replayed, divergences counted by class,
    and the first example of each class (its event and why). T-8617: the waits and spent rounds, apart (tally)."""
    events = list(replay(p, since))
    found = divergences(events)
    counts, first, reasons = {}, {}, {}
    for d in found:
        counts[d["class"]] = counts.get(d["class"], 0) + 1
        first.setdefault(d["class"], d)
        if d["class"] == "pilot_exception":  # the reasons of one class, digits folded so the same reason counts together
            key = re.sub(r"[0-9]+", "N", d["why"])[:70]
            reasons[key] = reasons.get(key, 0) + 1
    loops = [d for d in found if d["class"] == "changes_loop"]  # T-10889
    return {"decisions": len(events), "divergences": len(found), "classes": dict(sorted(counts.items())),
            "loop_asks": sum(d["asks"] for d in loops), "loop_same_tree": sum(d["same_tree"] for d in loops), "examples": first, "exception_reasons": dict(sorted(reasons.items(), key=lambda kv: -kv[1])[:10]),
            "what_if": what_if(p, since), **tally(p, since)}


# T-10623: the shadow runner's and pilot's rows (serve.shadow_tick), diffed against what really started.
SHADOW_EVENT_KIND = "shadow_start"  # serve.SHADOW_EVENT: the one string, repeated here so the replay never imports the runner
SHADOW_WINDOW_S = 900  # a real start this long after its shadow row (or sooner) is the same decision
SHADOW_BUILD_KINDS = ("run_lane", "run_session")  # a builder the runner really started
SHADOW_WHAT = {
    "pick": "the shadow's pick started a task the real runner did not (it started others in the window)",
    "model": "the shadow would run a task on another model than the real run did",
    "double_start": "the shadow would start a task a live agent holds (no local-model comparison)",
    "stall": "the shadow would have started a task and the real runner started nothing in the window",
    "sooner_land": "the shadow would have landed a reviewed lane that the real run landed later or not at all",
}


def _at(e):
    t = c.parse_ts(e.get("ts"))
    return t.timestamp() if t else None


def shadow_report(p, since="", window=SHADOW_WINDOW_S):
    """T-10623: the shadow_start rows joined to the real starts (run_lane, run_session, lane_merge) by task and time window,
    one divergence per row that disagrees: pick, model, double_start, stall, sooner_land. Returns {rows, divergences,
    classes: {class: n}, examples: {class: first}}. Reads the ledger only; the replay's own decision kinds are untouched."""
    shadows = list(c.ledger_events(p, [SHADOW_EVENT_KIND], since=since))
    if not shadows:
        return {"rows": 0, "divergences": 0, "classes": {}, "examples": {}}
    starts = sorted(((_at(e), e) for e in c.ledger_events(p, list(SHADOW_BUILD_KINDS) + ["lane_merge"], since=since)
                     if _at(e) is not None), key=lambda x: x[0])
    found = []

    def flag(klass, e, why):
        found.append({"class": klass, "task": e.get("task"), "ts": e.get("ts"), "why": why})

    for e in shadows:
        t, d, tid = _at(e), e.get("data") or {}, e.get("task")
        if t is None or not tid:
            continue
        if d.get("would_double_start"):
            flag("double_start", e, f"{tid} held by {', '.join(d.get('held_by') or []) or 'a live agent'}")
        if d.get("kind") == "build":
            real = [(at, x) for at, x in starts if x.get("event") in SHADOW_BUILD_KINDS and t <= at <= t + window]
            mine = [x for _, x in real if x.get("task") == tid]
            if not real:
                flag("stall", e, f"{tid}: no real start in {window} s")
            elif not mine:
                flag("pick", e, f"{tid}: the real runner started {', '.join(sorted({str(x.get('task')) for _, x in real}))}")
            else:
                said = [(x.get("data") or {}).get("model") for x in mine if (x.get("data") or {}).get("model")]
                if said and d.get("model") not in (None, "", "default") and d["model"] not in said:
                    flag("model", e, f"{tid}: shadow {d['model']}, real {said[0]}")
        elif d.get("kind") == "review" and d.get("land") == "land":
            merged = [at for at, x in starts if x.get("event") == "lane_merge" and x.get("task") == tid and at >= t]
            if not merged or merged[0] > t + window:
                flag("sooner_land", e, f"{tid}: " + (f"the real land came {int(merged[0] - t)} s later" if merged else "not landed"))
    counts, first = {}, {}
    for d in found:
        counts[d["class"]] = counts.get(d["class"], 0) + 1
        first.setdefault(d["class"], d)
    return {"rows": len(shadows), "divergences": len(found), "classes": dict(sorted(counts.items())), "examples": first}


def file_shadow_classes(p, rep):
    """T-10623: one task per divergence class in the report, filed once (eco.capture_once's key: a class already filed, open
    or closed, is not filed again). Returns the new task ids."""
    from sampo import eco
    made = []
    for klass, n in rep["classes"].items():
        ex = rep["examples"][klass]
        text = (f"Fix the shadow runner's {klass} divergence: {SHADOW_WHAT[klass]}. {n} so far; first: {ex['task']} at "
                f"{ex['ts']} ({ex['why']}). Found by sampo shadow-report (T-10623); run it again after the fix.")
        key = f"shadow-divergence:{klass} "
        b, new = eco.capture_once(p, text, "FIX", "discovered", key=key, trigger="shadow")
        if new:
            made.append(b.id)
    return made


def cmd_shadow_report(args):
    """sampo shadow-report [--since T] [--window S] [--file] [--json]: the shadow's divergences by class; --file files one task
    per class (once)."""
    import json
    from sampo import cli
    p = cli.resolve(args)
    rep = shadow_report(p, getattr(args, "since", "") or "", getattr(args, "window", None) or SHADOW_WINDOW_S)
    if getattr(args, "file", False):
        rep["filed"] = file_shadow_classes(p, rep)
    if getattr(args, "json", False):
        print(json.dumps(rep, indent=2, sort_keys=True))
        return 0
    print(f"{rep['rows']} shadow rows, {rep['divergences']} divergences")
    for klass, n in rep["classes"].items():
        ex = rep["examples"][klass]
        print(f"  {n:>6}  {klass}: {ex['task']} at {ex['ts']}: {ex['why']}")
    for tid in rep.get("filed") or []:
        print(f"  filed {tid}")
    return 0
