"""T-10254: a trunk-red capture sits unplanned with no scope, so the runner never takes it, and the ship to origin main waits
six days on it. The capture is now filed planned: its scope is the red classes' test files and the modules their tests
link, and it carries one verify per class, so a runner takes it at once. Temp repos; the suite runs are never started."""
import json
import os
from unittest import mock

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
    def test_interrupted_plan_and_extension_retry_without_half_a_contract(self):
        add = c.Brief.add_ac

        def interrupt_second(b, *args, **kwargs):
            if len(b.acceptance()) % 2:
                raise OSError("interrupted second criterion")
            add(b, *args, **kwargs)

        with mock.patch.object(c.Brief, "add_ac", interrupt_second):
            first, new = self.capture()
        self.assertTrue(new)
        self.assertEqual((first.status, first.acceptance(), first.steps()), ("captured", [], []))
        fixed, new = self.capture()
        self.assertFalse(new)
        self.assertEqual((fixed.id, fixed.status, fixed.meta["trunk_red"]), (first.id, "planned", CLASSES))
        self.assertEqual(len(fixed.acceptance()), 2)
        more = ["test_docs.More", "test_map.More"]
        with mock.patch.object(c.Brief, "add_ac", interrupt_second):
            interrupted, _ = self.capture(more)
        self.assertEqual(interrupted.render(), fixed.render())
        extended, new = self.capture(more)
        self.assertFalse(new)
        self.assertEqual(extended.id, first.id)
        self.assertEqual(extended.meta["trunk_red"], sorted(CLASSES + more))
        self.assertEqual(len(extended.acceptance()), 4)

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

    def test_a_closed_capture_with_the_same_key_files_a_new_one(self):  # T-9171
        first, new = self.capture()
        self.assertTrue(new)
        for status in ("done", "dropped"):  # a red that returns after its FIX closed, either way, is a new red
            closed = c.find_brief(self.p, first.id)
            closed.meta["status"] = status
            c.save_brief(self.p, closed)
            again, new_again = self.capture()
            self.assertTrue(new_again, f"a {status} FIX is not the one a returning red is asked about")
            self.assertNotEqual(again.id, first.id)
            self.assertEqual(c.find_brief(self.p, again.id).status, "planned")
            first = again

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


class CaptureSnapshot(ForemanTestCase):  # T-14108
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def once(self, key, **kw):
        return eco.capture_once(self.p, f"event for {key}", "FIX", "discovered", key=key, **kw)

    def test_a_muted_trigger_joins_the_live_brief_without_reloading_the_store(self):
        from sampo import triggers

        old, _ = self.once("original", trigger="sensor")
        with (mock.patch.object(triggers, "noisy", return_value=None),
              mock.patch.object(triggers, "row", return_value={"route": "muted"}),
              mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as loads):
            got, new = self.once("second", trigger="sensor")
        self.assertFalse(new)
        self.assertEqual(got.id, old.id)
        self.assertIn("event for second", c.find_brief(self.p, old.id).section("Log"))
        loads.assert_called_once_with(self.p, include_archive=True)

    def test_backlog_folding_uses_the_rechecked_live_briefs_without_a_second_scan(self):
        from sampo import backlog, triggers

        old, _ = self.once("original")
        lock = c.lock
        arrived = []

        def race(path, **kw):
            if path == self.p.dir:
                with mock.patch.object(c, "lock", lock):
                    arrived.append(self.once("arrived")[0].id)
            return lock(path, **kw)

        with (mock.patch.object(c, "lock", race),
              mock.patch.object(triggers, "noisy", return_value=None),
              mock.patch.object(backlog, "fold_filing", return_value=old) as fold):
            got, new = eco.capture_once(self.p, "possible overlap", "FIX", "discovered", budget=False)
        self.assertFalse(new)
        self.assertEqual(got.id, old.id)
        fold.assert_called_once()
        self.assertIn("briefs", fold.call_args.kwargs)
        self.assertCountEqual([b.id for b in fold.call_args.kwargs["briefs"]], [old.id, *arrived])

    def test_rewrite_during_the_unlocked_request_read_invalidates_a_stale_match(self):
        first, _ = self.once("legacy")
        first.meta.pop("capture_key")
        c.save_brief(self.p, first)
        section = c.Brief.section
        edited = []

        def read(b, name):
            saved = section(b, name)
            if name == "Raw request" and b.id == first.id and not edited:
                edited.append(b.id)
                first.set_section(name, "> unrelated report\n")
                c.save_brief(self.p, first)
            return saved

        with mock.patch.object(c.Brief, "section", read):
            got, new = self.once("event for legacy")
        self.assertEqual(edited, [first.id])
        self.assertTrue(new)
        self.assertNotEqual(got.id, first.id)
        self.assertIn("unrelated report", c.find_brief(self.p, first.id).section("Raw request"))

    def test_a_duplicate_moved_to_archive_between_reads_is_found_at_its_new_path(self):
        first, _ = self.once("moving")
        folder = os.path.join(self.p.dir, "archive", "older")
        os.makedirs(folder)
        moved = os.path.join(folder, os.path.basename(first.path))
        lock = c.lock

        def race(path, **kw):
            if path == self.p.dir:
                os.rename(first.path, moved)
            return lock(path, **kw)

        with mock.patch.object(c, "lock", race):
            got, new = self.once("moving")
        self.assertFalse(new)
        self.assertEqual((got.id, got.path), (first.id, moved))
        self.assertEqual(c.brief_paths(self.p), [])

    def test_duplicate_scan_reads_the_archive_and_request_bodies_before_locking(self):
        first, _ = self.once("needle")
        first.meta.pop("capture_key")  # a legacy filing requires the raw request lookup
        c.save_brief(self.p, first)
        folder = os.path.join(self.p.dir, "archive", "older")
        os.makedirs(folder, exist_ok=True)
        os.rename(first.path, os.path.join(folder, os.path.basename(first.path)))
        load, section, reads = c.load_briefs, c.Brief.section, []
        locked = False

        def loading(*args, **kw):
            reads.append(("load", locked))
            return load(*args, **kw)

        def reading(b, name):
            if name == "Raw request":
                reads.append(("raw", locked))
            return section(b, name)

        lock = c.lock
        def locking(path):
            nonlocal locked
            locked = True
            return lock(path)

        with mock.patch.object(c, "load_briefs", loading), mock.patch.object(c.Brief, "section", reading),                 mock.patch.object(c, "lock", locking):
            again, new = self.once("event for needle")
        self.assertFalse(new)
        self.assertEqual(again.id, first.id)
        self.assertIn(("load", False), reads)
        self.assertIn(("raw", False), reads)
        self.assertFalse([r for r in reads if r[1]], reads)

    def test_a_rule_lookup_handed_the_briefs_never_reads_the_store_again(self):
        old, _ = self.once("rule")
        old.preamble = old.preamble.replace(old.title, "Slow check (T-0001)")
        with mock.patch.object(c, "load_briefs", side_effect=AssertionError("read again under the lock")):
            self.assertIsNone(eco.open_rule(self.p, "Slow check (T-0002)", "discovered", briefs=[]))
            self.assertEqual(eco.open_rule(self.p, "Slow check (T-0002)", "discovered", briefs=[old]).id, old.id)

    def test_a_daily_limit_counts_an_unrelated_key_filed_while_waiting(self):
        lock = c.lock
        def locking(path, **kw):
            if path == self.p.dir:
                with mock.patch.object(c, "lock", lock):
                    self.once("first", one_per_day=True)
            return lock(path, **kw)
        with mock.patch.object(c, "lock", locking):
            _, new = self.once("second", one_per_day=True)
        self.assertFalse(new)
        self.assertEqual(len(c.load_briefs(self.p)), 1)

    def test_a_new_key_written_before_lock_acquisition_is_seen(self):
        lock = c.lock
        def locking(path, **kw):
            if path == self.p.dir:
                with mock.patch.object(c, "lock", lock):
                    self.once("needle")
            return lock(path, **kw)
        with mock.patch.object(c, "lock", locking):
            _, new = self.once("needle")
        self.assertFalse(new)
        self.assertEqual(len(c.load_briefs(self.p)), 1)

    def test_a_duplicate_closed_while_waiting_no_longer_counts_as_open(self):
        old, _ = self.once("needle")
        lock = c.lock
        def locking(path, **kw):
            if path == self.p.dir:
                old.meta["status"] = "done"
                c.save_brief(self.p, old)
            return lock(path, **kw)
        with mock.patch.object(c, "lock", locking):
            again, new = self.once("needle", open_only=True)
        self.assertTrue(new)
        self.assertNotEqual(again.id, old.id)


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

    def test_the_title_key_and_its_short_head_come_from_one_helper(self):  # T-14969
        from sampo import lanes
        many = [f"test_mod{i:02d}.Case" for i in range(9)]
        self.assertEqual(lanes.trunk_red_key(many), "Trunk red: " + ", ".join(many))
        self.assertEqual(lanes.trunk_red_key(many, 8), "Trunk red: " + c.joinmore(many, 8), "a ninth says N left out")
        long = "x" * 150
        self.assertEqual(lanes.trunk_red_key([long]), "Trunk red: " + c.fit(long, 100), "a class name is cut at 100")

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


class OneTask(_TrunkRepo):
    """T-7772: one standing trunk-red FIX. A red set the open FIX does not hold joins it (meta, criteria, scope); no task is
    filed per land for the same red set, and a user's brief quoting a red line is never folded into it."""

    def test_a_changed_set_joins_the_open_fix_and_files_none(self):
        first, new = self.capture(classes=["test_docs.Agents"])
        again, new_again = self.capture(classes=CLASSES)
        self.assertTrue(new)
        self.assertFalse(new_again, "a changed set joins the open FIX, files no second task")
        self.assertEqual(again.id, first.id)
        b = c.find_brief(self.p, first.id)
        self.assertEqual(b.meta.get("trunk_red"), sorted(CLASSES), "the sorted union is the FIX's meta")
        verifies = [c.verify_of(a.text) for a in b.acceptance()]
        self.assertEqual(len(verifies), len(CLASSES), "one criterion per class, the new one included")
        self.assertTrue(any("run.py test_map -k test_map.Tree" in v for v in verifies), verifies)
        self.assertIn("plugin/tests/test_map.py", b.meta.get("scope") or [], "the new class's test joins the scope")

    def test_a_larger_set_joins_and_a_smaller_one_is_a_repeat(self):
        first, _ = self.capture(classes=["test_docs.Agents"])
        self.capture(classes=CLASSES)
        smaller, new = self.capture(classes=["test_map.Tree"])
        self.assertFalse(new)
        self.assertEqual(smaller.id, first.id)
        self.assertEqual(c.find_brief(self.p, first.id).meta.get("trunk_red"), sorted(CLASSES))

    def test_the_same_set_again_after_a_join_is_a_repeat_and_adds_no_criteria(self):
        first, _ = self.capture(classes=["test_docs.Agents"])
        self.capture(classes=CLASSES)
        n = len(c.find_brief(self.p, first.id).acceptance())
        self.capture(classes=list(reversed(CLASSES)))
        self.assertEqual(len(c.find_brief(self.p, first.id).acceptance()), n)

    def test_a_closed_fix_then_a_new_red_files_a_new_one(self):
        first, _ = self.capture(classes=["test_docs.Agents"])
        cli_mutate_drop(self.p, first.id)
        again, new = self.capture(classes=["test_map.Tree"])
        self.assertTrue(new, "no open FIX to join: the new red is filed")
        self.assertNotEqual(again.id, first.id)

    def test_an_open_duplicate_of_the_same_red_set_folds_into_the_standing_fix(self):
        survivor, _ = self.capture()
        key = "Trunk red legacy: " + ", ".join(sorted(CLASSES))
        dup, _ = eco.capture_once(self.p, "Trunk red: " + ", ".join(sorted(CLASSES)) + "\n\nan older FIX the same red filed.",
                                  "FIX", eco.TRUNK_RED, key=key)  # filed before the standing FIX: no class list in its meta
        self.assertNotEqual(dup.id, survivor.id)
        again, new = self.capture()
        self.assertFalse(new)
        self.assertEqual(again.id, survivor.id)
        d = c.find_brief(self.p, dup.id)
        self.assertEqual(d.status, "dropped", "the repeat of the standing red set folds the duplicate into it")
        self.assertIn(survivor.id, d.section("Log"), "the fold says which FIX it went into")
        self.assertEqual(c.find_brief(self.p, survivor.id).status, "planned", "the standing FIX stays open")

    def test_a_user_brief_quoting_a_trunk_red_line_is_not_folded(self):
        key = "Trunk red: " + ", ".join(sorted(CLASSES))
        mine, _ = eco.capture_once(self.p, f"{key}\n\nmy own request quoting the line.", "FIX", "user", key=key)
        fix, new = self.capture()
        self.assertTrue(new, "the user's brief is no trunk-red FIX: the red set files its own")
        self.assertNotEqual(fix.id, mine.id)
        m = c.find_brief(self.p, mine.id)
        self.assertNotIn("trunk_red", m.meta, "the user's brief is not stamped with the class list")
        self.assertNotEqual(m.status, "dropped")


class Dedupe(_TrunkRepo):
    """T-9975: the open trunk-red FIXes already on disk (17+ piled up before the fold ran at each join) fold once into the
    oldest FIX of their red set; a second pass finds nothing."""

    def additional_failure(self, classes):
        other, _ = eco.capture_once(self.p, "Independent failing check", "FIX", eco.TRUNK_RED,
                                    key="Independent " + ", ".join(classes))
        other.meta["trunk_red"] = classes
        c.save_brief(self.p, other)
        return other

    def test_a_failed_join_cannot_drop_the_only_task_covering_the_new_class(self):
        first, _ = self.capture(classes=CLASSES[:1])
        other = self.additional_failure(CLASSES[1:])
        with mock.patch.object(eco, "_add_red_classes", side_effect=OSError("out of space")):
            self.capture(classes=CLASSES[1:])
        self.assertEqual(c.find_brief(self.p, first.id).meta["trunk_red"], CLASSES[:1])
        self.assertEqual(c.find_brief(self.p, other.id).status, "captured")

    def test_empty_classes_and_parked_owners_do_not_suppress_an_open_failure(self):
        first, _ = self.capture()
        other = self.additional_failure([])
        self.assertEqual(eco.fold_open_duplicates(self.p), [])
        other.meta["trunk_red"] = CLASSES[:1]
        c.save_brief(self.p, other)
        for status in ("blocked", "deferred"):
            cli_set_status(self.p, first.id, status)
            self.assertEqual(eco.fold_open_duplicates(self.p), [])
            self.assertEqual(c.find_brief(self.p, other.id).status, "captured")

    def test_refresh_both_tasks_before_folding_a_duplicate(self):
        from sampo import cli
        first, _ = self.capture()
        other = self.additional_failure(CLASSES[:1])
        original = cli.mutate
        def race(*args, **kwargs):
            fresh = c.find_brief(self.p, target)
            fresh.meta["trunk_red"] = changed
            c.save_brief(self.p, fresh)
            return original(*args, **kwargs)
        for target, changed in ((first.id, CLASSES[1:]), (other.id, ["test_more.New"])):
            with self.subTest(target=target):
                with mock.patch.object(cli, "mutate", side_effect=race) as mutate:
                    self.assertEqual(eco.fold_open_duplicates(self.p), [])
                    self.assertTrue(mutate.called)
                self.assertEqual(c.find_brief(self.p, other.id).status, "captured")
                c.save_brief(self.p, first)

    def test_many_unrelated_failures_need_one_candidate_read(self):
        self.capture()
        for i in range(8):
            self.additional_failure([f"test_module.Case{i}"])
        with mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as reads:
            self.assertEqual(eco.fold_open_duplicates(self.p), [])
            self.assertEqual(reads.call_count, 1)

    def test_next_refreshes_the_task_list_after_an_actual_fold(self):
        from sampo import cli
        first, _ = self.capture()
        other = self.additional_failure(CLASSES)
        observed = []
        original = c.next_for
        def read(p, briefs=None, **kwargs):
            observed.append({b.id: b.status for b in briefs})
            return original(p, briefs, **kwargs)
        with mock.patch.object(c, "next_for", read), mock.patch("sys.stdout"):
            self.assertEqual(cli.main(["--project", self.p.slug, "next"]), 0)
        self.assertEqual(observed[-1][first.id], "planned")
        self.assertEqual(observed[-1][other.id], "dropped")

    def test_existing_open_duplicates_fold_into_the_oldest_once(self):
        cls = ", ".join(sorted(CLASSES))
        old, _ = eco.capture_once(self.p, f"Trunk red: {cls}\n\nlegacy A: the same red.", "FIX", eco.TRUNK_RED,
                                  key=f"Trunk red legacy A: {cls}")
        dup, _ = eco.capture_once(self.p, f"Trunk red: {cls}\n\nlegacy B: the same red again.", "FIX", eco.TRUNK_RED,
                                  key=f"Trunk red legacy B: {cls}")
        self.assertNotEqual(old.id, dup.id, "two open duplicates on disk, as the migration finds them")
        self.assertEqual(eco.fold_open_duplicates(self.p), [dup.id], "the newer duplicate folds into the oldest")
        self.assertEqual(c.find_brief(self.p, dup.id).status, "dropped")
        self.assertNotEqual(c.find_brief(self.p, old.id).status, "dropped", "the oldest stays open")
        self.assertEqual(eco.fold_open_duplicates(self.p), [], "a second pass finds nothing: the fold is idempotent")

    def test_a_new_unrelated_red_folds_the_legacy_duplicates_inside_its_own_capture(self):  # T-9975, criterion 11
        cls = ", ".join(sorted(CLASSES))
        old, _ = eco.capture_once(self.p, f"Trunk red: {cls}\n\nlegacy A: the same red.", "FIX", eco.TRUNK_RED,
                                  key=f"Trunk red legacy A: {cls}")
        dup, _ = eco.capture_once(self.p, f"Trunk red: {cls}\n\nlegacy B: the same red again.", "FIX", eco.TRUNK_RED,
                                  key=f"Trunk red legacy B: {cls}")
        new, _ = self.capture(classes=["test_more.New"])  # no fm command in between: only the capture's own fold can run
        self.assertEqual(c.find_brief(self.p, dup.id).status, "dropped", "the newer legacy FIX folds into the oldest")
        self.assertNotEqual(c.find_brief(self.p, old.id).status, "dropped", "the oldest stays open")
        self.assertEqual(c.find_brief(self.p, new.id).meta.get("trunk_red"), ["test_more.New"], "the new red has its own FIX")

    def open_trunk_red(self):
        return [b.id for b in c.load_briefs(self.p) if b.meta.get("trigger") == eco.TRUNK_RED and b.status not in c.CLOSED]

    def test_a_normal_run_folds_the_duplicates_with_no_new_red(self):
        survivor, _ = self.capture()
        dup, _ = eco.capture_once(self.p, "Trunk red: " + ", ".join(sorted(CLASSES)) + "\n\nlegacy B: the same red again.",
                                  "FIX", eco.TRUNK_RED, key="Trunk red legacy B: " + ", ".join(sorted(CLASSES)))
        self.assertEqual(len(self.open_trunk_red()), 2, "two open duplicates on disk, no new red")
        self.fm("state")  # a normal command, not a red: the fold runs with it
        self.assertEqual(self.open_trunk_red(), [survivor.id], "one open trunk-red FIX after a normal run")
        self.assertEqual(c.find_brief(self.p, dup.id).status, "dropped")

    def test_the_oldest_by_task_number_survives_across_a_digit_boundary(self):
        # Exercise the allocator so filenames, indexes and frontmatter all carry the same IDs.
        c.write_meta(self.p, dict(c.read_meta(self.p), next_id=9975))
        survivor, _ = self.capture()
        c.write_meta(self.p, dict(c.read_meta(self.p), next_id=10254))
        dup, _ = eco.capture_once(self.p, "Trunk red: " + ", ".join(sorted(CLASSES)) + "\n\nlegacy B: the same red again.",
                                  "FIX", eco.TRUNK_RED, key="Trunk red legacy B: " + ", ".join(sorted(CLASSES)))
        self.assertEqual((survivor.id, dup.id), ("T-9975", "T-10254"))
        self.assertEqual(eco.fold_open_duplicates(self.p), ["T-10254"], "the newer duplicate folds into the older T-9975")
        self.assertEqual(c.find_brief(self.p, "T-9975").status, "planned", "the older standing FIX stays open")
        self.assertEqual(c.find_brief(self.p, "T-10254").status, "dropped")

    def test_a_deferred_duplicate_is_left_parked(self):
        survivor, _ = self.capture()
        dup, _ = eco.capture_once(self.p, "Trunk red: " + ", ".join(sorted(CLASSES)) + "\n\nlegacy B: the same red again.",
                                  "FIX", eco.TRUNK_RED, key="Trunk red legacy B: " + ", ".join(sorted(CLASSES)))
        cli_set_status(self.p, dup.id, "deferred")  # the user parked it: a fold does not drop what they put aside
        self.assertEqual(eco.fold_open_duplicates(self.p), [])
        self.assertEqual(c.find_brief(self.p, dup.id).status, "deferred")
        self.assertEqual(c.find_brief(self.p, survivor.id).status, "planned")


def cli_mutate_drop(p, tid):
    from sampo import cli
    cli.mutate(p, tid, lambda x: x.meta.update(status="dropped"), "t", {})


class GreenDrop(_TrunkRepo):
    """T-7772: a green repo-shape run on the base closes the open trunk-red FIX the shape path filed. A lane's own FIX and a
    user's brief are never dropped."""

    def shape_fix(self, classes=CLASSES):
        key = "Trunk red: " + ", ".join(sorted(classes))
        return eco.trunk_red_file(self.p, f"{key}\n\nfail on trunk.", key, classes, shape=True)

    def test_a_green_base_drops_the_open_shape_fix_and_logs_it(self):
        fix, _ = self.shape_fix()
        self.assertEqual(eco.trunk_red_green(self.p, "b" * 40), [fix.id])
        b = c.find_brief(self.p, fix.id)
        self.assertEqual(b.status, "dropped")
        self.assertIn("found no red class", b.section("Log"), "the drop says why in the brief's log")
        self.assertTrue(c.ledger_events(self.p, ("trunk_red_green",)), "the drop is logged as an event")

    def test_a_fix_a_lane_is_working_is_left_to_its_lane(self):
        fix, _ = self.shape_fix()
        cli_set_status(self.p, fix.id, "active")
        self.assertEqual(eco.trunk_red_green(self.p, "b" * 40), [])
        self.assertEqual(c.find_brief(self.p, fix.id).status, "active")

    def test_a_lanes_own_fix_without_the_shape_marker_is_not_dropped(self):
        key = "Trunk red: " + ", ".join(sorted(CLASSES))
        fix, _ = eco.trunk_red_file(self.p, f"{key}\n\nfrom a lane.", key, CLASSES)  # shape=False: a lane's verify filed it
        self.assertEqual(eco.trunk_red_green(self.p, "b" * 40), [])
        self.assertNotEqual(c.find_brief(self.p, fix.id).status, "dropped")

    def test_a_user_brief_quoting_a_trunk_red_line_is_never_dropped(self):
        key = "Trunk red: " + ", ".join(sorted(CLASSES))
        mine, _ = eco.capture_once(self.p, f"{key}\n\nmy request.", "FIX", "user", key=key)
        self.assertEqual(eco.trunk_red_green(self.p, "b" * 40), [])
        self.assertNotEqual(c.find_brief(self.p, mine.id).status, "dropped")

    def test_a_non_shape_join_clears_the_shape_marker(self):
        fix, _ = self.shape_fix(["test_docs.Agents"])
        key = "Trunk red: " + ", ".join(sorted(CLASSES))
        eco.trunk_red_file(self.p, f"{key}\n\nfrom a push.", key, CLASSES)  # shape=False joins the open shape FIX
        self.assertEqual(eco.trunk_red_green(self.p, "b" * 40), [],
                         "the FIX now holds a class the shape run never checked: it is not dropped")
        self.assertNotEqual(c.find_brief(self.p, fix.id).status, "dropped")

    def test_a_join_logs_the_sha_of_the_new_red(self):
        key = "Trunk red: " + ", ".join(sorted(CLASSES))
        fix, _ = eco.trunk_red_file(self.p, f"{key}\n\nfail on trunk at {'c' * 40}.", key, ["test_docs.Agents"])
        eco.trunk_red_file(self.p, f"{key}\n\nfail on trunk at {'d' * 40}.", key, CLASSES)
        self.assertIn("d" * 9, c.find_brief(self.p, fix.id).section("Log"), "the joining red's sha is in the FIX's log")

    def test_a_repeat_of_the_held_set_logs_the_sha_of_its_red(self):
        key = "Trunk red: " + ", ".join(sorted(CLASSES))
        fix, _ = eco.trunk_red_file(self.p, f"{key}\n\nfail on trunk at {'c' * 40}.", key, CLASSES)
        eco.trunk_red_file(self.p, f"{key}\n\nfail on trunk at {'d' * 40}.", key, CLASSES)
        self.assertIn("d" * 9, c.find_brief(self.p, fix.id).section("Log"), "every repeat's sha is in the FIX's log")

    def test_a_push_repeat_of_the_held_set_clears_the_shape_marker(self):
        fix, _ = self.shape_fix()
        key = "Trunk red: " + ", ".join(sorted(CLASSES))
        eco.trunk_red_file(self.p, f"{key}\n\nfrom a push.", key, CLASSES)  # the same set, shape=False: the push's code
        self.assertEqual(eco.trunk_red_green(self.p, "b" * 40), [],
                         "a green shape run does not forgive a red a push put on the FIX")
        self.assertNotEqual(c.find_brief(self.p, fix.id).status, "dropped")

    def test_a_push_sighting_on_the_held_set_through_lanes_clears_the_shape_marker(self):
        # T-7772 + T-8894: lanes.trunk_red_capture finds the owner by its classes and skips eco; the marker still follows
        from sampo import lanes
        fix, _ = self.shape_fix()
        lanes.trunk_red_capture(self.p, "fail on trunk.", CLASSES, "d" * 40)  # shape=False: a push's red
        self.assertNotIn("trunk_red_shape", c.find_brief(self.p, fix.id).meta)
        self.assertEqual(eco.trunk_red_green(self.p, "b" * 40), [],
                         "a green shape run does not forgive a red a push's sighting put on the FIX")

    def test_a_shape_sighting_through_lanes_keeps_the_marker(self):
        from sampo import lanes
        fix, _ = self.shape_fix()
        lanes.trunk_red_capture(self.p, "fail on trunk.", CLASSES, "d" * 40, shape=True)
        self.assertTrue(c.find_brief(self.p, fix.id).meta.get("trunk_red_shape"))

    def test_an_ordinary_red_class_is_filed_unmarked_so_a_green_shape_run_keeps_it(self):  # T-10842 review
        from sampo import train
        train._trunk_red_capture(self.p, "b" * 40, ["test_foo.Bar"])  # no repo-shape run checks this class
        fixes = [x for x in c.load_briefs(self.p) if x.meta.get("trigger") == eco.TRUNK_RED]
        self.assertEqual(len(fixes), 1, "the red class is still filed")
        self.assertFalse(fixes[0].meta.get("trunk_red_shape"), "a class no shape run checks is not marked as one")
        self.assertEqual(eco.trunk_red_green(self.p, "b" * 40), [], "a green shape run does not drop it")
        self.assertNotEqual(c.find_brief(self.p, fixes[0].id).status, "dropped")

    def test_a_green_run_on_a_stale_base_drops_nothing(self):
        fix, _ = self.shape_fix()
        self.assertEqual(eco.trunk_red_green(self.p, "b" * 40, head="c" * 40), [],
                         "a green run on a base trunk has moved past says nothing of trunk's head")
        self.assertNotEqual(c.find_brief(self.p, fix.id).status, "dropped")

    def test_a_failed_drop_does_not_stop_the_rest_and_is_raised(self):
        from unittest import mock
        from sampo import cli
        keys = ["Trunk red: test_docs.Agents", "Trunk red: test_map.Tree"]
        for key in keys:  # two open shape FIXes, filed apart
            b, _ = eco.capture_once(self.p, f"{key}\n\nfail.", "FIX", eco.TRUNK_RED, key=key)
            cli.mutate(self.p, b.id, lambda x: x.meta.update(trunk_red_shape=True), "t", {})
        real, calls = cli.mutate, []

        def flaky(p, tid, *a, **k):
            calls.append(tid)
            if len(calls) == 1:
                raise RuntimeError("lock timeout")
            return real(p, tid, *a, **k)
        with mock.patch.object(cli, "mutate", flaky), self.assertRaises(RuntimeError):
            eco.trunk_red_green(self.p, "b" * 40)
        self.assertEqual(len(calls), 2, "the drop after the failed one still runs")
        dropped = [b for b in c.load_briefs(self.p) if b.status == "dropped" and b.meta.get("trunk_red_shape")]
        self.assertEqual(len(dropped), 1, "the failed one stays open for the next green base to retry")


class NoConflictMarkers(ForemanTestCase):
    """T-10952: the merge conflict in eco.py and train.py is resolved: no git conflict marker line remains in either file."""

    def test_eco_and_train_hold_no_conflict_marker(self):
        lib = os.path.dirname(os.path.abspath(eco.__file__))
        openers, closer = ("<" * 7 + " ", ">" * 7 + " "), "=" * 7
        for name in ("eco.py", "train.py"):
            with open(os.path.join(lib, name), encoding="utf-8") as fh:
                lines = fh.read().splitlines()
            hits = [i + 1 for i, ln in enumerate(lines) if ln.startswith(openers) or ln == closer]
            self.assertEqual(hits, [], f"{name} still holds conflict markers at lines {hits}")


def cli_set_status(p, tid, status):
    from sampo import cli
    cli.mutate(p, tid, lambda x: x.meta.update(status=status), "t", {})
