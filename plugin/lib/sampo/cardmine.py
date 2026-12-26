"""T-4920 (T-4838 part B): cardmine turns Sampo's own records of repeated work into card requests.

Four sources, one reader each: pick misses (callcards' requests.jsonl rows that carry the task text), failed bench
scenarios (the bench's rows and the misses it filed), closed FIX briefs whose titles repeat, and tool-call sequences
that repeat across sessions (the event log's tool events). T-5887 adds the sessions' own chores: the routines `sampo
repeats --sequences` ranks (3+ calls, 2+ sessions), the plan gate's refusals by kind of gap (plan_gate_refused ledger
events) and the guard refusals Sampo forgave (guard_forgiven), so cards cover planning and ops, not only file utilities.
One writer appends the requests to that same requests.jsonl, each {at, source, title, why, count, examples}.

A mined request holds aggregates only: counts, verbs and file kinds drawn from the fixed lists below, tool names that look
like names, failure classes and tiers. No word of a prompt, a brief, a file, a path or a secret is copied: a word
outside VERBS and KINDS is counted and dropped, so the raw text never leaves its record (a test plants a secret and a
prompt in every source and reads each request back for them).

A candidate is dropped when a card covers it (callcards.rank above LEXICAL_FLOOR) or a request is already open for it
(the same normalized title, or a token set at least NEAR alike), so a second run over unchanged records adds nothing.
Each source offers its TOP most-repeated candidates before that check, so the cap never lets run two reach further down.
Models advise, proof decides: nothing here gates a close or a merge; a card writer takes the requests."""
import collections
import glob
import hashlib
import json
import os
import re

from sampo import callcards
from sampo import core as c
from sampo import lib
from sampo import repeats
from sampo import trials

MINED_TOP = 3  # T-10440: the most repeated requests one pass files as pre-registered trials (write on)
MIN_MISSES = 2  # pick misses of one verb and file kind before it is a request
MIN_FIXES = 3  # closed FIX tasks with alike titles
TOP = 10  # candidates a source offers per run
NEAR = 0.8  # token-set overlap (Jaccard) at which a candidate is an open request already
FIX_ALIKE = 0.6  # title token-set overlap that puts two FIX tasks in one cluster
WINDOW_DAYS = 30  # how far back the tool events are read
MAX_ROWS = 20000  # rows read per file: the newest

VERBS = ("add", "remove", "delete", "rename", "move", "extract", "inline", "sort", "format", "convert", "parse",
         "write", "read", "update", "replace", "split", "merge", "list", "count", "find", "generate", "create",
         "refactor", "test", "document", "wrap", "fix", "implement", "change", "make", "check", "run", "build",
         "install", "deploy", "migrate", "validate", "optimize", "debug", "explain", "summarize", "compare", "diff",
         "search", "replace", "sync", "log", "export", "import", "clean", "simplify", "patch", "revert", "review")
# file extensions and language names -> the kind they name; only these words ever appear in a request
KINDS = {"py": "python", "python": "python", "js": "javascript", "javascript": "javascript", "ts": "typescript",
         "typescript": "typescript", "tsx": "typescript", "jsx": "javascript", "go": "go", "golang": "go",
         "rs": "rust", "rust": "rust", "java": "java", "kt": "kotlin", "c": "c", "h": "c", "cpp": "cpp", "cc": "cpp",
         "rb": "ruby", "ruby": "ruby", "php": "php", "sh": "shell", "bash": "shell", "shell": "shell", "md": "markdown",
         "markdown": "markdown", "json": "json", "yml": "yaml", "yaml": "yaml", "toml": "toml", "html": "html",
         "css": "css", "svg": "svg", "sql": "sql", "txt": "text", "csv": "csv", "xml": "xml", "swift": "swift"}
COUNTED = ("verb", "verbs", "kinds", "kind", "class", "misses", "nearest_score_max", "scenarios", "tasks", "tiers",
           "tools", "sessions", "saved")  # the keys an example may carry
SOURCES = ("pick_miss", "bench_fail", "fix_repeat", "routine", "plan_refusal", "guard_false", "stack_rule", "transcript")
# T-5887: the sessions' own chores (routines, plan-gate refusals, forgiven guard refusals): fewer per run, so a first run
# over a long history asks for the dozen that repeat most, not forty
NEW_TOP = 5
NEW_SOURCES = ("routine", "plan_refusal", "guard_false", "transcript")
# T-14518: a Bash habit's title keeps these words only (the command heads and the sampo words a habit is made of); any
# other word (a path, a name, a secret) is a placeholder, so no transcript text reaches a request
SHAPE_WORDS = frozenset(("sampo", "git", "python", "python3", "pytest", "cat", "sed", "grep", "rg", "tail", "head", "ls",
                         "find", "cd", "pgrep", "timeout", "nice", "df", "free", "uptime", "ps", "jq", "curl", "gh",
                         "make", "npm", "cargo", "go", "wc", "sort", "uniq", "awk", "date", "stat", "echo", "task", "lane",
                         "focus", "show", "list", "status", "digest", "evidence", "log", "check", "gates", "queue",
                         "next", "which", "repeats", "cost", "recall", "ideas", "audit", "prep", "lib", "card", "call",
                         "outline", "state", "doctor", "land", "train", "verify", "brief", "diff", "plan", "prove",
                         "memory", "logs", "trace", "why", "traces", "budget", "lanes", "sync", "dismiss"))
# T-5639: every Avoid rule of the project's stack cards is a request (no cap), and a stack card covers nothing of its own
UNCAPPED = ("stack_rule",)
# review (intent lens): a stack card's rules are requested only under a licence the card names as open (frontmatter)
_OPEN_LICENCES = frozenset(("MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "MPL-2.0", "Unlicense", "CC0-1.0"))
ROUTINE_MIN_CALLS, ROUTINE_MIN_SESSIONS = 3, 2  # a routine: 3+ calls in 2+ sessions
# T-5633: the calls a card can do something about: they read or rewrite a file. Sampo's bookkeeping (sampo task log,
# sampo check) and its waits (pgrep, tail, sleep) are not in it, so a routine of only those files no request
FILE_STEPS = frozenset({"Read", "Edit", "Write", "MultiEdit", "NotebookEdit", "Grep", "Glob", "grep", "rg", "cat", "sed",
                        "awk", "head", "jq", "git diff", "git show"})
MIN_REFUSALS = 3  # refusals of one plan-gap kind (over 2+ tasks) or one forgiven guard rule before it is a request
LEDGER_ROWS = 20000  # ledger events read for the refusals: the newest

_SUBCMD = re.compile(r"[a-z][a-z-]{0,20}")
_AGENT = re.compile(r"[A-Za-z][A-Za-z0-9_:-]{0,30}")
_RULE = re.compile(r"[A-Za-z0-9_.:-]{1,40}")
_WORD = re.compile(r"[a-z]+")
_EXT = re.compile(r"[A-Za-z0-9_)\]]\.([A-Za-z]{1,10})(?![A-Za-z0-9_])")
_TOOL = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,39}")
_CLASS = re.compile(r"[a-z_]{1,30}")
_TIER = re.compile(r"[SML]")


def _text_words(text):
    return _WORD.findall(str(text).lower())


def _verbs(text):
    """The VERBS a text names, in the order it names them (each once)."""
    seen = []
    for w in _text_words(text):
        if w in VERBS and w not in seen:
            seen.append(w)
    return seen


def _kinds(text="", paths=()):
    """The KINDS a text or a list of paths names (an extension or a language word), sorted."""
    found = {KINDS[e.lower()] for e in _EXT.findall(str(text)) if e.lower() in KINDS}
    found |= {KINDS[w] for w in _text_words(text) if w in KINDS and len(w) > 2}  # not "c" or "go" as a plain word
    for path in paths:
        ext = os.path.splitext(str(path))[1][1:].lower()
        if ext in KINDS:
            found.add(KINDS[ext])
    return sorted(found)


def _read(path):
    """The newest MAX_ROWS dict rows of a jsonl file, [] when there is none; a torn or foreign line is skipped."""
    rows = collections.deque(maxlen=MAX_ROWS)
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    x = json.loads(line)
                except (ValueError, RecursionError):
                    continue
                if isinstance(x, dict):
                    rows.append(x)
    except OSError:
        pass
    return list(rows)


def _requests(path):
    """The newest MAX_ROWS dict rows of requests.jsonl (core's bounded tail: a torn line is skipped)."""
    return [x for x in c.tail_jsonl(path, MAX_ROWS) if isinstance(x, dict)]


def _file_once(path, key, **row):
    """Serialize the duplicate check with the append across simultaneous closes. Look back beyond the mining window
    for this exact key, decoding matching lines only. A torn last line must not suppress a retry."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    held = c.lock_wait(path + ".lock", timeout=0.5)
    if held is None:
        raise OSError("card request lock busy or unwritable")
    with held:
        token = key.encode("ascii")
        try:
            with c.open_regular(path) as f:
                for line in f:
                    if token in line:
                        try:
                            prior = json.loads(line)
                        except (ValueError, RecursionError):
                            continue
                        if isinstance(prior, dict) and prior.get("key") == key:
                            return False
        except FileNotFoundError:
            pass
        c.append_line(path, json.dumps(dict(row, at=c.now(), key=key, count=1)), nofollow=True)
        return True


def teach_ready(p, task):
    """A successful finish may still be verifying, waiting for the land commit or deferring linked tests.
    The writer queue learns only from a settled close with substantive machine evidence."""
    from sampo import cli, lanes, ledger, train
    b = c.find_brief(p, task)
    if not b or b.status != "done" or b.meta.get("verified") not in ("ok", "strong"):
        return False
    if any(b.meta.get(k) for k in ("unproven", "lead_claim", "changes_asked")) or b.waived_acs():
        return False
    passed, tagged = cli._recorded_checks(b)
    criteria = b.acceptance()
    if not criteria or not passed:
        return False
    for ac in criteria:
        cmd = c.verify_of(ac.text)
        if not ac.checked or (cmd not in passed if cmd else ac.n not in tagged):
            return False
    return not (train._commit_pending(b) or lanes.landing_wait(p, b) or ledger.pending_line(p, b.id))


def teach_back(task, text, *, project=""):
    """T-5638: opt in to a writer request with one short chore. Never copy the task, repo path or close fields."""
    task = task.upper()
    if not re.fullmatch(r"T-[0-9]+", task) or not text or len(text.splitlines()) != 1 or re.search(r"[/\\]", text):
        return False
    title = " ".join(c.plain(c.redact_local(c.redact(text))).split())[:300]
    if not title:
        return False
    key = "teach_back:" + hashlib.sha256(f"{project}\0{task}".encode()).hexdigest()
    return _file_once(callcards.requests_path(), key, source="teach_back", title=title, why=task)


def plan_gap(p, task, title, raw=""):
    """T-5637: offer at most three calls, or file a project-local request for review. Only an explicit --card
    sends a task's chore to the global writer queue. Neither title nor raw request is copied to the gap record."""
    if not callcards.enabled():
        return ""
    result = callcards.pick((title + " " + (raw or ""))[:2000], root=p.root, file_miss=False)
    calls = []
    for cd in result["cards"][:3]:
        required = cd["inputs"].get("required", [])
        if not isinstance(required, list) or len(required) > 12 or not all(
                isinstance(k, str) and re.fullmatch(r"[a-z][a-z0-9_]{0,39}", k) for k in required):
            continue  # an untrusted schema cannot inject instructions into a suggested command
        args = "".join(f" {k}=..." for k in required)
        calls.append(f"{cd['name']} (sampo card call {cd['name']}{args})")
    if calls:
        return "cards: " + "; ".join(calls)
    if not result.get("miss"):
        return "cards: held back"
    from sampo import capclass
    if not capclass._sensitive(p):
        key = "plan_gap:" + hashlib.sha256(" ".join(title.casefold().split()).encode()).hexdigest()
        path = os.path.join(p.dir, "callcards", "requests.jsonl")
        if _file_once(path, key, source="plan_gap", why=task, verbs=_verbs(title), kinds=_kinds(title)):
            return "cards: none fit (filed)"
    return "cards: none fit"


def _score(x):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None


# --- one reader per source ---------------------------------------------------------------------------------------------
# each returns [candidate]: {source, title, subject, why, count, examples}; subject is what a card would be asked about
# (the card check ranks it; it is not written)

def _pick_miss(row):
    return isinstance(row.get("text"), str) and not any(k in row for k in ("source", "scenario", "split", "failure_class"))


def miss_scan(since):
    """T-5620: (ordinary unanswered asks in the mining window, including those with no recognizable verb; whether the
    file held more than MAX_ROWS rows, so only its newest were read: T-14176)."""
    raw = c.tail_jsonl(callcards.requests_path(), MAX_ROWS, raw=True)  # an unreadable line counts toward the cap
    n = sum(1 for row in raw if isinstance(row, dict) and _pick_miss(row)
            and isinstance(row.get("at"), str) and row["at"] >= since)
    return n, len(raw) >= MAX_ROWS


def _pick_misses(rows):
    """Misses pick() filed (a row with the task's text and no source, scenario or failure class), grouped by the verb
    and file kinds the text names. The text itself is read for those and for nothing else."""
    groups = collections.defaultdict(lambda: {"n": 0, "best": None})
    for r in rows:
        if not _pick_miss(r):
            continue
        verbs, kinds = _verbs(r["text"]), _kinds(r["text"])
        if not verbs and not kinds:
            continue
        g = groups[(verbs[0] if verbs else "", tuple(kinds[:3]))]
        g["n"] += 1
        top = r.get("top")
        s = _score(top[0][1]) if isinstance(top, list) and top and isinstance(top[0], list) and len(top[0]) > 1 else None
        if s is not None and (g["best"] is None or s > g["best"]):
            g["best"] = s
    out = []
    for (verb, kinds), g in groups.items():
        if g["n"] < MIN_MISSES:
            continue
        subject = " ".join(x for x in (verb or "work", "in " + "/".join(kinds) if kinds else "") if x)
        ex = {"verb": verb or "unknown", "kinds": list(kinds), "misses": g["n"]}
        if g["best"] is not None:
            ex["nearest_score_max"] = round(g["best"], 2)
        out.append({"source": "pick_miss", "title": f"pick misses: {subject}", "subject": subject, "count": g["n"],
                    "key": f"pick:{verb}:{'/'.join(kinds)}",
                    "why": f"{g['n']} tasks asking to {verb or 'work'}{' on ' + '/'.join(kinds) + ' files' if kinds else ''}"
                           f" were left without a card (nothing ranked above {callcards.LEXICAL_FLOOR})",
                    "examples": [ex]})
    return out


def _bench_fails(bench_rows, request_rows):
    """Failed bench scenarios by failure class and scenario kind: a scenario counts once however many models failed it,
    and once when the bench's own request for it is also in requests.jsonl; only its cards-on arm counts (a scenario that
    failed with cards off alone is one the cards answered). The class and kind are written only when they are in
    louhi's FAILURE_CLASSES (plus other) and KINDS: bench.jsonl lives in the repo tree, so any other word is unknown."""
    from sampo import louhi
    classes, kinds = set(louhi.FAILURE_CLASSES) | {"other"}, set(louhi.KINDS)
    seen = {}
    for r in bench_rows:
        if r.get("passed") is False and r.get("arm") == "on" and callcards._training_miss(r):
            seen[(str(r.get("run")), str(r.get("scenario")))] = (r.get("failure_class"), r.get("kind"))
    for r in request_rows:
        if "source" not in r and r.get("failure_class") and r.get("arm") == "on" and callcards._training_miss(r):
            seen.setdefault((str(r.get("run")), str(r["scenario"])), (r.get("failure_class"), r.get("kind")))
    groups = collections.Counter()
    for cls, kind in seen.values():
        cls = cls if isinstance(cls, str) and cls in classes else "unknown"
        kind = kind if isinstance(kind, str) and kind in kinds else "unknown"
        groups[(cls, kind)] += 1
    return [{"source": "bench_fail", "title": f"bench failures: {cls} on {kind} scenarios", "key": f"bench:{cls}:{kind}",
             "subject": f"{kind} {cls}", "count": n,
             "why": f"{n} bench scenario(s) of kind {kind} failed with class {cls}",
             "examples": [{"class": cls, "kind": kind, "scenarios": n}]} for (cls, kind), n in groups.items()]


def _jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def _title_tokens(text):
    return {w for w in _text_words(text) if len(w) > 2 and w not in callcards._STOP}


def _fix_repeats(briefs):
    """Closed FIX tasks clustered by the overlap of their normalized title tokens (letters only, ids and numbers gone,
    stop words dropped); the cluster is named by a hash of its first task's tokens, never by them."""
    clusters, index = [], collections.defaultdict(list)  # [{"tokens", "tasks": [brief]}], token -> cluster numbers
    for b in sorted((b for b in briefs if b.type == "FIX" and b.status == "done"), key=lambda b: b.id):
        toks = _title_tokens(b.title)
        if not toks:
            continue
        best, top = -1, 0.0
        for i in {i for t in toks for i in index[t]}:
            j = _jaccard(toks, clusters[i]["tokens"])
            if j > top or (j == top and best >= 0 and i < best):
                best, top = i, j
        if best >= 0 and top >= FIX_ALIKE:
            clusters[best]["tasks"].append(b)
            continue
        clusters.append({"tokens": toks, "tasks": [b]})
        for t in toks:
            index[t].append(len(clusters) - 1)
    out = []
    for cl in clusters:
        n = len(cl["tasks"])
        if n < MIN_FIXES:
            continue
        verbs, kinds, tiers = collections.Counter(), set(), collections.Counter()
        for b in cl["tasks"]:
            verbs.update(_verbs(b.title)[:1])
            kinds.update(_kinds(b.title, b.meta.get("scope") or []))
            tiers[b.tier if isinstance(b.tier, str) and _TIER.fullmatch(b.tier) else "unknown"] += 1
        vs, ks = [v for v, _ in verbs.most_common(3)], sorted(kinds)[:3]
        key = hashlib.sha256(" ".join(sorted(cl["tokens"])).encode()).hexdigest()[:6]
        subject = " ".join(vs[:1] + (["in " + "/".join(ks)] if ks else [])) or "fix"
        out.append({"source": "fix_repeat", "title": f"repeated fix: {subject} #{key}", "subject": subject, "count": n,
                    "key": f"fix:{key}",
                    "why": f"{n} closed FIX tasks with near-identical titles ({', '.join(vs) or 'no known verb'}"
                           f"{' in ' + '/'.join(ks) if ks else ''}): a fix worth a card",
                    "examples": [{"verbs": vs, "kinds": ks, "tasks": n, "tiers": dict(sorted(tiers.items()))}]})
    return out


def _call_name(token):
    """One call of a routine as a name and nothing else: its first word when that looks like a command or a tool name,
    plus the next two for sampo and git (their subcommands) and one for an Agent launch (its type). Quoted values, paths
    and ids are already placeholders; any other word of the command is dropped, and a call with no such name is None."""
    words = str(token).split()
    if not words or not _TOOL.fullmatch(words[0]):
        return None
    head, keep, rx = words[0], 0, _SUBCMD
    if head in ("sampo", "git"):
        keep = 2
    elif head == "Agent":
        keep, rx = 1, _AGENT
    out = [head]
    for w in words[1:1 + keep]:
        if not rx.fullmatch(w):
            break
        out.append(w)
    return " ".join(out)


def _routines(report):
    """`sampo repeats --sequences` routines (T-3921: multi-call chores the main session and its builders repeat) of
    ROUTINE_MIN_CALLS or more calls seen in ROUTINE_MIN_SESSIONS or more sessions, one candidate each by its call names.
    T-5633: a routine is a request only when one of its calls is a FILE_STEPS call, and it is ranked by the calls it
    saves (runs × (calls - 1)): the cards built target the chores that cost the most calls by hand."""
    out = []
    for x in (report.get("sequences") or []) if isinstance(report, dict) else []:
        if not isinstance(x, dict):
            continue
        calls, n, ses = x.get("calls"), x.get("count"), x.get("sessions")
        if not isinstance(calls, list) or len(calls) < ROUTINE_MIN_CALLS or not all(isinstance(t, str) for t in calls):
            continue
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (n, ses)) or ses < ROUTINE_MIN_SESSIONS:
            continue
        names = [_call_name(t) for t in calls]
        if None in names or not any(nm in FILE_STEPS for nm in names):
            continue
        saved = n * (len(names) - 1)
        out.append({"source": "routine", "title": "routine: " + " > ".join(names), "subject": " ".join(names).lower(),
                    "key": "routine:" + ">".join(names), "count": n, "saved": saved,
                    "why": f"sampo repeats --sequences: {n} runs in {ses} sessions of {' then '.join(names)} "
                           f"({len(names)} calls by hand each time, {saved} calls saved)",
                    "examples": [{"tools": names, "sessions": ses, "saved": saved}]})
    return out


def _shape_title(shape):
    """A Bash habit's words that are in SHAPE_WORDS, every other word a single placeholder."""
    out = []
    for w in str(shape).split():
        w = w if w in SHAPE_WORDS else "…"
        if not (w == "…" and out and out[-1] == "…"):
            out.append(w)
    return " ".join(out)


def _habits(report):
    """T-14518: the Bash habits the transcripts show (repeats' shapes: a shape run SHAPE_MIN_CALLS+ times in
    SHAPE_MIN_SESSIONS+ sessions, never a state change), one candidate each by its command heads. A habit with no
    command word we know (every word a placeholder) is no request."""
    out = []
    for x in (report.get("shapes") or []) if isinstance(report, dict) else []:
        if not isinstance(x, dict) or not isinstance(x.get("shape"), str):
            continue
        n, ses = x.get("count"), x.get("sessions")
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (n, ses)):
            continue
        title = _shape_title(x["shape"])
        words = title.split()
        if ses < repeats.SHAPE_MIN_SESSIONS or n < repeats.SHAPE_MIN_CALLS or not words or words[0] == "…":
            continue
        weeks = x.get("weeks") if isinstance(x.get("weeks"), dict) else {}
        out.append({"source": "transcript", "title": "habit: " + title, "subject": title.replace("…", " ").lower(),
                    "key": "transcript:" + title, "count": n, "saved": n, "weeks": weeks,
                    "why": f"the transcripts: {n} Bash calls of '{title}' in {ses} sessions, run by hand each time",
                    "examples": [{"tools": ["Bash"], "sessions": ses, "saved": n}]})
    return out


def _plan_refusals(rows, since):
    """Plan-gate refusals (plan_gate_refused ledger events: the kinds of gap a focus or a lane brief refused for) by kind:
    a kind refused MIN_REFUSALS times across at least two tasks is a request (one task asked again is that task's gap)."""
    n, tasks = collections.Counter(), collections.defaultdict(set)
    for e in rows:
        d = e.get("data")
        if e.get("event") != "plan_gate_refused" or not isinstance(d, dict) or str(e.get("ts") or "") < since:
            continue
        for k in d.get("kinds") if isinstance(d.get("kinds"), list) else []:
            if k in c.GAP_KINDS:
                n[k] += 1
                tasks[k].add(str(e.get("task")))
    out = []
    for k, cnt in n.items():
        if cnt < MIN_REFUSALS or len(tasks[k]) < 2:
            continue
        out.append({"source": "plan_refusal", "title": f"plan gate refusals: {k} gap", "subject": f"plan {k}",
                    "key": f"plan:{k}", "count": cnt,
                    "why": f"the plan gate refused {cnt} times over {len(tasks[k])} tasks for a missing {k}: "
                           f"planning that a card could do or check",
                    "examples": [{"class": k, "tasks": len(tasks[k]), "misses": cnt}]})
    return out


def _guard_forgiven(rows, since):
    """Guard refusals Sampo took back (guard_forgiven: a rewrite that passed next) by category and rule, a false refusal
    repeated MIN_REFUSALS times; both names are written only when they look like names."""
    n = collections.Counter()
    for e in rows:
        d = e.get("data")
        if e.get("event") != "guard_forgiven" or not isinstance(d, dict) or str(e.get("ts") or "") < since:
            continue
        cat, rule = d.get("category"), d.get("rule")
        if isinstance(cat, str) and _CLASS.fullmatch(cat) and isinstance(rule, str) and _RULE.fullmatch(rule):
            n[(cat, rule)] += 1
    return [{"source": "guard_false", "title": f"guard false refusals: {cat} {rule}", "subject": f"guard {cat} {rule}",
             "key": f"guard:{cat}:{rule}", "count": cnt,
             "why": f"the guard refused {cat} ({rule}) {cnt} times and Sampo forgave it: a safe form a card could do",
             "examples": [{"class": cat, "misses": cnt}]} for (cat, rule), cnt in n.items() if cnt >= MIN_REFUSALS]


# --- dedupe and write --------------------------------------------------------------------------------------------------

def _norm(title):
    return " ".join(sorted(_title_tokens(title)))


def _opened(rows):
    """What the open requests are known by: (key or None, normalized title, title tokens) for each row with a title or a
    key. A row mined here carries its key; a hand-written one has only a title."""
    out = []
    for r in rows:
        key = r.get("key") if isinstance(r.get("key"), str) else None
        title = r.get("title") if isinstance(r.get("title"), str) else ""
        if key or title:
            out.append((key, _norm(title), _title_tokens(title)))
    return out


def _stack_names(p):
    """The stack cards the project's map detected (map.json lib_cards, T-1036), by name, once each."""
    try:
        with open(os.path.join(p.dir, "map.json"), encoding="utf-8") as f:
            m = json.load(f)
    except (OSError, ValueError):
        return []
    rows = m.get("lib_cards") if isinstance(m, dict) else None
    if not isinstance(rows, list):
        return []
    return list(dict.fromkeys(x["name"] for x in rows if isinstance(x, dict) and isinstance(x.get("name"), str)
                              and lib._NAME.fullmatch(x["name"])))


def _stack_rules(p):
    """T-5639: one candidate per Avoid bullet of each stack card the project matches: the card's name, its section
    (Avoid) and its licence class (the frontmatter licence:, else unrecorded). The bullet is the card's own text, not
    the project's, so it is copied whole; the key is the name and a digest of the bullet, so an edited bullet is new."""
    out = []
    for name in _stack_names(p):
        if c.sensitive_output(name):  # also used as an identifier in the request, never rewrite it
            continue
        paths = sorted(glob.glob(os.path.join(lib.CARDS, "*", name + ".md")))
        if len(paths) != 1:  # review: two folders hold one name, so neither card is read (glob order is no choice)
            continue
        try:
            with open(paths[0], encoding="utf-8") as f:
                text = f.read()
        except OSError:
            continue
        m = re.search(r"(?ms)^## Avoid\n(.*?)(?=^## |\Z)", text)
        meta = lib.parse(text) or {}
        lic = meta.get("licence").strip() if isinstance(meta.get("licence"), str) else ""
        if lic not in _OPEN_LICENCES:  # review: the NEVER line: a rule is requested from an open licence only
            continue
        for b in re.split(r"\n(?=- )", m.group(1).strip()) if m and m.group(1).strip() else []:
            rule = " ".join(b.split())
            if not rule.startswith("- ") or len(rule) <= 2:
                continue
            rule = rule[2:]
            shown = c.cmd_for_log(rule, 200)  # redact before either cut, still hash the entire rule
            out.append({"source": "stack_rule", "title": f"stack card {name}: {shown}"[:200],
                        "subject": f"{name} {shown}", "key": f"stack:{name}:{hashlib.sha1(rule.encode()).hexdigest()[:12]}",
                        "count": 1, "why": f"stack card {name}, Avoid section (licence {lic}): {shown}",
                        "examples": [{"card": name, "section": "Avoid", "licence": lic}]})
    return out


def _is_open(cand, opened):
    """A candidate is open when a request holds its key; a request without a key is matched by its normalized title or
    a token set at least NEAR alike. A keyed request is never matched by title: two clusters can share a title once the
    words that tell them apart (a hash) are gone from its tokens."""
    toks = _title_tokens(cand["title"])
    return any(key == cand["key"] if key else (n == _norm(cand["title"]) or _jaccard(toks, t) >= NEAR)
               for key, n, t in opened)


def _covered(cand, root):
    """A card covers a candidate when it ranks at LEXICAL_FLOOR or above for the candidate's subject, as pick judges a
    task: a pick miss's verb and file kinds, a repeated fix's verb and kind, a bench failure's kind and class."""
    ranked = callcards.rank(cand["subject"], k=1, root=root)
    return bool(ranked) and ranked[0][0] >= callcards.LEXICAL_FLOOR


def _offer(cands):
    """Each source's TOP most repeated (a routine by the calls it saves), then by title: the order and the cap do not
    depend on what is already filed."""
    out = []
    for src in SOURCES:
        mine = sorted((x for x in cands if x["source"] == src), key=lambda x: (-x.get("saved", x["count"]), x["title"]))
        out += mine if src in UNCAPPED else mine[:NEW_TOP if src in NEW_SOURCES else TOP]
    return out


def mine(p, write=True, bench=None, since=None):
    """The card requests Sampo's records of p ask for, each filed once: {"added": [request rows], "found": candidates
    offered, "covered": dropped for a card, "open": requests already in requests.jsonl}. bench: the bench rows file
    (default research/callcards/bench.jsonl of p's tree). write=False only reports."""
    bench = bench or os.path.join(p.root, "research", "callcards", "bench.jsonl")
    path = callcards.requests_path()
    since = since or c.iso(c.clock().timestamp() - WINDOW_DAYS * 86400)
    requests = _requests(path)
    try:
        briefs = c.load_briefs(p, include_archive=True)
    except (OSError, ValueError, c.CorruptState):
        briefs = []
    try:  # T-5887: the routines the sessions repeat, ranked by sampo repeats --sequences; T-14518: and their Bash habits
        from sampo import repeats
        report = repeats.sequences(p)
    except Exception:  # an unreadable transcript folder or a changed report is no routine, never a failed run
        report = {}
    routines, habits = _routines(report), _habits(report)
    ledger = c.ledger_tail(p, LEDGER_ROWS, kinds=["plan_gate_refused", "guard_forgiven"])
    cands = _offer(_pick_misses(requests) + _bench_fails(_read(bench), requests) + _fix_repeats(briefs)
                   + routines + habits + _plan_refusals(ledger, since) + _guard_forgiven(ledger, since)
                   + _stack_rules(p))
    # T-14518: the habits' calls by ISO week of their transcript file, the count of candidates each week
    by_week = collections.Counter(w for x in habits for w in x.get("weeks", {}))
    # the card check is the slow part and needs no lock: it runs before the write holds one
    fresh = [x for x in cands if x["source"] in UNCAPPED or not _covered(x, p.root)]
    covered = len(cands) - len(fresh)

    def attempt(opened):
        added = []
        for cand in fresh:
            if _is_open(cand, opened):
                continue
            added.append({"at": c.now(), "source": cand["source"], "title": cand["title"], "key": cand["key"],
                          "why": cand["why"], "count": cand["count"], "examples": cand["examples"]})
            opened.append((cand["key"], "", set()))
        return added

    if not write:
        opened = _opened(requests)
        return {"added": attempt(list(opened)), "found": len(cands), "covered": covered, "open": len(opened),
                "transcript_by_week": dict(by_week)}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        with c.lock(os.path.dirname(path)):  # two runs at once file one request, not two
            opened = _opened(_requests(path))
            n_open = len(opened)
            added = attempt(opened)
            # T-10440: the top three requests of this run are trials, filed before their requests under the same hold: a
            # busy or unreadable trials file files nothing, so the next run finds the same candidates (none is lost)
            for row in sorted(added, key=lambda r: (-r["count"], r["title"]))[:MINED_TOP]:
                trials.add_mined(p, row)
            for row in added:
                c.append_line(path, json.dumps(row))
    except (c.LockTimeout, OSError, ValueError) as e:  # a busy lock or a torn trials file files nothing: rerun finds it
        return {"added": [], "found": len(cands), "covered": covered, "open": len(_opened(requests)),
                "reason": str(e)}
    for row in added:  # T-10440: the metric the mined trials grade
        c.log_event(p, "card_request", data={"source": row["source"]})
    return {"added": added, "found": len(cands), "covered": covered, "open": n_open, "transcript_by_week": dict(by_week)}
