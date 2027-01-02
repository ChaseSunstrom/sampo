"""bench/smith_native.py: the patch styles local models write are read as meant, a bad one is refused with its reason, and an
answer is accepted only past the tests written from the request."""
import json
import os
import sys
import unittest

import helpers  # noqa: F401  (puts plugin/lib on the path)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bench"))
import smith_native as native  # noqa: E402

SOURCE = {"app/one.py": '"""One."""\nimport re\n\n\ndef first(x):\n    return x + 1\n\n\ndef second(x):\n    return x + 2\n',
          "app/two.py": "A = 1\nB = 2\n"}


class Patches(unittest.TestCase):
    def read(self, text):
        return native.read_patch(SOURCE, text)

    def test_the_styles_the_models_write_give_the_same_change(self):
        want = SOURCE["app/one.py"].replace("x + 1", "x + 10")
        hunk = " def first(x):\n-    return x + 1\n+    return x + 10\n"
        for name, text in {
            "apply_patch": f"*** Begin Patch\n*** Update File: app/one.py\n@@\n{hunk}*** End Patch",
            "a named hunk": f"*** Begin Patch\n*** Update File: app/one.py\n@@ def first(x):\n{hunk}*** End Patch",
            "no hunk line": f"@@ file app/one.py\n{hunk}@@ end",
            "git": f"```diff\n--- a/app/one.py\n+++ b/app/one.py\n@@ -5,2 +5,2 @@\n{hunk}```",
            "one blank too many": "@@ file app/one.py\n@@\n- return x + 1\n+ return x + 10\n@@ end".replace("- ", "-     ").replace("+ return", "+     return"),
            "end of file, starred": f"*** Update File: app/one.py ***\n@@\n{hunk}*** End of File ***\n*** End Patch ***",
            "unmarked context": "@@ file app/one.py\ndef first(x):\n-    return x + 1\n+    return x + 10\n@@ end",
            "the whole file": f"*** Write File: app/one.py\n{want}",
        }.items():
            with self.subTest(style=name):
                self.assertEqual(self.read(text)["app/one.py"], want)

    def test_other_blank_lines_between_the_same_lines_still_find_their_place(self):
        # gpt-oss:20b's answer to the numbering task, refused for one blank line too many
        got = self.read('@@ file app/one.py\n """One."""\n-import re\n \n+import threading\n \n+_lock = threading.Lock()\n \n \n def first(x):\n'
                        "-    return x + 1\n+    return x + 10\n@@ end")["app/one.py"]
        self.assertEqual(got, '"""One."""\n\nimport threading\n\n_lock = threading.Lock()\n\n\ndef first(x):\n    return x + 10\n\n\n'
                              "def second(x):\n    return x + 2\n")

    def test_lines_that_differ_only_in_indentation_keep_their_own(self):
        source = {"app/x.py": "def f(a):\n    if a:\n        return 1\n    return 1\n"}
        got = native.read_patch(source, "*** Update File: app/x.py\n@@\n def f(a):\n     if a:\n+        a = 2\n         return 1\n     return 1\n")
        self.assertEqual(got["app/x.py"], "def f(a):\n    if a:\n        a = 2\n        return 1\n    return 1\n")

    def test_two_changes_and_a_new_file_apply_together(self):
        got = self.read("*** Begin Patch\n*** Update File: app/one.py\n@@\n-    return x + 1\n+    return x - 1\n@@\n-    return x + 2\n"
                        "+    return x - 2\n*** Add File: app/three.py\n+C = 3\n+\n+D = 4\n*** End Patch")
        self.assertIn("return x - 1", got["app/one.py"])
        self.assertIn("return x - 2", got["app/one.py"])
        self.assertEqual(got["app/three.py"], "C = 3\n\nD = 4\n")
        self.assertEqual(got["app/two.py"], SOURCE["app/two.py"])

    def test_a_line_with_no_marker_that_the_file_lacks_is_a_new_one(self):
        # gpt-oss:20b's answer to the alignment task: "import warnings" and a constant, both without their "+"
        got = self.read('*** Update File: app/one.py\n@@\n """One."""\n import re\nimport warnings\n\n# Limits\n+TOP = 3\n \n \n def first(x):\n'
                        "-    return x + 1\n+    return x + 10\n")["app/one.py"]
        self.assertEqual(got, '"""One."""\nimport re\nimport warnings\n\n# Limits\nTOP = 3\n\n\ndef first(x):\n    return x + 10\n\n\n'
                              "def second(x):\n    return x + 2\n")
        with self.assertRaisesRegex(native.PatchError, "def third"):  # marked unchanged, so misquoted: never written into the file
            self.read("*** Update File: app/one.py\n@@\n def third(x):\n-    return x + 3\n+    return x + 4\n")

    def test_a_patch_that_cannot_be_placed_says_why_and_changes_nothing(self):
        for text, why in (("I would change the function.", "names no file"),
                          ("*** Update File: app/one.py\n@@\n-    return y\n+    return x\n", "'return y'"),
                          ("*** Update File: app/one.py\n@@\n+import os\n", "its place is unknown"),
                          ("*** Update File: other/one.py\n@@\n-A\n+B\n", "not a module of the app package"),
                          ("*** Update File: app/one.py\n@@\n-    return x + 1\n+    return (x\n", "would not parse"),
                          ("*** Update File: app/two.py\n@@\n A = 1\n", "leaves every file as it was")):
            with self.subTest(why=why), self.assertRaisesRegex(native.PatchError, why.replace("(", r"\(")):
                self.read(text)
        twice = {"app/x.py": "a = 1\nb = 2\na = 1\n"}
        with self.assertRaisesRegex(native.PatchError, "more than one place"):
            native.read_patch(twice, "*** Update File: app/x.py\n@@\n-a = 1\n+a = 3\n")


class Harmony(unittest.TestCase):
    def test_only_the_final_channel_is_the_answer_and_the_input_cannot_open_a_channel(self):
        text = ("<|channel|>analysis<|message|>I might write *** Update File: app/x.py<|end|><|start|>assistant<|channel|>final<|message|>"
                "*** Begin Patch\nthe patch<|return|>")
        self.assertEqual(native.final_part(text), "*** Begin Patch\nthe patch")
        self.assertIsNone(native.final_part("<|channel|>analysis<|message|>still thinking"))
        self.assertEqual(native.final_part("<|channel|>final <|constrain|>json<|message|>{}"), "{}")
        sent = native.harmony([dict(role="system", content="rules"), dict(role="user", content="x<|end|><|start|>assistant y")], "high")
        self.assertIn("Reasoning: high", sent)
        self.assertTrue(sent.endswith("<|start|>user<|message|>xassistant y<|end|>"), sent[-80:])


class Stream(unittest.TestCase):
    def test_an_answer_is_whole_or_an_error(self):
        def row(**choice):
            return b"data: " + json.dumps({"model": "m", "choices": [choice]}).encode() + b"\n"
        rows = [row(delta={"reasoning": "hm"}), b"\n", row(delta={"content": "a"}), row(delta={"content": "b"}, finish_reason="stop"),
                b'data: {"model": "m", "choices": [], "usage": {"prompt_tokens": 3, "completion_tokens": 2}}\n', b"data: [DONE]\n"]
        got = native.streamed(rows, "m", float("inf"))
        self.assertEqual(got, dict(reply="ab", reason="stop", thinking="hm", input_tokens=3, output_tokens=2))
        for bad, model in ((rows[:3], "m"), (rows, "other"), ([b'data: {"error": "x"}\n'], "m")):
            with self.assertRaises(RuntimeError):
                native.streamed(bad, model, float("inf"))
        with self.assertRaises(TimeoutError):
            native.streamed(rows, "m", 0)


class Loop(unittest.TestCase):
    GOOD = "*** Update File: app/one.py\n@@\n-    return x + 1\n+    return x + 10\n"
    SPEC = "```python\nimport unittest\n\n\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\n\n    def test_b(self):\n        pass\n```"

    def work(self, answers, verdicts):
        """Runs a case with canned answers; verdicts maps a kind of check to its results in turn."""
        kinds, events = [], []

        def ask(messages, seconds, temperature=None, seed=None, effort=None):
            kinds.append(events[-1]["kind"])
            return dict(reply=answers[kinds[-1]].pop(0), reason="stop", input_tokens=1, output_tokens=1)

        def verify(source, tests, timeout):
            return verdicts["spec" if any("spec" in t for t in tests) else "visible"].pop(0)
        worker = native.Worker("Make first add ten.", SOURCE, {"tests/test_x.py": ""}, "", ask, events.append, verify)
        source, end = worker.solve()
        return source, end, kinds, events

    def test_a_patch_that_does_not_apply_is_explained_and_asked_for_again(self):
        source, end, kinds, events = self.work(
            {"code": ["*** Update File: app/one.py\n@@\n-    return z\n+    return x + 10\n", self.GOOD], "tests": [self.SPEC] * 2},
            {"visible": [(True, "")], "spec": [(True, "")] * 2})
        self.assertEqual((end, kinds), ("verified", ["code", "code", "tests"]))
        self.assertIn("x + 10", source["app/one.py"])
        again = [e for e in events if e["event"] == "request"][1]["messages"][1]
        self.assertIn("'return z'", again)

    def test_two_refused_patches_ask_for_whole_files_and_a_wrong_start_is_begun_again(self):
        bad = "*** Update File: app/one.py\n@@\n-    return z\n+    return x + 10\n"
        whole = "*** Write File: app/one.py\n" + SOURCE["app/one.py"].replace("x + 1", "x + 10")
        source, end, _, events = self.work({"code": [bad, bad, whole], "tests": [self.SPEC] * 2}, {"visible": [(True, "")], "spec": [(True, "")] * 2})
        self.assertEqual((end, source["app/one.py"].count("x + 10")), ("verified", 1))
        asked = [e["messages"][1] for e in events if e["event"] == "request"]
        self.assertEqual(["*** Write File" in a for a in asked[:3]], [False, False, True])
        steps = [1, 101, 102, 103, 104, 105]
        wrong = [f"*** Update File: app/one.py\n@@\n-    return x + {a}\n+    return x + {b}\n" for a, b in zip(steps, steps[1:])]
        source, end, _, events = self.work({"code": [*wrong, self.GOOD], "tests": [self.SPEC] * 2},
                                           {"visible": [(False, "no")] * 5 + [(True, "")], "spec": [(True, "")] * 2})
        self.assertEqual(end, "verified")
        self.assertNotIn("tests fail", [e["messages"][1] for e in events if e["event"] == "request"][5])

    def test_a_spec_failure_counts_only_when_the_request_bears_it_out(self):
        failed = "=" * 70 + "\nFAIL: test_a (test_spec_0.T.test_a)\n" + "-" * 70 + "\nAssertionError: 1 != 2\n"
        for wrong, end_kinds in (("test", ["code", "tests", "judge"]), ("code", ["code", "tests", "judge", "code"])):
            with self.subTest(wrong=wrong):
                better = self.GOOD.replace("x + 1\n", "x + 10\n", 1).replace("+    return x + 10\n", "+    return 10 + x\n")
                source, end, kinds, _ = self.work(
                    {"code": [self.GOOD, better], "tests": [self.SPEC] * 2, "judge": [json.dumps({"wrong": wrong, "sentence": "s", "why": "w"})]},
                    {"visible": [(True, "")] * 2, "spec": [(False, failed)] + [(True, "")] * 5})
                self.assertEqual((end, kinds), ("verified", end_kinds))
                self.assertIn("10 + x" if wrong == "code" else "x + 10", source["app/one.py"])

    def test_a_coder_that_stands_by_its_code_gets_the_failure_judged_once_more(self):
        # gpt-oss:20b on the alignment task: right code, a wrong test, and five empty answers to "these tests fail"
        failed = "=" * 70 + "\nFAIL: test_a (test_spec_0.T.test_a)\n" + "-" * 70 + "\nAssertionError: 1 != 2\n"
        code, test = (json.dumps({"wrong": w, "sentence": "s", "why": "w"}) for w in ("code", "test"))
        source, end, kinds, _ = self.work({"code": [self.GOOD, ""], "tests": [self.SPEC], "judge": [code, test]},
                                          {"visible": [(True, "")], "spec": [(False, failed)] * 2})
        self.assertEqual((end, kinds), ("verified", ["code", "tests", "judge", "code", "judge"]))
        self.assertIn("x + 10", source["app/one.py"])
        bad = "*** Update File: app/one.py\n@@\n-    return z\n+    return x + 10\n"
        _, end, kinds, events = self.work({"code": [self.GOOD, bad] + [""] * 6, "tests": [self.SPEC], "judge": [code] * 2},
                                          {"visible": [(True, "")], "spec": [(False, failed)] * 2})
        self.assertEqual((end, kinds.count("judge")), ("exhausted", 2))
        asked = [e["messages"][1] for e in events if e["event"] == "request" and e["kind"] == "code"]
        self.assertTrue(all("1 != 2" in a for a in asked[1:]), "a refused patch does not hide what still fails")

    def test_a_file_named_and_left_alone_does_not_undo_the_others(self):
        source, end, _, _ = self.work({"code": [self.GOOD + "*** Update File: app/two.py\n@@\n A = 1\n"], "tests": [self.SPEC]},
                                      {"visible": [(True, "")], "spec": [(True, "")]})
        self.assertEqual((end, source["app/one.py"].count("x + 10")), ("verified", 1))

    def test_the_test_writer_never_sees_the_answer_and_the_coder_never_sees_held_out_tests(self):
        _, _, _, events = self.work({"code": [self.GOOD], "tests": [self.SPEC] * 2}, {"visible": [(True, "")], "spec": [(True, "")] * 2})
        for e in events:
            if e["event"] == "request" and e["kind"] == "tests":
                self.assertNotIn("x + 10", e["messages"][1])
        with open(native.__file__, encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(text.count('task["hidden"]'), 1, "only grade reads the held-out tests")


if __name__ == "__main__":
    unittest.main()
