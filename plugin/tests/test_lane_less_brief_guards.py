"""T-8012. Each consumer filters briefs that have no lane before using their checkout."""
# map-links: plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/recover.py, plugin/lib/sampo/serve.py
import os
from types import SimpleNamespace
import unittest
from unittest import mock

from helpers import LIB
from sampo import core as c, doctor, lanes, pilotsig, recover, serve


class LaneLessBriefGuards(unittest.TestCase):
    def setUp(self):
        self.p = SimpleNamespace(root=LIB, lane=None)
        self.briefs = [SimpleNamespace(id=f"T-{i}", status="active", meta=meta)
                       for i, meta in enumerate(({}, {"lane": None}), 1)]

    def test_core_omits_briefs_without_a_lane(self):
        self.assertEqual(c.finished_lanes(self.p, self.briefs), [])
        self.assertEqual(c.stranded(self.briefs), [])

    def test_recovery_omits_briefs_without_a_lane(self):
        with mock.patch.object(c, "main_worktree", return_value=LIB):
            self.assertEqual(recover._trees(self.p, self.briefs), [LIB])

    def test_doctor_only_checks_assigned_checkouts(self):
        with mock.patch.object(c, "load_briefs", return_value=self.briefs), \
                mock.patch.object(lanes, "corrupt_refs", return_value=[]), \
                mock.patch.object(lanes, "cut_off") as check:
            doctor.check_cut_off_lanes([self.p])
        check.assert_not_called()

    def test_pool_never_takes_back_a_brief_without_a_checkout(self):
        self.assertEqual(list(serve._recovery_candidates(self.p, self.briefs, {})), [])
        for b in self.briefs:
            hollow = []
            self.assertFalse(lanes.resume_cause(self.p, b, hollow=hollow))
            self.assertEqual(hollow, [])

    def test_resolver_releases_the_claim_without_spending_a_try(self):
        b = self.briefs[0]
        b.meta["pilot_pid"] = str(os.getpid())
        with mock.patch.object(c, "find_brief", return_value=b), \
                mock.patch.object(pilotsig, "_release") as release, \
                mock.patch.object(pilotsig, "_head") as head:
            self.assertEqual(pilotsig._resolve_run(self.p, b.id)["outcome"], "none")
        release.assert_called_once_with(self.p, b.id)
        head.assert_not_called()
        self.assertNotIn("resolves", b.meta)
