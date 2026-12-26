"""T-13515: the slate keeps K batches of related tasks open and refills itself; the runner takes each like any task."""
import unittest
from types import SimpleNamespace
from unittest import mock

import test_serve

from sampo import cli, serve, slate
from sampo import core as c


class Slate(test_serve.ReexecCase):
    AREAS = ("lantern", "harbour", "orchard")

    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        self.words = iter("marble copper velvet thunder pepper saddle window ribbon candle basket pillow".split())
        for area, score in zip(self.AREAS, (3, 5, 4)):
            for _ in range(3):
                self.score(self.new(area), score)

    def new(self, area):
        return self.fm_json("task", "new", next(self.words), "--type", "FIX", "--tier", "S", "--scope", f"{area}.py",
                            "--ac", "ok :: true", "--step", "a")["id"]

    def score(self, tid, n, **more):
        b = c.find_brief(self.p, tid)
        b.meta.update(compound_score=n, compound_flag="ok", **more)
        c.save_brief(self.p, b)

    def members(self, host):
        return c.find_brief(self.p, host).meta["batch"]

    def close(self, tid, status="dropped"):
        b = c.find_brief(self.p, tid)
        b.meta["status"] = status
        c.save_brief(self.p, b)

    def test_the_best_scored_group_comes_first_and_a_finished_batch_is_replaced_at_the_next_pass(self):
        first = slate.keep(self.p, 1)
        self.assertEqual(self.members(first), ["T-0004", "T-0005", "T-0006"], "the harbour tasks scored 5")
        self.assertIsNone(slate.keep(self.p, 1), "one is open")
        self.close(first)
        second = slate.keep(self.p, 1)
        self.assertEqual(self.members(second), ["T-0007", "T-0008", "T-0009"])
        self.assertEqual(c.compound_score(c.find_brief(self.p, second)), 4, "it takes its place in the queue by that score")

    def test_an_empty_list_is_made_again_when_new_related_work_came_in(self):
        for _ in self.AREAS:
            self.close(slate.keep(self.p, 1))
        self.assertIsNone(slate.keep(self.p, 1), "a task that came back from a batch is worked alone")
        for _ in range(2):
            self.score(self.new("meadow"), 4)
        now = slate._read(self.p)["at"]
        self.assertIsNone(slate.keep(self.p, 1, now + 1), "not at every pass")
        self.assertEqual(len(self.members(slate.keep(self.p, 1, now + slate.EMPTY_S + 1))), 2)

    def test_urgent_low_and_flagged_tasks_stay_out(self):
        self.fm("task", "set", "T-0004", "priority=urgent")
        self.score("T-0005", 2)
        self.score("T-0007", 4)
        b = c.find_brief(self.p, "T-0008")
        b.meta["compound_flag"] = "dup"
        c.save_brief(self.p, b)
        got = {t.id for g in slate.rank(c.load_briefs(self.p)) for t in g}
        self.assertFalse(got & {"T-0004", "T-0005", "T-0006", "T-0008"}, "and one task left over is no batch")
        self.assertLessEqual({"T-0007", "T-0009"}, got)

    def test_the_width_is_typed_or_kept_and_off_by_default(self):
        self.assertEqual(slate.width(self.p), 0)
        serve._slate(self.p, SimpleNamespace(slate=2, save=True))
        self.assertEqual(slate.width(self.p), 2)
        self.assertEqual(slate.width(self.p, SimpleNamespace(slate=0)), 0, "typed off for one run")
        with self.assertRaises(cli.UsageError):
            serve._slate(self.p, SimpleNamespace(slate=99, save=True))

    def test_the_pool_makes_the_batch_before_it_picks_its_next_task(self):
        seen = []

        def pick(p, *a, **k):
            seen.extend(b.id for b in c.load_briefs(p) if b.meta.get("batch"))
            raise SystemExit("the pick is what this test waits for")
        with mock.patch.object(slate, "width", return_value=1), mock.patch.object(serve, "_next_runnable", pick), \
                self.assertRaises(SystemExit):
            self.pool(self.merging(), n=1, left=1)
        self.assertEqual(seen, ["T-0010"])

    def test_a_slate_that_fails_never_ends_the_run(self):
        with mock.patch.object(slate, "width", side_effect=ValueError("bad")):
            serve._slate_tick(self.p, SimpleNamespace())


if __name__ == "__main__":
    unittest.main()
