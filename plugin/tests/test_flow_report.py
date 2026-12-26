"""The flow report in `sampo digest` (T-5503): request-to-done by stage, tokens and turns per agent type, test runs by
origin, guard blocks by category, tasks made and closed per day; each number shown against the last earlier day's saved
snapshot, one snapshot a day. A scratch project, hand-written ledger events at pinned times and fake transcripts."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import flowreport

DAY1 = "2026-11-20T18:00:00Z"
DAY2 = "2026-11-21T18:00:00Z"


def usage(**kw):
    return {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0, **kw}


class FlowReport(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.cc = os.path.join(self.tmp, "cc")
        self.addCleanup(lambda: os.environ.pop("FOREMAN_NOW", None))

    def ev(self, ts, event, task=None, data=None):
        os.environ["FOREMAN_NOW"] = ts
        try:
            c.log_event(self.p, event, task=task, data=data or {})
        finally:
            os.environ.pop("FOREMAN_NOW", None)

    def lane(self, tid, made, *gaps):
        """One closed task whose stages last `gaps` seconds: wait, build, review, land, close, from `made` (epoch)."""
        t, stamps = made, []
        for g in (0,) + gaps:
            t += g
            stamps.append(c.iso(t))
        names = ("task_new", "focus", "builder_mark", "accepted", "lane_landed", "task_done")
        for name, ts in zip(names, stamps):
            self.ev(ts, name, tid, {"returned": True} if name == "builder_mark" else {})

    def transcript(self, name, *messages, suffix=""):
        from sampo import cost
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.cc}):
            folder = os.path.join(cost.transcripts_dir(self.p.root) + suffix, "subagents")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, name)
        with open(path, "w") as f:
            for i, u in enumerate(messages):
                f.write(json.dumps({"type": "assistant", "timestamp": "2026-11-20T10:00:00.000Z",
                                    "message": {"id": f"{name}-{i}", "usage": u}}) + "\n")
        return path

    def seed(self):
        base = c.parse_ts("2026-11-20T01:00:00Z").timestamp()
        self.lane("T-0001", base, 7200, 3600, 1800, 3600, 600)
        self.lane("T-0002", base, 3600, 7200, 3600, 3600, 1800)
        for sec in ("system", "system", "brief"):
            self.ev("2026-11-20T11:00:00Z", "guard_block", "T-0001", {"category": sec, "detail": "x"})
        self.ev("2026-11-20T11:00:00Z", "check_run", "T-0001", {"results": [{"cmd": "t", "exit": 0, "s": 100.0}]})
        self.ev("2026-11-20T11:30:00Z", "check_run", None, {"train": ["T-0001"], "results": [{"cmd": "t", "exit": 0, "s": 400.0}]})
        self.ev("2026-11-20T11:40:00Z", "ambient_run", "T-0001", {"tests": 2, "exit": 0})
        self.ev("2026-11-20T11:50:00Z", "ship_test", None, {"cmd": "t", "exit": 0, "s": 50.0})
        builder = self.transcript("b.jsonl", usage(input_tokens=100, output_tokens=10), usage(cache_read_input_tokens=1000))
        rev = self.transcript("r.jsonl", usage(output_tokens=20))
        outside = os.path.join(self.tmp, "elsewhere.jsonl")
        with open(outside, "w") as f:
            f.write(json.dumps({"type": "assistant", "message": {"id": "z", "usage": usage(output_tokens=999)}}) + "\n")
        for kind, path in (("sampo:builder", builder), ("sampo:reviewer", rev), ("sampo:reviewer", outside)):
            self.ev("2026-11-20T12:00:00Z", "subagent", "T-0001", {"agent_type": kind, "agent_id": "a", "transcript": path})

    def digest(self, now, *args):
        got = self.fm("digest", *args, env={"FOREMAN_NOW": now, "CLAUDE_CONFIG_DIR": self.cc})
        return got.stdout

    def baseline_lines(self):
        try:
            with open(os.path.join(self.p.dir, "flow-baseline.jsonl")) as f:
                return [x for x in f.read().splitlines() if x.strip()]
        except OSError:
            return []

    def test_daily_line_uses_the_same_stage_scores_as_cost(self):
        self.seed()
        self.assertIn("First passes per task in 24h (sampo cost --stages)", self.digest(DAY1))
        data = json.loads(self.digest(DAY1, "--json"))
        other = self.fm_json("cost", "--stages", env={"FOREMAN_NOW": DAY1})
        self.assertEqual(data["stages_24h"], other["stages"]["1"])
        self.assertEqual(data["stages_24h"]["close"]["first_passes"], 2)

    def test_digest_json_has_flow_sections(self):
        self.seed()
        flow = json.loads(self.digest(DAY1, "--json"))["flow"]
        st = flow["stages"]
        self.assertEqual([st[k]["n"] for k in ("wait", "build", "review", "land", "close")], [2] * 5)
        self.assertEqual([st[k]["median_s"] for k in ("wait", "build", "review", "land", "close")],
                         [5400.0, 5400.0, 2700.0, 3600.0, 1200.0])
        self.assertEqual(flow["agents"]["sampo:builder"], {"runs": 1, "read": 1, "turns": 2, "tokens": 250.0})
        self.assertEqual(flow["agents"]["sampo:reviewer"]["runs"], 2)
        self.assertEqual(flow["agents"]["sampo:reviewer"]["read"], 1)  # the one outside the projects folder is not read
        self.assertEqual(flow["agents"]["sampo:reviewer"]["tokens"], 100.0)
        self.assertEqual(flow["tests"]["train"], {"runs": 1, "seconds": 400.0})
        self.assertEqual(flow["tests"]["task"], {"runs": 1, "seconds": 100.0})
        self.assertEqual(flow["tests"]["ambient"]["runs"], 1)
        self.assertEqual(flow["tests"]["ship"], {"runs": 1, "seconds": 50.0})
        self.assertEqual(flow["guard"], {"system": 2, "brief": 1})
        self.assertEqual(flow["made_closed"], [{"day": "2026-11-20", "made": 2, "closed": 2}])
        self.assertIsNone(flow["baseline"])

    def test_digest_keeps_its_read_limit_and_counts_a_split_reply_once(self):
        from sampo import cost
        path = self.transcript("usage.jsonl")
        with open(path, "w") as f:
            for tokens in (20, 30):
                f.write(json.dumps({"type": "assistant", "message": {"id": 42, "content": 7,
                                    "usage": usage(input_tokens=tokens)}}) + "\n")
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.cc}):
            roots = cost.transcript_roots(cost.project_folders(self.p))
        self.assertEqual(flowreport._read_transcript(path, roots), (1, 30))
        with mock.patch.object(flowreport, "MAX_BYTES", 4):
            self.assertIsNone(flowreport._read_transcript(path, roots))

    def test_agent_medians_include_the_project_family_and_exclude_a_sibling(self):
        paths = [self.transcript(f"agent{i}.jsonl", usage(input_tokens=tokens), suffix=suffix)
                 for i, (suffix, tokens) in enumerate((("", 10), ("-lanes-T-42", 20),
                                                      ("--claude-worktrees-a", 30), ("-lanes-tool", 900)))]
        link = os.path.join(os.path.dirname(paths[0]), "linked.jsonl")
        os.symlink(paths[-1], link)
        for i, path in enumerate([*paths, link]):
            self.ev("2026-11-20T12:00:00Z", "subagent", data={"agent_type": "worker", "agent_id": str(i),
                                                               "transcript": path})
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": DAY1, "CLAUDE_CONFIG_DIR": self.cc}),                 mock.patch("builtins.open", wraps=open) as opened:
            worker = flowreport.compute(self.p, 1)["agents"]["worker"]
        self.assertEqual(worker, {"runs": 5, "read": 3, "turns": 1, "tokens": 20.0})
        self.assertNotIn(paths[-1], [call.args[0] for call in opened.call_args_list])

    def test_baseline_once_a_day_and_delta_shown(self):
        self.seed()
        first = self.digest(DAY1)
        self.assertIn("Flow", first)
        self.assertIn("first snapshot", first)
        self.assertEqual(len(self.baseline_lines()), 1)
        self.digest(DAY1)  # the same day again: nothing new is kept
        self.assertEqual(len(self.baseline_lines()), 1)
        self.ev("2026-11-21T09:00:00Z", "guard_block", "T-0001", {"category": "system", "detail": "y"})
        self.ev("2026-11-21T09:00:00Z", "guard_block", "T-0001", {"category": "core", "detail": "y"})
        second = self.digest(DAY2)
        self.assertIn("system 3 (+1)", second)
        self.assertIn("core 1 (new)", second)
        self.assertIn("against 2026-", second)
        self.assertEqual(len(self.baseline_lines()), 2)
        self.digest(DAY2)
        self.assertEqual(len(self.baseline_lines()), 2)
        again = json.loads(self.digest(DAY2, "--json"))["flow"]
        self.assertEqual(again["baseline"]["guard"]["system"], 2)  # the delta is against the earlier day, not today's own

    def test_biggest_number_first(self):
        self.seed()
        text = self.digest(DAY1)
        self.assertLess(text.index("system 2"), text.index("brief 1"))

    def test_slot_waits_by_day_gate_and_reason(self):  # T-10439: the gated share, and the refusals by reason, from the ledger
        self.seed()
        self.ev("2026-11-20T11:10:00Z", "check_run", "T-0001", {"results": [
            {"cmd": "run.py test_core", "gate": "run.py test_core", "exit": 0, "s": 100.0, "wait_s": 98}]})
        self.ev("2026-11-20T12:00:00Z", "lane_refused", None, {"reason": "host_strain"})
        self.ev("2026-11-20T12:02:00Z", "lane_refused", None, {"reason": "builders_cap"})  # the same episode
        self.ev("2026-11-20T12:05:00Z", "lane_start", "T-0003", {"lane": "x"})
        flow = json.loads(self.digest(DAY1, "--json"))["flow"]
        self.assertEqual(flow["waits"]["2026-11-20"]["gate"]["run.py test_core"], {"wait_s": 98.0, "run_s": 100.0})
        self.assertEqual(flow["waits"]["2026-11-20"]["reason"], {"host_strain": {"wait_s": 300.0, "n": 1}})
        text = self.digest(DAY1)
        self.assertIn("Slot waits", text)
        self.assertIn("98 s of 100 s (98%)", text)
        self.assertIn("host_strain 1 episode(s), 5m", text)

    def test_a_task_with_no_stage_events_is_counted_closed_and_its_stages_unread(self):
        self.ev("2026-11-20T10:00:00Z", "task_done", "T-0007", {})
        flow = json.loads(self.digest(DAY1, "--json"))["flow"]
        self.assertEqual(flow["stages"]["build"]["n"], 0)
        self.assertIsNone(flow["stages"]["build"]["median_s"])
        self.assertEqual(flow["made_closed"], [{"day": "2026-11-20", "made": 0, "closed": 1}])
        self.assertIn("unread", self.digest(DAY1))

    def test_a_damaged_baseline_line_is_skipped_and_never_fails_the_digest(self):
        self.seed()
        self.digest(DAY1)
        with open(os.path.join(self.p.dir, "flow-baseline.jsonl"), "a") as f:
            f.write("not json\n[1,2]\n")
        self.assertIn("system 2", self.digest(DAY2))
        self.assertEqual(flowreport.last_before(self.p, "2026-11-21", 7.0)["day"], "2026-11-20")

    def test_a_different_window_does_not_use_another_windows_snapshot(self):
        self.seed()
        self.digest(DAY1)
        text = self.digest(DAY2, "--days", "3")
        self.assertIn("first snapshot", text)
        self.assertEqual(len(self.baseline_lines()), 2)
