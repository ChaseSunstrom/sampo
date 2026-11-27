"""T-5069: armpick.pick_arm picks a local model's thinking arm from the local-runs A/B rows. Stub rows only: the module is
pure, so no file, state dir, home path or model is touched."""
# map-links: plugin/lib/sampo/armpick.py
import unittest

from helpers import SampoTestCase

from sampo import armpick

M = "stub-model"


def row(task, arm, passed, criteria=0, model=M, ts="2026-11-01T00:00:00Z", **more):
    """One local-runs row: model as name+arm."""
    r = {"task": task, "model": f"{model}+{arm}", "criteria": criteria, "commits": 1, "calls": 10, "stop": "done",
         "passed": passed, "ts": ts}
    r.update(more)
    return r


def pair(native, off, model=M):
    """Rows for two arms: native and off are lists of (passed, criteria), one task each."""
    return ([row(f"t{i}", "native", p, k, model) for i, (p, k) in enumerate(native)] +
            [row(f"t{i}", "off", p, k, model) for i, (p, k) in enumerate(off)])


class PickArm(SampoTestCase):
    def test_native_wins_with_more_finished_tasks(self):
        rows = pair([(True, 3), (True, 3), (False, 1)], [(True, 3), (False, 1), (False, 0)])
        self.assertEqual(armpick.pick_arm(rows, M), "native")

    def test_off_wins_with_more_finished_tasks(self):
        rows = pair([(False, 0), (False, 1)], [(True, 3), (True, 2)])
        self.assertEqual(armpick.pick_arm(rows, M), "off")

    def test_a_tie_in_finished_picks_none_whatever_the_criteria(self):
        rows = pair([(True, 3), (False, 2)], [(True, 3), (False, 0)])
        self.assertEqual(armpick.pick_arm(rows, M), "")
        rows = pair([(True, 3), (False, 0)], [(True, 3), (False, 2)])
        self.assertEqual(armpick.pick_arm(rows, M), "")

    def test_a_full_tie_picks_none(self):
        rows = pair([(True, 3), (False, 1)], [(True, 3), (False, 1)])
        self.assertEqual(armpick.pick_arm(rows, M), "")

    def test_fewer_than_two_measured_tasks_on_an_arm_picks_none(self):
        self.assertEqual(armpick.pick_arm(pair([(True, 3), (True, 3)], [(False, 0)]), M), "")
        self.assertEqual(armpick.pick_arm(pair([(True, 3)], [(False, 0), (False, 0)]), M), "")
        self.assertEqual(armpick.pick_arm(pair([(True, 3), (True, 3)], []), M), "")
        self.assertEqual(armpick.pick_arm([], M), "")

    def test_the_same_task_twice_is_one_measured_task_the_newest_row(self):
        rows = [row("a", "native", False, ts="2026-11-01T00:00:00Z"), row("a", "native", True, ts="2026-11-02T00:00:00Z"),
                row("b", "native", True), row("a", "off", False), row("b", "off", False)]
        self.assertEqual(armpick.pick_arm(rows, M), "native")
        only_a = [row("a", "native", True, ts="2026-11-01T00:00:00Z"), row("a", "native", True, ts="2026-11-02T00:00:00Z"),
                  row("a", "off", False), row("b", "off", False)]
        self.assertEqual(armpick.pick_arm(only_a, M), "", "two rows of one task are one measured task")
        old_wins = [row("a", "native", True, ts="2026-11-02T00:00:00Z"), row("a", "native", False, ts="2026-11-01T00:00:00Z"),
                    row("b", "native", False), row("a", "off", True), row("b", "off", False)]
        self.assertEqual(armpick.pick_arm(old_wins, M), "", "a late-written older row does not replace the newer one")

    def test_other_models_rows_are_not_counted(self):
        rows = pair([(True, 3), (True, 3)], [(False, 0), (False, 0)], model="other") + \
            pair([(False, 0), (False, 0)], [(True, 3), (True, 3)])
        self.assertEqual(armpick.pick_arm(rows, M), "off")
        self.assertEqual(armpick.pick_arm(rows, "other"), "native")
        self.assertEqual(armpick.pick_arm(rows, "third"), "")
        self.assertEqual(armpick.pick_arm(rows, ""), "")
        self.assertEqual(armpick.pick_arm(rows, None), "")

    def test_a_model_name_with_a_plus_is_kept_whole(self):
        rows = pair([(True, 1), (True, 1)], [(False, 0), (False, 0)], model="a+b")
        self.assertEqual(armpick.pick_arm(rows, "a+b"), "native")
        self.assertEqual(armpick.pick_arm(rows, "a"), "")

    def test_the_model_as_a_name_and_arm_pair_or_a_separate_arm_key(self):
        rows = []
        for i, p in enumerate((True, True)):
            rows.append({"task": f"t{i}", "model": {"name": M, "arm": "native"}, "passed": p, "criteria": 1, "ts": "1"})
            rows.append({"task": f"t{i}", "model": M, "arm": "off", "passed": False, "criteria": 0, "ts": "1"})
        self.assertEqual(armpick.pick_arm(rows, M), "native")

    def test_bad_rows_are_skipped_not_counted_and_never_raise(self):
        junk = [None, 3, "text", [], {}, {"task": "x"}, {"model": f"{M}+native"},
                row("", "native", True), row(None, "native", True), row(["t"], "native", True),
                row("j", "fast", True),  # an arm of neither kind
                {"task": "k", "model": f"{M}+native", "passed": "yes"},  # a verdict that is no bool
                {"task": "k", "model": f"{M}+native", "passed": 1},
                {"task": "k", "model": f"{M}+native"}, {"task": "k", "model": 7, "passed": True},
                {"task": "k", "model": {"name": M}, "passed": True}, {"task": "k", "model": {"arm": "off"}, "passed": True}]
        good = pair([(True, 2), (True, 2)], [(False, 0), (False, 0)])
        self.assertEqual(armpick.pick_arm(junk + good, M), "native")
        self.assertEqual(armpick.pick_arm(junk, M), "")
        self.assertEqual(armpick.pick_arm(None, M), "")
        self.assertEqual(armpick.pick_arm(iter(good), M), "native")
        self.assertEqual(armpick.pick_arm("not rows", M), "")

    def test_a_bad_row_does_not_make_a_measured_task(self):
        rows = pair([(True, 3), (True, 3)], [(False, 0)]) + [{"task": "b1", "model": f"{M}+off", "passed": None}]
        self.assertEqual(armpick.pick_arm(rows, M), "", "a row with no verdict leaves the off arm at one measured task")

    def test_each_arm_counts_its_own_measured_tasks_even_on_disjoint_sets(self):
        apart = [row("a", "native", True), row("b", "native", True), row("c", "off", False), row("d", "off", False)]
        self.assertEqual(armpick.pick_arm(apart, M), "native", "two measured tasks per arm, on disjoint sets, pick")
        native = [row(f"t{i}", "native", i >= 5) for i in range(10)]  # 5 of 10 finished
        off = [row(f"t{i}", "off", True) for i in range(3)]  # 3 of 3 finished
        self.assertEqual(armpick.pick_arm(native + off, M), "native", "the arm's finished count, over its own tasks: 5 > 3")

    def test_a_huge_input_is_read_once_and_the_rows_are_untouched(self):
        rows = pair([(True, 1), (True, 1)], [(False, 0), (False, 0)]) + [row(f"n{i}", "off", False) for i in range(5000)]
        before = [dict(r) for r in rows]
        self.assertEqual(armpick.pick_arm(rows, M), "native")
        self.assertEqual(rows, before)

    def test_a_huge_integer_ts_is_read_not_an_error(self):
        rows = pair([(True, 1), (True, 1)], [(False, 0), (False, 0)])
        for r in rows:
            r["ts"] = 10 ** 400  # a JSON integer no float holds: one row of the file, not a crash
        self.assertEqual(armpick.pick_arm(rows, M), "native")

    def test_a_nan_ts_is_no_ts_so_a_dated_row_is_the_newest(self):
        rows = [row("a", "native", True, ts=float("nan")), row("a", "native", False, ts="2026-11-01T00:00:00Z"),
                row("b", "native", False), row("a", "off", False), row("b", "off", True)]
        self.assertEqual(armpick.pick_arm(rows, M), "off", "a NaN ts is no ts: the dated row decides task a")

    def test_a_tie_on_ts_keeps_the_later_row(self):
        rows = [row("a", "native", True, ts="2026-11-01T00:00:00Z"), row("a", "native", False, ts="2026-11-01T00:00:00Z"),
                row("b", "native", False), row("a", "off", False), row("b", "off", True)]
        self.assertEqual(armpick.pick_arm(rows, M), "off", "the later of two same-ts rows for a task is its row")

    def test_a_row_with_no_ts_loses_to_a_dated_one(self):
        undated = row("a", "native", True)
        del undated["ts"]
        rows = [row("a", "native", False, ts="2026-11-01T00:00:00Z"), undated, row("b", "native", False),
                row("a", "off", False), row("b", "off", True)]
        self.assertEqual(armpick.pick_arm(rows, M), "off", "a row with no ts sorts before a dated one")

    def test_rows_that_are_not_a_list_or_a_model_that_is_not_text_pick_nothing(self):
        good = pair([(True, 1), (True, 1)], [(False, 0), (False, 0)])
        for rows in (3, 2.5, object(), {"task": "a"}, b"bytes"):
            self.assertEqual(armpick.pick_arm(rows, M), "", repr(rows))
        self.assertEqual(armpick.pick_arm(good, 5), "")

    def test_the_picks_are_only_the_three_answers(self):
        for rows in ([], pair([(True, 1)] * 2, [(False, 0)] * 2), pair([(False, 0)] * 2, [(True, 1)] * 2),
                     pair([(True, 1)] * 2, [(True, 1)] * 2)):
            self.assertIn(armpick.pick_arm(rows, M), ("native", "off", ""))


if __name__ == "__main__":
    unittest.main()
