"""T-10739. Check for newly copied string collections and unresolved Sampo references.

Run python3 plugin/tests/one_source.py for the full tree. Use --inventory to print
the current duplicate groups and file counts for comparison when folding a copy.
Checks use explicit test names and test modules in collections with a known test,
complete repository paths and backtick-quoted commands. Mark examples with
# example and generated outputs with # generated: followed by their producer.
"""
import argparse
import ast
from collections import defaultdict, deque
import gc
import json
from pathlib import Path
import re
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[2]
BASELINE = Path(__file__).with_name("one_source_baseline.json")
TEST = re.compile(r"(test_\w+)(?:\.py)?(?:(?:::|\.)([A-Z]\w*)(?:(?:::|\.)(test\w*))?)?")
PATH = re.compile(r"([a-z][\w-]*)/[\w./-]*\w/?")
EXEMPT = re.compile(r"#\s*(?:example\b|generated:\s*\S)", re.I)
COMMAND = re.compile(r"`sampo [a-z][^`]*`")
MAX_GROUPS = 297
MAX_SITES = 896  # Lower both ceilings as copied collections are folded.
GROUPS = (ast.List, ast.Tuple, ast.Set)
DEFS = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def test_names(tree):
    """Index test names without importing the test modules. Some references name constants."""
    names = {}
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            names[node.name] = {x.name for x in node.body if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))}
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            for x in node.targets if isinstance(node, ast.Assign) else [node.target]:
                if isinstance(x, ast.Name):
                    names.setdefault(x.id, set())
    return names


def unresolved(value, bare, tests, root, dirs):
    text = value.strip().strip("`")
    m = TEST.fullmatch(text)
    if m and (bare or m[2]):
        mod, cls, method = m.groups()
        if mod not in tests:
            return f"missing test module {mod}"
        if cls and cls not in tests[mod]:
            return f"missing test class {mod}.{cls}"
        if method and method not in tests[mod][cls]:
            return f"missing test method {mod}.{cls}.{method}"
    path = PATH.fullmatch(text)
    # A stem ending in an underscore (such as a test filename prefix) is incomplete.
    if path and path[1] in dirs and not text.endswith("_") and ".." not in text.split("/") and not (root / text).exists():
        return f"missing path {text}"
    if mentions := COMMAND.findall(value):
        from test_docs import sampo_mention_problems
        if unknown := sampo_mention_problems(" ".join(mentions)):
            return "unknown command " + ", ".join(unknown)


def source_nodes(tree, lib):
    """Only emit nodes of interest, always before their children."""
    want = set(GROUPS)
    if lib:
        want.update((*DEFS, ast.Constant, ast.JoinedStr))
    leaves = {ast.Name, ast.Constant, ast.alias, ast.Load, ast.Store, ast.Del}
    nodes = deque([tree])
    while nodes:
        node = nodes.popleft()
        kind = type(node)
        if kind in want:
            yield node
        if kind in leaves:
            continue
        for key in node._fields:
            child = getattr(node, key)
            if type(child) is list:
                for item in child:
                    if isinstance(item, ast.AST):
                        nodes.append(item)
            elif isinstance(child, ast.AST):
                nodes.append(child)


def _collect(root, only=None, loose=False):
    """Parse each Python file once. Retain locations, not whole parsed trees. only: just these repo-relative files; loose: a
    list in a test counts though no library file holds it (yet)."""
    tests_dir = root / "plugin/tests"
    tests = {}
    paths = sorted(tests_dir.glob("*.py"))
    modules = {p.stem for p in paths}
    seen = {}
    refs = []
    for path in sorted((root / "plugin/lib").rglob("*.py")) + paths:
        rel = path.relative_to(root).as_posix()
        if only is not None and rel not in only:
            continue
        lib = rel.startswith("plugin/lib/")
        tree = ast.parse(path.read_bytes(), filename=rel)
        if not lib:
            tests[path.stem] = test_names(tree)
        skip, bare = set(), set()
        for node in source_nodes(tree, lib):
            if isinstance(node, GROUPS):
                parts = [x for x in node.elts if isinstance(x, ast.Constant) and isinstance(x.value, str)]
                if len(parts) >= 3 and len(parts) == len(node.elts):
                    key = tuple(sorted(x.value for x in parts))
                    if lib or loose or key in seen:
                        seen.setdefault(key, defaultdict(list))[rel].append(node.lineno)
                if lib and any((m := TEST.fullmatch(x.value)) and m[1] in modules for x in parts):
                    bare.update(parts)
            elif lib:
                if isinstance(node, DEFS) and node.body and isinstance(node.body[0], ast.Expr):
                    skip.add(node.body[0].value)
                elif isinstance(node, ast.JoinedStr):
                    skip.update(node.values)
                elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node not in skip:
                    text = node.value
                    if "test_" in text or "/" in text or "`sampo " in text:
                        refs.append((rel, node.lineno, node.end_lineno, text, node in bare))
        del tree
    return tests, seen, refs


def scan(root=ROOT):
    """The parser makes many short-lived acyclic nodes. Defer cyclic GC just during the source pass."""
    enabled = gc.isenabled()
    gc.disable()
    try:
        tests, seen, refs = _collect(root)
    finally:
        if enabled:
            gc.enable()
    return {k: dict(v) for k, v in seen.items() if len(v) > 1}, _bad_refs(root, refs, tests)


def _git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return None if r.returncode else r.stdout


def _roots(root):
    """The top folders a path can start with: the tracked ones, so a build/ or an env folder in one checkout changes nothing."""
    listed = _git(root, "ls-files", "-z", "--", ":(top)")
    if listed:
        return {f.split("/", 1)[0] for f in listed.split("\0") if "/" in f and not f.startswith(".")}
    return {p.name for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")}  # no git here: a fixture folder


def _bad_refs(root, refs, tests):
    dirs = _roots(root)
    problems, lines = [], {}
    for rel, start, end, value, is_bare in refs:
        if reason := unresolved(value, is_bare, tests, root, dirs):
            if rel not in lines:
                lines[rel] = (root / rel).read_text(encoding="utf-8").splitlines()
            if not any(EXEMPT.search(line) for line in lines[rel][start - 1:end]):
                problems.append(f"{rel}:{start}: {reason}")
    return sorted(problems)


class _Tests(dict):
    """The test modules by name, each read when it is first asked for."""
    def __init__(self, root):
        super().__init__()
        self.at = {p.stem: p for p in (root / "plugin/tests").glob("*.py")}

    def __contains__(self, mod):
        return mod in self.at

    def __missing__(self, mod):
        self[mod] = test_names(ast.parse(self.at[mod].read_bytes()))
        return self[mod]


def _counts(source):
    """How often each list of three or more words stands in one file's text."""
    out = defaultdict(int)
    for node in source_nodes(ast.parse(source), False):
        words = [x.value for x in node.elts if isinstance(x, ast.Constant) and isinstance(x.value, str)]
        if len(words) >= 3 and len(words) == len(node.elts):
            out[tuple(sorted(words))] += 1
    return out


def changed_files(root=ROOT):
    """(the commit this checkout left the main one at, the Python files under plugin/lib and plugin/tests this checkout changed since it left the main checkout's commit, its
    uncommitted and new ones too); None where git can't say (a copy of the tree without its history)."""
    trees = _git(root, "worktree", "list", "--porcelain")
    head = trees and re.search(r"(?m)^HEAD ([0-9a-f]+)$", trees)
    base = head and (_git(root, "merge-base", "HEAD", head[1]) or "").strip()
    if not base:
        return None
    asked = ("--", "plugin/lib", "plugin/tests")
    changed, new = _git(root, "diff", "--name-only", "-z", "--no-renames", base, *asked), _git(root, "ls-files", "-z", "-o", "--exclude-standard", *asked)
    if changed is None or new is None:
        return None
    return base, {f for f in (changed + new).split("\0") if f.endswith(".py")}


def changed_problems(changed, root=ROOT, saved=None, base=None):
    """What a lane's own files did: a list one of them typed again, a copy one of them folded that is still in the baseline, a
    name one of them holds that is gone. A list that stood in the file at base already is not typed again. The rest of the tree is the train's gate's (scan and compare)."""
    prior = {tuple(key): files for key, files in (json.loads(BASELINE.read_text(encoding="utf-8")) if saved is None else saved)}
    if len(changed) > 100:  # a branch this wide is read faster in one pass over the tree
        copies, bad = scan(root)
        return [x for x in compare(copies, [[list(k), f] for k, f in prior.items()]) + bad if x.split(":", 1)[0] in changed]
    _, own, refs = _collect(root, changed, loose=True)
    was = {f: _counts(_git(root, "show", f"{base}:{f}") or "") if base else {} for f in {f for files in own.values() for f in files}}
    known = {(k, f): max(prior.get(k, {}).get(f, 0), was[f].get(k, 0)) for k, files in own.items() for f in files}
    new = {k for k, files in own.items() if any(len(at) > known[k, f] for f, at in files.items())}
    # Only a file that quotes every word of a new list can hold its copy: the others are not parsed. A list of nothing but
    # escapes is left to the train's gate.
    plain = [w for k in new if (w := [(f"'{x}'", f'"{x}"') for x in k if x.isprintable() and not set(x) & set("\\'\"")])]
    near = set(changed)
    for path in (*(root / "plugin/lib").rglob("*.py"), *(root / "plugin/tests").glob("*.py")) if new else ():
        text = path.read_text(encoding="utf-8")
        if any(all(a in text or b in text for a, b in words) for words in plain):
            near.add(path.relative_to(root).as_posix())
    _, seen, _ = _collect(root, near) if new else (None, {}, None)
    problems = []
    for key in sorted(new):
        for f, at in sorted(seen.get(key, {}).items()):
            if f in changed and len(seen[key]) > 1:
                problems += [f"{f}:{line}: repeated list {key!r} in {', '.join(seen[key])}" for line in sorted(at)[known[key, f]:]]
    for key, files in sorted(prior.items()):
        problems += [f"{f}: remove folded copies of {key!r} from the baseline" for f, n in sorted(files.items())
                     if f in changed and len(own.get(key, {}).get(f, ())) < n]
    return problems + _bad_refs(root, refs, _Tests(root))


def inventory(copies):
    return [[list(key), {p: len(lines) for p, lines in sorted(files.items())}] for key, files in sorted(copies.items())]


def compare(copies, saved):
    prior = {tuple(key): files for key, files in saved}
    problems = []
    if len(saved) != len(prior) or len(prior) > MAX_GROUPS or sum(sum(old.values()) for old in prior.values()) > MAX_SITES:
        problems.append("the baseline must contain unique groups and only shrink")
    for key in sorted(copies.keys() | prior.keys()):
        files, old = copies.get(key, {}), prior.get(key, {})
        for path in sorted(files.keys() | old.keys()):
            locations = sorted(files.get(path, []))
            for line in locations[old.get(path, 0):]:
                problems.append(f"{path}:{line}: repeated list {key!r} in {', '.join(files)}")
            if len(locations) < old.get(path, 0):
                problems.append(f"{path}: remove folded copies of {key!r} from the baseline")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", action="store_true")
    args = parser.parse_args()
    started = time.process_time()
    copies, bad = scan()
    print(f"{len(copies)} groups, {len(bad)} unresolved names, {time.process_time()-started:.2f}s CPU", file=sys.stderr)
    if args.inventory:
        print("[\n" + ",\n".join(json.dumps(row) for row in inventory(copies)) + "\n]")
        print("\n".join(bad), file=sys.stderr)
        return 0
    problems = bad + compare(copies, json.loads(BASELINE.read_text(encoding="utf-8")))
    for issue in problems:
        print(issue, file=sys.stderr)
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
