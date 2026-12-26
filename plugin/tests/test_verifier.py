"""T-2977: the close-holds verifier. A logistic head on text-free features of a close (counts and parsed test totals,
never Claude's words), trained on the lake's outcome labels with whole projects held out; shadow at `sampo task finish`
(a close_score event, no outcome changed) and live only when models.live names it."""
import json
import math
import os
import random
import subprocess
import unittest

from helpers import SampoTestCase, recorded_run

from sampo import core as c
from sampo import verifier as v
from test_lake import Lake


def row(proj, tests, red_green, holds):
    f = dict.fromkeys(v.FEATURES, 0)
    f.update(tests_passed=tests, red_green=red_green, criteria=2)
    return {"prov": {"project": proj}, "label": "held" if holds else "reverted", "features": f}


def planted():
    """Three projects; a close that holds ran many tests and a red-then-green proof, the rest is the same."""
    rows = []
    for proj in ("a", "b", "c"):
        for i in range(30):
            rows.append(row(proj, 20 + i % 5, 1, True))
        for i in range(10):
            rows.append(row(proj, i % 3, 0, False))
    return rows


class LabelSource(SampoTestCase):
    def test_label_source_leaves_out_bench_exam_fixture(self):
        # T-12427 and lake.kind_of. Preserve rows that predate the explicit kind field.
        rows = planted()
        real = row("d", 20, 1, True)
        real["prov"]["kind"] = "real"
        rows.append(real)
        trusted = v.labelled(rows)
        self.assertEqual(len(trusted), 121)
        self.assertEqual(trusted[-1], ("d", real["features"], 1))
        baseline, scores = v.train(rows), v.evaluate(rows)
        for kind in ("bench", "exam", "fixture", "unrecognized"):
            for held in (True, False):
                extra = row("d" if held else "other", 0 if held else 1000, int(not held), held)
                extra["prov"]["kind"] = kind
                rows.append(extra)
        self.assertEqual(v.labelled(rows), trusted)
        self.assertIsNotNone(v.train(rows))
        self.assertEqual(v.train(rows), baseline)
        self.assertEqual(v.evaluate(rows), scores)

    def test_no_head_or_holdout_can_be_built_from_synthetic_outcomes(self):
        rows = planted()
        for r in rows:
            r["prov"]["kind"] = "exam"
        self.assertEqual(v.labelled(rows), [])
        self.assertIsNone(v.train(rows))
        self.assertEqual(v.evaluate(rows), v.evaluate([]))

    def test_a_malformed_source_cannot_stand_in_for_legacy_real_work(self):
        one = row("a", 1, 1, True)
        for prov in ("real", ["real"], {"kind": None}, {"kind": []}):
            with self.subTest(prov=prov):
                self.assertEqual(v.labelled([dict(one, prov=prov)]), [])
        self.assertEqual(v.labelled([{k: one[k] for k in ("label", "features")}]), [(None, one["features"], 1)])

    def test_kind_of_is_defined_and_judges_the_path(self):
        from sampo import lake
        self.assertEqual(lake.kind_of("/home/u/proj/.fm-scratch"), "fixture")
        self.assertEqual(lake.kind_of("/home/u/.cache/claude-ops/bench/t"), "bench")
        self.assertEqual(lake.kind_of("/home/u/proj"), "real")


class Features(SampoTestCase):
    def test_features_are_numbers_from_a_fixture_brief(self):
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "t", "--type", "FIX", "--tier", "S", "--ac", "it works :: true",
                                 "--step", "fix", "--json").stdout)["id"]
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.add_evidence("pytest", "✗ exit 1 · 1 failed, 2 passed", step=1, ran=True)
        b.add_evidence("pytest", "exit 0 · Ran 5 tests in 0.1s / OK", step=1, ran=True)
        b.add_audit("self", "looked", "fine")
        f = v.features(b)
        self.assertEqual(sorted(f), sorted(v.FEATURES))
        self.assertTrue(all(isinstance(x, (int, float)) for x in f.values()))
        self.assertEqual((f["criteria"], f["steps"], f["evidence"], f["red_green"], f["audits"]), (1, 1, 1, 1, 1))
        self.assertEqual((f["tests_run"], f["tests_passed"]), (5, 5))  # the newest run of the one command
        self.assertEqual((f["tier_s"], f["type_fix"]), (1, 1))
        self.assertNotIn("looked", json.dumps(f))
        # a typed line (the agent's word) moves nothing, nor does a command that merely says "Ran 500 tests"
        b.add_evidence("echo Ran 500 tests", "Ran 500 tests / OK", step=1)
        b.add_evidence("echo 400 passed", "exit 0 · 400 passed", step=1)
        self.assertEqual(v.features(b), f)
        # a refused close's retry appends the same run and audit again: the same features
        b.add_evidence("pytest", "exit 0 · Ran 5 tests in 0.1s / OK", step=1, ran=True)
        b.add_audit("self", "looked", "fine")
        self.assertEqual({k: x for k, x in v.features(b).items() if k != "minutes"}, {k: x for k, x in f.items() if k != "minutes"})


class Head(SampoTestCase):
    def test_a_head_learns_a_planted_signal_and_scores_a_held_out_project(self):
        res = v.evaluate(planted())
        self.assertEqual(sorted(res["projects"]), ["a", "b", "c"])
        for name, m in res["projects"].items():
            self.assertGreater(m["auc"], 0.95, name)
            self.assertGreater(m["caught_at_10pct_false_alarms"], 0.8, name)
        self.assertGreater(res["pooled"]["auc"], 0.95)
        self.assertEqual(v.evaluate(planted()), res)  # deterministic
        self.assertIsNotNone(res["threshold"])  # from the pooled held-out scores

    def test_the_band_is_fit_on_half_the_held_out_scores_and_checked_on_the_other_half(self):  # T-14193
        res = v.evaluate(planted())
        n = res["pooled"]["n"]
        self.assertEqual(res["band_check"]["n"], n // 2, "the odd-indexed half is the check, never the fit")
        self.assertGreater(res["band_check"]["pass"]["n"] + res["band_check"]["fail"]["n"], 0, "a planted signal decides some")
        self.assertEqual(v.evaluate([])["band_check"]["n"], 0)
        # T-11565: only a side that held its precision on the half it was not fit on is written with the head
        self.assertEqual([v.held_band(res)[k] for k in ("lo", "hi")], res["band"])
        for name, side in (("pass", "hi"), ("fail", "lo")):
            for got in ({"n": 9, "precision": 0.6}, {"n": 0, "precision": None}):
                kept = v.held_band(dict(res, band_check=dict(res["band_check"], **{name: got})))
                self.assertIsNone(kept[side], (name, got))
                self.assertIsNotNone(kept["lo" if side == "hi" else "hi"])

    def test_no_signal_is_not_adopted_and_one_class_is_said(self):
        rows = [row("a", 5, 0, i % 2 == 0) for i in range(20)] + [row("b", 5, 0, i % 2 == 0) for i in range(20)]
        self.assertLess(v.evaluate(rows)["pooled"]["auc"], 0.6)
        self.assertIsNone(v.evaluate([row("a", 1, 0, True)] * 5)["pooled"]["auc"])

    def test_the_ask_names_the_missing_features_from_a_fixed_template(self):
        model = v.train(planted())
        weak = dict.fromkeys(v.FEATURES, 0)
        weak["criteria"] = 2
        strong = row("a", 22, 1, True)["features"]
        self.assertLess(v.score(model, weak), v.score(model, strong))
        ask = v.ask("T-0001", v.score(model, weak), model, weak)
        self.assertIn("tests_passed", ask)
        self.assertIn("red_green", ask)
        self.assertEqual(ask, v.ask("T-0001", v.score(model, weak), model, weak))


class Lake2(Lake):
    def test_lake_rows_carry_a_text_free_features_dict_and_exam_trains_the_head(self):
        _, rows = self.export()
        real = [r for r in rows if not r.get("canary")]
        for r in real:
            self.assertEqual(sorted(r["features"]), sorted(v.FEATURES))
            self.assertTrue(all(isinstance(x, (int, float)) for x in r["features"].values()))
        p = c.find_project(self.repo)
        r = self.fm("exam", "models", "--verifier", "--json")
        out = json.loads(r.stdout)
        self.assertIn("pooled", out)
        with open(os.path.join(p.dir, "research", "models", "bench.jsonl")) as f:
            bench = [json.loads(x) for x in f]
        self.assertTrue([b for b in bench if b.get("use") == "verifier"])
        self.assertTrue(os.path.exists(os.path.join(p.dir, "research", "models", "verifier.json")) or out["pooled"]["auc"] is None)
        if os.path.exists(os.path.join(p.dir, v.WEIGHTS)):  # T-8992: the abstain band is written with the head
            with open(os.path.join(p.dir, v.WEIGHTS), encoding="utf-8") as f:
                self.assertEqual(sorted(json.load(f)["band"]), ["check", "hi", "lo", "precision"])
        self.assertIn(f"band checked on {out['band_check']['n']} other held-out closes: pass ",
                      self.fm("exam", "models", "--verifier").stdout)  # T-14193


class Shadow(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        os.makedirs(os.path.join(self.p.dir, "research", "models"), exist_ok=True)
        model = v.train(planted())
        with open(os.path.join(self.p.dir, "research", "models", "verifier.json"), "w") as f:
            json.dump(dict(model, threshold=0.9), f)

    def close(self, **kw):
        tid = json.loads(self.fm("task", "new", "work", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "do it", "--focus", "--json").stdout)["id"]
        return tid, self.fm("task", "finish", tid, "--audit", "looked", "--run", "true", "--docs", "none", check=False)

    def events(self):
        return [e for e in c.ledger_events(self.p, ("close_score",))]

    def test_read_only_verdict_withholds_malformed_weights_and_overflow(self):
        b = c.Brief.new("T-0001", "Example", "FEATURE", "S")
        n = len(v.FEATURES)
        valid = dict(mu=[0] * n, sd=[1] * n, w=[0] * n, b=0, band=dict(lo=0.25, hi=0.5))
        for changes in (dict(w=[]), dict(b=float("nan")), dict(mu=[1e300] * n, w=[-1e300] * n),
                        dict(band=dict(lo=0.8, hi=0.4)), dict(band=dict(hi=float("-inf"))), dict(band=dict(lo=True))):
            with self.subTest(fields=list(changes)):
                with open(os.path.join(self.p.dir, v.WEIGHTS), "w", encoding="utf-8") as f:
                    json.dump(dict(valid, **changes), f)
                self.assertIsNone(v.verdict_for(self.p, b))
        self.assertEqual(self.events(), [])

    def test_no_weights_logs_a_null_score_and_a_missing_class_removes_stale_weights(self):
        wp = os.path.join(self.p.dir, v.WEIGHTS)
        os.remove(wp)
        tid, r = self.close()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        events = self.events()
        self.assertEqual([e["task"] for e in events], [tid])
        self.assertIsNone(events[0]["data"]["score"])
        self.assertEqual(events[0]["data"]["friction"], 0)
        self.assertFalse(events[0]["data"]["live"])
        self.assertNotIn("close score", r.stdout + r.stderr)
        self.assertNotIn("second lens", r.stdout + r.stderr)
        with open(wp, "w") as f:
            f.write("{}")
        self.fm("exam", "models", "--verifier")  # this machine's lake here has no closes with both outcomes
        self.assertFalse(os.path.exists(wp))
        with open(os.path.join(self.p.dir, v.BENCH)) as f:
            self.assertTrue(all(json.loads(x).get("run") for x in f))

    def test_shadow_logs_a_score_and_changes_no_outcome(self):
        tid, r = self.close()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ev = self.events()
        self.assertEqual(len(ev), 1)
        self.assertEqual((ev[0]["task"], ev[0]["data"]["live"]), (tid, False))
        self.assertIsInstance(ev[0]["data"]["score"], float)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")

    def decide_live(self, **trained):
        recorded_run(self.p, "s30-001")
        with open(os.path.join(self.p.dir, "decisions.md"), "w") as f:
            f.write("| Date | Decision | Why | Revisit |\n|---|---|---|---|\n"
                    "| 2026-11-04 | model-live: verifier: exam s30-001 beat today's false-done rate | why |  |\n")
        with open(os.path.join(self.p.dir, v.WEIGHTS), "w") as f:
            json.dump(dict(v.train(planted()), threshold=0.9, trained=trained), f)

    def test_a_weak_pooled_auc_keeps_it_shadow_even_with_a_live_decision_row(self):  # T-3073
        for t in ({"auc": 0.55, "projects": 5}, {"auc": 0.9, "projects": 2}, {}):
            self.decide_live(**t)
            tid, r = self.close()
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertNotIn("close score", r.stdout + r.stderr)
            self.assertFalse(self.events()[-1]["data"]["live"])

    def test_an_empty_verdict_id_is_refused_and_trains_nothing(self):  # T-8992 review: "" is an id, not no verdict
        self.decide_live(auc=0.7, projects=3)
        with open(os.path.join(self.p.dir, v.WEIGHTS), encoding="utf-8") as f:
            before = f.read()
        r = self.fm("exam", "models", "--verifier", "--verdict", "", check=False)
        self.assertNotEqual(r.returncode, 0)
        with open(os.path.join(self.p.dir, v.WEIGHTS), encoding="utf-8") as f:
            self.assertEqual(f.read(), before)  # the models arm did not run and rewrite the head

    def test_verdict_needs_the_verifier_flag(self):  # T-8992 review: --verdict alone must not run the models arm
        tid, _ = self.close()
        r = self.fm("exam", "models", "--verdict", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--verdict needs --verifier", r.stdout + r.stderr)

    def test_verdict_reads_one_close_from_the_band_and_changes_nothing(self):  # T-8992
        tid, r = self.close()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        before = len(self.events())
        got = json.loads(self.fm("exam", "models", "--verifier", "--verdict", tid, "--json").stdout)
        self.assertEqual((got["id"], got["verdict"], got["band"]), (tid, "abstain", [None, None]))  # no band in the file
        for band, want in (({"lo": None, "hi": 0.0, "precision": 0.9}, "pass"), ({"lo": 2.0, "hi": 3.0, "precision": 0.9}, "fail")):
            with open(os.path.join(self.p.dir, v.WEIGHTS), encoding="utf-8") as f:
                model = json.load(f)
            model["band"] = band
            with open(os.path.join(self.p.dir, v.WEIGHTS), "w", encoding="utf-8") as f:
                json.dump(model, f)
            got = json.loads(self.fm("exam", "models", "--verifier", "--verdict", tid, "--json").stdout)
            self.assertEqual(got["verdict"], want)
        self.assertEqual(len(self.events()), before)  # read only: no close_score event, no outcome change
        self.assertEqual(c.find_brief(self.p, tid).status, "done")

    def test_live_advises_the_missing_evidence_and_never_blocks_the_close(self):  # models advise, proof decides
        self.decide_live(auc=0.7, projects=3)
        tid, r = self.close()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("close score", r.stdout + r.stderr)
        self.assertIn("tests_passed", r.stdout + r.stderr)
        self.assertIn("pooled held-out AUC 0.7, advice only", r.stdout + r.stderr)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")
        self.assertTrue(self.events()[-1]["data"]["live"])


def _differential():
    from sampo import differential
    return differential


DIFF_OLD = "def f(x):\n    return x * 2\n\ndef g(x):\n    return x + 1\n"
DIFF_NEW = "def f(x):\n    return x * 2 if x >= 0 else 0\n\ndef g(x):\n    return x + 1\n"
DIFF_LOOP = "def f(x):\n    while x < 0:\n        pass\n    return x * 2\n\ndef g(x):\n    return x + 1\n"


class Differential(unittest.TestCase):
    def test_differential_names_a_negative_input_where_behaviour_changed(self):
        d = _differential()
        r = d.diff(DIFF_OLD, DIFF_NEW, "f", budget_s=20)
        self.assertTrue(r["differs"])
        ints = [x["args"][0] for x in r["differs"] if isinstance(x["args"][0], int)]
        self.assertTrue(ints and all(a < 0 for a in ints), r["differs"])  # the int inputs that differ are the negatives
        self.assertTrue(all(x["old"] != x["new"] for x in r["differs"]))
        self.assertEqual(r, d.diff(DIFF_OLD, DIFF_NEW, "f", budget_s=20))  # seeded: the same run twice

    def test_differential_names_no_input_when_behaviour_is_equal(self):
        d = _differential()
        r = d.diff(DIFF_OLD, DIFF_OLD, "f", budget_s=20)
        self.assertEqual(r["differs"], [])
        self.assertGreater(r["checked"], 0)

    def test_differential_cuts_a_runaway_input_at_the_time_bound(self):
        import time
        d = _differential()
        t0 = time.monotonic()
        r = d.diff(DIFF_OLD, DIFF_LOOP, "f", budget_s=2)
        self.assertLess(time.monotonic() - t0, 30)  # bounded, not a hang
        self.assertTrue(r["timeouts"])
        self.assertTrue(all(isinstance(x["args"][0], int) and x["args"][0] < 0 for x in r["timeouts"]), r["timeouts"])
        self.assertIn("timeout", [x["new"] for x in r["differs"]])

    def test_differential_changed_functions_lists_only_the_edited_defs(self):
        d = _differential()
        self.assertEqual(d.changed_functions(DIFF_OLD, DIFF_NEW), ["f"])
        self.assertEqual(d.changed_functions(DIFF_OLD, DIFF_OLD), [])
        self.assertIsNone(d.changed_functions(DIFF_OLD, "def f(:\n"))  # unparsed: no answer, not an empty change

    def test_differential_a_default_that_is_not_a_literal_does_not_raise(self):
        d = _differential()
        src = "def f(x={[1]: 2}):\n    return x\n"
        self.assertEqual(d.diff(src, src, "f", budget_s=20)["differs"], [])

    def test_differential_a_change_no_criterion_names_is_a_review_finding(self):
        d = _differential()
        r = d.diff(DIFF_OLD, DIFF_NEW, "f", budget_s=20)
        finding = d.finding(r, "f", criteria=["the report lists inputs"])
        self.assertIsInstance(finding, str)
        self.assertIn("f", finding)
        self.assertIn("no criterion names it", finding)
        # a criterion that names f does not silence the change: it is said in the line for the reader to judge
        named = d.finding(r, "f", criteria=["f doubles x for x >= 0 (f)"])
        self.assertIsInstance(named, str)
        self.assertIn("a criterion names it", named)
        same = d.diff(DIFF_OLD, DIFF_OLD, "f", budget_s=20)
        self.assertIsNone(d.finding(same, "f", criteria=[], changed=False))  # an unchanged function that matched
        self.assertIn("no criterion names it", d.finding(same, "f", criteria=[]))  # a changed one always gets its line

    def test_differential_a_side_that_does_not_load_is_not_a_match(self):  # T-8992 review: both sides fail the same way
        d = _differential()
        src = "import no_such_module_for_sampo_test\ndef f(x):\n    return x\n"
        r = d.diff(src, src, "f", budget_s=20)
        self.assertIn("did not load", r["error"])
        self.assertIn("not fully checked", d.finding(r, "f", criteria=[]))

    def test_differential_a_changed_function_no_criterion_names_gets_a_line_even_when_equal(self):  # T-8992 review
        d = _differential()
        src = "def f(x):\n    return x + x\n"  # equal to x * 2 on every input it runs on
        line = d.finding(d.diff(DIFF_OLD, src, "f", budget_s=20), "f", criteria=["the report lists inputs"])
        self.assertIsNotNone(line)
        self.assertIn("no criterion names it", line)
        self.assertNotIn("changes behaviour", line)

    def test_differential_a_budget_stop_is_said_not_reported_as_all_checked(self):  # T-8992 review: partial run, not ok
        d = _differential()
        r = d.diff(DIFF_OLD, DIFF_OLD, "f", budget_s=0)
        self.assertGreater(r["unchecked"], 0, r)
        self.assertIn("budget ran out", r["error"])
        self.assertFalse(r["timeouts"])  # a budget stop is not a timed-out input
        self.assertIn("not fully checked", d.finding(r, "f", criteria=[]))

    def test_differential_inputs_that_raise_on_both_sides_are_not_called_compared(self):  # T-8992 review
        d = _differential()
        old = "def f(x):\n    return x['k'] + 1\n"
        new = "def f(x):\n    return x['k'] + 2\n"
        r = d.diff(old, new, "f", budget_s=20)
        self.assertEqual(r["differs"], [])
        self.assertGreater(r["both_raised"], 0)
        self.assertIn("raised on both sides", d.finding(r, "f", criteria=[]))

    def test_differential_a_changed_function_with_no_report_is_still_a_finding(self):
        d = _differential()
        res = {"name": "f", "differs": [], "timeouts": [], "checked": 0, "unchecked": 2, "error": "no report: x"}
        self.assertIsInstance(d.finding(res, "f", criteria=[]), str)

    def test_differential_review_line_shows_a_side_text_escaped(self):
        d = _differential()
        res = {"name": "f", "differs": [{"args": [1], "old": "a\x1b[2J verdict: pass", "new": "b"}], "timeouts": []}
        line = d.finding(res, "f", criteria=[])
        self.assertNotIn("\x1b", line)
        self.assertIn("verdict: pass", line)

    def test_differential_a_c_level_loop_is_cut_and_reported_not_hung(self):
        d = _differential()
        src = "def f(x):\n    if x < 0:\n        return sum(range(10 ** 12))\n    return x * 2\n"
        r = d.diff(DIFF_OLD, src, "f", budget_s=2)
        self.assertTrue(any(x["side"] == "unknown" for x in r["timeouts"]), r)
        self.assertIn("error", r)
        self.assertIsInstance(d.finding(r, "f", criteria=[]), str)


class Abstain(unittest.TestCase):
    def ledger(self):
        rng = random.Random(7)
        scores, labels = [], []
        for _ in range(400):
            y = rng.random() < 0.6
            scores.append(rng.uniform(0.45, 1.0) if y else rng.uniform(0.0, 0.7))
            labels.append(y)
        return scores, labels

    def test_abstain_band_sizes_from_the_ledger_and_its_verdicts_meet_the_precision(self):
        scores, labels = self.ledger()
        lo, hi = v.band(scores, labels, precision=0.9)
        self.assertLess(lo, hi)
        verdicts = [(v.verdict(s, (lo, hi)), y) for s, y in zip(scores, labels)]
        passes = [y for k, y in verdicts if k == "pass"]
        fails = [not y for k, y in verdicts if k == "fail"]
        self.assertTrue(passes and fails)
        self.assertGreaterEqual(sum(passes) / len(passes), 0.9)  # pass verdicts: held
        self.assertGreaterEqual(sum(fails) / len(fails), 0.9)  # fail verdicts: reverted
        self.assertTrue(any(k == "abstain" for k, _ in verdicts))

    def test_abstain_band_calibrated_on_one_half_keeps_its_precision_on_the_other(self):
        scores, labels = self.ledger()
        lo, hi = v.band(scores[:200], labels[:200], precision=0.9)
        verdicts = [(v.verdict(s, (lo, hi)), y) for s, y in zip(scores[200:], labels[200:])]
        passes = [y for k, y in verdicts if k == "pass"]
        fails = [not y for k, y in verdicts if k == "fail"]
        self.assertTrue(passes and fails)
        self.assertGreaterEqual(sum(passes) / len(passes), 0.9)
        self.assertGreaterEqual(sum(fails) / len(fails), 0.9)

    def test_abstain_inside_the_band_is_abstain_and_outside_it_is_pass_or_fail(self):
        self.assertEqual(v.verdict(0.5, (0.3, 0.7)), "abstain")
        self.assertEqual(v.verdict(0.9, (0.3, 0.7)), "pass")
        self.assertEqual(v.verdict(0.1, (0.3, 0.7)), "fail")

    def test_abstain_with_too_little_data_the_band_is_the_whole_range(self):
        lo, hi = v.band([0.2, 0.9, 0.5], [1, 0, 1], precision=0.9)
        self.assertEqual((lo, hi), (-math.inf, math.inf))
        self.assertEqual(v.verdict(0.99, (lo, hi)), "abstain")

    def test_abstain_agreement_is_the_share_that_agree(self):
        self.assertAlmostEqual(v.agreement(["pass", "pass", "fail"]), 2 / 3)
        self.assertEqual(v.agreement([]), 0)

    def test_abstain_agreement_takes_unhashable_samples(self):  # T-8992 review: a list or dict sample is no hash key
        self.assertAlmostEqual(v.agreement([[1], [1], [2]]), 2 / 3)
        self.assertAlmostEqual(v.agreement([{"a": 1}, {"a": 1}, {"a": 2}]), 2 / 3)


class OffPath(unittest.TestCase):
    def lib_files(self):
        lib = os.path.dirname(v.__file__)
        for name in sorted(os.listdir(lib)):
            if name.endswith(".py") and name != "differential.py":
                with open(os.path.join(lib, name), encoding="utf-8") as f:
                    yield name, f.read()

    def test_offpath_nothing_on_a_critical_path_imports_differential(self):
        import re
        pat = re.compile(r"import\s+sampo\.differential|from\s+sampo\.differential|from\s+sampo\s+import\s+[^\n]*\bdifferential\b|"
                         r"^\s*(?:from|import)\s+differential\b", re.M)
        hits = [name for name, text in self.lib_files() if pat.search(text)]
        self.assertEqual(hits, [])

    def test_offpath_close_score_stays_shadow_only(self):
        import inspect
        src = inspect.getsource(v.close_score)
        self.assertNotIn("verdict(", src)
        self.assertNotIn("band(", src)

    def test_offpath_differential_runs_sandboxed_with_a_wall_clock_bound(self):
        import inspect
        from unittest import mock
        from sampo import sandbox
        src = inspect.getsource(_differential())
        self.assertIn("sandbox.run(", src)
        self.assertIn("timeout=", src)
        self.assertIn('net="off"', src)
        self.assertNotIn("fallback=True", src)
        with mock.patch.object(sandbox, "available", return_value=(False, "no bwrap here")):
            r = _differential().diff(DIFF_OLD, DIFF_NEW, "f", budget_s=20)
        self.assertEqual((r["differs"], r["checked"]), ([], 0))  # no sandbox: nothing runs, nothing is reported as run
        self.assertIn("error", r)


class DifferentialVerb(SampoTestCase):  # T-8992: the user-run entry point, through the real CLI
    def commit(self, text, msg):
        with open(os.path.join(self.repo, "mod.py"), "w", encoding="utf-8") as f:
            f.write(text)
        for cmd in (["add", "mod.py"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", msg]):
            subprocess.run(["git", *cmd], cwd=self.repo, check=True, capture_output=True)

    def test_the_verb_names_the_changed_function_that_differs(self):
        self.fm("init")
        self.commit(DIFF_OLD, "old")
        self.commit(DIFF_NEW, "new")
        r = self.fm("differential", "--base", "HEAD~1", "--criterion", "the report lists inputs", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("mod.py: review: f changes behaviour", r.stdout)
        self.assertIn("no criterion names it", r.stdout)
        got = json.loads(self.fm("differential", "--base", "HEAD~1", "--json").stdout)
        self.assertEqual([x["name"] for x in got["files"][0]["functions"]], ["f"])
        self.assertTrue(got["files"][0]["functions"][0]["differs"])

    def test_the_review_prep_of_a_criterion_free_change_shows_the_verbs_own_line(self):  # T-14193: no part mocked
        self.fm("init")
        self.commit(DIFF_OLD, "old")
        self.fm("task", "new", "Change f", "--type", "FEATURE", "--tier", "S", "--ac", "f is odd", "--step", "s", "--focus")
        with open(os.path.join(self.repo, "mod.py"), "w", encoding="utf-8") as f:
            f.write(DIFF_NEW)
        r = self.fm("audit", "prep", "T-0001", check=False, timeout=90)
        self.assertRegex(r.stdout, r"Advisory \(sampo differential; not a finding\): mod\.py: review: f changes behaviour")

    def test_the_verb_says_nothing_changed_when_the_file_matches_its_base(self):
        self.fm("init")
        self.commit(DIFF_OLD, "old")
        r = self.fm("differential", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("no changed Python function", r.stdout)

    def test_the_verb_fails_on_a_base_that_does_not_exist(self):  # T-8992 review: not "no change"
        self.fm("init")
        self.commit(DIFF_OLD, "old")
        r = self.fm("differential", "--base", "no-such-ref-sampo-test", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no diff against no-such-ref-sampo-test", r.stdout + r.stderr)

    def test_the_verb_checks_an_untracked_new_file(self):  # T-8992 review: a new .py is not skipped
        self.fm("init")
        self.commit(DIFF_OLD, "old")
        with open(os.path.join(self.repo, "fresh.py"), "w", encoding="utf-8") as f:
            f.write(DIFF_OLD)
        r = self.fm("differential", check=False)
        self.assertIn("fresh.py", r.stdout)

    def test_the_verb_refuses_a_base_that_is_an_option(self):  # T-8992 review: a ref, never a git option
        self.fm("init")
        self.commit(DIFF_OLD, "old")
        r = self.fm("differential", "--base=--output=/tmp/x", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a git ref, not an option", r.stdout + r.stderr)


class DifferentialAdvisory(unittest.TestCase):  # T-14193: the review prep's advisory runs for a criterion-free change only
    def test_a_criterion_free_change_gets_the_line_and_one_with_a_check_does_not(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli
        from sampo import serve
        p = SimpleNamespace(root="/nonexistent-project-root")
        free = SimpleNamespace(verify_cmds=lambda: [(1, None)], meta={})
        checked = SimpleNamespace(verify_cmds=lambda: [(1, "python3 -m unittest test_x.A.test_b")], meta={})
        line = "lib/a.py: review: f changes behaviour; no criterion names it"  # as the verb prints it: the path first
        said = subprocess.CompletedProcess([], 0, stdout=f"noise\n{line}\n", stderr="")
        with mock.patch.object(serve, "_fm", return_value=said) as fm:
            self.assertEqual(cli._differential_line(p, free, ["lib/a.py", "README.md"]), line)
            self.assertEqual(fm.call_args.args[:2], (p.root, "differential"))
            self.assertIn("lib/a.py", fm.call_args.args)
            self.assertNotIn("README.md", fm.call_args.args)
            fm.reset_mock()
            self.assertEqual(cli._differential_line(p, checked, ["lib/a.py"]), "")
            fm.assert_not_called()
            fm.return_value = subprocess.CompletedProcess([], 1, stdout="lib/a.py: review: f changes behaviour", stderr="boom")
            self.assertEqual(cli._differential_line(p, free, ["lib/a.py"]), "", "a failed run adds nothing")
