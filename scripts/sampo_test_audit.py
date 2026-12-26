"""T-12824. Find duplicated test bodies and expensive fixtures to review without importing tests.

Supply run.py .times.json for the same revision. Add fully qualified test method keys and elapsed
seconds to rank groups with complete measurements first. Class totals guide inspection when timings
are missing. Inspect inherited helpers and fixture differences before consolidating any matches.
"""
import argparse
import ast
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path


def _name(node):
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else ""


def _method(fn):
    name = fn.name
    body = fn.body[1:] if ast.get_docstring(fn) is not None else fn.body
    if not body or all(isinstance(x, ast.Pass) for x in body):
        return None
    uses, helpers, permitted = set(), set(), set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Name) and node.id == "self":
            uses.add(node)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self":
            if node.attr.startswith("assert") or node.attr in ("fail", "subTest"):
                permitted.add(node.value)
            else:
                helpers.add(node.attr)
    # Retain decorators, arguments and literal values. Disregard location, method name and docstring.
    fn.name, fn.body = "test", body
    signature = hashlib.sha256(ast.dump(fn).encode()).digest()
    return name, signature, sorted(helpers), bool(uses and uses == permitted and not fn.decorator_list)


def audit(tests, times):
    def cost(name):
        n = times.get(name)
        return n if type(n) in (float, int) and math.isfinite(n) and n >= 0 else None

    duplicates, local = defaultdict(list), {}
    setup, unreadable, shadowed, count = [], [], [], 0

    def visible(scope, nodes):
        # Discovery sees only the last binding. Keep earlier definitions out of cost and duplicate counts.
        found = {}
        for node in nodes:
            if node.name in found and (isinstance(node, ast.ClassDef) or node.name.startswith("test")):
                shadowed.append(dict(name=f"{scope}.{node.name}", line=found[node.name].lineno, replaced_at=node.lineno))
            found[node.name] = node
        return found

    for path in sorted(tests.glob("test_*.py")):
        try:
            source = ast.parse(path.read_bytes(), filename=path.name)
        except (OSError, SyntaxError, ValueError, RecursionError):
            unreadable.append(path.name)
            continue
        classes = visible(path.stem, (c for c in source.body if isinstance(c, ast.ClassDef)))
        for cls, node in classes.items():
            key = f"{path.stem}.{cls}"
            methods = (f for f in node.body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)))
            funcs = visible(key, methods).values()
            local[key] = {f.name for f in funcs if not f.name.startswith("test_")}
            candidates = []
            for fn in funcs:
                if not fn.name.startswith("test_"):
                    continue
                method = _method(fn)
                if method is None:
                    continue
                count += 1
                name, signature, helpers, simple = method
                duplicates[signature].append((key, name, helpers))
                if simple:
                    candidates.append(name)
            if not candidates:
                continue
            # Follow only unambiguous local setup definitions. Never assume an imported fixture is free.
            seen = set()
            while cls in classes and cls not in seen:
                seen.add(cls)
                parent = classes[cls]
                if any(getattr(f, "name", "") == "setUp" for f in parent.body):
                    setup.append({"class": key, "class_seconds": cost(key), "methods": candidates,
                                  "setup": f"{path.stem}.{cls}.setUp"})
                    break
                cls = _name(parent.bases[0]) if len(parent.bases) == 1 else ""

    matches = []
    for group in duplicates.values():
        if len(group) < 2:
            continue
        owners = {c for c, _, _ in group}
        helpers = {c + "." + h for c, _, names in group for h in names if h in local[c]}
        methods = [dict(name=f"{c}.{m}", measured_seconds=cost(f"{c}.{m}")) for c, m, _ in group]
        durations = [m["measured_seconds"] for m in methods]
        matches.append(dict(same_class=len(owners) == 1,
                            method_seconds=round(sum(durations), 6) if None not in durations else None,
                            class_seconds=round(sum(cost(c) for c in owners), 3) if
                            all(cost(c) is not None for c in owners) else None,
                            methods=methods, helpers=sorted(helpers)))

    def measured(row):
        seconds = row["method_seconds"]
        return (seconds is None, order(row) if seconds is None else -seconds)

    def order(row):
        return -(row["class_seconds"] if row["class_seconds"] is not None else -1)

    return dict(scanned=count, unreadable=unreadable, shadowed=shadowed, duplicates=sorted(matches, key=measured),
                setup_review=sorted(setup, key=order))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("times", type=Path)
    parser.add_argument("--tests", type=Path, default=Path("plugin/tests"))
    args = parser.parse_args()
    results = audit(args.tests, json.loads(args.times.read_text()))
    print(json.dumps(results, indent=2))
    raise SystemExit(1 if results["unreadable"] or results["shadowed"] else 0)
