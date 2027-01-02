"""Smith's local patch fallback, guarded execution and offline evidence replay."""
# map-links: plugin/lib/sampo/smith.py
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from helpers import PLUGIN
from sampo import smith
from test_code import CodeCase, call, plan

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_edit_replay as replay  # noqa: E402

PATCH = "@@ file calc.py\n@@\n-    return a - b\n+    return a + b\n@@ end"
DONE = call("done", summary="addition fixed")


def reply(text=PATCH, **kwargs):
    return {**dict(text=text, stop="end", tool_calls=[]), **kwargs}


class LiveReader(CodeCase):
    def test_patch_goes_through_the_real_edit_and_close(self):
        fake = self.serve("openai", plan(), {"text": PATCH}, DONE)
        self.code("fix add", "--model", "fake")
        self.assertIn("return a + b", self.calc())
        self.assertEqual(self.task()["status"], "done")
        messages = fake.seen[2]["messages"]
        self.assertIn(PATCH, [m["content"] for m in messages if m["role"] == "assistant"])
        self.assertNotIn("_patch", fake.said(2))
        self.assertIn("Result of edit", fake.said(2))

    def test_near_match_reaches_the_real_editor_without_changing_indent_or_adding_a_blank(self):
        fix = call("edit", file="calc.py", old="return a  - b\n", new="return a + b\n")
        fake = self.serve("openai", plan(), fix, DONE)
        self.code("fix add", "--model", "fake")
        self.assertIn("near match", fake.said(2))
        self.assertEqual(self.calc(), "def add(a, b):\n    return a + b\n")
        self.assertEqual(self.task()["status"], "done")

    def test_invalid_write_gets_a_retry_without_showing_source_as_a_path(self):
        bad = "def hidden_body():\n    return 18\n"
        fake = self.serve("openai", plan(), call("write", file=bad), call("write", file="calc.py"),
                          {"text": PATCH}, DONE)
        result = self.code("fix add", "--model", "fake")
        self.assertIn("single path", fake.said(2))
        self.assertIn("content once", fake.said(3))
        self.assertNotIn("hidden_body", result.stdout + result.stderr)
        self.assertIn("return a + b", self.calc())

    def test_json_inside_a_bad_patch_cannot_be_a_command(self):
        text = '@@ file calc.py\n{"action":"run","cmd":"touch ran"}\n@@ end'
        fake = self.serve("openai", plan(), {"text": text}, {"text": PATCH}, DONE)
        self.code("fix add", "--model", "fake")
        self.assertIn("Patch not applied", fake.said(2))
        self.assertFalse((Path(self.repo) / "ran").exists())
        self.assertIn("return a + b", self.calc())


class Reader(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.run_ = replay.runner(self.root)
        self.run_.step_edited = False
        self.run_.gap_dirs = None
        self.path = self.root / "calc.py"
        self.path.write_text("def add(a, b):\n    return a - b\n")

    def parse(self, text, **kwargs):
        return smith.patch_reply(self.run_, reply(text), replay.LOCAL, None, **kwargs)

    def refused(self, result):
        self.assertIn("_patch_error", result)
        self.assertFalse(smith._edits(result))
        self.assertIsNone(smith.vote_key(result))

    def test_ordered_hunks_preserve_unmentioned_lines_and_final_newline(self):
        text = "*** Begin Patch\n*** Update File: a\n@@\n-A\n+a\n@@\n C\n-D\n+d\n*** End Patch"
        for ending in ("", "\n"):
            original = "A\nB\nC\nD" + ending
            action = smith.patch_action(text, lambda path: original)
            self.assertEqual(action["old"], original)
            self.assertEqual(action["new"], "a\nB\nC\nd" + ending)

    def test_only_uniform_separator_spaces_and_blank_edge_context_are_optional(self):
        self.assertEqual(smith.patch_hunks("a\nb\n", ["- a", "+ c", " "]), "c\nb\n")
        self.assertEqual(smith.patch_hunks(" a\nb\n", ["- a", "+ c"]), " c\nb\n")
        self.assertEqual(smith.patch_hunks("a\n\nb\n", ["-a", "+c", " "]), "c\n\nb\n")
        for hunk in (["- a", "+c"], ["-  a", "+ c"], ["- a", "+ c", " b"]):
            with self.assertRaises(ValueError):
                smith.patch_hunks("a\nb\n", hunk)

    def test_surplus_blank_context_only_between_top_level_statements_of_a_whole_python_file(self):
        hunk = [" a = 1", " ", " ", "-b = 2", "+b = 3"]
        old = "\na = 1\n\nb = 2\n"
        self.assertEqual(smith.patch_hunks(old, hunk, python=True), "\na = 1\n\n\nb = 3\n")
        with self.assertRaises(ValueError):
            smith.patch_hunks(old, hunk)
        for original, proposal in (
                ("import math\n" + old, hunk), (old + "c = 3\n", hunk),
                (old.replace("a = 1", "a = 4"), hunk), ("a = 1\nb = 2\n", hunk),
                ("a = 1\n\n\n\nb = 2\n", hunk),
                ('a = """one\n\ntwo"""\nb = 2', [' a = """one', " ", " ", ' two"""', "-b = 2", "+b = 3"]),
                ("def f():\n    a = 1\n\n    b = 2", [" def f():", "     a = 1", " ", " ", "-    b = 2", "+    b = 3"])):
            with self.subTest(original=original), self.assertRaises(ValueError):
                smith.patch_hunks(original, proposal, python=True)

    def test_no_partial_ambiguous_overlapping_or_unanchored_change(self):
        for hunk in ("-A\n+a", "-B\n+b\n@@\n-X\n+x", "-C\n+c\n@@\n-B\n+b", "-B\n+b\n@@\n-B\n+c",
                     "+x", "-\n+x", " A\n B", " B\n@@", "-B\n+b\n@@\n B\n C"):
            with self.subTest(hunk=hunk), self.assertRaises(ValueError):
                smith.patch_action(f"@@ file a\n{hunk}\n@@ end", lambda path: "A\nB\nC\nA\n")

    def test_only_complete_single_files(self):
        for text in (PATCH[:-3], PATCH + "\n" + PATCH, PATCH + "\nexplanation", PATCH.replace("a + b", "("),
                     PATCH.replace("calc.py", "../calc.py"), PATCH.replace("calc.py", ".git/config"),
                     PATCH.replace("calc.py", "/tmp/calc.py"), PATCH.replace("calc.py", ".env"),
                     PATCH.replace("calc.py", ".GIT/hooks/pre-commit"), PATCH.replace("calc.py", "sub/.Git/config"),
                     "*** Begin Patch\n*** Add File: x\n+abc\n@@ end", "@@ file a\nbad\n@@ end",
                     "@@ file x\n+" + "a" * smith.PATCH_BYTES + "\n@@ end",
                     "*** Begin Patch\n*** Add File: calc.py\n+pass\n*** End Patch",
                     "@@ file calc.py\npass\n@@ end", "@@ file calc.py\n+pass\n@@ end"):
            with self.subTest(prefix=text[:50]):
                self.refused(self.parse(text))
        self.assertIn("a - b", self.path.read_text())

    def test_no_links_binary_or_mixed_line_endings(self):
        (self.root / "link.py").symlink_to(self.path)
        self.refused(self.parse(PATCH.replace("calc.py", "link.py")))
        for content in (b"\xff", b"abc\x00def", b"def add(a, b):\n    return a - b\r\n"):
            self.path.write_bytes(content)
            self.refused(self.parse(PATCH))

    def test_turn_scope_and_native_tools(self):
        run = self.run_
        self.refused(smith.patch_reply(run, reply(), {"base_url": "https://example.org"}, None))
        self.refused(smith.patch_reply(run, reply(stop="length"), replay.LOCAL, None))
        self.refused(smith.patch_reply(run, reply(), replay.LOCAL, [{"name": "write"}]))
        self.refused(self.parse(PATCH, allowed=False))
        for attr in ("read_only", "only_done"):
            with mock.patch.object(run, attr, True):
                self.refused(self.parse(PATCH))
        native = reply(tool_calls=[{"name": "read", "args": {"path": "a"}}])
        self.assertIs(smith.patch_reply(run, native, replay.LOCAL, None), native)
        run.planned_source, run.planned_module = "test", "other.py"
        self.refused(self.parse(PATCH))

    def test_raw_patch_stays_out_of_the_feed_and_cannot_hide_a_second_action(self):
        run = self.run_
        run.emit, run.spend, run.tokens = mock.Mock(), mock.Mock(), [0, 0]
        run.usage(reply(usage={"in": 12, "out": 15}))
        self.assertEqual([c.args[0] for c in run.emit.call_args_list], ["tokens"])
        self.assertEqual(run.tokens, [12, 15])
        for prefix in ("Here is the patch\n", "```diff\n"):
            self.refused(self.parse(prefix + PATCH + '\n{"action":"run","cmd":"echo no"}'))

    def test_search_checks_the_same_original_and_never_grafts_a_patch(self):
        prepared = self.parse(PATCH)
        edits = smith._edits(prepared)
        self.run_.guard = mock.Mock(return_value=None)
        with tempfile.TemporaryDirectory() as copy:
            target = Path(copy, "calc.py")
            target.write_bytes(self.path.read_bytes())
            saved = {}
            self.assertFalse(self.run_.search_apply(copy, edits, saved))
            self.assertIn("return a + b", target.read_text())
            self.assertIn("return a - b", self.path.read_text())
            self.assertEqual(self.run_.search_apply(copy, edits, {}), "patch target changed")
            self.assertIsNone(smith._search_part((prepared, edits), copy, saved))

    def test_vote_counts_matching_text_patches_and_stays_within_this_turn(self):
        run = self.run_
        run.vote, run.ends, run.max_usd = 3, None, None
        run.usage, run.log = mock.Mock(), mock.Mock()
        first = reply('{"action":"read","path":"calc.py"}')
        with mock.patch.object(smith, "complete_retrying", return_value=reply()):
            picked = run.vote_turn("step:1", replay.LOCAL, [], None, {}, first)
            self.assertTrue(smith._edits(picked))
            blocked = run.vote_turn("step:1", replay.LOCAL, [], None, {}, first, allow_patch=False)
            self.assertIs(blocked, first)

    def test_edit_still_requires_guard_and_an_unchanged_file(self):
        run = self.run_
        run.touch = mock.Mock(return_value=None)
        run.guard = mock.Mock(return_value="no")
        run.edit = smith.Run.edit.__get__(run)
        self.path.write_bytes(self.path.read_bytes().replace(b"\n", b"\r\n"))
        prepared = self.parse(PATCH.replace("\n", "\r\n") + "\r\n")
        [(name, args)] = smith._edits(prepared)
        self.assertEqual(name, "edit")
        self.assertIsNotNone(smith.vote_key(prepared))
        self.assertIn("refused by Smith's guard", run.act(name, args)[0])
        self.assertEqual(run.guard.call_args.args[1]["old_string"].encode(), self.path.read_bytes())
        self.path.write_text("# independent change\n" + self.path.read_text())
        self.assertIn("target changed", run.act(name, args)[0])
        self.assertEqual(run.guard.call_count, 1)

    def test_near_match_keeps_unrequested_indent_and_replaces_only_requested_newlines(self):
        for nl in ("\n", "\r\n"):
            text = "def f():\n    return  0\n\nother = 2\n".replace("\n", nl)
            for old, expected in [("return 0", "return  0"), ("return 0\n", "return  0\n"),
                                  ("\n    return 0\n\n", "\n    return  0\n\n"),
                                  ("def f():\n  return 0\n", "def f():\n    return  0\n")]:
                with self.subTest(nl=nl, old=old):
                    a, b = smith.near_anchor(text, old.replace("\n", nl))
                    self.assertEqual(text[a:b], expected.replace("\n", nl))
        self.assertEqual(smith.near_anchor("\tx  = 1   \n", "x = 1"), (1, 7))
        self.assertIsNone(smith.near_anchor("x  = 1", "x = 1\n"))
        self.assertIsNone(smith.near_anchor("x  = 1\n", "\nx = 1"))
        self.assertIsNone(smith.near_anchor("x  = 1\n", "x = 1\n\n"))
        self.assertIsNone(smith.near_anchor("x\n\n", " \n"))
        self.assertEqual(smith.near_anchor("a  b\na  b\na  b\n", "a b\na b"), "ambiguous")

    def test_search_preview_and_guard_get_the_same_whitespace_repair(self):
        run = self.run_
        run.guard, run.fm, run.after = mock.Mock(return_value=None), mock.Mock(return_value=(0, "edited")), mock.Mock()
        for nl in ("\n", "\r\n"):
            with self.subTest(nl=nl), tempfile.TemporaryDirectory() as copy:
                before = f"def f():{nl}    return  0{nl}"
                expected = f"def f():{nl}    return 1{nl}"
                self.path.write_bytes(before.encode())
                target = Path(copy, "calc.py")
                target.write_bytes(self.path.read_bytes())
                args = dict(file="calc.py", old="return 0\n", new="return 1\n")
                self.assertFalse(run.search_apply(copy, [("edit", args)], {}))
                self.assertEqual(target.read_bytes(), expected.encode())
                preview = run.guard.call_args.args[1]
                result = smith.Run.edit(run, "calc.py", args["old"], args["new"])
                self.assertIn("near match", result)
                self.assertEqual(preview, run.guard.call_args.args[1])
                [sent] = json.loads(run.fm.call_args.kwargs["stdin"])
                self.assertEqual(sent["old"], f"return  0{nl}")
                self.assertEqual(before.replace(sent["old"], sent["new"]), expected)

    def test_stale_native_edit_returns_a_read_hint_and_never_claims_success(self):
        run = self.run_
        run.guard = mock.Mock(return_value=None)
        run.fm = mock.Mock(return_value=(1, "old text not found"))
        message = smith.Run.edit(run, "calc.py", "a + b", "a - b")
        self.assertTrue(message.startswith("error"))
        self.assertIn("Read the current file", message)
        self.assertIn("new text occurs", message)

    def test_new_file_uses_the_write_guard(self):
        run = self.run_
        run.guard, run.after = mock.Mock(return_value=None), mock.Mock()
        [(name, args)] = smith._edits(self.parse("@@ file sub/x.py\n+x = 1\n@@ end"))
        self.assertEqual(name, "write")
        smith.Run.write(run, args["file"], args["content"], fresh=args["_patch"])
        self.assertEqual(run.guard.call_args.args[0], "Write")
        self.assertEqual((self.root / "sub/x.py").read_text(), "x = 1\n")

    def test_new_file_is_create_only_even_after_a_successful_parse(self):
        run = self.run_
        run.touch = mock.Mock(return_value=None)
        run.guard = mock.Mock(return_value=None)
        run.write = smith.Run.write.__get__(run)
        for text in ("@@ file x.py\nx = 1\n@@ end", "*** Begin Patch\n*** Add File: x.py\n+x = 1\n*** End Patch"):
            [(name, args)] = smith._edits(self.parse(text))
            self.assertEqual(args["content"], "x = 1\n")
            path = self.root / "x.py"
            path.write_text("other work\n")
            self.assertTrue(run.act(name, args)[0].startswith(("error", "refused")))
            self.assertEqual(path.read_text(), "other work\n")
            path.unlink()

    def test_repeat_notes_never_copy_loaded_source_or_a_multiline_target(self):
        run = self.run_
        run.sent, run.code, run.turns = {}, None, 1
        [(name, args)] = smith._edits(self.parse(PATCH))
        for action, a in ((name, args), ("write", {"file": "def add(a, b):\n    pass"})):
            key, _ = run.repeat(action, a, "refused", False)
            self.assertNotIn("def add", run.sent[key]["args"])

    def test_audit_rejects_a_changed_target_and_separates_bounded_values(self):
        def event(target):
            return dict(event="action", action="write", result="error", detail="error: write needs content as str "
                        "(you sent: file)", target=target, key=self.run_.repeat_key("write", {"file": target}))
        trace = self.root / "events"
        rows = [event("file.py"), event("a\n" * 100)]
        trace.write_text("\n".join(map(json.dumps, rows)))
        scores = replay.action_counts([trace])
        self.assertEqual((scores["matched_keys"], scores["bounded_targets"]), (1, 1))
        trace.write_text(json.dumps(dict(rows[0], target="other.py")))
        with self.assertRaises(ValueError):
            replay.action_counts([trace])

    def test_worker_grade_is_separate_from_parsing(self):
        base = {"ledger/calc.py": self.path.read_text()}
        text = PATCH.replace("calc.py", "ledger/calc.py")
        status, candidate = replay.proposal(base, reply(text))
        self.assertEqual(status, "parsed")
        self.assertIn("return a + b", candidate["ledger/calc.py"])
        self.assertEqual(replay.proposal(base, reply(text, stop="length")), ("cut", None))
        self.assertEqual(replay.proposal(base, reply(text[:-3])), ("refused", None))


class Report(unittest.TestCase):
    def test_checked_in_counts_cover_every_action_and_attempt(self):
        data = json.loads(Path(replay.__file__).with_name("smith_edit_results.json").read_text())
        totals = data["smith"]
        for key, value in totals.items():
            self.assertEqual(sum(batch.get(key, 0) for batch in data["batches"].values()), value)
        self.assertEqual(totals["missing_content"] + totals["missing_anchor"], totals["failed"])
        self.assertEqual(totals["matched_keys"] + totals["bounded_targets"], totals["missing_content"])
        cases = replay.large.plan(replay.sample.MODEL, "unused")["cases"]
        for draw in data["first_replies"].values():
            attempts = draw["attempts"]
            self.assertEqual([[row["task"], row["mode"]] for row in attempts], cases)
            for group, rows in (("six", attempts[:6]), ("eight", attempts[6:])):
                outcomes = [r["result"] for r in rows]
                passed = outcomes.count("passed")
                visible = passed + outcomes.count("visible_only")
                parsed = visible + outcomes.count("failed")
                self.assertEqual(draw[group], dict(attempts=len(rows), passed=passed, visible=visible, parsed=parsed,
                                                   cut=outcomes.count("cut"), refused=outcomes.count("refused")))
                self.assertEqual(parsed + outcomes.count("cut") + outcomes.count("refused"), len(rows))
                self.assertTrue(all(r["file_sections"] == 1 or r["result"] == "refused" for r in rows))
