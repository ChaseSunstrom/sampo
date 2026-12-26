"""T-2924 (T-2912's local next-request arm, live replay): the held-out third of the user's own asks is replayed on the
local arm (louhi.replay_forecast(p, local=True)), the cloud is never called, and the night job books the local guess
once beside the newest next-request row. A stubbed local endpoint stands in for the 27B; the live numbers need a run
on a machine with the local model up, which this one is not."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c
from sampo import foresight as fs
from sampo import louhi, models, moonscale

LOCAL = {"name": "local-fake", "base_url": "http://127.0.0.1:1", "model": "m"}
GUESS = '{"type": "FEATURE", "paths": ["report.py"], "words": ["export", "report"]}'


class NextRequestLocal(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        for i in range(6):  # the user's asks: alternating FEATURE / FIX, so the held-out third has a type to guess
            t, ty, sc = (f"Add export {i} to the report", "FEATURE", "report.py") if i % 2 == 0 else \
                        (f"Fix the totals case {i}", "FIX", "totals.py")
            self.fm("task", "new", t, "--type", ty, "--tier", "S", "--ac", "ok :: true", "--step", "s", "--scope", sc)

    def _rows(self):
        try:
            with open(os.path.join(self.p.dir, fs.PREDICTIONS), encoding="utf-8") as f:
                return [json.loads(x) for x in f if x.strip()]
        except OSError:
            return []

    def test_the_held_out_third_is_scored_on_the_local_arm_and_only_the_local_model_is_called(self):
        profiles = []

        def complete(prof, msgs, **kw):
            profiles.append(prof["name"])
            return {"text": GUESS}
        with mock.patch.object(moonscale, "_local", lambda s, purpose=None: LOCAL), mock.patch.object(models, "complete", complete):
            r = louhi.replay_forecast(self.p, local=True)
        self.assertEqual(r["held"], 2)  # the last third of six asks
        self.assertEqual((r["local"]["n"], r["local"]["type_hit"]), (2, 1))
        self.assertEqual(set(profiles), {"local-fake"})  # no cloud call: every guess went to the local profile

    def test_with_no_local_model_up_the_arm_says_not_run_and_asks_nothing(self):
        def never(prof, msgs, **kw):
            raise AssertionError("no model may be asked when the local model is down")
        with mock.patch.object(moonscale, "_local", lambda s, purpose=None: None), mock.patch.object(models, "complete", never):
            r = louhi.replay_forecast(self.p, local=True)
        self.assertEqual(r["local"], "not run")
        self.assertEqual(r["held"], 2)  # the transition replay itself still runs

    def test_the_night_job_books_the_local_guess_once_beside_the_newest_request(self):
        fs.prediction_tick(self.p)  # the structural guess the night job's local row sits beside
        (pred,) = [r for r in self._rows() if r["kind"] == "next-request"]
        with mock.patch.object(moonscale, "_local", lambda s, purpose=None: LOCAL), \
                mock.patch.object(models, "complete", lambda prof, msgs, **kw: {"text": GUESS}):
            fs.local_tick(self.p)
            fs.local_tick(self.p)  # once per prediction: the second run finds the row and asks nothing
        (loc,) = [r for r in self._rows() if r["kind"] == "local"]
        self.assertEqual(loc["id"], pred["id"])
        self.assertEqual(loc["pred"]["type"], "FEATURE")
