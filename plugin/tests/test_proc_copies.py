"""T-4726: plugin/tests/run.py and plugin/lib/sampo/lanes.py each keep a copy of proc_table, _family, under, holders and
end_procs (run.py cannot import the sampo package: the runner must start when it fails to import). Nothing checked that the
copies agree, so one could drift from the other unnoticed. These tests run both copies over the same fixture tables and
require the same answers: the same rows in the same order, the same match, the same signals in the same order."""
import os
import shutil
import signal
import sys
import tempfile
import unittest

from helpers import ForemanTestCase

sys.path.insert(0, os.path.dirname(__file__))
import run  # noqa: E402

from sampo import lanes as slanes  # noqa: E402

HAS_PROC = os.path.isdir("/proc/self")
UID = os.getuid()


def fake_root(root, rows):
    """A /proc-style folder: one <pid>/cwd link per (pid, folder); the folders are owned by this user."""
    for pid, cwd in rows:
        d = os.path.join(root, str(pid))
        os.makedirs(d)
        os.symlink(cwd, os.path.join(d, "cwd"))
    return root


class ProcCopies(ForemanTestCase):
    """The same fixture, run through both copies: the answers must be identical."""

    def setUp(self):
        super().setUp()
        self.tmp = tempfile.mkdtemp(prefix="fmtest-proccopies-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_proc_table_same_rows(self):
        # the rows are listed in the folder's own order; both copies read that same folder, so the order matches too
        root = fake_root(os.path.join(self.tmp, "proc"), [(300, "/a/x"), (100, "/a/y"), (200, "/b/z")])
        self.assertEqual(run.proc_table(root=root, uid=UID), slanes.proc_table(root=root, uid=UID))

    def test_proc_table_other_user_and_missing_root(self):
        root = fake_root(os.path.join(self.tmp, "proc"), [(300, "/a/x")])
        self.assertEqual(run.proc_table(root=root, uid=UID + 1), slanes.proc_table(root=root, uid=UID + 1))
        missing = os.path.join(self.tmp, "nope")
        self.assertIsNone(run.proc_table(root=missing, uid=UID))
        self.assertIsNone(slanes.proc_table(root=missing, uid=UID))

    @unittest.skipUnless(HAS_PROC, "reads this process's ancestors through /proc")
    def test_family_same(self):
        self.assertEqual(run._family(), slanes._family())

    def test_under_same_answers(self):
        paths = ["/a/x", "/a", "/a/", "/ab/x", "/a/x/y", "/b", "/a/x/../y"]
        for folders in [("/a",), ("/a/x", "/b"), ("",), ("/",), ("/a/",)]:
            mine, theirs = run.under(*folders), slanes.under(*folders)
            self.assertEqual([mine(p) for p in paths], [theirs(p) for p in paths], folders)

    def test_holders_same_on_one_table(self):
        # unsorted on purpose: both copies must name the holders in the table's order
        table = [(300, "/a/x"), (100, "/a/y"), (200, "/b/z"), (400, "/a/q/r"), (500, "/c")]
        facts = {300: (False, True, "sleep"), 100: (False, True, "sleep"), 200: (False, True, "sleep"),
                 400: (True, True, "bash"), 500: (False, False, "sleep")}

        def get(pids):
            return {p: facts[p] for p in pids if p in facts}
        match = run.under("/a")
        for ns in (False, True):
            note_run, note_lanes = {}, {}
            got_run = run.holders(match, table=table, facts=get, ns=ns, note=note_run)
            got_lanes = slanes.holders(slanes.under("/a"), table=table, facts=get, ns=ns, note=note_lanes)
            self.assertEqual(got_run, got_lanes, f"ns={ns}")
            self.assertEqual(note_run, note_lanes, f"ns={ns}")

    def test_holders_unreadable_facts_names_nothing(self):
        table = [(300, "/a/x")]
        self.assertEqual(run.holders(run.under("/a"), table=table, facts=lambda pids: None), [])
        self.assertEqual(slanes.holders(slanes.under("/a"), table=table, facts=lambda pids: None), [])

    def test_end_procs_same_signals(self):
        def scenario(mod, stubborn):
            alive = {100, 200, 300}
            log = []

            def find():
                return [(p, "") for p in sorted(alive)]

            def kill(pid, sig):
                log.append((pid, sig))
                if sig == signal.SIGKILL or pid not in stubborn:
                    alive.discard(pid)
            sent = mod.end_procs(find, grace=0.5, poll=0.1, sleep=lambda s: None, kill=kill)
            return sorted(sent), log
        for stubborn in (set(), {200}, {100, 200, 300}):
            self.assertEqual(scenario(run, stubborn), scenario(slanes, stubborn), f"stubborn={stubborn}")

    def test_end_procs_nothing_found_signals_nothing(self):
        log = []
        for mod in (run, slanes):
            log.clear()
            self.assertEqual(mod.end_procs(lambda: None, sleep=lambda s: None, kill=lambda p, s: log.append(p)), set())
            self.assertEqual(log, [])


if __name__ == "__main__":
    unittest.main()
