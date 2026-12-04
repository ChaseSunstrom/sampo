"""T-6501: research/coder-feature-map.md maps Coder-style orchestration and organization features to Sampo.

One table row per feature. A row names a status (built, partial, gap or unverified); a built or partial row cites a
backticked path that exists in the repo; a gap row cites a task id that has a task file in the project's state tasks
folder. `problems()` is the whole check, so the tests below can feed it a broken map and see it refuse."""
import glob
import os
import re
import unittest

from helpers import PLUGIN, LIB  # noqa: F401  (puts plugin/lib on sys.path)

REPO = os.path.dirname(PLUGIN)
DOC = os.path.join(REPO, "research", "coder-feature-map.md")
STATUSES = ("built", "partial", "gap", "unverified")
AREAS = ("workspaces", "templates", "tasks for ai agents", "prebuilds", "agent boundaries and egress",
         "organizations", "rbac", "quotas", "audit logs", "multi-machine claims", "remote runners",
         "spend budgets", "devcontainers", "mcp")
PATH_RE = re.compile(r"`([A-Za-z0-9_./-]+/[A-Za-z0-9_.-]+)`")
TASK_RE = re.compile(r"\bT-(\d+)\b")


def rows(text):
    """{area (lower case): (status, evidence cell, task cell)} for each table row with five cells."""
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.lstrip().startswith("|") or len(cells) != 5 or set(cells[0]) <= set("-: ") or cells[2].lower() == "status":
            continue  # a non-table line, the separator and the header
        out[cells[0].lower()] = (cells[2].lower(), cells[3], cells[4])
    return out


def problems(text, repo, task_ids):
    """Every way the map breaks its rules, as sentences; empty when it holds. task_ids: the ids with a task file."""
    found, bad = rows(text), []
    for area in AREAS:
        if area not in found:
            bad.append(f"no row for {area}")
    for area, (status, evidence, task) in found.items():
        if status not in STATUSES:
            bad.append(f"{area}: status {status!r} is none of {STATUSES}")
        if status in ("built", "partial"):
            paths = PATH_RE.findall(evidence)
            if not paths:
                bad.append(f"{area}: a {status} row cites no path")
            bad.extend(f"{area}: path {p} does not exist" for p in paths if not os.path.exists(os.path.join(repo, p)))
        if status == "gap":
            ids = TASK_RE.findall(task)
            if not ids:
                bad.append(f"{area}: a gap row names no task id")
            bad.extend(f"{area}: T-{i} has no task file" for i in ids if i not in task_ids)
        elif status == "partial":
            bad.extend(f"{area}: T-{i} has no task file" for i in TASK_RE.findall(task) if i not in task_ids)
    return bad


def state_task_ids():
    """The ids that have a task file in the project's state tasks folder, or None when this machine has none."""
    import sampo.core as core
    ids = set()
    for path in glob.glob(os.path.join(core.state_dir(), "projects", "*", "tasks", "T-*.md")):
        m = re.match(r"T-(\d+)-", os.path.basename(path))
        if m:
            ids.add(m.group(1))
    return ids or None


GOOD = "\n".join(
    ["| Area | Coder | Status | Sampo evidence | Task |", "|---|---|---|---|---|"]
    + [f"| {a} | x | built | `plugin/lib/sampo/lanes.py` | - |" for a in AREAS])


class CoderFeatureMap(unittest.TestCase):
    def test_the_map_holds_its_rules(self):
        self.assertTrue(os.path.isfile(DOC), "research/coder-feature-map.md is missing")
        with open(DOC, encoding="utf-8") as f:
            text = f.read()
        ids = state_task_ids()
        if ids is None:
            self.skipTest("no state tasks folder on this machine: gap task ids cannot be checked")
        self.assertEqual(problems(text, REPO, ids), [])

    def test_a_good_map_passes(self):
        self.assertEqual(problems(GOOD, REPO, set()), [])

    def test_a_missing_area_is_found(self):
        text = "\n".join(l for l in GOOD.splitlines() if not l.startswith("| rbac "))
        self.assertEqual(problems(text, REPO, set()), ["no row for rbac"])

    def test_a_bad_status_is_found(self):
        text = GOOD.replace("| mcp | x | built", "| mcp | x | done")
        self.assertIn("mcp: status 'done' is none of " + str(STATUSES), problems(text, REPO, set()))

    def test_a_built_row_needs_a_path_that_exists(self):
        text = GOOD.replace("| quotas | x | built | `plugin/lib/sampo/lanes.py`", "| quotas | x | built | `plugin/lib/sampo/nope.py`")
        self.assertEqual(problems(text, REPO, set()), ["quotas: path plugin/lib/sampo/nope.py does not exist"])
        text = GOOD.replace("| quotas | x | built | `plugin/lib/sampo/lanes.py`", "| quotas | x | partial | none")
        self.assertEqual(problems(text, REPO, set()), ["quotas: a partial row cites no path"])

    def test_a_gap_row_needs_a_task_that_exists(self):
        text = GOOD.replace("| rbac | x | built | `plugin/lib/sampo/lanes.py` | - |", "| rbac | x | gap | none | - |")
        self.assertEqual(problems(text, REPO, {"1"}), ["rbac: a gap row names no task id"])
        text = GOOD.replace("| rbac | x | built | `plugin/lib/sampo/lanes.py` | - |", "| rbac | x | gap | none | T-77 |")
        self.assertEqual(problems(text, REPO, {"1"}), ["rbac: T-77 has no task file"])
        self.assertEqual(problems(text, REPO, {"77"}), [])


if __name__ == "__main__":
    unittest.main()
