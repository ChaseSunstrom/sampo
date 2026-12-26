"""T-0707 (Frontier 07, first slice): one local graph joining code, tasks and commits, with time on every edge that has
one, so a query can be asked as of any moment (and backtested). sqlite in the project's Sampo folder; nothing leaves
the machine. Code edges come from graphify's graph.json when the project has one, else from the name-stem mentions
fm impact uses; test links from fm map; task→file edges from Foreman-Task commit trailers and touched events;
co-change from commits. fm graph blast: what a change reaches. fm graph pack: a task's ranked read-set (personalized
PageRank seeded by its words)."""
import collections
import json
import os
import re
import sqlite3
import subprocess
import time

from sampo import core as c

COMMITS = 3000      # newest commits read for co-change and trailers
CO_MAX = 20         # a commit touching more files than this says nothing about which belong together
WORD = re.compile(r"[a-z][a-z0-9]{2,}")
STOP = {"the", "and", "for", "with", "from", "this", "that", "into", "when", "not", "are", "was", "add", "fix", "make",
        "use", "new", "all", "its", "out", "one", "has", "can", "but", "now", "get", "set", "run", "too"}


SHAPE = "text1"           # T-10648: the edge kinds a build holds; a graph built before `text` edges lacks the suffix, so it is rebuilt
TEXT_PATH = re.compile(r"(?<![\w/.@+-])plugin/[\w.@+-]+(?:/[\w.@+-]+)*")
TEXT_TESTS = 4000         # test modules a build reads for the paths their string constants name
TEXT_BYTES = 1 << 20      # of each; a larger one names nothing
TEXT_STRING = 50_000      # the longest string constant searched for a path
TEXT_PATHS = 200          # paths one test is linked to (a test naming more is a scan of the tree, not a reader of each)
TEXT_REACH_CAP = 6        # tests sampo check --affected adds from these edges per diff


def _words(text):
    return {w for w in WORD.findall(text.lower()) if w not in STOP}


def _stamp(p):
    from sampo import map as smap
    head = c._git(p.root, "rev-parse", "HEAD", timeout=10).strip()
    gj = os.path.join(p.root, "graphify-out", "graph.json")
    try:
        led = os.path.getsize(os.path.join(p.dir, "ledger.jsonl"))
    except OSError:
        led = 0
    return f"{head}:{led}:{os.path.getmtime(gj) if os.path.exists(gj) else 0}:{smap.__file__}:{SHAPE}"


def db(p):
    """The graph, rebuilt when HEAD, the ledger or graphify's graph moved since it was built."""
    con = sqlite3.connect(os.path.join(p.dir, "graph.sqlite"))
    con.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    stamp = _stamp(p)
    if (con.execute("SELECT v FROM meta WHERE k='stamp'").fetchone() or [None])[0] != stamp:
        _build(p, con)
        con.execute("INSERT OR REPLACE INTO meta VALUES ('stamp', ?)", (stamp,))
        con.commit()
    return con


def _worktree_copy(f):
    """T-5834: a builder's copy of the repo under .claude/worktrees/ is no file of the project (same rule as split's)."""
    return "/.claude/worktrees/" in "/" + f


def _build(p, con):
    """ponytail: a full rebuild whenever anything moved; incremental (new commits and ledger lines) if it gets slow."""
    from sampo import map as smap
    # Read git before the tables are dropped: an unreadable log or file list refuses and leaves the last graph in place,
    # rather than a graph with no co-change or file edges that looks complete.
    r = c._git(p.root, "log", f"-{COMMITS}", "--no-renames", "-z", "--format=%x01%cI%x09%B", "--name-only",
               timeout=120, proc=True)
    # a repo with no commit yet has no log (git's exit 128 says so); any other failure is unreadable
    raw = r.stdout if r.returncode == 0 else "" if "does not have any commits" in r.stderr else None
    commits = c.git_log_names(raw)
    listed = c.git_paths(c._git(p.root, "ls-files", "-z", timeout=60, fail=None))
    if commits is None or listed is None:
        raise c.PolicyError("graph: git could not list the commits or the tracked files. Retry.")
    con.executescript("DROP TABLE IF EXISTS edges; DROP TABLE IF EXISTS tasks;"
                      "CREATE TABLE edges (src TEXT, dst TEXT, kind TEXT, t TEXT, w REAL);"
                      "CREATE TABLE tasks (id TEXT PRIMARY KEY, type TEXT, title TEXT, created TEXT)")
    rows = []
    tasks = {b.id: b for b in c.load_briefs(p)}
    con.executemany("INSERT INTO tasks VALUES (?,?,?,?)", [(b.id, b.type, b.title, str(b.meta.get("created") or ""))
                                                          for b in tasks.values()])
    files = {f for f in listed if not _worktree_copy(f)}
    for header, names in commits:  # header is "when<TAB>body": the body may hold tabs and newlines, the when never does
        when, _, body = header.partition("\t")
        when = _utc(when)
        changed = [f for f in names if f in files]
        for tid in set(c.task_trailers(body)):
            rows += [(f"task:{tid}", f, "touched", when, 1.0) for f in changed]
        if 2 <= len(changed) <= CO_MAX:
            w = 1.0 / (len(changed) - 1)
            rows += [(a, b, "cochange", when, w) for a in changed for b in changed if a != b]
    for e in c.ledger_tail(p, 50000, kinds=("touched",)):
        f = (e.get("data") or {}).get("file") if e.get("event") == "touched" and e.get("task") else None
        if f and f.startswith(p.root.rstrip("/") + "/") and not _worktree_copy(os.path.relpath(f, p.root)):
            rows.append((f"task:{e['task']}", os.path.relpath(f, p.root), "touched", _utc(str(e.get("ts", ""))), 1.0))
    m = smap.load(p)
    rows += [(t, s, "tests", None, 0.5) for t, srcs in m["tests"].items() for s in srcs
             if not _worktree_copy(t) and not _worktree_copy(s)]
    rows += _code_edges(p, files)
    rows += _text_edges(p, files)
    con.executemany("INSERT INTO edges VALUES (?,?,?,?,?)", rows)
    con.execute("CREATE INDEX IF NOT EXISTS e_src ON edges (src)")
    con.execute("CREATE INDEX IF NOT EXISTS e_dst ON edges (dst)")


def _text_edges(p, files):
    """T-10648: (test, path, 'text', None, weight) for each plugin/ file of the tree that a Python test names in a string
    constant (a docstring or a comment is prose, not a read; a test file is never the target): the tests that read source
    as text, which no import reaches. The weight is 1 over the paths the test names, so a test naming one file outranks a
    test that names fifty."""
    from sampo import cli
    tests = sorted(f for f in files if f.endswith(".py") and c.TESTISH.search(f))[:TEXT_TESTS]
    out = []
    for t in tests:
        try:
            with open(os.path.join(p.root, t), encoding="utf-8", errors="replace") as fh:
                text = fh.read(TEXT_BYTES + 1)
        except OSError:
            continue
        if len(text) > TEXT_BYTES or "plugin/" not in text:
            continue
        named = set()
        for s in cli._strings(text, docstrings=False):
            if len(s) <= TEXT_STRING and "plugin/" in s:
                named.update(m.group(0).rstrip(".") for m in TEXT_PATH.finditer(s))
        named = sorted(f for f in named if f in files and not c.TESTISH.search(f) and f != t)
        out += [(t, f, "text", None, 1.0 / len(named)) for f in named[:TEXT_PATHS]]
    return out


def text_tests(p, paths, *, refresh=True):
    """T-10648: the tests that read one of `paths` as text, best first (the ones naming the fewest paths), from the graph
    on disk as it is: it is never rebuilt here (a build reads 3000 commits). [] when there is no graph, or one built before
    the text edges (a background build is started then), or the graph cannot be read: a source that widens the run, so
    its absence leaves the run as it was. A dry preview (refresh=False) never starts that builder and
    cannot decide that a plugin path lacks readers if the graph is missing or unreadable."""
    def missing():
        if refresh:
            _build_in_background(p)
        elif any(TEXT_PATH.fullmatch(f) for f in paths):
            raise c.PolicyError("cannot preview text readers without a current graph")
        return []

    db_path = os.path.join(p.dir, "graph.sqlite")
    if not os.path.exists(db_path):
        return missing()
    score = collections.Counter()
    try:
        from urllib.parse import quote  # a folder named with ? or # must stay one path in the uri
        uri = f"file:{quote(db_path)}?mode=ro"
        if not refresh:
            # Do not create SQLite sidecars. An active journal may contain newer edges than the main file.
            if any(os.path.lexists(db_path + tail) for tail in ("-wal", "-shm", "-journal")):
                raise c.PolicyError("cannot preview an active graph")
            uri += "&immutable=1"
        con = sqlite3.connect(uri, uri=True, timeout=0.5)
        try:
            if not ((con.execute("SELECT v FROM meta WHERE k='stamp'").fetchone() or [""])[0]).endswith(":" + SHAPE):
                return missing()
            paths = sorted(set(paths))
            for i in range(0, len(paths), 500):
                part = paths[i:i + 500]
                for src, w in con.execute("SELECT src, w FROM edges WHERE kind='text' AND dst IN (%s)"
                                          % ",".join("?" * len(part)), part):
                    score[src] += w
        finally:
            con.close()
    except sqlite3.Error:
        if not refresh:
            raise  # read-only previews must not infer a missing witness from an unreadable graph
        return []
    return sorted(score, key=lambda t: (-score[t], t))


def _utc(iso):
    """An ISO time as UTC 'YYYY-MM-DDTHH:MM:SSZ' so times compare as strings."""
    import datetime
    try:
        return datetime.datetime.fromisoformat(iso.strip().replace("Z", "+00:00")).astimezone(
            datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return iso.strip()


def _code_edges(p, files):
    """(user, used, 'uses') file pairs: graphify's when it has a graph here, else name-stem mentions."""
    from sampo import map as smap
    gj = os.path.join(p.root, "graphify-out", "graph.json")
    if os.path.exists(gj):
        try:
            with open(gj) as f:
                g = json.load(f)
            where = {}
            for n in g.get("nodes") or []:
                sf = str(n.get("source_file") or "")
                rel = os.path.relpath(sf, p.root) if os.path.isabs(sf) else sf
                if rel in files:
                    where[n.get("id")] = rel
            out = {(where[e.get("source")], where[e.get("target")]) for e in (g.get("links") or g.get("edges") or [])
                   if e.get("source") in where and e.get("target") in where
                   and where[e.get("source")] != where[e.get("target")]}
            if out:
                return [(a, b, "uses", None, 1.0) for a, b in sorted(out)]
        except (OSError, ValueError, AttributeError):
            pass
    code = sorted(f for f in files if smap._CODE.search(f))[:3000]
    stems = {f: smap._name_stem(f) for f in code if not smap._TEST.search(f)}
    stems = {f: s for f, s in stems.items() if len(s) >= 4 and s.lower() not in smap._COMMON_STEMS}
    if not stems:
        return []
    # A whole word can only match at its own boundaries. Look it up once instead of testing every
    # module name at each boundary. Punctuated names such as foo-bar can consume several words
    # and must still win over foo and bar, longest first, before moving to the next match.
    special = {re.escape(s) for s in stems.values() if not re.fullmatch(r"\w+", s)}
    choices = sorted(special, key=len, reverse=True) + [r"\w{4,}"]
    pat = re.compile(r"\b(?:" + "|".join(choices) + r")\b")
    by_stem = collections.defaultdict(list)
    for f, s in stems.items():
        by_stem[s].append(f)
    out = []
    for f in code:
        try:
            with open(os.path.join(p.root, f), encoding="utf-8", errors="replace") as fh:
                found = {s for s in pat.findall(fh.read(200_000)) if s in by_stem}
        except OSError:
            continue
        out += [(f, g, "uses", None, 1.0) for s in found for g in by_stem[s] if g != f]
    return out


def _edges(con, as_of, where="", args=()):
    q = f"SELECT src, dst, kind, t, w FROM edges WHERE (t IS NULL OR t <= ?){where}"
    return con.execute(q, (as_of or "9999", *args)).fetchall()


BLAST_BUDGET = 1.0  # seconds fm focus gives the graph query (T-2277)


BUILD_LOCK_S = 600  # a build in flight this young is left alone; an older lock file is a dead build's


def _build_in_background(p):
    """A detached `fm graph build` like fmmap.compact's `fm map`, never two at once (the lock file's age)."""
    if os.environ.get("FOREMAN_NO_BACKGROUND"):
        return
    lock = os.path.join(p.dir, "graph.building")
    try:
        if 0 <= time.time() - os.path.getmtime(lock) < BUILD_LOCK_S:  # a future mtime (clock jump) is expired
            return
    except OSError:
        pass
    try:
        with open(lock, "w", opener=c.lock_opener) as f:
            f.write(str(os.getpid()))
        subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "graph", "build"], cwd=p.root,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        pass


FRESH_COMMITS = 50  # a graph built this many commits before HEAD still answers (T-2336)
TOKEN = re.compile(r"[\w][\w./-]*")


def _repo_files(p, names):
    """The distinct names that are real files inside the project (no globs, no escapes), in order."""
    root = os.path.realpath(p.root)
    paths = []
    for s in names:
        f = os.path.normpath(s)
        real = os.path.realpath(os.path.join(root, f))
        if not re.search(r"[*?\[\]{}]", s) and real.startswith(root + os.sep) and os.path.isfile(real) \
                and f not in paths:
            paths.append(f)
    return paths


def _fresh_con(p):
    """The built graph's connection when it is built and within FRESH_COMMITS of HEAD, else None (and a detached build
    starts: the next focus has it). Never builds in this process: a build runs git log over 3000 commits."""
    db_path = os.path.join(p.dir, "graph.sqlite")
    try:
        con = sqlite3.connect(db_path, timeout=0.5) if os.path.exists(db_path) else None
        # HEAD alone: ledger events and graphify's file don't change co-change history (the stamp starts with HEAD)
        built = con and (con.execute("SELECT v FROM meta WHERE k='stamp'").fetchone() or [""])[0].split(":")[0]
        # commits HEAD has that the built one lacks; a built commit that is gone (rebased away) is an error: stale
        fresh = bool(built) and int(c._git(p.root, "rev-list", "--count", f"{built}..HEAD", timeout=2).strip() or "x") \
            < FRESH_COMMITS
    except Exception:
        fresh = False
    if not fresh:
        _build_in_background(p)
        return None
    return con


def blast_line(p, scope, budget=BLAST_BUDGET, text="", section=False):
    """T-2277: the plan's one-line blast radius for a task's literal scope files (T-2336: with no scope, the repo files
    its `text` names), or "" when there is nothing to say; "unknown" when those files have no co-change history.
    Reads the graph only if it is built and within FRESH_COMMITS of HEAD (focus never rebuilds it: a build runs git log
    over 3000 commits) and stops a slow query after `budget` seconds; any failure is silence.
    T-10641: `section` adds a second line, the rules and shape the files reach (rules_and_shape), when it has any."""
    if scope:
        paths = _repo_files(p, scope)
    else:  # ponytail: any word that is a file; ceiling 300 stats, upgrade is the brief's own file list
        words = {w.rstrip(".,-") for w in TOKEN.findall(text or "")[:2000] if "." in w or "/" in w}
        paths = _repo_files(p, sorted(words)[:300])
    if not paths:
        return ""
    con = _fresh_con(p)
    if con is None:  # the next focus has the blast line
        return ""
    try:
        end = time.monotonic() + budget
        con.set_progress_handler(lambda: int(time.monotonic() > end), 10000)
        r = blast(p, paths[:20], con=con)
    except Exception:  # a hint: it never stops a focus
        return ""
    bits = []
    if r["cochange"]:
        bits.append("co-changes " + ", ".join(r["cochange"][:5]))  # not a list: a sentence in a plan note
    if r["fixes"]:
        bits.append("past FIXes " + ", ".join(f["id"] for f in r["fixes"][:5]))  # not a list: a sentence in a plan note
    line = ("Blast radius (sampo graph blast): " + "; ".join(bits) + "." if bits else
            # a graph that was read and found nothing says so, so the plan shows the check ran
            f"Blast radius (sampo graph blast): unknown, no co-change history for {c.joinmore(paths, 5)}.")
    if not section:
        return line
    try:
        extra = rules_and_shape_line(rules_and_shape(p, paths[:20], con=con))
    except Exception:  # a hint: the blast line stands alone
        extra = ""
    return line + ("\n" + extra if extra else "")


SHAPE_CLASSES_MAX = 8   # test classes named in the section
HAZARDS_MAX = 3         # past FIXes named in the section
SHAPE_READ_MAX = 2_000_000  # a test module read for the classes that name a file: bytes


def _path_rules(p, paths):
    """T-10641: [{id, action, why, unchecked}] for the user's path rules (`sampo rule list` numbers) that match one of the
    files, the way the edit hook matches (the path, and its real path when that differs). A rule the time box cut short
    is `unchecked`. Silence on a rules file that can't be read."""
    found = {}
    root, real = p.root, os.path.realpath(p.root)
    for f in paths:
        for text in dict.fromkeys((os.path.join(root, f), os.path.join(real, f))):
            for n, rule, cut in c.rule_hits(p, "path", text):
                found.setdefault(n, {"id": n, "action": rule.get("action"), "why": c.fit(str(rule.get("why") or ""), 60),
                                     "unchecked": bool(cut)})
    return [found[n] for n in sorted(found)]


def _shape_of(p, paths):
    """T-10641: {modules, all} the repo-shape modules a change to the files can turn red (train.shape_classes; None there
    is `all`, every repo-shape module), or None when the project is not a Sampo tree (no plugin/tests/run.py)."""
    from sampo import train
    if not os.path.isfile(os.path.join(p.root, "plugin", "tests", "run.py")):
        return None
    mods = train.shape_classes(paths)
    return {"modules": list(c.repo_shape_modules() if mods is None else mods), "all": mods is None}


def _shape_class_hits(p, paths, modules):
    """T-10641: 'module.Class' for the top-level test classes of the repo-shape modules whose source names one of the
    files (its relative path or its file name, as a whole word): the classes a change to it is most likely to turn red,
    in the modules' order. Reads the module files only; a missing or large one is skipped."""
    names = sorted({f for x in paths for f in (x, os.path.basename(x)) if f})
    if not names:
        return []
    pat = re.compile(r"(?<![\w.-])(?:" + "|".join(re.escape(x) for x in names) + r")(?![\w])")
    hits = []
    for mod in modules:
        path = os.path.join(p.root, "plugin", "tests", mod + ".py")
        try:
            if os.path.getsize(path) > SHAPE_READ_MAX:
                continue
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        marks = list(re.finditer(r"^class (\w+)", text, re.M))
        for i, m in enumerate(marks):
            if pat.search(text, m.end(), marks[i + 1].start() if i + 1 < len(marks) else len(text)):
                hits.append(f"{mod}.{m.group(1)}")
    return hits[:SHAPE_CLASSES_MAX]


def _hazards(con, paths, as_of=None):
    """T-10641: the past FIXes that touched the most of the files, [{id, title, files}], top HAZARDS_MAX (ties: newest id)."""
    marks = ",".join("?" * len(paths))
    rows = con.execute(
        f"SELECT t.id, t.title, COUNT(DISTINCT e.dst) n FROM edges e JOIN tasks t ON e.src = 'task:' || t.id "
        f"WHERE e.kind = 'touched' AND t.type = 'FIX' AND e.dst IN ({marks}) AND (e.t IS NULL OR e.t <= ?) "
        f"GROUP BY t.id ORDER BY n DESC, t.id DESC LIMIT {HAZARDS_MAX}", (*paths, as_of or "9999")).fetchall()
    return [{"id": i, "title": t, "files": n} for i, t, n in rows]


def _built_at(p):
    """When the graph file was last written, as UTC 'YYYY-MM-DDTHH:MM:SSZ' ("" when it can't be told)."""
    try:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(os.path.join(p.dir, "graph.sqlite"))))
    except OSError:
        return ""


def rules_and_shape(p, paths, con=None, as_of=None):
    """T-10641: what a change to `paths` (repo-relative files, the first 20) reaches beyond its dependents: the user's
    path rules that match (ids from `sampo rule list`), the repo-shape modules it can turn red (`all` when it may reach
    every one; None when the project has no repo-shape tree), the test classes of those modules that name the files,
    and the top past FIXes that touched them (hazards), stamped with when the graph was built (`at`).
    Reads the built graph only: with no `con`, None for a graph that is missing or older than FRESH_COMMITS commits
    (a detached build starts), as blast_line does. A part that fails is left empty: never raises."""
    paths = list(dict.fromkeys(paths))[:20]
    con = con or _fresh_con(p)
    if con is None or not paths:
        return None
    out = {"at": _built_at(p), "rules": [], "shape": None, "classes": [], "hazards": []}
    for key, fn in (("rules", lambda: _path_rules(p, paths)), ("shape", lambda: _shape_of(p, paths)),
                    ("hazards", lambda: _hazards(con, paths, as_of))):
        try:
            out[key] = fn()
        except Exception:  # a hint: one part's failure never takes the others
            pass
    if out["shape"]:
        try:
            out["classes"] = _shape_class_hits(p, paths, out["shape"]["modules"])
        except Exception:
            pass
    return out


def _rules_and_shape_bits(rs):
    """The parts of a rules_and_shape result with something to say, as short phrases."""
    bits = []
    if rs["rules"]:
        bits.append(", ".join(f"rule {r['id']} ({'unchecked' if r['unchecked'] else r['action']})" for r in rs["rules"]))
    sh = rs["shape"]
    if sh:
        bits.append("shape " + (f"all repo-shape modules ({c.joinmore(sh['modules'], 6)})" if sh["all"] else
                                ", ".join(sh["modules"])))
    if rs["classes"]:
        bits.append("test classes naming it " + ", ".join(rs["classes"]))
    if rs["hazards"]:
        bits.append("hazards " + "; ".join(f"{h['id']} {c.fit(h['title'], 50)}" for h in rs["hazards"]))
    return bits


def rules_and_shape_line(rs):
    """T-10641: the focus brief's one line for a rules_and_shape result, or "" when it is None or has nothing."""
    bits = _rules_and_shape_bits(rs) if rs else []
    return f"Rules and shape (sampo graph blast, graph as of {rs['at']}): " + "; ".join(bits) + "." if bits else ""


def rules_and_shape_text(rs):
    """T-10641: `sampo graph blast`'s section for a rules_and_shape result, or "" when it is None or has nothing."""
    bits = _rules_and_shape_bits(rs) if rs else []
    return f"Rules and shape (graph as of {rs['at']}):\n" + "\n".join("  " + b for b in bits) if bits else ""


def blast(p, paths, as_of=None, con=None):
    con = con or db(p)
    marks = ",".join("?" * len(paths))
    ins = _edges(con, as_of, f" AND dst IN ({marks})", paths)
    outs = _edges(con, as_of, f" AND src IN ({marks})", paths)
    co = collections.Counter()
    for s, d, k, t, w in outs:
        if k == "cochange" and d not in paths:
            co[d] += w
    titles = {r[0]: (r[1], r[2]) for r in con.execute("SELECT id, type, title FROM tasks")}
    fixes = sorted({s[5:] for s, d, k, t, w in ins if k == "touched" and titles.get(s[5:], ("",))[0] == "FIX"})
    return {"paths": paths,
            "dependents": sorted({s for s, d, k, t, w in ins if k == "uses" and s not in paths}),
            "tests": sorted({s for s, d, k, t, w in ins if k == "tests"}),
            "text_tests": sorted({s for s, d, k, t, w in ins if k == "text"}),
            "cochange": [f for f, _ in co.most_common(8)],
            "fixes": [{"id": t, "title": titles[t][1]} for t in fixes]}


def fresh_con(p):
    """T-8994: a connection to the built graph when it is within FRESH_COMMITS of HEAD, else None: never a rebuild, never
    a spawn, never a wait past a short lock timeout, and any failure is None (a brief's hint costs a builder nothing)."""
    db_path = os.path.join(p.dir, "graph.sqlite")
    if not os.path.exists(db_path):
        return None
    try:
        con = sqlite3.connect(db_path, timeout=0.5)
        built = (con.execute("SELECT v FROM meta WHERE k='stamp'").fetchone() or [""])[0].split(":")[0]
        if built and int(c._git(p.root, "rev-list", "--count", f"{built}..HEAD", timeout=2).strip() or "x") < FRESH_COMMITS:
            return con
        con.close()
    except Exception:  # noqa: BLE001 — a missing table, a locked file, a gone commit, a git timeout: no graph
        pass
    return None


def pack(p, text, as_of=None, top=15, con=None, budget=None):
    """Files ranked for a task: personalized PageRank over the graph, restarting at the files whose paths and the past
    tasks whose titles share the text's words. con: a graph to read as it is (default: db(p), which rebuilds a stale one);
    budget: seconds, past which a ranking in progress is [] (T-8994: a brief's hint, never a wait)."""
    end = time.monotonic() + budget if budget else None
    con = con or db(p)
    words = _words(text)
    nbr = collections.defaultdict(lambda: collections.defaultdict(float))
    for s, d, k, t, w in _edges(con, as_of):
        nbr[s][d] += w
        nbr[d][s] += w
    named = set()
    query = text.lower()
    seeds = collections.Counter()
    for node in list(nbr):
        if not node.startswith("task:"):
            seeds[node] += len(words & _words(node.replace("/", " ").replace("_", " ").replace(".", " ")))
            if node.endswith(SOURCE) and _named(node, query, words):
                named.add(node)
                seeds[node] += 1  # an exact path may have no non-stop words
    for tid, title, created in con.execute("SELECT id, title, created FROM tasks"):
        if (not as_of or created < as_of) and f"task:{tid}" in nbr:
            seeds[f"task:{tid}"] += len(words & _words(title))
    seeds = {k: v for k, v in seeds.items() if v}
    if not seeds:
        return []
    total = sum(seeds.values())
    restart = {k: v / total for k, v in seeds.items()}
    rank = dict(restart)
    for _ in range(25):  # power iteration, restart probability 0.25
        if end and time.monotonic() > end:
            return []
        nxt =collections.defaultdict(float, {k: 0.25 * v for k, v in restart.items()})
        for u, r in rank.items():
            out = nbr[u]
            tw = sum(out.values())
            for v, w in out.items():
                nxt[v] += 0.75 * r * w / tw
        rank = nxt
    files = [(f, s) for f, s in rank.items() if not f.startswith("task:") and not _worktree_copy(f)
             and os.path.exists(os.path.join(p.root, f))]
    # T-8153: every file the text names ranks above the rest (NEVER a docs or changelog file over a named source), by rank
    return sorted(files, key=lambda x: (x[0] not in named, -x[1]))[:top]


SOURCE = (".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".rb", ".java", ".kt", ".swift", ".c", ".h", ".cc", ".cpp",
          ".cs", ".php", ".sh")  # T-5624: the source files a budgeted pack names (no docs, changelogs or card data)


def _named(node, text, words):
    """T-5624: the file the text names: its whole path, or its file name without the extension, as a word of the text."""
    base = os.path.splitext(os.path.basename(node))[0].lower()
    return node.lower() in text or (base in words and len(base) > 2)


def _budgeted(p, files, budget, top=15, *, query=""):
    """T-5624: count the displayed paths, signatures, indentation and newlines at four characters per token."""
    from sampo import map as smap
    # T-5624: prefer the named definition even in large modules. Keep underscores and take the
    # final component of a dotted name. The file rank and the unbudgeted graph stay unchanged.
    names = set(re.findall(r"\b\w+\b(?!\.\w)", query.lower())) - STOP
    out, used = [], 0
    root = os.path.realpath(p.root)
    for f, score in files:
        if len(out) >= top or used >= budget * 4:
            break
        if (not f.endswith(SOURCE) or _worktree_copy(f) or os.path.isabs(f) or os.path.normpath(f) != f
                or f.startswith("../") or not f.isprintable()):
            continue
        path = os.path.join(root, f)
        header = f"  {len(out) + 1}. {f}"
        size = len(header) + 1
        if used + size > budget * 4 or os.path.realpath(path) != path:
            continue
        try:
            with c.open_regular(path) as fh:
                data = fh.read(TEXT_BYTES + 1)
            if len(data) > TEXT_BYTES or b"\0" in data:
                continue
            text = data.decode("utf-8")
            spans, _ = smap.outline(path, text=text)
        except (OSError, ValueError, RecursionError):
            continue
        lines, sigs = text.splitlines(), []
        first, rest = [], []
        for n, _, depth, label in spans:
            if depth <= 1 and 0 < n <= len(lines):
                group = first if label.rsplit(" ", 1)[-1].lower() in names else rest
                if len(group) < 30:
                    group.append(n)
        for n in first + rest:
            if len(sigs) >= 30:
                break
            line = lines[n - 1].strip()
            if f.endswith(".py"):
                line = re.sub(r"(\)(?:\s*->[^:]*)?:).*", r"\1", line)
            else:
                line = line.partition("{")[0].rstrip()
            line = c.redact(line)
            if used + size + len(line) + 8 > budget * 4:
                if n in first:
                    continue
                break
            sigs.append(line)
            size += len(line) + 8
        out.append({"path": f, "score": round(score, 4), "signatures": sigs})
        used += size
    return out, (used + 3) // 4


def cmd_graph(args):
    from sampo import cli
    p = cli.resolve(args)
    budget = getattr(args, "budget", None)
    if budget is not None and (args.action != "pack" or budget < 1 or args.top < 1):
        raise cli.UsageError("graph pack needs a positive --budget and --top")
    if args.action == "build":
        try:
            con = db(p)
        finally:  # the lock only guards a build in flight (T-2277)
            try:
                os.remove(os.path.join(p.dir, "graph.building"))
            except OSError:
                pass
        n = con.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        return cli.out(args, {"edges": n}, f"Graph: {n} edges (code, tests, tasks, co-change).")
    if args.action == "agents":  # T-3033: the agents, models and tools and their calls (agentnet)
        from sampo import agentnet
        g = agentnet.build(p)
        path = agentnet.write(g, os.path.abspath(args.html) if args.html else None)
        n = len(g["nodes"])
        return cli.out(args, g, f"Agent graph: {n} nodes, {len(g['edges'])} edges, last {g['window_s'] // 60} min. "
                                f"View: {path}")
    if not args.words:
        raise cli.UsageError("fm graph blast PATH… | pack \"<task text>\" [--as-of ISO time] | agents [--html PATH]")
    as_of = _utc(args.as_of) if args.as_of else None
    if args.action == "blast":
        paths = [os.path.relpath(os.path.abspath(w), p.root) if os.path.exists(w) else w for w in args.words]
        con = db(p)
        b = blast(p, paths, as_of, con=con)
        dep, depn = c.more(b["dependents"], 15)
        tst, tstn = c.more(b["tests"], 15)
        txt, txtn = c.more(b["text_tests"], 15)
        text = (f"Blast radius of {', '.join(paths)}" + (f" as of {as_of}" if as_of else "") + ":\n"
                f"  dependents: {', '.join(dep) or 'none'}{f' ({depn})' if depn else ''}\n"
                f"  tests: {', '.join(tst) or 'none linked'}{f' ({tstn})' if tstn else ''}\n"
                f"  tests that read it as text: {', '.join(txt) or 'none'}{f' ({txtn})' if txtn else ''}\n"
                f"  co-change: {', '.join(b['cochange']) or 'none'}\n"
                f"  fixes that touched it: " + (", ".join(f"{x['id']} {c.fit(x['title'], 50)}" for x in b["fixes"][-6:])
                                                or "none"))
        try:  # T-10641: the rules and shape the paths reach; the graph was just read, so it is fresh
            b["rules_and_shape"] = rs = rules_and_shape(p, paths, con=con, as_of=as_of)
        except Exception:  # a hint: the blast above stands alone
            b["rules_and_shape"] = rs = None
        if section := rules_and_shape_text(rs):
            text += "\n" + section
        return cli.out(args, b, text)
    query = " ".join(args.words)
    files = pack(p, query, as_of, max(args.top, 60) if budget else args.top)
    if budget:
        packed, used = _budgeted(p, files, budget, args.top, query=query)
        text = "\n".join(f"  {i}. {e['path']}" + "".join(f"\n       {sg}" for sg in e["signatures"])
                         for i, e in enumerate(packed, 1))
        return cli.out(args, {"files": packed, "tokens": used, "budget": budget}, text)
    return cli.out(args, {"files": [{"path": f, "score": round(s, 4)} for f, s in files]},
                     ("Read first (personalized PageRank from the words, past tasks and the code graph):\n"
                      + "\n".join(f"  {i}. {f}" for i, (f, _) in enumerate(files, 1))) if files else
                     "Nothing in the graph shares those words.")
