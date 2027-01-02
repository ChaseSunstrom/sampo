"""T-15429: sampo exam review. A model's findings count when their test fails on the change and passes with the real fix."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

import helpers  # noqa: F401 - puts plugin/lib on the path
from sampo import reviewexam, sealed

HEAD = "import os, sys, unittest\nsys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\nimport half\n\n\n"
PROOF = HEAD + "class T(unittest.TestCase):\n    def test_{0}(self):\n        self.assertEqual(half.half({1}), {2})\n"


def git(folder, *args):
    return subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@t", *args], capture_output=True, text=True, check=True).stdout.strip()


@unittest.skipUnless(shutil.which("bwrap") and sys.platform == "linux", "needs bwrap")
class Review(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.place = Path(folder.name)
        if "[exit 0]" not in sealed.jail(self.place, "true"):
            self.skipTest("no sandbox can start here")
        self.pool = self.place / "pool"
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.pool)], check=True)
        self.commit("start", {"tests/keep.txt": "", "other.py": "x = 1\n"})
        self.commit("Halve a number (T-7)", {"half.py": "def half(n):\n    return n / 2\n", "tests/test_half.py": PROOF.format("four", 4, 2)})
        self.fix = self.commit("Fix review findings, round 1 (T-7)", {
            "half.py": "def half(n):\n    return n / 2 if n else None\n\n\ndef third(n):\n    return n / 3\n",
            "tests/test_half.py": PROOF.format("four", 4, 2) + "\n    def test_nothing(self):\n        self.assertIsNone(half.half(0))\n"
                                  "\n    def test_third(self):\n        self.assertEqual(half.third(3), 1)\n"})
        self.p = types.SimpleNamespace(root=str(self.place / "elsewhere"), dir=str(self.place))

    def commit(self, message, files):
        for path, text in files.items():
            (self.pool / path).parent.mkdir(exist_ok=True)
            (self.pool / path).write_text(text)
        git(self.pool, "add", "-A")
        git(self.pool, "commit", "-q", "-m", message)
        return git(self.pool, "rev-parse", "HEAD")

    def key(self):
        got = reviewexam.request(self.p, self.pool, self.fix, "Fix review findings, round 1 (T-7)", self.place / "room")
        self.assertIsInstance(got, dict, got)
        git(self.pool, "update-ref", "refs/review/1", got["base"])
        return got

    def test_a_request_is_the_change_before_its_fix_and_counts_no_test_that_asks_for_a_new_name(self):
        key = self.key()
        self.assertEqual((key["checks"], key["files"], key["folder"]), (["tests/test_half.py::test_half.T.test_nothing"], ["half.py"], "tests"))
        self.assertEqual(key["goal"], "Halve a number (T-7)")
        shown = git(self.pool, "show", "--format=%s", key["base"])
        self.assertIn("return n / 2", shown)
        self.assertNotIn("Fix review", shown + git(self.pool, "log", "--format=%s", key["base"]))
        self.assertNotIn("None", shown)

    def test_the_grader_tells_a_proof_from_noise(self):
        key = self.key()
        self.assertTrue(reviewexam.check(key, self.pool, self.place)["right"])
        got = reviewexam.grade(key, self.pool, self.place, {
            "tests/test_review_1.py": PROOF.format("zero", 0, None), "tests/test_review_2.py": PROOF.format("fine", 6, 3),
            "tests/test_review_3.py": PROOF.format("odd", 3, 1)})
        self.assertEqual([x.split(" ")[0] for x in got["marks"].values()], ["proved", "no", "unproved"])
        self.assertEqual((got["found"], got["proved"], got["tests"]), (True, 1, 3))
        self.assertFalse(reviewexam.grade(key, self.pool, self.place, {})["found"])

    def test_a_review_reads_the_models_own_files_only_and_asks_it_to_look_twice(self):
        key, asked = self.key(), []
        tree = sealed.Folder(reviewexam.lead.opened(self.place, key, self.pool))
        turns = iter([dict(name="write", path="tests/test_review_1.py", content=PROOF.format("zero", 0, None)), None,
                      dict(name="bash", command="ln -s /etc/hostname tests/test_review_2.py; echo x > tests/test_half.py"), None])

        def ask(messages, seconds, **kw):
            asked.append([m["content"] for m in messages])
            call = next(turns)
            said = dict(reply="" if call else "DONE\nzero", thinking="", input_tokens=1, output_tokens=1)
            return dict(said, calls=[dict(name=call.pop("name"), arguments=json.dumps(call))]) if call else said
        self.assertEqual(reviewexam.review(key, tree, ask, lambda row: None), "done")
        self.assertIn("half.py", asked[0][1])
        self.assertIn("Halve a number", asked[0][1])
        self.assertEqual(sum(reviewexam.AGAIN in x for x in asked[-1]), 1)
        self.assertEqual(list(reviewexam.written(key, tree)), ["tests/test_review_1.py"])
        self.assertTrue(reviewexam.grade(key, self.pool, self.place, reviewexam.written(key, tree))["found"])

    def test_a_second_run_of_gen_makes_nothing_twice(self):
        place = self.place / "review"
        place.mkdir()
        first = reviewexam.make(self.p, place, self.pool, 3, 0, lambda row: None)
        self.assertEqual([x["request"] for x in first], ["request-1"])
        self.assertEqual(reviewexam.make(self.p, place, self.pool, 3, 0, lambda row: None), [])
        self.assertFalse(os.path.exists(place / "room"))

    def test_the_verb_makes_checks_and_names_a_missing_request(self):
        from sampo import cli

        def verb(*words):
            return reviewexam.cmd(self.p, cli._build_parser("exam").parse_args(["exam", "review", *words, "--json"]))
        (self.place / "exam/lead").mkdir(parents=True)
        shutil.copytree(self.pool, self.place / "exam/lead/pool")
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(cli.UsageError, "gen makes them"):
                verb("check")
            verb("gen", "--n", "1")
            self.assertEqual(verb("check", "request-1"), 0)
            with self.assertRaisesRegex(cli.UsageError, "needs --model"):
                verb("run")


if __name__ == "__main__":
    unittest.main()
