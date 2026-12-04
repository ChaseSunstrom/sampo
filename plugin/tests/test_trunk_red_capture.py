"""T-10254: a trunk-red capture sits unplanned with no scope, so the runner never takes it, and the ship to origin main waits
six days on it. The capture is now filed planned: its scope is the red classes' test files and the modules their tests
link, and it carries one verify per class, so a runner takes it at once. Temp repos; the suite runs are never started."""
import json
import os

from helpers import ForemanTestCase

from sampo import core as c
from sampo import eco

CLASSES = ["test_docs.Agents", "test_map.Tree"]


class _TrunkRepo(ForemanTestCase):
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


class TrunkRedCapture(_TrunkRepo):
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


class KeyHash(ForemanTestCase):
    """T-7746: capture_once's key dedup matched only a whole line of the raw request; the train keys on the sorted class set
    but writes the classes in call order (and cut), so the key was no line of its text and every land filed a new task."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def once(self, text, key="Trunk red: a.A, b.B", **kw):
        return eco.capture_once(self.p, text, "FIX", eco.TRUNK_RED, key=key, **kw)

    def test_a_repeat_whose_text_lacks_the_key_line_joins_the_first(self):
        first, new = self.once("Trunk red: b.B, a.A\n\nunsorted, so the key is no line of this.")
        again, new_again = self.once("Trunk red: b.B, a.A (and more)\n\nunsorted again.")
        self.assertTrue(new)
        self.assertFalse(new_again, "one red set is one task, whatever order its text lists the classes in")
        self.assertEqual(again.id, first.id)
        self.assertEqual(len([b for b in c.load_briefs(self.p) if b.meta.get("trigger") == eco.TRUNK_RED]), 1)

    def test_the_key_hash_is_stored_for_a_source_that_has_no_trial(self):
        for source in ("user", "discovered"):
            b, _ = eco.capture_once(self.p, f"text for {source}", "FIX", source, key=f"key of {source}")
            self.assertTrue(c.find_brief(self.p, b.id).meta.get("capture_key"), source)

    def test_a_different_key_does_not_join(self):
        first, _ = self.once("Trunk red: b.B, a.A\n\nx")
        other, new = self.once("Trunk red: c.C\n\ny", key="Trunk red: c.C")
        self.assertTrue(new)
        self.assertNotEqual(other.id, first.id)

    def test_a_brief_filed_before_the_hash_still_matches_on_its_key_line(self):
        first, _ = self.once("Trunk red: a.A, b.B\n\nold.")
        from sampo import cli  # the old brief is made by dropping the stored hash
        cli.mutate(self.p, first.id, lambda x: x.meta.pop("capture_key", None), "t", {})
        self.assertNotIn("capture_key", c.find_brief(self.p, first.id).meta)
        again, new = self.once("Trunk red: a.A, b.B\n\nagain.")
        self.assertFalse(new)
        self.assertEqual(again.id, first.id)

    def test_open_only_skips_a_closed_brief_found_by_hash(self):
        first, _ = self.once("Trunk red: b.B, a.A\n\nx")
        from sampo import cli
        cli.mutate(self.p, first.id, lambda x: x.meta.update(status="dropped"), "t", {})
        again, new = self.once("Trunk red: b.B, a.A\n\ny", open_only=True)
        self.assertTrue(new, "a key that comes back after its task closed files a new one")
        self.assertNotEqual(again.id, first.id)


class OwnerMeta(_TrunkRepo):
    """T-7746: lanes._pm_trunk_red and train._fix_open find a task by meta trunk_red (the sorted classes)."""

    def test_trunk_red_meta_is_the_sorted_set_for_a_new_capture(self):
        unsorted = ["test_map.Tree", "test_docs.Agents"]
        b, new = self.capture(classes=unsorted)
        self.assertTrue(new)
        self.assertEqual(c.find_brief(self.p, b.id).meta.get("trunk_red"), sorted(unsorted))

    def test_a_joined_capture_gets_the_meta_and_the_owner_check_finds_it(self):
        from sampo import train
        key = "Trunk red: " + ", ".join(sorted(CLASSES))
        old, _ = eco.capture_once(self.p, f"{key}\n\nold.", "FIX", eco.TRUNK_RED, key=key)  # filed before: no meta
        self.assertIsNone(c.find_brief(self.p, old.id).meta.get("trunk_red"))
        again, new = self.capture(classes=list(reversed(CLASSES)))
        self.assertFalse(new)
        self.assertEqual(c.find_brief(self.p, again.id).meta.get("trunk_red"), sorted(CLASSES))
        self.assertEqual(train._fix_open(self.p, " ".join(CLASSES)), old.id)

    def test_the_unsorted_repeat_files_one_task(self):
        unsorted = ["test_map.Tree", "test_docs.Agents"]
        key = "Trunk red: " + ", ".join(sorted(unsorted))
        text = "Trunk red: " + ", ".join(unsorted) + "\n\nfail."  # call order: the key is no line of it
        first, _ = eco.trunk_red_file(self.p, text, key, unsorted)
        again, new = eco.trunk_red_file(self.p, text, key, unsorted)
        self.assertFalse(new)
        self.assertEqual(again.id, first.id)
