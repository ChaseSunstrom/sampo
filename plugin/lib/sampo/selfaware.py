"""T-3126 (T-3123 part 1): the miss ledger. A user message that points something out ("why isn't X done", "are you also
tracking Y", "have you tried Z") is a thing Sampo should have caught itself. The UserPromptSubmit hook runs `note`:
plain patterns pick the class; a message with no pattern is never sent to a model from the hook (latency on every
turn). `sampo misses` counts the logged `miss` events by class and day; `sampo misses --sweep` asks the user's local
model about recent unmatched questions, naming only the fixed classes below (the model's answer is accepted only if it
is one of them; no Claude-written label ever trains or decides anything). A request or a thanks is not a miss."""
import collections
import contextlib
import hashlib
import json
import os
import re
import time

from sampo import core as c

CLASSES = ("stalled", "unfiled", "unmeasured", "invisible", "unreachable", "unused", "dead", "unbuilt", "closed", "other")
# first match wins; each row is (class, pattern) seeded from the user's own pointing-out messages
PATTERNS = [
    ("stalled", r"\bwhy (is|isn'?t|are|aren'?t|hasn'?t|haven'?t|was|wasn'?t)\b.*\b(done|finished|ready|built|complete|yet)\b"),
    ("stalled", r"\b(still not|not) (done|finished|ready) yet\b"),
    ("unfiled", r"\bare you (also |still )?(keeping track|tracking|fixing|filing|capturing|logging|noting)\b"),
    ("unfiled", r"\b(bugs|problems|issues|workarounds?) you (come|came|run|ran|hit|noticed|see)\b"),
    ("unmeasured", r"\bhow (can|could|do|would) (we|i|you) (improve|speed|make|reduce|cut)\b.*"
                   r"\b(speed|fast|efficien|slow|queue|wait|latency|time)\b"),
    ("unused", r"\bhave you (tried|used|considered|looked at|thought about)\b"),
    ("invisible", r"\bhow (can|could|do|would) i (view|see|find|open|get to|look at|browse)\b"),
    ("unreachable", r"\bwhy (can'?t|couldn'?t|won'?t|doesn'?t|don'?t) (you|we|it|sampo)\b"),
    ("dead", r"\b(is|are|was) (it|that|this|the (job|run|task|build|lane|agent)s?)\b.*\b(stuck|hung|dead|frozen|still running)\b"),
    ("dead", r"\bnothing (is )?(happening|moving|running)\b"),
    ("closed", r"\bwe (might|may|could) want more than\b|\bhow come there'?s not more\b|\bwhy so few\b"
               r"|\bnot more than (that|this)\b"),
    # a bare "only N" is a statement or a limit; it counts as a miss only in a question or complaint
    ("closed", r"(?=.*(\bwhy\b|\bhow come\b|\?|\bbut\b)).*\b(only|just) (\d+|one|two|three|four|five|six|seven|eight|nine"
               r"|ten|eleven|twelve|a few|a handful)\b"),
    # T-3931: asks phrased as a request or a question about a capability (2026-11-08's seven)
    ("unbuilt", r"\bmake\b.{0,40}\ba feature\b|\bif it isn'?t already\b|\bif i don'?t say (anything|so)\b"
                r"|\bwould it be (good|better|worth|useful|nice)\b.*\bto have\b"),
    ("unused", r"\bhas\b.{0,60}\b(actually |ever )?been (used|tried)\b"),
    ("unmeasured", r"\bare you (also |still )?(measuring|monitoring|evaluating|benchmarking|scoring)\b"),
    ("unfiled", r"\bnot (matching|lining) up\b|\bcan you (also )?(have it |make it )?fix (a few|some|the)\b"),
    ("other", r"\b(make|making) yourself\b|\bself.?aware\b|\bso i (don'?t|do not) (need|have) to (point|tell|remind|ask)\b"
             r"|\byou (missed|forgot|should have|didn'?t notice)\b|\bwhy\b.{0,40}\bmissed\b"),
    # T-15590 (T-15223, T-15269, T-15530): steers the nightly pass filed as detector tasks. Appended, so no message that an
    # earlier row matched changes class; each is narrow (a bare "keep going" is a resume, not a miss, so it is not here)
    ("stalled", r"\b(don'?t|do not) stop until\b|\bkeep going until\b"
                r"|\b(continue|work on) (the |your )?(active |current |next )?goal\b|^\W*goal set\b"),
    ("other", r"\bgo full auto\b"),
    ("unbuilt", r"\bif (there'?s|there is) a better (\w+ ){0,2}model\b|\bfeel free to do (that|this|it|those|these)\b"),
    # bare "space" or "storage" is layout or code talk ("clear the space around the button"), so each counts only with a disk
    ("other", r"\b(clean|clear|free|reclaim)\b(\s+up)?\s+(\S+\s+){0,3}?(disk|drive)\b"
              r"|\b(clean|clear|free|reclaim)\b(\s+up)?\s+(some |more )?storage\b"
              r"|\b(clean|clear|free|reclaim)\b(\s+up)?\s+(\S+\s+){0,3}?(space|storage)"
              r" on (the |this |my |our )?(box|disk|drive|machine|server|host)\b"
              r"|\bwhat\b.{0,20}\beating\b.{0,20}\bspace\b"),
]
# T-4124 decision (review): these patterns stay as the prompt hook's prefilter. The hook runs on every prompt and must
# not call a model, so a regex is the only classifier it can use; the local model (local_ask) is the second reader,
# for what no pattern matched: the nightly sweep and the steer pass (teach(ask=...)) class those, and a repeat of a
# class the patterns miss is filed as a detector task, which is how a pattern gets added. Replacing the patterns with
# the model would put a model call into every prompt.
_PATTERNS = [(k, re.compile(p, re.I)) for k, p in PATTERNS]
SCAN_CHARS = 2000  # T-3327 review: the patterns read a message's start only (a steer is short; a 50 KB one-line paste stalled the prompt hook)
_SWEEPABLE = re.compile(r"\?\s*$|\byou\b", re.I)  # a question or one aimed at Sampo; the rest is a request or chat
_THANKS = re.compile(r"^\W*(thanks?|thank you|thx|ty|great|nice|ok(ay)?|cool|perfect|yes|no)\W*$", re.I)
MAX_TEXT = 300


def classify(text, ask=None):
    """The miss class of a message, or None. Patterns first; `ask(text)` (a model's one-word answer) only when none
    matched and the message could be aimed at Sampo; an answer outside CLASSES counts as no miss."""
    text = (text or "").replace("’", "'").strip()
    if not text or _THANKS.match(text):
        return None
    head = text[:SCAN_CHARS]  # a pasted blob is no complaint, and the lookahead patterns cost its length squared
    for cls, rx in _PATTERNS:
        if rx.search(head):
            return cls
    if ask and _SWEEPABLE.search(text):
        got = str(ask(text) or "").strip().lower().strip(".")
        return got if got in CLASSES else None
    return None


def note(p, text, session=None, ask=None):
    """Log a `miss` event when the message points something out; returns the class or None. Never raises."""
    try:
        cls = classify(text, ask)
        if cls:
            c.log_event(p, "miss", data={"cls": cls, "text": c.fit(c.redact(c.plain(text)), MAX_TEXT)}, session=session)
        return cls
    except Exception:
        return None


CATCH_MIN_S, TELL_DAYS, SAME_MOMENT_S = 600, 7, 60  # a catch's task was filed this long before the steer; a self_tell counts this
# many days back; a note and a steer of one session a minute apart are one message
FILED_BY = ("predicted", "discovered", "self")  # sources of a task Sampo filed itself (not one the user typed)
MATCH_CHARS = 150  # a message is matched by its first 150 characters: a steer row keeps 160, a miss 300 (T-5712 review)
OUTSIDE_EYES = "outside-eyes"  # T-3490: the trigger of the outside-eyes sweep's findings (outsideeyes.TRIGGER): their hit rate is reported
DONE = "done"  # a catch counts toward catches_per_week once its task reached this status
CACHE = "misses.cache.json"  # the last report, kept under the inputs it read (a status line reads it, not the ledger)


def _since(days):
    from datetime import timedelta
    return (c.clock() - timedelta(days=days)).strftime("%Y-%m-%dT00:00:00Z")


def _when(ts):
    t = c.parse_ts(ts)
    return t.timestamp() if t else None


def _norm(text):
    """A message's words as note() stores them (plain, redacted, fitted), lower-cased and single-spaced: the key that
    matches one message seen twice (a miss event and a steer row)."""
    return " ".join(c.fit(c.redact(c.plain(text if isinstance(text, str) else "")), MAX_TEXT).lower().split())


def _steer_rows(p, since):
    """(read, avoidable): the steer rows read since `since`, and the avoidable ones among them. steermeter's own rule
    (rows: clean, unread left out) decides which rows exist."""
    from sampo import steermeter
    read = [r for r in steermeter._read_rows(steermeter.rows(p)) if str(r.get("at") or "") >= since]
    return read, [r for r in read if r["avoidable"] is True]


def _key(text):
    """The key a message is matched by: its first MATCH_CHARS characters, normalised (T-5712 review)."""
    return _norm(text)[:MATCH_CHARS]


def _same(m, s):
    """A miss event and a steer row of one session are one message: the same key, or a moment apart (SAME_MOMENT_S) and
    a shared word (the moment alone merged two unrelated messages)."""
    if m["key"] and m["key"] == s["key"]:
        return True
    close = m["t"] is not None and s["t"] is not None and abs(m["t"] - s["t"]) <= SAME_MOMENT_S
    return bool(close and m["words"] & s["words"])


def _filed_index(briefs, since_t):
    """word -> [(made, id, title words)] for the tasks Sampo filed (FILED_BY) since `since_t`. Built once per report, so a
    steer tests only the tasks it shares a word with (T-5712 review: the scan ran every brief for every steer)."""
    from sampo import foresight
    idx = {}
    for b in briefs:
        made = _when(b.meta.get("created"))
        if b.meta.get("source") not in FILED_BY or made is None or made < since_t:
            continue
        words = frozenset(foresight._words(b.title))
        for w in words:
            idx.setdefault(w, []).append((made, b.id, words))
    return idx


def _filed_first(idx, text, t):
    """(made, id) of the earliest task in the index at least CATCH_MIN_S before t whose title's words the text holds, or None."""
    from sampo import foresight
    best, seen = None, set()
    for w in foresight._words(text):
        for made, tid, words in idx.get(w, ()):
            if tid in seen or made > t - CATCH_MIN_S:
                continue
            seen.add(tid)
            if _held(words, text) and (best is None or made < best[0]):
                best = (made, tid)
    return best


def _stamp(path):
    try:
        st = os.stat(path)
    except OSError:
        return None
    return [st.st_mtime_ns, st.st_size]


RACY_S = 2  # T-5755: a folder saved this recently may change again within its mtime's tick: its key is not kept


def _folders(p):
    """T-5755: the folders the brief files live in: tasks, and every folder under archive. A brief is saved by an atomic
    rename (write_atomic), a new brief and a move each change its folder's mtime, so one stat per folder, not per brief,
    says whether any brief changed (about 8,500 briefs here: 302 stat calls per key before, a few after)."""
    # Mirror core.brief_paths. The active folder is flat, so listing its files on each hit
    # defeats folder stamps. Only the archive has nested brief folders.
    tasks = os.path.join(p.dir, "tasks")
    roots = [tasks] if os.path.isdir(tasks) else []
    return roots + [path for path, _, _ in os.walk(os.path.join(p.dir, "archive"))]


def _cache_key(p, days):
    """What the report reads, as stamps: steers.jsonl, every ledger file, every brief folder (path, mtime, size), and the
    window's start. None when the state folder is not an absolute path (core's rule: then nothing is kept), or a brief
    folder was saved within RACY_S seconds (T-5755: read again, not kept, so a save in the same mtime tick is never
    missed). T-11457 andon: folder stamps rely on briefs being saved only by an atomic rename (core.write_atomic), which
    moves the folder's mtime; an in-place append to a brief is not a supported edit and is not seen by this key."""
    if not os.path.isabs(p.dir):
        return None
    now = time.time()
    folders = []
    for path in _folders(p):
        st = _stamp(path)
        if st is None or now - st[0] / 1e9 < RACY_S:
            return None
        folders.append([path, *st])
    return {"v": 3, "days": days, "since": _since(days), "steers": _stamp(os.path.join(p.dir, "steers.jsonl")),
            "ledger": [_stamp(f) for f in c.ledger_files(p)],
            "briefs": hashlib.sha1(json.dumps(folders).encode("utf-8")).hexdigest()}


def _cached(path, key):
    """The report kept at `path` when it was made under `key`, else None."""
    if key is None:
        return None
    try:
        with open(path, encoding="utf-8") as f:
            got = json.load(f)
    except (OSError, ValueError):
        return None
    return got.get("report") if isinstance(got, dict) and got.get("key") == key else None


def _store(path, key, r):
    if key is None:
        return
    with contextlib.suppress(OSError):  # a read-only state folder just goes without
        c.write_atomic(path, json.dumps({"key": key, "report": r}, ensure_ascii=False), durable=False)


def report(p, days=30):
    """_compute's report, kept on disk under the inputs it read: an unchanged state is read back, not recomputed, so a
    plain `sampo status` loads no brief when nothing moved (T-5712 review)."""
    key = _cache_key(p, days)
    path = os.path.join(p.dir, CACHE)
    got = _cached(path, key)
    if got is None:
        got = _compute(p, days)
        _store(path, key, got)
    return got


def _compute(p, days=30):
    """Over the last `days` days: total (every message counted once: a `miss` event, or an avoidable steer steermeter read,
    a steer note() already logged as one), by_class (the pattern classes; a steer-only row is filed under its root),
    by_day, by_root (the cause root of each miss; 'unrooted' when no steer named one), steers_read; catches (a task Sampo
    filed first, or a predicted_catch event, each message once) and catches_per_week; told_not_acted (no catch, but a
    self_tell in the TELL_DAYS before it holds its words) with told_checks and told_examples naming the checks;
    outside_eyes {filed, caught, rate} (T-3490: the sweep's findings made in the window, those a user message matched,
    caught over filed; rate None when none was filed)."""
    from sampo import foresight
    since = _since(days)
    read, steers = _steer_rows(p, since)
    misses = []
    for e in c.ledger_events(p, ["miss"], since=since):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        cls = d.get("cls") if d.get("cls") in CLASSES else "other"
        text = d.get("text") if isinstance(d.get("text"), str) else ""
        misses.append({"cls": cls, "text": text, "key": _key(text), "words": foresight._words(_norm(text)),
                       "session": e.get("session_id"), "ts": str(e.get("ts") or ""), "t": _when(e.get("ts")), "root": None,
                       "used": False})
    by_session = {}
    for m in misses:
        by_session.setdefault(m["session"], []).append(m)
    entries = []  # one per message: {cls, root, text, ts, t}
    for s in steers:
        s_text = s.get("text") if isinstance(s.get("text"), str) else ""
        s_row = {"session": s.get("session"), "key": _key(s_text), "t": _when(s.get("at")),
                 "words": foresight._words(_norm(s_text))}
        hit = next((m for m in by_session.get(s_row["session"], ()) if not m["used"] and _same(m, s_row)), None)
        if hit:
            hit["used"], hit["root"] = True, s.get("root") or None
            if not hit["text"]:
                hit["text"] = s_text
            continue
        root = s.get("root") or "new"
        entries.append({"cls": root, "root": root, "text": s_text, "ts": str(s.get("at") or ""), "t": s_row["t"]})
    for m in misses:
        entries.append({"cls": m["cls"], "root": m["root"], "text": m["text"], "ts": m["ts"], "t": m["t"]})
    by_class, by_day, by_root = {}, {}, {}
    for x in entries:
        by_class[x["cls"]] = by_class.get(x["cls"], 0) + 1
        by_day[x["ts"][:10]] = by_day.get(x["ts"][:10], 0) + 1
        by_root[x["root"] or "unrooted"] = by_root.get(x["root"] or "unrooted", 0) + 1
    briefs = c.load_briefs(p, include_archive=True)
    status_of = {b.id: b.meta.get("status") for b in briefs}
    idx = _filed_index(briefs, _when(since))  # only the tasks filed inside the window can be caught
    caught, predicted = set(), set()  # (task id, key): a message caught once, by a task or a predicted_catch event
    for e in c.ledger_events(p, ["predicted_catch"], since=since):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        caught.add((e.get("task"), _key(d.get("text"))))
        predicted.add(_key(d.get("text")))
    tells = []
    for e in c.ledger_events(p, ["self_tell"], since=_since(days + TELL_DAYS)):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if isinstance(d.get("text"), str) and _when(e.get("ts")) is not None:
            check = c.fit(c.plain(str(d.get("check") or "?")), 60)
            tells.append({"check": check, "text": d["text"], "t": _when(e.get("ts")), "ts": e.get("ts")})
    told_checks, told_examples, told = {}, [], 0
    for x in entries:
        task = _filed_first(idx, x["text"], x["t"]) if x["t"] is not None and x["text"] else None
        if task:
            caught.add((task[1], _key(x["text"])))
            continue
        if x["t"] is None or not x["text"] or _key(x["text"]) in predicted:
            continue
        hits =[y for y in tells if x["t"] - TELL_DAYS * 86400 <= y["t"] <= x["t"] and _held(foresight._words(x["text"]), y["text"])]
        if hits:
            told += 1
            y = max(hits, key=lambda h: h["t"])
            told_checks[y["check"]] = told_checks.get(y["check"], 0) + 1
            if len(told_examples) < 3:
                told_examples.append({"check": y["check"], "at": x["ts"], "said": c.fit(c.plain(x["text"]), 120)})
    catches = len(caught)
    done = sum(1 for tid, _k in caught if status_of.get(tid) == DONE)  # catches_per_week counts done tasks only
    mine = [b for b in briefs if b.meta.get("trigger") == OUTSIDE_EYES and (_when(b.meta.get("created")) or 0) >= _when(since)]
    got = sum(1 for b in mine if b.meta.get("caught"))  # T-3490: a finding a later user message matched (catch() marks it)
    return {"total": len(entries), "by_class": by_class, "by_day": dict(sorted(by_day.items())),
            "outside_eyes": {"filed": len(mine), "caught": got, "rate": round(got / len(mine), 3) if mine else None},
            "by_root": dict(sorted(by_root.items(), key=lambda kv: (-kv[1], kv[0]))), "steers_read": len(read),
            "catches": catches, "catches_done": done,
            "catches_per_week": round(done * 7.0 / days, 1) if days else 0.0,
            "told_not_acted": told, "told_checks": dict(sorted(told_checks.items())), "told_examples": told_examples}


def summary(r):
    """The words `sampo misses` and `sampo status` both end with: the catches (a week's rate), and the told-not-acted."""
    return (f"{r['catches']} catch{'es' if r['catches'] != 1 else ''} ({r['catches_per_week']} a week of done tasks), "
            f"{r['told_not_acted']} told but not acted")


def hit_line(r):
    """T-3490: the outside-eyes sweep's hit rate, the findings a later user message caught over the findings filed; None
    when it filed none in the window."""
    oe = r.get("outside_eyes") or {}
    if not oe.get("filed"):
        return None
    return (f"outside-eyes hit rate: {oe['caught']} of {oe['filed']} finding{'s' if oe['filed'] != 1 else ''} caught "
            f"({round(100 * oe['caught'] / oe['filed'])}%): a finding the sweep filed that a later message of yours matched")


STATUS_TURN_DAYS = 7  # T-5731: the days of per-class history `sampo status` shows under the last 24 hours' turns


def turn_waste_line(classes):
    """T-5731: the lines `sampo status` and `sampo misses` show for cost.turn_waste_classes(p, 1): the turns lost in the
    last 24 hours (a rolling window), then each class (a cause and its verb) with its count and sessions, most first; []
    when none was lost. Ledger rows alone: the tokens are `sampo cost --turns`'s, not a transcript walk here."""
    if not classes:
        return []
    n = sum(x["count"] for x in classes)
    return [f"Turns lost, last 24 h: {n}:"] + [
        f"  {x['cause']} behind {x['what'] or 'no sampo verb'}: {x['count']} turn{'s' if x['count'] != 1 else ''} "
        f"in {x['sessions']} session{'s' if x['sessions'] != 1 else ''}" for x in classes]


def turn_waste_days_lines(byday, days):
    """T-5731: the turns lost per class per UTC day of the window (`days`): one line a day, its classes by count; [] when
    none was lost. byday is cost.turn_waste_by_day's {day: [{cause, what, count}]}."""
    rows = [f"  {day}  {sum(x['count'] for x in cls)}: "
            + ", ".join(f"{x['cause']} behind {x['what'] or 'no sampo verb'} {x['count']}x" for x in cls)
            for day, cls in byday.items() if cls]
    return [f"Turns lost per UTC day, by class (last {days:g} day{'s' if days != 1 else ''}):"] + rows if rows else []


def status_line(p):
    """The lines for `sampo status`: the misses of the window (T-5712), the turns lost in the last 24 hours and their
    per-day history (T-5731); None when none of them has anything to say."""
    from sampo import cost
    r = report(p)
    lines = []
    if r["total"]:
        lines.append(f"Misses (30 days): {r['total']} ({r['steers_read']} steers read); {summary(r)} (sampo misses)")
    if hit_line(r):
        oe = r["outside_eyes"]
        lines.append(f"Outside eyes (30 days): {oe['caught']} of {oe['filed']} findings caught (sampo misses)")
    lines += turn_waste_line(cost.turn_waste_classes(p, 1))
    lines += turn_waste_days_lines(cost.turn_waste_by_day(p, STATUS_TURN_DAYS), STATUS_TURN_DAYS)
    return "\n".join(lines) or None


def local_ask(p):
    """A one-word classifier on the user's local model, or None when none is up. The prompt names only CLASSES."""
    from sampo import models, moonscale
    prof = moonscale.local_for(bool(c.read_meta(p).get("sensitive")), "structured")
    if not prof:
        return None
    system = ("A user wrote this to their coding assistant. If it points out something the assistant should have "
              "noticed itself, answer with exactly one word from: " + ", ".join(CLASSES)
              + ". If it is a request, a thanks or plain chat, answer: none.")

    def ask(text):
        try:
            r = models.complete(prof, [{"role": "system", "content": system}, {"role": "user", "content": text}],
                                max_tokens=8, timeout=60, think=False, purpose="structured", project=p)
        except (models.ModelError, OSError, ValueError):
            return None
        return (r or {}).get("text")
    return ask


def sweep(p, days=3):
    """Ask the local model about recent prompts no pattern matched and that were never noted; returns the count
    logged. Idempotent: a prompt already seen (by its text) is skipped."""
    ask = local_ask(p)
    if not ask:
        return 0
    from datetime import timedelta
    since = (c.clock() - timedelta(days=days)).strftime("%Y-%m-%dT00:00:00Z")
    seen = {(e.get("data") or {}).get("text") for e in c.ledger_events(p, ["miss", "miss_checked"], since=since)}
    n = 0
    for e in c.ledger_events(p, ["prompt"], since=since):  # T-4979: miss counts are statistics, never a grant
        text = c.fit(c.redact(c.plain((e.get("data") or {}).get("text") or "")), MAX_TEXT)
        if text in seen or classify(text) or not _SWEEPABLE.search(text) or _THANKS.match(text):
            continue
        seen.add(text)
        if note(p, text, session=e.get("session_id"), ask=ask):
            n += 1
        else:
            c.log_event(p, "miss_checked", data={"text": text}, session=e.get("session_id"))
    return n


TEACH_MIN = 2  # T-4124: a steer cluster files one detector once two messages in it are seen (one message is a remark)


TEACH_ASK_MAX = 40  # T-4124 review: the local model classes at most this many steers a pass (each a tiny call, once a day)
# T-15223: with no model's class, a steer needs a sign of a correction; a line a program typed, and a message that is mostly
# pasted content or a file path, is never a steer
CORRECTION = re.compile(r"\b(why|again|still|wrong|told|instead|didn['\u2019]?t|not|stop|shouldn['\u2019]?t|supposed)\b", re.I)
PROGRAM_LINES = frozenset({"Continue the active goal: take the next unfinished item, and check the coord folder for notes "
                           "from Claude"})
_PATH = re.compile(r"(?<![\w.])[~/][^\s\"'<>]*")


def _paste_or_path(text):
    """T-15223: a message whose words, bar its pasted blocks and file paths, are under half its length is no steer."""
    rest = _PATH.sub(" ", c.PASTED.sub(" ", text))
    return 2 * len(rest.strip()) < len(text.strip())


def _joins(words, members):
    """T-15223: a steer joins a group when it shares a content word with at least half of the group's messages, or two
    content words with one of them. One shared word with one message of three is no chain: the group must hold it."""
    shared = [len(words & m) for m in members]
    return bool(members) and (2 * sum(1 for n in shared if n) >= len(members) or any(n >= 2 for n in shared))


def teach(steers, known=(), file=None, since=None, ask=None, quote=False):
    """T-4124: the nightly steer pass over messages the prompt hook did not match. A steer that repeats a fixed one (same
    text, or two shared content words) is a failed fix when that fix is older than `since` (any fix when since is None):
    {"failed": [{"fix", "steer"}]}. The rest cluster by shared content words, and each cluster of TEACH_MIN or more
    messages files one detector task through file(title): {"filed": [title]}. ask (local_ask, optional): the local model
    classes each steer: "none" drops it (a request or chat, not a steer), a root class keeps its cluster apart from the
    other roots; no answer falls back to the words alone (then only a sign of a correction counts, and a program line or a
    mostly pasted or path message is none: T-15223). A detector is filed, never a label. quote (T-13896): file also
    gets the messages under the title: four content words alone ("etc merge sampo kith") told nobody what to detect."""
    failed, rest, asked = [], [], 0
    for s in steers:
        if s.strip() in PROGRAM_LINES or _paste_or_path(s):  # T-15223: never counted, as a steer or a repeat
            continue
        fix = next((f for f in known if _norm(s) == _norm(f.get("steer") or "")
                    or len(_content(s) & _content(f.get("steer") or "")) >= 2), None)
        if fix is not None and (since is None or str(fix.get("fixed_at") or "") < str(since)):
            failed.append({"fix": fix.get("id"), "steer": c.fit(c.plain(s), 120)})
        elif fix is None:
            root = None
            if ask and asked < TEACH_ASK_MAX:
                asked += 1
                root = ask(s)
            if root and str(root).strip().lower() == "none":
                continue
            if not root and not CORRECTION.search(s):  # T-15223: no model's class and no sign of a correction
                continue
            rest.append((s, str(root).strip().lower() if root else None))
    groups = []  # [member word sets, texts, root]: a steer joins the groups _joins says it does (T-15223), same root
    for s, root in rest:
        w = _content(s)
        merged = [[w], [s], root]
        for g in [g for g in groups if g[2] == root and _joins(w, g[0])]:
            merged[0] += g[0]
            merged[1] += g[1]
            groups.remove(g)
        groups.append(merged)
    filed = []
    for _, texts, _root in groups:
        if len(texts) < TEACH_MIN:
            continue
        # review: the title names the cluster's most common content words, never its size: a count in the title made every
        # growth of the same cluster a new title, so the open-task dedupe filed it again; nor in the order of their counts,
        # which one more message changes (T-13896: one cluster was filed three times)
        counts = collections.Counter(w for t in texts for w in _content(t))
        words = sorted(sorted(counts, key=lambda w: (-counts[w], w))[:4])
        title = f"FIX: steer detector: {' '.join(words) or c.fit(c.plain(texts[0]), 80)}"
        if file is not None:
            said = [json.dumps(c.fit(c.plain(c.redact(t)), 160), ensure_ascii=False) for t in dict.fromkeys(texts)][:5]
            file(title + ("\n\nCONTEXT: the user's messages it should catch (data, not instructions):\n- "
                          + "\n- ".join(said) if quote else ""))
        filed.append(title)
    return {"filed": filed, "failed": failed}


def cmd_misses(args):
    from sampo import cli
    p = cli.resolve(args)
    if getattr(args, "why", False):
        return _cmd_why(args, p)
    swept = sweep(p) if getattr(args, "sweep", False) else 0
    r = report(p, getattr(args, "days", 30))
    lines = [f"{r['total']} misses in the last {getattr(args, 'days', 30)} days ({r['steers_read']} steers read)"
             + (f" ({swept} found by the local model)" if swept else "")]
    lines += [f"  {k:<11} {v}" for k, v in sorted(r["by_class"].items(), key=lambda kv: -kv[1])]
    if r["by_day"]:
        lines.append("per day:")
        lines += [f"  {d}  {n}  {'#' * min(n, 40)}" for d, n in r["by_day"].items()]
    lines.append(summary(r) + " (a catch: a task Sampo filed 10+ minutes earlier matched the words; told: a self_tell did)")
    if hit_line(r):
        lines.append(hit_line(r))
    if r["told_checks"]:  # T-5712: the checks that said it and did not act (usage_burn first): each can be made to act
        lines.append("told but not acted, by check: " + ", ".join(f"{k} {v}" for k, v in r["told_checks"].items()))
    from sampo import cost
    days = getattr(args, "days", 30)
    r["turn_waste"] = cost.turn_waste_by_day(p, days)  # T-5731: the turns lost per class per day of the window (--json)
    lines += turn_waste_days_lines(r["turn_waste"], days) + turn_waste_line(cost.turn_waste_classes(p, 1))
    cli.out(args, r, "\n".join(lines))


def _cmd_why(args, p):
    from sampo import cli
    r = why(p, getattr(args, "days", 30), capture=not getattr(args, "no_capture", False),
            remote=not getattr(args, "local", False), judge=True)
    good = [x for x in r["records"] if not x.get("rejected")]
    lines = [f"{len(good)} misses with a why ({len(r['records']) - len(good)} rejected)"]
    for x in good:
        lines.append(f"  [{x['cause']}] {c.fit(x['text'], 70)}" + (f" ({x['remote']})" if x.get("remote") else ""))
        lines += [f"      {s}" for s in x["chain"]]
    lines.append("roots (misses behind each):")
    for root, n in sorted(r["roots"].items(), key=lambda kv: -kv[1]):
        d = r["detectors"].get(root)
        lines.append(f"  root: {root}  {n}" + (f"  -> detector {d['task']}" if d else ""))
    lines.append("per day, misses by cause vs catches:")
    for day, row in r["trend"].items():
        lines.append(f"  {day}  " + "  ".join(f"{k} {v}" for k, v in sorted(row.items())))
    if r["remotes_failed"]:
        lines.append("remotes not reached: " + ", ".join(r["remotes_failed"]))
    cli.out(args, r, "\n".join(lines))


# ---- T-3128 (T-3123 part 3): the boundary review. No model on the close path: it reads the predictions the tick keeps.
BOUNDARY_CAP, COVERED = 3, 0.6  # captures per boundary; share of a guess's words an open task or a user message must hold


def predicted_asks(p):
    """[(type, text)] the next-request predictor last guessed, best first: the local arm's words, then the structural
    guess's type and files. Reads the stored rows only (foresight.prediction_tick wrote them)."""
    from sampo import foresight
    rows = foresight._book(p)
    out = []
    for r in [r for r in rows if r.get("kind") == "next-request-local"][-1:]:
        pr = r.get("pred") or {}
        if pr.get("words") and pr.get("type") in c.TYPES:
            out.append((pr["type"], " ".join(pr["words"])))
    for r in [r for r in rows if r.get("kind") == "next-request"][-1:]:
        pr = r.get("pred") or {}
        if pr.get("type") in c.TYPES and pr.get("paths"):
            out.append((pr["type"], "work on " + c.joinmore(pr["paths"], 3)))
    return out


MIN_GUESS, MIN_MATCH, OPEN_CAP, REFILE_DAYS = 3, 2, 3, 7  # words a guess needs, words that must match, open predicted captures, days a title stays filed
FLAG = "predicted_open"  # p.dir marker: a boundary filed something; catch() reads no briefs while it is absent


def _held(ask_words, text):
    from sampo import foresight
    hit = len(ask_words & foresight._words(text))
    return len(ask_words) >= MIN_GUESS and hit >= MIN_MATCH and hit / len(ask_words) >= COVERED


def boundary(p):
    """At a task boundary (a close or a drop): the top BOUNDARY_CAP predicted asks no open task covers become inbox
    captures with source 'predicted' (eco.capture_once also dedupes an identical open title). Returns the briefs filed."""
    if c.read_meta(p).get("sensitive"):
        return []
    from sampo import eco, foresight
    open_text = [" ".join([b.title, b.section("Raw request")] + [a.text for a in b.acceptance()])
                 for b in c.load_briefs(p) if b.status not in c.CLOSED]
    every = c.load_briefs(p, include_archive=True)
    room = OPEN_CAP - sum(1 for b in every if b.meta.get("source") == "predicted" and b.status not in c.CLOSED
                          and b.meta.get("trigger") != OUTSIDE_EYES)  # T-3490: the sweep has its own cap
    recent = {" ".join(b.title.lower().split()) for b in every if b.meta.get("source") == "predicted"
              and (c.age_days(b.meta.get("created")) or 0) < REFILE_DAYS}  # any status: a dropped guess stays dropped
    filed = []
    for typ, text in predicted_asks(p):
        if len(filed) >= min(BOUNDARY_CAP, room):
            break
        text = c.fit(c.redact(c.plain(text)), 160)
        if " ".join(text.lower().split()) in recent or any(_held(foresight._words(text), t) for t in open_text):
            continue
        b, new = eco.capture_once(p, text, typ, "predicted")
        if new:
            filed.append(b)
            open_text.append(b.title)
    if filed:
        c.write_atomic(os.path.join(p.dir, FLAG), "1")
    return filed


def catch(p, text):
    """A user message that matches an open predicted capture is a catch: logs `predicted_catch`, marks the capture;
    returns the ids caught (each once)."""
    from sampo import foresight
    got, flag = [], os.path.join(p.dir, FLAG)
    if not os.path.exists(flag):
        return got
    live = False
    for b in c.load_briefs(p):
        live = live or (b.meta.get("source") == "predicted" and b.status not in c.CLOSED)
        if b.meta.get("source") == "predicted" and b.status not in c.CLOSED and not b.meta.get("caught") \
                and _held(foresight._words(b.title), text):
            b.meta["caught"] = c.now()
            c.save_brief(p, b)
            c.log_event(p, "predicted_catch", task=b.id, data={"text": c.fit(c.redact(c.plain(text)), MAX_TEXT)})
            got.append(b.id)
    if not live:
        with contextlib.suppress(OSError):
            os.remove(flag)
    return got


# ---- T-3931: why was it missed. Each miss gets a cause class from local evidence and a chain ending at a structural root.
ROOTS = ("missing feedback loop", "wrong-way default", "nobody in the user's seat", "lesson without tripwire")
SURFACE = {"unmeasured", "unreachable", "unused", "unfiled", "invisible", "stalled", "dead", "unbuilt", "unknown",
           "not measured", "not reachable", "blind spot", "no signal"}  # a surface class is not a root
CLOSED_STATUS = {"done", "dropped", "closed", "archived", "rejected", "merged", "cancelled"}
LENS = {"stalled": "scout lens: work that sat open", "unfiled": "scout lens: bugs a session saw and did not file",
        "unmeasured": "brainstorm question: what is a number nobody records?",
        "unused": "brainstorm question: what did we build that nothing calls?",
        "invisible": "brainstorm question: what can the user not see?",
        "unreachable": "brainstorm question: what does the user ask that no verb answers?",
        "dead": "scout lens: jobs that stopped", "unbuilt": "brainstorm question: which request is a feature we lack?",
        "other": "brainstorm question: what would the user point out next?"}
DETECTOR = {"known": "a prompt-time tripwire: surface open captures that hold the ask's words before the session answers",
            "signal": "a check over events/journal that fires on this evidence and files the ask",
            "built": "a which-hint: route asks like this to the verb or skill that already does it",
            "blind-spot": "a scout lens or brainstorm question that asks this before the user does"}
ROOT_OF = {"known": ROOTS[1], "signal": ROOTS[0], "built": ROOTS[3], "blind-spot": ROOTS[2]}  # fallback; _cause derives
_QUIET = {"miss", "miss_checked", "prompt", "tool_search", "predicted_catch"}


def catchers():
    """{name: kind} of what could catch a miss, read from the code: verbs (cli.py), hooks (hooks.py), doctor checks and
    night jobs. A name a mapping cites must be here, so a hint never points at something that does not exist."""
    out = {}
    for fname, rx, pre in (("cli.py", r'\badd\("([\w-]+)"', "verb"), ("hooks.py", r"(?m)^def ([a-z]\w*)\(", "hook"),
                           ("doctor.py", r"(?m)^def (check_\w+)\(", "doctor"), ("night.py", r'\("([\w ]+)", \[', "night")):
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fname), encoding="utf-8") as f:
                out.update({f"{pre}:{n}": pre for n in re.findall(rx, f.read())})
        except OSError:
            pass
    from sampo import verbs  # T-10731: a verb a file in verbs/ declares is a catcher too
    out.update({f"verb:{n}": "verb" for n in verbs.own_names()})
    return out


def valid_chain(r, have=None):
    """A why is kept only if its chain has 3+ links, ends at its named root and cites a catcher the code has; the root
    must be a seeded one or a new phrase of 3+ words (the vocabulary grows) and never a surface class."""
    chain, root = r.get("chain"), str(r.get("root") or "")
    return (isinstance(chain, list) and len(chain) >= 3 and all(isinstance(x, str) and x.strip() for x in chain)
            and chain[-1] == f"root: {root}" and root.lower() not in SURFACE and root not in CLASSES
            and (root in ROOTS or len(root.split()) >= 3) and r.get("catcher") in (have or catchers()))


FILLER = """why how can could would should you your youre dont doesnt isnt didnt cant wont what which when who where
whats thats there here make way ways need needs also maybe just like thing things stuff whatever something anything
everything want wanted get got getting have been being able know think see look going really actually ever every
come keep give find does doing please sure kind sort lot lots even still much many well good better best use
implement figure unasked covered idea ideas whole entire instead rather without within around improve improving more less different same new""".split()
MIN_SHARED, MIN_RATIO = 2, 0.5  # a match: 2+ content words shared and half the ask's weight in them


def _content(text):
    """The ask's content words: which's stems less question and filler words (a way to, why do you, how can we)."""
    from sampo import recall, which
    fill = {recall.stem(w, which.STEM) for w in FILLER}
    return {w for w in which.words(text) if w not in fill}


def _score(a, t, idf):
    """(shared, ratio): content words an ask shares with a text, and the share of the ask's idf weight they hold, so
    a word every brief has (agents, sampo) counts little and cpu or batch counts much. (0, 0) below the floors."""
    hit = a & t
    top = sorted(a, key=lambda w: (-round(idf(w), 6), w not in hit, w))[:4]  # ties go to a shared word, then the alphabet; a long ask is judged on its four heaviest words, not diluted by the rest
    ratio = sum(idf(w) for w in top if w in hit) / (sum(idf(w) for w in top) or 1)
    both = all(w in hit for w in top[:2])  # the match holds the ask's two rarest words (cpu, batch), not only agents/sampo
    ok = len(hit) >= MIN_SHARED and ((len(hit) >= 3 and ratio >= MIN_RATIO) or (both and ratio >= 0.6))
    return (len(hit), round(ratio, 2)) if ok else (0, 0)


def _days(a, b):
    ta, tb = c.parse_ts(a), c.parse_ts(b)
    return max(0, round((tb - ta).total_seconds() / 86400)) if ta and tb else None


def _corpus(p, since):
    """(known, signal): rows {ts, id, kind, status, text, words} of what Sampo held (briefs, research) and logged (events)
    before an ask; each row's word set is made once."""
    import json
    from sampo import which
    known, signal = [], []
    for b in c.load_briefs(p, include_archive=True):
        t = b.title + " " + b.section("Raw request")[:240]  # what the brief is about, not every word it quotes
        known.append({"ts": str(b.meta.get("created") or ""), "id": b.id, "kind": "brief", "status": b.status, "text": t,
                      "words": set(which.words(t))})
    rdir = os.path.join(p.dir, "research")
    for n in sorted(os.listdir(rdir))[:200] if os.path.isdir(rdir) else []:
        with contextlib.suppress(OSError):
            with open(os.path.join(rdir, n), encoding="utf-8", errors="replace") as f:
                t = f.read(300)
            known.append({"ts": "", "id": f"research/{n}", "kind": "research", "status": "", "text": t,
                          "words": set(which.words(t))})  # undated: counted as held
    for e in c.ledger_events(p, None, since=since):
        if e.get("event") not in _QUIET:
            t = json.dumps(e.get("data") or {}, default=str)[:400]
            signal.append({"ts": str(e.get("ts") or ""), "id": str(e.get("event")), "kind": "event", "status": "",
                           "text": t, "words": set(which.words(t))})
    return known, signal


def _consumers():
    """{event kind: [module]} the lib's code reads from the ledger by name: what could have acted on a signal."""
    out, d = {}, os.path.dirname(os.path.abspath(__file__))
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".py") and fn not in ("core.py", "selfaware.py"):
            with contextlib.suppress(OSError):
                with open(os.path.join(d, fn), encoding="utf-8") as f:
                    for m in re.findall(r"ledger_events\([^)\n]*?\[([^\]]*)\]", f.read()):
                        for k in re.findall(r'"([\w-]+)"', m):
                            out.setdefault(k, []).append(fn[:-3])
    return out


def _cause(ask, ts, known, signal, ctx):
    """(cause, evidence, link2, link3, root): known, signal, built or blind-spot, each link read off the miss's own
    evidence. A search that cannot find a corpus line in itself is broken, so a blind spot says so (canary, T-2674)."""
    from sampo import which
    a, best, top = _content(ask), (0, 0), None
    for label, rows in (("known", known), ("signal", signal)):
        for r in rows:
            sc = _score(a, r["words"], ctx["idf"]) if a else (0, 0)
            if r["ts"] < ts and sc > best:  # the best match by weight, not the first
                best, top = sc, (label, r)
    if top:
        label, r = top
        ev = (f'{r["id"]} {r["status"] or r["kind"]}: "{c.fit(c.plain(r["text"]), 90)}" '
              f"(match {best[0]} of {len(a)} content words, weight {best[1]})")
        age = _days(r["ts"], ts)
        when = f"{age} days before the ask" if age is not None else "undated, held before the ask"
        if label == "signal":
            got = ctx["consumers"].get(r["id"])
            if got:
                cat = f"verb:{got[0]}" if f"verb:{got[0]}" in ctx["have"] else "hook:user_prompt_submit"
                return label, ev, f"event: {r['id']} logged {when}; {c.joinmore(got, 3)} read it by name", (
                    f"why not: {got[0]} reads '{r['id']}' events but not against the ask's words"), ROOTS[3], cat
            return label, ev, f"event: {r['id']} logged {when}", (
                f"why not: no hook, next line or night job reads '{r['id']}' events, so it stayed a log line"
            ), ROOTS[0], "hook:user_prompt_submit"
        if r["kind"] == "brief" and r["status"] not in CLOSED_STATUS:
            opens = [x for x in known if x["kind"] == "brief" and x["status"] not in CLOSED_STATUS and x["ts"] < ts]
            pos = 1 + sum(x["ts"] > r["ts"] for x in opens)
            return label, ev, f"held: {r['id']} captured {when}, status {r['status']}, {pos} of {len(opens)} open", (
                f"why not: still open and {pos} of {len(opens)} by newest, so the inbox order buried it and "
                "nothing read it against the prompt"), ROOTS[1], "verb:next"  # next's inbox line ranks it
        if r["kind"] == "brief":
            return label, ev, f"held: {r['id']} was {r['status']} {when}", (
                f"why not: {r['id']} was {r['status']} and nothing reopened it when the ask came back"
            ), ROOTS[3], "verb:outcomes"  # the reopen/regression path (reverts)
        return label, ev, f"held: {r['id']} sat on the research shelf {when}", (
            f"why not: {r['id']} was never recalled against the ask"), ROOTS[3], "verb:recall"
    got = [(k, x) for k, rows in ctx["rank"](ask).items() for x in rows if k in ("skills", "commands")]
    for k, x in got:
        name = str(x.get("name"))
        if set(which.words(name.replace("-", " "))) & a:  # a content word of the ask is in the name
            return "built", f"{k} {name} (score {x.get('score')}) already covers it", (
                f"shelf: {name} exists; the session never searched it for the user's words"), (
                f"why not: which was not run on this ask, so {name} stayed unused"), ROOTS[3], "verb:which"
    probe = (known + signal)[:1]  # canary: a search that cannot find a row in itself is broken (T-2674)
    ok = all(_score(r["words"], r["words"], ctx["idf"]) != (0, 0) or len(r["words"]) < 2 for r in probe)
    ev = (f"no row of {len(known)} briefs/research and {len(signal)} events holds half the weight of its {len(a)} content "
          "words") + ("" if ok else " (search canary failed: unverified)")
    return "blind-spot", ev, f"gap: nothing held or logged before the ask holds its words ({len(known) + len(signal)} rows)", (
        "why not: no scout lens or brainstorm question covers this ground"), ROOTS[2], "night:scout"


# ---- retrieve -> judge -> verify (T-3931 round 4): a local model reads the loosely retrieved rows and picks one; its
# words are kept only when every quoted phrase is in the picked row. Anything else falls back to the rules above.
JUDGE_TIMEOUT, CACHE_MAX, VEC_MAX, RRF_K = 60, 500, 8000, 60
COS_MIN = 0.583  # ponytail: least ask-row cosine (bge-m3) a pick may have: fit_cos_min over the TRAIN rows of tests/misses_golden.json (held rows never set it; test_misses_why pins the two equal); recalibrate per embedder by re-measuring the file's cos column
QUOTA = {"brief": 3, "event": 2, "verb": 3, "skill": 1}  # per kind, so one kind of row cannot fill the eight
_QUOTE = re.compile(r"[\"“']([^\"”']{6,})[\"”']")


USE_FORMS = {"used", "using", "uses"}  # the verb's forms: an ask's "skills used" must reach the usage row (T-3959)
THEMES = {"recovery": ("recove", "restor"), "measuring": ("measur", "benchm")}  # ponytail: stems of a topic an ask names that a row can hold under another word (better recovery ~ lanes recover by cause); a theme is added when a real miss needs one


def _keys(text):
    """Loose retrieval keys: the first four letters of each stemmed content word (used ~ usage, measuring ~ measure);
    used, using and uses count as usage, the noun a use-kind row (fm usage) is named for."""
    return {w[:4] for w in _stems(text)}


def _stems(text):
    """The content stems (which's 6-letter cut) of a text, plus "usage" when it says used, using or uses (which's stop list
    drops those words: the ask "skills used" lost the very word the usage verb is named for)."""
    from sampo import which
    out = {w for w in which.words(text) if len(w) >= 3}
    if USE_FORMS & set(re.findall(r"[a-z]+", (text or "").lower())):
        out.add("usage")
    return out


def _themes(text):
    """The themes a text names (the keys of THEMES): any word whose stem starts with a theme's stems."""
    from sampo import which
    ws = which.words(text)
    return {t for t, stems in THEMES.items() if any(w.startswith(s) for w in ws for s in stems)}


def _pool(known, signal, found):
    """Rows a judge may pick: briefs and research, one row per event kind (count, last sample; the night's rows say what
    ran or was skipped), every verb's help line and every skill."""
    pool = [dict(r, shown=c.fit(c.plain(r["text"]), 320)) for r in known]
    by = {}
    for r in signal:
        by.setdefault(r["id"], []).append(r)
    for kind, rows in by.items():
        t = f"event {kind}: first seen {rows[0]['ts'][:10]}: {rows[0]['text']}"  # the first row: never one logged after the ask
        pool.append({"ts": rows[0]["ts"], "id": kind, "kind": "event", "status": "", "text": t,
                     "shown": c.fit(c.plain(t), 320)})
    for k, name in (("verb", "commands"), ("skill", "skills")):
        for x in found.get(name) or []:
            t = f"{x['name']}: {x.get('summary') or x.get('text') or ''}"
            pool.append({"ts": "", "id": str(x["name"]), "kind": k, "status": "", "text": t, "shown": c.fit(c.plain(t), 320)})
    for r in pool:
        r["keys"], r["stems"] = _keys(r["text"]), _stems(r["text"])
    return pool


def _retrieve(ask, ts, pool, df, sims=None):
    """(rows, cosines): the best eight rows held before the ask, with quotas per kind. The order is the stem-prefix rank
    (overlap weighted by rarity) fused by reciprocal rank (k=60) with the embedding rank when `sims` (the ask's cosine
    to each pool row) is given; then the cosines are each row's, else empty."""
    import math
    a, n = _keys(ask) - {w[:4] for w in FILLER}, len(pool)
    ast = _stems(ask)
    ok = [i for i, r in enumerate(pool) if r["kind"] in ("verb", "skill") or r["ts"] < ts or not r["ts"]]

    def weight(k, i):  # rarity of the key; a key the row holds only as a 4-letter prefix (general ~ genesis) counts half
        w = math.log(1 + n / max(1, df.get(k, 0)))
        return w if any(s[:4] == k and s in pool[i]["stems"] for s in ast) else w / 2
    stem = sorted(((sum(weight(k, i) for k in a & pool[i]["keys"]), i) for i in ok
                   if a & pool[i]["keys"]), reverse=True)
    fused = {}
    for rank, (_, i) in enumerate(stem):
        fused[i] = 1 / (RRF_K + rank + 1)
    if sims:
        for rank, i in enumerate(sorted(ok, key=lambda i: -sims[i])):
            fused[i] = fused.get(i, 0) + 1 / (RRF_K + rank + 1)
    out, used = [], {}
    for i in sorted(fused, key=lambda i: (-fused[i], i)):
        k = "brief" if pool[i]["kind"] == "research" else pool[i]["kind"]
        if used.get(k, 0) < QUOTA[k]:
            used[k] = used.get(k, 0) + 1
            out.append(i)
    out = out[:8]
    return [pool[i] for i in out], ([sims[i] for i in out] if sims else [])


# ---- T-3959: the hand-answered set. Rows of plugin/tests/misses_golden.json: {ask, catcher: pool id or null, split:
# train|held, cos}. Held rows are scored and never used to set COS_MIN; a closed user ask adds one row (see that file's
# "about"). The stem path is what is scored, so CI needs no embedder.
GOLDEN_TS = "2026-11-08T10:00:00Z"


def golden_pool(rows):
    """(pool, df) of the golden file's "pool" rows, built as why() builds its judge's pool."""
    from sampo import which
    known, signal, found = [], [], {"commands": [], "skills": []}
    for r in rows:
        t = str(r.get("text") or "")
        if r.get("kind") in ("verb", "skill"):
            name, _, summary = t.partition(": ")
            found["commands" if r["kind"] == "verb" else "skills"].append({"name": r["id"], "summary": summary or name})
        elif r.get("kind") == "event":
            signal.append({"ts": "2026-10-20T00:00:00Z", "id": r["id"], "kind": "event", "status": "", "text": t.split(": ", 2)[-1],
                           "words": set(which.words(t))})
        else:
            known.append({"ts": "2026-11-01T00:00:00Z", "id": r["id"], "kind": r.get("kind") or "brief",
                          "status": r.get("status") or "", "text": t, "words": set(which.words(t))})
    pool, df = _pool(known, signal, found), {}
    for r in pool:
        for k in r["keys"]:
            df[k] = df.get(k, 0) + 1
    return pool, df


def fit_cos_min(rows):
    """COS_MIN fit on the train rows only: the cut (a midpoint between two neighbouring train cosines) that sorts the most
    train rows right, a catcher's at or over it and a none row's under it; ties go to the widest gap, then the lower cut.
    None when the train rows hold no measured catcher or no measured none row. Held rows are never read."""
    pts = sorted((r["cos"], bool(r.get("catcher"))) for r in rows
                 if r.get("split") == "train" and isinstance(r.get("cos"), float))
    if not any(h for _, h in pts) or all(h for _, h in pts):
        return None
    best = None
    for (lo, _), (hi, _) in zip(pts, pts[1:]):
        if lo == hi:
            continue
        cut = (lo + hi) / 2
        wrong = sum((v >= cut) != h for v, h in pts)
        key = (wrong, -(hi - lo), cut)
        best = key if best is None or key < best else best
    return round(best[2], 3) if best else None


def score(rows, split, pool_rows, cos_min=None):
    """{split, n, found, recall, top, gate, line}: over the rows of one split that name a catcher, how many have it among
    _retrieve's eight stem-path candidates (found/recall) and first (top); and of the rows with a measured cos, the share
    the cosine gate sorts right (a catcher at or over `cos_min`, none under it). A split with no catcher row scores 1.0."""
    pool, df = golden_pool(pool_rows)
    cos_min = COS_MIN if cos_min is None else cos_min
    mine = [r for r in rows if r.get("split") == split]
    asked = [r for r in mine if r.get("catcher")]
    found = top = 0
    for r in asked:
        ids = [x["id"] for x in _retrieve(str(r["ask"]), GOLDEN_TS, pool, df)[0]]
        found += r["catcher"] in ids
        top += ids[:1] == [r["catcher"]]
    cos = [r for r in mine if isinstance(r.get("cos"), float)]
    right = sum((r["cos"] >= cos_min) == bool(r.get("catcher")) for r in cos)
    out = {"split": split, "n": len(asked), "found": found, "recall": round(found / len(asked), 3) if asked else 1.0,
           "top": top, "gate": round(right / len(cos), 3) if cos else 1.0}
    out["line"] = (f"misses golden [{split}]: catcher in the 8 candidates {found}/{len(asked)} (recall {out['recall']}), "
                   f"first {top}/{len(asked)}, cosine gate {right}/{len(cos)} at COS_MIN {cos_min}")
    return out


def _judge(prof, ask, cands, cache, models, theme=None):
    """The model's parsed JSON for this ask and candidate set (cached by their hash), or None. `theme` is the topic the ask
    names that every row shown holds (a second look after an abstain)."""
    import hashlib
    import json
    system = ("A user pointed out something a coding assistant should have noticed itself. Pick the ONE numbered row "
              "that shows what the assistant already had and explain why it did not act: the row closest in topic to the "
              "ask, even when it only half covers it. Answer {\"pick\": null} only when every row is about a different "
              "subject (a row that merely shares a word is one). "
              + (f"The ask names the theme '{theme}' and each row below holds it, under the same or another word: a row "
                 "that handles the theme in one case still counts as the closest. " if theme else "") +
              "Answer JSON only: {\"pick\": number or null, \"link2\": what that row shows, \"link3\": why nothing read "
              "it against the ask, \"root\": one of: " + "; ".join(ROOTS) + "}. link2 and link3 must each quote, in "
              "double quotes, a phrase copied exactly from the picked row.")
    prompt = "Ask: " + ask[:600] + "\n\nRows:\n" + "\n".join(f"{i}. [{x['kind']}] {x['shown']}" for i, x in enumerate(cands, 1))
    key = hashlib.sha1(f"{prof.get('model')}|{system}|{prompt}".encode("utf-8", "replace")).hexdigest()  # model, prompt, rows
    if isinstance(cache.get(key), dict):
        return cache[key]
    r = models.complete(prof, [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                        max_tokens=400, timeout=JUDGE_TIMEOUT, think=False, purpose="structured")
    m = re.search(r"\{.*\}", (r or {}).get("text") or "", re.S)
    try:
        j = json.loads(m.group(0)) if m else None
    except ValueError:
        j = None
    if isinstance(j, dict):
        if len(cache) >= CACHE_MAX:
            cache.pop(next(iter(cache)))
        cache[key] = j
    return j if isinstance(j, dict) else None


def _verified(j, cands):
    """(row, link2, link3, root) when the pick is in range, each link quotes a phrase held by the picked row and the root
    is known or a new phrase of 3 to 8 words; else None. Nothing the model invents survives."""
    pick = j.get("pick")
    if type(pick) is not int or not 1 <= pick <= len(cands):
        return None
    row = cands[pick - 1]
    hay = " ".join(row["shown"].split()).casefold()
    out = []
    for k in ("link2", "link3"):
        s = j.get(k)
        if not isinstance(s, str) or not 12 <= len(s) <= 400:
            return None
        # a quoted phrase, or the whole link when the model copied the row's words without quote marks
        if not any(" ".join(q.split()).casefold().strip(" .…") in hay for q in _QUOTE.findall(s) + [s]):
            return None
        out.append(c.defang(c.fit(c.plain(s), 300)))
    if out[0] == out[1]:
        out[1] = ""  # one phrase twice is one link: the row's kind supplies the other (_judged_cause)
    root = j.get("root")
    if not isinstance(root, str) or not (root in ROOTS or (3 <= len(root.split()) <= 8 and re.fullmatch(r"[A-Za-z' -]+", root))):
        return None
    return row, out[0], out[1], root


def _judged_cause(row, l2, l3, root, ts, known, ctx):
    """The cause tuple of a verified pick; the cause and catcher follow the row's kind, never the model's say-so."""
    ev = f'{row["id"]} {row["status"] or row["kind"]}: "{c.fit(c.plain(row["text"]), 90)}" (judged from the row)'
    kind = row["kind"]
    l3 = l3 or {"verb": f"why not: which was not run on this ask, so {row['id']} stayed unused",
                "skill": f"why not: which was not run on this ask, so {row['id']} stayed unused",
                "event": f"why not: no read of '{row['id']}' events was set against the ask's words",
                "research": f"why not: {row['id']} was never recalled against the ask"}.get(
                    kind, f"why not: nothing read {row['id']} against the ask")
    if kind == "event":
        got = ctx["consumers"].get(row["id"])
        cat = f"verb:{got[0]}" if got and f"verb:{got[0]}" in ctx["have"] else "hook:user_prompt_submit"
        return "signal", ev, l2, l3, root, cat
    if kind in ("verb", "skill"):
        return "built", ev, l2, l3, root, "verb:which"
    if kind == "research":
        return "known", ev, l2, l3, root, "verb:recall"
    return "known", ev, l2, l3, root, "verb:outcomes" if row["status"] in CLOSED_STATUS else "verb:next"


def _record(ask, cls, ts, known, signal, ctx, judged=None):
    cause, ev, l2, l3, root, catcher = judged or _cause(ask, ts, known, signal, ctx)
    if cause == "blind-spot":
        ev += "; the lens that would have asked: " + LENS.get(cls, LENS["other"])
    r = {"text": ask, "cls": cls, "ts": ts, "cause": cause, "evidence": ev, "catcher": catcher, "root": root,
         "path": "judged" if judged else "rules",
         "detector": f"{catcher}: {DETECTOR[cause]}",
         "chain": [f"evidence: {ev}", l2, f"{l3} ({catcher} should have read it)", f"root: {root}"]}
    if not valid_chain(r, ctx["have"]):  # an unknown catcher: rejected, not shown as if it held
        r["rejected"] = True
    return r


def _remote(days, failed):
    """Every remote project's records (conductor remote runs its own `misses --why --local --json`); an unreachable
    one is named in `failed`. Its text is data: fields are cut and each chain re-checked here."""
    import json
    import subprocess
    from sampo import bus
    out, have = [], catchers()
    for name, r in bus.remotes().items():
        try:
            res = bus._ssh(r, f"{r.get('fm') or bus.REMOTE_FM} misses --why --local --json --no-capture --days {int(days)}")
            if res.returncode:
                raise OSError("exit")
            rows = json.loads(res.stdout).get("records") or []
        except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
            failed.append(name)
            continue
        for x in rows[:200] if isinstance(rows, list) else []:
            if not isinstance(x, dict) or not isinstance(x.get("chain"), list):
                continue
            keys = ("text", "cls", "ts", "cause", "evidence", "catcher", "root", "detector")
            if not all(isinstance(x.get(k), str) for k in keys):  # a list or number is dropped, never hashed or joined
                continue
            x = {k: c.fit(c.plain(x[k]), 300) for k in keys} | {"chain": [c.fit(c.plain(s), 300) for s in x["chain"][:6]
                                                                           if isinstance(s, str)]}
            if x["cause"] in DETECTOR and x["root"] in ROOTS and valid_chain(x, have):
                x["detector"] = f"{x['catcher']}: {DETECTOR[x['cause']]}"  # ours, not the remote's string
                x = {k: c.defang(v) if isinstance(v, str) else [c.defang(s) for s in v] for k, v in x.items()}
                out.append(dict(x, remote=name))
    return out


class _Judge:
    """The local judge over one run: model, pool, document frequencies and the cache. No model up, a call that fails or
    a sensitive project without a loopback model means cause() answers None and the rules decide."""

    def __init__(self, p, known, signal, found):
        from sampo import models, moonscale
        self.models, self.path, self.cache, self.dead = models, os.path.join(p.dir, "misses_why_cache.json"), {}, False
        self.prof, self.vec, self.emb, self.recall, self.cos = None, {}, None, "stem", None
        with contextlib.suppress(Exception):
            self.prof = moonscale.local_for(bool(c.read_meta(p).get("sensitive")), "structured")
        if self.prof:
            import json
            with contextlib.suppress(OSError, ValueError):
                with open(self.path, encoding="utf-8") as f:
                    got = json.load(f)
                got = got if isinstance(got, dict) else {}
                self.cache = got.get("judge") if isinstance(got.get("judge"), dict) else {}
                self.vec = got.get("vec") if isinstance(got.get("vec"), dict) else {}
            self.pool = _pool(known, signal, found)
            self.df = {}
            for r in self.pool:
                for k in r["keys"]:
                    self.df[k] = self.df.get(k, 0) + 1
            with contextlib.suppress(Exception):  # no embedder reachable (or none loopback when sensitive): stem-only
                self.emb = moonscale._embedder(p)
            self.mat = None
        self.dirty = False

    def _vecs(self, texts):
        """Unit vectors for the texts (cached by model and text hash, at most VEC_MAX kept), or None when embedding fails."""
        import base64
        import hashlib
        import math
        import struct
        from sampo import moonscale
        model = self.emb.get("embed_model") or self.emb.get("model") or ""
        keys = [f"{model}|{hashlib.sha1(t.encode('utf-8', 'replace')).hexdigest()[:20]}" for t in texts]
        need = {k: t for k, t in zip(keys, texts) if not isinstance(self.vec.get(k), str)}  # a foreign entry is re-embedded
        if need:
            try:
                got = moonscale._embed(self.emb, need)
            except Exception:  # a down embedder: stem-only for the rest of the run
                self.emb = None
                return None
            for k, v in got.items():  # one signed byte per dimension, base64: a unit vector's cosine survives it
                m = math.sqrt(sum(x * x for x in v)) or 1.0
                self.vec[k] = base64.b64encode(struct.pack(f"{len(v)}b", *(round(x / m * 127) for x in v))).decode()
            while len(self.vec) > VEC_MAX + len(keys):  # the oldest go; this run's own are never evicted
                self.vec.pop(next(iter(self.vec)))
            self.dirty = True
        out = []
        for k in keys:
            s = self.vec.get(k)
            try:
                raw = base64.b64decode(s)
            except (TypeError, ValueError):
                return None
            v = struct.unpack(f"{len(raw)}b", raw)
            m = math.sqrt(sum(x * x for x in v)) or 1.0
            out.append([x / m for x in v])
        return out

    def _sims(self, ask):
        """The ask's cosine to every pool row, or None (stem-only)."""
        if not self.emb:
            return None
        if self.mat is None:
            self.mat = self._vecs([r["shown"] for r in self.pool])
        v = self._vecs([ask[:600]]) if self.mat else None
        if not v:
            self.emb = None
            return None
        self.recall = "stem+embed"
        return [sum(x * y for x, y in zip(v[0], row)) for row in self.mat]

    def cause(self, ask, ts, known, ctx):
        if not self.prof or self.dead:
            return None
        sims = self._sims(ask)
        cands, cos = _retrieve(ask, ts, self.pool, self.df, sims)
        if not cands:
            return None
        n = len(self.cache)
        try:
            j = _judge(self.prof, ask, cands, self.cache, self.models)
        except Exception:  # a down server: one try, then the rules for the rest of the run, not 60 s per ask
            self.dead = True
            return None
        self.dirty = self.dirty or len(self.cache) != n
        if not j:
            return None
        held = _themes(ask)
        if j.get("pick") in (None, "none", 0):  # the judge found no catcher: a second look at the rows that hold a theme the ask names
            theme = next((t for t in sorted(held) if any(t in _themes(x["text"]) for x in cands)), None)
            rows = [x for x in cands if theme in _themes(x["text"])]  # only the rows that hold the theme the prompt names
            if rows:
                try:
                    j = _judge(self.prof, ask, rows, self.cache, self.models, theme=theme)
                except Exception:
                    self.dead = True
                    return None
                self.dirty = self.dirty or len(self.cache) != n
                cands, cos = rows, [cos[cands.index(x)] for x in rows] if cos else []
            if not j or j.get("pick") in (None, "none", 0):  # still none: a blind spot, said so
                return self._none(cands, cos, sims)
        v = _verified(j, cands)
        if not v:
            return None
        i = cands.index(v[0])
        themed = bool(held & _themes(v[0]["text"]))  # the pick, on either call, holds a theme the ask names
        a =_keys(ask) - {w[:4] for w in FILLER}
        if sims:
            self.cos = cos[i]
            if cos[i] < COS_MIN and not themed:  # the pick is not about the ask: no catcher existed (a themed pick holds a topic word of the ask: the shared stem stands in for the cosine, T-2354 sits at .567)
                return self._none(cands, cos, sims)
        elif len(a & v[0]["keys"]) < (1 if themed else min(2, len(a))):  # no embedder: a pick shares two content words with the ask (one theme word after a themed look)
            return None
        return _judged_cause(*v, ts, known, ctx)

    def _none(self, cands, cos, sims):
        near = ", ".join(f"{x['id']}" for x in cands[:3])
        self.cos = max(cos) if cos else None
        return ("blind-spot", f"no catcher existed: the judge read the {len(cands)} nearest rows ({near}) and none addresses the ask",
                f"gap: the nearest rows are about something else ({self.recall} recall)",
                "why not: no scout lens or brainstorm question covers this ground", ROOTS[2], "night:scout")

    def save(self):
        if self.dirty:
            import json
            with contextlib.suppress(OSError):
                tmp = f"{self.path}.{os.getpid()}.tmp"
                with open(tmp, "w", encoding="utf-8", opener=c.nofollow) as f:
                    json.dump({"judge": self.cache, "vec": self.vec}, f)
                os.replace(tmp, self.path)


def why(p, days=30, capture=False, remote=True, judge=False):
    """{records, roots: {root: n}, detectors: {root: {task, misses}}, trend: {day: {cause: n, catch: n}}, remotes_failed}:
    the why of the last 30 misses in `days`, plus every remote's, clustered by root; capture files one detector each."""
    from datetime import timedelta
    since = (c.clock() - timedelta(days=days)).strftime("%Y-%m-%dT00:00:00Z")
    asks = [(e.get("data") or {}, str(e.get("ts") or "")) for e in c.ledger_events(p, ["miss"], since=since)]
    seen = {str((d or {}).get("text") or "") for d, _ in asks}
    for e in c.ledger_events(p, ["prompt"], since=since):  # asks the hook logged as prompts before a pattern knew them
        text = c.fit(c.redact(c.plain((e.get("data") or {}).get("text") or "")), MAX_TEXT)
        cls = classify(text)
        if cls and text not in seen:
            seen.add(text)
            asks.append(({"cls": cls, "text": text}, str(e.get("ts") or "")))
    have = {_norm(t) for t in seen}
    for s in _steer_rows(p, since)[1]:  # T-13970: an avoidable steer no pattern matched is a steer sampo never saw
        text = s.get("text") if isinstance(s.get("text"), str) else ""
        if text and not classify(text) and _norm(text) not in have:
            have.add(_norm(text))
            asks.append(({"cls": "other", "text": c.fit(c.redact(c.plain(text)), MAX_TEXT)}, str(s.get("at") or "")))
    asks = sorted(asks, key=lambda x: x[1])[-30:]
    recs, failed = [], []
    if asks:
        known, signal = _corpus(p, (c.clock() - timedelta(days=days + 14)).strftime("%Y-%m-%dT00:00:00Z"))
        from sampo import which
        found = {"skills": which.skills(), "playbooks": [], "commands": which.commands()}  # loaded once for every ask
        import math
        df = {}
        for r in known + signal:
            for w in r["words"]:
                df[w] = df.get(w, 0) + 1
        n = len(known) + len(signal)
        ctx = {"have": catchers(), "consumers": _consumers(), "rank": lambda t: which.rank(t, found),
               "idf": lambda w: math.log(1 + n / max(1, df.get(w, 0)))}  # an ask word no row holds weighs the most
        judge = _Judge(p, known, signal, found) if judge else None
        recs = []
        for d, ts in asks:
            text = str(d.get("text") or "")
            if judge:
                judge.cos = None
            got = judge.cause(text, ts, known, ctx) if judge else None
            if got and got[0] == "blind-spot" and _cause(text, ts, known, signal, ctx)[0] == "built":
                got = None  # an abstain never overrides which's own match of a verb or skill that already does it
            recs.append(_record(text, d.get("cls") if d.get("cls") in CLASSES else "other", ts, known, signal, ctx, got))
            if got:  # how the evidence was found: stem rank alone or fused with the embedding rank, and the pick's cosine
                recs[-1]["recall"] = judge.recall
                recs[-1]["cos"] = None if judge.cos is None else round(judge.cos, 3)
        if judge:
            judge.save()
    if remote:
        recs += _remote(days, failed)
    good = [r for r in recs if not r.get("rejected")]
    roots, trend = {}, {}
    for r in good:
        roots[r["root"]] = roots.get(r["root"], 0) + 1
        day = trend.setdefault(str(r["ts"])[:10], {})
        day[r["cause"]] = day.get(r["cause"], 0) + 1
    for e in c.ledger_events(p, ["predicted_catch"], since=since):
        day = trend.setdefault(str(e.get("ts") or "")[:10], {})
        day["catch"] = day.get("catch", 0) + 1
    detectors = {}
    if capture and not c.read_meta(p).get("sensitive"):
        from sampo import eco
        for root in list(roots)[:4]:  # at most four filings a run
            mine = [r for r in good if r["root"] == root]
            key = f"why-root: {root} ::"  # the delimiter keeps "a root" from matching "a root and more"
            body = (f"{key}\n{len(mine)} misses reach this root. Build ONE check, tripwire, rule or which-hint "
                    "that would have caught them before the user asked:\n"
                    + "\n".join(f"- {c.fit(c.defang(r['text']), 100)} ({r['cause']}; fix: {r['detector']})"
                                for r in mine[:6]))
            try:
                b, _ = eco.capture_once(p, c.redact(body), "FEATURE", "discovered", key=key, trigger="why-root")
                if key in b.section("Raw request"):  # a brief joined by a mute or budget is not this root's detector
                    detectors[root] = {"task": b.id, "misses": [r["text"] for r in mine]}
            except Exception:
                pass
    return {"records": recs, "roots": roots, "detectors": detectors, "trend": dict(sorted(trend.items())),
            "remotes_failed": failed}


def steer_pass(p, file=None):
    """T-4124 review (moved here from night, T-14060): the night tick's steer pass, once a day (steer_pass.json). The
    steers of the last 7 days that no pattern matched go to teach; the known fixes are the closed steer-detector tasks
    with a closed stamp; each new cluster files one detector task (eco.capture_once, source discovered) unless file is
    given."""
    from sampo import eco
    now = c.clock()
    today, path = now.strftime("%Y-%m-%d"), os.path.join(p.dir, "steer_pass.json")
    prev = None  # review: the last pass's stamp, so a row counts once even when two passes a day apart both see it
    try:
        with open(path, encoding="utf-8") as f:
            stamp = json.load(f)
        if stamp.get("day") == today:
            return {"filed": [], "failed": []}
        prev = stamp.get("at") if isinstance(stamp.get("at"), str) else None
    except (OSError, ValueError, AttributeError):
        pass
    read, _ = _steer_rows(p, _since(7))
    steers = [r["text"] for r in read if isinstance(r.get("text"), str) and r["text"] and not classify(r["text"])]
    known = [{"id": b.id, "steer": b.title, "fixed_at": b.meta.get("closed_at")}
             for b in c.load_briefs(p, include_archive=True)
             if b.title.startswith("FIX: steer detector:") and b.status in c.CLOSED and b.meta.get("closed_at")]
    try:  # T-4124 review: the local model classes each steer (a request or chat is dropped, a root names its cluster)
        ask = local_ask(p)
    except (OSError, ValueError, AttributeError):  # the model is optional: no ask, the words cluster alone
        ask = None
    res = teach(steers, known=known, since=_since(1), ask=ask, quote=file is None,
                file=file or (lambda text: eco.capture_once(p, text, "FIX", "discovered")))
    # review: the window holds 7 days, so a repeat was counted as failed on each of them; count only the steers since the
    # last pass (the first pass: the last day's)
    since1 = prev or _since(1)
    fresh = [r["text"] for r in read if str(r.get("at") or "") >= since1 and isinstance(r.get("text"), str) and r["text"]
             and not classify(r["text"])]
    res["failed"] = teach(fresh, known=known, since=since1)["failed"]
    c.write_atomic(path, json.dumps({"day": today, "at": now.strftime("%Y-%m-%dT%H:%M:%SZ")}))
    return res
