"""T-5121 (slice of T-4315, the steward): the training rows each steward head learns from, labelled by what actually
happened instead of by a guess. rows(p, use) gives (text, label, at, project) for one use:

  intake-type  the request's words (work labels removed, jeffexport.untagged) labelled with the type the task closed as
               (task_done's type; the type it was filed as when no close row has it)
  intake-tier  the same words labelled S, M or L from the size that shipped: task_done's changed count through
               jeffexport.tier_of, else the scope count (no close row has one), else the tier it was filed at, last
  lead-triage  a finder's lead (a task tagged finder=) labelled real when it closed done and was not reverted, noise
               when it was dropped or reverted: find.precision's fate rule, so a label never disagrees with the precision
  audit-LENS   a task's text under its lens, labelled hit when the audit result reads as a find or a fix by cost.is_hit
               (the cost.yields rule), miss otherwise; rows(p, "audit-LENS", lens=...) keeps one lens
  dedupe       a task dropped as a duplicate or folded into another task. A batch by itself is no duplicate. A capture
               kept with --anyway against the title rule is "different".
               For a matching pair, the label is same and the two texts are joined by " || "

Models advise, proof decides: this reads the ledger, the briefs and the revert scan (lead-triage's outcomes cache) and
writes no ledger or brief row. Bounded: each text clipped to CAP characters, the newest MAX_ROWS rows per use; the
ledger is read whole, archives included, so an old close is never missed. A project with
no closed work gives no rows. Every row carries its ISO time, so a head can split train from test by time."""
import os
import re

from sampo import core as c

USES = ("intake-type", "intake-tier", "lead-triage", "audit-LENS", "dedupe")
KINDS = ("task_done", "task_drop", "task_done_in", "audit")
MAX_ROWS = 5000      # rows per use, the newest kept
CAP = 2000           # characters of one text (a pasted log is clipped, not read whole)
HALF = (CAP - 4) // 2  # each text of a joined pair ("A || B" is four more characters)
# A comparison like "same as last sprint" says nothing about another task.
_DUP = re.compile(r"\b(?:dup(?:licate)?s?|same\s+as(?=[\s:]+T-\d{3,}\b))\b", re.I)
_DUP_TARGET = re.compile(r"\b(?:dup(?:licate)?s?(?:\s+of)?|same\s+as)\b[\s:]+(T-\d{3,})\b", re.I)
_DENIAL = (r"\b(?:not|never|no(?!\s+(?:doubt|question)\b)|cannot|"
           r"(?:is|are|was|were|ca|do|does|did|wo|would|should)n['’]?t)\b")
_NOT_DUP = re.compile(_DENIAL + r"[^.;,:]{0,12}?" + _DUP.pattern, re.I)
# The article may precede a modifier ("not a real fold") or follow it ("not really a fold").
_ARTICLE = r"(?:(?:a|an|the)\s+)?"
_FOLD = re.compile(r"(?P<denial>" + _DENIAL + r"\s+" + _ARTICLE + r"(?:[\w-]+\s+)?" + _ARTICLE + r")?"
                   r"\b(?:fold(?:s|ed)?|covered|subsumed|done (?:in|by)|supersede[sd]?)\b", re.I)
_TID = re.compile(r"\bT-\d{3,}\b")                                # a task id in a reason names the host
_QUOTE = re.compile(r"(?m)^>\s?")                                 # the brief quotes the raw request


def _clip(s, n=CAP):
    return " ".join(str(s or "").split())[:n]


def _body(b):
    """The request's words with the user's tag cut; the title when no request was kept."""
    from sampo import jeffexport
    text = _clip(_QUOTE.sub("", b.section("Raw request")) or b.title)
    return _clip(jeffexport.untagged(text))


def _full(b):
    """The task's title and request words: what a lead, an audit or a duplicate says about its subject."""
    body, title = _body(b), _clip(b.title)
    return _clip(f"{title} {body}") if body and body != title else (body or title)


def _data(e):
    """An event's data as a dict: a hand-edited row whose data is a string or a list reads as no data, never raises."""
    d = e.get("data")
    return d if isinstance(d, dict) else {}


def _in_repo(p):
    """Whether the project is a git checkout at all: outside one no commit can be reverted, so no revert is known."""
    return os.path.exists(os.path.join(p.root, ".git"))


def _int(n):
    """A file count is a whole number. Strings, flags and fractions carry no size signal."""
    if isinstance(n, float) and n.is_integer():
        n = int(n)
    return n if type(n) is int and n > 0 else 0


def _tier(b, close):
    """S, M or L from the shipped size: the changed count task_done logged, else the scope count (the planned one it
    logged, else the brief's scope); the tier the task was filed at only when none of those counts a file. A filed
    XL, HUGE or GIANT reads L, the largest label there is; anything else reads no tier."""
    from sampo import jeffexport
    for n in (close.get("changed"), close.get("planned"), len(b.meta.get("scope") or [])):
        if t := jeffexport.tier_of(_int(n)):
            return t
    t = c.canonical_tier(b.tier)
    return t if t in c.TIERS[:3] else ("L" if t in c.BIG_TIERS else None)  # core.TIERS: S, M, L first


def _last(events, *kinds):
    """{task id: that task's newest event of kind}: a reopened and re-closed task counts its last close."""
    out = {}
    for e in events:
        task = e.get("task")
        if e.get("event") in kinds and isinstance(task, str) and task:  # a hand-edited list or dict task is no key
            out[task] = e
    return out


def _context(p, errors=None):
    """(briefs by id, ledger events of KINDS oldest first, archives included): the reads every use shares."""
    briefs = {b.id: b for b in c.load_briefs(p, include_archive=True, errors=errors)}
    return briefs, c.ledger_events(p, KINDS)


def _closed(p, briefs, events):
    """(text, type, tier, at) for each task that closed: done here, or done in a host (no close row of its own)."""
    closed = _last(events, "task_done", "task_done_in")
    out = []
    for b in briefs.values():
        if b.status != "done":
            continue
        ev = closed.get(b.id) or {}
        data = _data(ev)
        if not (text := _body(b)):
            continue
        at = str(ev.get("ts") or "") or str(_done_at(b))
        out.append((text, str(data.get("type") or b.type or ""), _tier(b, data), at))
    return out


def _done_at(b):
    from sampo import outcomes
    return outcomes.done_at(b) or str(b.meta.get("created") or "")


def _intake(p, briefs, events, use):
    rows = []
    for text, typ, tier, at in _closed(p, briefs, events):
        label = typ if use == "intake-type" else tier
        if label:
            rows.append((text, label, at, p.slug))
    return rows


def _triage(p, briefs, events, facts=None):
    from sampo import outcomes
    dropped = _last(events, "task_drop")
    done = [b for b in briefs.values() if b.status == "done" and b.meta.get("finder")]
    fate = outcomes.outcomes(p, strict=True) if done else {}  # None: git could not say what was reverted
    if fate is None and done and not _in_repo(p):
        fate = {}  # outside a git checkout no commit exists to revert: nothing reverted is a fact here
    rows = []
    for b in briefs.values():
        if not b.meta.get("finder") or b.status not in c.CLOSED:
            continue
        if b.status == "done":
            if fate is None:  # ponytail: inside a repo whose revert scan failed, a done lead gets no row; its fate is not guessed
                continue
            label = "noise" if fate.get(b.id, {}).get("fate") == "reverted" else "real"
            at = str(_done_at(b) or "")
        else:
            label = "noise"
            at = str((dropped.get(b.id) or {}).get("ts") or _done_at(b) or "")
        rows.append((_full(b), label, at, p.slug))
        if facts is not None:
            facts[rows[-1][0]] = str(b.meta["finder"])
    return rows


def _hit(result):
    """cost.yields' hit rule: the one cost.is_hit, so the labels and the yields report read the same rule (each over its
    own ledger window)."""
    from sampo.cost import is_hit
    return is_hit(result)


def _audit(p, briefs, events, lens, skipped=None):
    rows = []
    for e in events:
        if e.get("event") != "audit":
            continue
        d = _data(e)
        tid = e.get("task")
        b = briefs.get(tid) if isinstance(tid, str) else None  # a hand-edited non-string task names no brief
        if not d.get("lens") or (lens is not None and d["lens"] != lens):
            continue
        if b is None:
            if skipped is not None:
                skipped["audit-LENS"] = skipped.get("audit-LENS", 0) + 1
            continue
        label = "hit" if _hit(d.get("result")) else "miss"
        rows.append((_clip(f"{d['lens']}: {_full(b)}"), label, str(e.get("ts") or ""), p.slug))
    return rows


def _named_dup(e):
    """Whether a drop's reason names a duplicate ("duplicate of T-0101"), not one that denies it."""
    reason = _data(e).get("reason")
    return isinstance(reason, str) and bool(_DUP.search(reason)) and not _NOT_DUP.search(reason)


def _folded(e):
    """A host may close distinct batch members. Learn only a legacy bare fold or a stated positive."""
    reason = _data(e).get("reason")
    if reason is not None and not isinstance(reason, str):
        return False
    if not reason or not reason.strip() or _named_dup(e):
        return True
    return any(not m["denial"] for m in _FOLD.finditer(reason))


def _dedupe(p, briefs, events, facts=None):
    """A task done in its host, and a task whose newest drop names a duplicate while it is still dropped: each is one
    row, the two texts joined when the host is known (else its own text alone); a task folded twice counts its newest
    fold only (_last). T-4315: a capture the title rule called a duplicate and its author kept (--anyway) is the other
    label, "different": without one no exam of this head could tell a judge from a constant."""
    rows = []
    for r in c.tail_jsonl(os.path.join(p.dir, "shadow.jsonl"), MAX_ROWS):
        if isinstance(r, dict) and r.get("use") == "dedupe" and r.get("path") == "different" and " || " in str(r.get("input")):
            rows.append((_clip(r["input"]), "different", str(r.get("at") or ""), p.slug))
            if facts is not None:
                facts[rows[-1][0]] = tuple(str(r["input"]).split(" || ", 1))
    # T-14296: the last outcome across all three kinds wins. A later ordinary
    # close or non-duplicate drop also cancels a stale positive.
    for tid, e in _last(events, "task_done_in", "task_drop", "task_done").items():
        b, d = briefs.get(tid), _data(e)
        if b is None:
            continue
        if e["event"] == "task_done_in" and b.status == "done" and _folded(e):
            hid = d.get("host")  # a hand-edited list or dict host is no key (briefs.get would raise TypeError)
            host = briefs.get(hid) if isinstance(hid, str) else None
        elif e["event"] == "task_drop" and b.status == "dropped" and _named_dup(e):
            # A bulk review names its own ticket before "dup of T-…". Bind the label to the
            # stated target. Preserve single-reference legacy reasons and text-only examples.
            reason = d["reason"]
            ids = {t.upper() for t in _DUP_TARGET.findall(reason)} or (set(_TID.findall(reason)) - {tid})
            if len(ids) > 1 or tid in ids:
                continue
            host = briefs.get(next(iter(ids))) if ids else None
        else:
            continue
        # each text keeps half of CAP, so a long folded task cannot clip its host's text away
        text = _full(b) if host is None else f"{_clip(_full(b), HALF)} || {_clip(_full(host), HALF)}"
        rows.append((text, "same", str(e.get("ts") or ""), p.slug))
        if facts is not None and host is not None:
            facts[text] = (b.title, host.title)
    return rows


def rows(p, use, lens=None, *, skipped=None):
    """[(text, label, at, project)] for one use of USES, oldest first, the newest MAX_ROWS. lens (audit-LENS only)
    keeps that lens's rows. An optional skipped dict counts matching audits without a readable brief.
    An unknown use is a ValueError."""
    if use not in USES:
        raise ValueError(f"unknown steward label use {use!r}: one of {', '.join(USES)}")
    return _rows(p, use, lens, *_context(p), skipped=skipped)


def _rows(p, use, lens, briefs, events, *, skipped=None, facts=None):
    """rows() on reads already made. T-4315: a facts dict gets, by a row's text, what the rule its head would replace
    decides on: a lead's finder, a pair's two titles."""
    if use in ("intake-type", "intake-tier"):
        out = _intake(p, briefs, events, use)
    elif use == "lead-triage":
        out = _triage(p, briefs, events, facts)
    elif use == "audit-LENS":
        out = _audit(p, briefs, events, lens, skipped)
    else:
        out = _dedupe(p, briefs, events, facts)
    out = [r for r in out if r[2]]  # every row carries its time: a close with none at all is no row
    out.sort(key=lambda r: r[2])
    return out[-MAX_ROWS:]


def run(p, args=None, *, errors=None, skipped=None):
    """{use: {label: rows}} over the uses args.use names (all of them when unset). Each use's counts, nothing else:
    the rows themselves come from rows(p, use)."""
    from sampo.cli import UsageError
    use = getattr(args, "use", None)
    want = USES if use in (None, "all") else (use,)
    if any(u not in USES for u in want):
        raise UsageError(f"--use wants one of {', '.join(USES)} or all, got {use!r}")
    counts = {}
    briefs, events = _context(p, errors=errors)
    for u in want:
        tally = {}
        for _, label, _, _ in _rows(p, u, getattr(args, "lens", None), briefs, events, skipped=skipped):
            tally[label] = tally.get(label, 0) + 1
        counts[u] = dict(sorted(tally.items()))
    return counts


def cmd_labels(args):
    """`sampo steward labels`: the rows each use would train on, counted per label."""
    from sampo import cli
    p = cli.resolve(args)
    errors, skipped = [], {}
    counts = run(p, args, errors=errors, skipped=skipped)
    text = "\n".join(f"  {u:<12} {sum(cnt.values())} row(s)" + (": " + ", ".join(f"{k} {v}" for k, v in cnt.items())
                                                              if cnt else "")
                     for u, cnt in counts.items())
    data = {"uses": counts}
    if errors:
        data["unreadable"] = len(errors)
        text += f"\nSkipped {len(errors)} unreadable brief(s)."
    if skipped:
        data["skipped"] = skipped
        text += f"\nSkipped {skipped['audit-LENS']} audit(s) without a readable task brief."
    cli.out(args, data, "steward labels:\n" + text)
