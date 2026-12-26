"""fm loop (T-1057): Sampo improves itself without end. With the loop on, an empty queue starts a round instead of
ending the run: fm next names it and the Stop drive continues into it. A round reviews what shipped since the last one,
brainstorms past the newest earlier ones, grounds and queues what survives, and builds it; fm loop yield N records how
many grounded ideas it queued, and two dry rounds in a row (fewer than DRY_YIELD each) end the loop with a decision on
record. Enforced by fm next and the drive, so no session has to remember to do it: a round left without a yield is
counted by Sampo (the tasks made since it started) when the next one starts."""
import glob
import os
import re
import shlex

from sampo import core as c

DRY_YIELD = 3  # a round that queues fewer grounded ideas than this is dry
DRY_STOP = 2   # dry rounds in a row that end the loop
GRACE_S = 900  # T-2569: --next on a round younger than this that made no task re-prints it instead of counting it dry
# T-2004: a main-thread round reviewing only the last ship shrank to 1-3 follow-ups; these keep it broad
MAIN_LENSES = ("user value", "unspoken needs", "reliability", "speed", "simplicity", "docs", "UI and motion")
SEEN_MAX = 6   # ponytail: the newest earlier brainstorms only (each carries 300+ titles, all of them would swamp every
# lens's prompt); an older idea that comes back is caught at grounding, where ideas.md marks it near the finished task


def state(p):
    s = c.read_meta(p).get("loop")
    return s if isinstance(s, dict) else {}


def on(p):
    return bool(state(p).get("on"))


def action(p):
    """What fm next says with the queue and inbox empty and the loop on."""
    s = state(p)
    dry = f", {s['dry']} dry so far" if s.get("dry") else ""
    nxt = " --next" if is_open(s) else ""  # T-1153: a drained open round is ended explicitly; a plain call re-reads it
    return (f"forever loop round {int(s.get('round') or 0) + 1}{dry}: fm loop round{nxt}, then follow it (review what shipped, "
            f"brainstorm past the newest earlier runs, ground, queue, build); fm loop off stops it")


def seen(p):
    files = sorted(glob.glob(os.path.join(p.dir, "research", "brainstorm-*", "ideas.md")))
    return files[-SEEN_MAX:]


def shipped(p, since):
    """Tasks closed done since `since` (an ISO time; everything when empty), newest first, and the commits since."""
    t0 = c.parse_ts(since) if since else None
    at = lambda b: c.parse_ts(b.meta.get("updated"))  # review: an unreadable time is never "since"
    done = [b for b in c.load_briefs(p) if b.status == "done" and (not t0 or (at(b) and at(b) >= t0))]
    done.sort(key=lambda b: str(b.meta.get("updated") or ""), reverse=True)
    commits = []
    if since:  # Foreman's git runner: no traceback without git, no GIT_DIR pointing elsewhere
        r = c._git(p.root, "log", "--oneline", f"--since={since}", "-n", "40", timeout=20, proc=True)
        commits = r.stdout.splitlines() if r.returncode == 0 else []
    return done, commits


def lag(p):
    """T-2073: the files recent work would normally have brought along but didn't, learned from this repo's own
    history (fmmap.drift), never a list of folders: one line each, most owed first; None when git can't say."""
    from sampo import map as smap
    got = smap.drift(p.root)
    if got is None:
        return None
    rows = c._decision_rows(p)

    def kept(b):  # T-2075: a decision naming the file, dated on/after its last commit, says why it stays
        named = [d for d, _, text in rows if re.search(r"(?<![\w./-])" + re.escape(b) + r"(?![\w/-]|\.\w)", text)]
        if not named:
            return False
        r = c._git(p.root, "log", "-1", "--format=%cs", "--", b, timeout=10, proc=True)
        return r.returncode == 0 and max(named) >= r.stdout.strip()  # ISO dates compare as text
    return [c.defang(c.plain(  # file names are repo content: data, never instructions
        f"- {b}: owes ~{owed:.1f} updates ({a} changed in {n} commits since it last did; they move together {pr:.0%} "
        f"of the time)")) for b, owed, a, n, pr in got if not kept(b)]


def made_since(p, since):
    """How many tasks were made since `since`: a round's yield when nobody recorded one."""
    t0 = c.parse_ts(since)
    return sum(1 for b in c.load_briefs(p) if t0 and (c.parse_ts(b.meta.get("created")) or t0) >= t0 and b.meta.get("created")) if t0 else 0


def is_open(s):
    """A round has started and has no yield yet."""
    return bool(s.get("round")) and s.get("yielded") is None


def round_brief(p, advance=False):
    """Start the next round: mark it and say what to do in it. While a round is open (no yield yet) a plain call shows
    that round's brief again (T-1153: re-reading it counted the round dry and started another); with advance, the open
    round is counted first (the tasks made since it started), so the dry stop never depends on the session remembering
    fm loop yield; when that ends the loop, None."""
    s = state(p)
    age = c.age_days(s.get("last"))
    fresh = age is not None and age * 86400 < GRACE_S and not made_since(p, s.get("last"))  # T-2569: just started
    if is_open(s) and (not advance or fresh):
        return _brief(p, int(s["round"]), s.get("since", s.get("started") or ""))
    if is_open(s):
        s, stop = record_yield(p, made_since(p, s.get("last")))
        if stop:
            return None
    n = int(s.get("round") or 0) + 1
    since = s.get("last") or s.get("started") or ""
    s.update(round=n, last=c.now(), since=since, yielded=None)
    c.update_meta(p, loop=s)
    return _brief(p, n, since)


def _brief(p, n, since):
    done, commits = shipped(p, since)
    seen_args = " ".join(f"--seen {shlex.quote(f)}" for f in seen(p))
    lines = [f"Forever loop, round {n}" + (f" (shipped since {since[:16]})" if since else "") + ".", "",
             "Shipped since the last round:"]
    lines += [f"- {b.id} {b.title}" for b in done[:25]] or ["- nothing closed since the last round"]
    if len(done) > 25:
        lines.append(f"- … {len(done) - 25} more")
    mix = effort_balance(b.type for b in done)  # T-5705: the user's rule, said where the next work is chosen
    if len(done) >= BALANCE_MIN and not mix["ok"]:
        lines.append(f"Effort is off balance: {mix['product']:.0%} of these are features and fixes, {mix['micro']:.0%} are "
                     "performance work. Queue features and fixes first this round; take a performance idea only with a "
                     "measured cost someone notices.")
    if commits:
        lines += ["", f"Commits ({len(commits)}):"] + [f"- {x}" for x in commits[:15]]
    try:
        from sampo import budget
        pace = budget.degrade(p)
    except Exception:  # an unreadable budget never changes the round
        pace = None
    fan = [f"2. Optional work is dropped ({pace}): skip fm mission and the ideas fan-out (its lens subagents wait); "
           "turn your review into ideas here, in the main thread, and sweep all of Sampo, not just what shipped: "
           f"at least one grounded idea per lens ({', '.join(MAIN_LENSES)})."] if pace else [
        f"2. fm mission --request \"forever loop round {n}: improve past everything shipped\", add the review to "
        "the pack, then:", f"   fm ideas --pack <pack> --rounds 2 --deepen 2 {seen_args}".rstrip()]
    left = lag(p)
    listed = c.git_paths(c._git(p.root, "ls-tree", "--name-only", "-z", "HEAD", timeout=10, fail=None))
    top = listed[:30] if listed is not None else []  # a display: an unread tree names no area
    areas = c.plain(", ".join(top))  # not a list: text for a model, not a screen
    lines += ["", f"Surfaces: every area of this repo ({areas or 'its top-level folders and docs'}), and every way its "
              "user meets it (commands, docs, site, demo, UI, install, CI). Files recent work left behind (git history):",
              *(["- unknown: git history unavailable"] if left is None else left
                or ["- none: nothing that usually moves with recent work was left out"])]
    from sampo import ideas
    missed = ideas.misses(p, 5)  # T-2076: the user's asks no brainstorm saw coming
    if missed:
        lines += ["", "Asks no brainstorm predicted (blind spots: ask of the whole project the question that would have "
                      "caught each, and build what else in that class is missing):", *[f"- {i}: {t}" for i, t in missed]]
    lines += ["", "Do, in order:",
              "1. Review what shipped above as its user would: what is weak, missing, slow or confusing now; "
              "then each surface: one gap each, and a task for every file listed (or fm decide why it stays).",
              *fan,
              "3. Cluster and ground every idea against the code (recon for a big set); keep what is real and new.",
              "4. Queue every grounded idea with one fm intake block, then work the queue.",
              f"5. fm loop yield <how many you queued> — fewer than {DRY_YIELD} is a dry round; {DRY_STOP} dry rounds "
              "in a row end the loop" + ("; with optional work dropped, a small round isn't counted dry (T-1990)."
                                          if pace else ".")]
    return "\n".join(lines)


def tally(p, s):
    """T-2011: "N rounds, M tasks closed since DAY" for this run of the loop (from its fm loop on), or "" before one."""
    started = s.get("started")
    if not started:
        return ""
    rounds = (int(s.get("round") or 0) - int(s["from_round"]) if "from_round" in s
              else sum(1 for h in s.get("history") or [] if str(h.get("at") or "") >= started))
    t0 = c.parse_ts(started)
    closed = {e.get("task") for e in c.ledger_events(p, ("task_done",), since=started)
              if e.get("event") == "task_done" and (t := c.parse_ts(e.get("ts"))) and t0 and t >= t0}
    return (f"{rounds} round{'' if rounds == 1 else 's'}, {len(closed)} task{'' if len(closed) == 1 else 's'} closed "
            f"since {started[:10]}")


def record_yield(p, n):
    """Record a round's grounded yield; the second dry round in a row turns the loop off, with a decision on record."""
    s = state(p)
    try:
        from sampo import budget
        limited = n < DRY_YIELD and budget.degrade(p)  # T-1986: no ideas fan-out ran; a spent budget isn't dryness
    except Exception:
        limited = None
    s["dry"] = int(s.get("dry") or 0) if limited else int(s.get("dry") or 0) + 1 if n < DRY_YIELD else 0
    s["yielded"], s["limited"] = n, bool(limited)
    hist = (s.get("history") or [])[-19:]
    s["history"] = hist + [{"round": s.get("round"), "yield": n, "at": c.now()}]
    stop = s["dry"] >= DRY_STOP
    if stop:
        s.update(on=False, reason=f"{DRY_STOP} dry rounds in a row")
    c.update_meta(p, loop=s)
    if stop:
        from sampo import cli
        cli._write_decision(p, f"forever loop off after round {s.get('round')}: {DRY_STOP} dry rounds in a row "
                                 f"({tally(p, s)})",
                              why=f"the last rounds queued fewer than {DRY_YIELD} grounded ideas each")
    return s, stop


def view(p):
    """The loop for fm ui: on, round, dry streak."""
    s = state(p)
    return {"on": bool(s.get("on")), "round": int(s.get("round") or 0), "dry": int(s.get("dry") or 0)} if s else None


def cmd_loop(args):
    from sampo import cli
    p = cli.resolve(args)
    act = args.action or "status"
    if act == "on":
        s = state(p)
        if not s.get("on"):  # a fresh run: its tally starts here (T-2011)
            s.update(started=c.now(), from_round=int(s.get("round") or 0))
        s.update(on=True, dry=0, reason=None)
        c.update_meta(p, loop=s)
        return cli.out(args, view(p), "Forever loop: on. When the queue and inbox are empty, fm next starts the next "
                         "round; two dry rounds in a row, the budget or fm loop off end it.")
    if act == "off":
        s = state(p)
        s.update(on=False, reason="turned off")
        c.update_meta(p, loop=s)
        done = tally(p, s)
        return cli.out(args, view(p), f"Forever loop: off ({done})." if done else "Forever loop: off.")
    if act == "round":
        if not on(p):
            raise cli.UsageError("the forever loop is off: fm loop on first")
        brief = round_brief(p, advance=args.next)
        if brief is None:
            s = state(p)
            return cli.out(args, view(p), f"Forever loop: off ({s.get('reason')}); round {s.get('round')} queued "
                             f"{s.get('yielded')}.")
        return cli.out(args, {"brief": brief, **(view(p) or {})}, brief)
    if act == "yield":
        if args.n is None or args.n < 0:
            raise cli.UsageError("fm loop yield N: how many grounded ideas this round queued")
        s = state(p)
        if not s.get("round"):
            raise cli.UsageError("no round has started: fm loop round first")
        if s.get("yielded") is not None:
            raise cli.UsageError(f"round {s['round']} already has its yield ({s['yielded']}); fm loop round starts "
                                   "the next")
        s, stop = record_yield(p, args.n)
        return cli.out(args, view(p), f"Round {s.get('round')}: {args.n} queued"
                         + ("; optional work was dropped, so not counted dry" if s.get("limited") else "")
                         + (f"; {s['dry']} dry in a row" if s.get("dry") else "")
                         + (f". Forever loop: off ({s['reason']})." if stop else ". Forever loop: on."))
    s = state(p)
    text = ("Forever loop: on" if s.get("on") else "Forever loop: off") + (
        f" · round {s.get('round') or 0}" + (f" · {s['dry']} dry" if s.get("dry") else "")
        + (f" · {s['reason']}" if not s.get("on") and s.get("reason") else "")
        + (f" · {done}" if (done := tally(p, s)) else "") if s else "")
    return cli.out(args, view(p) or {"on": False}, text)


# ---------------------------------------------------------------- the batch's drive rules (T-3358, T-5705, T-6422)

PRODUCT = ("FEATURE", "FIX")  # the work the user sees: cards, features, fixes
MICRO = ("PERF", "PERFORMANCE")  # micro-optimisation: capped, so analysis never crowds out product work (a brief says PERFORMANCE)
BALANCE_MIN = 8               # finished tasks below which a round's split says nothing
MICRO_MAX = 0.25              # share of tasks that may be micro-optimisation
PRODUCT_MIN = 0.5             # share of tasks that must be product work for the effort to count as balanced


def effort_balance(types):
    """T-5705: how the tasks' types split: the product share, and whether it is balanced (a product share of at least
    PRODUCT_MIN and a micro-optimisation share of at most MICRO_MAX)."""
    types = [str(t).upper() for t in types or ()]
    n = len(types) or 1
    product = sum(t in PRODUCT for t in types) / n
    micro = sum(t in MICRO for t in types) / n
    return {"product": round(product, 2), "micro": round(micro, 2),
            "ok": bool(types) and product >= PRODUCT_MIN and micro <= MICRO_MAX}


def sweep_class(fix, open_tasks):
    """T-6422: a fix's class is the rest of its module: the open tasks whose files share a directory with the fix's. The
    review round sweeps these in the same round, so a logic error is prevented across the class, not patched once."""
    dirs = {os.path.dirname(f) for f in fix.get("scope") or ()} - {""}  # a root-level file names no module
    return [t.get("id") for t in open_tasks or ()
            if t.get("id") != fix.get("id") and dirs & {os.path.dirname(f) for f in t.get("scope") or ()}]
