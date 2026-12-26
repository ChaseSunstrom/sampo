"""Moons alias actions must use the existing store readers and the supplied budget flags."""
import json
import os
from types import SimpleNamespace
from unittest import mock

import test_moons_scale as T
from sampo import cli, moondraw, moonground, moonheld, rune


class Verbs(T._Moons):
    def test_cli_under_a_fill_lock(self):
        with self.ms.store_lock(self.p):
            r = self.fm("moons", "grow", "--keep", "1", "--hours", "1", "--local-only", check=False)
            self.assertEqual(r.returncode, self.ms.BUSY_EXIT)
            ground = self.fm_json("moons", "ground")
            sample = self.fm_json("moons", "held", "--sample", "0", "--local-only")
            draw = self.fm_json("moons", "draw", "--gen", "7", "--max", "1", "--dry-run")
        self.assertEqual((ground["kept"], sample["sample"], draw["draws"]), (0, 0, []))
        self.assertEqual((draw["gen"], draw["dry_run"]), (7, True))
        for verb in (["ground"], ["held", "--sample", "0", "--local-only"], ["draw", "--gen", "2", "--dry-run"]):
            self.assertEqual(len(self.fm("moons", *verb).stdout.strip().splitlines()), 1)

    def test_funnel_counts_and_input_validation(self):
        self.assertNotEqual(self.fm("moons", "draw", "--dry-run", check=False).returncode, 0)
        self.assertNotEqual(self.fm("moons", "held", "--sample", "-1", "--local-only", check=False).returncode, 0)
        self.assertNotEqual(self.fm("moons", "grow", "--dry-run", "--local-only", check=False).returncode, 0)
        os.makedirs(self.ms._dir(self.p), exist_ok=True)
        self.c.append_line(moonheld._path(self.p), json.dumps({"id": "M-1", "held": True, "held_n": 1, "sample": 2}))
        self.c.append_line(moonground._path(self.p), json.dumps({"id": "M-1", "state": "new"}))
        status = self.fm_json("moons", "funnel", "--status")
        self.assertEqual((status["grounded"], status["held"], status["sample"]), (1, 1, 2))

    def test_catalogue_status_stays_read_only_and_cannot_trigger_a_writer(self):
        self.assertEqual(self.fm_json("moons", "--status"), self.fm_json("moons", "status"))
        for verb in (["ground"], ["held"], ["draw", "--gen", "7"]):
            self.assertNotEqual(self.fm("moons", *verb, "--status", check=False).returncode, 0)
        self.assertFalse(os.path.exists(moonground._path(self.p)))
        self.assertFalse(os.path.exists(moonheld._path(self.p)))

    def test_exact_limits_reach_functions(self):
        args = SimpleNamespace(action="moonshot", tower=None, path="held", sample=5, local_only=True, dry_run=False,
                               gen=None, status=False, max=None, per_kind=None)
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(cli, "out"), \
                mock.patch.object(moonheld, "held", return_value={"sample": 0, "error": ""}) as held, \
                mock.patch.object(moondraw, "draw", return_value={"draws": []}) as draw:
            rune.cmd_genesis(args)
            held.assert_called_once_with(self.p, 5, local_only=True)
            args.path, args.gen, args.max, args.dry_run, args.sample = "draw", 4, 2, True, None
            rune.cmd_genesis(args)
            draw.assert_called_once_with(self.p, 4, 2, dry_run=True)
