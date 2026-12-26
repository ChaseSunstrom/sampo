"""T-6794 (T-5319): `sampo conductor remote repair` runs tidy on a box at disk fail, a stored repair command only after the guard
passes it, and at most once an hour per box. Every ssh is stubbed: no test reaches a machine."""
import argparse
import contextlib
import io
import json
import os
import subprocess
import unittest
from unittest import mock

from test_hooks import HookCase

from sampo import bus, cli
from sampo import core as c

TIDY = "tidy --apply --lanes-only"
SAFE = "sampo check --affected"  # a stored command the guard passes


class BoxRepair(HookCase):
    def setUp(self):
        super().setUp()
        old = os.getcwd()
        os.chdir(self.repo)  # the box_repair event goes to the project the conductor runs in, as every verb's does
        self.addCleanup(os.chdir, old)
        self.fm("init")
        self.fm("conductor", "remote", "add", "jarvis", "dev@192.0.2.7")
        self.fm("conductor", "remote", "add", "other", "ops@10.0.0.2")
        self.calls = []

    def conductor(self, *words):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            bus.cmd_conductor(argparse.Namespace(action="remote", words=list(words), json=False, wake=False))
        return buf.getvalue()

    def disk(self, name, free, total=10**12):
        """The box's last health report, as refresh stores it: its disk figures."""
        r = bus.remotes()[name]
        with open(os.path.join(bus._dir(), f"remote-{name}.json"), "w") as f:
            json.dump({"at": c.now(), "reach": "ok", "disk": {"free": free, "total": total}, "source": bus._box_id(r)}, f)

    def ssh(self, rc=0):
        def stub(r, command, timeout=20, *, repair=False):
            self.calls.append((r["target"], command))
            return subprocess.CompletedProcess([], rc, "", "")
        return mock.patch.object(bus, "_ssh", stub)

    def repairs(self):
        return [(e.get("data") or {}) for e in c.ledger_events(self.project(), kinds=["box_repair"])]

    def test_set_keeps_a_repair_command_only_when_the_guard_passes_it(self):
        with self.assertRaises(cli.UsageError):
            self.conductor("set", "jarvis", "repair", "rm -rf /")
        self.assertNotIn("repair", bus.remotes()["jarvis"], "a refused command is not stored")
        self.conductor("set", "jarvis", "repair", SAFE)
        self.assertEqual(bus.remotes()["jarvis"].get("repair"), SAFE)
        self.assertIn(SAFE, self.conductor(), "the stored command shows in the remote list")

    def test_repair_with_no_name_runs_tidy_only_on_boxes_at_disk_fail(self):
        self.disk("jarvis", 1 * 10**9)  # under 5 GB: fail
        self.disk("other", 900 * 10**9)  # healthy
        with self.ssh():
            out = self.conductor("repair")
            self.assertEqual([t for t, _ in self.calls], ["dev@192.0.2.7"], "only the box at disk fail is repaired")
            self.assertIn(TIDY, self.calls[0][1])
            self.assertIn("jarvis", out)
        self.assertEqual(self.repairs()[0]["box"], "jarvis")
        self.assertEqual(self.repairs()[0]["free_before"], 10**9, "the log names the free space before the run")
        self.assertEqual(self.repairs()[0]["command"].split()[-3:], TIDY.split(), "the log names what ran")

    def test_a_second_repair_of_the_same_box_within_the_hour_starts_nothing(self):
        with self.ssh():
            self.conductor("repair", "jarvis")
            self.conductor("repair", "jarvis")
        self.assertEqual(len(self.calls), 1, "the hourly stamp holds the second run back")
        self.assertEqual(len(self.repairs()), 1)

    def test_no_run_starts_when_its_stamp_cannot_be_written(self):
        os.makedirs(os.path.join(bus._dir(), "repair-jarvis.json"))  # a directory where the stamp goes: never written
        with self.ssh():
            out = self.conductor("repair", "jarvis")
        self.assertEqual(self.calls, [], "nothing runs without its stamp")
        self.assertIn("stamp cannot be written", out)

    def test_a_box_without_sampo_runs_its_stored_command_only_after_the_guard_passes_it_again(self):
        self.conductor("set", "other", "repair", SAFE)
        with open(os.path.join(bus._dir(), "remotes.json")) as f:
            data = json.load(f)
        data["other"]["fm"] = "none"  # no Sampo on this box
        data["other"]["repair"] = "rm -rf /"  # a stored line the guard would now refuse
        with open(os.path.join(bus._dir(), "remotes.json"), "w") as f:
            json.dump(data, f)
        with self.ssh():
            out = self.conductor("repair", "other")
            self.assertEqual(self.calls, [], "a refused stored command is named and never run")
            self.assertIn("refused, not run", out)
            data["other"]["repair"] = SAFE
            with open(os.path.join(bus._dir(), "remotes.json"), "w") as f:
                json.dump(data, f)
            self.conductor("repair", "other")
        self.assertEqual(self.calls, [("ops@10.0.0.2", SAFE)])


if __name__ == "__main__":
    unittest.main()
