"""T-3804: a failure's hint needs the error's own distinctive words. A JSON decode error from an ad-hoc `python3 -`
heredoc names no file and no value; its message ("expecting value: line 1 column 1 (char 0)") is every JSON error's,
so a fix learned on another file's JSON error, or the same shape in another task, is not its cause."""
import json

from helpers import ForemanTestCase

from sampo import recall

JSON_STDIN = ('Traceback (most recent call last):\n  File "<stdin>", line 3, in <module>\n'
              '  File "/usr/lib/python3.12/json/decoder.py", line 355, in raw_decode\n'
              'json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)')
JSON_FILE = ('Traceback (most recent call last):\n  File "/home/u/proj/plugin/tests/test_guard.py", line 3, in <module>\n'
             'json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)')
CMD_STDIN = "python3 - <<'EOF'\nimport json\njson.loads(open('transcript.jsonl').readline())\nEOF"


class GenericShape(ForemanTestCase):
    """The pure rules: what counts as a generic shape, and which file an error names."""

    def test_generic_shape_is_a_json_error_with_no_file_and_not_a_named_failure(self):
        sig = recall.failure_signature(JSON_STDIN)
        self.assertEqual(sig, "json.decoder.jsondecodeerror: expecting value: line 0 column 0 (char 0)")
        self.assertTrue(recall.generic_shape(sig))
        self.assertFalse(recall.generic_shape(recall.failure_signature("Exit code 127\n/bin/sh: line 1: pytest: "
                                                                     "command not found")))
        self.assertFalse(recall.generic_shape("cargo: command not found"))

    def test_failing_file_is_the_file_the_error_names_and_never_stdin(self):
        self.assertEqual(recall.failing_file(JSON_STDIN), "")
        self.assertEqual(recall.failing_file(JSON_FILE), "test_guard.py")

    def test_failing_file_reads_only_the_capped_end_of_a_long_text(self):  # T-8157: a long run of word characters is cut
        long_run = "x" * 200000  # the unbounded regex was quadratic here; the end is read, and no file is named
        self.assertEqual(recall.failing_file(long_run), "")
        self.assertEqual(recall.failing_file("a/" * 100000 + 'File "/home/u/proj/app.py", line 3'), "app.py")
        self.assertEqual(recall.failing_file('File "/home/u/proj/app.py", line 3\n' + "y" * 5000), "")


class GenericShapeFixes(ForemanTestCase):
    """A known fix for a generic shape is offered only where the failing file is the one it was learned on."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def run_fail(self, cmd, err, session="sess-1"):
        return self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": cmd}, "error": err,
                                                "session_id": session})

    def ok(self, cmd, session="sess-1"):
        return self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd},
                                         "tool_response": {"stdout": "3 passed", "stderr": ""}, "session_id": session})

    def context(self, out):
        lines = [x for x in out.stdout.splitlines() if x.strip().startswith("{")]
        return " ".join(json.loads(x).get("hookSpecificOutput", {}).get("additionalContext", "") for x in lines)

    def test_generic_shape_a_fix_learned_on_one_file_is_not_offered_for_a_heredoc_of_the_same_shape(self):
        self.run_fail("jsontool plugin/tests/test_guard.py", JSON_FILE)
        self.ok("python3 jsontool plugin/tests/test_guard.py")
        self.assertEqual([f["file"] for f in self.fm_json("fix", "list")], ["test_guard.py"])
        self.assertNotIn("known fix", self.context(self.run_fail(CMD_STDIN, JSON_STDIN, session="sess-2")))

    def test_generic_shape_the_same_file_still_gets_the_fix(self):
        self.run_fail("jsontool plugin/tests/test_guard.py", JSON_FILE)
        self.ok("python3 jsontool plugin/tests/test_guard.py")
        note = self.context(self.run_fail("jsontool plugin/tests/test_guard.py", JSON_FILE, session="sess-3"))
        self.assertIn("python3 jsontool plugin/tests/test_guard.py", note)
