"""Local-only reviewer safety and ownership. No server or project is required."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import tempfile
import threading
import types
import unittest
from unittest.mock import Mock, patch

import sampo_inbox_read as inbox
from test_sampo_reconcile import BRIEF


class Captures(unittest.TestCase):
    def test_local_followups_can_get_advice_without_joining_user_reconciliation(self):
        from sampo_reconcile import _capture
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tasks = root / "tasks"
            tasks.mkdir()
            (root / "INBOX.md").write_text("- T-1234 visible\n")
            for source in ("discovered", "followup", "steer", "unknown"):
                data = BRIEF.replace("source: user", "source: " + source)
                (tasks / "T-1234-a.md").write_text(data)
                self.assertIsNone(_capture(data, "T-1234"))
                self.assertEqual(len(list(inbox._titles(root, []))), int(source in ("discovered", "followup")))
                (tasks / "T-1234-a.md").write_text(data.replace("depends_on: []", "depends_on: [T-1]"))
                self.assertFalse(list(inbox._titles(root, [])))

    def test_visibility_freshness_and_title_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tasks = root / "tasks"
            tasks.mkdir()
            path = tasks / "T-1234-a.md"
            path.write_text(BRIEF)
            listing = root / "INBOX.md"
            listing.write_text("- T-1234 visible\n")
            key, digest, title = list(inbox._titles(root, []))[0]
            self.assertEqual((key, title, len(digest)), ("T-1234", "private heading", 64))
            self.assertEqual(list(inbox._titles(root, ["T-1235"])), [])
            listing.write_text("- T-1234 twice\n" * 2)
            self.assertFalse(list(inbox._titles(root, [])))
            listing.write_text("- T-1234 visible\n")
            path.write_text(BRIEF.replace("captured", "planned"))
            self.assertFalse(list(inbox._titles(root, [])))
            path.write_text(BRIEF)
            duplicate = tasks / "T-1234-b.md"
            duplicate.write_text(BRIEF)
            self.assertFalse(list(inbox._titles(root, [])))
            duplicate.unlink()
            path.rename(root / "external")
            path.symlink_to(root / "external")
            self.assertFalse(list(inbox._titles(root, [])))
            path.unlink()
            os.link(root / "external", path)
            self.assertFalse(list(inbox._titles(root, [])))
            path.unlink()
            os.mkfifo(path)
            self.assertFalse(list(inbox._titles(root, [])))

    def test_committed_python_files_only(self):
        raw = (b"100644 blob a\tplugin/tests/test_alpha.py\0"
               b"100755 blob b\tplugin/lib/sampo/base/thing.py\0"
               b"120000 blob c\tplugin/lib/sampo/evil.py\0"
               b"100644 blob d\tplugin/tests/other.py\0"
               b"100644 blob e\tplugin/tests/test_x.py\njunk\0"
               b"100644 blob f\tplugin/lib/sampo/../wrong.py\0")
        self.assertEqual(list(inbox._paths(raw)), ["plugin/tests/test_alpha.py", "plugin/lib/sampo/base/thing.py"])


class Readers(unittest.TestCase):
    def setUp(self):
        self.ids = ["T-1234", "T-2345"]
        self.rows = {key: dict(choices=["a.py", "b.py"], anchors=["a.py"], digest="secret",
                               question="private " + key) for key in self.ids}
        self.stamp = inbox._pin("sha", self.rows)
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.calls = stack.enter_context(patch.object(inbox, "snapshot", return_value=("sha", self.rows)))
        self.route = Mock()
        stack.enter_context(patch.dict("sys.modules", sampo_reader_route=types.SimpleNamespace(Route=self.route)))

    def test_preview_and_invalid_selections_do_not_contact_anything(self):
        self.assertIsNone(inbox.review([])["pin"])
        preview = inbox.review(self.ids)
        self.assertEqual(self.stamp, preview["pin"])
        self.assertNotIn("private", str(preview))
        for ids, pin in [([], ""), ([], self.stamp), (self.ids[:1], None), ([self.ids[0]]*2, self.stamp),
                         (["-p", "T-1"], self.stamp), (self.ids, "old")]:
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                inbox.review(ids, pin)
        self.route.assert_not_called()

    def test_two_workers_bound_to_individual_tasks_even_when_order_reverses(self):
        rendezvous = threading.Barrier(2, timeout=4)

        def ask(question, count):
            self.assertEqual(count, 2)
            rendezvous.wait()
            return dict(pick=int(question.endswith("1234")), prompt=23, output=7, seconds=0.3, text="secret")

        self.route.return_value.choose.side_effect = ask
        out = inbox.review(self.ids[::-1], self.stamp)
        self.route.assert_called_once_with(enabled=True)
        self.assertEqual([(s["task"], s["inspect"], s["anchor_match"]) for s in out["suggestions"]],
                         [("T-1234", "a.py", True), ("T-2345", None, False)])
        self.assertNotRegex(json.dumps(out), "private|secret")
        self.assertEqual(self.calls.call_count, 3)
        self.assertEqual(self.route.return_value.choose.call_count, 2)

    def test_moved_inputs_before_dispatch_and_during_review(self):
        original = "sha", self.rows
        self.calls.side_effect = [original, ("other", self.rows)]
        with self.assertRaises(ValueError):
            inbox.review(self.ids, self.stamp)
        choose = self.route.return_value.choose
        choose.assert_not_called()
        choose.return_value = dict(pick=2, prompt=12, output=7, seconds=0.1)
        self.calls.side_effect = [original, original, ("sha", {**self.rows, self.ids[0]: {}})]
        with self.assertRaises(ValueError):
            inbox.review(self.ids, self.stamp)
        self.assertEqual(choose.call_count, 2)

    def test_admission_refusal_stops_both_and_a_bad_answer_discards_the_pair(self):
        route = self.route.return_value
        route.admit.side_effect = RuntimeError()
        with self.assertRaises(RuntimeError):
            inbox.review(self.ids, self.stamp)
        route.choose.assert_not_called()
        route.admit.side_effect = None
        for index in (-1, 3, True):
            route.choose.return_value = dict(pick=index, prompt=13, output=4, seconds=1.0)
            with self.assertRaises(ValueError):
                inbox.review(self.ids, self.stamp)
        self.assertEqual(route.choose.call_count, 6)
