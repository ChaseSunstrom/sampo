"""T-5162. Compare the shipped drawing pins and exercise the version guard on private copies."""
import json
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import cli, panels


class Pins(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.k = panels.kit()
        self.old = json.loads(Path(panels.PINS).read_text())
        self.file = Path(self.tmp, "pins.json")
        self.file.write_text(json.dumps(self.old))
        patch = mock.patch.multiple(panels, PINS=str(self.file), ROOT=self.tmp)
        patch.start()
        self.addCleanup(patch.stop)

    def test_sample_drawings(self):
        self.assertEqual(self.k.KIT_VERSION, self.old["version"])
        self.assertEqual(set(self.k.KINDS), set(self.old["kinds"]))
        self.assertEqual("current", panels.pin())
        self.assertEqual(self.file.read_text(), json.dumps(self.old))

    def test_drift_and_missing_pin_name_kind_and_do_not_rewrite(self):
        for missing in (False, True):
            actual = json.loads(json.dumps(self.old))
            if missing:
                del actual["kinds"]["cluster"]
            else:
                actual["kinds"]["cluster"]["min/light/svg"] = "changed"
            self.file.write_text(json.dumps(actual))
            with mock.patch.object(panels, "drawing_pins", return_value=self.old), self.assertRaisesRegex(cli.UsageError, "cluster"):
                panels.pin()
            self.assertEqual(actual, json.loads(self.file.read_text()))

    def test_explicit_version_bump(self):
        version = self.k.KIT_VERSION + 1
        fresh = dict(self.old, version=version)
        with mock.patch.object(self.k, "KIT_VERSION", version), mock.patch.object(panels, "drawing_pins", return_value=fresh):
            with self.assertRaises(cli.UsageError):
                panels.pin()
            with mock.patch("os.getcwd", return_value=self.tmp):
                self.assertEqual("updated", panels.pin())
                self.assertEqual("current", panels.pin())
        self.assertEqual(fresh, json.loads(self.file.read_text()))
