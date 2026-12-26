"""T-8683..T-8687 (quality round 2): the rules a builder's report and brief are held to, as plain functions over text,
source and git.

- Claims (T-8683): a report's `Claims:` block lists each behavioural claim as `claim -> test node`. A claim with no node,
  or a node that names no test in its file, is refused at the builder's return (refused_claims).
- Boundary rows (T-8684): the functions a task names get their boundary inputs (empty, None, zero, negative, unicode by
  parameter type); a report that does not cover a row is refused (missing_rows).
- Reuse (T-8685): the brief lists the existing functions whose words match the task's; a new function whose body is a
  near-copy of an existing one is refused unless the report gives a `reuse:` reason (inventory, near_copies).
- History (T-8686): each touched file's recent commit subjects go in the brief (range_history).
- Dead ends (T-8687): a command a round reports as refused is recorded per task; later rounds of the same lane are told
  what was already tried, and a command refused twice is not to be retried (record_from_report, dead_end_lines).

Nothing here runs a test; the node check reads files. The lane's return hook calls return_refusals, and the brief calls
brief_block. Every reader treats an unreadable file or a failed git call as "nothing to say", never as an error."""
import ast
import collections
import difflib
import json
import os
import re
import subprocess

_BULLET = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+(.*\S)\s*$")
_NODE = re.compile(r"(?:(?P<file>[\w./-]+\.py)::)?(?P<rest>\w+(?:(?:::|\.)\w+)*)")
_REFUSED = re.compile(r"^\s*[-*]?\s*(?:Refused|Dead end|Abandoned)\s*:\s*(.+?)\s+->\s+(.+?)\s*$", re.I)
_STOP = {"a", "an", "the", "for", "about", "task", "that", "with", "and", "to", "of", "in", "on", "is", "it", "this"}
_HISTORY_FNS = 3  # T-8686: the named functions a brief's history reads with git log -L (measured: ~1.3 s each here)
_ROWS = {  # boundary inputs by annotation; any other type gets the None row only
    "str": ("empty", "None", "unicode"),
    "int": ("zero", "negative", "None"),
    "float": ("zero", "negative", "None"),
    "list": ("empty", "None"), "tuple": ("empty", "None"), "dict": ("empty", "None"), "set": ("empty", "None"),
}
_SKIP_DIRS = {".git", "node_modules", "tests", "__pycache__"}


def _claims_head(line):
    return line.strip().strip("*#_ ").lower().rstrip(":").strip() == "claims"


def claim_rows(report):
    """(claim, node) for each bullet under a `Claims:` heading; node is "" when the bullet names none. The block ends at
    the first non-blank line that is not a bullet."""
    rows, lines, i = [], (report or "").splitlines(), 0
    while i < len(lines):
        if not _claims_head(lines[i]):
            i += 1
            continue
        i += 1
        while i < len(lines):
            ln = lines[i]
            i += 1
            if not ln.strip():
                continue
            m = _BULLET.match(ln)
            if not m:
                break
            text = m.group(1)
            claim, sep, node = text.rpartition("->")
            rows.append((claim.strip(" `*") if sep else text.strip(" `*"), node.strip(" `*") if sep else ""))
    return rows


def _test_file(root, mod):
    for cand in (os.path.join(root, "plugin", "tests", mod + ".py"), os.path.join(root, "tests", mod + ".py"),
                 os.path.join(root, mod + ".py")):
        if os.path.isfile(cand):
            return cand
    return None


def node_problem(root, node):
    """"" when node names a test that exists under root, else why not (file.py::Class::test or module.Class.test)."""
    m = _NODE.fullmatch(node.strip())
    if not m:
        return "not a test node (file.py::Class::test or module.Class.test)"
    parts = re.split(r"::|\.", m.group("rest"))
    if m.group("file"):
        path = os.path.join(root, m.group("file"))
        if not os.path.isfile(path):
            return f"test file {m.group('file')} does not exist"
    elif len(parts) >= 2:
        path = _test_file(root, parts[0])
        if path is None:
            return f"no test module {parts[0]}"
    else:
        return "not a test node (file.py::Class::test or module.Class.test)"
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return f"test file {os.path.relpath(path, root)} cannot be read"
    method = parts[-1]
    if not re.search(rf"def\s+{re.escape(method)}\s*\(", text):
        return f"no test {method} in {os.path.relpath(path, root)}"
    return ""


def refused_claims(report, root, required=False):
    """T-8683: one reason per claim that names no test node, or one that names a node that does not exist. required: a
    builder's return with no Claims block at all is refused too (every brief asks for one)."""
    if required and not any(_claims_head(x) for x in (report or "").splitlines()):
        return ["no Claims block: list each behavioural claim as `claim -> test node`"]
    out = []
    for claim, node in claim_rows(report):
        if not node:
            out.append(f"no test node: {claim}")
            continue
        why = node_problem(root, node)
        if why:
            out.append(f"{claim}: {why}")
    return out


class Row(collections.namedtuple("Row", "fn arg word")):
    __slots__ = ()


def boundary_rows(src, names=None):
    """T-8684: a Row (function, parameter, boundary word) for each parameter of each function in src (only those named in
    names, when given). self and cls are no parameters."""
    try:
        tree = ast.parse(src)
    except (SyntaxError, ValueError):
        return []
    rows = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or (names is not None and node.name not in names):
            continue
        args = node.args.posonlyargs + node.args.args + node.args.kwonlyargs
        for arg in args:
            if arg.arg in ("self", "cls"):
                continue
            ann = ast.unparse(arg.annotation) if arg.annotation is not None else ""
            for word in _ROWS.get(ann, ("None",)):
                rows.append(Row(node.name, arg.arg, word))
    return rows


_WAIVED = re.compile(r"(?i)\bwaived\s*:\s*\S")


def row_answered(line, row, root):
    """T-8684: whether one report line answers this row: it names the row's function and parameter as `fn(arg)`, its
    boundary word, and either a test node that exists under root (`-> node`) or a waiver with its reason."""
    if not re.search(rf"(?<!\w){re.escape(row.fn)}\s*\(\s*{re.escape(row.arg)}\s*\)", line):
        return False
    if not re.search(rf"(?<!\w){re.escape(row.word)}(?!\w)", line, re.I):
        return False
    if _WAIVED.search(line):
        return True
    _, sep, node = line.rpartition("->")
    return bool(sep) and not node_problem(root, node.strip(" `*"))


def missing_rows(report, rows, root):
    """T-8684: each row no line of the report answers, as 'fn(arg): word' (one answer per row: see row_answered)."""
    lines = (report or "").splitlines()
    out = []
    for r in rows:
        label = f"{r.fn}({r.arg}): {r.word}"
        if label not in out and not any(row_answered(ln, r, root) for ln in lines):
            out.append(label)
    return out


def _stems(text):
    out = set()
    for tok in re.findall(r"[a-z]+", (text or "").lower()):
        if tok in _STOP or len(tok) < 3:
            continue
        for suffix in ("ing", "ed", "es", "s", "e"):
            if tok.endswith(suffix) and len(tok) - len(suffix) >= 4:
                tok = tok[: -len(suffix)]
                break
        out.add(tok)
    return out


def _py_files(root):
    """The Python files of the project at root: in a git checkout what git lists, new files included and ignored ones not
    (T-12279: a walk also read 4,000 files of research clones and build output, for each brief), else, and when git lists
    none (a folder another repository ignores), a walk."""
    from sampo import core as c  # T-15181: git through core, which drops what the environment or a lane's config would run
    try:
        r = c._git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--deduplicate", "--", "*.py", proc=True, timeout=30)
        listed = [] if r.returncode else [x for x in r.stdout.split("\0") if x]
    except (OSError, subprocess.SubprocessError):
        listed = []
    if listed:
        for rel in listed:
            parts = rel.split("/")
            if rel and not any(d in _SKIP_DIRS or d.startswith(".") for d in parts[:-1]) and os.path.isfile(os.path.join(root, rel)):
                yield os.path.join(root, rel)
        return
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in _SKIP_DIRS and not d.startswith(".")]
        for f in files:
            if f.endswith(".py"):
                yield os.path.join(dirpath, f)


def inventory(root, text, limit=8, *, preferred=()):
    """Rank distinct public helpers by explicit references, word overlap and task scope."""
    want = _stems(text)
    names = set(re.findall(r"\b[A-Za-z]\w*\b", text))
    explicit = {name for name in names if "_" in name}
    explicit.update(re.findall(r"(?:\x60|\.)([A-Za-z]\w*)\b", text))
    explicit.update(re.findall(r"\b([A-Za-z]\w*)\(", text))
    if not (want or explicit) or limit < 1:
        return []
    hits, where = {}, {}
    for path in _py_files(root):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                src = f.read()
        except OSError:
            continue
        rel = os.path.relpath(path, root)
        start, line = 0, 1
        for m in _TOP_DEF.finditer(src):
            name = m[1]
            words = _stems(name)
            shared = words & want
            if not shared and name not in explicit:
                continue
            line += src.count("\n", start, m.start())
            start = m.start()
            rank = (name not in explicit, -len(shared), rel not in preferred, name not in names,
                    len(words), rel, line)
            if name not in hits or rank < hits[name]:
                hits[name], where[name] = rank, path
    top = sorted(hits.items(), key=lambda x: x[1])[:limit]
    # T-8685 review: the docs are read for the rows only, each row's file parsed once, not once per matching name
    docs = {}
    for path in dict.fromkeys(where[name] for name, _ in top):
        docs.update(_first_docs(path, {name for name, _ in top if where[name] == path}))
    return [f"{rank[-2]}:{rank[-1]} {name}" + (f": {docs[name]}" if docs.get(name) else "") for name, rank in top]


def _first_docs(path, names):
    """T-8685: {name: the first line of its docstring} for the top-level functions `names` of the file at path ('' when
    none, or when the file does not parse). Each name's first definition only."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            nodes = ast.parse(f.read()).body
    except (OSError, SyntaxError, ValueError):
        return {}
    out = {}
    for fn in nodes:
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name in names and fn.name not in out:
            doc = (ast.get_docstring(fn) or "").strip()
            out[fn.name] = doc.splitlines()[0].strip()[:120] if doc else ""
    return out


_TOP_DEF = re.compile(r"^(?:async[ \t]+)?def[ \t]+([A-Za-z]\w*)\s*\(", re.M)  # a public top-level function (a method is indented)


_REUSE = re.compile(r"(?im)^\W*reuse\s*:")


def _bodies(src):
    """Normalize each top-level function once, retaining the order used for the report."""
    try:
        nodes = ast.parse(src).body
    except (SyntaxError, ValueError):
        return []
    return [(fn.name, "\n".join(ast.unparse(stmt) for stmt in fn.body))
            for fn in nodes if isinstance(fn, ast.FunctionDef)]


def _compare(new_fns, existing, threshold):
    old_fns = _bodies(existing)
    out = []
    for name, body in new_fns:
        for other, old in old_fns:
            if not body:  # T-8685: a helper with the same name in another file is compared like any other
                continue
            # The matching blocks cannot contain more characters than the shorter input.
            if 2 * min(len(body), len(old)) / (len(body) + len(old)) < threshold:
                continue
            match = difflib.SequenceMatcher(None, body, old)
            if match.quick_ratio() < threshold:  # character counts give another upper bound
                continue
            ratio = match.ratio()
            if ratio >= threshold:
                out.append(f"{name} ~ {other} ({ratio:.2f})")
    return out


def near_copies(added, existing, report="", threshold=0.9):
    """Compare top-level function bodies unless the report already explains reuse."""
    if _REUSE.search(report or ""):
        return []
    return _compare(_bodies(added), existing, threshold)


def new_defs(head_src, base_src):
    """T-8685: the top-level functions of head_src whose name base_src does not define, as source text ('' when none)."""
    try:
        head = [n for n in ast.parse(head_src or "").body if isinstance(n, ast.FunctionDef)]
        old = {n.name for n in ast.parse(base_src or "").body if isinstance(n, ast.FunctionDef)}
    except (SyntaxError, ValueError):
        return ""
    return "\n".join(ast.unparse(n) for n in head if n.name not in old)


def function_spans(src, names):
    """T-8686: (first, last) line of each function or class in src that names lists, nested ones too (as boundary_rows)."""
    try:
        tree = ast.parse(src or "")
    except (SyntaxError, ValueError):
        return []
    return [(n.lineno, n.end_lineno) for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name in names]


def _subjects(root, n, path, span=None):
    from sampo import core
    cmd = core.git_argv(root, "log", f"-n{n}", "--format=%s")
    cmd += ["-s", f"-L{span[0]},{span[1]}:{path}"] if span else ["--", path]
    try:
        log = subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [s.strip() for s in log.splitlines() if s.strip()]


def range_history(root, paths, n=3, spans=None):
    """T-8686: 'path: subject; subject' for each path with commits, newest first (at most n subjects per range). spans
    (path -> [(first, last)]) asks for the commits that changed those lines (git log -L), so a later commit to other
    lines of the file does not hide a function's own history; a path with no span, or none that resolves, gets its
    whole-file log."""
    out = []
    for path in paths:
        subjects = []
        for span in (spans or {}).get(path, []):
            subjects += _subjects(root, n, path, span)
        subjects = list(dict.fromkeys(subjects)) or _subjects(root, n, path)
        if subjects:
            out.append(f"{path}: " + "; ".join(subjects))
    return out


def _ledger_file(dead_dir, tid):
    return os.path.join(dead_dir, re.sub(r"[^\w.-]", "_", tid) + ".json")


def _ledger(dead_dir, tid):
    try:
        with open(_ledger_file(dead_dir, tid), encoding="utf-8") as f:
            rows = json.load(f)
    except (OSError, ValueError):
        return []
    return [r for r in rows if isinstance(r, dict) and r.get("what")] if isinstance(rows, list) else []


def record(dead_dir, tid, what, why, key=""):
    """T-8687: one refused command or abandoned approach of task tid's lane (written atomically). key: the event a row
    came from; a row whose key is already on the ledger is not written again (a resumed builder re-reads its events)."""
    rows = _ledger(dead_dir, tid)
    if key and any(r.get("key") == key for r in rows):
        return
    rows.append({"what": str(what)[:300], "why": str(why)[:300], **({"key": key} if key else {})})
    os.makedirs(dead_dir, exist_ok=True)
    path = _ledger_file(dead_dir, tid)
    from sampo.base.infra import nofollow
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", opener=nofollow) as f:
        json.dump(rows, f)
    os.replace(tmp, path)


def record_from_report(dead_dir, tid, report):
    """T-8687: record each `Refused:` / `Dead end:` / `Abandoned:` line of a round's report as `what -> why`; returns
    how many were recorded."""
    n = 0
    for line in (report or "").splitlines():
        m = _REFUSED.match(line)
        if m:
            record(dead_dir, tid, m.group(1), m.group(2))
            n += 1
    return n


def dead_end_lines(dead_dir, tid):
    """T-8687: 'already tried: what -> why' per distinct dead end of the lane, and 'do not retry: what' once one has been
    refused twice."""
    rows = _ledger(dead_dir, tid)
    counts = collections.Counter(r["what"] for r in rows)
    out, seen = [], set()
    for r in rows:
        if r["what"] in seen:
            continue
        seen.add(r["what"])
        out.append(f"already tried: {r['what']} -> {r.get('why') or 'no reason given'}")
        if counts[r["what"]] >= 2:
            out.append(f"do not retry: {r['what']}")
    return out


def ledger_dir(project_dir):
    """Where the dead-end ledgers live: one file per task, under the project."""
    return os.path.join(project_dir, "deadends")


def brief_block(root, tid, dead_dir, text, src_by_file):
    """The quality lines a builder's brief carries for its task: the claim format, the boundary rows of the functions the
    task names (src_by_file: path -> source at the base), the helpers that exist for its words (read from root), each
    file's recent history, and the lane's dead ends (read from dead_dir). Empty lists are left out."""
    out = []
    names = {n for n in re.findall(r"\b[A-Za-z_]\w*\b", text or "")}
    rows = [r for src in src_by_file.values() for r in boundary_rows(src, names)]
    if rows:
        out.append("## Boundary rows")
        out.append("Answer each row in your report: `fn(arg): word -> test node`, or `fn(arg): word waived: reason` (T-8684).")
        out += [f"- {r.fn}({r.arg}): {r.word}" for r in rows]
    inv = inventory(root, text, preferred=src_by_file)
    if inv:
        out.append("## Existing helpers for this task (reuse them, or say why not in your report)")
        out += [f"- {x}" for x in inv]
    spans, left = {}, _HISTORY_FNS  # git log -L costs ~1 s a function on a long history: a brief gives _HISTORY_FNS
    for path, src in sorted(src_by_file.items()):
        spans[path] = function_spans(src, names)[:left]
        left -= len(spans[path])
    hist = range_history(root, sorted(src_by_file), spans=spans) if src_by_file else []
    if hist:
        out.append("## Recent history of the files you touch")
        out += [f"- {x}" for x in hist]
    dead = dead_end_lines(dead_dir, tid) if tid else []
    if dead:
        out.append("## Already tried in this lane (do not repeat these)")
        out += [f"- {x}" for x in dead]
    out.append("## Claims format")
    out.append("List each behavioural claim of your report under `Claims:` as `claim -> test node id` "
               "(file.py::Class::test). A claim with no node that exists is refused at your return.")
    return out


_CLASS_LINE = re.compile(r"(?im)^\W*class\s*:\s*\S")
_EDGE_LINE = re.compile(r"(?im)^\W*edge\s*:\s*\S.*->\s*\S")
_SIBLING_LINE = re.compile(r"(?im)^\W*sibling\s*:\s*\S.*->\s*(?:fixed|not affected)\b")


def fix_report_lines():
    """T-8667: the lines a FIX brief asks for in the builder's report."""
    return ["## FIX report lines (T-8667)",
            "Your report states the defect class as `class: <one line>`, each edge case you covered as "
            "`edge: <case> -> <test node>`, and each sibling you checked as `sibling: <path:line> -> fixed | not affected`. "
            "A FIX return without them is refused.", ""]


def fix_refusals(report):
    """T-8667: the FIX report lines a return lacks: its class, an edge line and a sibling line (each with its answer)."""
    out = []
    if not _CLASS_LINE.search(report or ""):
        out.append("FIX report has no `class:` line")
    if not _EDGE_LINE.search(report or ""):
        out.append("FIX report has no `edge: case -> test` line")
    if not _SIBLING_LINE.search(report or ""):
        out.append("FIX report has no `sibling: path:line -> fixed | not affected` line")
    return out


def return_refusals(root, tid, dead_dir, text, report, changed=(), base_src=None, *, claims=False, fix=False):
    """T-8683..T-8685 at the builder's return: the reasons the report is refused (claims without a node that exists,
    boundary rows the report does not cover, a function the round adds that is a near-copy of one already in the tree
    with no `reuse:` reason), after its refused commands are recorded as dead ends (T-8687). changed: the .py files the
    round changed (paths relative to root); base_src: each one's text at the base (a new file has none). Empty when
    nothing is refused or there is no report."""
    if not report:
        return []
    if dead_dir and tid:
        record_from_report(dead_dir, tid, report)
    out = refused_claims(report, root, required=claims)
    if fix:
        out += fix_refusals(report)
    src, added, touched = "", [], set()
    compare = not _REUSE.search(report)
    for f in changed or ():
        try:
            with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                head = fh.read()
        except OSError:
            continue
        touched.add(os.path.normpath(f))
        src += head + "\n"
        if compare:
            added.append(new_defs(head, (base_src or {}).get(f, "")))
    names = {n for n in re.findall(r"\b[A-Za-z_]\w*\b", text or "")}
    rows = boundary_rows(src, names) if src else []
    miss = missing_rows(report, rows, root)
    if miss:
        out.append("boundary rows not covered: " + ", ".join(miss))
    new = _bodies("\n".join(x for x in added if x)) if added else []
    if new:  # T-8685: each other file of the tree is compared one at a time (a concatenation may not parse as one module)
        hits = []
        for path in _py_files(root):
            if os.path.normpath(os.path.relpath(path, root)) in touched:
                continue
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    hits += _compare(new, fh.read(), 0.9)
            except OSError:
                continue
        if hits:
            from sampo import core as c  # the cut says how many it left out (T-2676), not a silent five
            out.append("near-copy of an existing function, not reused (reuse it, or give a `reuse:` reason): "
                       + c.joinmore(hits, 5))
    return out
