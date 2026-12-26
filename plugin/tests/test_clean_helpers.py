"""One definition each (T-0295): the test-file pattern is c.TESTISH everywhere; every tool-less child — fm ideas, fm
research ask, fm oracle, fm second — runs through fmideas' runners, with FOREMAN_NO_BACKGROUND=1."""
import json
import os

from helpers import ForemanTestCase, read_text

STUB = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
sys.stdin.read()
with open(os.environ["STUB_LOG"], "a") as f:
    f.write(json.dumps({"no_background": os.environ.get("FOREMAN_NO_BACKGROUND"), "args": args[:4]}) + "\n")
if any("Split the question" in a for a in args):
    print(json.dumps({"result": "- Is the sky blue?", "total_cost_usd": 0.01}))
    sys.exit(0)
text = ("- **Paint it** — because — category: look\n"
        "## Examples\n- GIVEN a WHEN b THEN c\n## Ambiguities\n- none\n"
        "## Objections\n- LOW: fine\nVerdict: proceed\n"
        '- CLAIM: the sky is blue | SOURCE: https://a.dev/1 | QUOTE: "blue" | TIER: primary | DATE: 2026-01-01\n')
print(json.dumps({"result": text, "total_cost_usd": 0.01}))
'''


class Pattern(ForemanTestCase):
    def test_one_test_file_pattern(self):
        from sampo import bench
        from sampo import core as c
        from sampo import map as smap
        self.assertIs(bench.TEST_FILE, c.TESTISH)
        self.assertIs(smap._TEST, c.TESTISH)
        for path in ("web/__tests__/calc.js", "spec/calc_spec.rb", "tests/test_calc.py", "test_util.js"):
            self.assertTrue(c.TESTISH.search(path), path)

    @staticmethod
    def readers():
        """Every place that says by its path whether a file is a test, in the order of the marks in LANGUAGES."""
        from sampo import core as c
        from sampo import doctrace, find, lanes, mint
        return {"TESTISH": c.TESTISH.search, "step": c._TEST_PATH.search, "mint": mint.TEST_PATH.search,
                "find": find.TEST.search, "doctrace": doctrace._TEST.search, "lanes": lanes._is_test, "depth": c._is_test}

    # One mark per reader above: t reads the path as a test, - does not. Only the Rust rows of RUST changed (T-15131).
    LANGUAGES = {
        "src/lib.rs": "-------", "src/contests.rs": "-------", "src/tests_util.rs": "-------", "src/mytests/a.rs": "-------",
        "src/contests/mod.rs": "-------", "src/bin/tests.rs": "-------", "src/tests/util.rs": "tttttt-", "tests/it.rs": "tttttt-",
        "src/x_test.rs": "tttttt-", "src/test_x.rs": "tttttt-", "a/tests.rs.md": "-------",
        "a/x.py": "-------", "a/tests.py": "-------", "a/test_x.py": "tttttt-", "a/x_test.py": "tttttt-", "tests/x.py": "tttttt-",
        "tests/test_x.py": "ttttttt", "a/conftest.py": "---t---", "a/tests.ts": "-------", "a/x.test.ts": "tttttt-",
        "a/x.spec.ts": "t-tttt-", "__tests__/x.js": "ttttt--", "a/x_test.go": "tttttt-", "a/tests.go": "-------",
        "spec/x_spec.rb": "ttttt-t", "a/x_spec.rb": "---tt--", "src/test/java/XTest.java": "tttttt-", "src/XTest.java": "-------",
        "a/tests.c": "-------", "a/tests.json": "-------"}
    RUST = {"tests.rs": "tttttt-", "src/tests.rs": "tttttt-", "crates/a/src/tests.rs": "tttttt-", "crates/a/src/x/lock/tests.rs": "tttttt-"}

    def marks(self, paths):
        return {path: "".join("t" if reads(path) else "-" for reads in self.readers().values()) for path in paths}

    def test_every_language_reads_as_before(self):
        self.assertEqual(self.marks(self.LANGUAGES), self.LANGUAGES)

    def test_a_rust_modules_own_tests_file_is_a_test_for_every_reader(self):
        # T-15131. "depth" (core._is_test) stays narrow on purpose: it lightens a review, and only inside a tests folder.
        self.assertEqual(self.marks(self.RUST), self.RUST)


class Children(ForemanTestCase):
    def test_every_child_runs_through_one_runner_without_background_work(self):
        from sampo import ideas
        self.assertTrue(callable(ideas.run_child) and callable(ideas.run_children))
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "claude"), "w") as f:
            f.write(STUB)
        os.chmod(os.path.join(bindir, "claude"), 0o755)
        log = os.path.join(self.tmp, "log")
        env = {"PATH": bindir + os.pathsep + os.environ["PATH"], "STUB_LOG": log, "FOREMAN_NO_BACKGROUND": ""}
        self.fm("init")
        pack = os.path.join(self.tmp, "pack.md")
        with open(pack, "w") as f:
            f.write("A small project.\n")
        self.fm("ideas", "--pack", pack, "--lens", "delight", env=env)
        self.fm("research", "ask", "Is the sky blue?", "--no-verify", env=env)
        tid = json.loads(self.fm("task", "new", "Paint the sky", "--type", "FEATURE", "--tier", "M", "--ac", "x :: true",
                                 "--step", "work in notes.md", "--interpretation", "Reading 1: a. Reading 2: b.", "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a", "--json").stdout)["id"]
        self.fm("oracle", tid, env=env)
        self.fm("second", "plan", tid, env=env)
        calls = [json.loads(x) for x in read_text(log).splitlines()]
        self.assertGreaterEqual(len(calls), 5)  # a lens, a planner, a researcher, the oracle, the plan review
        self.assertEqual({x["no_background"] for x in calls}, {"1"})


FAILING = r'''#!/usr/bin/env python3
import json, os, sys, time
sys.stdin.read()
with open(os.environ["STUB_LOG"], "a") as f:
    f.write(json.dumps({"no_background": os.environ.get("FOREMAN_NO_BACKGROUND")}) + "\n")
mode = os.environ["STUB_MODE"]
if mode == "fail":
    sys.stderr.write("x" * 400 + "\nREAL ERROR: not logged in\n")
    sys.exit(1)
if mode == "sleep":
    time.sleep(5)
print(json.dumps({"result": "I'd rather not revise it.", "total_cost_usd": 0.01}))
'''


class Failures(ForemanTestCase):
    """T-0295 review: the runners' failure paths — the end of stderr (where claude puts the error) on one line, no
    doubled prefixes, the ledger rows, and fm evolve's mutation child."""

    def test_early_exit_is_one_failure_and_does_not_lose_other_children(self):
        import sys
        from sampo import ideas
        big = "λ" * 1048576
        fail = [sys.executable, "-c", "import sys; sys.exit('early exit')"]
        ok = [sys.executable, "-c", """import sys,json; print(json.dumps({"result":str(len(sys.stdin.read()))}))"""]
        first, second = ideas.run_children([(fail, big, "early"), (ok, big, "next")], 5, "ideas")
        self.assertIsNone(first[0])
        self.assertIn("early exit", first[1])
        self.assertEqual(second, (str(len(big)), None))

    def test_child_that_never_reads_cannot_block_the_prompt_write(self):
        import sys
        from sampo import ideas
        slow = [sys.executable, "-c", "import time; time.sleep(3)"]
        from sampo import budget
        result = ideas.run_children([(slow, "a" * 2097152, "slow")], 1, "ideas", project="p", task="T-1", role="reviewer")
        row, = [e for e in budget.ledger(1) if e["feature"] == "ideas"]
        self.assertEqual((row["project"], row["task"], row["role"], row["usd"]), ("p", "T-1", "reviewer", None))
        self.assertEqual(result, [(None, "timed out after 1s")])

    def stub(self, mode):
        from unittest import mock
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir, exist_ok=True)
        with open(os.path.join(bindir, "claude"), "w") as f:
            f.write(FAILING)
        os.chmod(os.path.join(bindir, "claude"), 0o755)
        self.log = os.path.join(self.tmp, "log")
        patch = mock.patch.dict(os.environ, {"PATH": bindir + os.pathsep + os.environ["PATH"], "STUB_LOG": self.log,
                                             "STUB_MODE": mode, "FOREMAN_NO_BACKGROUND": ""})
        patch.start()
        self.addCleanup(patch.stop)

    def rows(self, feature):
        from sampo import budget
        return [e for e in budget.ledger() if e.get("feature") == feature]

    def test_errors_keep_the_end_of_stderr_on_one_line(self):
        from sampo import ideas
        self.stub("fail")
        with self.assertRaises(ValueError) as e:
            ideas.run_child("oracle", "sys", "prompt", "sonnet", 30, project="x", detail="T-0001")
        self.assertIn("REAL ERROR: not logged in", str(e.exception))
        self.assertNotIn("\n", str(e.exception))
        [(text, err)] = ideas.run_children([(ideas.child_cmd("sonnet", "s"), "p", "delight")], 30, "ideas")
        self.assertIsNone(text)
        self.assertIn("REAL ERROR: not logged in", err)
        self.assertNotIn("\n", err)
        self.assertEqual([(r["project"], r["detail"]) for r in self.rows("oracle")], [("x", "T-0001")])
        self.assertEqual([r["detail"] for r in self.rows("ideas")], ["delight"])

    def test_a_timeout_is_recorded_like_before(self):
        from sampo import ideas
        self.stub("sleep")
        out = ideas.run_children([(ideas.child_cmd("sonnet", "s"), "p", ""), (ideas.child_cmd("sonnet", "s"), "p",
                                    "delight")], 1, "research")
        self.assertEqual([e for _, e in out], ["timed out after 1s"] * 2)
        self.assertEqual([r["detail"] for r in self.rows("research")],
                         ["timed out: cost unknown", "delight (timed out: cost unknown)"])
        with self.assertRaises(ValueError) as e:
            ideas.run_child("oracle", "sys", "prompt", "sonnet", 1)
        self.assertEqual(str(e.exception).count("oracle"), 1)

    def test_the_oracle_error_isnt_prefixed_twice(self):
        self.stub("fail")
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Paint the sky", "--type", "FEATURE", "--tier", "S", "--ac", "x :: true",
                                 "--step", "x", "--json").stdout)["id"]
        r = self.fm("oracle", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("the oracle: ", r.stderr + r.stdout)
        self.assertIn("REAL ERROR", r.stderr + r.stdout)

    def test_evolves_mutation_child(self):
        from sampo import budget
        from sampo import core as c
        from sampo import evolve
        self.fm("init")
        p = c.find_project(self.repo)
        self.stub("fail")
        with self.assertRaises(ValueError) as e:
            evolve.mutate(p, "plugin/rules/foreman.md", "# rules\n", [], "sonnet", timeout=30)
        self.assertIn("REAL ERROR", str(e.exception))
        self.stub("plain")
        budget.RUN["usd"] = 0.0  # another command: the failed child told no cost, so it used up this one's cap
        with self.assertRaises(ValueError) as e:
            evolve.mutate(p, "plugin/rules/foreman.md", "# rules\n", [], "sonnet", timeout=30)
        self.assertIn("no revised file came back", str(e.exception))
        self.assertEqual({json.loads(x)["no_background"] for x in read_text(self.log).splitlines()}, {"1"})
        self.assertEqual([r["detail"] for r in self.rows("evolve")], ["plugin/rules/foreman.md"] * 2)
