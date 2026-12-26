"""T-14455 (recurrence batch 5, K47): a late security-guidance finding reaches the owning lane without the lead copying it.
The lead relayed eleven rounds on 2026-12-14 because the review reports to the parent session after the committing agent
has returned. A finding whose commit names an open task that works in a lane now carries the lane's path and branch, so
the lane's owner (or the lane pilot) reads the route in the capture itself; a finding with no open lane gets no route."""
import unittest

from helpers import PLUGIN  # noqa: F401 (puts the plugin's lib on sys.path before sampo is imported)
from sampo import secfind


class LateRoute(unittest.TestCase):
    def test_a_route_names_the_lane_path_and_its_branch(self):
        line = secfind.route_line("T-9001", "/home/x/lanes/T-9001", "foreman/T-9001")
        self.assertIn("/home/x/lanes/T-9001", line)
        self.assertIn("foreman/T-9001", line)
        self.assertIn("T-9001", line)
        self.assertTrue(line.startswith("Route:"), line)

    def test_a_finding_with_no_open_lane_gets_no_route_and_its_text_is_unchanged(self):
        self.assertEqual(secfind.route_line("T-9001", None, None), "", "no lane: the capture text is the same as before")
        self.assertEqual(secfind.route_line(None, "/home/x/lanes/T-9001", "foreman/T-9001"), "",
                         "no task: nothing to route to")

    def test_a_lane_whose_branch_cannot_be_read_keeps_its_path(self):  # review (edge, LOW): K47 asks for both
        line = secfind.route_line("T-9001", "/home/x/lanes/T-9001", None)
        self.assertIn("/home/x/lanes/T-9001", line, "the path still routes the finding")
        self.assertIn("branch unknown", line)

    def test_the_owner_of_a_finding_is_its_open_tasks_lane_and_branch(self):  # review (second pass): the route's wiring
        from types import SimpleNamespace
        b = SimpleNamespace(id="T-9001", status="active", meta={"lane": "/home/x/lanes/T-9001", "lane_branch": "foreman/T-9001"})
        self.assertEqual(secfind._owner(b), ("/home/x/lanes/T-9001", "foreman/T-9001"))
        b.status = "done"
        self.assertEqual(secfind._owner(b), (None, None), "a closed task has no active lane")
        self.assertEqual(secfind._owner(None), (None, None))

    def test_control_characters_never_reach_the_route(self):
        line = secfind.route_line("T-9001", "/home/x/\x07lanes/T-9001", "foreman/\x1bT-9001")
        self.assertNotIn("\x07", line)
        self.assertNotIn("\x1b", line)
        self.assertNotIn("\n", secfind.route_line("T-9001", "/a\nb", "branch\nextra"))


if __name__ == "__main__":
    unittest.main()
