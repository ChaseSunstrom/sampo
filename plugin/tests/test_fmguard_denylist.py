"""T-14032. Ward accepts only complete inputs for a file or directory judgment."""
# map-links: plugin/lib/fmguard.py
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401 (sets the plugin path)
import fmguard as guard


class ScriptBytes(unittest.TestCase):
    def test_the_supplied_bytes_determine_whether_the_limit_was_exceeded(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "fixture")
            path.write_bytes(b"")
            data = b"#!/bin/sh\n".ljust(guard._SCRIPT_LIMIT, b" ")
            text, why, kind = guard._script_text(path.name, folder, True, data, assume_x=True)
            self.assertEqual((text, why, kind), (data.decode(), None, "sh"))
            text, why, kind = guard._script_text(path.name, folder, True, data + b" ", assume_x=True)
            self.assertIsNone(text, "a later size lookup cannot make the supplied bytes complete")
            self.assertIn("KB the guard reads", why)

    def test_incomplete_file_findings_survive_outer_checks_and_grants(self):
        with tempfile.TemporaryDirectory() as folder:
            ctx = guard.Ctx(folder, folder, folder, folder, allow={"system"})
            path = Path(folder, "fixture")
            path.write_bytes(b"")
            with mock.patch.object(os.path, "isfile", return_value=True), \
                    mock.patch("builtins.open", side_effect=PermissionError), mock.patch.object(guard, "_UNREAD", []):
                unread = guard._script_verdict(path.name, folder, "sh", ctx, 0)
            _, why, _ = guard._script_text(path.name, folder, data=b" " * (guard._SCRIPT_LIMIT + 1))
            self.assertEqual(unread, [("system", guard._SCRIPT_UNREADABLE)])
            for finding in (*unread, ("system", why)):
                with self.subTest(finding=finding), mock.patch.object(guard, "_read_piece", return_value=[finding]):
                    self.assertEqual(guard._check_script("# fixture", ctx, 0, []), [finding])
                    self.assertTrue(guard.unliftable(*finding))
            self.assertFalse(guard.unliftable("system", "ordinary finding"))


class Directories(unittest.TestCase):
    def setUp(self):
        tree = tempfile.TemporaryDirectory()
        self.addCleanup(tree.cleanup)
        self.base = tree.name
        self.root = Path(tree.name, "sampo")
        self.child = self.root / "pkg"
        self.child.mkdir(parents=True)
        (self.child / "__init__.py").write_bytes(b"")
        self.ctx = guard.Ctx(tree.name, tree.name, tree.name, tree.name)

    def test_incomplete_listing_cannot_issue_an_index(self):
        listdir = os.listdir
        root = str(self.root)
        files = guard._index_files(root)
        self.assertIn(("sampo.pkg", str(self.child / "__init__.py")), files)
        for unavailable in (self.base, root, str(self.child)):
            def interrupted(path):
                if path == unavailable:
                    raise PermissionError("fixture")
                return listdir(path)

            with self.subTest(unavailable=unavailable), mock.patch.object(os, "listdir", interrupted):
                with self.assertRaisesRegex(guard.IndexBroken, "UnreadableDirectory"):
                    guard._index_files(root)
        self.assertEqual(guard._index_files(root), files)

    def test_a_draft_walk_cannot_skip_an_unreadable_folder(self):
        self.ctx.scratch = [self.base]
        command = f"pytest {self.root}"
        self.assertFalse(guard._draft_run(command, self.ctx))
        scandir = os.scandir

        def interrupted(path):
            if path == str(self.child):
                raise PermissionError("fixture")
            return scandir(path)

        with mock.patch.object(os, "scandir", interrupted):
            self.assertIn("cannot read", guard._draft_run(command, self.ctx))

    def test_an_incomplete_stamp_requires_a_fresh_script_check(self):
        with mock.patch.object(guard, "_GUARD_HASH", []), \
                mock.patch.object(guard, "_index_files", side_effect=guard.IndexBroken("UnreadableDirectory")), \
                mock.patch.object(guard, "_cache_load") as load, mock.patch.object(guard, "_cache_store") as store, \
                mock.patch.object(guard, "_check_script") as inspect:
            guard._script_verdict("fixture", self.base, "sh", self.ctx, 0, given=b"# fixture\n")
            inspect.assert_called_once()
            load.assert_not_called()
            store.assert_not_called()


class FifoScript(unittest.TestCase):
    def test_a_fifo_at_a_script_path_is_not_opened_for_its_text(self):  # T-14032: a FIFO swapped in can't block the hook
        with tempfile.TemporaryDirectory() as folder:
            os.mkfifo(os.path.join(folder, "fifo"))
            out = {}
            worker = threading.Thread(target=lambda: out.update(v=guard._script_text("fifo", folder)), daemon=True)
            with mock.patch.object(os.path, "isfile", return_value=True):  # the check before the open saw a file
                worker.start()
                worker.join(10)
            self.assertFalse(worker.is_alive(), "the open blocked on the FIFO")
            self.assertEqual(out.get("v"), (None, None, None))

    def test_no_reader_of_the_guard_waits_on_a_fifo(self):
        """T-13317, T-14032: a FIFO put at a path between the check of its name and the open. Every read open goes through one opener."""
        with tempfile.TemporaryDirectory() as folder:
            fifo = os.path.join(folder, "x.py")
            os.mkfifo(fifo)
            ctx = guard.Ctx(folder, folder, folder, folder)
            out = {}

            def read(name, call):
                try:
                    out[name] = call()
                except OSError as e:
                    out[name] = e

            for name, call in {
                    "script": lambda: guard._script_read("x.py", folder, "py", ctx, 0),
                    "command": lambda: guard.findings("Bash", {"command": f"python3 {fifo}"}, ctx)}.items():
                worker = threading.Thread(target=read, args=(name, call), daemon=True)
                with mock.patch.object(os.path, "isfile", return_value=True):
                    worker.start()
                    worker.join(20)
                self.assertFalse(worker.is_alive(), f"{name}: the open waited on the FIFO")
            self.assertEqual([c for c, _ in out["script"]], ["system"], "a file swapped for a FIFO is refused, not read as empty")

    def test_every_read_open_takes_the_regular_file_opener(self):
        with open(guard.__file__, encoding="utf-8") as f:
            opens = [x.strip() for x in f if "with open(" in x and '"w"' not in x]
        loose = [x for x in opens if "opener=_regular" not in x and "/proc/{pid}" not in x and "__file__" not in x]
        self.assertGreater(len(opens), 20)
        self.assertEqual(loose, [])


class ReadReach(unittest.TestCase):
    """T-14032. A read-only agent's Read of a credential or history file, through a '..', a link, a double slash or a dot."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.tree, self.home = root / "proj", root / "home"
        self.tree.mkdir()
        (self.home / ".ssh").mkdir(parents=True)
        (self.home / ".ssh" / "id_rsa").write_text("key")
        (self.home / ".bash_history").write_text("export TOKEN=x")
        os.symlink(self.home, self.tree / "link")
        self.ctx = guard.Ctx(str(self.tree), str(self.tree), str(self.home), str(self.tree))

    def tearDown(self):
        self.tmp.cleanup()

    def test_credentials_and_history_are_refused_through_any_spelling(self):
        proj, home = str(self.tree), str(self.home)
        for path in (f"{proj}/../home/.ssh/id_rsa", f"{proj}/link/.ssh/id_rsa", f"{proj}/link/../home/.ssh/id_rsa",
                     f"{proj}//link/.ssh//id_rsa", f"{proj}/./link/./.ssh/id_rsa", f"{home}/.bash_history",
                     f"{proj}/link/.bash_history", f"{proj}/../home/.bash_history"):
            with self.subTest(path=path):
                self.assertTrue(guard.findings("Read", {"file_path": path}, self.ctx), path)
