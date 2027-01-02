"""How much the tests a model wrote from the request alone are worth: which wrong answers they catch.

Each accepted answer of a smith_native run is broken in one place at a time, where it differs from the old package. A
broken copy that still passes the visible tests and fails the held-out ones is a wrong answer the worker could have
accepted. The script counts how many of those each saved test file refuses. Only for cases already scored.
"""
import argparse
import ast
import copy
import json
from pathlib import Path
import random

import smith_native as native
import smith_tasks as tasks

SWAP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In,
        ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add, ast.FloorDiv: ast.Mult, ast.And: ast.Or, ast.Or: ast.And}


def breaks(tree, changed):
    """Yields the tree with one thing wrong on a changed line: a comparison, an operator, a constant, a lost statement."""
    spots = [n for n in ast.walk(tree) if getattr(n, "lineno", 0) in changed]
    for n, node in enumerate(spots):
        kinds = []
        if isinstance(node, ast.Compare) and type(node.ops[0]) in SWAP:
            kinds.append(lambda x: x.ops.__setitem__(0, SWAP[type(x.ops[0])]()))
        if isinstance(node, (ast.BinOp, ast.BoolOp)) and type(node.op) in SWAP:
            kinds.append(lambda x: setattr(x, "op", SWAP[type(x.op)]()))
        if isinstance(node, ast.Constant) and type(node.value) is int:
            kinds.append(lambda x: setattr(x, "value", x.value + 1))
        if isinstance(node, ast.Constant) and type(node.value) is bool:
            kinds.append(lambda x: setattr(x, "value", not x.value))
        if isinstance(node, ast.If):
            kinds.append(lambda x: setattr(x, "test", ast.Constant(False)))
        if isinstance(node, ast.Raise):
            kinds.append(None)
        for change in kinds:
            other = copy.deepcopy(tree)
            twin = [x for x in ast.walk(other) if getattr(x, "lineno", 0) in changed][n]
            if change:
                change(twin)
            else:
                twin.exc, twin.cause = ast.parse("RuntimeError('broken')", mode="eval").body, None
            yield ast.fix_missing_locations(other)


def wrong_answers(source, base, most, seed=7):
    out = []
    for path, text in source.items():
        if base.get(path) == text:
            continue
        old = set(base.get(path, "").split("\n"))
        changed = {n for n, line in enumerate(text.split("\n"), 1) if line.strip() and line not in old}
        out += [{**source, path: ast.unparse(tree) + "\n"} for tree in breaks(ast.parse(text), changed)]
    random.Random(seed).shuffle(out)
    return out[:most]


def suites(events, source):
    """The saved test files, each without the tests that refuse the accepted answer (the worker had judged them wrong)."""
    out = []
    for row in events:
        if row["event"] == "answer" and row["kind"] == "tests" and (text := native._suite(row["reply"])):
            name = f"tests/test_spec_{len(out)}.py"
            ok, detail = tasks.verify(source, {name: text})
            bad = set(native._failures(detail))
            keep = set(native.re.findall(r"(?m)^\s+def (test_\w+)", text)) - bad
            out.append((name, native._only(text, keep) if bad else text, row["output_tokens"], len(keep), len(bad)))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--most", type=int, default=40, help="broken copies tried for one case")
    args = parser.parse_args()
    total = {}
    for n, (task, mode, base, tests) in enumerate(native.cases(), 1):
        place = args.evidence / f"{n:02d}-{task['name']}"
        if not (place / "score.json").exists() or not json.loads((place / "score.json").read_text())["passed"]:
            continue
        source = json.loads((place / "candidate.json").read_text())
        files = suites([json.loads(x) for x in (place / "events.jsonl").read_text().splitlines()], source)
        visible = {**tests, **({"tests/test_contract.py": tasks.example(task["name"])} if mode == "example" else {})}
        row = dict(case=n, task=task["name"], wrong=0, caught=[0] * len(files), either=0, tokens=[f[2] for f in files], tests=[f[3] for f in files],
                   mistaken=[f[4] for f in files], tried=0)
        for source_ in wrong_answers(source, base, args.most):
            row["tried"] += 1
            if not tasks.check(source_, visible) or tasks.check(source_, {task["hidden"]: task["tests"]}):
                continue
            row["wrong"] += 1
            hits = [not tasks.check(source_, {name: text}) for name, text, *_ in files]
            row["caught"] = [a + b for a, b in zip(row["caught"], hits)]
            row["either"] += any(hits)
        print(json.dumps(row), flush=True)
        for key in ("wrong", "either"):
            total[key] = total.get(key, 0) + row[key]
        total["caught"] = [a + b for a, b in zip(total.get("caught", [0, 0]), row["caught"] + [0, 0])]
    print(json.dumps(total), flush=True)


if __name__ == "__main__":
    main()
