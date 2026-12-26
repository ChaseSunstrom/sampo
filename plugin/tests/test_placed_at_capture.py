"""T-5251. One project from rule-only captures through measured adoption and a backend outage."""
# map-links: plugin/lib/sampo/cli.py, plugin/lib/sampo/place.py, plugin/lib/sampo/placebench.py, docs/placement.md
import contextlib
import io
import json
from pathlib import Path
from unittest import mock

from helpers import PLUGIN, SampoTestCase
from sampo import big, cli, core as c, models, place, placebench
from test_place_child import Stub
from test_placebench import RUN, Placebench, placed


class PlacementJourney(SampoTestCase):
    mk, edit, stage, close = Placebench.mk, Placebench.edit, Placebench.stage, Placebench.close

    def capture(self, where, target, request, *args, stub=None):
        stub = stub or Stub()
        with mock.patch.object(models, "decide", stub), mock.patch.object(cli, "_score_new"), \
                mock.patch.object(models, "own_backends", return_value=[dict(local=True, own=True, name="local-a")]), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(cli.main(["-p", self.p.slug, "capture", request, "--tier", "M", *args, "--json"]), 0)
        result = json.loads(output.getvalue())
        event = c.ledger_events(self.p, ["capture"])[-1]
        record = result["placed"]
        self.assertEqual((record["where"], record["target"]), (where, target))
        self.assertEqual((event["task"], event["data"]["placed"]), (result["id"], record))
        brief = c.find_brief(self.p, result["id"])
        log = brief.section("Log")
        self.assertEqual((record["type"]["choice"], record["tier"]["choice"]), (brief.type, brief.tier))
        self.assertIn("placed: " + where, log)
        for field in ("place", "type", "tier"):
            answer = record[field]
            self.assertIn(answer["reason"], log)
            self.assertIn(f"{answer['backend']} {answer['probability']:.0%}", log)
        return brief, record

    def test_all_verdicts_and_fallback_keep_the_evidence_for_their_own_task(self):
        self.fm("init")
        self.p = c.find_project(self.repo)
        title = "Add the parser cache layer"
        host = self.mk(title)
        old = self.mk("Render the settings dialog")
        self.close(old, "2020-01-01T00:00:00Z")
        parent = self.mk("Migrate the calendar renderer to the new panel")
        self.edit(parent, tier="XL")
        self.capture("new", None, "FEATURE: Rotate the archive on Friday")
        _, join = self.capture("join", host, "FIX: " + title)
        self.assertIn(join["step"], [s.text for s in c.find_brief(self.p, host).steps()])
        merge, _ = self.capture("merge", host, "FEATURE: " + title, "--anyway")
        self.assertIn(merge.status, c.OPEN)
        self.capture("duplicate", old, "FEATURE: Render the settings dialog")

        # A saved local exam plus resolved historical decisions. Neither live() nor score() is stubbed.
        Placebench.plant_run(self, RUN, backend="local-a")
        for n in range(max(12, models.LIVE_MIN)):
            tid = f"T-{800+n:04d}"
            b = c.Brief.new(tid, f"Historical issue {n}", "FIX", "S", status="done")
            c.save_brief(self.p, b)
            c.log_event(self.p, "capture", task=tid, data={"placed": placed(tid, b.title, "merge", "new")})
        self.assertEqual(placebench.adopt(self.p, RUN)[0], "live")
        child, record = self.capture("child", parent, "FIX: Migrate the calendar renderer to the new panel",
                                     stub=Stub("child"))
        self.assertEqual(record["backend"], "local-a")
        self.assertIn(child.id, big.folded(c.find_brief(self.p, parent)))
        down = Stub(fail=True)
        _, fallback = self.capture("merge", host, "FEATURE: " + title, "--anyway", stub=down)
        self.assertTrue(down.calls)
        self.assertEqual(fallback["backend"], "rule")

    def test_placement_reference_names_the_real_verdicts_and_evidence(self):
        text = (Path(PLUGIN).parent / "docs/placement.md").read_text()
        for key in (*place.WHERE, "type", "tier", "new", "place", "step", "next", "choice", "where", "target",
                    "rule", "model", "cleared", "backend", "probability", "reason", "placebench.adopt"):
            self.assertIn(f"`{key}`", text)
