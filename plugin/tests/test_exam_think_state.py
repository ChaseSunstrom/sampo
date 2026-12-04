"""T-3005: the exam keeps a model's thinking arm from three arms, off, native and state (--reason state, T-3006). State is
kept only when it fixed strictly more than both of the others, or fixed as many as the better of them with fewer tokens per
fix than both; a tie with off keeps off; a kept state arm makes a local profile run with --reason state by default and
think_ran reports it; a record kept before (no state count, arm off or native) still reads. No model is called: graded lines
are made by hand, and one test runs fm code on a fake server to see the default arm reach the model."""
import json
import os
import time
from unittest import mock

from test_code import CLOSE, FIX, M_PLAN, CodeCase, plan
from test_code_reason import READ, states, with_state

from sampo import core as c
from sampo import louhi, rune, smith

MODEL = "qwen-local"
PROFILE = {"name": MODEL, "kind": "openai", "base_url": "http://127.0.0.1:11434/v1", "model": "q"}
CLOUD = {"name": "big", "kind": "openai", "base_url": "https://api.example.com/v1", "model": "b"}


def line(arm, fixed, tpf, run="s9-001", model=MODEL, **extra):
    """One graded exam line of an arm, as louhi.grade writes it (the stamps think_pair compares and the counts it reads)."""
    return dict({"run": run, "model": model, "thinking": arm, "reason": arm if arm != "off" else None, "fixed": fixed,
                 "fixable": 24, "split": "all", "planner": "", "small": False, "request": "", "tokens_per_fix": tpf}, **extra)


def pick(off, native, state=None, **kw):
    lines = [line("off", *off), line("native", *native)] + ([line("state", *state, **kw)] if state else [])
    got = louhi.think_pair(lines, "s9-001", MODEL)
    return got[0], got


class ThreeArms(CodeCase):
    """Which arm the pair (or triple) of graded lines keeps."""

    def test_state_is_a_thinking_arm_a_line_can_carry(self):
        self.assertIn("state", louhi.THINK_ARMS)
        self.assertEqual(louhi.arm_of({"thinking": "state"}), "state")
        self.assertEqual(louhi.arm_of({"reason": "state"}), "state", "a line from before the stamp")
        self.assertEqual(louhi.arm_of({"reason": "budget"}), "")

    def test_state_that_fixed_strictly_more_than_both_is_kept(self):
        p, _ = pick((14, 900), (15, 1000), (16, 5000))
        self.assertEqual((p["arm"], p["state"], p["native"], p["off"], p["fixable"]), ("state", 16, 15, 14, 24))

    def test_state_that_fixed_as_many_with_fewer_tokens_per_fix_than_both_is_kept(self):
        p, _ = pick((15, 900), (15, 1000), (15, 800))
        self.assertEqual(p["arm"], "state")
        p, _ = pick((14, 900), (15, 1000), (15, 800))  # as many as the better arm; fewer tokens than both
        self.assertEqual(p["arm"], "state")

    def test_state_that_fixed_as_many_but_costs_as_much_as_one_arm_keeps_off(self):
        for tokens in (900, 1000, 1200):  # equal to off, equal to native, dearer than both
            with self.subTest(tokens=tokens):
                p, _ = pick((15, 900), (15, 1000), (15, tokens))
                self.assertEqual(p["arm"], "off", "a tie with off keeps off")

    def test_state_that_fixed_fewer_than_either_arm_is_not_kept_however_cheap(self):
        p, _ = pick((14, 900), (15, 1000), (14, 100))
        self.assertEqual(p["arm"], "native", "state is under native: the old rule between off and native stands")
        p, _ = pick((15, 900), (14, 1000), (13, 100))
        self.assertEqual(p["arm"], "off")

    def test_state_equal_to_one_arm_and_dearer_than_the_other_is_not_kept(self):
        p, _ = pick((15, 900), (16, 1000), (16, 1100))
        self.assertEqual(p["arm"], "native")

    def test_native_that_beat_off_and_state_that_tied_it_without_saving_tokens_keeps_native(self):
        p, _ = pick((14, 900), (16, 1000), (16, 1000))
        self.assertEqual(p["arm"], "native")

    def test_a_tokens_per_fix_that_is_missing_is_never_a_win(self):
        for state, native in (((15, None), (15, 1000)), ((15, 800), (15, None)), ((0, None), (0, None))):
            with self.subTest(state=state, native=native):
                p, _ = pick((15, 900), native, state)
                self.assertEqual(p["arm"], "off")

    def test_with_no_state_line_the_pick_is_the_old_pair_and_has_no_state_count(self):
        p, _ = pick((14, 900), (15, 1000))
        self.assertEqual((p["arm"], p["native"], p["off"]), ("native", 15, 14))
        self.assertNotIn("state", p)
        p, _ = pick((15, 900), (15, 1000))
        self.assertEqual(p["arm"], "off")

    def test_a_state_line_that_is_not_comparable_is_left_out(self):
        for diff in ({"split": "holdout"}, {"fixable": 12}, {"planner": "big"}, {"small": True}, {"request": "x"}):
            with self.subTest(diff=diff):
                p, _ = pick((14, 900), (15, 1000), (20, 100), **diff)
                self.assertEqual((p["arm"], "state" in p), ("native", False), "off and native still pair")

    def test_a_count_that_is_no_number_is_no_pair_and_a_state_line_alone_pairs_nothing(self):
        p, got = pick((14, 900), (15, 1000), ("many", 100))
        self.assertIsNone(p)
        lines = [line("off", 15, 900), line("state", 16, 100)]
        self.assertEqual(louhi.think_pair(lines, "s9-001", MODEL)[0], None, "state beat off, but native never ran")

    def test_the_newest_line_of_each_arm_counts_and_other_models_are_apart(self):
        lines = [line("state", 5, 100), line("off", 15, 900), line("native", 15, 1000), line("state", 16, 5000),
                 line("state", 99, 1, model="other")]
        self.assertEqual(louhi.think_pair(lines, "s9-001", MODEL)[0]["arm"], "state")
        self.assertEqual(louhi.think_pair(lines, "s9-001", MODEL)[0]["state"], 16)


class KeptState(CodeCase):
    """The kept record, the default arm of a local profile and what a run stamps."""

    def keep(self, **kw):
        p = c.find_project(self.repo)
        lines = [line("off", 15, 900), line("native", 15, 1000), line("state", *kw.pop("state", (16, 5000)))]
        with mock.patch.object(rune, "exam_lines", lambda *a: lines):
            return louhi.keep_think_arm(p, "s9-001", "smith", MODEL)

    def record(self):
        with open(os.path.join(c.state_dir(), smith.THINK_FILE), encoding="utf-8") as f:
            return json.load(f)[MODEL]

    def test_a_kept_state_arm_writes_the_record_with_all_three_counts(self):
        got = self.keep()
        self.assertEqual((got["arm"], got["state"], got["native"], got["off"], got["held"]), ("state", 16, 15, 15, False))
        rec = self.record()
        self.assertEqual((rec["arm"], rec["state"], rec["native"], rec["off"], rec["fixable"]), ("state", 16, 15, 15, 24))
        self.assertEqual(smith.think_arm(MODEL), "state")

    def test_a_later_pair_without_state_takes_the_state_count_out_of_the_record(self):
        self.keep()
        smith.think_keep(MODEL, "off", "s10-001", 15, 15, 24)
        rec = self.record()
        self.assertEqual(rec["arm"], "off")
        self.assertNotIn("state", rec, "a stale state count beside another arm would read as a measurement")

    def test_a_grade_says_state_was_kept_and_with_what(self):
        res = {"model": MODEL, "kept_arm": self.keep()}
        text = louhi.graded_text(dict(res, scenarios=0, fixed=0, fixable=0, closed={}))
        said = [x for x in text.splitlines() if x.startswith("thinking")]
        self.assertEqual(len(said), 1, said)
        for word in (MODEL, "state", "16", "15", "s9-001"):
            self.assertIn(word, said[0])

    def test_records_from_before_still_read(self):
        os.makedirs(c.state_dir(), exist_ok=True)
        for arm in ("off", "native"):
            with open(os.path.join(c.state_dir(), smith.THINK_FILE), "w", encoding="utf-8") as f:
                json.dump({MODEL: {"arm": arm, "run": "s1-001", "native": 5, "off": 4, "ts": time.time()}}, f)
            self.assertEqual(smith.think_arm(MODEL), arm)
        with open(os.path.join(c.state_dir(), smith.THINK_FILE), "w", encoding="utf-8") as f:
            json.dump({MODEL: {"arm": "vibes", "run": "s1-001"}}, f)
        self.assertEqual(smith.think_arm(MODEL), "", "an arm nobody knows keeps none")

    def test_think_ran_reports_the_kept_state_arm_for_a_local_profile_only(self):
        smith.think_keep(MODEL, "state", "s9-001", 15, 15, 24, state=16)
        self.assertEqual(smith.think_ran(PROFILE, None), "state")
        self.assertEqual(smith.think_ran(PROFILE, "off"), "off", "the run's own --reason stands")
        self.assertEqual(smith.think_ran(PROFILE, "native"), "native")
        self.assertEqual(smith.think_ran(dict(CLOUD, name=MODEL), None), "native", "a cloud profile's calls are as given")
        smith.think_keep(MODEL, "native", "s9-002", 16, 15, 24)
        self.assertEqual(smith.think_ran(PROFILE, None), "native")

    def test_the_default_reason_of_a_local_profile_is_its_kept_state_arm(self):
        self.assertIsNone(smith.default_reason(PROFILE, None))
        smith.think_keep(MODEL, "state", "s9-001", 15, 15, 24, state=16)
        self.assertEqual(smith.default_reason(PROFILE, None), "state")
        self.assertEqual(smith.default_reason(PROFILE, "off"), "off")
        self.assertIsNone(smith.default_reason(dict(PROFILE, name="other"), None), "per model")
        self.assertIsNone(smith.default_reason(dict(CLOUD, name=MODEL), None), "per local profile")
        smith.think_budget(MODEL)  # two reasoning-only calls turned the arm off: that stands over the kept state
        self.assertIsNone(smith.default_reason(PROFILE, None))

    def test_a_run_with_no_reason_follows_the_kept_state_arm(self):
        os.makedirs(c.state_dir(), exist_ok=True)
        smith.think_keep("small", "state", "s9-001", 15, 15, 24, state=16)
        f = self.serve("openai", plan(M_PLAN), with_state(READ), *FIX, CLOSE, name="small")
        r = self.code("fix add", "--model", "small", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(states(f.seen[2])), 1, "the state rode the second call, as under --reason state")
        self.assertIn("a + b", self.calc())
