"""T-3285 (moon C-005835): two open builder lanes that add the same function, or touch the same file, overlap. The lead
sees one OVERLAP line per pair in fm lane list and merges one lane or stops the other before the two conflict.
facts() reads a lane folder's work since it forked from base (committed, uncommitted and untracked); overlap() pairs
lanes that share a def (ranked first), a rule key (T-10639: a MASTER.md or docs/map bullet id, a module-level list or cap
in a .py file: two lanes that edit one list merge clean and still clash) or a file; lines() prints the pairs, then one
note for the lanes not scanned. The diff is the ground truth: brief text isn't compared."""
# map-links: plugin/lib/sampo/lanes.py plugin/tests/test_lane_overlap.py
import ast
import contextlib
import hashlib
import itertools
import json
import os
import re
import subprocess
import time

from sampo import core as c
from sampo import lanes

MAX_PAIRS = 8  # ponytail: the pairs listed; the rows beyond them are cut, not paged
MAX_NAMES = 4  # the shared defs or files a line names before "+N more"
MAX_LINES = 5000  # ponytail: changed lines per lane; a bigger lane is not scanned, so it claims no overlap
TIMEOUT = 10  # seconds per git call
SCAN_WORKERS = 8  # lanes whose facts scan() reads at once (T-12034)
HUB = frozenset({"CHANGELOG.md", "MASTER.md", "README.md"})  # files every lane edits; docs/map/ is hub too (_hub)
# ponytail: a name every file defines (main, setUp, run …) isn't a shared function; test_* aren't either
GENERIC = frozenset({"main", "run", "setUp", "tearDown", "setup", "teardown", "init", "execute", "handle", "get",
                     "set", "update", "load", "save", "helper", "cmd"})
DIFF = ["diff", "--no-ext-diff", "--no-textconv", "--no-color", "--no-renames", "--src-prefix=a/", "--dst-prefix=b/"]  # T-5703: a rename lists both names
LINE = 240  # the widest OVERLAP line
MAX_RULE_FILE = 300_000  # bytes: a .py file past this is not parsed for the lists a lane edits (T-10639)
MAX_RULE_PARSE = 12  # .py files parsed per lane for its lists; the files after them name none
MAX_RULES = 400  # rule keys kept per lane
MEMO = 1  # T-12193: raise it when _facts() reads a lane differently: a lane's kept facts are then read afresh


def _hub(f):
    return f in HUB or f.startswith("docs/map/")


_DIFF_HEAD = re.compile(r'diff --git (?:"a/(?:[^"\\]|\\.)*"|a/.+?) (?:"b/((?:[^"\\]|\\.)*)"|b/(.+))$')
_ESCAPES = {"a": "\a", "b": "\b", "t": "\t", "n": "\n", "v": "\v", "f": "\f", "r": "\r", '"': '"', "\\": "\\"}


def _diff_name(line):
    """The b-side path of a `diff --git` header, or None. T-13947: git writes a name with a newline, tab, quote or backslash
    in C quotes (octal bytes for control characters); those are read back, so the file is not skipped."""
    m = _DIFF_HEAD.match(line)
    if m is None:
        return None
    if m.group(1) is None:
        return m.group(2)
    text, out, i = m.group(1), bytearray(), 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            if re.fullmatch(r"[0-7]{3}", text[i + 1:i + 4]):
                out.append(int(text[i + 1:i + 4], 8))
                i += 4
                continue
            out += _ESCAPES.get(text[i + 1], text[i + 1]).encode("utf-8")
            i += 2
            continue
        out += text[i].encode("utf-8")
        i += 1
    return out.decode("utf-8", "replace")


def _git(cwd, *args):
    """stdout of one git call in cwd; raises on a non-zero exit, a timeout, or a missing git."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}  # T-5703: the lane's git, not an inherited GIT_DIR
    return subprocess.run(c.git_argv(cwd, "-c", "core.fsmonitor=false", "-c", "core.quotePath=false", *args),
                          capture_output=True, text=True, errors="replace", timeout=TIMEOUT, check=True, env=env).stdout


def _added(diff):
    """{file: [def, …]}: every file the diff touches, with the defs its '+' lines open (lanes' _SIGNED_DEF). Context
    names and removed defs don't count; a dunder (__init__ and its kin sit in every class), a test_* and a GENERIC name
    don't either; prose that opens with a keyword ("function returns …") doesn't either: a def is followed by one of
    ( : { < [ ="""
    out, cur = {}, None
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            cur = _diff_name(line)
            if cur is not None:
                out.setdefault(cur, [])
        elif cur is not None and line.startswith("+") and not line.startswith("+++"):
            d = lanes._SIGNED_DEF.match(line)
            name = d.group(1) if d else ""
            if name and re.match(r"\s*[(:{<\[=]", line[d.end():]) and not name.startswith(("__", "test_")) \
                    and name not in GENERIC and name not in out[cur]:
                out[cur].append(name)
    return out


_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
_BULLET = re.compile(r"[+-](?:- |\| )`([^`\s|]{2,80})`")  # a map bullet or table row led by a backticked id
_NAMED = re.compile(r"[+-]- ([A-Z][^(`:|]{2,40}?) \(T-\d+")  # a map bullet led by a name and its task id
_LIST_OPS = frozenset({"add", "update", "append", "extend", "discard", "remove", "setdefault", "insert"})


def _mapkeys(diff):
    """T-10639: {rule:ID}: the ids of the MASTER.md and docs/map bullets or table rows a diff adds, edits or removes. Two
    lanes that edit one bullet merge clean (the map driver unions them) and still say two things about one rule."""
    keys, cur = set(), None
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            cur = _diff_name(line)
        elif cur and (cur == "MASTER.md" or cur.startswith("docs/map/")) and line[:1] in "+-" \
                and not line.startswith(("+++", "---")):
            m = _BULLET.match(line) or _NAMED.match(line)
            if m:
                keys.add("rule:" + m.group(1).strip())
    return keys


def _listkeys(lane, diff):
    """T-10639: {list:FILE::NAME}: the module-level UPPER_CASE names of the .py files in a diff (a list, a set, a cap) whose
    statement a hunk lands in: an entry added inside it, a NAME.add(...) call, a new value. Read from the lane's own file
    (the diff is against the working tree); a file that does not parse, is over MAX_RULE_FILE bytes or past the
    MAX_RULE_PARSE-th names nothing, so a lane is never claimed on a guess."""
    spans, cur = {}, None
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            name = _diff_name(line)
            cur = name if name and name.endswith(".py") and not _hub(name) else None
        elif cur and (m := _HUNK.match(line)):
            start, n = int(m.group(1)), 1 if m.group(2) is None else int(m.group(2))
            spans.setdefault(cur, []).append((start, start + n - 1) if n else (start, start - 1))  # (s, s-1): a pure removal after line s
    keys = set()
    for f, hunks in list(spans.items())[:MAX_RULE_PARSE]:
        path = os.path.join(lane, f)
        try:
            if os.path.islink(path) or not os.path.isfile(path) or os.path.getsize(path) > MAX_RULE_FILE:
                continue
            with open(path, encoding="utf-8", errors="replace") as fh:
                tree = ast.parse(fh.read())
        except (OSError, SyntaxError, ValueError, RecursionError, MemoryError):
            continue
        for st in tree.body:
            name = _list_name(st)
            if not name:
                continue
            lo, hi = st.lineno, getattr(st, "end_lineno", st.lineno)
            if any((a <= hi and b >= lo) if b >= a else lo <= a < hi for a, b in hunks):
                keys.add(f"list:{f}::{name}")
    return keys


def _list_name(st):
    """The UPPER_CASE module name a top-level statement assigns or adds to (NAME = …, NAME |= …, NAME.add(…)), or ""."""
    if isinstance(st, ast.Assign):
        t = st.targets[0] if len(st.targets) == 1 else None
    elif isinstance(st, (ast.AnnAssign, ast.AugAssign)):
        t = st.target
    elif isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) and isinstance(st.value.func, ast.Attribute) \
            and st.value.func.attr in _LIST_OPS:
        t = st.value.func.value
    else:
        return ""
    name = t.id if isinstance(t, ast.Name) else ""
    return name if len(name.lstrip("_")) > 1 and name.lstrip("_").replace("_", "").isalnum() \
        and name.lstrip("_") == name.lstrip("_").upper() else ""


def _split(key):
    """(file, name) of a rule key: 'list:FILE::NAME' gives its file and name, 'rule:ID' no file."""
    rest = key.partition(":")[2]
    file, sep, name = rest.partition("::")
    return (file, name) if sep else ("", rest)


def label(key):
    """What a rule key is called to a reader: the bullet id, or 'NAME in FILE' for a list."""
    file, name = _split(key)
    return f"{name} in {file}" if file else name


def touching(keys, scope, text):
    """The rule keys among `keys` that a task reaches: a list in a file its scope globs name, a table row that is a file its
    scope names, or a bullet id or list name its text mentions as a word (4 characters at least, so 'add' names nothing)."""
    out = []
    for k in keys:
        file, name = _split(k)
        if any(c.glob_match(file or name, s) for s in scope) or (
                len(name) >= 4 and re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", text)):
            out.append(k)
    return out


LANE_RULE_MAX = 30  # lanes whose rule edits a brief reads
LANE_RULE_S = 20.0  # seconds a brief spends reading them; the lanes after it are named as not read


def many(folders, base):
    """T-12279: {lane folder: facts()} of these folders at base, SCAN_WORKERS side by side: the two warnings of one brief read
    the same lanes, one after the other. A folder not begun within LANE_RULE_S is left out."""
    from concurrent.futures import ThreadPoolExecutor
    folders, until = list(dict.fromkeys(folders)), time.monotonic() + LANE_RULE_S
    if not folders:
        return {}
    with kept() as memo, ThreadPoolExecutor(max_workers=min(SCAN_WORKERS, len(folders))) as ex:
        got = list(ex.map(lambda x: facts(x, base, memo) if time.monotonic() < until else None, folders))
    return {x: f for x, f in zip(folders, got) if f is not None}


def brief_lines(b, base, briefs, known=None):
    """T-10639: a warning line per other open lane (of `briefs`, a lane folder, not closed or dropped) whose diff, read at
    `base` (stamped in the line), edits a rule bullet or a list the task b reaches: a list in a file its scope names, or a
    bullet id or list name its title or steps mention. Two lanes that edit one list merge clean and still break each other,
    and the train puts them in separate rounds; the later one lands after the first, or keeps its entries apart. At most
    LANE_RULE_MAX lanes and LANE_RULE_S seconds; the rest are counted in a note, a lane git can't read names nothing.
    known: what many() read of them already."""
    scope = [s for s in (b.meta.get("scope") or []) if isinstance(s, str)]
    try:
        text = " ".join([b.title or "", *(getattr(s, "text", "") or "" for s in b.steps())])
    except Exception:  # noqa: BLE001 — a brief that can't list its steps names its title only
        text = b.title or ""
    cands = [x for x in briefs if x.id != b.id and x.meta.get("lane") and x.status not in c.CLOSED | {"dropped"}
             and not x.meta.get("lane_spike") and os.path.isdir(x.meta["lane"])]
    out, t0 = [], time.monotonic()
    with kept() as memo:
        for n, x in enumerate(cands[:LANE_RULE_MAX]):
            if time.monotonic() - t0 > LANE_RULE_S:
                out.append(f"Note: {len(cands) - n} lanes not read for a rule or list overlap (the {LANE_RULE_S:.0f} s "
                           "budget ran out): sampo lane list shows them")
                return out  # the with block still keeps what was read
            got = touching(((known or {}).get(x.meta["lane"]) or facts(x.meta["lane"], base, memo))["rules"], scope, text)
            if got:
                out.append(f"Warning: {x.id}'s lane ({c.fit(c.plain(x.title), 60)}) edits "
                           f"{c.joinmore([c.fit(c.plain(label(k)), 80) for k in got], 4)}, which this task's scope or text "
                           f"names (read at base {base[:9]}): the train lands two lanes on one rule in separate rounds; land "
                           f"after {x.id} or keep your entries apart (sampo lane list)")
    if len(cands) > LANE_RULE_MAX:
        out.append(f"Note: {len(cands) - LANE_RULE_MAX} lanes not read for a rule or list overlap (the first "
                   f"{LANE_RULE_MAX} were read): sampo lane list shows them all")
    return out


def _unscanned():
    return {"files": [], "defs": [], "rules": [], "scanned": False}


@contextlib.contextmanager
def kept():
    """T-12193: the memo that facts() answers from, {lane folder: {fork, key, facts}}, kept on disk because each sampo call
    is a new process. Written back when it changed, without the folders that are gone. A memo that can't be read or
    written costs a fresh read, never the answer; two writers at once lose a row, which the next call reads again."""
    path = os.path.join(c.state_dir(), "cache", "lane-overlap.json")
    try:
        with open(path, encoding="utf-8") as f:
            memo = json.load(f)
    except (OSError, ValueError):
        memo = {}
    memo = memo if isinstance(memo, dict) else {}
    before = dict(memo)
    yield memo
    if memo != before:
        with contextlib.suppress(OSError):
            c.write_atomic(path, json.dumps({k: v for k, v in memo.items() if os.path.isdir(k)}), durable=False)


def _state(lane):
    """T-12193: (its HEAD, its untracked files, a hash of all that differs from HEAD) of a lane folder, in one git call. The
    hash holds what git status says and the size, times and inode of each file it names, so an edit to an edited file
    changes it too. --no-optional-locks: a builder's own git never meets this read's index lock."""
    out = _git(lane, "--no-optional-locks", "status", "--porcelain=v2", "--branch", "--untracked-files=all", "--no-renames",
               "--ignore-submodules=none", "-z")
    head, untracked, seen = "", [], []
    for rec in out.split("\0"):
        kind = rec[:2]
        if kind == "# ":
            head = rec.removeprefix("# branch.oid ") if rec.startswith("# branch.oid ") else head
            continue
        if kind not in ("1 ", "u ", "? "):
            continue
        path = rec[2:] if kind == "? " else rec.split(" ", 8 if kind == "1 " else 10)[-1]
        if kind == "? ":
            untracked.append(path)
        try:
            st = os.lstat(os.path.join(lane, path))
            seen.append((rec, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino))
        except OSError:  # gone; or a name that is not UTF-8, whose file can't be asked: never the same twice
            seen.append((rec, os.urandom(8) if "\ufffd" in path else b""))
    return head, untracked, hashlib.sha256(repr(seen).encode("utf-8", "surrogateescape")).hexdigest()


def facts(lane, base, memo=None):
    """_facts() of a lane folder against base (a commit), from `memo` (kept()) when nothing it reads has changed since. A lane
    that did not change costs one git call, two after base moved (T-12193: 400 lanes are 1,600 calls without it). The
    memo is keyed on the fork point, not on base, so trunk moving on does not spoil it. A read that failed is never kept."""
    if not lane:
        return _unscanned()
    row = (memo or {}).get(lane)
    row = row if isinstance(row, dict) else {}
    try:
        head, untracked, state = _state(lane)
        fork = row.get("fork")
        if not (c.full_sha(base) and isinstance(fork, list) and fork[:2] == [base, head]):
            fork = [base, head, _git(lane, "merge-base", base, "HEAD").strip()]
        key = [MEMO, MAX_LINES, MAX_RULE_FILE, MAX_RULE_PARSE, MAX_RULES, fork[2], head, state]
        got = row.get("facts") if row.get("key") == key else None
        if not (isinstance(got, dict) and set(got) == set(_unscanned())):
            got = _facts(lane, fork[2], untracked)
    except (OSError, subprocess.SubprocessError, ValueError):
        return _unscanned()
    if memo is not None:
        memo[lane] = {"fork": fork, "key": key, "facts": got}
    return got


def _facts(lane, mb, untracked):
    """{files, defs, rules, scanned}: what a lane folder adds since it forked at mb (a commit): its committed work, its
    uncommitted tracked edits and its untracked files. rules (T-10639): the map bullets (MASTER.md, docs/map) and the
    module-level lists and caps its tracked diff edits, as 'rule:ID' and 'list:FILE::NAME' (hub files are no file overlap,
    but one bullet or one list edited by two lanes is a rule overlap). A folder git can't read raises: facts() calls it
    unscanned, naming nothing. A lane over MAX_LINES changed lines is not scanned: it is never paired, but its files are
    still named (holds() claims them, so the hold never fails open on size)."""
    # Read names and the line budget from the same diff. Localized shortstat
    # cannot tell us a count. Patch headers can quote otherwise valid paths.
    tracked, changed = set(), 0
    for row in _git(lane, *DIFF, "--numstat", "-z", mb).split("\0"):
        if not row:
            continue
        plus, minus, path = row.split("\t", 2)  # --no-renames keeps one path, even with tabs
        tracked.add(path)
        if (plus, minus) != ("-", "-"):  # binary files hold their path but have no line count
            changed += int(plus) + int(minus)
    named = tracked.union(untracked)
    if changed > MAX_LINES:
        return {"files": sorted(named), "defs": [], "rules": [], "scanned": False}
    diff = _git(lane, *DIFF, "-U0", mb) if tracked else ""
    added = _added(diff)
    rules = _mapkeys(diff) | _listkeys(lane, diff)
    files = tracked.union(added)
    defs = {d for ds in added.values() for d in ds}
    budget = MAX_LINES - changed
    for f in untracked:
        path = os.path.join(lane, f)
        if os.path.islink(path) or not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            body = list(itertools.islice(fh, budget + 1))  # reads at most the budget left, never the whole file
        if len(body) > budget:
            return {"files": sorted(named), "defs": [], "rules": [], "scanned": False}
        budget -= len(body)
        files.add(f)
        defs |= {d for ds in _added(f"diff --git a/{f} b/{f}\n" + "".join("+" + x for x in body)).values()
                 for d in ds}
    return {"files": sorted(files), "defs": sorted(defs), "rules": sorted(rules)[:MAX_RULES], "scanned": True}


def overlap(lanes_facts):
    """Pairs of lanes {task id: facts} that share an added def, a file (hub files don't count) or a rule key: [{a, b, defs,
    files, rules, advice}], a before b, the pairs sharing defs first (more first), then the ones sharing rules or files;
    at most MAX_PAIRS."""
    ids = sorted(lanes_facts)
    rows = []
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            defs = sorted(set(lanes_facts[a].get("defs", [])) & set(lanes_facts[b].get("defs", [])))
            files = sorted(f for f in set(lanes_facts[a].get("files", [])) & set(lanes_facts[b].get("files", []))
                           if not _hub(f))
            rules = sorted(set(lanes_facts[a].get("rules", [])) & set(lanes_facts[b].get("rules", [])))
            if defs or files or rules:
                rows.append({"a": a, "b": b, "defs": defs, "files": files, "rules": rules,
                             "advice": _advice(f"OVERLAP {a} and {b}: ", defs, files, rules)})
    rows.sort(key=lambda r: (not r["defs"], -len(r["defs"]), -len(r["rules"]), -len(r["files"]), r["a"], r["b"]))
    return rows[:MAX_PAIRS]


def _advice(head, defs, files, rules=()):
    """'both add …[, touch …][ and edit …]: <tail>' that fits LINE after head. The names are cut to fit; the tail stays whole."""
    what = ([f"add {c.joinmore(defs, MAX_NAMES)}"] if defs else []) + ([f"touch {c.joinmore(files, MAX_NAMES)}"]
                                                                    if files else []) + \
        ([f"edit {c.joinmore([label(k) for k in rules], MAX_NAMES)}"] if rules else [])
    tail = ("merge one and stop the other's copy before they conflict" if defs
            else "merge one first; the other rebases on it" if files or not rules
            else "merge one first and train the other after it: they merge clean and still clash")
    room = LINE - len(head) - len("both ") - len(": ") - len(tail)
    return f"both {c.fit(c.plain(' and '.join(what)), max(room, 1))}: {tail}"


def lines(ov, keep=None):
    """fm lane list's OVERLAP lines: one per pair, naming both tasks and what they share; then one note naming the
    open lanes that could not be scanned. keep (T-5687, a builder's compact list): only the pairs and unscanned ids
    that name a task id in keep."""
    overlaps = [r for r in ov["overlaps"] if keep is None or r["a"] in keep or r["b"] in keep]
    unscanned = [t for t in ov["unscanned"] if keep is None or t in keep]
    out = [f"OVERLAP {r['a']} and {r['b']}: {r['advice']}" for r in overlaps]
    if unscanned:
        out.append(f"OVERLAP ?: {', '.join(unscanned)} not scanned")
    return out


def head(root):
    """T-5703: the commit the main checkout at root is on, the base every lane's facts are taken from; "" when git
    can't say (every lane is then unscanned)."""
    try:
        return _git(root, "rev-parse", "HEAD").strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def holds(lane, base, memo=None, known=None):
    """T-5703: the files an open lane that names no scope holds for brief --ready: what its branch changed since base,
    hub files aside (every lane edits them, as in overlap). Nothing when git can't read the lane (unscanned)."""
    return [f for f in ((known or {}).get(lane) or facts(lane, base, memo))["files"] if not _hub(f)]


def scan(root, rows):
    """overlap() over fm lane list's rows: the open builder lanes (a branch, a folder, a task not closed) by that task.
    {overlaps, unscanned}: an open lane git can't read is named in unscanned and paired with nothing."""
    base = head(root)
    todo = []
    for r in rows:
        tid = next((t["id"] for t in r["tasks"] if t["status"] not in c.CLOSED), None)
        if tid and r["branch"] and not r["missing"]:
            todo.append((tid, r.get("path", "")))
    # T-12034: each lane's facts were ~5 git calls; 400 lanes one at a time took 175 s of a 195 s lane list. The calls
    # are subprocesses, so a few threads run them side by side; the answer is the same, in the rows' order.
    from concurrent.futures import ThreadPoolExecutor  # here, not at import: lanes imports this module on hook paths
    with kept() as memo, ThreadPoolExecutor(max_workers=max(1, min(SCAN_WORKERS, len(todo)))) as ex:
        got = list(ex.map(lambda t: facts(t[1], base, memo), todo))
    open_, unscanned = {}, []
    for (tid, _), f in zip(todo, got):
        if f["scanned"]:
            open_[tid] = f
        else:
            unscanned.append(tid)
    return {"overlaps": overlap(open_), "unscanned": unscanned}
