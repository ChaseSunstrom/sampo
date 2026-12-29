"""Additional queue tasks. Keep the holdout tests and reference edits outside the coding worker."""
import smith_tasks as tasks

# All remaining solvable queue tasks. The contradictory casekeys task requires an impossibility judge.
NAMES = ("grouping", "numbering", "filenames", "names", "prices", "ini", "taxround", "lexer")
REVISED = ("grouping", "filenames", "prices", "taxround")


def edited(base, patch):
    result = dict(base)
    for path, value in patch.items():
        if isinstance(value, str):
            result[path] = value
        else:
            for old, new in value:
                if result[path].count(old) != 1:
                    raise ValueError(f"stale fixture {path}")
                result[path] = result[path].replace(old, new)
    return result


def fixtures(task):
    name = task["name"]
    base, regression = dict(tasks.BASE), dict(tasks.TESTS)
    if name not in NAMES:
        raise ValueError("unknown holdout")
    if name == "numbering":
        base["ledger/numbering.py"] = tasks.queue_suite.NUMBERING
        regression["tests/test_numbering.py"] = tasks.queue_suite.NUMBERING_TEST
    if name in REVISED:
        revision = tasks.queue_suite._H[name]["files"]
        patch = {k: v for k, v in revision.items() if k.startswith("tests/")}
        if name == "taxround":
            # The sequential fixture assumes the grouping task has already landed.
            # Here each task starts independently, so keep the ungrouped invoice layout.
            path = "tests/test_invoice.py"
            patch[path] = patch[path][:-1] + [("3079.43", "3079.42"), ("19286.93", "19286.92")]
        regression = edited(regression, patch)
    return base, regression


def calibrate(task):
    base, regression = fixtures(task)
    held = {task["hidden"]: task["tests"]}
    reference = edited(base, task["files"])
    if tasks.check(base, held) or not tasks.check(reference, held) or not tasks.check(reference, regression):
        raise RuntimeError("bad holdout control for " + task["name"])
    return base, regression
