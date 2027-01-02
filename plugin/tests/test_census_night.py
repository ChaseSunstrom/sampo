"""T-5239 (c3 of T-4322, Built means used, done means seen): the census holds the unwired public functions and verbs
(wired.scan_full rows, read by the night census run and never on a hook path), captures at most 10 a run and never a
title twice (an archived one included), saves census.json with this and the previous unwired count, and runs each night
as the census job."""
import contextlib
import io
import json
import os
import shutil
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c, eco
from sampo import night
from sampo import outcomes
from sampo import wired

UNCALLED = "no caller on the default path"


def row(module, name, kind="function", line=10):
    return {"module": module, "name": name, "kind": kind, "file": f"plugin/lib/sampo/{module}.py", "line": line,
            "callers": []}


class NightFamily(unittest.TestCase):  # T-7622: a night job named for its task or model is one census row
    def test_pre_plan_and_model_lesion_names_collapse_to_their_family(self):
        from sampo import outcomes
        self.assertEqual(outcomes._night_name("pre-plan T-5934"), "pre-plan")
        self.assertEqual(outcomes._night_name("model lesion qwen"), "model lesion")
        self.assertEqual(outcomes._night_name("pre-plan"), "pre-plan")
        self.assertEqual(outcomes._night_name("scout"), "scout")
        self.assertEqual(outcomes._night_name("pre-planning notes"), "pre-planning notes")
        self.assertEqual(outcomes._night_name(None), None)


class CensusNight(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def scan(self, rows, skipped=()):
        """Stub the static scan (the one thing that reads the whole plugin): rows and the files it could not read."""
        patcher = mock.patch.object(wired, "scan_full", return_value=(list(rows), list(skipped)))
        self.scan_mock = patcher.start()
        self.addCleanup(patcher.stop)

    def census_run(self, **kw):
        """One `sampo outcomes --census` run in-process (so the scan stub holds), its JSON output parsed."""
        args = SimpleNamespace(census=True, capture=kw.get("capture", False), days=kw.get("days"), silent=False,
                               backfill=False, json=kw.get("json", True))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            outcomes.cmd_probes(args, self.p)
        return json.loads(buf.getvalue()) if args.json else buf.getvalue()

    def census_json(self):
        with open(os.path.join(self.p.dir, "census.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_census_rows_hold_the_unwired_functions_and_verbs(self):
        self.scan([row("outcomes", "lonely_helper"), row("night", "cmd_orphan", kind="cmd", line=40)])
        items = {(i["kind"], i["name"]): i for i in outcomes.census(self.p)}
        self.assertIn(("function", "outcomes.lonely_helper"), items)
        self.assertIn(("verb", "night.cmd_orphan"), items)
        for key in (("function", "outcomes.lonely_helper"), ("verb", "night.cmd_orphan")):
            self.assertEqual(items[key]["flag"], UNCALLED)

    def test_census_saves_census_json_with_this_and_the_previous_unwired_count(self):
        self.scan([row("outcomes", "a"), row("outcomes", "b")])
        outcomes.census(self.p, save=True)
        self.assertEqual(self.census_json()["unwired"], 2)
        self.assertIsNone(self.census_json()["previous"])
        self.scan([row("outcomes", "a"), row("outcomes", "b"), row("outcomes", "c")])
        outcomes.census(self.p, save=True)
        self.assertEqual(self.census_json()["unwired"], 3)
        self.assertEqual(self.census_json()["previous"], 2)

    def test_a_dead_verb_and_its_only_handler_have_one_wiring_request(self):
        handler = dict(row("backlog", "cmd_backlog", kind="cmd"), registered_verb="backlog")
        public = row("cli", "backlog", kind="verb")
        other = row("nested", "cmd_backlog", kind="cmd")
        self.scan([handler, public, other])
        items = outcomes._unwired_items(self.p)
        self.assertEqual(len(items), 3, "preserve both static findings")
        names = [outcomes._census_key(t) for t in outcomes.census_captures(self.p, items)]
        self.assertCountEqual(names, ["Outcome census: verb backlog", "Outcome census: verb nested.cmd_backlog"])
        # The handler alone still deserves a task if its public entry is already reached.
        self.assertEqual(len(outcomes.census_captures(self.p, items[:1])), 1)
        self.fm("capture", outcomes._capture_title(items[0]))
        self.assertFalse(outcomes.census_captures(self.p, items[:2]))

    def test_a_function_an_opt_in_verb_reaches_is_listed_but_asks_for_no_task(self):  # T-15657
        """It works when asked for, so it is no dead code; a verb still asks by its own row. A function nothing reaches is
        dead code and still asks, as does a row whose reach the scan does not say."""
        def reached(reach, *a, **kw):
            return dict(row(*a, **kw), reach=reach)
        self.scan([reached("opt-in", "atlas", "find"), reached("opt-in", "bus", "cmd_lease", kind="cmd"),
                   reached("none", "atlas", "orphan"), reached("none", "bus", "cmd_orphan", kind="cmd"),
                   reached("opt-in", "cli", "page", kind="verb"), row("atlas", "unsaid")])
        items = outcomes._unwired_items(self.p)
        self.assertEqual({i["name"] for i in items}, {"atlas.find", "bus.cmd_lease", "atlas.orphan", "bus.cmd_orphan", "page",
                                                      "atlas.unsaid"}, "the list and its count keep every row")
        self.assertCountEqual([outcomes._census_key(t) for t in outcomes.census_captures(self.p, items)],
                              ["Outcome census: function atlas.orphan", "Outcome census: verb bus.cmd_orphan",
                               "Outcome census: verb page", "Outcome census: function atlas.unsaid"])

    def test_an_opt_in_handler_already_decided_still_speaks_for_its_verb(self):  # T-15657
        self.scan([dict(row("bus", "cmd_lease", kind="cmd"), reach="opt-in", registered_verb="lease"),
                   dict(row("cli", "lease", kind="verb"), reach="opt-in")])
        items = outcomes._unwired_items(self.p)
        self.assertEqual([outcomes._census_key(t) for t in outcomes.census_captures(self.p, items)],
                         ["Outcome census: verb lease"])
        held = [{"key": outcomes._census_key(outcomes._capture_title(items[0]))}]  # T-15386: decided in the record of small findings
        with mock.patch.object(eco, "small_rows", return_value=held):
            self.assertEqual(outcomes.census_captures(self.p, items), [])
        self.fm("capture", outcomes._capture_title(items[0]))  # the handler's own task, filed before opt-in rows were left out
        self.assertEqual(outcomes.census_captures(self.p, items), [])

    def test_opt_in_rows_do_not_use_up_the_ten_a_run(self):  # T-15657
        self.scan([dict(row("atlas", f"a_{i:02d}"), reach="opt-in") for i in range(12)]
                  + [dict(row("zeta", "dead"), reach="none")])
        titles = self.census_run(capture=True)["captured"]  # T-15386: what went on the record
        self.assertTrue(any("function zeta.dead" in t for t in titles), titles)
        self.assertFalse([t for t in titles if "function atlas." in t])
        self.assertEqual(self.census_json()["unwired"], 13)

    def test_a_plain_census_query_writes_no_census_json(self):
        self.scan([row("outcomes", "a")])
        outcomes.census(self.p)
        self.census_run()  # `sampo outcomes --census` without --capture
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, "census.json")))

    def test_a_partial_scan_gives_no_unwired_rows_and_no_census_json(self):
        """Any module the scan could not read (not only cli.py or a seed) leaves its callees looking unwired."""
        for skipped in ({"file": "plugin/lib/sampo/cli.py", "reason": "too big", "seed": False},
                        {"file": "plugin/lib/sampo/headroom.py", "reason": "symlink", "seed": False}):
            self.scan([row("outcomes", "a")], skipped=[skipped])
            items = outcomes.census(self.p, save=True)
            self.assertFalse([i for i in items if i.get("unwired")])
            self.assertFalse(os.path.exists(os.path.join(self.p.dir, "census.json")))

    def test_captures_stay_at_ten_a_run_and_never_repeat_a_title_archived_included(self):
        self.scan([row("outcomes", f"unused_{i:02d}") for i in range(12)])
        # only the unwired rows here: the runtime census's own never-used verbs would share the ten-a-run cap
        patcher = mock.patch.object(outcomes, "_census_items", side_effect=lambda p, days: [])  # a fresh list each call
        patcher.start()
        self.addCleanup(patcher.stop)
        first = self.census_run(capture=True)
        self.assertEqual(len(first["captured"]), 10)
        # the task that points at the record is archived (done or dropped): what the record holds still counts as seen
        briefs = c.load_briefs(self.p)
        archived = os.path.join(self.p.dir, "archive", "2026-01")
        os.makedirs(archived)
        shutil.move(briefs[0].path, os.path.join(archived, os.path.basename(briefs[0].path)))
        second = self.census_run(capture=True)
        self.assertEqual(len(second["captured"]), 2)
        self.assertEqual(self.census_run(capture=True)["captured"], [])
        titles = [row["text"] for row in eco.small_rows(self.p)]
        self.assertEqual(len(titles), len(set(titles)))
        self.assertEqual(sum(UNCALLED in t for t in titles), 12)

    def night_jobs(self, home):
        """night.jobs for this project as Sampo's home (its repo is FOREMAN_HOME) or as another project."""
        env = {"FOREMAN_HOME": self.repo if home else os.path.join(self.tmp, "elsewhere")}
        with mock.patch.dict(os.environ, env), mock.patch("sampo.moonscale._local", return_value=False), \
                mock.patch("sampo.models.claude_on", return_value=False):
            return {name: (argv, usd) for name, argv, usd in night.jobs(self.p)}

    def test_the_night_runs_the_census_job_as_a_free_outcomes_census_capture_at_home(self):
        self.assertIn("census", night.NAMES)
        self.scan([row("outcomes", "a")])
        self.assertEqual(self.night_jobs(home=True)["census"], (["outcomes", "--census", "--capture"], 0.0))

    def test_the_census_job_is_live_code_in_night_jobs_and_the_status_path_runs(self):  # T-9401, folded into T-14105
        """A commented-out census job must fail: the job's line is read from night.jobs' source with its comment lines
        stripped; `sampo status` then runs for this project."""
        import inspect
        live = [x for x in inspect.getsource(night.jobs).splitlines() if not x.lstrip().startswith("#")]
        self.assertTrue(any('("census", ["outcomes", "--census", "--capture"], 0.0)' in x for x in live),
                        "the census job is live code in night.jobs, not a comment")
        self.scan([row("outcomes", "a")])
        self.assertIn("census", self.night_jobs(home=True))
        self.fm("status")  # the status path (cmd_state) runs; a failure raises

    def test_the_census_job_is_only_in_sampos_own_project(self):
        """The scan reads Sampo's modules, so another project's night must not run it."""
        self.assertNotIn("census", self.night_jobs(home=False))

    def test_captures_take_turns_across_kinds_so_one_kind_cannot_starve_the_rest(self):
        self.scan([row("outcomes", f"unused_{i:02d}") for i in range(11)])
        skill = {"kind": "skill", "name": "lonely-skill", "exists": True, "used": 0, "effective": None,
                 "flag": "never used"}
        with mock.patch.object(outcomes, "_census_items", side_effect=lambda p, days: [skill]):
            captured = self.census_run(capture=True)["captured"]
        self.assertEqual(len(captured), 10)
        self.assertTrue(any("skill lonely-skill" in t for t in captured))

    def test_an_item_already_on_the_board_is_not_captured_again_when_its_flag_changes(self):
        self.scan([])  # no unwired rows: only the runtime item under test
        item = {"kind": "skill", "name": "old-skill", "exists": True, "used": 0, "effective": None}
        with mock.patch.object(outcomes, "_census_items", side_effect=lambda p, days: [dict(item)]):
            self.assertEqual(len(self.census_run(capture=True)["captured"]), 1)
        later = dict(item, used=3, effective=0)  # now used, but never effective: a new flag, the same item
        with mock.patch.object(outcomes, "_census_items", side_effect=lambda p, days: [dict(later)]):
            self.assertEqual(self.census_run(capture=True)["captured"], [])

    def test_a_night_job_list_that_raises_leaves_a_could_not_check_row_and_no_capture(self):
        self.scan([])
        with mock.patch.object(night, "jobs", side_effect=RuntimeError("no local model")):
            run = self.census_run(capture=True)
            text = self.census_run(capture=True, json=False)
        row = [i for i in run["items"] if i["kind"] == "night" and i["name"] == "jobs"]
        self.assertEqual(len(row), 1)
        self.assertEqual(row[0]["flag"], "could not check")
        self.assertIn("RuntimeError: no local model", row[0]["unchecked"])
        self.assertFalse([t for t in run["captured"] if "night jobs" in t],"a could-not-check row is never a capture")
        self.assertIn("night jobs: could not check (RuntimeError: no local model)", text)

    def test_the_census_window_is_30_days_and_days_sets_the_header_and_the_title(self):
        self.scan([])
        seen = []
        with mock.patch.object(outcomes, "_census_items", side_effect=lambda p, days: (seen.append(days), [])[1]):
            self.census_run()
            self.census_run(days=7)
        self.assertEqual(seen, [30, 7])
        self.assertIn("last 30 days", self.census_run(json=False))
        self.assertIn("last 7 days", self.census_run(days=7, json=False))
        item = {"kind": "skill", "name": "x", "flag": "never used"}
        self.assertIn("is never used in 30 days", outcomes._capture_title(item))
        self.assertIn("is never used in 7 days", outcomes._capture_title(item, 7))

    def test_a_reached_night_job_is_not_flagged_never_used(self):
        self.scan([])
        jobs = [("pre-plan", ["second", "plan", "T-0002"], 0.0), ("dream", ["dream"], 0.0)]
        with mock.patch.object(night, "jobs", return_value=jobs):
            items = {i["name"]: i for i in outcomes.census(self.p) if i["kind"] == "night"}
        self.assertEqual(items["pre-plan"]["flag"], "")
        self.assertIn("pre-plan", items["pre-plan"].get("reach", ""))
        self.assertEqual(items["dream"]["flag"], "never used")

    def test_a_pre_plan_run_for_one_brief_counts_for_the_pre_plan_step(self):
        # T-13975: the job list offers `pre-plan T-0002` and the ledger ran `pre-plan T-0001`: one step, used once
        self.scan([])
        ran = {"event": "night", "session_id": "s1", "ts": c.now(), "data": {"ran": [{"name": "pre-plan T-0001"}]}}
        jobs = [("pre-plan T-0002", ["second", "plan", "T-0002"], 0.0)]
        with mock.patch.object(night, "jobs", return_value=jobs), \
                mock.patch.object(c, "ledger_events", side_effect=lambda p, kinds, **kw: [ran] if "night" in kinds else []):
            items = outcomes.census(self.p)
            titles = outcomes.census_captures(self.p, items)
        night_items = [i for i in items if i["kind"] == "night"]
        self.assertEqual([(i["name"], i["used"], i["flag"]) for i in night_items if i["name"].startswith("pre-plan")],
                         [("pre-plan", 1, "")])
        self.assertFalse([t for t in titles if "pre-plan" in t])
