"""T-8473: a FIFO in place of an input must not block admission or resume discovery."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

from helpers import LIB


class Fifo(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="fifo-siblings-")
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def child(self, code):
        # subprocess.run kills and reaps a blocked interpreter before the fixture is removed.
        env = dict(HOME=str(self.root), FOREMAN_HOME=str(self.root), XDG_STATE_HOME=str(self.root / "xdg"),
                   PATH=os.defpath, FOREMAN_NO_BACKGROUND="1", FOREMAN_NO_LOCAL_MODELS="1")
        prefix = f"import os, sys\nsys.path.insert(0, {LIB!r})\n"
        try:
            return subprocess.run([sys.executable, "-I", "-B", "-c", prefix + textwrap.dedent(code)],
                                  cwd=self.root, env=env, capture_output=True, text=True, timeout=10)
        except subprocess.TimeoutExpired:
            self.fail("timed out waiting for the FIFO read to be refused")


class LibAdmit(Fifo):
    def test_a_staged_card_that_becomes_a_fifo_is_refused_not_read(self):
        (self.root / "area").mkdir()
        os.mkfifo(self.root / "area/card.md")
        result = self.child("""
            from sampo import cli
            # Simulate the swap between lookup and open. The descriptor must decide the type.
            path = os.path.abspath('area/card.md')
            real = os.path.isfile
            os.path.isfile = lambda p: True if p == path else real(p)
            raise SystemExit(cli.main(['lib', 'admit', path]))
        """)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("only a regular file is admitted", result.stderr)


class SelfgateKey(Fifo):
    def test_a_keyfile_that_is_a_fifo_gives_no_key_and_never_blocks(self):
        os.mkfifo(self.root / "selfgate.key", 0o600)
        result = self.child("""
            from sampo import selfgate
            selfgate._keyfile = lambda: os.path.abspath('selfgate.key')
            print(selfgate._secret() is None)
        """)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "True")


class Smith(Fifo):
    def test_hold_file_raises_its_changed_error_for_a_fifo(self):
        os.mkfifo(self.root / "worker")
        result = self.child("""
            import contextlib
            from sampo import smith
            class Changed(Exception):
                pass
            with contextlib.ExitStack() as stack:
                try:
                    smith._hold_file(stack, 'worker', 'x' * 64, Changed('changed'), True)
                except Changed as error:
                    print(error)
        """)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "changed")

    def journal(self, name):
        (self.root / (name + ".jsonl")).write_text(json.dumps({"kind": "start", "request": name}) + "\n")

    def check_unfinished(self):
        result = self.child("""
            import json
            from sampo import smith
            print(json.dumps(smith.unfinished(os.getcwd())))
        """)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [["T-0002", "T-0002"]])

    def test_unfinished_skips_a_journal_that_is_a_fifo_and_still_lists_a_real_one(self):
        os.mkfifo(self.root / "T-0001.jsonl")
        self.journal("T-0002")
        (self.root / "T-0003.jsonl").symlink_to("T-0002.jsonl")
        self.check_unfinished()

    def test_unfinished_needs_a_free_regular_lock_or_no_lock(self):
        for i in range(1, 5):
            self.journal(f"T-{i:04}")
        os.mkfifo(self.root / "T-0001.lock")
        (self.root / "T-0002.lock").touch()
        (self.root / "T-0003.lock").symlink_to("T-0002.lock")
        with (self.root / "T-0004.lock").open("w") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            self.check_unfinished()
