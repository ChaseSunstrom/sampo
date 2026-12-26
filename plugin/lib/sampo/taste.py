"""T-1537: the taste ledger for looks (plugin/skills/library/cards/looks). It learns only from what the user says or
does: a look kept, reverted or met with 'not like that', twelve A-or-B calibration answers, and the local files the
user names (read-only, capped, never the network). It ranks the looks by it; the directions skill drafts from the top.
Stored in Sampo's state (state/taste/looks.json), one file for every project: taste is the user's. Stdlib only."""
import datetime
import errno
import json
import math
import os
import random
import re
import stat
import subprocess
import sys
import time

from sampo import core as c

LOOKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(os.path.dirname(__file__)))), "skills", "library", "cards", "looks")
WEIGHTS = {"kept": 3, "reverted": -3, "not": -2, "learned": 1}  # a calibration pick is +1, the other look -1
LEARNED_CAP = 3  # a look's learned score at most: a glob of files never outweighs one look the user kept
VERBS = ("rank", "keep", "revert", "not", "calibrate", "learn", "tournament", "opposite", "book", "roll", "bisect",
         "seance", "history")
KEEP_DAYS = 7  # T-1672: a look DESIGN.md named this long is kept; replaced sooner, reverted
HISTORY_MAX = 200  # T-1672: the DESIGN.md versions fm looks history reads at most
HISTORY_SECONDS = 60  # T-1672: all of fm looks history's git calls together
_LOOK = re.compile(r"\blook-[a-z][a-z-]*")
SIZES = (2, 4, 8)  # T-1536: a taste duel, a four-look tournament, eight
PAIRS = 12
EVENTS_KEEP = 500  # learned go first, then the oldest; ponytail: a cap, not decay; weigh recent ones if old taste drags
WHY_CAP = 200
SOURCE_CAP = 8 * 1024 * 1024  # bytes read of a named file at most: a photo fits, a disk image doesn't
IMAGE_PIXELS = 40_000_000  # a photo past this isn't decoded
LEARN_MAX = 50  # files one fm looks learn reads
_HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")
_IMAGE = (b"\x89PNG", b"\xff\xd8\xff", b"GIF8", b"RIFF")
_GENERIC_TAGS = {"look", "style", "palette"}


def looks(folder=LOOKS):
    """name → {title, line, palette (rgb tuples), tags, body} for each look card; section(body, HEADING) reads one
    of its ## sections (T-1649: fm page looks reads the rest from here, so the cards have one parser)."""
    out = {}
    for n in sorted(os.listdir(folder)):
        if not (n.startswith("look-") and n.endswith(".md")):
            continue
        with open(os.path.join(folder, n), encoding="utf-8") as f:
            text = f.read()
        head, _, body = text.partition("\n---\n")
        title = re.search(r'(?m)^title:\s*"?Look:\s*([^"\n]+)', head)
        tags = re.search(r"(?m)^tags:\s*\[([^\]]*)\]", head)
        out[n[:-3]] = {"title": title.group(1).strip() if title else n[5:-3],
                       "line": next((x.strip() for x in body.splitlines() if x.strip()), ""),
                       "palette": [_rgb(h) for h in re.findall(r"\|\s*(#[0-9A-Fa-f]{6})\s*\|", section(body, "Palette"))],
                       "tags": [t.strip() for t in (tags.group(1) if tags else "").split(",")
                                if t.strip() and t.strip() not in _GENERIC_TAGS],
                       "body": body}
    return out


LOOK_CARDS_MAX = 3  # T-12246: the look cards a UI-scoped brief names, best matched first
LOOK_WORDS = re.compile(r"[a-z][a-z0-9]{2,}")
LOOK_STOP = {"the", "and", "for", "with", "that", "this", "from", "into", "look", "style", "plugin", "web", "src", "app",
             "css", "tsx", "html", "lib", "sampo", "skills", "library", "cards", "looks", "mods", "panels", "screens"}


def look_cards(text, looks):
    """T-12246: up to LOOK_CARDS_MAX (name, title) of the look cards (looks(): name -> {title, tags}) whose name, title or
    tags share a word with the text (a task's title and scope), the most shared first; [] when none does."""
    want = set(LOOK_WORDS.findall((text or "").lower())) - LOOK_STOP
    scored = []
    for name, card in looks.items():
        words = set(LOOK_WORDS.findall(" ".join([name, card.get("title", ""), *card.get("tags", [])]).lower()))
        hit = len(want & words)
        if hit:
            scored.append((-hit, name, card.get("title", "")))
    return [(name, title) for _, name, title in sorted(scored)[:LOOK_CARDS_MAX]]


def section(body, heading):
    """The text under a card's "## heading", up to the next ## (empty when the card has none)."""
    return (body.split(f"\n## {heading}\n", 1) + [""])[1].split("\n## ", 1)[0].strip()


def _rgb(h):
    h = h.lstrip("#")
    h = "".join(ch * 2 for ch in h) if len(h) == 3 else h
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def name_of(word, known):
    """A look's card name from its name, short name or title ("look-lido", "lido", "Night market")."""
    w = re.sub(r"[\s_]+", "-", str(word or "").strip().lower())
    w = w if w.startswith("look-") else "look-" + w
    if w not in known:
        raise ValueError(f"no look {word!r}: one of {', '.join(sorted(known))}")
    return w


def ledger_path():
    return os.path.join(c.state_dir(), "taste", "looks.json")


def _read():
    """(the ledger, and the file's bytes when it is there but broken)."""
    try:
        with open(ledger_path(), "rb") as f:
            raw = f.read()
    except OSError:
        return {"events": []}, None
    try:
        data = json.loads(raw)
        if isinstance(data, dict) and isinstance(data.get("events"), list):
            return data, None
    except ValueError:
        pass
    return {"events": []}, raw  # broken: start over rather than fail every call; _append keeps a .bak first


def load():
    return _read()[0]


def _learned_key(e):
    """(look, file name) of a learned event, as text (a hand-edited row stays hashable); None for any other."""
    if isinstance(e, dict) and e.get("signal") == "learned":
        return str(e.get("look")), str(e.get("source") or "")
    return None


def _trim(events):
    """At most EVENTS_KEEP: the oldest learned go first (a file matched is the weakest signal), then the oldest."""
    over = len(events) - EVENTS_KEEP
    if over > 0:
        drop = set([i for i, e in enumerate(events) if _learned_key(e)][:over])
        events = [e for i, e in enumerate(events) if i not in drop]
    return events[-EVENTS_KEEP:]


def _append(*events):
    with c.lock(os.path.dirname(ledger_path())):
        data, broken = _read()
        if broken is not None:
            c.write_atomic(ledger_path() + ".bak", broken)
        seen = {_learned_key(e) for e in data["events"]} - {None}
        data["events"] = _trim(data["events"] + [e for e in events if _learned_key(e) not in seen])
        c.write_atomic(ledger_path(), json.dumps(data, indent=1) + "\n")
    return data


def _why(text):
    return c.redact(" ".join(str(text or "").split()))[:WHY_CAP]


def record(signal, look, why="", source="", quote="", shot="", read=False):
    """One signal about one look: kept, reverted, not ('not like that') or learned (from a file the user named). A
    verdict on a shown design also keeps the user's words (quote) and the screenshot's path (shot); a design that
    follows no look (look "") still gets one. read: taken from a message, not typed as a verdict: it weighs 1."""
    if signal not in WEIGHTS:
        raise ValueError(f"no signal {signal!r}: one of {', '.join(WEIGHTS)}")
    e = {"ts": c.now(), "signal": signal, "look": name_of(look, looks()) if look or not quote else ""}
    if why:
        e["why"] = _why(why)
    if source:
        e["source"] = _why(source)[:80]
    if quote:
        e["quote"] = _said(quote)
    if shot:
        e["shot"] = " ".join(str(shot).split())[:SHOT_CAP]
    if read:
        e["read"] = True
    _append(e)
    return e


# T-12269: the user's design taste, machine-local (state/taste/, never a repo): the rules they state, their words on each
# design they were shown, and the last screenshot taken for them, which their next message may judge.
VERDICTS = {"liked": "kept", "rejected": "reverted"}  # the word the user sees -> the ledger's signal
QUOTE_CAP, SHOT_CAP, RULE_CAP, RULES_MAX = 600, 300, 300, 20
SHOWN_S = 10 * 60  # a message judges a screen shown this recently, no older one
READ_SKIP = 2  # rejections read from messages before a look is skipped: one can be misread
BRIEF_MAX, BRIEF_VERDICTS = 1500, 8  # bytes and verdicts of taste in one brief; the oldest verdicts go first
# What a message must say to be read as a verdict: a whole clause about "it" or the screen by name, nothing looser. A
# verdict missed costs nothing (sampo profile verdict takes it typed); an ordinary remark kept as one misleads every design.
_POOR = r"(?:weird|generic|boring|plain|goofy|ugly|cheap|bland|dated|awful|terrible|cluttered|horrible)"
_FINE = r"(?:great|good|nice|beautiful|amazing|awesome|gorgeous|perfect|stunning|lovely)"
_VERY = r"(?:(?:so|very|really|still|all|too|a bit|kind of|kinda|pretty|quite|that|just|absolutely)\s+)*"
_SCREEN = r"(?:design|page|screen|layout|look|style|ui|interface|palette|theme|colou?rs?|dashboard|board|site|website|picture|screenshot|mockup)"
_IT = rf"(?:(?:it|this|that|these|those|they)(?:\s+(?:one|{_SCREEN}))?|(?:the|your)\s+(?:new\s+|whole\s+)?{_SCREEN})"
_OBJ = rf"(?:{_IT}|them|how\s+{_IT}\s+looks?)"
_IS = rf"(?:{_IT}(?:'s|'re|\s+(?:(?:just|still)\s+)*(?:looks?|feels?|is|are))|looks?|feels?)\s+"
_NOT = r"(?:don't|do not|doesn't|does not|didn't|did not)"
_END = r"(?:\s+(?:though|still|again|now|to me|at all|honestly|so far|a lot|very much))*"
_REJECT = c.lazy(rf"(?:{_IS})?{_VERY}(?:like\s+)?(?:{_POOR}(?:\s*/\s*{_POOR})*|ai[- ]generated){_END}|"
                 rf"(?:{_IT}\s+)?(?:still\s+)?{_NOT}\s+(?:look|feel)\s+{_VERY}{_FINE}{_END}|"
                 rf"{_IT}\s*(?:isn't|aren't|is not|are not|'s not|'re not)\s+{_VERY}{_FINE}{_END}|"
                 rf"(?:i|we)\s+(?:really\s+)?{_NOT}\s+(?:really\s+)?(?:like|love)\s+{_OBJ}{_END}|"
                 rf"(?:(?:i|we)\s+)?(?:really\s+)?hate\s+{_OBJ}{_END}", re.I)
_LIKE = c.lazy(rf"{_IS}{_VERY}{_FINE}{_END}|(?:(?:i|we)\s+)?(?:really\s+)?(?:like|love)\s+{_OBJ}{_END}", re.I)
_CLAUSE = c.lazy(r"[.,;!\n]+|\s+[-\u2013\u2014]+\s+|\s+(?:and|so|because)\s+", re.I)
_OPENER = c.lazy(r"^(?:(?:and|so|well|ok|okay|hm+|yes|yeah|no|wow|oh|sorry|honestly)\s+)+", re.I)
# a question, a request, a "but", or a word of the work itself: the message is about something else, or about both
_WORK = c.lazy(r"\?|\b(?:but|however|except|please|let's|should|needs? to|(?:can|could|would|will) you)\b|"
               r"\b(?:errors?|builds?|tests?|diffs?|plans?|approach|code|api|logs?|queue|commits?|merge|branch|names?|command|"
               r"function|output|message|reply|answer|numbers?|results?|script|server|bugs?|ci|idea)\b|"
               r"(?:^|[.,;!\n]|\b(?:and|then|now)\b)\s*(?:(?:just|now|then)\s+)*(?:make|add|fix|change|ship|do|use|move|remove|"
               r"put|try|go|run|write|show|start|stop|keep|open|send|check|continue|deploy|push|next)\b", re.I)


def _said(text):
    return c.redact(" ".join(str(text or "").split()))[:QUOTE_CAP]


def rules_path():
    return os.path.join(c.state_dir(), "taste", "rules.json")


def shown_path():
    return os.path.join(c.state_dir(), "taste", "shown.json")


def _json(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def rules():
    """The taste rules the user stated, oldest first."""
    got = _json(rules_path()).get("rules")
    return [r for r in got if isinstance(r, str) and r][-RULES_MAX:] if isinstance(got, list) else []


def add_rule(text):
    """Keep one taste rule ('Crafted, animated, real data.'), once, among the newest RULES_MAX."""
    rule = _said(text)[:RULE_CAP]
    if not rule:
        raise ValueError("a taste rule is a sentence: what the user likes or never wants")
    with c.lock(os.path.dirname(ledger_path())):
        c.write_atomic(rules_path(),
                       json.dumps({"rules": ([r for r in rules() if r != rule] + [rule])[-RULES_MAX:]}, indent=1) + "\n")
    return rule


def verdict(kind, quote, look="", shot="", read=False):
    """The user's own words on a design they were shown, liked or rejected; read: react took them from a message."""
    if kind not in VERDICTS:
        raise ValueError(f"a verdict is one of {', '.join(VERDICTS)}, not {kind!r}")
    if not _said(quote):
        raise ValueError("a verdict keeps the user's own words: quote them")
    return record(VERDICTS[kind], look, quote=quote, shot=shot, read=read)


def verdicts(events=None):
    """[{verdict, look, quote, shot, ts}], oldest first."""
    kinds = {v: k for k, v in VERDICTS.items()}
    return [{"verdict": kinds[e["signal"]], "look": e.get("look") or "", "quote": e["quote"], "shot": e.get("shot") or "",
             "ts": e.get("ts") or ""} for e in (load()["events"] if events is None else events)
            if isinstance(e, dict) and e.get("signal") in kinds and isinstance(e.get("quote"), str)]


def rejected(events=None):
    """The looks the user turned down: a score below 0, and a revert, a typed rejection or 'not like that' on record, or
    READ_SKIP rejections read from their messages."""
    return {n for n, r in scores(events).items()
            if r["score"] < 0 and (r.get("reverted") or r.get("not") or r.get("read_no", 0) >= READ_SKIP)}


def reaction(text):
    """'liked' or 'rejected' when a message plainly says one of a screen; None for neither, both, a question, a request
    or a message that also speaks of the work."""
    text = " ".join((text or "").replace("\u2019", "'").split())
    if not text or _WORK.search(text):
        return None
    parts = [_OPENER.sub("", p.strip()) for p in _CLAUSE.split(text)]
    no, yes = (any(rx.fullmatch(p) for p in parts) for rx in (_REJECT, _LIKE))
    return None if no == yes else "rejected" if no else "liked"


def shown(shot):
    """Remember the screenshot just taken for the user, with its project and session: only the next message of that session
    in that project may judge it. Nothing for a sensitive project, or for a shot no person was shown: a builder's, a
    worker's, a subagent's own check, or one outside a session."""
    session, here = c.session_id(), os.getcwd()
    if not session or os.environ.get("FOREMAN_WORKER_OF") or ".lanes" + os.sep in here + os.sep or _a_subagents(session):
        return
    p = c.find_project(here, create=False)
    try:
        if not p or c.read_meta(p).get("sensitive"):
            return
    except Exception:  # a project whose record can't be read may be a sensitive one
        return
    os.makedirs(os.path.dirname(shown_path()), exist_ok=True)
    c.write_atomic(shown_path(), json.dumps({"shot": str(shot)[:SHOT_CAP], "ts": c.now(), "root": os.path.realpath(p.root),
                                             "session": session}) + "\n")


def _a_subagents(session):
    """Whether a subagent of this session is running a shot now (the hooks stamp each foreground call of one)."""
    try:
        recs = [c._call_read(os.path.join(c.calls_dir(), n)) for n in os.listdir(c.calls_dir())]
    except OSError:
        return False
    return any(r and r["agent"] and r["session"] == session and re.search(r"\bshot\b", r["cmd"]) for r in recs)


def react(root, text, session=None):
    """The prompt hook's whole part, called with each message of the user: the first one after a shot, from the session and
    the project it was taken in, becomes a verdict when it plainly likes or dislikes the screen, kept with the words, the
    screenshot and the look the project's DESIGN.md names. The screen is then forgotten, whatever the message said."""
    if not os.path.exists(shown_path()):
        return None
    data = _json(shown_path())
    try:
        fresh = (datetime.datetime.now(datetime.timezone.utc) - _when(data["ts"])).total_seconds() <= SHOWN_S
        shot, where, whose = str(data["shot"]), str(data["root"]), str(data["session"])
    except (KeyError, AttributeError, TypeError, ValueError):
        fresh = False
    if fresh and (where != os.path.realpath(root) or not session or whose != session):
        return None  # another session's screen: its own next message still may judge it
    try:
        os.remove(shown_path())
    except OSError:
        return None  # another message took it first
    kind = reaction(text) if fresh else None
    if kind:
        verdict(kind, text, look=look_of(root), shot=shot, read=True)
    return kind


def look_of(root):
    """The look the project's DESIGN.md names under ## Look (its card's name), '' when it names none."""
    try:
        with open(os.path.join(root, "DESIGN.md"), encoding="utf-8", errors="replace") as f:
            found = _LOOK.findall(section(f.read(), "Look"))
    except OSError:
        return ""
    known = looks() if found else ()
    return next((n for n in found if n in known), "")


def verdict_line(v):
    return (f"- {v['verdict']}{' ' + v['look'] if v['look'] else ''}: \"{v['quote']}\" "
            + (f"(screenshot: {v['shot']})" if v["shot"] else "(no screenshot)"))


def block():
    """The user's taste as lines for a design brief: their rules, then their newest verdicts, under BRIEF_MAX bytes.
    [] when they have stated none."""
    vs = verdicts()[-BRIEF_VERDICTS:]
    while True:
        out = [f"- rule: {r}" for r in rules()] + [verdict_line(v) for v in vs]
        if len("\n".join(out).encode()) <= BRIEF_MAX or not vs:
            return out
        vs = vs[1:]


def scores(events=None):
    """look → {score, kept, reverted, not, picked, passed, learned, read_yes, read_no}; learned counts once per file name
    and look, and LEARNED_CAP times per look at most."""
    out, learned = {}, set()

    def bump(look, key, n):
        r = out.setdefault(look, {"score": 0})
        r["score"] += n
        r[key] = r.get(key, 0) + 1
    for e in load()["events"] if events is None else events:
        if not isinstance(e, dict):
            continue
        if e.get("signal") in WEIGHTS and e.get("look") and isinstance(e["look"], str):  # a hand-edited file: skip what's odd
            if _learned_key(e):
                if _learned_key(e) in learned or out.get(e["look"], {}).get("learned", 0) >= LEARNED_CAP:
                    continue
                learned.add(_learned_key(e))
            if e.get("read") is True:  # T-12269: read from a message, which can be misread: one step, whichever way
                up = WEIGHTS[e["signal"]] > 0
                bump(e["look"], "read_yes" if up else "read_no", 1 if up else -1)
            else:
                bump(e["look"], e["signal"], WEIGHTS[e["signal"]])
        elif e.get("signal") in ("calibration", "tournament") and isinstance(e.get("pairs"), list):
            for pair, ans in zip(e["pairs"], str(e.get("answers") or "")):
                if isinstance(pair, (list, tuple)) and len(pair) == 2 and all(isinstance(x, str) for x in pair):
                    for i, look in enumerate(pair):
                        won = ans == "ab"[i]
                        bump(look, "picked" if won else "passed", 1 if won else -1)
    return out


def rank(events=None):
    """Every look, best first: score, then kept, then name; one the ledger never saw is at 0."""
    s, known = scores(events), looks()
    rows = [dict({"look": n, "title": known[n]["title"], "score": 0}, **s.get(n, {})) for n in known]
    return sorted(rows, key=lambda r: (-r["score"], -r.get("kept", 0), r["look"]))


def last_why(look, events=None):
    """T-12269: the why of the last 'not like that' the user gave this look, or their words when they turned a design in it
    down ('' when there is none or it gave no why): what a builder or a critic is shown so the same look is not offered
    again for the same reason."""
    for e in reversed(load()["events"] if events is None else events):
        if isinstance(e, dict) and e.get("look") == look and (e.get("signal") == "not"
                                                              or e.get("signal") == "reverted" and e.get("quote")):
            return str(e.get("why") or e.get("quote") or "")
    return ""


def rounds_done(events=None):
    return sum(1 for e in (load()["events"] if events is None else events)
               if isinstance(e, dict) and e.get("signal") == "calibration")


def pairs(known, rnd=None):
    """PAIRS A-or-B pairs over the looks; round r pairs each look with the one r+1 places on (sorted), so with
    PAIRS or fewer looks each shows twice, never against itself, and the next round meets new rivals; with up to twice
    PAIRS looks every one shows at least once, with only about (n-PAIRS)..n/2 distinct rounds (two at 20, one at 24)."""
    names = sorted(known)
    if len(names) < 2:
        raise ValueError("calibration needs two looks at least")
    r, n = (rounds_done() if rnd is None else rnd), len(names)
    k = 1 + r % max(1, (n - 1) // 2)
    if n > PAIRS:  # more looks than pairs: an offset in [n-PAIRS, PAIRS] shows every look (up to 2*PAIRS looks), never a mirrored pair
        # k and n-k would meet the same rivals again, so only the smaller of each such pair is used
        ks = sorted({min(x, n - x) for x in range(max(1, n - PAIRS), min(n - 1, PAIRS) + 1)
                     if 2 * x % n or x >= PAIRS}) or [1]
        k = ks[r % len(ks)]
    return [(names[i % len(names)], names[(i + k) % len(names)]) for i in range(PAIRS)]


def calibrate(answers, rnd=None):
    """Record one calibration: PAIRS answers, each a (the first look), b (the second) or n (neither)."""
    if isinstance(answers, str):  # "a,b,n,…" or "abn…"
        answers = answers.split(",") if "," in answers else list(answers.strip())
    got = [str(a).strip().lower() for a in answers]
    if len(got) != PAIRS or any(a not in ("a", "b", "n") for a in got):
        raise ValueError(f"a calibration is {PAIRS} answers, each a, b or n (neither): got {len(got)}")
    rnd = rounds_done() if rnd is None else rnd
    if rnd < 0:
        raise ValueError("--round is the round fm looks calibrate printed: 0 or more")
    e = {"ts": c.now(), "signal": "calibration", "round": rnd, "pairs": pairs(looks(), rnd), "answers": "".join(got)}
    _append(e)
    return e


def bracket(seeds, answers):
    """T-1536: a single-elimination bracket over seeds (best first: 1 v last, 2 v second-to-last, …) replayed through
    answers, each a (the first look of its match) or b: (matches played, their answers, the matches still to answer
    in this round, the champion or None)."""
    played, got, rnd, left = [], "", list(seeds), list(answers)
    while len(rnd) > 1:
        prs, nxt = [(rnd[i], rnd[-1 - i]) for i in range(len(rnd) // 2)], []
        for k, (a, b) in enumerate(prs):
            if not left:
                return played, got, prs[k:], None
            x = left.pop(0)
            played.append([a, b])
            got += x
            nxt.append(a if x == "a" else b)
        rnd = nxt
    if left:
        raise ValueError(f"{len(played) + len(left)} answers for a bracket of {len(played)} matches")
    return played, got, [], rnd[0]


def distance(a, b):
    """T-1536: how far apart two looks are, 0 to 2: palette distance (each colour's nearest in the other palette, both
    ways, as a share of the RGB cube's diagonal) plus tag distance (1 - shared / all); 0.5 each when one has none."""
    pa, pb, ta, tb = a["palette"], b["palette"], set(a["tags"]), set(b["tags"])
    near = lambda xs, ys: sum(min(math.dist(p, q) for q in ys) for p in xs) / len(xs)  # noqa: E731
    pal = (near(pa, pb) + near(pb, pa)) / 2 / math.dist((0, 0, 0), (255, 255, 255)) if pa and pb else 0.5
    return pal + (1 - len(ta & tb) / len(ta | tb) if ta | tb else 0.5)


def opposite(look, known):
    """T-1536, opposite day: every other look, farthest from LOOK first."""
    rows = [(round(distance(known[look], x), 3), n) for n, x in known.items() if n != look]
    return sorted(rows, key=lambda r: (-r[0], r[1]))


def spread(n, known, first=None):
    """T-1536: n looks far apart for a divergence round: the best-ranked (or first), then each time the look whose
    nearest pick is farthest (farthest-point sampling over distance)."""
    picked = [first or rank()[0]["look"]]
    while len(picked) < min(n, len(known)):
        picked.append(max(sorted(set(known) - set(picked)),
                          key=lambda x: min(distance(known[x], known[p]) for p in picked)))
    return picked


def variant(k, look, x, what):
    """T-1536: one variant brief of a divergence round: build `what` in this look, the content the same as the
    others'."""
    return (f"# Variant {k}: {x['title']}\n\nBuild {what} in the look {x['title']} (`{look}`): {x['line']}\n\n"
            f"- Palette: {', '.join('#%02x%02x%02x' % tuple(p) for p in x['palette'])}\n"
            f"- Tags: {', '.join(x['tags'])}\n"
            f"- Read it first: `fm lib show {look}` (its type, layout, motion and contrast test).\n"
            "- The content and behaviour stay the same as the other variants'; only the look differs.\n"
            "- Done when the screen is built in this look and `fm design lint` passes on its files.\n\n"
            f"The user picks the winner: `fm design diverge pick {look}` keeps it in the taste ledger.\n")


def book(names, known):
    """T-1536: a lookbook: one offline HTML page (no script, no outside load) with each look's title, its one-line
    picture, its palette as swatches with their hex codes, and its tags."""
    import html
    esc = html.escape
    cards = []
    for n in names:
        x = known[n]
        swatches = "".join(
            f'<li style="background:#{r:02x}{g:02x}{b:02x};color:{"#000" if r * 299 + g * 587 + b * 114 > 128000 else "#fff"}">'
            f"#{r:02x}{g:02x}{b:02x}</li>" for r, g, b in x["palette"])
        cards.append(f'<section><h2>{esc(x["title"])}</h2><p>{esc(x["line"])}</p><ul class="sw">{swatches}</ul>'
                     f'<p class="tags">{esc(", ".join(x["tags"]))} · <code>{esc(n)}</code></p></section>')
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,'
            'initial-scale=1"><title>Lookbook</title><style>body{margin:0 auto;max-width:72rem;padding:2rem 1rem;'
            'font:16px/1.5 system-ui,sans-serif;background:#f6f5f2;color:#1a1a1a}main{display:grid;gap:1.5rem;'
            'grid-template-columns:repeat(auto-fill,minmax(20rem,1fr))}section{background:#fff;border:1px solid #ddd;'
            'border-radius:8px;padding:1rem}h2{margin:0 0 .25rem;font-size:1.25rem}.sw{display:flex;flex-wrap:wrap;'
            'gap:4px;list-style:none;margin:.75rem 0;padding:0}.sw li{flex:1 0 4.5rem;padding:1.5rem .4rem .3rem;'
            'font:12px ui-monospace,monospace;border-radius:4px}.tags{color:#555;font-size:.875rem;margin:0}'
            '@media (prefers-color-scheme:dark){body{background:#151515;color:#eee}section{background:#202020;'
            'border-color:#333}.tags{color:#aaa}}</style><h1>Lookbook</h1><main>'
            + "".join(cards) + "</main></html>\n")


def _answers(text):
    got = [a.strip().lower() for a in (text.split(",") if "," in text else list(text.strip()))] if text else []
    if any(a not in ("a", "b") for a in got):
        raise ValueError("a tournament's answers are a (the first look of a match) or b, comma-separated")
    return got


def pick(prs, read_key, write, known=None):
    """The keyboard picker: one key per pair (1 or a, 2 or b, n neither); q, Ctrl-D or end of input stops with
    nothing kept (None). Any other key is asked again, and an escape sequence is read to its end and answers nothing:
    Shift+Up is Esc [ 1 ; 2 A and Home Esc [ 1 ~, whose digits are no answer."""
    known = known or looks()
    answers = []
    for i, (a, b) in enumerate(prs):
        write(f"\n{i + 1}/{len(prs)}  which is more like you?\n"
              f"  1  {known[a]['title']}: {known[a]['line']}\n  2  {known[b]['title']}: {known[b]['line']}\n"
              f"  n  neither   q  stop\n> ")
        while True:
            k = read_key()
            if k == "\x1b":
                k = _drain(read_key)
            if k in ("", "q", "\x04"):
                write("\nstopped: nothing recorded\n")
                return None
            ans = {"1": "a", "a": "a", "2": "b", "b": "b", "n": "n"}.get(k)
            if ans:
                write(ans + "\n")
                answers.append(ans)
                break
    return answers


def _drain(read_key, most=32):
    """The rest of an escape sequence after Esc (ECMA-48): CSI (Esc [) runs to a final byte @ to ~, SS3 (Esc O)
    takes one more key, Esc and any other key is an Alt chord. → "" when input ends inside it, else "\\x1b" (no
    answer). ponytail: a bare Esc on a terminal swallows the next key; the user presses it again."""
    k = read_key()
    if k == "[":
        for _ in range(most):
            k = read_key()
            if not k or "@" <= k <= "~":
                break
    elif k == "O":
        k = read_key()
    return "\x1b" if k else ""


def _tty_key():
    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        return sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


# ---------------------------------------------------------------- learning from files the user names

def read_named(path):
    """The first SOURCE_CAP bytes of a local regular file the user named; never a URL, a folder or a pipe. Opened
    read-only and non-blocking, then checked, so a swapped-in pipe can't hang it; a symlink is refused (O_NOFOLLOW):
    the file read is the one named, not wherever a link points."""
    if re.match(r"(?i)^[a-z][a-z0-9+.-]*://", path):
        raise ValueError("a URL: fm looks learns only from local files you name, never the network")
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0))
    except OSError as e:
        if e.errno in (errno.ELOOP, errno.EMLINK):  # Linux and macOS say ELOOP, FreeBSD EMLINK
            raise ValueError("a symlink: name the file it points to") from None
        raise
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("not a regular file")
        chunks, n = [], 0
        while n < SOURCE_CAP:
            b = os.read(fd, min(1 << 20, SOURCE_CAP - n))
            if not b:
                break
            chunks.append(b)
            n += len(b)
        return b"".join(chunks)
    finally:
        os.close(fd)


def _image_colours(data):
    """A photo's main colours when Pillow is installed (detected, never installed); None without it."""
    try:
        from PIL import Image
    except ImportError:
        return None
    import io
    import warnings
    with warnings.catch_warnings():  # Pillow warns past ~89 megapixels; the check below refuses at 40 anyway
        warnings.simplefilter("ignore", Image.DecompressionBombWarning)
        im = Image.open(io.BytesIO(data))  # reads the header only
    with im:
        if im.size[0] * im.size[1] > IMAGE_PIXELS:  # a small file can unpack huge (a decompression bomb)
            raise ValueError(f"{im.size[0]}x{im.size[1]} is over {IMAGE_PIXELS // 1_000_000} megapixels")
        im.draft("RGB", (64, 64))  # JPEG decodes small; other formats decode whole, bounded by IMAGE_PIXELS
        im = im.convert("RGB")
        im.thumbnail((48, 48))
        return [rgb for _, rgb in sorted(im.getcolors(48 * 48) or [], reverse=True)[:24]]


def _votes(colours, text, known):
    """look → votes: each colour with some hue nearest a look's palette colour (RGB distance 48 or less), and each of
    the look's tags the text names. ponytail: plain RGB distance; a perceptual one (OKLab) if matches look wrong."""
    votes = {}
    for col in colours:
        if max(col) - min(col) < 24:
            continue  # greys and near-whites sit in every palette: no signal
        d, look = min((sum((x - y) ** 2 for x, y in zip(col, p)), n) for n, k in known.items() for p in k["palette"])
        if d <= 48 ** 2:
            votes[look] = votes.get(look, 0) + 1
    words = set(re.findall(r"[a-z][a-z-]+", text.lower()))
    for n, k in known.items():
        hits = sum(1 for t in k["tags"] if t in words)
        if hits:
            votes[n] = votes.get(n, 0) + hits
    return votes


def learn(paths):
    """Learn from the files the user named, each read once (capped, read-only); the best-matching look of each is
    recorded as learned, with the file's name only. → {learned: [{file, look, votes}], skipped: [{file, why}]}."""
    known, learned, skipped = looks(), [], []
    for i, path in enumerate(paths):
        name = os.path.basename(str(path).rstrip("/")) or str(path)
        if i >= LEARN_MAX:  # a shell glob can name thousands: each is read and decoded, so a run stops at LEARN_MAX
            skipped.append({"file": name, "why": f"over {LEARN_MAX} files in one run"})
            continue
        try:
            data = read_named(str(path))
        except (OSError, ValueError) as e:
            skipped.append({"file": name, "why": getattr(e, "strerror", None) or str(e)})
            continue
        if data.startswith(_IMAGE):
            try:
                colours = _image_colours(data)
            except Exception as e:  # a broken or truncated image: say so, learn nothing from it
                skipped.append({"file": name, "why": f"couldn't read the image: {_why(e)[:120] or type(e).__name__}"})
                continue
            if colours is None:
                skipped.append({"file": name, "why": "a photo needs Pillow to read (not found; Sampo never "
                                                     "installs it: pip install pillow, then run this again)"})
                continue
            text = ""
        elif b"\0" in data[:4096]:  # another binary (a HEIC photo, a PDF's streams): its bytes would read as noise
            skipped.append({"file": name, "why": "not text, and not a photo Sampo reads (PNG, JPEG, GIF, WebP)"})
            continue
        else:
            text = data.decode("utf-8", "replace")
            colours = [_rgb(h) for h in _HEX.findall(text)[:5000]]
        votes = _votes(colours, text, known)
        if not votes:
            skipped.append({"file": name, "why": "nothing in it matched a look"})
            continue
        best = max(sorted(votes), key=votes.get)
        record("learned", best, source=name)
        learned.append({"file": name, "look": best, "votes": votes[best]})
    return {"learned": learned, "skipped": skipped}


RULE_WORDS = 4  # T-13051: a rule's name is the correction's first words, kebab-case
RULE_CAP = 300  # a correction's text as one rule line, at most this many characters


def rule_from_correction(text, path=None):
    """T-13051: a user correction becomes one rule line, '- **name**: text', under DESIGN.md's ## Rules section (made at
    the end when the file has none). The file is the project's DESIGN.md (design.py's: docs/DESIGN.md when only that
    exists), not the working folder's. The name is the correction's first words, kebab-case, made unique in the section;
    a correction already there is not added twice. Runs under the design-md lock; every other line is kept as it was,
    CRLF ends included. → {rule, line, added, path}."""
    from sampo import design
    text = " ".join(str(text or "").split())
    if not text:
        raise ValueError("fm looks learn --correction TEXT: say what the user corrected")
    if len(text) > RULE_CAP:
        text = text[:RULE_CAP].rsplit(" ", 1)[0]
    path = os.path.realpath(path or design._default_out())
    base = "-".join(re.findall(r"[a-z0-9]+", text.lower())[:RULE_WORDS]) or "rule"
    with c.lock(os.path.join(c.state_dir(), "locks", "design-md")):
        try:
            with open(path, encoding="utf-8", newline="") as f:
                body = f.read()
        except FileNotFoundError:
            body = ""
        except UnicodeDecodeError:
            raise ValueError(f"{path} is not UTF-8: no rule written into it")
        first = body.find("\n")
        crlf = first > 0 and body[first - 1] == "\r"  # the file's own ends, from its first line break
        cr, eol = ("\r" if crlf else ""), ("\r\n" if crlf else "\n")
        lines = body.split("\n") if body else []
        start = next((i for i, x in enumerate(lines) if x.strip() == "## Rules"), None)
        section = [] if start is None else [x.strip() for x in lines[start + 1:next(
            (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))]]
        same = [x for x in section if x.startswith("- **") and x.partition("**: ")[2] == text]
        if same:
            return {"rule": same[0][4:].split("**")[0], "line": same[0], "added": False, "path": path}
        taken, name, k = {x[4:].split("**")[0] for x in section if x.startswith("- **")}, base, 2
        while name in taken:
            name, k = f"{base}-{k}", k + 1
        line = f"- **{name}**: {text}"
        if start is None:
            head = body.rstrip("\r\n")
            out = (head + eol + eol if head else "") + "## Rules" + eol + eol + line + eol
        else:
            end = start + 1 + len(section)
            last = max([i for i in range(start + 1, end) if lines[i].strip()], default=start)
            lines[last + 1:last + 1] = ([cr] if last == start else []) + [line + cr]
            out = "\n".join(lines).rstrip("\r\n") + eol
        c.write_atomic(path, out)
    return {"rule": name, "line": line, "added": True, "path": path}


# ---------------------------------------------------------------- fm looks

def roll(day=None, events=None, known=None):
    """T-1672: the look of the day: a draw leaning on the ledger (weight e^(score/3): a look kept once is ~e times as
    likely as one never seen), the same all day while the ledger holds (seeded by the date)."""
    s, names = scores(events), sorted(known or looks())
    weights = [math.exp(max(-30, min(30, s.get(n, {}).get("score", 0))) / 3) for n in names]
    return random.Random(str(day or datetime.date.today())).choices(names, weights)[0]


def roll_line():
    """The pane's idle line: the look of the day once the ledger holds any taste; None before (no nagging)."""
    events = load()["events"]
    if not events:
        return None
    known = looks()
    n = roll(events=events, known=known)
    return f"Look of the day: {known[n]['title']} — {known[n]['line']} · fm looks keep {n[len('look-'):]}"


def _scoring(events):
    """The events that score, oldest first."""
    rows = [e for e in events if isinstance(e, dict) and e.get("signal") in (*WEIGHTS, "calibration", "tournament")]
    return sorted(rows, key=lambda e: str(e.get("ts") or ""))


def bisect(events=None):
    """T-1672: where taste turned: the split of the ledger (two signals a side at least) across which each look's score
    per signal moved most; {at, event, of, before, after, shift}: at is the first signal after the turn, None when the
    leader held. ValueError under four signals. ponytail: O(n²) over EVENTS_KEEP rows, ~0.1 s at the cap."""
    rows = _scoring(load()["events"] if events is None else events)
    if len(rows) < 4:
        raise ValueError(f"too few to bisect: {len(rows)} signals in the ledger, 4 at least (fm looks keep|revert|not "
                         "LOOK, fm looks calibrate)")

    def lean(side):
        return {n: r["score"] / len(side) for n, r in scores(side).items()}
    best = None
    for k in range(2, len(rows) - 1):
        a, b = lean(rows[:k]), lean(rows[k:])
        shift = sum(abs(b.get(n, 0) - a.get(n, 0)) for n in a.keys() | b.keys())
        if best is None or shift > best[0] + 1e-9:
            best = (shift, k, min(a, key=lambda n: (-a[n], n)), min(b, key=lambda n: (-b[n], n)))
    shift, k, before, after = best
    return {"at": rows[k].get("ts") if before != after else None, "event": k, "of": len(rows), "before": before,
            "after": after, "shift": round(shift, 3)}


def seance(events=None):
    """T-1672, a style séance: each departed look (below 0 after a revert or 'not like that'), the last words said
    against it, and the look with taste for it nearest it (by distance): where what it had lives on."""
    events = load()["events"] if events is None else events
    s, known = scores(events), looks()
    alive = [n for n in known if s.get(n, {}).get("score", 0) > 0]
    gone = [n for n in known if s.get(n, {}).get("score", 0) < 0 and (s[n].get("reverted") or s[n].get("not"))]
    out = []
    for n in sorted(gone, key=lambda n: (s[n]["score"], n)):
        said = next((e["why"] for e in reversed(events) if isinstance(e, dict) and e.get("look") == n
                     and e.get("signal") in ("reverted", "not") and e.get("why")), None)
        heir = min(alive, key=lambda m: (distance(known[n], known[m]), m), default=None)
        out.append({"look": n, "title": known[n]["title"], "score": s[n]["score"], "said": said, "lives_on": heir,
                    "distance": round(distance(known[n], known[heir]), 3) if heir else None})
    return out


def _when(ts):
    return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(datetime.timezone.utc)


def _stamp(when):
    return when.strftime("%Y-%m-%dT%H:%M:%SZ")


def _direction(text, known):
    """The bank look a DESIGN.md's Direction names first, on its first line; None for a bank row or one's own."""
    first = next((x for x in section(text, "Direction").splitlines() if x.strip()), "")
    return next((m for m in _LOOK.findall(first) if m in known), None)


def history(path="DESIGN.md", now=None):
    """T-1672: kept and reverted read from PATH's git history. DESIGN.md is Sampo's own record of the look the user
    picked (the directions skill writes it), so it is the default; any other file only when named. Each run of versions
    naming one bank look is a stint: replaced within KEEP_DAYS, reverted; KEEP_DAYS or longer, open or not, kept.
    Read-only (git log and git show, HISTORY_MAX versions at most); each stint is recorded once (source FILE@sha).
    → {file, stints, recorded}; ValueError for a file with no history."""
    path = os.path.abspath(path)
    d, base = os.path.split(path)
    deadline = time.monotonic() + HISTORY_SECONDS

    def git(*a):  # a hostile repo's config can't run a signer; a name is a path, never pathspec magic
        try:
            return subprocess.run(["git", "-c", "log.showSignature=false", "--literal-pathspecs", *a], cwd=d,
                                  capture_output=True, text=True, timeout=max(1, deadline - time.monotonic()))
        except (OSError, subprocess.TimeoutExpired) as e:
            raise ValueError(f"{path}: git failed or took over {HISTORY_SECONDS} s: {e}")
    log = git("log", "--format=%H%x09%cI", "-n", str(HISTORY_MAX), "--", base)
    if log.returncode or not log.stdout.strip():
        raise ValueError(f"{path}: no git history (fm looks history reads a committed DESIGN.md)")
    known, stints, lines = looks(), [], log.stdout.splitlines()
    for line in reversed(lines):
        sha, when = line.split("\t", 1)
        look = _direction(git("show", f"{sha}:./{base}").stdout, known)
        if not stints or stints[-1]["look"] != look:
            stints.append({"look": look, "sha": sha, "since": _stamp(_when(when))})
    if len(lines) >= HISTORY_MAX:
        stints = stints[1:]  # the window cut the oldest stint: its start (and so its key) is unknown
    ledger = [e for e in load()["events"] if isinstance(e, dict)]
    name, end, events = _why(base)[:60], _when(now or c.now()), []
    for st, nxt in zip(stints, stints[1:] + [None]):
        since, until = _when(st["since"]), _when(nxt["since"]) if nxt else end
        st["days"] = max(0.0, round((until - since).total_seconds() / 86400, 1))  # a rebase can run dates backwards
        if st["look"] is None or (nxt is None and st["days"] < KEEP_DAYS):
            continue  # a bank row or one's own isn't a look; an open stint under a week isn't decided
        st["signal"] = "kept" if st["days"] >= KEEP_DAYS else "reverted"
        if any(e.get("signal") == st["signal"] and e.get("look") == st["look"] and not e.get("source")
               and st["since"] <= str(e.get("ts", "")) <= _stamp(until) for e in ledger):
            continue  # the user said so by hand during the stint: one signal, not two
        at = since + datetime.timedelta(days=KEEP_DAYS) if st["signal"] == "kept" else until
        events.append({"ts": _stamp(at), "signal": st["signal"], "look": st["look"], "source": f"{name}@{st['sha'][:10]}",
                       "why": f"{name} named it {st['days']} days" + ("" if st["signal"] == "kept" else ", then another")})
    have = {(e.get("signal"), e.get("source")) for e in ledger}
    # ponytail: no lock across read and append; dedup sees only what the ledger still keeps (EVENTS_KEEP)
    new = [e for e in events if (e["signal"], e["source"]) not in have]
    if new:
        _append(*new)
    return {"file": path, "stints": stints, "recorded": new}


def _rank_text(rows):
    lines = ["Looks by what you kept (score: kept +3, reverted -3, 'not like that' -2, a calibration pick +1 and its "
             "rival -1, a file you named +1):"]
    for i, r in enumerate(rows, 1):
        counts = ", ".join(f"{k} {r[k]}" for k in ("kept", "reverted", "not", "picked", "passed", "learned", "read_yes", "read_no") if r.get(k))
        lines.append(f"  {i:2}. {r['look']:<24} {r['score']:+d}" + (f"  ({counts})" if counts else ""))
    return "\n".join(lines)


def _followups(cli, args, action, words):
    known = looks()
    title = lambda n: known[n]["title"] if n in known else c.plain(str(n))  # noqa: E731
    if action == "roll":
        n = roll(known=known)
        return cli.out(args, {"look": n, "title": known[n]["title"], "line": known[n]["line"],
                                "day": str(datetime.date.today())},
                         f"Look of the day: {known[n]['title']} ({n}): {known[n]['line']}\n(the ledger leans the "
                         f"draw; the same all day while it holds. Keep it: fm looks keep {n[len('look-'):]})")
    if action == "bisect":
        try:
            g = bisect()
        except ValueError as e:  # too few signals: bad input (exit 1), not a crash
            raise cli.UsageError(str(e))
        where = f"signal {g['event'] + 1} of {g['of']}"
        return cli.out(args, g, f"Your taste turned at {where} ({g['at']}): {title(g['before'])} → "
                                  f"{title(g['after'])} (a shift of {g['shift']})" if g["at"] else
                         f"Your taste held: {title(g['before'])} led on both sides of every split (the biggest "
                         f"shift, {g['shift']}, at {where}).")
    if action == "seance":
        rows = seance()
        return cli.out(args, {"departed": rows}, "\n".join(
            ["The departed:"] + [f"  {r['title']} ({r['score']}): "
                                 + (f'"{c.plain(r["said"])}"' if r["said"] else "no last words")
                                 + (f" · lives on in {title(r['lives_on'])} ({r['distance']:.2f} apart)"
                                    if r["lives_on"] else " · nothing with taste for it is near it yet")
                                 for r in rows]) if rows else
            "No departed looks: nothing reverted or met with 'not like that' is below 0.")
    try:
        g = history(words[0] if words else "DESIGN.md")
    except ValueError as e:
        raise cli.UsageError(str(e))
    return cli.out(args, g, "\n".join(
        [f"{g['file']}: {len(g['stints'])} stints"]
        + [f"  {s['since'][:10]}  {title(s['look']) if s['look'] else 'not a look (a bank row or its own)'}, "
           f"{s['days']} d{': ' + s['signal'] if s.get('signal') else ''}" for s in g["stints"]]
        + [f"Recorded {len(g['recorded'])}: " + ", ".join(f"{e['look']} {e['signal']}" for e in g["recorded"])
           if g["recorded"] else "Nothing new to record."]))


def cmd_looks(args):
    from sampo import cli
    action, words = args.action or "rank", list(args.words or [])
    try:
        if action not in VERBS:  # a look where the verb goes (fm looks lido): the verbs, and the likely fix
            raise ValueError(f"fm looks {action}: not a verb; one of {', '.join(VERBS)} "
                             f"(to record a look you kept: fm looks keep {action})")
        if action == "rank":
            rows = rank()
            return cli.out(args, {"looks": rows, "ledger": ledger_path()}, _rank_text(rows))
        if action in ("keep", "revert", "not"):
            if not words:
                raise ValueError(f"fm looks {action} LOOK: name the look (fm looks lists them)")
            e = record({"keep": "kept", "revert": "reverted"}.get(action, action), " ".join(words), why=args.why or "")
            return cli.out(args, e, f"Taste ledger: {e['look']} {e['signal']}.")
        if action == "tournament":  # T-1536: a taste duel (--n 2), a four-look tournament, or eight
            known = looks()
            seeds = [name_of(w, known) for w in words] if words else [r["look"] for r in rank()][:args.n or 4]
            if len(seeds) not in SIZES or len(set(seeds)) != len(seeds):
                raise ValueError(f"a tournament takes {', '.join(map(str, SIZES))} different looks, not {len(seeds)}")
            played, got, nxt, champ = bracket(seeds, _answers(args.answers))
            if champ:
                _append({"ts": c.now(), "signal": "tournament", "pairs": played, "answers": got})
                return cli.out(args, {"champion": champ, "matches": played, "answers": got},
                                 f"Champion: {known[champ]['title']} ({champ}). {len(played)} matches recorded: each "
                                 "winner +1, each loser -1 (fm looks shows the ranking).")
            rows = [[dict(look=n, title=known[n]["title"], line=known[n]["line"]) for n in pr] for pr in nxt]
            again = f"fm looks tournament {' '.join(seeds)} --answers {','.join(got) + ',' if got else ''}<" + \
                    ",".join("a|b" for _ in nxt) + ">"
            return cli.out(args, {"seeds": seeds, "answered": got, "next": rows, "then": again}, "\n".join(
                [f"Tournament of {len(seeds)}: {len(played)} answered; next, answer each a or b:"]
                + [f"  a {a['title']}: {a['line']}\n  b {b['title']}: {b['line']}" for a, b in rows]
                + [f"Then: {again}"]))
        if action in ("roll", "bisect", "seance", "history"):  # T-1672
            return _followups(cli, args, action, words)
        if action == "opposite":  # T-1536, opposite day
            known = looks()
            if not words:
                raise ValueError("fm looks opposite LOOK: name the look to turn inside out")
            look = name_of(" ".join(words), known)
            rows = opposite(look, known)
            return cli.out(args, {"look": look, "opposites": [{"look": n, "distance": d} for d, n in rows]},
                             f"Farthest from {known[look]['title']}:\n" + "\n".join(
                                 f"  {d:.2f}  {known[n]['title']} ({n}): {known[n]['line']}" for d, n in rows[:3]))
        if action == "book":  # T-1536: a lookbook page of N looks, best-ranked first, or the ones named
            known = looks()
            if not args.out:
                raise ValueError("fm looks book writes a page: give --out FILE.html")
            names = [name_of(w, known) for w in words] if words else [r["look"] for r in rank()][:args.n or 6]
            c.write_atomic(os.path.abspath(args.out), c.redact_local(c.redact(book(names, known))))  # T-6772: --out
            return cli.out(args, {"out": args.out, "looks": names},
                             f"wrote {args.out}: {len(names)} looks ({', '.join(known[n]['title'] for n in names)})")
        if action == "learn":
            if args.correction is not None:  # T-13051: a user correction becomes one DESIGN.md rule line
                got = rule_from_correction(args.correction)
                msg = (f"Rule added to DESIGN.md: {got['rule']}" if got["added"]
                       else f"Rule already in DESIGN.md: {got['rule']}")
                cli.out(args, got, msg)
                return 0
            if not words:
                raise ValueError("fm looks learn PATH…: name the pages, photos or files to learn from")
            got = learn(words)
            cli.out(args, got, "\n".join(
                [f"Learned: {x['file']} → {x['look']} ({x['votes']} matches)" for x in got["learned"]]
                + [f"Skipped: {x['file']}: {x['why']}" for x in got["skipped"]]))
            return 0 if got["learned"] else 1  # every file skipped: nothing learned
        # calibrate
        rnd = rounds_done() if args.round is None else args.round
        if args.answers:
            e = calibrate(args.answers, rnd)
            return cli.out(args, {"answered": len(e["answers"]), "round": rnd, "answers": e["answers"]},
                             f"Taste ledger: {len(e['answers'])} answers recorded (round {rnd}).")
        known, prs = looks(), pairs(looks(), rnd)
        if not args.json and sys.stdin.isatty() and sys.stdout.isatty():
            try:
                got = pick(prs, _tty_key, lambda s: (sys.stdout.write(s), sys.stdout.flush()), known)
            except KeyboardInterrupt:  # Ctrl-C: the terminal is restored (_tty_key's finally), nothing recorded
                got = None
            if got is None:
                return 1
            calibrate(got, rnd)
            print(f"Taste ledger: {PAIRS} answers recorded. fm looks shows the ranking.")
            return 0
        rows = [[dict(look=n, title=known[n]["title"], line=known[n]["line"]) for n in pr] for pr in prs]
        return cli.out(args, {"round": rnd, "pairs": rows}, "\n".join(
            [f"Calibration round {rnd}: {PAIRS} pairs; answer each a, b or n (neither):"]
            + [f"  {i:2}. a {a['title']}  |  b {b['title']}" for i, (a, b) in enumerate(rows, 1)]
            + [f"Then: fm looks calibrate --round {rnd} --answers a,b,n,… ({PAIRS} answers)"]))
    except ValueError as e:
        raise cli.UsageError(str(e))
