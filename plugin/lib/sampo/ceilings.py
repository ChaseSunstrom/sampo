"""T-3777: the ceiling register. Every named ceiling in plugin/ (a `ponytail:` note, an "X if Y starts to matter" line, an
"add when ..." line) is a row: its file, its line and the symbol it sits in. A row whose Y has a live measure in MEASURES
is checked against its threshold; every other row reads "unmeasured". A ceiling that binds (its measure past its
threshold) opens its own task with the numbers, once: eco.capture_once is keyed by the row, so a second sweep asks once.
Only the rows a measure is written for are checked; a new measure is one MEASURES entry."""
import ast
import os
import re

from sampo import core as c

MARK = re.compile(r"ponytail:|starts? to matter|\badd when\b", re.I)
SKIP_DIRS = {"tests", "__pycache__", "fixtures"}
TEXT_MAX = 160
MAX_BYTES = 4_000_000  # a bundle or a data file is not read for notes; cli.py (1.6 MB) and lanes.py (1.6 MB) are read (T-3777)


def _open_tasks(p):
    """The project's open tasks: the newest ones go to a child project when they pass relate's MAX_TASKS."""
    return sum(1 for b in c.load_briefs(p) if b.status in c.OPEN)


def _widest_scope(p):
    """The widest open task's scope, in files: kickoff reads only the first MAX_SCAN files of a scope (kickoff.py:17)."""
    return max((len(b.meta.get("scope") or []) for b in c.load_briefs(p) if b.status in c.OPEN), default=0)


def _recorded(p, kind, miss):
    """This project's ledger events of one kind (within its last 20000 lines) that miss(event) names."""
    return sum(1 for e in c.ledger_tail(p, 20000, kinds=(kind,)) if miss(e))


def _which_misses(p):
    """fm which searches whose receipt holds no hit on any shelf (a tool_search with every shelf at 0)."""
    def nothing(e):
        hits = (e.get("data") or {}).get("hits")
        return hits is not None and not any(hits.values())
    return _recorded(p, "tool_search", nothing)


def _recall_misses(p):
    """fm recall --ask questions that matched no passage (a recall_miss record, written where the answer is empty)."""
    return _recorded(p, "recall_miss", lambda e: True)


# row id (file relative to plugin/, then the symbol) -> (what Y is, its unit, the threshold, its measure of p)
MEASURES = {
    "lib/sampo/relate.py:<module>": ("open tasks in one project (relate's MAX_TASKS)", "tasks", 150, _open_tasks),
    "lib/sampo/kickoff.py:<module>": ("widest open scope (kickoff's MAX_SCAN cuts a scope past 300 files)", "files", 300,
                                      _widest_scope),
    "lib/sampo/which.py:<module>": ("fm which searches with no hit on any shelf", "misses", 20, _which_misses),
    "lib/sampo/recall.py:_tokens": ("fm recall --ask questions with no matching passage", "misses", 20,
                                    _recall_misses),
}


def _symbol_at(spans, line):
    """The innermost def or class holding line, or <module>."""
    best = None
    for start, end, name in spans:
        if start <= line <= end and (best is None or start >= best[0]):
            best = (start, name)
    return best[1] if best else "<module>"


def _spans(text):
    try:
        tree = ast.parse(text)
    except SyntaxError:  # a file that does not parse keeps its notes, all under <module>
        return []
    return [(n.lineno, getattr(n, "end_lineno", None) or n.lineno, n.name) for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]


def rows(root=None, skipped=None):
    """Every ceiling note under root (plugin/ by default), sorted by file then line, each as a dict with id, file, line,
    symbol and text. The id is the file and the symbol, so a measure keeps its key when the lines above it move.
    A file over MAX_BYTES is not read; its path is appended to skipped when a list is given, so no skip is silent."""
    root = root or c.PLUGIN_ROOT
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS and not d.startswith("."))
        for f in sorted(fns):
            if not (f.endswith(".py") or "." not in f):  # code: Python, and the extensionless hook scripts (hooks/compact)
                continue
            path = os.path.join(dp, f)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            if rel == "lib/sampo/ceilings.py":
                continue  # this module's own MARK text is not a ceiling note
            try:
                if os.path.getsize(path) > MAX_BYTES:
                    if skipped is not None:
                        skipped.append(rel)
                    continue
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
            except OSError:
                continue
            spans = None
            for i, line in enumerate(text.splitlines(), 1):
                if not MARK.search(line):
                    continue
                if spans is None:
                    spans = _spans(text)
                sym = _symbol_at(spans, i)
                out.append({"id": f"{rel}:{sym}", "file": rel, "line": i, "symbol": sym,
                            "text": line.strip()[:TEXT_MAX]})
    return out


def check(p, rs):
    """Each row with its measure: {value, threshold, unit, label, binds} for a row in MEASURES, else None (unmeasured).
    A measure that raises is unmeasured too, with the reason on the row."""
    out = []
    for r in rs:
        m = MEASURES.get(r["id"])
        row = {**r, "measure": None}
        if m:
            label, unit, threshold, fn = m
            try:
                value = fn(p)
                row["measure"] = {"label": label, "value": value, "unit": unit, "threshold": threshold,
                                  "binds": value > threshold}
            except Exception as e:  # noqa: BLE001 - a measure that fails leaves its row unmeasured, the rest stand
                row["unmeasured_why"] = f"{type(e).__name__}: {str(e)[:120]}"
        out.append(row)
    return out


def bind(p, checked):
    """Opens a task for each binding ceiling, with its numbers, once per row (capture_once is keyed by it). Returns the
    (task id, new) pairs it asked for."""
    from sampo import eco
    done = []
    for r in checked:
        m = r.get("measure")
        if not (m and m["binds"]):
            continue
        text = (f"Ceiling binds: {r['file']}:{r['line']} ({r['symbol']}): {m['label']} is {m['value']} {m['unit']}, "
                f"past {m['threshold']}. The note there: {r['text']}\n\nceiling {r['id']}")  # the key: a second sweep asks once
        b, new = eco.capture_once(p, text, "CLEAN", "discovered", key=f"ceiling {r['id']}")
        done.append((getattr(b, "id", None), new))
    return done


def cmd(args):
    from sampo import cli
    p = c.find_project(os.getcwd(), create=False)
    skipped = []
    checked = check(p, rows(skipped=skipped))
    bound = bind(p, checked) if p else []  # T-3777: a binding ceiling opens its task on every sweep, asked once
    data = {"rows": checked, "bound": [{"task": t, "new": n} for t, n in bound], "skipped": skipped}
    lines = []
    for r in checked:
        m = r["measure"]
        state = (f"{m['value']} of {m['threshold']} {m['unit']}" + ("  BINDS" if m["binds"] else "")) if m else \
            ("unmeasured" + (f" ({r['unmeasured_why']})" if r.get("unmeasured_why") else ""))
        lines.append(f"{r['file']}:{r['line']}  {r['symbol']}  {state}")
    lines.append(f"{len(checked)} ceilings; {sum(1 for r in checked if r['measure'])} measured, "
                 f"{sum(1 for r in checked if r['measure'] and r['measure']['binds'])} binding")
    if skipped:
        lines.append(f"not read (over {MAX_BYTES} bytes): {', '.join(skipped)}")
    cli.out(args, data, "\n".join(lines))
    return 0
