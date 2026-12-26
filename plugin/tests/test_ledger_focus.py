"""T-3528: an active task's focus that drops (active or verifying → any other status) leaves a ledger event, whichever
path wrote the brief. T-3306 went active → planned between two focus calls with no ledger line, and its builder had to
focus again seven times; the mutate path logs a stage event, a direct save did not."""
import os
import shutil
import tempfile
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import rollback, sync


class FocusDropLedger(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "Fix the login", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.p = c.find_project(self.repo)

    def drops(self, tid):
        return [e for e in c.ledger_tail(self.p, 5000) if e.get("event") == "focus_dropped" and e.get("task") == tid]

    def test_a_direct_save_that_drops_an_active_focus_is_logged(self):
        b = c.find_brief(self.p, "T-0001")
        b.meta["status"] = "active"
        c.save_brief(self.p, b)
        self.assertFalse(self.drops("T-0001"))  # taking focus is not a drop
        b = c.find_brief(self.p, "T-0001")
        b.meta["status"] = "planned"  # written without any mutate, the way a sync or a lane path writes a brief
        c.save_brief(self.p, b)
        [e] = self.drops("T-0001")
        self.assertEqual((e["data"]["from"], e["data"]["to"]), ("active", "planned"))
        self.assertEqual(e["data"]["by"], self._testMethodName)

    def test_unreadable_focus_is_reported_without_overwriting_it_or_logging_a_drop(self):
        b = c.find_brief(self.p, "T-0001")
        damaged = b"private line\n\xff"
        with open(b.path, "wb") as f:
            f.write(damaged)
        with self.assertRaises(c.CorruptState) as caught:
            c.save_brief(self.p, b)
        self.assertIn("T-0001", str(caught.exception))
        self.assertNotIn("private line", str(caught.exception))
        with open(b.path, "rb") as f:
            self.assertEqual(f.read(), damaged)
        self.assertEqual(self.drops("T-0001"), [])

    def test_a_sync_or_rollback_write_that_drops_an_active_focus_is_logged_by_its_path(self):
        # sync and rollback write the file themselves (their copy, not a save): the path they write is what is read
        b = c.find_brief(self.p, "T-0001")
        b.meta["status"] = "active"
        c.save_brief(self.p, b)
        theirs = c.find_brief(self.p, "T-0001")
        theirs.meta["status"] = "planned"  # the repo's copy says planned; the write has not happened yet
        c._log_focus_drop(self.p, theirs, "sync", b.path)
        [e] = self.drops("T-0001")
        self.assertEqual((e["data"]["from"], e["data"]["by"]), ("active", "sync"))

    def test_a_verifying_focus_that_drops_is_logged_too(self):
        b = c.find_brief(self.p, "T-0001")
        b.meta["status"] = "verifying"
        c.save_brief(self.p, b)
        b = c.find_brief(self.p, "T-0001")
        b.meta["status"] = "blocked"
        c.save_brief(self.p, b)
        [e] = self.drops("T-0001")
        self.assertEqual(e["data"]["from"], "verifying")

    def test_a_rollback_that_resets_a_focus_under_another_file_name_is_logged_from_the_file_it_replaces(self):
        # T-6659: the snapshot names the brief under another file; the drop is read from the live file it removes
        b = c.find_brief(self.p, "T-0001")
        b.meta["status"] = "active"
        c.save_brief(self.p, b)
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        rel = "tasks/T-0001-renamed.md"
        src = os.path.join(tmp, "slug", rel)
        os.makedirs(os.path.dirname(src))
        with open(src, "w", encoding="utf-8") as f:
            f.write(c.find_brief(self.p, "T-0001").render().replace("status: active", "status: planned"))
        rollback._restore_project(self.p, "slug", [rel], tmp)
        [e] = self.drops("T-0001")
        self.assertEqual((e["data"]["from"], e["data"]["to"], e["data"]["by"]), ("active", "planned", "rollback"))
        self.assertFalse(os.path.exists(b.path), "one copy, under the snapshot's name")

    def test_a_planned_brief_saved_again_logs_nothing(self):
        b = c.find_brief(self.p, "T-0001")
        b.append_log("note")
        c.save_brief(self.p, b)
        self.assertFalse(self.drops("T-0001"))

    def test_a_sync_that_moves_an_active_brief_to_another_name_logs_its_drop(self):
        # the repo's copy is blocked under a new file name: the old local file is removed, and its focus is read first
        # (a planned repo copy keeps this machine's focus, T-3396: it is no drop)
        b = c.find_brief(self.p, "T-0001")
        b.meta["status"] = "active"
        c.save_brief(self.p, b)
        theirs = c.find_brief(self.p, "T-0001")
        theirs.meta["status"] = "blocked"
        theirs.meta["updated"] = "2099-01-01T00:00:00"
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, "tasks"))
        with open(os.path.join(root, "tasks", "T-0001-renamed.md"), "w", encoding="utf-8") as f:
            f.write(theirs.render())
        with mock.patch.object(sync, "mirror", return_value=root):
            sync.import_(self.p)
        [e] = self.drops("T-0001")
        self.assertEqual((e["data"]["from"], e["data"]["by"]), ("active", "sync"))

    def test_a_rollback_that_moves_an_active_brief_to_another_name_logs_its_drop(self):
        b = c.find_brief(self.p, "T-0001")
        b.meta["status"] = "active"
        c.save_brief(self.p, b)
        theirs = c.find_brief(self.p, "T-0001")
        theirs.meta["status"] = "planned"
        snap = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, snap, True)
        os.makedirs(os.path.join(snap, self.p.slug, "tasks"))
        with open(os.path.join(snap, self.p.slug, "tasks", "T-0001-renamed.md"), "w", encoding="utf-8") as f:
            f.write(theirs.render())
        rollback._restore_project(self.p, self.p.slug, ["tasks/T-0001-renamed.md"], snap)
        [e] = self.drops("T-0001")
        self.assertEqual((e["data"]["from"], e["data"]["by"]), ("active", "rollback"))
