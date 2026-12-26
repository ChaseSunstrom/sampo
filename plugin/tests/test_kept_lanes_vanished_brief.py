"""T-7831/T-8012. ResumeBriefGone covers a missing brief. A reread can also lose or change its lane."""
# map-links: plugin/lib/sampo/serve.py
from unittest import mock

from test_serve import LaneResume
from sampo import core as c, serve


class KeptLanesVanishedBrief(LaneResume):
    def test_brief_gone_before_the_locked_take_back_does_not_abort_the_scan(self):
        from pathlib import Path
        gone, gpath = self.lane("gone")
        kept, kpath = self.lane("kept")
        for tid, path in ((gone, gpath), (kept, kpath)):
            self.park(tid, path)
        p = c.find_project(self.repo)
        resume = serve._set_resume

        def vanish(project, tid, why):
            if tid == gone:
                Path(c.find_brief(project, tid).path).unlink()
            return resume(project, tid, why)

        with mock.patch.object(serve, "_set_resume", vanish):
            got = serve._kept_lanes(p, set())
        self.assertIsNone(c.find_brief(p, gone))
        self.assertEqual([(b.id, path) for b, path in got], [(kept, kpath)])

    def test_only_the_lane_seen_at_take_back_is_resumed(self):
        gone, gpath = self.lane("gone")
        moved, mpath = self.lane("moved")
        kept, kpath = self.lane("kept")
        for tid, path in ((gone, gpath), (moved, mpath), (kept, kpath)):
            self.park(tid, path)
        p = c.find_project(self.repo)
        resume = serve._resume_model

        def read_back(project, taken):
            fresh = resume(project, taken)
            if fresh.id == gone:
                fresh.meta.pop("lane")
            elif fresh.id == moved:
                fresh.meta["lane"] = kpath
            return fresh

        skip = set()
        with mock.patch.object(serve, "_resume_model", read_back):
            got = serve._kept_lanes(p, skip)
        self.assertEqual([(b.id, path) for b, path in got], [(kept, kpath)])
        self.assertEqual(skip, {gone, moved}, "neither can be launched as fresh work during this pick")

    def test_another_usage_error_is_still_reported_for_an_existing_brief(self):
        from sampo import cli
        tid, _ = self.lane("existing")
        with mock.patch.object(serve, "_mutate_waiting", side_effect=cli.UsageError("bad input")), \
                self.assertRaisesRegex(cli.UsageError, "bad input"):
            serve._set_resume(c.find_project(self.repo), tid, "parked")
