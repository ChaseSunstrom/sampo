"""T-8914: sampo task set takes a task's completion phrase (drive_promise) and push cap (drive_cap), which end its drive."""
import types

from test_hooks import HookCase
from sampo import cli, core as c  # after test_hooks: it puts lib on the path


class DriveFields(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.task("Promise work", focus=False)

    def test_the_fields_are_stored_and_an_empty_value_clears_them(self):
        self.fm("task", "set", self.tid, "drive_promise=ALL GREEN", "drive_cap=5")
        meta = lambda: self.project_brief(self.tid).meta
        self.assertEqual((meta()["drive_promise"], str(meta()["drive_cap"])), ("ALL GREEN", "5"))
        self.fm("task", "set", self.tid, "drive_promise=", "drive_cap=")
        self.assertFalse({"drive_promise", "drive_cap"} & set(meta()))

    def project_brief(self, tid):
        from sampo import core as c
        return c.find_brief(self.project(), tid)

    def test_a_value_that_could_never_match_is_refused_by_name(self):
        for kv in ("drive_cap=0", "drive_cap=2000", "drive_cap=two", "drive_promise=" + "x" * 121, "drive_promise=Done #1",
                   "drive_promise=[ALL-GREEN]", "drive_promise=true", "drive_promise=a \"b\"", "drive_promise=ALL\x0bGREEN"):
            r = self.fm("task", "set", self.tid, kv, check=False)
            self.assertNotEqual(r.returncode, 0, repr(kv))
            self.assertIn(kv.split("=")[0], r.stderr)


class TrunkMoved(HookCase):
    """T-13991: the run marks a lane whose worker ended beside a trunk nobody explained; the mark holds that lane's merge."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.task("Lane work", focus=False)

    def meta(self):
        return c.find_brief(self.project(), self.tid).meta

    def test_only_an_empty_value_is_taken_and_only_outside_a_lane(self):
        c.change_brief(self.project(), self.tid, lambda b: b.meta.update(trunk_moved="the trunk went from 1111 to 2222"))
        r = self.fm("task", "set", self.tid, "trunk_moved=all fine", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("only the run writes trunk_moved", r.stderr)
        p = self.project()
        p.lane = self.tid
        with self.assertRaisesRegex(c.PolicyError, "a builder does not set that for its own work"):
            cli.task_set(p, types.SimpleNamespace(id=self.tid, allow=None, assignments=["trunk_moved="]))
        self.assertEqual(self.meta()["trunk_moved"], "the trunk went from 1111 to 2222")
        self.fm("task", "set", self.tid, "trunk_moved=")
        self.assertNotIn("trunk_moved", self.meta())

    def test_two_marks_are_said_in_full_and_the_rest_by_id(self):
        briefs = [types.SimpleNamespace(id=f"T-{n}", meta={"trunk_moved": f"moved beside\nT-{n}"} if n else {}) for n in range(5)]
        got = cli.trunk_notices(briefs)
        self.assertEqual(len(got), 3)
        self.assertIn("T-1", got[0])
        self.assertNotIn("\n", got[0])
        self.assertIn("2 more lanes (T-3, T-4)", got[2])
        self.assertEqual((cli.trunk_notices(briefs[:1]), cli.trunk_notices(None)), ([], []))
