"""fm night (T-0236): budgeted background work while the user is away — the daily second read of the last session,
the landscape scan when due, the sentinel (T-0888), one research-debt question, the court of the user's steers, a bench tournament for one
kept fm evolve candidate — each an existing fm command, kept while the night's estimate fits --max-usd and today's
remaining budget. Refused when usage is high, when usage is unknown the limit halves, a sensitive project runs
nothing, and the night stops as soon as real spend passes the limit or usage climbs (T-0298 review). Never merges;
the morning's fm digest says what ran. --tick (T-2356) checks orders, the cached CI result, and CI or issues only where
the user said yes. Both the Stop hook sweep and the timer run a tick, but only the timer may detach a local moon fill.
T-2357: --stage writes the hourly unit into state and queues one plugin request; --install (the user's yes, through the
guard) installs it. T-5262: the night itself starts in the first prompt-free stretch of a day (idle.py, from tick)."""
import contextlib
import datetime
import fcntl
import glob
import json
import math
import os
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

from sampo import budget
from sampo import core as c
from sampo import draft
from sampo import serve

STALE_H = 12  # a statusline snapshot older than this says nothing about tonight's usage
JOB_TIMEOUT = 3 * 3600  # seconds one night job may take
KALEVALA_MAX_S = 4 * 3600  # T-3265: the wall-clock cap on one night's Kalevala rounds (env KALEVALA_MAX_S overrides)
NIGHT_LAND_WAIT_S = 30 * 60  # T-4278: longest a heavy job waits for a running land before it is skipped
LAND_POLL_S = 30  # T-4278: how often the wait looks at the land's lock
MODEL_LIMIT_VAR = "CLAUDE_CODE_RETRY_WATCHDOG_MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS"  # T-10933: CC 2.1.336's unattended-retry cap
MODEL_LIMIT_WAIT_MS = "1800000"  # T-10933: 30 min, the most a night subagent waits on a model usage limit before it returns, so
# a wave's slots free up and fm run retries it after the reset instead of holding them for hours. The name and units are
# unverified against Claude Code's source; a Claude Code below 2.1.336 ignores the variable. An exported value wins.
HEAVY = ("evolve", "bench", "exam", "sentinel", "card", "heartbeat", "clean-export")  # T-4278: a replayed session, exam arms, a bisect's or a trunk heartbeat's test suites: by a
# job's first word; such a job never starts while a land runs
_LEASE = None  # T-0921: the open lock file of a running night
NAMES = ("scout", "dream", "spar", "cold files", "guard cases", "steer checks", "compost", "consolidate", "sentinel", "trunk heartbeat", "clean export", "brainstorm ground", "moons grow", "moons funnel", "moons held", "moons ground", "cards grow", "card author", "art review", "model bench", "card bench", "card fuzz", "card verify", "works grow", "long exam","next request", "smoke", "pre-plan", "model lesion", "second session", "landscape", "research debt", "court", "evolve candidate", "no-lead drill", "loop steps", "queue", "draft", "kalevala rounds", "fits", "headroom", "census")


GENERATORS = ("moons grow", "moons funnel", "moons held", "moons ground", "cards grow", "card author", "card fuzz", "works grow", "headroom", "census")  # T-3296: the bulk CPU users; they take the project lock only briefly per row; T-3328: headroom's git log and local-model calls, at idle too; T-5239: census parses every module (~10 s of CPU)


LOCAL_JOBS = ("works grow",)  # T-3112: a verb that pays by default; the night runs it under SAMPO_LOCAL_ONLY=1, which refuses every paid call


def priority(name):
    """T-3296: a preexec_fn for one job's child. Generators run at nice 19. Not SCHED_IDLE: they do take the project lock
    (moonscale.add per row), and an idle-class holder gets ~0.3% of a saturated CPU, stretching a millisecond hold into
    seconds for every waiter. Every other job gets nice 10 at most (never lowering a parent already niced further)."""
    def apply():
        try:
            if name in GENERATORS:
                os.nice(19)
            else:
                os.nice(max(0, 10 - os.nice(0)))
        except (AttributeError, OSError):
            pass
    return apply


def _pause(s):
    """T-4278: the wait's sleep, a function of its own so the tests patch it."""
    time.sleep(s)


def _hold_reason(p):
    try:
        c.refuse_if_paused(p)
    except c.PolicyError as exc:
        return str(exc)
    return ""


def _landing(p):
    """T-14932: train.landing makes a folder and opens a lock file; an OSError there reads as no land, logged once."""
    from sampo import train
    try:
        return train.landing(p)
    except OSError as exc:
        print(f"night: no land check ({exc}); treating it as no land", file=sys.stderr)
        return False


def _wait_for_land(p, name):
    """T-4278: a heavy night job waits while a sampo lane land holds its lock: the replay and the gate crawl each other
    on the shared CPUs (measured 2026-11-11: 27 of 40 runnable processes were the replay, load 53 to 84 on 16 CPUs).
    Waiting before the start costs nothing; a job already running is never cut. True when the job may start; False
    once the land has held its lock past NIGHT_LAND_WAIT_S, and the job is skipped (a skip, not a failure)."""
    waited, started = 0, False
    while _landing(p):
        if c.launch_paused(p):
            return False
        if not started:
            started = True
            print(f"night: waiting for a sampo lane land to finish before {name} (they would share the CPUs)", file=sys.stderr)
        if waited >= NIGHT_LAND_WAIT_S:
            print(f"night: skipped {name}: the land ran {waited} s past the wait limit", file=sys.stderr)
            return False
        _pause(LAND_POLL_S)
        waited += LAND_POLL_S
    if started and not c.launch_paused(p):
        print(f"night: the land ended after {waited} s; {name} starts", file=sys.stderr)
    return True


def current_model(p):
    """The model of the newest finished task here (task_done events carry it), or None."""
    return next(((e.get("data") or {}).get("model") for e in reversed(c.ledger_tail(p, 5000, kinds=("task_done",)))
                 if e.get("event") == "task_done" and (e.get("data") or {}).get("model")), None)


def next_lesion(p):
    """T-0734: the first rule or skill file not yet ablated (fm evolve --drop) on the current model, when this project
    has bench cases to gate it; None otherwise."""
    from sampo import bench
    model = current_model(p)
    if not model or not bench._load_cases(p):
        return None
    done = {(e.get("data") or {}).get("target") for e in c.ledger_tail(p, 20000, kinds=("evolve",)) if e.get("event") == "evolve"
            and (e.get("data") or {}).get("model") == model}
    root = os.path.dirname(c.PLUGIN_ROOT)
    rules = os.path.relpath(c.rules_path(), root)
    if os.path.join(os.path.dirname(rules), c.RULES_OLD) in done:  # T-5048: an ablation logged under the old name counts
        done.add(rules)
    files = [rules] + sorted(
        os.path.relpath(x, root) for x in glob.glob(os.path.join(c.PLUGIN_ROOT, "skills", "*", "SKILL.md")))
    return next((f for f in files if f not in done), None)


def _art_jobs(p, meta):
    # Night starts each child with NO_BACKGROUND to stop it spawning further work.
    # Check the operator's original setting here, before that child environment exists.
    if meta.get("night_art") is True and not os.environ.get("FOREMAN_NO_BACKGROUND"):
        from sampo import artfill
        if artfill.night_enabled(p):
            return [("art review", ["card", "art-grow"], 0.0)]
    return []


def jobs(p, warn=None):
    """[(name, fm argv, USD estimate)] of what tonight could do, cheapest and most useful first. warn: a list that
    gets one line for each job left out for a reason the user should see (T-3265)."""
    from sampo import bench
    from sampo import outside
    meta, out = c.read_meta(p), [("scout", ["scout", "--slow"], 0.0)]  # T-0950: free to look: work nobody asked for
    out.append(("dream", ["dream"], 0.0))  # T-0665: free: the day's failures as tripwire candidates
    out.append(("failure classes", ["friction", "--failures"], 0.0))  # T-6109: free: the logs' failures filed as classes
    out.append(("cards canary", ["card", "canary"], 0.0))  # T-5678: free: every card's tests once; two failing nights quarantine one
    from sampo import carddiff
    if not meta.get("sensitive") and carddiff.default_writer() and carddiff.waiting(1):  # T-4926: free: a local second writer
        out.append(("card verify", ["card", "verify"], 0.0))
    out.append(("repeats", ["repeats", "--all-projects", "--file"], 0.0))  # T-6388: free: every project's failures and routines
    out.append(("chores", ["repeats", "--chores"], 0.0))  # T-8663: free: a chore of 3+ sampo verbs becomes a sampo do draft
    out.append(("loop steps", ["automations", "propose", "--capture"], 0.0))  # T-5476: free: a step typed after the same event again and again is filed once
    out.append(("outside scripts", ["repeats", "--scripts"], 0.0))  # T-3935: free: a script kept re-run outside the repo is filed as a FEATURE
    from sampo import ideas
    if ideas.ground_due(p):  # T-6004: free: a finished brainstorm nobody grounded, matched against the tasks and the verbs (in-process)
        out.append(("brainstorm ground", ["brainstorm-ground"], 0.0))
    from sampo import scout
    out.extend(_art_jobs(p, meta))
    if scout._is_home(p):  # T-5239: the census scans Sampo's own modules, so only Sampo's project runs it
        # T-5657: one fixture file per card, rotating daily. Ordinary checks only, no models; a crash files a FIX.
        seed = 3 * (int(time.time()) // 86400)
        out.append(("card fuzz", ["card", "fuzz", "--seed", str(seed), "--runs", "3", "--budget", "60", "--capture"], 0.0))
        out.append(("census", ["outcomes", "--census", "--capture"], 0.0))  # free: the unwired list, census.json, its captures
    out.append(("spar", ["spar", "--capture", "--budget", "120"], 0.0))  # T-3281: free: hook fuzz, idle priority, crashes filed as FIX
    out.append(("cold files", ["map", "--cold", "--capture"], 0.0))  # T-0660: free: hot files nobody has read
    from sampo import secscan
    if secscan.nightly_due(p):  # T-10525: free: the installed security engines over a tree the user said yes to, into the ledger
        out.append(("security scan", ["scan", "--full"], 0.0))
    from sampo import replay
    if os.path.realpath(p.root) == os.path.realpath(replay.repo_root()) and replay.load_cases()[0]:
        out.append(("guard cases", ["replay", "--cases", "--capture"], 0.0))  # T-1162: free: only Foreman's own repo; a drift is one FIX
    if c.steer_rules(p):  # T-2350: free: the user's rules' checks; a failing one is a FIX and a name in the report
        out.append(("steer checks", ["genesis", "steer"], 0.0))
    out.append(("oversee steer", ["oversee", "--steer"], 0.0))  # T-3836: free: a live session with signals gets its check, once a day
    out.append(("compost", ["tidy", "--apply", "--lanes-only"], 0.0))  # T-1071: free: worktrees and branches of closed tasks
    out.append(("queue sweep", ["tidy", "--apply", "--queue"], 0.0))  # T-6921: free: small M plans to S, related queued tasks batched
    out.append(("consolidate", ["recall", "--lessons", "--consolidate", "--capture", "--from-night"], 0.0))  # T-1071: free: a merge proposal, retires nothing
    if any(e.get("event") == "task_done" for e in c.ledger_tail(p, 5000, kinds=("task_done",))):  # T-0888: free: closed tasks' checks on HEAD
        out.append(("sentinel", ["sentinel", "--bisect"], 0.0))
    out.append(("trunk heartbeat", ["heartbeat"], 0.0))  # T-10454: free in USD: the suite on trunk HEAD when no merge is pending, once per window (run in-process by cmd_night)
    if meta.get("clean_export_enabled", True) is True:  # T-10416: on by default; clean_export_due says whether this is Sampo
        from sampo import release
        if release.clean_export_due(p, meta):
            out.append(("clean export", ["clean-export"], 0.0))
    from sampo import moonscale, rune
    # T-15593: the moons are Genesis's (`sampo moons` is its moonshot verb), so none is queued while it is switched off
    ready = () if rune.retired_off() else moonscale.night_ready(p)  # T-2916: free: a local model answers; grow under the target, funnel while rows wait
    if "grow" in ready:
        # Leave room within the job timeout for the last in-flight call and final grounding.
        hours = .9 * JOB_TIMEOUT / 3600
        out.append(("moons grow", ["moons", "grow", "--keep", str(moonscale.TARGET), "--hours", str(hours),
                                   "--local-only"], 0.0))
        out.append(("moons held", ["moons", "held", "--sample", "10", "--local-only"], 0.0))
    if "funnel" in ready:
        out.append(("moons funnel", ["moons", "funnel", "--max-calls", "400", "--local-only"], 0.0))
    if not meta.get("sensitive") and not rune.retired_off() and ("grow" in ready or moonscale.survivors(p)):
        out.append(("moons ground", ["moons", "ground"], 0.0))
    from sampo import smallcards
    if not meta.get("sensitive") and moonscale._local(False) and smallcards.kept_count() < smallcards.KEEP:  # T-3105: free: cards
        out.append(("cards grow", ["playbooks", "small", "grow", "--grid", "all", "--keep", str(smallcards.KEEP),
                                   "--local-only", "--max-calls", "250"], 0.0))  # kept across the grids, a local writer only, up to 30,000; T-14931: 250 calls a night, as moons passes
    drawer = moonscale._local(False) if scout._is_home(p) and not meta.get("sensitive") else None
    if drawer:  # T-3112: free: the gallery's pictures, drawn by a local model; Sampo's own project only, whose site shows them
        from sampo import worksgrow
        if worksgrow.wants(p, str(drawer["name"])):
            out.append(("works grow", ["works", "grow", "--target", str(worksgrow.KEEP), "--batch", "2",
                                       "--max-calls", str(worksgrow.LOCAL_CALLS)], 0.0))
    from sampo import cardauthor
    if not meta.get("sensitive") and moonscale._local(False, "code") and cardauthor.pending():  # T-5651: the miners' open requests
        out.append(("card author", ["card", "grow", "--writer", "local", "--drain", "--batch", "10", "--max-calls", "40"],
                    0.0))  # a local writer only (nothing paid); --drain works the batches until a budget or no request is left
    from sampo import louhi, models
    if not meta.get("sensitive") and moonscale._local(False) and louhi.bench_due(p):  # T-3093: free: once a Rune generation
        out.append(("model bench", ["exam", "models", "run", "--night"], 0.0))  # T-3487: its own exam lock; T-2886: it takes the grow's lock too, so a busy grow skips it
    loc = None if meta.get("sensitive") else moonscale._local(False)  # T-5623: free: the newest saved exam run, cards off and on, on the local model
    runs = louhi.runs(p) if loc and loc.get("name") else []
    if runs:  # a rerun resumes the arms the bench already holds, so a finished run costs nothing more
        out.append(("card bench", ["card", "bench", runs[-1], "--model", str(loc["name"])], 0.0))
    gap_run = None if meta.get("sensitive") or budget.degrade(p) or not models.claude_on(p) else louhi.gap_pending(p)  # T-5584
    if gap_run:  # T-3930: Haiku on the held-out split a local profile answered, at most weekly (reused inside 7 days)
        out.append(("frontier gap", ["exam", "gap", gap_run, "--ref"], budget.estimate("exam-arm", 3, 0.5)))
    from sampo import long
    long_run = None if meta.get("sensitive") or budget.degrade(p) or not models.claude_on(p) or not long.due(p) \
        else long.newest_run(p)  # T-5584: a closed Claude gate books no session arm
    for arm in (a for a in long.SESSIONS if long_run and long.due(p, a)):  # T-5038: each arm with no line this week (a skipped one retries)
        out.append((f"long exam {arm}", ["exam", "long", "cycle", long_run, "--agent", arm, "--final"],
                    budget.estimate("exam-arm", 3, 0.5)))  # a session arm answers 3 goals by default
    if not meta.get("sensitive") and moonscale._local(False, "structured"):  # T-2912: free: the local model's next-request guess
        out.append(("next request", ["outcomes", "--predictions", "--ask-local"], 0.0))
    if not meta.get("sensitive") and moonscale._local(False, "text"):
        out.append(("headroom", ["headroom", "--capture"], 0.0))  # T-3328: free: sets the work outgrew, asked locally
    smoke = meta.get("smoke") or {}
    if any(k != "off" for k in smoke) and "off" not in smoke:  # T-0743: a target is set; the crawl runs locally
        out.append(("smoke", ["smoke"], 0.0))
    if meta.get("second_session") != c.now()[:10]:
        out.append(("second session", ["second", "session", "--if-due"], budget.estimate("second-session", 1, 0.05)))
    age = c.age_days(meta.get("landscape_at"))
    from sampo import scout
    week = age is None or age >= outside.LANDSCAPE_DAYS
    if scout._is_home(p) and (week or meta.get("cc_unread")):  # T-3362: Sampo's own project, once a week; T-3339:
        out.append(("landscape", ["landscape", "--if-due", "--capture"],  # an unread changelog retries the next night, free
                    budget.estimate("research", 2, 0.2) if week else 0.0))  # two tracks
    lesion = None if budget.degrade(p) or not models.claude_on(p) else next_lesion(p)  # T-5584: runs bench.run_arm
    if lesion:  # T-0734: a model nobody has ablated Foreman's rules and skills on yet
        out.append((f"model lesion {lesion}", ["evolve", "--target", lesion, "--drop"], budget.estimate("bench", 3, 0.5)))
    big = None if budget.degrade(p) else next(  # T-0730: optional, so it waits while usage runs ahead of pace
        (b for b in c.work_queue(c.load_briefs(p)) if c.at_least(b.tier, "L") and not b.section("Plan review").strip()), None)
    if big:  # a queued L task's plan read by another model while nobody is waiting on it
        out.append((f"pre-plan {big.id}", ["second", "plan", big.id], budget.estimate("second-plan", 1, 0.05)))
    events = c.ledger_tail(p, 5000)
    asked = {e.get("task") for e in events if e.get("event") == "research"}
    debt = next((b for b in c.rank_inbox(c.load_briefs(p)) if b.type == "RESEARCH" and b.id not in asked
                 and b.meta.get("source") != "cold"), None)  # local files are read here, never sent to web research
    if debt:  # the oldest research question nobody has asked yet: one a night
        out.append(("research debt", ["research", "ask", c.fit(debt.title, 300), "--task", debt.id],
                    budget.estimate("research", 4, 0.2)))
    if models.claude_on(p) and bench.court_cases(p, 3)[0]:  # T-5584: a court case is a Claude replay
        est = budget.estimate("bench", 3, 0.5)
        out.append(("court", ["bench", "court", "--max", "3", "--budget", f"{max(0.1, est / 3):.2f}"], est))
    benched = {str((e.get("data") or {}).get("old", "")) for e in events if e.get("event") == "bench_versions"}
    cand = next((d.get("branch") for e in reversed(events) if e.get("event") == "evolve"
                 for d in [e.get("data") or {}] if d.get("kept") and d.get("branch")
                 and not any(str(d["branch"]) in b for b in benched)), None)
    if cand:  # a kept candidate nobody has raced yet against this Foreman
        est = budget.estimate("bench", 4, 0.5)
        out.append((f"evolve candidate {cand}", ["bench", "versions", cand, "--max", "2", "--budget",
                                                 f"{max(0.1, est / 4):.2f}"], est))
    briefs = c.load_briefs(p)
    by_id = {b.id: b for b in briefs}
    from sampo import drill  # T-5771: one real queued S task, run with the lead's tool calls forbidden
    drilled = drill.ready_s(p)
    if drilled:  # pinned to this task, which the queue job below then leaves alone
        out.append(("no-lead drill", ["drill", "no-lead", "--task", drilled.id], budget.estimate("run", 1, 0.5)))
    if any(b.tier in ("S", "M") and not c.open_deps(b, by_id)  # T-8848
           for b in c.work_queue(briefs)):  # T-1046: an unblocked small task is waiting: fm run works it
        out.append(("queue", ["run", "--fit", "--max", "2", "--wait", "0"] + (["--skip", drilled.id] if drilled else []),
                    budget.estimate("run", 2, 0.5)))
    from sampo import fits  # T-3499: free: the read-only verbs whose situation holds, and the plain reports
    out += [(f"fits {v}", [v], 0.0) for v in fits.due(p, briefs, time.time())]
    top = draft._top(p)
    if top and not os.path.exists(os.path.join(p.dir, "draft.json")):  # T-1062: a small task drafted for review, never merged
        out.append((f"draft {top.id}", ["draft"], budget.estimate("run", 1, 0.3)))
    from sampo import kalevala
    try:
        towers = kalevala.load(p)["towers"]
    except (ValueError, TypeError, KeyError, OSError) as e:  # T-3265: a damaged manifest skips Kalevala; the rest still run
        towers = None
        if warn is not None:
            warn.append(f"kalevala skipped: {type(e).__name__}: {e}")
    from sampo import rune
    if towers and not rune.retired_off():  # T-3082: Kalevala's rounds run last, until the night's limit or a halt stops them; T-15275: none now
        out.append(("kalevala rounds", ["kalevala", "step"], 0.0))  # est 0: the night's own stop checks the limit each round
    return out


def _usage(p=None):
    """(why usage is high, or None; whether it is known): a snapshot older than STALE_H hours is not knowledge."""
    snaps = budget.session_snapshots()  # T-7313: a side file (<sid>.readseen-*.json) is never a fresh snapshot
    fresh = any(time.time() - os.path.getmtime(s) < STALE_H * 3600 for s in snaps)
    return budget.usage_high(p), fresh


# T-5262: simulation defaults only. This does not change the user's staged timers.
IDLE_MIN, IDLE_LOAD = 15, .75
NIGHT_EVERY_H, NIGHT_LATE_H = 24, 24


def evaluate_idle(samples, *, idle_min=IDLE_MIN, load_limit=IDLE_LOAD, every_h=NIGHT_EVERY_H, late_h=NIGHT_LATE_H):
    """Replay chronological snapshots for one project. Yields simulated opportunities and reasons.
    All times are injected seconds since epoch. A null last_prompt or last_start means a known
    absence. A missing field is unknown. last_start includes runs from other triggers. Nothing
    here launches work, reads the system clock or changes the installation or night ledger."""
    def number(x):
        return type(x) in (int, float) and 0 <= x < 10**12

    if not all(number(x) and x > 0 for x in (idle_min, load_limit, every_h, late_h)):
        raise ValueError("supply positive interval, load and catch-up limits")
    due = previous = None
    boot = prompt = 0
    for row in samples:
        now = row.get("at") if isinstance(row, dict) else None
        if not number(now) or (previous is not None and now < previous):
            raise ValueError("provide chronological snapshots with valid timestamps")
        previous = now
        start, last, up, load = (row.get(k) for k in ("last_start", "last_prompt", "boot", "load_per_core"))
        if number(start) and start <= now:
            due = max(due or 0, start + every_h * 3600)
        if number(last) and last <= now:
            prompt = max(prompt, last)
        if number(up) and up <= now:
            boot = max(boot, up)
        if row.get("typing") is True:
            prompt = now
        if not number(up) or up > now or not number(load) or any(
                key not in row or (row[key] is not None and (not number(row[key]) or row[key] > now))
                for key in ("last_prompt", "last_start")):
            yield dict(at=now, eligible=False, reason="unknown timing or load")
            continue
        if due is None:
            due = now
        hold = next((key for key, required in (("authorized", True), ("paused", False), ("sensitive", False),
                                              ("budget_ok", True), ("running", False), ("landing", False),
                                              ("typing", False)) if row.get(key) is not required), None)
        if hold:
            reason = hold
        elif now < due:
            reason = "interval"
        elif now - max(boot, prompt) < idle_min * 60:
            reason = "recent prompt or boot"
        elif load >= load_limit and now - due < late_h * 3600:
            reason = "load"
        else:
            due = now + every_h * 3600
            yield dict(at=now, eligible=True, reason="catch-up" if load >= load_limit else "idle")
            continue
        yield dict(at=now, eligible=False, reason=reason)


def units(p, max_usd=2.0):
    """T-0955, T-2357, T-5265: {file: text}: the hourly fm night --tick systemd user unit (Persistent=, so a machine asleep
    at the hour runs it on waking), and crontab.txt, the same line for a machine without systemd. No nightly clock: the
    night starts in the first prompt-free stretch of a day (idle.maybe_night, called from tick)."""
    return _units(p, max_usd, ("tick",))


def _legacy_clock(p, max_usd=2.0):
    """T-5265: the 02:30 nightly pair an older install wrote, as {file: text}: preview_idle_plan compares installs with it."""
    return {n: t for n, t in _units(p, max_usd, ("night",)).items() if n.endswith((".service", ".timer"))}


def _units(p, max_usd, kinds):
    fm = f"{shlex.quote(sys.executable)} {shlex.quote(os.path.join(c.PLUGIN_ROOT, 'bin', 'fm'))}"
    # systemd and cron start with a bare environment: this state dir, and the tools on your PATH (claude, git)
    path = serve.unit_path(p.root)  # T-9443: the one PATH filter the units share (serve.unit_path)
    cron_path = ":".join(d for d in path.split(":") if not re.search(r"[\"%\s]", d))  # a crontab reads % as a newline
    home, out, cron = c.foreman_home(), {}, []
    if re.search(r"[\x00-\x1f\x7f]", p.root + home + fm):  # a newline would add a line to the unit
        raise c.PolicyError("the project or Sampo home path holds a control character: no timer unit is written for it")
    sd = lambda s: s.replace("%", "%%")  # noqa: E731 - systemd expands %-specifiers in these fields
    for kind, every, when, args, minute in (("night", "nightly", "*-*-* 02:30", f"night --max-usd {max_usd:g}", "30 2"),
                                            ("tick", "hourly", "hourly", "night --tick", "0 *")):
        if kind not in kinds:
            continue
        name = f"foreman-{kind}-{p.slug}"
        out[name + ".service"] = "\n".join([
            "[Unit]", f"Description=Sampo {kind} ({p.slug})", "", "[Service]", "Type=oneshot",
            f"WorkingDirectory={sd(p.root)}", f'Environment="FOREMAN_HOME={sd(home)}"', f'Environment="PATH={serve._path_env(p.root)}"',
            f"ExecStart={sd(fm)} {args}", ""])
        out[name + ".timer"] = "\n".join([
            "[Unit]", f"Description=Sampo {kind} ({p.slug}), {every}", "", "[Timer]", f"OnCalendar={when}",
            "Persistent=true", "", "[Install]", "WantedBy=timers.target", ""])
        cron.append(f"{minute} * * * cd {shlex.quote(p.root)} && FOREMAN_HOME={shlex.quote(home)} "
                    f"PATH={shlex.quote(cron_path)} {fm} {args}")
    out["crontab.txt"] = "\n".join(cron) + "\n"
    return out


def preview_idle_plan(p, installed, max_usd=2.0):
    """T-5265. Compare an injected filename-to-text snapshot with the proposed hourly schedule.
    This offline comparison is independent of staging and never treats a matching name alone
    as evidence of ownership. An exact match describes the old clock, not permission to remove it.
    """
    current = units(p, max_usd)
    old = _legacy_clock(p, max_usd)
    tick = f"foreman-tick-{p.slug}"
    nightly = f"foreman-night-{p.slug}"
    pair = (nightly + ".timer", nightly + ".service")
    seen = [name for name in pair if name in installed]
    if not seen:
        legacy = "absent"
    elif all(installed.get(name) == old[name] for name in pair):
        legacy = "matching nightly clock"
    else:
        legacy = "manual review"
    hourly = [line for line in current["crontab.txt"].splitlines()
              if line.startswith("0 * * * * ") and line.endswith(" night --tick")]
    if len(hourly) != 1:
        raise ValueError("cannot identify a unique hourly tick")
    files = {name: current[name] for name in (tick + ".service", tick + ".timer")}
    files["crontab.txt"] = hourly[0] + "\n"
    return {"preview": files, "legacy": legacy, "seen": seen,
            "notes": [f"Simulate one opportunity every {NIGHT_EVERY_H} h after {IDLE_MIN} idle minutes.",
                      f"Catch-up after {NIGHT_LATE_H} h overdue relaxes the load limit only.",
                      "The installed schedule and existing authorizations remain unchanged."]}


def _staged(p):
    return os.path.join(p.dir, "night", "staged")


def write_staged(p, issues=(), ci=False, max_usd=2.0):
    """T-2357: the units and plan.json in state only (nothing outside it); returns (plan, the lines the ask names)."""
    import hashlib
    import shutil
    files = units(p, max_usd)
    plan = {"units": sorted(n for n in files if n.endswith((".service", ".timer"))), "max_usd": max_usd,
            "watch": {"ci": bool(ci), "issues": sorted(set(issues))}}
    plan["hash"] = hashlib.sha256(json.dumps([files, plan], sort_keys=True).encode()).hexdigest()[:8]
    d = _staged(p)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for name, text in dict(files, **{"plan.json": json.dumps(plan, indent=1) + "\n"}).items():
        c.write_atomic(os.path.join(d, name), text)
    lines = [f"fm night when idle, daily (at most ${max_usd:.2f}, catch-up)", "hourly fm night --tick (no paid tokens)"] \
        + [f"issue watch {r}" for r in plan["watch"]["issues"]] \
        + (["CI check with no session open"] if ci else []) + ["undo: fm night --uninstall"]
    return plan, lines


def _plan(p):
    try:
        with open(os.path.join(_staged(p), "plan.json"), encoding="utf-8") as f:
            plan = json.load(f)
        return plan if isinstance(plan, dict) and isinstance(plan.get("units"), list) else None
    except (OSError, ValueError):
        return None


def _legacy(p):
    """T-5265: the installed 02:30 nightly units of this project (what an older install wrote), by file name."""
    return [n for n in (f"foreman-night-{p.slug}.timer", f"foreman-night-{p.slug}.service")
            if os.path.exists(os.path.join(serve.unit_dir(), n))]


def install(p):
    """T-2357: the staged units (staged now when none are) go to the systemd user folder and their timers start; the
    watch lines that were staged, and only those, are turned on. The guard lets an agent run this only after the user's
    yes to the queued plugin request; a user typing it has said yes."""
    import shutil
    plan = _plan(p) or write_staged(p)[0]
    if not shutil.which("systemctl"):
        # T-2357 review: record the install before the crontab step, so the hourly tick line the user installs can start a
        # night (idle._installed reads this form). Without the record every tick finds the night not installed, silently.
        with c.lock(p.dir):
            meta = c.read_meta(p)
            meta["night_units"] = {"units": [], "cron": True, "home": c.foreman_home(), "at": c.now()}
            c.write_meta(p, meta)
        raise c.PolicyError(f"no systemd --user here: the staged crontab lines are in "
                            f"{os.path.join(_staged(p), 'crontab.txt')} (crontab -e)")
    udir = serve.unit_dir()
    os.makedirs(udir, exist_ok=True)
    names = [n for n in plan["units"] if re.fullmatch(rf"foreman-tick-{re.escape(p.slug)}\.(service|timer)", n)]
    for n in _legacy(p):  # T-5265: an old install's 02:30 clock goes; the night starts in the idle stretch now
        if n.endswith(".timer"):
            serve._systemctl("disable", "--now", n, check=False)
        os.remove(os.path.join(udir, n))
    for n in names:
        shutil.copyfile(os.path.join(_staged(p), n), os.path.join(udir, n))
    serve._systemctl("daemon-reload")
    for n in names:
        if n.endswith(".timer"):
            serve._systemctl("enable", "--now", n)
    first, tick = "", f"foreman-tick-{p.slug}.service"
    if tick in names:  # T-2542: the yes is followed by one run in the timer's own environment, seen to work
        r = serve._systemctl("start", tick, check=False)
        try:
            res = {} if r.returncode else _show(tick, "Result", "ExecMainStatus")
        except (OSError, subprocess.SubprocessError):
            res = {}
        first = ("first tick ran: success" if res.get("Result") == "success" else
                 f"first tick failed: {c.plain((r.stderr or '').strip())[:160]} → journalctl --user -u {tick}"
                 if r.returncode else
                 f"first tick failed ({c.plain(res['Result'])[:40]}, exit {c.plain(res.get('ExecMainStatus') or '?')[:10]})"
                 f" → journalctl --user -u {tick}" if res.get("Result") else
                 "first tick started; systemd recorded no result")
    w = plan.get("watch") if isinstance(plan.get("watch"), dict) else {}
    watch = {"ci": w.get("ci") is True, "issues": [r for r in w.get("issues") or [] if isinstance(r, str) and _REPO.fullmatch(r)]}
    with c.lock(p.dir):
        meta = c.read_meta(p)
        meta["watch"] = watch
        meta["night_units"] = {"units": names, "home": c.foreman_home(), "at": c.now()}
        c.write_meta(p, meta)
    c.log_event(p, "night_installed", data={"units": names, "watch": watch, "first": first})
    shutil.rmtree(_staged(p), ignore_errors=True)
    return names, watch, first


def uninstall(p):
    """T-2357: the timers stopped and their units removed, the watch lines off."""
    meta = c.read_meta(p)
    names = (meta.get("night_units") or {}).get("units") or list(units(p))[:4]
    names = list(dict.fromkeys([*names, *(f"foreman-night-{p.slug}.{x}" for x in ("timer", "service"))]))  # T-5265: the old clock too
    names = [n for n in names if re.fullmatch(rf"foreman-(night|tick)-{re.escape(p.slug)}\.(service|timer)", str(n))]
    udir = _unit_dir_or_none()  # T-9443: with no absolute HOME there is no unit file to remove, and the record still clears
    for n in names:
        if n.endswith(".timer"):
            try:
                serve._systemctl("disable", "--now", n, check=False)
            except c.PolicyError:  # no systemd here: the files still go
                pass
        try:
            if udir:
                os.remove(os.path.join(udir, n))
        except FileNotFoundError:
            pass
    try:
        if udir:
            serve._systemctl("daemon-reload", check=False)
    except c.PolicyError:
        pass
    with c.lock(p.dir):
        meta = c.read_meta(p)
        meta.pop("night_units", None)
        meta.pop("watch", None)
        c.write_meta(p, meta)
    c.log_event(p, "night_uninstalled", data={"units": names})
    return names


ISSUES_EVERY = 1800  # a repo's issues are polled at most this often (the Stop sweep ticks every 10 min)
ISSUES_LIMIT = 10  # new issues captured per poll (a first poll of a busy tracker is not 30 tasks)
_REPO = re.compile(r"[\w.-]+/[\w.-]+")


def _watch(meta):
    """(CI fetch approved, [repos whose issue watch is approved]): meta 'watch' {"ci": true, "issues": ["o/r"]}, which
    only T-2357's one-yes install writes after the user's yes. Anything else reads as no."""
    w = meta.get("watch") if isinstance(meta.get("watch"), dict) else {}
    issues = w.get("issues")
    return w.get("ci") is True, [r for r in issues if isinstance(r, str) and _REPO.fullmatch(r)] if isinstance(issues, list) else []


BLIND = "tick-blind.json"  # T-2607: what the newest tick could not watch, and when that list last changed


def _blind(meta, repo, ci_ok, repos):
    """T-2607: [[kind, why]] the tick could not watch this pass, so a quiet night means quiet."""
    if meta.get("sensitive"):
        return [[k, "the project is marked sensitive: no remote reads"] for k in ("CI", "issues")]
    if not repo:
        return []  # no GitHub repo: nothing to watch
    if os.environ.get("FOREMAN_NO_NET"):
        return [[k, "FOREMAN_NO_NET is set: no remote reads"] for k in ("CI", "issues")]
    out = [] if ci_ok else [["CI", "no watch yes for CI, the cached result only (fm night --stage --watch-ci, then your yes)"]]
    return out + ([] if repo in repos else
                  [["issues", f"no watch yes for {repo}'s issues (fm night --stage --watch-issues {repo}, then your yes)"]])


def blind_state(p):
    """{blind, changed} the newest tick left, or {}."""
    try:
        with open(os.path.join(p.dir, BLIND), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


CAP = 20  # issues the tick captures per repo per day: a flood of issues is not a flood of tasks


def fetches(p, days=7):
    """[(date, kind, repo, requests)] the tick sent off the machine in the last days, from its night_tick ledger
    events: routine approved polls are listed here (fm decide --review prints them), not as pending [outward] rows."""
    cut = (c.datetime.date.today() - c.datetime.timedelta(days=days)).isoformat()
    n = {}
    for e in c.ledger_tail(p, 5000, kinds=("night_tick",)):
        if e.get("event") == "night_tick" and str(e.get("ts"))[:10] >= cut:
            for f in (e.get("data") or {}).get("fetched") or []:
                k = (str(e["ts"])[:10], str(f.get("kind")), str(f.get("repo")))
                n[k] = n.get(k, 0) + 1
    return [k + (v,) for k, v in sorted(n.items())]


def _row(p, text, why):
    """One [outward] decision (fm todo holds it for the user's look), for something new: the first request for a repo,
    a failure, the cap. Once a day for the same words."""
    from sampo import cli
    if not any(d == c.now()[:10] and t == text for d, _, t in c._decision_rows(p)):
        cli._write_decision(p, text, why, "", "outward")


def _num(v):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0


EVERY = {"tick": 3600, "night": 86400}  # T-2542: each installed timer's interval, in seconds


def _show(unit, *props):
    """systemd's own record of a user unit, {prop: value}; OSError when systemctl can't run."""
    r = subprocess.run(["systemctl", "--user", "--timestamp=unix", "show", unit, *(f"--property={x}" for x in props)],
                       capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise OSError(r.stderr.strip()[:200] or f"systemctl exited {r.returncode}")
    return dict(x.split("=", 1) for x in r.stdout.splitlines() if "=" in x)


def _unit_dir_or_none():
    """T-9443: the systemd user unit folder, or None when HOME and XDG_CONFIG_HOME give no absolute one (no unit is here)."""
    from sampo import serve
    try:
        return serve.unit_dir()
    except c.PolicyError:
        return None


def liveness(now=None, show=None):
    """T-2542: [(unit, why)] for each installed foreman-night/tick timer that stopped firing (no trigger in three
    intervals; a never-fired one is judged from its unit file's age) or whose last run failed, from systemd's record.
    One ('systemd', why) row when units are installed but systemctl can't be read. A quiet tick logs nothing, so this
    is the only way silence tells apart from a dead timer."""
    show, now, out = show or _show, now or time.time(), []
    udir = _unit_dir_or_none()
    for path in sorted(glob.glob(os.path.join(udir, "foreman-*-*.timer")) if udir else []):
        name = os.path.basename(path)[:-len(".timer")]
        kind = name.split("-")[1]
        if kind == "night":  # T-5265: a nightly clock from before the idle trigger: the night no longer needs it
            out.append((name, "leftover nightly clock (02:30): the night runs in the first idle stretch now; "
                              "sampo night --uninstall removes it"))
            continue
        if kind not in EVERY:
            continue
        try:
            timer = show(f"{name}.timer", "LastTriggerUSec", "ActiveState", "SubState", "UnitFileState")
            last = timer.get("LastTriggerUSec", "")
            svc = show(f"{name}.service", "Result", "ExecMainStatus")
            since = float(last[1:]) if last.startswith("@") else os.path.getmtime(path)
        except (OSError, ValueError, subprocess.SubprocessError):
            return [("systemd", "timers are installed but systemctl --user can't be read, so Sampo can't tell "
                                "whether they fire")]
        reasons = []
        if timer.get("ActiveState") in ("failed", "inactive") or timer.get("SubState") == "elapsed":
            state = "elapsed" if timer.get("SubState") == "elapsed" else timer["ActiveState"]
            reasons.append(f"timer is {state} ({c.plain(timer.get('UnitFileState') or 'enablement unknown')[:40]})")
        if now - since > 3 * EVERY[kind]:
            reasons.append(f"hasn't fired in {int((now - since) // 3600)} h"
                           + ("" if last.startswith("@") else " (never, since it was installed)"))
        if reasons:
            out.append((name, ", ".join(reasons)))
        if svc.get("Result") not in (None, "", "success"):
            out.append((name, f"last run failed ({c.plain(svc['Result'])[:40]}, exit "
                              f"{c.plain(svc.get('ExecMainStatus') or '?')[:10]})"))
    return out


INBOX_BURST = 10  # T-13538: new unassigned captures since the last sweep
INBOX_ESCALATION = "three failed inbox sweeps, inspect sampo inbox sweep"


def _inbox_sweep(p, seen, now):
    """Timer only, inside the existing project tick lease. Remember uncertain IDs across process restarts."""
    from sampo import ahead, eco
    if ahead.paused(p):
        return None
    old = seen.get("inbox_sweep")
    old = old if isinstance(old, dict) else {}
    pending = {b.id for b in c.independent_briefs(c.load_briefs(p))
               if b.status == "captured" and b.meta.get("swept") != "kept"}
    if not pending:
        return None
    previous = old.get("pending")
    known = {v for v in previous if isinstance(v, str)} if isinstance(previous, list) else set()
    added = len(pending - known)
    repeated = old.get("failures") if pending == known else 0
    if type(repeated) is not int or repeated < 0:
        repeated = 0
    if repeated >= 3:
        return {"escalated": True, "reason": INBOX_ESCALATION}
    if not repeated and "at" in old and 0 <= now - _num(old.get("at")) < EVERY["night"] and added < INBOX_BURST:
        return None
    try:
        result = eco.sweep_inbox(p, write=True, automatic=True)
    except Exception as e:
        failures = repeated + 1 if old.get("error") == type(e).__name__ else 1
        seen["inbox_sweep"] = {"pending": sorted(pending), "failures": failures, "error": type(e).__name__}
        return {"error": type(e).__name__, "failures": failures, "escalated": failures >= 3}
    processed = set(result["kept"]) | {m["item"] for m in result["moves"]}
    seen["inbox_sweep"] = {"at": now, "pending": sorted(pending - processed)}
    return {"kept": len(result["kept"]), "joined": len(result["moves"]), "deferred": len(pending - processed),
            "changed": len(result["errors"]), "model_calls": result["model_calls"]}


def _capture_review(p, seen, now):
    """T-8668: once per day under the timer lease, including old items already marked kept.
    This is a local report only. The existing sweep owns any changes to the inbox."""
    from sampo import ahead, tidy
    last = seen.get("capture_review")
    if isinstance(last, dict) and 0 <= now - _num(last.get("at")) < EVERY["night"]:
        return None
    if ahead.paused(p) or c.read_meta(p).get("sensitive"):
        return None
    _, counts, saved = tidy.capture_review(p, apply=True)
    seen["capture_review"] = {"at": now, "counts": counts}
    return dict(counts, saved=saved)


def _review_tasks(p, res):
    """An unavailable blocked review must not postpone an unrelated due task."""
    try:  # T-3303: blocked work never sits: free what can move, name the stale blocks (once an hour)
        from sampo import blocked
        if blocked.due(p):
            res["unblocked"] = [x["id"] for x in blocked.review(p)["freed"]]
    except Exception as e:
        res["notes"].append(f"blocked review: {c.fit(c.plain(str(e)), 120)}")
    try:  # T-5263: at most once an hour, shared by the timer and the Stop sweep
        from sampo import deferral
        if deferral.review_due(p):
            res["revived"] = [x["id"] for x in deferral.review(p)["revived"]]
    except Exception as e:
        res["notes"].append(f"deferred review: {c.fit(c.plain(str(e)), 120)}")


def _moon_fill(p, meta, seen, now):
    """Only the Sampo timer can detach a fill. Keep session and project opt-outs ahead of probes."""
    from sampo import doctor, models, moonheld, moonscale, rune, scout
    if (rune.retired_off() or os.environ.get("FOREMAN_NO_BACKGROUND") or os.environ.get("FOREMAN_NO_NET")
            or meta.get("sensitive") or meta.get("paused")
            or c.panicked() or models.local_off() or not scout._is_home(p)):
        return None
    previous = seen.get("moon_fill")
    if isinstance(previous, dict) and c.same_process(previous.get("pid"), previous.get("ticks")):
        return None
    if c.host_strain(memory=True) or doctor.busy() or moonscale.survivors(p) >= moonscale.TARGET:
        return None
    if any((e.get("data") or {}).get("stopped") in ("low-yield", "bar-slipped")
           for e in c.ledger_events(p, ["moons_grow"], c.iso(now - 86400))):
        return None
    # The bar may stop a fill before the first call, in which case there is no grow event.
    if (rate := moonheld.latest(p)) is not None and rate < moonscale.HELD_FLOOR:
        return None
    try:
        with moonscale.store_lock(p), moonscale.grow_lock(p, "moon fill check"):
            pass  # a competing child checks both locks again, atomically, on entry
    except moonscale.Busy:
        return None
    if not moonscale._local(False):
        return None
    # The installed tick is a oneshot. A separate user scope lets the process outlive its service.
    prefix = []
    if os.environ.get("INVOCATION_ID"):
        if not (scope := shutil.which("systemd-run")):
            return None
        prefix = [scope, "--user", "--scope", "--quiet", "--collect"]
    nice = shutil.which("nice")
    if not nice:
        return None
    argv = prefix + [nice, "-n", "19", sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "fm"),
                     "moons", "grow", "--keep", str(moonscale.TARGET), "--hours", "1", "--local-only", "--workers", "1"]
    env = c.env_without_sessions(os.environ, FOREMAN_NO_BACKGROUND="1")
    child = subprocess.Popen(argv, cwd=p.root, env=env, start_new_session=True, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    seen["moon_fill"] = {"pid": child.pid, "ticks": c.proc_ticks(child.pid), "started": now}
    return child.pid


FIX_WAITS = "fix_waits.json"  # T-7895: the timer's note: {"lanes": {task: when the pilot asked for changes}, "at": noted, "asked": taken}
FIX_LATE_S = 24 * 3600  # a lane that waits longer than this for its fix round is named in the self-state digest
FIX_TAKE_S = 600  # a run asks for the noted lanes at most this often, however often it passes


def fix_waits(p):
    """The note as the last tick left it; empty when there is none or it can't be read."""
    try:
        with open(os.path.join(p.dir, FIX_WAITS), encoding="utf-8") as f:
            got = json.load(f)
    except (OSError, ValueError):
        got = None
    got = got if isinstance(got, dict) else {}
    lanes = got.get("lanes") if isinstance(got.get("lanes"), dict) else {}
    return {"lanes": {str(t): str(at) for t, at in lanes.items()}, "at": _num(got.get("at")), "asked": _num(got.get("asked"))}


def note_fix_waits(p, now=None):
    """T-7895: which lanes still wait for the fix round the pilot asked for, because no slot, usage or cooldown let it start
    when it was asked. Written each hour from the briefs and git: no model and no process, since the timer was approved as
    free. A lane somebody works on now is not waiting; a blocked one waits for a person and is listed as that."""
    from sampo import pilotsig
    lanes = {b.id: str(b.meta.get("changes_asked_at") or "") for b in c.load_briefs(p)
             if b.meta.get("changes_asked") == "lane-pilot" and b.status != "blocked"
             and os.path.isdir(str(b.meta.get("lane") or "")) and not pilotsig.held(b) and not serve._worker_holds(b)
             and not pilotsig.settled(p, b)}
    now = time.time() if now is None else now
    c.write_atomic(os.path.join(p.dir, FIX_WAITS), json.dumps({"lanes": lanes, "at": now, "asked": fix_waits(p)["asked"]}))
    return lanes


def late_fix_waits(p, now=None):
    """[(task, hours)] of the noted lanes that wait longer than FIX_LATE_S, the longest first. A note the timer
    stopped writing (three missed hours; liveness reports that) names nothing: its lanes may be long merged."""
    now, note = time.time() if now is None else now, fix_waits(p)
    if now - note["at"] > 3 * EVERY["tick"]:
        return []
    ages = [(tid, now - at.timestamp()) for tid, said in note["lanes"].items() if (at := c.parse_ts(said))]
    return [(tid, age / 3600) for tid, age in sorted(ages, key=lambda x: -x[1]) if age > FIX_LATE_S]


def take_fix_waits(p, now=None):
    """`sampo run` asks for the noted lanes at its pass: the lanes whose fix round started, told in one line. The run has the user's consent and its limits, and
    pilotsig.resolve keeps its own (the off switches, usage, one claim a lane, its tries, the runs alive at once). Never
    called by the timer."""
    from sampo import pilotsig
    now, note = time.time() if now is None else now, fix_waits(p)
    if not note["lanes"] or pilotsig._off(p) or 0 <= now - note["asked"] < FIX_TAKE_S:
        return []
    c.write_atomic(os.path.join(p.dir, FIX_WAITS), json.dumps(dict(note, asked=now)))
    started = [tid for tid in note["lanes"] if pilotsig.relay_asked(p, tid)]
    if started:
        print(f"fm run: fix round started for {', '.join(started)} (paid sessions beside this run's --max, inside the day's budget)", flush=True)
    return started


def tick(p, fetch_ci=None):
    """T-2356: both the Stop sweep and the timer check standing orders, cached CI and approved issues.
    Only the timer may start a detached, idle-priority local moon fill. It never waits for that job.
    Only the timer schedules the compound ranking and backlog model passes (T-12182, T-12737).
    Remote reads only with the user's yes (meta watch), never when sensitive or FOREMAN_NO_NET; CI is fetched
    here only when approved and no session is open (fetch_ci=None decides; the sweep passes False: it fetched its own).
    {orders, captured, fetched: [{kind, repo}], notes}."""
    from sampo import cli
    from sampo import eco
    from sampo import foresight
    from sampo import orders
    if c.panicked():
        raise c.PolicyError(c.PAUSED)
    res = {"orders": [], "captured": [], "fetched": [], "notes": [], "settled": 0, "blind": []}
    if c.project_hold(p):  # hourly timer and Stop can retry on the next tick without consuming any deadlines
        return dict(res, notes=[c.PAUSED_PROJECT])
    lease = open(os.path.join(p.dir, "tick.lock"), "w", opener=c.lock_opener)  # held until this returns (a second tick finds it taken)
    try:
        fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lease.close()
        return dict(res, notes=["another tick is running"])
    before, path, loud = None, os.path.join(p.dir, "tick.json"), []
    try:
        with lease:
            meta = c.read_meta(p)
            net = not os.environ.get("FOREMAN_NO_NET") and not meta.get("sensitive")
            ci_ok, repos = _watch(meta)
            before = {b.id for b in c.load_briefs(p, include_archive=True)}
            try:
                if orders.load(p):
                    res["orders"] = [o["n"] for o in orders.run(p)]
            except Exception as e:  # an order file never costs the tick
                res["notes"].append(f"standing orders: {c.fit(c.plain(str(e)), 120)}")
            if fetch_ci is not False:  # the hourly timer only, never the Stop sweep
                try:  # T-5293: the day's model refresh, one stamp per machine
                    from sampo import modelup
                    modelup.daily(p)
                except Exception as e:
                    res["notes"].append(f"model refresh: {type(e).__name__}")
                try:
                    if removed := c.scratch_hourly(p.root):
                        res["scratch_removed"] = removed
                except OSError as e:
                    res["notes"].append(f"scratch cleanup deferred ({type(e).__name__})")
                try:
                    from sampo import recover
                    if restarted := recover.tick(p):
                        res["restarted"] = restarted
                except Exception as e:
                    res["notes"].append(f"hourly recovery deferred ({type(e).__name__})")
                try:  # T-7895: free: names the lanes whose fix round was put off; a pilot or a run, never this timer, starts one
                    if waits := note_fix_waits(p):
                        res["fix_waits"] = sorted(waits)
                    if late := late_fix_waits(p):
                        res["notes"].append("waiting more than a day for a fix round: " + ", ".join(t for t, _ in late))
                except Exception as e:
                    res["notes"].append(f"fix rounds not noted ({type(e).__name__})")
                try:
                    from sampo import update
                    if net and update.auto_tick(p, meta):
                        res["autoupdate"] = "started"
                except Exception as e:
                    res["notes"].append(f"automatic update deferred ({type(e).__name__})")
            try:  # T-4118: findings act or tell, drive on or off (the sweep and the hourly timer both run the tick)
                from sampo import selfcheck
                res["acted"] = selfcheck.act(p)
            except Exception as e:
                res["notes"].append(f"self-checks: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-3845: the direction's measures: one task for a measure past its bar on two counted ticks in a row
                from sampo import scorecard
                if made := scorecard.tick(p):
                    res["drift"] = [{"task": t, "measure": m} for t, m in made]
            except Exception as e:  # the scorecard never costs the tick
                res["notes"].append(f"scorecard: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-12182: the compound re-rank, one pass a day: scores the open backlog, drops flagged dups, stale and noise
                from sampo import rerank
                if fetch_ci is not False and (got := rerank.tick(p)):
                    res["rerank"] = got
            except Exception as e:  # the re-rank never costs the tick
                res["notes"].append(f"rerank: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-13167: the repo-shape run, off the merge path: on trunk once quick merges are due, bisect a red and file its fix.
                # The timer only (fetch_ci is not False): a shape run takes minutes and never holds the Stop hook's sweep
                from sampo import fastmerge
                if fetch_ci is not False and (got := fastmerge.shape_run(p, p.root)) and got.get("state") != "idle":
                    res["shape"] = got
            except Exception as e:  # the shape run never costs the tick
                res["notes"].append(f"shape: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-12737: the backlog's daily pass: every task past its clock gets one decision. The timer only: the
                # Stop hook's sweep passes fetch_ci=False, and a pass of up to backlog.BUDGET_S never holds a hook
                from sampo import backlog
                if fetch_ci is not False and (got := backlog.tick(p)):
                    res["backlog"] = got
                    if got.get("model_stop"):  # T-12850: flag this pass once, even below the inbox age and growth alarms.
                        res["notes"].append("Daily inbox review stopped early. See sampo backlog for details.")
            except Exception as e:  # the pass never costs the tick
                res["notes"].append(f"backlog: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-14225: the hazard cards, mined from the ledger once they are a day old (no model; the timer only)
                from sampo import hazards
                if fetch_ci is not False and hazards.stale(p):
                    hazards.mine_ledger(p)
            except Exception as e:  # the mine never costs the tick
                res["notes"].append(f"hazards: {c.fit(c.plain(str(e)), 120)}")
            # Recovery, overnight and idle share this tick's lease. A detached
            # process may still be starting when the next check reads its marker.
            started = {"land"} if res.get("restarted") else set()
            try:  # T-6859: the throughput watchdog: an outcome and a stage census; a regression names its stage and the fix
                from sampo import watchdog
                if got := watchdog.tick(p, started=started):
                    if got.get("note"):
                        res["watchdog"] = got["note"]
            except Exception as e:  # the watchdog never costs the tick
                res["notes"].append(f"watchdog: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-13151: the self-state digest the prompt hook and every run turn carry: precomputed here, read there
                from sampo import selfstate
                selfstate.tick(p)
            except Exception as e:  # the digest never costs the tick
                res["notes"].append(f"selfstate: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-3490: each kind of ledger event against its own history; the top deviation one capture (hourly, free)
                from sampo import anomaly
                if (got := anomaly.tick(p)) and got["captured"]:
                    res["anomaly"] = got["captured"]
            except Exception as e:  # the anomaly scan never costs the tick
                res["notes"].append(f"anomalies: {c.fit(c.plain(str(e)), 120)}")
            if fetch_ci is None:  # T-10730: the timer alone reads the new records into the annals and mines after a change
                try:
                    from sampo import annals
                    if (got := annals.refresh(p, budget=64 << 20)) and got.get("mined"):
                        res["annals"] = [f"{f['area']}: {f['title']}" for f in got["mined"]["found"][:3]]
                except Exception as e:  # the index never costs the tick
                    res["notes"].append(f"annals: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-12731: a failure kind printed on passes over hours files one task for its owner (hourly, no model)
                from sampo import problems
                if (got := problems.tick(p)) and got["captured"]:
                    res["problems"] = got["captured"]
            except Exception as e:  # the counter never costs the tick
                res["notes"].append(f"problems: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-3490: facts from repo, state, processes and CI, the things you'd point out next, filed (hourly, no model)
                from sampo import outsideeyes
                ask = outsideeyes.local_ask(p) if (os.environ.get("SAMPO_OUTSIDE_EYES_MODEL") or os.environ.get("FOREMAN_OUTSIDE_EYES_MODEL")) == "1" else None  # opt in: local only
                if (got := outsideeyes.sweep(p, ask=ask)) and got["captured"]:
                    res["outside_eyes"] = got["captured"]
            except Exception as e:  # the sweep never costs the tick
                res["notes"].append(f"outside eyes: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-2406: score the pending next-request prediction, make the next (local reads, never sensitive)
                foresight.prediction_tick(p)
            except Exception as e:  # the book never costs the tick
                res["notes"].append(f"predictions: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-2407: the top prediction planned ahead while it beats its baseline (a plan, never code)
                draft.ahead(p)
            except Exception as e:
                res["notes"].append(f"draft ahead: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-2408: dates about to pass, stale co-change partners, state nearing its budget (once a day)
                foresight.breakage_tick(p)
            except Exception as e:
                res["notes"].append(f"breakage warnings: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-2488: the model layer's shadow pass: local backends only, a few rows a tick, nothing spent without one
                from sampo import models
                models.shadow_pass(p, cap=5)
            except Exception as e:
                res["notes"].append(f"shadow pass: {c.fit(c.plain(str(e)), 120)}")
            try:  # B05-2: one small clash put to the local model on the side, and past answers compared with the real merge
                from sampo import wishmerge
                wishmerge.tick(p)
            except Exception as e:
                res["notes"].append(f"clash record: {c.fit(c.plain(str(e)), 120)}")
            _review_tasks(p, res)
            try:  # T-4120: a free builder slot with ready work starts a lane after 10 min under the load gate
                from sampo import lanes
                res["idle_started"] = lanes.idle_tick(p, started=started)
            except Exception as e:
                res["notes"].append(f"idle start: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-4124 review: the steer pass (once a day): a steer no pattern matched files one detector per new cluster
                from sampo import selfaware
                got = selfaware.steer_pass(p)
                res["steer_filed"] = got["filed"]
                if got["failed"]:  # review: a steer that repeats a fixed one is a failed fix: the ledger keeps it
                    c.log_event(p, "steer_fix_failed", data={"count": len(got["failed"]), "failed": got["failed"][:10]})
            except Exception as e:
                res["notes"].append(f"steer pass: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-4122: machine-wide load over its bar holds new lanes and renices Sampo's builders to 19; told once
                from sampo import cpu
                over = cpu.machine_tick(p)
                if over and over.get("tell"):  # T-4122 review: the timer's journal is no one's inbox: the notifier tells it
                    res["notes"].append(cpu.MACHINE_TELL)
                    from sampo import serve
                    serve._notify(p, cpu.MACHINE_TELL)
            except Exception as e:
                res["notes"].append(f"machine load: {c.fit(c.plain(str(e)), 120)}")
            try:  # T-2499: bets settle on a night with no fm task finish (outcome rows written, the bar check run)
                from sampo import outcomes
                res["settled"] = outcomes.maintain(p) or 0  # T-2520: on record when nonzero
            except Exception as e:
                res["notes"].append(f"calibration: {c.fit(c.plain(str(e)), 120)}")
            try:
                with open(path, encoding="utf-8") as f:
                    seen = json.load(f)
            except (OSError, ValueError):
                seen = {}
            seen = seen if isinstance(seen, dict) else {}
            stamps = seen["issues"] if isinstance(seen.get("issues"), dict) else {}
            told = [x for x in seen["told"] if isinstance(x, str)] if isinstance(seen.get("told"), list) else []
            day = seen["day"] if isinstance(seen.get("day"), dict) else {}
            today = c.now()[:10]
            made = day["n"] if day.get("date") == today and isinstance(day.get("n"), dict) else {}

            def save():
                data = {"issues": stamps, "told": told, "day": {"date": today, "n": made}}
                for key in ("inbox_sweep", "capture_review", "moon_fill"):
                    if key in seen:
                        data[key] = seen[key]
                c.write_atomic(path, json.dumps(data))

            def first(kind, repo, what):  # the first request of a kind for a repo is one outward row; later ones aren't
                if f"{kind} {repo}" not in told:
                    told.append(f"{kind} {repo}")
                    loud.append((f"night tick {what} {repo} for the first time", "your yes to the watch line; later "
                                 "requests are night_tick ledger events (fm decide --review lists them)"))

            repo = None if meta.get("sensitive") else foresight.github_repo(p.root)
            res["blind"] = _blind(meta, foresight.github_repo(p.root) if os.environ.get("FOREMAN_NO_NET") else repo,
                                  ci_ok, repos)
            if blind_state(p).get("blind") != res["blind"]:  # T-2607: the change is what the session hears about
                c.write_atomic(os.path.join(p.dir, BLIND), json.dumps({"blind": res["blind"], "changed": time.time()}))
            if repo:
                sent = []
                try:  # the cached result always; a fetch only with the yes, and with nobody at a keyboard to ask
                    from sampo import bus
                    ask = net and ci_ok and (not bus.live() if fetch_ci is None else fetch_ci)
                    foresight._ci(p, fetch=bool(ask), sent=sent)
                except Exception as e:
                    res["notes"].append(f"CI: {c.fit(c.plain(str(e)), 120)}")
                if sent:  # listed even when the capture after it failed
                    res["fetched"].append({"kind": "ci", "repo": repo})
                    first("ci", repo, "fetched the CI result of")
                    save()
            if net and repo and repo in repos and time.time() - _num(stamps.get(repo)) >= ISSUES_EVERY:
                try:
                    left = CAP - int(_num(made.get(repo)))
                except (OverflowError, ValueError):
                    left = 0
                if left <= 0:
                    res["notes"].append(f"issues of {repo}: daily cap of {CAP} captured, polling resumes tomorrow")
                else:
                    stamps[repo] = time.time()
                    first("issues", repo, "polled GitHub issues of")
                    save()  # stamped first: a failing gh waits its interval too
                    res["fetched"].append({"kind": "issues", "repo": repo})
                    try:  # fm inbox gh's path: plain, defanged, quoted behind "| "; an issue's asks are never run
                        got = eco.inbox_gh(p, repo, min(ISSUES_LIMIT, left))
                        made[repo] = int(_num(made.get(repo))) + len(got["captured"])
                        save()
                        if made[repo] >= CAP:
                            res["notes"].append(f"issues of {repo}: daily cap of {CAP} captured, polling resumes tomorrow")
                            loud.append((f"night tick stopped capturing issues of {repo} today: {CAP} captured (the cap)",
                                         "a flood of issues is not a flood of tasks; polling resumes tomorrow"))
                    except Exception as e:  # not logged in, no gh, offline: said, never fatal
                        why = c.fit(c.redact(c.plain(str(e))), 160)
                        res["notes"].append(f"issues of {repo}: {why}")
                        loud.append((f"night tick's poll of GitHub issues of {repo} failed", why))
            if fetch_ci is not False:  # the Stop hook never starts a fill or scans or writes the inbox
                try:
                    if pid := _moon_fill(p, meta, seen, time.time()):
                        res["moon_fill"] = pid
                        save()
                except Exception as e:
                    res["notes"].append(f"moon fill: {type(e).__name__}")
                try:
                    if got := _inbox_sweep(p, seen, time.time()):
                        res["inbox_sweep"] = got
                        if got.get("escalated"):
                            res["notes"].append(INBOX_ESCALATION)
                        save()
                except Exception as e:
                    res["notes"].append(f"inbox sweep: {type(e).__name__}")
                try:
                    if review := _capture_review(p, seen, time.time()):
                        res["capture_review"] = review
                        if review["pending"]:
                            res["notes"].append(f"{review['pending']} stale capture review(s) updated. See sampo tidy --captures-only.")
                        save()
                except Exception as e:
                    res["notes"].append(f"capture review: {type(e).__name__}")
    finally:  # what left the machine is listed even when something after it failed
        if before is not None:
            res["captured"] = sorted({b.id for b in c.load_briefs(p, include_archive=True)} - before)
        for text, why in loud:
            _row(p, text, why)
        if res["fetched"] or res["orders"] or res["captured"] or res["settled"]:
            c.log_event(p, "night_tick", data={k: res[k] for k in ("orders", "captured", "fetched", "settled")},
                        session=cli.session())
    try:  # T-5262: a due, prompt-free stretch starts the night detached (one Popen; never waits), from both triggers
        from sampo import idle
        idle.maybe_night(p)
    except Exception as e:
        res["notes"].append(f"idle night: {type(e).__name__}")
    try:  # T-15593: a tree stopped by a limit goes on from both triggers too, not at a session start alone
        from sampo import treerun
        if treerun.start_due(p):
            res["tree"] = True
    except Exception as e:
        res["notes"].append(f"tree resume: {type(e).__name__}")
    return res


def _last_err(p):
    """T-3265: the newest failed Kalevala job's output tail (its 'why' in the manifest), for a crash's row;
    '' when the manifest has none or can't be read."""
    from sampo import kalevala
    try:
        bad = [s for s in kalevala.load(p).get("steps", []) if s.get("why")]
    except (OSError, ValueError, TypeError, AttributeError):
        return ""
    return f"; last failed job: {bad[-1]['why'][-120:]}" if bad else ""


def _clean_export(p):
    """Like the heartbeat, a completed diagnostic can report red without tripping the job breaker."""
    from sampo import release
    try:
        state, tail = release.clean_export_smoke(p)
    except Exception as e:  # the night's other jobs still get their turn
        state, tail = "incomplete", f"clean export failed ({type(e).__name__})"
    return {"name": "clean export", "state": state, "exit": int(state == "incomplete"),
            "busy": False, "tail": c.fit(c.plain(tail), 160)}


def _ground_brainstorm(p):
    """T-6004: the night's first grounding of a brainstorm nobody grounded, as one job row (ideas.ground: free, no model)."""
    from sampo import ideas
    try:
        got = ideas.ground(p)
        code, tail = 0, (f"{got['name']}: {got['new']} of {got['ideas']} idea(s) match nothing built or planned"
                         if got else "no brainstorm waits for it")
    except Exception as e:  # noqa: BLE001 — the night's other jobs still get their turn
        code, tail = 1, f"brainstorm ground failed ({type(e).__name__}: {e})"
    return {"name": "brainstorm ground", "exit": code, "busy": False, "tail": c.fit(c.plain(tail), 160)}


def _job_mark(row):
    if row.get("state") == "red":
        return "!"
    if row.get("busy") or row.get("state") == "skipped":
        return "·"
    return "✓" if row["exit"] == 0 else "✗"


def _child(argv, *, cwd, env, timeout, preexec_fn=None):
    """One night job, bounded for real (T-9980): past `timeout`, or when the night itself is stopped, everything the job
    started goes with it. subprocess.run killed the job alone: its gates run in sessions of their own, so a wedged one
    outlived the three hours, and one that held the output pipe kept the night waiting for good. The output goes to files,
    which no leftover process can hold open against the wait."""
    from sampo import bench
    with tempfile.TemporaryFile("w+", errors="replace") as out, tempfile.TemporaryFile("w+", errors="replace") as err:
        proc = subprocess.Popen(argv, cwd=cwd, env=env, stdout=out, stderr=err, preexec_fn=preexec_fn)
        try:
            with bench._term_as_interrupt():  # a plain stop of the night (SIGTERM) unwinds here too
                proc.wait(timeout)
        except BaseException:
            c.kill_tree(proc.pid)
            proc.kill()  # nothing more when the walk reached it
            proc.wait()
            raise
        for f in (out, err):
            f.seek(0)
        return subprocess.CompletedProcess(argv, proc.returncode, out.read(), err.read())


def _heartbeat(p):
    """T-10454: the night's trunk heartbeat as one job row. A run that is skipped (a merge pending, inside its window) says
    why and exits 0; a red suite is a finding (its classes filed as trunk-red FIXes), not a failed job, so it never trips
    the night's breaker."""
    from sampo import lanes
    name = "trunk heartbeat"
    try:
        got = lanes.trunk_heartbeat(p, c.main_worktree(p.root) or p.root)
    except Exception as e:  # noqa: BLE001: the night goes on; the failure is the row's tail
        return {"name": name, "exit": 1, "busy": False, "tail": c.fit(c.plain(str(e)), 160)}
    if not got["ran"]:
        return {"name": name, "exit": 0, "busy": False, "tail": f"skipped: {got['why']}"}
    tail = f"{got['result']} at {got['sha'][:9]}"
    if got.get("task"):
        tail += f"; trunk-red FIX {got['task']}{' filed' if got.get('new') else ' (open)'}"
    return {"name": name, "exit": 0, "busy": False, "tail": tail}


RESULT_DAYS = 30  # how far back the plan and the digest look for a job's last result
_DID = re.compile(r"did: (\d{1,9}) (.+)")  # a job's own last line: how many of what it brought. A job without it is unknown


def _local_day(ts):
    try:
        return datetime.datetime.fromisoformat(str(ts).replace("Z", "+00:00")).astimezone().date().isoformat()
    except (ValueError, OverflowError):
        return str(ts)[:10]


def last_results(p):
    """{job: {"ran": day of its last run, "said": runs that told what they did, "at": day, "did": [N, what]}} of the nights
    of the last RESULT_DAYS; at and did name the newest run that brought something, and are absent when none did."""
    since = (datetime.date.today() - datetime.timedelta(days=RESULT_DAYS)).isoformat()
    out = {}
    for e in c.ledger_events(p, ("night",), since=since):
        day = _local_day(e.get("ts"))
        for x in (e.get("data") or {}).get("ran") or []:
            row = out.setdefault(x.get("name"), {"said": 0})
            row["ran"] = day
            if did := x.get("did"):
                row["said"] += 1
                if did[0]:
                    row.update(at=day, did=did)
    return out


def _result_note(row):
    if not row:
        return "no run on record"
    if row.get("did"):
        return f"last result {row['at']}: {row['did'][0]} {row['did'][1]}"
    return f"nothing in {row['said']} runs, last run {row['ran']}" if row["said"] else f"ran {row['ran']}, result unknown"


def empty_jobs(p):
    """{job: runs} of the jobs that said each time that they brought nothing. It is no verdict: a clean check says so too."""
    return {n: r["said"] for n, r in last_results(p).items() if r["said"] and not r.get("did")}


@contextlib.contextmanager
def _marks_its_spend():
    """While the night runs, it and all it starts carry one mark, which budget.record writes into each spend row. A budget
    without marks (no NIGHT_ENV) leaves _own_usd at the whole day's spend: too much is counted, never too little."""
    name = getattr(budget, "NIGHT_ENV", None)
    if not name:
        yield
        return
    before = os.environ.get(name)
    os.environ[name] = f"{datetime.date.today().isoformat()}-{secrets.token_hex(8)}"
    try:
        yield
    finally:
        os.environ.pop(name)
        if before is not None:
            os.environ[name] = before


def _own_usd(start):
    """USD booked by this night and what it started (B01: 5 of 5 nights ended early on other sessions' spend). With no mark
    to tell them apart: all that was booked today since `start`."""
    name = getattr(budget, "NIGHT_ENV", None)
    mark = os.environ.get(name) if name else None
    if not mark:
        return budget.spent()[0] - start
    days = (datetime.date.today() - datetime.date.fromisoformat(mark[:10])).days  # a night can pass midnight, or a clock go back
    return budget.spent([e for e in budget.ledger(max(0, days) + 2, limit=None) if e.get("night") == mark])[0]


def _kalevala_rounds(p, start, limit, day_cap=math.inf):
    """T-3082: Kalevala's rounds (watch, then step) in this process until the night's spend limit, usage, panic or a
    halt stops them. The stop is checked before each round, so the limit holds to the round."""
    from sampo import kalevala
    try:
        cap = float(os.environ.get("KALEVALA_MAX_S") or KALEVALA_MAX_S)
    except ValueError:
        cap = KALEVALA_MAX_S
    if not (math.isfinite(cap) and cap >= 0):  # nan or inf never stops the rounds; a negative cap is a typo
        cap = KALEVALA_MAX_S
    t0 = time.monotonic()

    def stop():
        if time.monotonic() - t0 >= cap:  # T-3265: the wall-clock cap, so a night can't run Kalevala forever
            return f"wall-clock cap {cap:.0f} s reached"
        if _own_usd(start) >= limit:
            return f"spend reached the limit ${limit:.2f}"
        if budget.spent()[0] >= day_cap:
            return f"today's budget ${day_cap:.2f} is spent"
        if budget.usage_high(p):
            return f"usage climbed ({budget.usage_high(p)})"
        if reason := _hold_reason(p):
            return reason
        serve.beat(p, "night", JOB_TIMEOUT, "kalevala rounds")  # T-3265: each round beats; a wedged one shows overdue
        return None
    try:
        res = kalevala.loop(p, stop=stop, deadline=t0 + cap)  # the wall-clock cap also cuts a job in flight
    except budget.BudgetError as e:  # the day's or the per-command cap: a stop, the night's own limit at work
        return {"name": "kalevala rounds", "exit": 0, "tail": c.fit(c.plain(f"stopped: {e}"), 160)}
    except Exception as e:  # T-3265: a damaged tower or any crash is this job's failed row, and the night goes on
        return {"name": "kalevala rounds", "exit": 1,
                "tail": c.fit(c.redact(c.plain(f"{type(e).__name__}: {e}" + _last_err(p))), 160)}
    why = res.get("halted") or res.get("idle") or ""
    return {"name": "kalevala rounds", "exit": 1 if "failed in a row" in why else 0,
            "tail": c.fit(c.plain(f"{res['rounds']} round(s)" + (f"; stopped: {why}" if why else "")), 160)}


def _claim_census(p):
    """One scan and at most ten captures per UTC day, under night.lock. Reserve before spawning
    so an interrupted night cannot file another batch. Manual outcomes --census remains available."""
    path = os.path.join(p.dir, "night-census.day")
    today = c.now()[:10]
    try:
        with open(path, "rb") as f:
            if f.read(10) == today.encode("ascii"):
                return False
    except FileNotFoundError:
        pass
    c.write_atomic(path, today + "\n", mode=0o600)
    return True


def cmd_night(args):
    from sampo import cli
    p = cli.resolve(args)
    if getattr(args, "resume_ranking", False):
        from sampo import rerank
        if any(getattr(args, key, None) for key in ("stage", "install", "uninstall", "dry_run", "tick", "only",
                                                    "watch_ci", "watch_issues", "task")):
            raise cli.UsageError("use --resume-ranking alone")
        try:
            resumed = rerank.resume(p)
        except (OSError, ValueError) as e:
            raise cli.UsageError(str(e)) from e
        return cli.out(args, {"resumed": resumed}, "Ranking resumed for the next scheduled pass." if resumed
                       else "Ranking is not paused.")
    if getattr(args, "stage", False):  # T-2357: staged in state, asked once (the install queue); nothing installed
        from sampo import grants
        issues = getattr(args, "watch_issues", None) or []
        bad = [r for r in issues if not _REPO.fullmatch(r)]
        if bad:
            raise cli.UsageError(f"--watch-issues takes OWNER/REPO, not {bad[0]!r}")
        b = c.find_brief(p, args.task) if getattr(args, "task", None) else c.active_brief_fast(p)
        if not b or b.status in c.CLOSED:
            raise cli.UsageError("fm night --stage queues its request on an open task: focus one or pass --task ID")
        plan, lines = write_staged(p, issues, getattr(args, "watch_ci", False), args.max_usd)
        state, _ = grants.queue(p, b.id, ["plugin"], "; ".join(lines), what=f"night timers {plan['hash']}",
                                  fallback="fm night --tick runs from the Stop hook's sweep while a session is open",
                                  session=cli.session())
        said = {"queued": f"queued on {b.id} for the user's yes (fm todo)", "dedupe": f"already queued on {b.id}",
                "refused": "the user said no to this before: not asked again", "missing": "no such task"}[state]
        return cli.out(args, {"staged": _staged(p), "plan": plan, "lines": lines, "task": b.id, "state": state},
                         "\n".join([f"night timers staged in {_staged(p)}; {said}:"] + [f"- {x}" for x in lines]
                                   + ["After the yes: fm night --install."]))
    if getattr(args, "install", False):
        names, watch, first = install(p)
        return cli.out(args, {"units": names, "watch": watch, "first": first},
                         f"installed and started: {', '.join(n for n in names if n.endswith('.timer'))}; CI check "
                         f"{'on' if watch['ci'] else 'off'}; issue watch: {', '.join(watch['issues']) or 'none'}. "
                         + (f"{first[0].upper()}{first[1:]}. " if first else "") + "Undo: fm night --uninstall")
    if getattr(args, "uninstall", False):
        names = uninstall(p)
        return cli.out(args, {"removed": names}, f"removed: {', '.join(names) or 'nothing installed'}; watch lines off")
    if getattr(args, "tick", False):
        res = tick(p)
        return cli.out(args, res, "tick: " + ", ".join(
            [f"{len(res['orders'])} order(s) fired", f"{len(res['captured'])} captured"]
            + ([f"{res['settled']} bet(s) settled"] if res.get("settled") else [])
            + [f"fetched {f['kind']} of {f['repo']}" for f in res["fetched"]] + res["notes"]))
    c.refuse_if_paused(None if getattr(args, "dry_run", False) else p)
    if not getattr(args, "dry_run", False):  # T-0921: one night at a time (a cron firing while a manual one runs)
        global _LEASE
        _LEASE = open(os.path.join(p.dir, "night.lock"), "w", opener=c.lock_opener)  # held until the process ends
        try:
            fcntl.flock(_LEASE, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise cli.UsageError(f"another fm night is already running for {p.slug}")
    if not getattr(args, "dry_run", False):
        try:  # T-0452: standing orders capture their tasks (no session runs, so no spend)
            from sampo import orders
            orders.run(p)
        except Exception as e:  # an order file never costs the night
            print(f"sampo: warning: standing orders: {e}", file=sys.stderr)
    bad = [n for n in args.only or [] if n not in NAMES]
    if bad:
        raise cli.UsageError(f"no such night job: {', '.join(bad)} (jobs: {', '.join(NAMES)})")
    high, known = _usage(p)
    if high:  # T-2593: a deliberate skip is a success to systemd, not a failed run doctor and foresight flag
        return cli.out(args, {"skipped": f"usage is high ({high})", "ran": []},
                         f"usage is high ({high}): nothing runs tonight — the user's own work comes first")
    if not args.max_usd >= 0:  # NaN too
        raise cli.UsageError("--max-usd must be a number ≥ 0")
    cur, _ = budget.effective(p)
    start, _ = budget.spent()
    limit = max(0.0, min(args.max_usd, cur["day"] - start)) / (1 if known else 2)
    limit = round(limit, 4)
    note = "" if known else f"usage unknown (no statusline snapshot from the last {STALE_H} h): the limit is halved"
    if c.read_meta(p).get("sensitive"):  # review: nothing of a sensitive project leaves for children or replays
        return cli.out(args, {"jobs": [], "skipped": [], "ran": [], "limit": limit,
                                "note": "sensitive project: nothing runs at night"},
                         "night: sensitive project: nothing runs at night")
    plan, skipped, total, warn = [], [], 0.0, []
    for name, argv, est in jobs(p, warn):
        if args.only and not any(name == n or name.startswith(n + " ") for n in args.only):
            continue
        (plan if total + est <= limit else skipped).append({"name": name, "argv": argv, "usd": est})
        total += est if total + est <= limit else 0
    head = f"night: {len(plan)} job(s), about ${total:.2f} of ${limit:.2f}" + (f" ({note})" if note else "")
    notes = [f"  warning: {w}" for w in warn]  # T-3265: a job left out for a reason the user should see says why
    if args.dry_run:
        last = last_results(p)
        plan = [dict(j, last=last.get(j["name"])) for j in plan]
        rows = [f"  {j['name']}: {'SAMPO_LOCAL_ONLY=1 ' if j['name'] in LOCAL_JOBS else ''}fm {' '.join(j['argv'])} (≈ ${j['usd']:.2f}); {_result_note(j['last'])}" for j in plan] + \
               [f"  skipped {j['name']} (≈ ${j['usd']:.2f}: over the limit)" for j in skipped]
        return cli.out(args, {"jobs": plan, "skipped": skipped, "limit": limit, "note": note, "warnings": warn},
                       "\n".join([head] + notes + rows))
    with _marks_its_spend():
        return _run_plan(args, p, plan, skipped, start, limit, max(cur["day"], start), head, notes, note, warn)


def _run_plan(args, p, plan, skipped, start, limit, day_cap, head, notes, note, warn):
    """Run the night's jobs and record them. limit bounds the night's own spend, day_cap everybody's spend today."""
    from sampo import cli
    ran, stopped, t0 = [], "", c.now()
    started_at = time.time()
    land_stuck = False  # T-14932: set when a heavy job's land wait times out
    from sampo.moonscale import BUSY_EXIT as BUSY  # T-3929: a moons store another run holds is busy, not a failure
    for j in plan:  # one at a time; before each, the real spend so far and the usage now (review)
        night_usd, day_usd = _own_usd(start), budget.spent()[0]
        if night_usd > limit and ran:  # the spend stop: real spend past the limit ends the night
            stopped = f"spend ${night_usd:.2f} reached the limit ${limit:.2f}"
            break
        if day_usd > day_cap and ran:  # the account's day, whoever spent it
            stopped = f"${day_usd:.2f} spent today passed today's budget ${day_cap:.2f}"
            break
        if j["usd"] > 0 and (night_usd >= limit or day_usd >= day_cap) and ran:  # T-3929: at the limit a paid job waits; a free one still runs
            skipped.append(j)
            continue
        if budget.usage_high(p):
            stopped = f"usage climbed ({budget.usage_high(p)})"
            break
        if stopped := _hold_reason(p):
            break
        real = [x["exit"] for x in ran if x["exit"] != BUSY]  # T-3929: a busy exit neither trips nor resets the breaker
        if len(real) >= serve.FAILS_MAX and all(real[-serve.FAILS_MAX:]):  # T-0434: the breaker
            stopped = f"{serve.FAILS_MAX} jobs failed in a row"
            break
        if j["argv"][0] in HEAVY:  # T-4278: no replay beside a land's gate
            if land_stuck and _landing(p):  # T-14932: a land that ran past its wait skips the later heavy jobs at once
                skipped.append(dict(j, why="a land ran past the wait limit"))
                continue
            ready = _wait_for_land(p, j["name"])
            land_stuck = land_stuck or not ready
            if stopped := _hold_reason(p):
                break
            if budget.usage_high(p):  # T-7692: usage that climbed during the wait stops the heavy job too
                stopped = f"usage climbed ({budget.usage_high(p)})"
                break
            if not ready:
                skipped.append(dict(j, why="a land ran past the wait limit"))
                continue
        if j["name"] == "kalevala rounds":  # T-3082: the rounds run here until the night's limit or a halt stops them
            ran.append(_kalevala_rounds(p, start, limit, day_cap))
            continue
        if j["name"] in ("trunk heartbeat", "clean export"):  # in-process probes with their own result rows
            serve.beat(p, "night", JOB_TIMEOUT, j["name"])
            ran.append(_heartbeat(p) if j["name"] == "trunk heartbeat" else _clean_export(p))
            continue
        if j["name"] == "brainstorm ground":
            ran.append(_ground_brainstorm(p))
            continue
        serve.beat(p, "night", JOB_TIMEOUT, j["name"])
        did = None
        try:
            if j["name"] == "census" and not _claim_census(p):
                skipped.append(dict(j, why="census already attempted today"))
                continue
            left = max(0.0, min(limit - _own_usd(start), day_cap - budget.spent()[0]))
            left = ["--max-usd", f"{left:.4f}"] if j["name"] == "queue" else []
            env = dict(os.environ, FOREMAN_NO_BACKGROUND="1")
            env[MODEL_LIMIT_VAR] = env.get(MODEL_LIMIT_VAR, "").strip() or MODEL_LIMIT_WAIT_MS  # T-10933: a usage-limited subagent returns after the cap; empty = unset
            if j["name"] in LOCAL_JOBS:
                env.update(SAMPO_LOCAL_ONLY="1", SAMPO_NIGHT_JOB="1")  # the second: it stops when the machine is wanted
            r = _child([sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "fm"), *j["argv"], *left], cwd=p.root,
                       env=env, timeout=JOB_TIMEOUT, preexec_fn=priority(j["name"]))
            said = r.stdout.strip().splitlines()
            if did := _DID.fullmatch(said[-1]) if said else None:
                did = [int(did[1]), c.fit(c.plain(did[2]), 80)]
                said.pop()
            out = said + r.stderr.strip().splitlines()
            code, tail = r.returncode, out[-1:]
            if j["name"].startswith("fits ") and len(out) > 1:  # T-3499: a report's finding leads, its footer trails
                tail = [f"{len(out)} lines: {c.fit(out[0], 70)} … {c.fit(out[-1], 70)}"]
        except (OSError, subprocess.TimeoutExpired, KeyboardInterrupt) as e:
            code, tail = 124, [str(e)]
            if not isinstance(e, OSError) and j["usd"]:  # killed with its children: what they had running is in no row
                budget.record("night", runs=0, project=p.slug, detail=f"{j['name']} (stopped: cost unknown)", assumed=j["usd"])
            if isinstance(e, KeyboardInterrupt):
                raise
        if code == BUSY:  # T-3929: logged as busy; the next job still runs and the breaker never counts it
            tail = ["busy: " + " ".join(tail)]
        ran.append({"name": j["name"], "exit": code, "busy": code == BUSY, "tail": c.fit(c.plain(" ".join(tail)), 160),
                    **({"did": did} if did else {})})
    if not stopped and ran and (night_usd := _own_usd(start)) > limit:
        stopped = f"spend ${night_usd:.2f} passed the limit ${limit:.2f} in the last job"
    closed = [e["task"] for e in c.ledger_tail(p, 5000, kinds=("task_done",)) if e.get("event") == "task_done" and e.get("task")
              and str(e.get("ts", ""))[:19] >= t0[:19]] if any(x["name"] == "queue" for x in ran) else []
    from sampo import idle  # T-5262: the run's record: the idle trigger reads its start before the next night
    idle.record(p, started_at, time.time(), not stopped, by="cmd")
    own = _own_usd(start)
    with c.lock(p.dir):
        c.log_event(p, "night", data={"ran": ran, "skipped": [s["name"] for s in skipped], "limit": limit, "stopped": stopped,
                                      "closed": closed, "own_usd": round(own, 4), "held": own <= limit}, session=cli.session())
    cli.out(args, {"ran": ran, "skipped": skipped, "limit": limit, "stopped": stopped, "note": note, "warnings": warn},
              "\n".join([head] + notes + [f"  {_job_mark(x)} {x['name']}: {x['tail']}" for x in ran]
                        + [f"  skipped {s['name']}" for s in skipped] + ([f"  stopped: {stopped}"] if stopped else [])))
