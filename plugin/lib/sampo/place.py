"""T-5011 (slice of T-4324): where a capture belongs. `place_capture(p, text, type_, scope)` gives one verdict for the
text: new (a task of its own), join (a step or follow-up on an open task that covers it), merge (it is the same request
as an open task of its type), duplicate (a finished task already did it) or child (T-6495, T-5246: the open big task that
a merge, a join or a scope names, as the parent a child would go under; a model may pick it, the rule never does), with
the task it names, the reason, the backend that decided, its probability and the model's answer it got (`model`, None
when no backend answered). The capture command applies a child verdict through big fold after filing the brief.

The rule is today's word-overlap test (recall.near_tasks: the open task of this type, the open task of another type and
the done task closest in title, plus the open awake task whose scope covers a file the text names) and it answers below
BAR on purpose: models.decide (T-2485: the user's own and loopback backends first, plus the opt-in Claude escalation
below; advice that is booked for scoring) is asked among the verbs that have a task to land on, and a backend's answer
that clears the bar replaces the rule's. No backend, no answer or one under the bar leaves the rule's verdict, so the
placement is never worse than the rule and no model's failure gates a capture (models advise, proof decides). Nothing here writes a task: applying a verdict is the
caller's (T-5021).

T-5770: local first, Claude on escalation (T-6823: only while the user's claude_bench is on, each uncertain capture then costs
one Claude call; meta placement_escalate false opts a project out, and a sensitive project never sends one). When no own or loopback backend gives an answer that clears
BAR (none answered, a reply failed to parse, or the best one was under the bar: low confidence), one Claude backend (an
Anthropic profile from the registry, the cheapest family first) is asked within its own ESCALATE_TIMEOUT. A sensitive
project never escalates: its capture text stays on local backends. No Claude profile configured: no escalation."""
import time

from sampo import core as c

BAR = 0.8  # a model's answer clears it; the rule's own never does
RULE_P = {"merge": 0.7, "duplicate": 0.7, "join": 0.6, "new": 0.7}  # the rule's confidence per verdict: all under BAR
TIMEOUT = 8  # seconds: one shared budget for the local backends, with no HTTP retries
BACKENDS = 2  # at most this many backends are asked, cheapest first
TEXT = 600  # characters of the capture a model reads
TITLE = 100  # characters of a task's title a model reads
ESCALATE_TIMEOUT = 8  # seconds: the Claude escalation's own budget, so slow local backends never use it up (T-5770)

WHERE = {
    "new": "It is work no open or finished task covers: it needs a task of its own",
    "join": "It belongs on an open task that covers it, as a step or follow-up there",
    "merge": "It is the same request as an open task of its type: fold it into that task",
    "duplicate": "A finished task already did this: it is not new work",
    "child": "It belongs under a big open task that covers it: it is folded in as that task's child",
}


def _big(p, tid):
    """The brief of an open big task (XL, HUGE or GIANT) that nobody has asleep, else None: the only tasks a capture
    can become a child of (T-5246). A closed or small task is never one."""
    from sampo import triggers
    b = c.find_brief(p, tid)
    return b if b is not None and b.status in c.OPEN and b.status not in triggers._ASLEEP and c.is_big(b) else None


def _line(s, width=TITLE):
    """One plain, redacted line of outside text (a title or a capture) for a reason or a prompt."""
    return c.fit(c.plain(c.redact(" ".join(str(s or "").split()))), width)


def candidates(p, text, type_=None, scope=()):
    """{verb: (task id, title, why)} for the verbs that have a task to land on, from the rule's own tests: merge the open
    task of this type whose title nearly repeats the text, duplicate the done one that does, join the open task of
    another type that does, else the open awake task whose scope covers a file the text names (the narrowest scope, then
    the same type, the one being worked, the oldest: triggers' own order). An open big task that a merge or a join finds
    is also offered as a child (T-5246): the verdict stays the rule's, and only a model may pick the child. A done or
    dropped big task stays a duplicate or nothing."""
    from sampo import cli
    from sampo import recall
    from sampo import triggers
    same, other, done = recall.near_tasks(p, cli._title(text), cli._scope_paths(scope), type_, skip=triggers._ASLEEP)
    out = {}
    for verb, hit, why in (("merge", same, "open {id} of the same type nearly repeats it: {title}"),
                           ("duplicate", done, "done {id} nearly repeats it: {title}"),
                           ("join", other, "open {id} of another type nearly repeats it: {title}")):
        if not hit:
            continue
        out[verb] = (hit[0], hit[1], why.format(id=hit[0], title=_line(hit[1])))
        if verb != "duplicate" and "child" not in out and _big(p, hit[0]):  # T-5246: offered as its parent, never the rule's pick
            out["child"] = (hit[0], hit[1], f"open big {hit[0]} nearly repeats it, so it may take the capture as a child")
    if "join" not in out:
        paths = [x for x in triggers.named_paths(text) if triggers._project(x)]  # T-7672: no scratch or state file names a scope
        best = []
        for b in c.load_briefs(p) if paths else ():
            if b.status not in c.OPEN or b.status in triggers._ASLEEP:
                continue
            ranks = [r for r in (triggers._scope_rank(x, b.meta.get("scope")) for x in paths) if r is not None]
            if ranks and triggers.on_subject(text, b.title + " " + " ".join(a.text for a in b.acceptance())):  # T-7913
                best.append((min(ranks), b.type != type_, b.status not in ("active", "verifying"),
                             b.status not in c.RUNNABLE, c.id_num(b.id), b))
        if best:
            b = min(best, key=lambda x: x[:5])[5]
            out["join"] = (b.id, b.title, f"open {b.id} covers a file it names ({_line(paths[0], 60)}): {_line(b.title)}")
    if "join" in out:  # T-6495: an open big task takes the capture as its child (the fold, sampo big fold), the same task
        big = c.find_brief(p, out["join"][0])
        if big is not None and big.status in c.OPEN and c.is_big(big):
            out["child"] = (big.id, big.title, f"open big {big.id} takes it as a child: {_line(big.title)}")
    return out


def _rule(cands):
    """(verb, why) the word-overlap rule gives: the first verb with a task, in the order merge, duplicate, join."""
    for verb in ("merge", "duplicate", "join"):
        if verb in cands:
            return verb, cands[verb][2]
    return "new", "no open or done task shares its words or covers a file it names"


def _prompt(text, cands):
    rows = "\n".join(f"- {verb}: {tid} {_line(title)!r}" for verb, (tid, title, _) in cands.items())
    return (f"A request was captured: {_line(text, TEXT)!r}\nTasks it may belong to:\n{rows}\n"
            "Say where it goes: onto one of these tasks, or as new work.")


def claude_backends(n=1):
    """T-5770: the registry's Claude backends (is_claude), cheapest family first (haiku, sonnet, then the rest), at
    most n: the escalation when no local answer clears the bar."""
    from sampo import models
    got = [b for b in models.registry() if not b.get("local") and models.is_claude(b.get("profile"))]

    def rank(b):
        m = str((b.get("profile") or {}).get("model") or "").lower()
        return 0 if "haiku" in m else 1 if "sonnet" in m else 2
    return sorted(got, key=rank)[:n]


def escalation(p):
    """T-5770, T-6823: the Claude backends an uncertain capture of project p may ask: none until the user turned
    claude_bench on, none where meta placement_escalate is false (the project's opt-out) or the project is sensitive."""
    from sampo import models
    if p is None or not models.claude_on(p):
        return []
    meta = c.read_meta(p)
    return [] if meta.get("placement_escalate") is False or meta.get("sensitive") else claude_backends()


def _capture_owner(p, text, cands):
    """T-15180: check the full request before clipping it for the prompt, and every title sent with it.
    Unknown, stale or outside sources retain the old refusal when the loopback share is spent."""
    if p is None:
        return None
    from sampo import eco
    try:
        if eco._outside_capture_text(text):
            return None
        for tid, title in {(tid, title) for tid, title, _ in cands.values()}:
            b = c.find_brief(p, tid)
            if b is None or b.title != title or not eco._known_project_source(b) or eco._sweep_outside(b):
                return None
    except Exception:  # an unreadable candidate confers no permission
        return None
    return p


def place_capture(p, text, type_=None, scope=(), backends=None, timeout=TIMEOUT, escalate=None, *, from_file=False):
    """{where, target, reason, backend, probability, rule, model}: where is new, join, merge or duplicate, target the
    task id it names (None for new), reason one plain line saying why, backend 'rule' or the backend that decided,
    probability its number in [0, 1]; rule {where, target} is the rule's own answer, model {choice, probability,
    backend, cleared} the best model answer or None (on every path, T-6467). The rule's answer is under BAR, so the
    models are asked (backends: the user's own, or the ones given) whenever there is a task to land on; a model's
    answer counts only when it clears BAR and names a verb that has a task. Any failure of a model leaves the rule's
    verdict. escalate: the Claude backends asked when no local answer clears BAR (T-5770); None takes escalation(p)
    when backends is None, else none (a caller that names its backends names the escalation as well)."""
    text = str(text or "")  # a missing capture is empty text: the title helpers below take a str
    deadline = time.monotonic() + timeout
    cands = candidates(p, text, type_, scope)
    verb, why = _rule(cands)
    rule = {"where": verb, "target": cands[verb][0] if verb in cands else None}
    # T-6467: every return carries the rule's own answer and the best model answer (None when no model gave one), so the
    # capture-place bench scores a model in shadow and on the uncleared path too, not only when it is live
    out = {"where": verb, "target": rule["target"], "reason": why, "backend": "rule", "probability": RULE_P[verb],
           "rule": rule, "model": None}
    if not cands or not text.strip():
        return out
    from sampo import models
    choices = {v: WHERE[v] for v in ("new", *cands)}
    got = None
    try:
        bl = models.own_backends(BACKENDS) if backends is None else list(backends)
        # Filter escalation here too. Each attempt passes the project to decide for its own transport check.
        meta = c.read_meta(p) if p is not None else {}
        # T-6823 review: T-5770 asks for Claude on a failure or low confidence, so escalation is the default, by its own rule
        esc = (escalation(p) if backends is None else []) if escalate is None else list(escalate)
        if meta.get("sensitive"):
            bl, esc = [b for b in bl if b.get("local")], []  # T-5770: a sensitive capture never reaches Claude
    except Exception:  # a model is advice: a refusal, a timeout or a broken backend never costs the capture its placement
        return out
    plan = [(b, False) for b in bl or [None]] + [(b, True) for b in esc]  # no backend: one call, the rule's booked
    # --from-file (including stdin) can supply the first line with no marker left in the placement text.
    owner = _capture_owner(p, text, cands) if bl and not from_file else None
    for i, (b, up) in enumerate(plan):
        if up and got and got["cleared"]:
            break
        if up and not plan[i - 1][1]:  # T-5770: the escalation's own budget, set once when it starts
            deadline = time.monotonic() + ESCALATE_TIMEOUT
        left = deadline - time.monotonic()
        if b is not None and left <= 0:
            if up:
                break
            continue
        try:
            # T-6467: a backend is asked without the rule, so decide cannot keep the rule's booked 0.7 over a model's
            # uncleared answer; the rule rides only the no-backend call, which books the rule's answer as before
            # the prediction book gets one row per capture: the no-backend call books the rule's answer; a backend's
            # answer is booked once below, for the answer kept
            one = models.decide("capture-place", _prompt(text, cands), choices,
                                rule=None if b is not None else (lambda _: (verb, RULE_P[verb])), bar=BAR,
                                p=p if b is None else owner, defer_booking=b is not None,
                                backends=[] if b is None else [b],
                                timeout=left if b else timeout)
        except Exception:  # one backend's failure keeps the answers the others gave
            continue
        # the no-backend call books the rule's own answer as backend 'rule': that is not a model's, so it is not kept
        if b is not None and time.monotonic() >= deadline:  # a late backend cannot change where a request lands
            continue
        if one and one["backend"] != "rule" and (not got or one["probability"] > got["probability"] or one["cleared"]):
            got = one
        if got and got["cleared"]:
            break
    if got is None:  # no model gave a usable answer: the rule's verdict stands
        return out
    if p is not None:  # T-2485: the kept model answer is booked once, as the single decide call booked it
        try:
            models._booked(p, "capture-place", got, got.get("tried") or [], got["cleared"])
        except Exception:  # a full or read-only book loses the row, never the placement
            pass
    pr = round(float(got["probability"]), 3)
    model = {"choice": got["choice"], "probability": pr, "backend": got["backend"], "cleared": bool(got["cleared"])}
    out["model"] = model
    if not got["cleared"]:
        out["reason"] = f"{why} (a model said {got['choice']} at {pr:.0%}, under the {BAR:.0%} bar)"
        return out
    pick = got["choice"]  # models.decide returns only a listed choice
    if not models.live(p, "capture-place"):  # the user's rule: a model replaces its path only after an exam shows it beats it
        out["reason"] = f"{why} (shadow: a model said {pick} at {pr:.0%}; it is not yet proven live)"
        return out
    note = f"{got['backend']} read it as {pick} at {pr:.0%}"
    return {"where": pick, "target": cands[pick][0] if pick in cands else None,
            "reason": f"{note}: {cands[pick][2]}" if pick in cands else
            f"{note}: the tasks the rule found are not the same work ({why})",
            "backend": got["backend"], "probability": pr, "rule": rule, "model": model}
