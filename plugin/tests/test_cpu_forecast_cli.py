"""Forecast is an offline report. Sampling the current scope keeps its original window."""
import json
import time

from helpers import ForemanTestCase
from sampo import cli
from test_cpu_forecast import seed


class ForecastCli(ForemanTestCase):
    def call(self, *args):
        return self.fm("cpu", "forecast", *args, check=False, env={"FOREMAN_STATE": self.tmp})

    def test_json_bars_and_clipped_text(self):
        seed(self.tmp, int(time.time()) - 10)
        p = self.call("--agents", "100", "--max", "0", "--hours", "5", "--json")
        self.assertEqual(p.returncode, 1, p.stderr)
        got = json.loads(p.stdout)
        self.assertEqual(got["agents"], 100)
        self.assertEqual(got["lines"][0]["line"], "test_run")
        self.assertTrue(got["clipped"])
        self.assertGreater(got["pct"], 0)
        q = self.call("--agents", "50", "--max", "10")
        self.assertEqual(q.returncode, 0, q.stderr)
        for word in ("test_run", "50 agents", "total", "clipped", "estimate", "allowance"):
            self.assertIn(word, q.stdout)

    def test_empty_invalid_and_show(self):
        self.assertEqual(self.call("--max", "100").returncode, 1)
        for opt, v in (("--agents", "0"), ("--hours", "nan"), ("--max", "-1")):
            p = self.call(opt, v)
            self.assertEqual(p.returncode, 1)
            self.assertIn(opt, p.stderr)
        args = cli.build_parser().parse_args(["cpu", "show", "--window", ".025"])
        self.assertEqual(args.window, .025)
