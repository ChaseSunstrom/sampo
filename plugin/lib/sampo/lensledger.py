"""T-8179: the lens false-positive ledger. Each reviewer finding a debate refutes is recorded as a `finding` event
with its lens, its class and verdict (`sampo task finding ID LENS rejected TEXT --class CLASS`). A lens whose
confirmed share falls under the precision bar, with at least the minimum count of verdicts, is flagged "retune"
(under the bar) or "cut" (under half of it): the action the report recommends. The flag is report-only: nothing is
retuned or cut, no finding is changed and no lens prompt is edited.

T-12185: a CONFIRMED finding counts as confirmed only with the reproducing command that failed on the diff (its event
carries a command and a failure that reached its check). Any other confirmed verdict, older events without a command included, is a
hypothesis: it is no confirmation, and it stays in the verdict count, so precision counts only reproduced ones."""
from sampo import core as c

MIN_N, BAR = 10, 0.5  # a lens needs this many verdicts before it can be flagged; precision under BAR is flagged
VERDICTS = ("confirmed", "rejected", "hypothesis")  # the ledger's word for each judged finding (T-12185)


def verdict_of(d):
    """T-12185: apply the same evidence rule at submission and when reading old events.
    Older records can lack the output summary. A summary that contradicts the exit cannot prove a finding."""
    v = d.get("verdict")
    if v != "confirmed":
        return v
    run, code, result = d.get("run"), d.get("exit"), d.get("result", "")
    if not isinstance(run, str) or not run.strip() or type(code) is not int or not 0 < code <= 255:
        return "hypothesis"
    if code in (124, 126, 127) or not isinstance(result, str):
        return "hypothesis"  # timeout, could not execute, or missing command
    if (c.result_exit(result[:48]) not in (None, code) or c.NEVER_RAN in result or "(test fixture error)" in result
            or c._NO_TEST.search(result)):
        return "hypothesis"
    return "confirmed"


def tally(p):
    """{lens: {"confirmed": n, "rejected": n, "hypothesis": n, "classes": {class: [confirmed, rejected, hypothesis]}}}
    over every recorded finding."""
    out = {}
    for e in c.ledger_tail(p, 50000, kinds=("finding",)):
        d = e.get("data") or {}
        verdict = verdict_of(d)
        if e.get("event") != "finding" or not d.get("lens") or verdict not in VERDICTS:
            continue
        r = out.setdefault(d["lens"], {"confirmed": 0, "rejected": 0, "hypothesis": 0, "classes": {}})
        r[verdict] += 1
        k = str(d.get("class") or "")
        cl = r["classes"].setdefault(k, [0, 0, 0])
        cl[VERDICTS.index(verdict)] += 1
    return out


def flags(p, min_n=MIN_N, bar=BAR):
    """{lens: {"verdict": "cut" or "retune", "precision": share confirmed, "n": verdicts, "class": the class with the most
    rejections}} for each lens with at least min_n verdicts whose precision is under bar: cut when under half the bar,
    retune otherwise. The recommended action only: nothing is retuned or cut here. Verdicts are confirmed, rejected
    and hypothesis (T-12185: an unreproduced confirmation is a hypothesis: it lowers precision, never confirms)."""
    out = {}
    for lens, r in tally(p).items():
        n = r["confirmed"] + r["rejected"] + r["hypothesis"]
        if n < min_n:
            continue
        prec = r["confirmed"] / n
        if prec < bar:
            worst = max(sorted(r["classes"].items()), key=lambda kv: kv[1][1])[0]  # most rejected; ties by name
            out[lens] = {"verdict": "cut" if prec < bar / 2 else "retune", "precision": round(prec, 2), "n": n,
                         "class": worst}
    return out


# ---------------------------------------------------------------- T-12188: acting on a flag (cut or retune, reverted by one command)

ACTION_KIND = "lens_action"  # one event per act or revert: data {"lens", "action": cut | retune | revert, "why"}
ACTIONS = ("cut", "retune")
EXPIRY_DAYS = 14  # an action lapses this long after it was taken: the next plan runs the lens in full again
SLOTS = 4  # a cut lens runs only on the lanes whose task id hashes to slot 0 of this many (the other lanes skip it)
NEVER_CUT = ("adversary",)  # the security reader: no precision flag takes it out of a plan (lensyield.NEVER_SKIPPED)


def _events(p):
    return c.ledger_tail(p, 50000, kinds=(ACTION_KIND,))


def act(p, lens, action, why=""):
    """Record that a lens is cut or retuned (sampo lens act). Nothing else changes: the plan reads actions(p). Refuses a
    lens name that no review runs under, and a cut on the adversary lens (the security reader is never cut, cut_on)."""
    if action not in ACTIONS:
        raise ValueError(f"lens action must be one of {', '.join(ACTIONS)}, not {action!r}")
    if lens not in c.AUDIT_LENSES:
        raise ValueError(f"unknown lens {lens!r}: one of {', '.join(c.AUDIT_LENSES)}")
    if action == "cut" and lens in NEVER_CUT:
        raise ValueError(f"the {lens} lens is never cut: it is read on every lane")
    # F9 (T-12188): a cut is for a lens the precision ledger flags for one; any agent could cut a lens it never flagged
    if action == "cut" and flags(p).get(lens, {}).get("verdict") != "cut":
        raise ValueError(f"the precision ledger does not flag {lens} for a cut (sampo lens show): nothing was recorded")
    c.log_event(p, ACTION_KIND, data={"lens": lens, "action": action, "why": str(why or "")[:200]})
    return {"lens": lens, "action": action}


def revert(p, lens=None):
    """Undo the action on one lens, or on every lens when lens is None or "*" (sampo lens revert [LENS]): records the undo,
    so the ledger keeps the history. Returns the lenses whose action it cleared."""
    lens = None if lens in (None, "", "*") else lens
    live = actions(p)
    cleared = sorted(live) if lens is None else ([lens] if lens in live else [])
    c.log_event(p, ACTION_KIND, data={"lens": lens or "*", "action": "revert", "why": ""})
    return cleared


def actions(p, now=None):
    """{lens: {"action": cut | retune, "ts": when it was taken}} for each lens whose latest event is an unreverted action
    no older than EXPIRY_DAYS. The latest event per lens wins: a later act replaces an earlier one, a revert clears it."""
    state = {}
    for e in _events(p):
        d = e.get("data") or {}
        lens, action = str(d.get("lens") or ""), d.get("action")
        if action == "revert":
            if lens == "*":
                state.clear()
            else:
                state.pop(lens, None)
        elif action in ACTIONS and lens:
            state[lens] = {"action": action, "ts": str(e.get("ts") or "")}
    out = {}
    for lens, rec in state.items():
        age = c.age_days(rec["ts"]) if now is None else (now - c.parse_ts(rec["ts"])).total_seconds() / 86400
        if age is not None and age <= EXPIRY_DAYS:
            out[lens] = rec
    return out


def slot(task_id):
    """The lane's slot of SLOTS, from its task id: stable across re-reviews, so a cut lens always runs on the same lanes."""
    import hashlib
    return int(hashlib.sha256(str(task_id).encode()).hexdigest(), 16) % SLOTS


def cut_on(p, task_id):
    """The lenses a plan takes out for this lane: every active cut except on slot 0 (the lanes that keep it), never the
    adversary lens. Empty when no cut is active."""
    if slot(task_id) == 0:
        return set()
    return {x for x, r in actions(p).items() if r["action"] == "cut" and x not in NEVER_CUT}


def retune_note(p):
    """The review-brief lines for each active retune (appended to the pilot's note): the lens's recent precision and the
    class its findings were most often rejected in, read from flags(p). Empty when no retune is active."""
    live = actions(p)
    retuned = sorted(x for x, r in live.items() if r["action"] == "retune")
    if not retuned:
        return ""  # the common case: no ledger scan for the flag figures on every review
    fl = flags(p)
    lines = []
    for lens in retuned:
        f = fl.get(lens) or {}
        detail = f" (precision {f['precision']} over {f['n']} verdicts; most rejected class: {f['class'] or 'none'})" if f else ""
        lines.append(f"Lens {lens} is being retuned for precision{detail}: report a finding only with the line and the reason "
                     "it fails, and say so when unsure.")
    return "\n".join(lines)
