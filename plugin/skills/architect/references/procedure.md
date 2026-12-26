# Architect: the full procedure

Paths in this file are relative to the skill folder.

Each section matches a step of `SKILL.md`. Read only the one you are on.

## Shape census

Measure a stable source snapshot. Start with the import root, a Python package, or a folder of scripts. Save this example as `census.py` outside the project. From scratch space run `python3 -I census.py "$source_root" > shape.jsonl`. Add source suffixes as extra arguments, for example `.kt .swift`. Read paths as data. Never paste them into shell commands.

Each JSON row gives a relative path and line count. For Python, the example also counts functions and classes and resolves static imports within this root, including imports inside functions. Missing measurements are null. Skipped or invalid files make the graph incomplete. Check the warnings before drawing conclusions.

```python
import ast, collections, importlib.util, json, os, sys
from pathlib import Path

root = Path(sys.argv[1]).absolute()
if root.is_symlink() or not root.is_dir():
    sys.exit("expected a source directory")
suffixes = set(".py .js .jsx .ts .tsx .go .rs .java .c .h .cpp .cs .rb .php".split() + sys.argv[2:])
skip = {"venv", "env", "node_modules", "vendor", "build", "dist", "target", "__pycache__"}
files = []
for folder, dirs, names in os.walk(root):
    dirs[:] = [d for d in dirs if d not in skip and not d.startswith(".")]
    for name in names:
        p = Path(folder, name)
        if p.suffix in suffixes and not name.startswith(".") and not p.is_symlink() and p.is_file():
            files.append(p.relative_to(root))

prefix = [root.name] if Path("__init__.py") in files else []
modules = {}
for path in files:
    if path.suffix == ".py":
        parts = prefix + list(path.with_suffix("").parts)
        if parts[-1] == "__init__":
            parts.pop()
        modules[".".join(parts)] = path.as_posix()

incoming, rows = collections.Counter(), {}
for path in sorted(files):
    key = path.as_posix()
    row = rows[key] = dict(path=key, lines=None, definitions=None, imports=None, fan_in=None, fan_out=None)
    try:
        with (root / path).open("rb") as f:
            data = f.read(2**21 + 1)
        if len(data) > 2**21:
            raise ValueError("file exceeds 2 MiB")
        row["lines"] = len(data.splitlines())
        if path.suffix != ".py":
            continue
        tree = ast.parse(data)
    except (OSError, SyntaxError, ValueError, RecursionError) as error:
        print("skipped", ascii(key), type(error).__name__, file=sys.stderr)
        continue
    package = ".".join(prefix + list(path.parent.parts))
    edges, count = set(), 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            count += 1
        elif isinstance(node, ast.Import):
            edges.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            try:
                base = importlib.util.resolve_name("." * node.level + (node.module or ""), package)
            except ImportError:
                continue
            for alias in node.names:
                child = base + "." + alias.name
                edges.add(child if child in modules else base)
    local = sorted({modules[n] for n in edges if n in modules} - {key})
    incoming.update(local)
    row.update(definitions=count, imports=local, fan_out=len(local))
for key, row in rows.items():
    if row["imports"] is not None:
        row["fan_in"] = incoming[key]
    print(json.dumps(row))
```

For other languages, use available offline tooling to add edges and definitions. Examples include a local TypeScript compiler, Go package metadata, Rust module declarations and JVM `jdeps` output. If tooling is unavailable, trace the busiest entry points by hand and label the sample. Record cycles as strongly connected components with more than one node.

Add commits per file from the last 30 days of local version history. Check for duplicate concerns by comparing implementations behind shared verbs such as `merge`, `retry` and `redact`. Save the table and top findings in the task's research note (`sampo research add` when available).

## Usage census

- Find the system's own record of what it did: a ledger, structured logs, traces, CI history, shell history of its commands.
- Count per event or command: 30-day and 7-day volume, total and median seconds, money. Sort by total, not count: the slow rare path often costs more than the fast common one.
- The funnel: for a pipeline (filed → built → reviewed → merged → closed), count each stage and the median and p90 wait between stages. The stage with the widest p90 gap is the bottleneck to design around.
- Never used in 30 days: list the features, commands and modules. Each is a deletion candidate; confirm with a grep of callers and the owner's stated wants before cutting.
- Event names change: check the real names in the data before counting (a wrong name reads as zero).
- The 180-day fallback applies only when an event has no record in the 30-day window: take its volumes from the 180-day count, label the row in the fallback column, and never count it as 30-day volume. The fallback supplies counts only, so the seconds and money cells stay “—” unless the 180-day records carry them.
- If there is no usage record at all, state that in the memo. Leave costs, volumes and runtime unknown. Label 180-day commit counts, test references and documented entry points as proxies. Defer removal until owner requirements and callers are clear.

Write the census as one table, sorted by total seconds (not count), one row per event or command:

| Event or command | Volume, 30-day | Volume, 7-day | Total and median seconds | Money | Fallback, 180-day (no record in 30 days) |
|---|---|---|---|---|---|
| <event or command> | <30-day count> | <7-day count> | <total> / <median> seconds | $<amount> | — |
| <event or command> | — | — | — | — | <180-day count> ("no 30-day record; volumes are 180-day") |

## Forces

One short list per heading, each line with its source (a quote, a file, a number):

- Goals, ranked, in the owner's words.
- Bottlenecks, measured (stage, number, date).
- Invariants that must survive any change: security rules and their tests, file and data formats, public commands and flags, on-disk state other tools read.
- Budgets: money per day, latency per call, CPU, the hours available.

## Rewrite or in place

Score at least these three in the memo:

| Option | Wins when | Loses when |
|---|---|---|
| Ground-up rewrite | Tests cannot pin existing behaviour or a platform change is essential. | The tests hold years of edge cases; the old system must keep running meanwhile; nobody can state the full behaviour. |
| Strangler | Clear seams (commands, routes, hooks) can be rerouted one at a time to a new implementation behind the same interface. | The seams are not clean; two implementations of one concern drift. |
| In-place passes | The tests pin behaviour well; the problem is shape (size, coupling, duplication) and a few hot paths. | The core model itself is wrong. |

Rewrite one component in another language only where a measurement says so: a hot path called on every event (latency per call times calls per day), or a component whose correctness the type system would prove. Everything else stays where iteration is fastest.

## Target page

One page, in the repo's docs (or the task's research note while it is a draft):

1. Components: name, one-line job, the data it owns, its public functions or commands.
2. Contracts: what crosses each boundary (types, files, events), and who may call whom.
3. Dependency direction: the layers from the bottom up; nothing imports upward; no cycles.
4. Hot paths: each with its budget (ms per call, minutes per merge) and today's measured number.
5. Deleted: each feature, command or module that goes, with its census line.
6. Kept on purpose: the invariants from Forces, each naming the test that protects it.

## Pass plan

- At most five passes. Each has one goal, a before number, an after target, the files it may touch, and an owner per disjoint file group.
- Order: delete what is unused (it shrinks every later pass) → fix the path that is the bottleneck → split the large modules → speed and language changes.
- Pins first: characterisation tests for the behaviour a pass moves (`../../playbooks/references/clean/characterisation-tests.md`), committed before the first move.
- Splitting a module: keep the old module as a re-export so callers and saved state keep working; move functions with their private helpers; tests that patch an attribute (`mock.patch("pkg.mod.fn")`) patch the old path and miss the moved code, so find them first (`grep -rn "patch(.*pkg.mod\."`) and point them at the new home in the same pass.
- A patch follows the reader: patching `old_mod.fn` reaches only code that looks the name up on `old_mod`, and patching `new_mod.fn` misses callers that still read `old_mod.fn`. Move a consumer and its tests' patch targets in the same step.
- Read the code behind every duplicate claim before planning a pass on it: a shared name, a thin wrapper or an unrelated masker looks like a copy in a grep.
- Parallel agents: one per file group, never two on one file; each runs only its group's tests while working; the full gate runs once when all are back.
- Pause the system's own writers (queues, auto-merges, scheduled jobs) while a pass edits shared files, and resume them after the gate.
- Tag before each pass (`git tag pass-N-start`) so one command rolls it back.

## Fitness checks

Each target rule becomes a test that fails when the shape drifts:

- Import direction: parse imports; fail when a lower layer imports a higher one or a new cycle appears.
- Size caps: fail when a module grows past its cap (start at today's size for old giants and ratchet down).
- One implementation per concern: fail when a second module defines the concern's function names.
- Hot-path budgets: a benchmark with a recorded baseline; fail on a regression past a margin.
- Unused code: a finder for functions with no callers, run in the gate as a report, then as a failure once clean.

Run `sampo gates ID` for this pass. For a normal M pass, preview the close with `sampo task finish ID --dry --audit "<method>" --lens "intent: <scope and before/after numbers>" --lens "adversary: <checks and results>"`. Fill in actual findings from independent reviews. Larger passes need more lenses. Close only with recorded evidence for every required check.
