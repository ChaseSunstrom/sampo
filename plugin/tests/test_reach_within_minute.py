"""A monitor quickly notices new code without walking a stable plugin tree each interval."""
# map-links: plugin/lib/sampo/reach.py, plugin/lib/sampo/bus.py
from unittest import mock
from test_reach_needs import SampoTestCase, commit
from sampo import bus, reach


class MonitorCost(SampoTestCase):
    def test_an_idle_hour_reads_the_tree_once_and_the_first_poll_after_a_merge_sees_the_change(self):
        self.assertLessEqual(bus.CODE_CHECK_S, 30)
        commit(self.repo, {"plugin/lib/sampo/example.py": "x = 1"}, "base")
        with mock.patch.object(reach, "_git", wraps=reach._git) as reads:
            codes = {reach.code_id(self.repo) for _ in range(3600 // bus.CODE_CHECK_S)}
            self.assertEqual(len(codes), 1)
            self.assertEqual(reads.call_count, 1)
            commit(self.repo, {"plugin/lib/sampo/example.py": "x = 2"}, "changed")
            self.assertNotIn(reach.code_id(self.repo), codes)
            self.assertEqual(reads.call_count, 2)
