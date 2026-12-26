"""A single CPU row for the outer process. Only parser-owned verb words may leave it."""
import contextlib
import io
import os
import subprocess
import sys
from unittest import mock

from helpers import ForemanTestCase
from sampo import cli, core as c, proccpu


class VerbCpu(ForemanTestCase):
    def test_real_refusal_and_no_argv(self):
        res = self.fm("task", "show", "private-value", env={"FOREMAN_STATE": self.tmp}, check=False)
        self.assertNotEqual(res.returncode, 0)
        rows = list(proccpu.rows(self.tmp))
        self.assertEqual(len(rows), 1)
        row, = rows
        self.assertEqual((row["kind"], row["verb"]), ("verb_cpu", "task show"))
        self.assertNotIn("private-value", str(row))
        self.assertGreater(row["cpu"], 0)
        self.assertGreaterEqual(row["kids"], 0)
        self.assertGreater(row["ms"], 0)

    def test_only_outer_verb_and_restore_parent(self):
        seen = []
        def sync(args):
            seen.append(subprocess.check_output([sys.executable, "-c",
                "import os; print(os.environ['SAMPO_VERB_ID'])"], text=True).strip())
            cli.main(["help"])
        with mock.patch.dict(os.environ, FOREMAN_STATE=self.tmp, SAMPO_VERB_ID="parent-1"), \
             mock.patch.object(sys, "argv", ["sampo", "help"]), mock.patch.object(cli, "_sync_in") as sync_in, \
             contextlib.redirect_stdout(io.StringIO()):
            def once(args):
                sync_in.side_effect = None
                sync(args)
            sync_in.side_effect = once
            cli.main()
            self.assertEqual(os.environ["SAMPO_VERB_ID"], "parent-1")
        row, = proccpu.rows(self.tmp)
        self.assertEqual(row["under"], "parent-1")
        self.assertEqual(seen, [row["id"]])
        self.assertNotEqual(row["id"], "parent-1")

    def test_completion_and_in_process_write_nothing(self):
        with mock.patch.dict(os.environ, FOREMAN_STATE=self.tmp), \
             mock.patch.object(sys, "argv", ["sampo", "complete", "ta"]), \
             contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            cli.main(["help"])
            with contextlib.suppress(SystemExit):
                cli.main()
        self.assertFalse(list(proccpu.rows(self.tmp)))

    def test_disposable_verbs_do_not_sync_or_update_the_callers_telemetry(self):
        for verb in ("demo", "release-check"):
            with (self.subTest(verb=verb), mock.patch.dict(os.environ, FOREMAN_STATE=self.tmp),
                  mock.patch.object(sys, "argv", ["sampo", verb]), mock.patch.object(cli, "_sync_in") as sync,
                  mock.patch.object(cli, "_fold_trunk_red") as fold, mock.patch.object(proccpu, "append") as record,
                  mock.patch("sampo.demo.cmd_" + verb.replace("-", "_"), return_value=0) as run):
                self.assertEqual(cli.main(), 0)
                run.assert_called_once()
                sync.assert_not_called()
                fold.assert_not_called()
                record.assert_not_called()

    def test_invalid_verb_never_becomes_a_label(self):
        self.fm("private-name", env={"FOREMAN_STATE": self.tmp}, check=False)
        row, = proccpu.rows(self.tmp)
        self.assertNotIn("private-name", str(row))
