"""T-10254: a trunk-red capture sits unplanned with no scope, so the runner never takes it, and the ship to origin main waits
six days on it. The capture is now filed planned: its scope is the red classes' test files and the modules their tests
link, and it carries one verify per class, so a runner takes it at once. Temp repos; the suite runs are never started."""
import json
import os

from helpers import ForemanTestCase

from sampo import core as c
from sampo import eco

CLASSES = ["test_docs.Agents", "test_map.Tree"]


class TrunkRedCapture(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        for mod in ("test_docs", "test_map"):
            os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
            with open(os.path.join(self.repo, "plugin", "tests", f"{mod}.py"), "w") as f:
                f.write("import unittest\n")
        os.makedirs(os.path.join(self.repo, "plugin", "lib", "sampo"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "lib", "sampo", "docs.py"), "w") as f:
            f.write("X = 1\n")
        with open(os.path.join(self.p.dir, "map.json"), "w") as f:  # the map links test_docs to docs.py
            json.dump({"tests": {"plugin/tests/test_docs.py": ["plugin/lib/sampo/docs.py"]}}, f)

    def capture(self, classes=CLASSES, key=None):
        key = key or "Trunk red: " + ", ".join(sorted(classes))
        # the callers' text opens with the key's line: capture_once dedupes on a line of the raw request
        return eco.trunk_red_file(self.p, f"{key}\n\nthe classes fail on trunk.", key, classes)

    def test_planned_with_scope_and_a_verify_per_class(self):
        b, new = self.capture()
        self.assertTrue(new)
        b = c.find_brief(self.p, b.id)
        self.assertEqual(b.status, "planned", "the runner takes a planned task; a captured one sits")
        scope = b.meta.get("scope") or []
        self.assertIn("plugin/tests/test_docs.py", scope)
        self.assertIn("plugin/tests/test_map.py", scope)
        self.assertIn("plugin/lib/sampo/docs.py", scope, "the sources its test links")
        verifies = [c.verify_of(a.text) for a in b.acceptance()]
        self.assertEqual(len(verifies), len(CLASSES), "one criterion, with its verify, per red class")
        self.assertTrue(any("run.py test_docs -k test_docs.Agents" in v for v in verifies), verifies)
        self.assertTrue(any("run.py test_map -k test_map.Tree" in v for v in verifies), verifies)

    def test_the_planned_capture_has_no_plan_gap_the_runner_stops_on(self):
        b, _ = self.capture()
        b = c.find_brief(self.p, b.id)
        self.assertEqual(c.plan_gaps(b, "full", self.p.root), [], "a runner start refuses a plan with gaps")

    def test_a_class_with_no_test_module_gets_the_whole_suite_as_its_verify(self):
        b, _ = self.capture(classes=["suite exit 1"], key="Trunk red: suite exit 1")
        b = c.find_brief(self.p, b.id)
        self.assertEqual(b.status, "planned")
        verifies = [c.verify_of(a.text) for a in b.acceptance()]
        self.assertEqual(verifies, ["python3 plugin/tests/run.py"], "no module to name: the suite runs, never an empty verify")

    def test_a_malformed_map_entry_still_plans_the_capture(self):
        with open(os.path.join(self.p.dir, "map.json"), "w") as f:
            json.dump({"tests": {"plugin/tests/test_docs.py": 5}}, f)  # a link list that is a number: the plan is still written
        b, new = self.capture(key="Trunk red: malformed map")
        b = c.find_brief(self.p, b.id)
        self.assertTrue(new)
        self.assertEqual(b.status, "planned")
        self.assertEqual(len(b.acceptance()), len(CLASSES))

    def test_a_repeat_of_an_open_capture_joins_it_and_is_not_planned_again(self):
        first, new = self.capture()
        again, new_again = self.capture()
        self.assertTrue(new)
        self.assertFalse(new_again, "the same class set is asked once")
        self.assertEqual(again.id, first.id)

    def test_an_open_unplanned_capture_filed_before_is_planned_when_its_key_comes_back(self):
        # a capture filed before this change: open, unplanned, same key; the repeat must plan it, not leave it unscoped
        key = "Trunk red: " + ", ".join(sorted(CLASSES))
        old, new = eco.capture_once(self.p, f"{key}\n\nold.", "FIX", eco.TRUNK_RED, key=key)
        self.assertTrue(new)
        again, new_again = self.capture()
        self.assertFalse(new_again)
        self.assertEqual(again.id, old.id)
        b = c.find_brief(self.p, old.id)
        self.assertEqual(b.status, "planned", "the old open capture is planned, not left unscoped")
        self.assertIn("plugin/tests/test_docs.py", b.meta.get("scope") or [])
        self.assertEqual(len(b.acceptance()), len(CLASSES))
