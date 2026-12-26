"""T-5286. A rate over every registered fixture project, with explicit project selection."""
import json
import time
from pathlib import Path
from helpers import ForemanTestCase
from sampo import core as c, measure


class RefusalRate(ForemanTestCase):
    def test_rollover_window_and_maximum_use_one_elapsed_window(self):
        self.fm("init")
        p = c.find_project(self.repo)
        other = Path(self.tmp, "second")
        other.mkdir()
        self.fm("init", cwd=str(other))
        q = c.find_project(str(other))
        args = ("measure", "guard-false-refusals", "--window", "2", "--json")
        self.assertEqual(self.fm_json(*args[:-1])["per_day"], 0)
        now = time.time()
        event = "guard_false_refusal"
        ts = c.iso(now - 1.5 * measure.DAY)
        archive = Path(p.dir, "archive", f"ledger-{ts[:7]}.jsonl")
        archive.parent.mkdir(exist_ok=True)
        archive.write_text(json.dumps(dict(ts=ts, event=event, data={"rule": "fixture"})) + "\n")
        c.log_event(p, event, ts=c.iso(now - 300))
        c.log_event(p, event, ts=c.iso(now - 3 * measure.DAY))
        c.log_event(q, event, ts=c.iso(now - 500))
        c.log_event(q, event, ts=c.iso(now + 300))
        c.log_event(q, "guard_block", ts=c.iso(now - 100))
        all_ = self.fm(*args, "--max", "1.5")
        got = json.loads(all_.stdout)
        self.assertEqual((got["per_day"], got["count"], got["projects"]), (1.5, 3, 2))
        self.assertEqual(self.fm(*args, "--max", "1.49", check=False).returncode, 1)
        scoped = json.loads(self.fm("-p", q.slug, *args).stdout)
        self.assertEqual((scoped["per_day"], scoped["projects"]), (.5, 1))
        self.assertEqual(measure.summary(p, args[1], 2, now)["value"], 1)
        self.assertIn("1.5 false refusals per day", self.fm(*args[:-1]).stdout)
