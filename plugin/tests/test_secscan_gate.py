"""T-10526. The publication decision reads only synthetic local ledger records."""
# map-links: plugin/lib/sampo/secscan.py plugin/lib/sampo/cli.py plugin/lib/sampo/release.py
import json
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase
from sampo import cli, core as c, release, secscan as scan


class ScanGate(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.path = Path(scan.ledger_path(self.p.dir))
        self.led = scan._empty()

    def add(self, level):
        fp = f"{len(self.led['findings']) + 1:016x}"
        finding = scan.Finding("fake", "rule", [], level, "private-file", 1, "private-detail", fp)
        scan.merge(self.led, [finding], c.now())
        scan.save(str(self.path), self.led)
        return fp

    def gate(self, code):
        before = self.path.read_bytes() if self.path.exists() else None
        proc = self.fm("scan", "--gate", "--json", check=False)
        self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout)
        self.assertEqual(before, self.path.read_bytes() if self.path.exists() else None)
        self.assertNotIn("private-", proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def test_gate_exit_only_new_open_high_and_critical_hold(self):
        self.assertFalse(self.gate(0)["ledger"])
        self.add("high")
        scan.set_baseline(self.led, c.now())
        self.add("medium")
        self.assertEqual(self.gate(0)["blocking"], 0)
        high = self.add("high")
        self.assertEqual(self.gate(1)["blocking"], 1)
        critical = self.add("critical")
        rows = self.gate(1)["findings"]
        self.assertEqual([row["fingerprint"] for row in rows], [critical, high])
        scan.suppress(self.led, high, "fixture decision", c.now())
        scan.save(str(self.path), self.led)
        self.assertEqual(self.gate(1)["blocking"], 1)
        self.led["findings"][critical]["fixed_at"] = c.now()
        scan.save(str(self.path), self.led)
        self.assertEqual(self.gate(0)["blocking"], 0)
        self.assertNotEqual(self.fm("scan", "--gate", "--baseline", check=False).returncode, 0)

    def test_gate_exit_refuses_inconsistent_or_unreadable_verdicts(self):
        fp = self.add("critical")
        for bad in ({"findings": {fp: "invalid"}}, {"suppressed": {fp: {}}},
                    {"findings": {fp: {"severity": "unknown"}}}, {"baseline": {"fingerprints": "bad"}}):
            with self.subTest(bad=bad):
                scan.save(str(self.path), dict(self.led, **bad))
                self.assertNotEqual(self.fm("scan", "--gate", check=False).returncode, 0)
        self.path.write_text("invalid")
        self.assertNotEqual(self.fm("scan", "--gate", check=False).returncode, 0)
        self.assertEqual(self.path.read_text(), "invalid")

    def test_ship_consults_before_fetch_and_again_before_spending(self):
        args = SimpleNamespace(check=True, remote=None)
        with mock.patch.object(release, "_git", side_effect=AssertionError("git boundary")) as git, \
                mock.patch.object(release, "_spend") as spend, mock.patch.object(release, "_phase"):
            with self.assertRaisesRegex(AssertionError, "git boundary"):
                release.ship(self.p, args)
            git.reset_mock()
            fp = self.add("high")
            with self.assertRaisesRegex(cli.UsageError, fp) as exc:
                release.ship(self.p, args)
            self.assertNotIn("private-", str(exc.exception))
            with self.assertRaisesRegex(cli.UsageError, fp):
                release._push_main(self.p, "T-0001", "a" * 40, "origin", "fm ship")
            git.assert_not_called()
            spend.assert_not_called()
