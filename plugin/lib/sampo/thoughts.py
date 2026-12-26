"""T-4169: the agent thinks the problem through before the user has to. The steer meter (steermeter.py) books every
avoidable steer under a root R1..R8 (plugin/data/steer-roots.json); plugin/data/thoughts.json holds one short, generic
question per root at four moments: a request arrives (the prompt hook), a task finishes (fm task finish/auto), a stop
with open work (the Stop hook's idle message) and a decision (fm decide). `line` shows the questions of the (at most
two) roots with the most avoidable steers in the project's rows, and the machine's rows while the project has fewer than
MIN_ROWS read in the window; with no rows it is the file's fixed default order. A root with no data and no default is
never asked. Each showing writes a `thought` ledger event (moment, root), and `learn` reads the rate before and after
a root's first showing (the meter's own two-proportion test): a root whose rate did not fall after MIN_FIRINGS showings
is marked in thoughts-marks.json and its question gives its place to the next. `sampo thoughts` reports it.
No model is called anywhere here: the rows and the ledger decide, never a model's opinion."""
import json
import os
import re

from sampo import core as c

MOMENTS = ("request", "finish", "idle", "decide")
LEAD = "Think it through. "  # a thought line starts with this; the prompt hook's own line starts with "Sampo: "
MAX_QUESTIONS = 2           # questions in one line
MAX_LINE = 300              # characters in one line
MIN_ROWS = 20               # read rows the project needs in the window before its own rows alone say which roots cost most
WINDOW_D = 30               # days of rows that count, and the span of the "before" a first showing is read against
MIN_FIRINGS = 5             # showings of one root before its rate is judged
MIN_AFTER = 5               # messages read after the first showing before a rate is judged
MAX_LINES = 12              # a message of more lines than this is a pasted log or a document, not a request (unless intake read it)
MARKS = "thoughts-marks.json"
WEIGHTS = "thoughts-weights.json"
WEIGHTS_TTL = 86400         # seconds a written count stands when no meter pass rewrites it
DATA = os.path.normpath(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "data", "thoughts.json"))
_CHAT = c.lazy(r"(?i)^\W*(yes|yeah|yep|yup|ok|okay|thanks|thank you|thx|great|good|nice|cool|perfect|awesome|hello|hi|hey|"
               r"sure|no|nope|lgtm|looks good|sounds good|got it|i see)\b")


def data():
    """The questions file as written: {"default": [root...], "prefix": {moment: text}, "questions": {root: {moment: text}}}.
    {} when it can't be read (no question is then shown)."""
    try:
        with open(DATA, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _questions(d):
    q = d.get("questions") if isinstance(d, dict) else None
    return {r: {m: t for m, t in ms.items() if isinstance(t, str) and t.strip()}
            for r, ms in q.items() if isinstance(r, str) and isinstance(ms, dict)} if isinstance(q, dict) else {}


def _default(d):
    v = d.get("default") if isinstance(d, dict) else None
    return [r for r in v if isinstance(r, str)] if isinstance(v, list) else []


def marks(p):
    """The roots marked as not helping, from the marks file; empty when there is none or it is torn."""
    try:
        with open(os.path.join(p.dir, MARKS), encoding="utf-8") as f:
            m = json.load(f).get("marked")
        return [r for r in m if isinstance(r, str)] if isinstance(m, list) else []
    except (OSError, ValueError, AttributeError):
        return []


def _counts(p):
    """_read_counts through one small file, so the prompt path reads no steer book: the steer meter's pass rewrites it
    (safe_learn), and a missing, torn or WEIGHTS_TTL-old one is read from the books again."""
    try:
        with open(os.path.join(p.dir, WEIGHTS), encoding="utf-8") as f:
            w = json.load(f)
        if w["at"] >= c.iso(c.clock().timestamp() - WEIGHTS_TTL):
            return {r: int(n) for r, n in w["counts"].items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return _write_counts(p)


def _write_counts(p):
    n = _read_counts(p)
    try:
        c.write_atomic(os.path.join(p.dir, WEIGHTS), json.dumps({"at": c.now(), "counts": n}))
    except OSError:  # a folder that can't be written still gives the counts
        pass
    return n


def _read_counts(p):
    """{root: avoidable steers read in the last WINDOW_D days}: this project's rows, or every project's while this one has
    fewer than MIN_ROWS read in the window."""
    from sampo import steermeter as sm
    since = c.iso(c.clock().timestamp() - WINDOW_D * 86400)

    def mine(q):
        return [r for r in sm.read_rows(sm.rows(q)) if r["at"] >= since]
    got = mine(p)
    if len(got) < MIN_ROWS:
        got = []
        for q, _ in c.all_projects():
            try:
                got += mine(q)
            except Exception:  # one project's torn book never hides the others'
                continue
    n = {}
    for r in got:
        if r["avoidable"] and isinstance(r.get("root"), str):
            n[r["root"]] = n.get(r["root"], 0) + 1
    return n


def pick(p, moment):
    """[(root, question)] for this moment, at most MAX_QUESTIONS: the roots with the most avoidable steers first (a tie
    by the default order), then the default order's roots to fill; a root with no question at this moment, or marked, is
    skipped, and one with neither data nor a place in the default order is never asked."""
    d = data()
    qs = _questions(d)
    have = {r for r, ms in qs.items() if moment in ms}
    if not have:
        return []
    try:
        n = _counts(p)
    except Exception:
        n = {}
    gone = set(marks(p))
    order = _default(d)
    rank = {r: i for i, r in enumerate(order)}
    got = sorted((r for r in have if n.get(r) and r not in gone), key=lambda r: (-n[r], rank.get(r, len(rank)), r))[:MAX_QUESTIONS]
    for r in order:
        if len(got) >= MAX_QUESTIONS:
            break
        if r in have and r not in got and r not in gone:
            got.append(r)
    return [(r, qs[r][moment]) for r in got]


def line(p, moment, session=None, fire=True):
    """The thought line for a moment ('' when there is no question for it or anything fails): LEAD, the moment's prefix and
    its questions, cut to MAX_LINE. fire: each root shown writes a `thought` ledger event; a ledger that can't be written
    still gives the line (a best-effort row, never a held hook)."""
    try:
        got = pick(p, moment)
        if not got:
            return ""
        pre = data().get("prefix")
        pre = pre.get(moment) if isinstance(pre, dict) else None
        text = c.fit(c.plain(c.redact(LEAD + (pre.strip() + " " if isinstance(pre, str) and pre.strip() else "")
                                      + " ".join(q for _, q in got))), MAX_LINE)
    except Exception:
        return ""
    if fire:
        for root, _ in got:
            try:
                c.log_event(p, "thought", data={"moment": moment, "root": root}, session=session, wait=False)
            except Exception:
                pass
    return text


def is_request(text, items=False, urge=False):
    """Whether a typed message asks for work: intake read items in it, or it names a work verb, or it is plain words (six or
    more, no question mark). Never an urge or a correction (urge: the caller's read), chat, a question, a slash command, an
    empty message or a pasted log (a long message intake read no item in). Heuristic words only, no model."""
    t = (text or "").strip()
    if not t or urge or t.startswith("/"):
        return False
    if items:
        return True
    if len(t.splitlines()) > MAX_LINES or _CHAT.match(t) or t.endswith("?"):
        return False
    return c.is_work_request(t) or len(t.split()) >= 6


# ---------------------------------------------------------------- measure

def _stats(p):
    """{root: {"firings", "first", "before", "after", "diff", "p"}} for each root that was shown: the avoidable steers of
    that root among the messages read in the WINDOW_D days before its first showing, and since it (the meter's counts and
    two-proportion test)."""
    from sampo import steermeter as sm
    seen = {}
    for e in c.ledger_events(p, kinds=["thought"]):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if isinstance(d.get("root"), str) and isinstance(e.get("ts"), str):
            n, first = seen.get(d["root"], (0, e["ts"]))
            seen[d["root"]] = (n + 1, min(first, e["ts"]))
    rs = sm.rows(p)
    out = {}
    for root, (n, first) in sorted(seen.items()):
        t = sm._epoch(first)
        if t is None:
            continue
        b = sm.rate(p, c.iso(t - WINDOW_D * 86400), first, root=root, _rows=rs)
        a = sm.rate(p, first, None, root=root, _rows=rs)
        cmp = sm.compare(b, a)
        out[root] = {"firings": n, "first": first,
                     "before": {"avoidable": b[0], "read": b[1], "per100": cmp["before"]},
                     "after": {"avoidable": a[0], "read": a[1], "per100": cmp["after"]},
                     "diff": cmp["diff"], "p": cmp["p"]}
    return out


def _not_helping(s):
    """A root shown MIN_FIRINGS times whose rate did not fall: messages were read before and (MIN_AFTER or more) after,
    and the avoidable rate after is not under the rate before (a rate of nothing both times has nothing to fall)."""
    return s["firings"] >= MIN_FIRINGS and s["before"]["read"] > 0 and s["after"]["read"] >= MIN_AFTER \
        and s["after"]["avoidable"] > 0 and s["diff"] is not None and s["diff"] >= 0


def learn(p):
    """Read each shown root's rate before and after its first showing, write the roots that did not fall to the marks file
    (a mark is lifted here, when the rate falls later) and return them, sorted."""
    marked = sorted(r for r, s in _stats(p).items() if _not_helping(s))
    if marked != sorted(marks(p)):
        c.write_atomic(os.path.join(p.dir, MARKS), json.dumps({"at": c.now(), "marked": marked}))
    return marked


def safe_learn(p):
    """learn for the steer meter's pass, after the counts the questions are picked by are rewritten: a failure is logged
    where the hooks' errors go and never stops the meter."""
    try:
        _write_counts(p)
        return learn(p)
    except Exception:
        import traceback
        try:
            path = os.path.join(c.state_dir(), "logs", "hooks.log")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            c.append_line(path, f"{c.now()} thoughts.learn {c.redact(traceback.format_exc()).rstrip()}\n")
        except OSError:
            pass
        return []


def report(p):
    """{"roots": {root: {"firings", "first", "before", "after", "diff", "p", "marked"}}, "marked": [roots in force]}."""
    gone = marks(p)
    return {"roots": {r: dict(s, marked=r in gone) for r, s in _stats(p).items()}, "marked": sorted(gone)}


def cmd_thoughts(args):
    from sampo import cli
    from sampo import steermeter as sm
    p = cli.resolve(args)
    rep = report(p)
    names = sm.roots()
    lines = []
    for r, s in rep["roots"].items():
        b, a = s["before"], s["after"]
        lines.append(f"{r} {names.get(r, {}).get('name', r)}: {s['firings']} firings since {s['first'][:10]}; avoidable "
                     f"{b['avoidable']} of {b['read']} before, {a['avoidable']} of {a['read']} after"
                     + (f" ({s['diff']:+} per 100, p {s['p']})" if s["diff"] is not None else " (no rate yet)")
                     + ("; did not fall, its question is rotated out" if s["marked"] else ""))
    cli.out(args, rep, "\n".join(lines) if lines else "No thought has been shown yet (a question shows at a request, a finish, "
            "an idle stop and a decision).")
