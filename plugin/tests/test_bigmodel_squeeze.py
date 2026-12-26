"""T-10497 (child 3 of T-3011): sampo bigmodel squeeze walks a precision plan down step by step through a runner on
held-out scenarios, one row per step in research/models/bigsqueeze.jsonl (footprint, pass rate, paired wins and losses,
sign-test p, Wilson bound), stops at the first step whose pass rate drops more than the margin under the base and
reports the last kept step and whether it fits the GPU. The runner is injected: here a fake whose rate holds, then drops."""
import json
import os
import sys

from helpers import ForemanTestCase, SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import bigmodel as bm  # noqa: E402

N = 20  # held-out scenarios
PASSES = {"q8": 16, "q6": 16, "q4": 15, "q3": 13, "q2": 8}  # the first k scenarios pass: base 0.80, q4 down 5 points, q3 down 15
STEPS = [{"name": "q8", "footprint_gb": 40}, {"name": "q6", "footprint_gb": 30}, {"name": "q4", "footprint_gb": 20},
         {"name": "q3", "footprint_gb": 15}, {"name": "q2", "footprint_gb": 10}]
FAKE = '''import json, sys
step = json.load(sys.stdin)
passes = %r
print(json.dumps([i < passes[step["name"]] for i in range(%d)]))
''' % (PASSES, N)


def fake(step):
    return [i < PASSES[step["name"]] for i in range(N)]


class Walk(SampoTestCase):
    def test_a_rate_that_holds_then_drops_stops_at_the_first_step_past_the_margin(self):
        r = bm.squeeze(STEPS, fake, margin=0.05)
        self.assertEqual([x["step"] for x in r["rows"]], ["q8", "q6", "q4", "q3"])  # q2 is never run
        self.assertEqual(r["stopped_at"], "q3")
        self.assertEqual(r["last_kept"], "q4")
        self.assertEqual(r["last_kept_footprint_gb"], 20)
        self.assertEqual([x["verdict"] for x in r["rows"]], ["base", "kept", "kept", "past-margin"])

    def test_a_drop_of_exactly_the_margin_is_kept(self):
        # q4 is 15 of 20 against 16 of 20: 0.80 - 0.75 is 0.05000000000000004 in floats, and "more than 5 points" is a strict test
        self.assertEqual(bm.squeeze(STEPS[:3], fake, margin=0.05)["rows"][2]["verdict"], "kept")

    def test_a_row_carries_the_footprint_the_rate_the_pairs_and_the_bounds(self):
        rows = bm.squeeze(STEPS, fake, margin=0.05)["rows"]
        q4 = rows[2]
        self.assertEqual((q4["footprint_gb"], q4["passed"], q4["n"]), (20, 15, N))
        self.assertAlmostEqual(q4["pass_rate"], 0.75)
        self.assertEqual((q4["wins"], q4["losses"]), (0, 1))  # the one scenario the base passed and q4 did not
        self.assertAlmostEqual(q4["p"], 1.0)  # a single loss is no evidence either way
        self.assertAlmostEqual(q4["drop"], 0.05)
        from sampo import models
        self.assertAlmostEqual(q4["wilson_lower"], models.wilson_lower(15, N), places=5)  # rows keep 6 decimals
        q3 = rows[3]
        self.assertEqual((q3["wins"], q3["losses"]), (0, 3))
        self.assertAlmostEqual(q3["p"], 0.25)  # exact two-sided sign test: 2 * (1/2)^3
        base = rows[0]
        self.assertEqual((base["wins"], base["losses"], base["p"], base["drop"]), (0, 0, 1.0, 0.0))

    def test_a_plan_that_never_drops_runs_every_step_and_keeps_the_last(self):
        r = bm.squeeze(STEPS[:2], fake, margin=0.05)
        self.assertIsNone(r["stopped_at"])
        self.assertEqual(r["last_kept"], "q6")

    def test_a_drop_at_the_first_step_keeps_the_base(self):
        r = bm.squeeze([STEPS[0], STEPS[3]], fake, margin=0.05)
        self.assertEqual((r["stopped_at"], r["last_kept"], r["last_kept_footprint_gb"]), ("q3", "q8", 40))

    def test_does_the_last_kept_step_fit_the_gpu(self):
        # q4 is 20 GB: with 2 GB reserved a 16 GB card has 14 free (no), a 24 GB card 22 (yes); RAM takes the rest on offload
        self.assertFalse(bm.squeeze(STEPS, fake, vram_gb=16, ram_gb=60)["fits_gpu"])
        self.assertTrue(bm.squeeze(STEPS, fake, vram_gb=16, ram_gb=60)["fits_box"])
        self.assertTrue(bm.squeeze(STEPS, fake, vram_gb=24, ram_gb=60)["fits_gpu"])
        self.assertIsNone(bm.squeeze(STEPS, fake)["fits_gpu"])  # no box given: not guessed

    def test_each_row_is_handed_over_as_its_step_finishes(self):
        seen = []

        def boom(step):
            if step["name"] == "q4":
                raise RuntimeError("runner died")
            return fake(step)
        with self.assertRaises(RuntimeError):
            bm.squeeze(STEPS, boom, on_row=seen.append)
        self.assertEqual([x["step"] for x in seen], ["q8", "q6"])  # what finished is already recorded

    def test_pair_named_scenarios_even_if_the_runner_reorders_them(self):
        answers = iter([{"alpha": True, "beta": False}, {"beta": False, "alpha": True}])
        r = bm.squeeze(STEPS[:2], lambda step: next(answers))
        base, variant = r["rows"]
        self.assertEqual((variant["wins"], variant["losses"]), (0, 0))
        self.assertEqual(variant["pairing"], "id")
        self.assertEqual(variant["scenario_sha256"], base["scenario_sha256"])
        self.assertEqual(len(variant["scenario_sha256"]), 64)
        self.assertNotIn("alpha", json.dumps(r))
        self.assertEqual(bm.squeeze(STEPS[:2], fake)["rows"][0]["pairing"], "position")

    def test_different_sets_and_mixed_shapes_stop_before_writing_the_variant(self):
        for changed in ({"alpha": True, "other": False}, [True, False]):
            answers = iter([{"alpha": True, "beta": False}, changed])
            rows = []
            with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, "scenario"):
                bm.squeeze(STEPS[:2], lambda step: next(answers), on_row=rows.append)
            self.assertEqual([row["step"] for row in rows], ["q8"])

    def test_a_runner_that_changes_the_scenario_count_is_refused(self):
        with self.assertRaises(ValueError) as e:
            bm.squeeze(STEPS, lambda s: fake(s) if s["name"] == "q8" else [True] * 3)
        self.assertIn("q6", str(e.exception))
        with self.assertRaises(ValueError):
            bm.squeeze(STEPS, lambda s: [])  # no scenarios

    def test_a_plan_must_walk_down_with_named_steps(self):
        for steps in ([STEPS[0]], [], [STEPS[1], STEPS[0]], [STEPS[0], dict(STEPS[0])], [STEPS[0], {"name": "x"}],
                      [STEPS[0], {"name": "x", "footprint_gb": float("nan")}], "q8"):
            with self.assertRaises(ValueError, msg=str(steps)):
                bm.squeeze(steps, fake)


class Runner(SampoTestCase):
    def runner(self, text, timeout=5):
        import shlex
        return bm.command_runner(shlex.join([sys.executable, "-c", text]), timeout)

    def test_timeout_stops_a_child_in_the_runner_group(self):
        import time
        started = os.path.join(self.tmp, "started")
        leaked = os.path.join(self.tmp, "leaked")
        child = f"import time; open({started!r}, 'w').close(); time.sleep(1.4); open({leaked!r}, 'w').close()"
        run = self.runner(f"import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',{child!r}]); time.sleep(3)", 1)
        with self.assertRaisesRegex(bm.RunnerError, "took over"):
            run(STEPS[0])
        self.assertTrue(os.path.exists(started))
        time.sleep(1.5)
        self.assertFalse(os.path.exists(leaked), "a timed-out step left its child running")

    def test_noisy_stderr_does_not_change_results_or_block_the_reader(self):
        run = self.runner("import sys; sys.stderr.write('x' * 2000000); print('[true]')")
        self.assertEqual(run(STEPS[0]), [True])

    def test_oversize_result_is_rejected_without_parsing_a_prefix(self):
        run = self.runner("print('[true]' + ' ' * 1100000)")
        with self.assertRaisesRegex(bm.RunnerError, "output limit"):
            run(STEPS[0])


class Cli(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.runner = os.path.join(self.tmp, "fake_runner.py")
        with open(self.runner, "w") as f:
            f.write(FAKE)
        self.plan = os.path.join(self.tmp, "plan.json")
        with open(self.plan, "w") as f:
            json.dump({"name": "skew-100b", "steps": STEPS}, f)
        self.rows = os.path.join(self.repo, "research", "models", "bigsqueeze.jsonl")

    def squeeze(self, *a, runner=True, check=True):
        cmd = ["--runner", f"{sys.executable} {self.runner}"] if runner else []
        return self.fm("bigmodel", "squeeze", self.plan, *cmd, "--vram", "16", "--ram", "60", *a, check=check)

    def test_a_fake_runner_that_holds_then_drops_records_a_row_per_step_and_stops(self):
        out = self.squeeze().stdout
        with open(self.rows, encoding="utf-8") as f:
            rows = [json.loads(line) for line in f]
        self.assertEqual([x["step"] for x in rows], ["q8", "q6", "q4", "q3"])
        self.assertEqual([x["verdict"] for x in rows], ["base", "kept", "kept", "past-margin"])
        self.assertTrue(all(x["plan"] == "skew-100b" for x in rows))
        self.assertIn("stopped at q3", out)
        self.assertIn("last kept q4", out)
        self.assertIn("20", out)
        self.assertIn("does not fit the GPU", out)

    def test_repeated_ids_are_refused_by_the_command_reader(self):
        with open(self.runner, "w") as f:
            f.write("""print('{"a":true,"a":false}')""")
        r = self.squeeze(check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("duplicate scenario", r.stderr)
        self.assertFalse(os.path.exists(self.rows))

    def test_out_accepts_a_filename_in_the_current_directory(self):
        self.squeeze("--out", "scores.jsonl")
        with open(os.path.join(self.repo, "scores.jsonl")) as f:
            self.assertEqual([json.loads(row)["step"] for row in f], ["q8", "q6", "q4", "q3"])

    def test_the_plan_cannot_become_its_own_output(self):
        r = self.squeeze("--out", self.plan, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("distinct from the plan", r.stderr)
        with open(self.plan) as f:
            self.assertEqual(json.load(f)["steps"], STEPS)

    def test_bad_output_directory_is_rejected_before_starting_a_runner(self):
        ran = os.path.join(self.repo, "ran")
        with open(self.runner, "w") as f:
            f.write(f"open({ran!r}, 'w').close(); print('[true]')")
        r = self.squeeze("--out", os.path.join(self.plan, "scores.jsonl"), check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)
        self.assertFalse(os.path.exists(ran))

    def test_a_second_run_appends_rows(self):
        self.squeeze()
        self.squeeze()
        with open(self.rows, encoding="utf-8") as f:
            self.assertEqual(len(f.readlines()), 8)

    def test_json_reports_the_result_and_the_fit(self):
        d = json.loads(self.squeeze("--json").stdout)
        self.assertEqual((d["stopped_at"], d["last_kept"]), ("q3", "q4"))
        self.assertFalse(d["fits_gpu"])
        self.assertTrue(d["fits_box"])

    def test_a_wider_margin_walks_further(self):
        d = json.loads(self.squeeze("--margin", "20", "--json").stdout)  # q3 is 15 points down: kept at 20; q2 is 40 down
        self.assertEqual((d["stopped_at"], d["last_kept"]), ("q2", "q3"))

    def test_no_runner_is_refused_the_planner_loads_nothing(self):
        r = self.squeeze(runner=False, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr + r.stdout)
        self.assertIn("--runner", r.stderr + r.stdout)
        self.assertFalse(os.path.exists(self.rows))

    def test_a_runner_that_fails_names_the_step_and_keeps_the_rows_so_far(self):
        bad = os.path.join(self.tmp, "bad_runner.py")
        with open(bad, "w") as f:
            f.write('import json, sys\nstep = json.load(sys.stdin)\nsys.exit(3 if step["name"] == "q4" else print(json.dumps([True] * 20)))\n')
        r = self.fm("bigmodel", "squeeze", self.plan, "--runner", f"{sys.executable} {bad}", "--vram", "16", "--ram", "60",
                    check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr + r.stdout)
        self.assertIn("q4", r.stderr + r.stdout)
        with open(self.rows, encoding="utf-8") as f:
            self.assertEqual([json.loads(x)["step"] for x in f], ["q8", "q6"])

    def test_a_bad_plan_or_margin_is_refused_by_name(self):
        bad = os.path.join(self.tmp, "bad.json")
        with open(bad, "w") as f:
            f.write("{not json")
        for extra, word in (((), "plan"), (("--margin", "-1"), "--margin"), (("--margin", "nan"), "--margin"),
                            (("--margin", "101"), "--margin")):
            args = [bad] if word == "plan" else [self.plan, *extra]
            r = self.fm("bigmodel", "squeeze", *args, "--runner", f"{sys.executable} {self.runner}", check=False)
            self.assertNotEqual(r.returncode, 0, extra)
            self.assertNotIn("Traceback", r.stderr + r.stdout, extra)
            self.assertIn(word, r.stderr + r.stdout, extra)
