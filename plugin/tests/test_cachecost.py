"""T-5484: what the whole suite costs. cachecost.py reads the run cache (read only) and lists the classes whose record
holds "*" (the whole tree: every change reruns them) with their CPU s and the cause run.py recorded for them; the
suite's CPU s and its whole-tree share come from the same records. The cut classes keep a file list and still rerun
when a file they read changes."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import cachecost  # noqa: E402
import run  # noqa: E402
import helpers  # noqa: E402,F401


def fake_cache(folder, classes, why=None):
    """A cache file as run.save_cache writes it: classes {id: [[digest, tests, [paths], [cpu s, jobs]?], ...]}."""
    paths = sorted({p for recs in classes.values() for r in recs for p in r[2]})
    index = {p: i for i, p in enumerate(paths)}
    body = {"gen": 1, "paths": paths, "classes": {
        c: [[r[0], r[1], [index[p] for p in r[2]], *r[3:]] for r in recs] for c, recs in classes.items()}}
    if why:
        body["why"] = why
    path = os.path.join(folder, "cache.json")
    with open(path, "w") as f:
        json.dump(body, f)
    return path


class Wholes(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.mkdtemp(prefix="cachecost-")
        self.addCleanup(shutil.rmtree, self._tmp, True)

    def test_wholes_listed_with_cause(self):
        path = fake_cache(self._tmp, {
            "test_a.Whole": [["d1", 3, ["*", "plugin/x.py"], [12.5, 1]]],
            "test_b.Narrow": [["d2", 4, ["plugin/y.py", "plugin/z.py"], [30.0, 1]]],
            "test_c.Costly": [["d3", 2, ["*"], [40.0, 2]]],
        }, why={"test_a.Whole": "git git status --porcelain", "test_c.Costly": "browser"})
        rows = cachecost.wholes(path)
        self.assertEqual([r["class"] for r in rows], ["test_c.Costly", "test_a.Whole"], rows)  # by CPU s, costliest first
        self.assertEqual(rows[0]["cpu"], 40.0)
        self.assertEqual(rows[0]["cause"], "browser")
        self.assertEqual(rows[1]["cpu"], 12.5)
        self.assertEqual(rows[1]["cause"], "git git status --porcelain")
        self.assertNotIn("test_b.Narrow", [r["class"] for r in rows])

    def test_a_record_without_a_cause_says_so(self):
        path = fake_cache(self._tmp, {"test_a.Whole": [["d1", 3, ["*"], [1.0, 1]]]})
        rows = cachecost.wholes(path)
        self.assertEqual(rows[0]["cause"], cachecost.UNRECORDED)

    def test_report_counts_match_cache(self):
        path = fake_cache(self._tmp, {
            "test_a.Whole": [["d1", 3, ["*", "plugin/x.py"], [12.5, 1]]],
            "test_b.Narrow": [["d2", 4, ["plugin/y.py"], [30.0, 1]], ["old", 9, ["*"], [99.0, 1]]],
            "test_c.Unmeasured": [["d3", 2, ["plugin/w.py"]]],
        }, why={"test_a.Whole": "git git status --porcelain"})
        s = cachecost.summary(path)
        self.assertEqual(s["classes"], 3)  # the newest record of each class counts, the older one does not
        self.assertEqual(s["whole"], 1)
        self.assertEqual(s["tests"], 3 + 4 + 2)
        self.assertEqual(s["whole_tests"], 3)
        self.assertAlmostEqual(s["cpu"], 42.5)  # the classes' newest CPU s, the unmeasured one adds none
        self.assertAlmostEqual(s["whole_cpu"], 12.5)
        text = cachecost.report(path)
        self.assertIn("1 of 3 classes", text)
        self.assertIn("test_a.Whole", text)
        self.assertNotIn("test_b.Narrow", text)
        self.assertRegex(text, r"\d+\.\d s\s+1 classes\s+git\n")  # grouped by the cause's first word
        self.assertRegex(text, r"\d+\.\d s\s+3 tests  test_a\.Whole  \[git git status --porcelain\]\n")


class Cause(unittest.TestCase):
    """run.py keeps the cause of each whole-tree record beside the records, so the report can say why it reruns."""

    def setUp(self):
        self._tmp = tempfile.mkdtemp(prefix="cachecost-")
        self.addCleanup(shutil.rmtree, self._tmp, True)

    def test_a_cause_is_the_first_whole_line_of_the_runs_cover(self):
        self.assertEqual(run.why_of(["f plugin/x.py\n* git git status --porcelain\n* browser chrome\n", None]),
                         "git git status --porcelain")
        self.assertIsNone(run.why_of(["f plugin/x.py\n", None]))
        self.assertEqual(len(run.why_of(["* " + "x" * 300])), 120)

    def test_causes_go_only_to_the_whole_tree_records(self):
        cov = {"test_a.Whole": ["* browser chrome"], "test_b.Narrow": ["* browser chrome"]}
        new = {"test_a.Whole": ["d", 1, ["*"]], "test_b.Narrow": ["d", 1, ["plugin/y.py"]]}
        self.assertEqual(run.causes(cov, new), {"test_a.Whole": "browser chrome"})

    def test_cut_class_keeps_narrow_record(self):
        # T-5484: a class whose only blind read is a HEAD of a repo the test built in the temp folder is not whole-tree
        repo = os.path.join(self._tmp, "repo")
        os.makedirs(os.path.join(repo, "plugin"))
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        with open(os.path.join(repo, "plugin", "x.py"), "w") as f:
            f.write("X = 1\n")
        tmp = os.path.join(self._tmp, "tmp")  # the temp folder: the test's own repo sits in a class's fmtest- folder of it
        scratch = os.path.join(tmp, "fmtest-5484-run", "scratch-repo")  # its HEAD is the blind read
        os.makedirs(scratch)
        subprocess.run(["git", "init", "-q"], cwd=scratch, check=True)
        texts = [f"f {os.path.join(repo, 'plugin', 'x.py')}\n", f"h {scratch}\0HEAD"]
        with mock.patch.object(tempfile, "gettempdir", return_value=tmp):
            got = run.run_paths(set(), texts, os.path.realpath(repo), {"plugin/x.py": "blob"}, None)
        self.assertNotIn("*", got, got)
        self.assertEqual(got, {"plugin/x.py"})

    def test_save_keeps_the_cause_beside_its_record(self):
        path = os.path.join(self._tmp, "run-cache.json")
        run.save_cache(path, {"test_a.Whole": ["d1", 3, ["*"], [1.0, 1]], "test_b.Narrow": ["d2", 2, ["plugin/y.py"]]},
                       0, {"test_a.Whole": "browser"})
        self.assertEqual(run.load_why(path), {"test_a.Whole": "browser"})
        self.assertEqual(run.load_cache(path)[1]["test_a.Whole"][0][0], "d1")  # the records load as before
        run.save_cache(path, {"test_c.Other": ["d3", 1, ["plugin/w.py"]]}, 0)
        self.assertEqual(run.load_why(path), {"test_a.Whole": "browser"}, "a save with no cause keeps the others'")
        run.save_cache(path, {"test_a.Whole": ["d4", 3, ["plugin/x.py"], [2.0, 1]]}, 0)
        self.assertEqual(run.load_why(path), {}, "a replaced record with no cause drops its old cause")


class Origins(unittest.TestCase):
    """T-6050: the CPU log by origin: the cache-miss share (tests run over tests run plus cached), CPU s per run, and
    CPU s per confirmed landing. Gate results are a separate worktree diagnostic."""

    def rows(self):
        return [
            {"t": 1.0, "origin": "builder", "cpu_s": 10.0, "saved_cpu_s": 2.0, "ran": 3, "cached": 1, "ok": True,
             "worktree": "/w/A"},
            {"t": 2.0, "origin": "land", "cpu_s": 30.0, "saved_cpu_s": 0.0, "ran": 5, "cached": 5, "ok": True,
             "worktree": "/w/A"},
            {"t": 3.0, "origin": "land", "cpu_s": 20.0, "saved_cpu_s": 0.0, "ran": 0, "cached": 0, "ok": False,
             "worktree": "/w/B"},
            {"t": 4.0, "origin": "builder", "cpu_s": 5.0, "saved_cpu_s": 0.0, "ran": 1, "cached": 0, "ok": True,
             "worktree": "/w/B"},
        ]

    def test_share_and_per_run_by_origin(self):
        got = cachecost.origins(self.rows())
        self.assertEqual(set(got), {"builder", "land"})
        self.assertEqual(got["builder"]["runs"], 2)
        self.assertAlmostEqual(got["builder"]["cpu_s"], 15.0)
        self.assertAlmostEqual(got["builder"]["saved_cpu_s"], 2.0)
        self.assertEqual((got["builder"]["ran"], got["builder"]["cached"]), (4, 1))
        self.assertAlmostEqual(got["builder"]["miss_share"], 0.8)
        self.assertAlmostEqual(got["builder"]["cpu_s_per_run"], 7.5)
        self.assertAlmostEqual(got["land"]["miss_share"], 0.5)

    def test_no_tests_means_no_share(self):
        got = cachecost.origins([{"origin": "ship", "cpu_s": 1.0}])
        self.assertIsNone(got["ship"]["miss_share"])

    def test_origins_use_merges_and_count_cpu_even_when_the_land_gate_failed(self):
        from sampo import cost
        trunk = [(["T-1", "T-2"], "2025-01-02"), (["T-1"], "2025-01-02")]
        with mock.patch.object(cost, "_trunk_merges", return_value=(trunk, [])) as merges:
            doc = cachecost.origin_report(self.rows(), project=object())
        merges.assert_called_once()
        self.assertEqual(doc["per_landed_lane"]["source"], "git")
        self.assertEqual(doc["per_landed_lane"]["lanes"], 2)
        self.assertEqual(doc["per_landed_lane"]["cpu_s_per_lane"], 32.5)
        self.assertEqual(doc["passed_land_worktrees"]["worktrees"], 1)

    def test_missing_git_uses_unique_ledger_tasks_and_no_proof_means_no_denominator(self):
        from sampo import core as c, cost
        with mock.patch.object(cost, "_trunk_merges", return_value=None), \
                mock.patch.object(c, "ledger_events", return_value=[
                    {"task": "T-1,T-2,T-1"}, {"data": {"tasks": ["T-2", "T-3"]}}, {"task": "unknown"}]):
            got = cachecost.landed_lanes(self.rows(), project=object())
        self.assertEqual((got["source"], got["lanes"], got["cpu_s_per_lane"]), ("ledger", 3, 21.7))
        self.assertIsNone(cachecost.landed_lanes(self.rows())["cpu_s_per_lane"])

    def test_origins_json_identifies_a_successful_gate_with_no_merge(self):
        from sampo import core, cost
        with mock.patch.object(run, "read_cpu_log", return_value=self.rows()), \
                mock.patch.object(core, "find_project", return_value=object()), \
                mock.patch.object(cost, "_trunk_merges", return_value=([], [])):
            doc = json.loads(cachecost.origins_json())
        self.assertEqual(doc["passed_land_worktrees"]["worktrees"], 1)
        self.assertEqual(doc["per_landed_lane"]["lanes"], 0)
        self.assertIsNone(doc["per_landed_lane"]["cpu_s_per_lane"])

    def test_gate_diagnostic_counts_only_worktrees_that_passed(self):
        got = cachecost.passed_land_worktrees(self.rows())
        self.assertEqual(got["worktrees"], 1, "B's land row is not ok, so only A passed")
        self.assertAlmostEqual(got["cpu_s_per_worktree"], 40.0, msg="A's rows: builder 10 + land 30")

    def test_a_row_with_no_worktree_is_no_lane(self):
        got = cachecost.passed_land_worktrees([{"t": 1.0, "origin": "land", "ok": True, "cpu_s": 5.0},
                                      {"t": 2.0, "origin": "verify", "worktree": None, "cpu_s": 7.0}])
        self.assertEqual(got["worktrees"], 0, "a land row without a worktree must not become a lane called 'None'")
        self.assertIsNone(got["cpu_s_per_worktree"])

    def test_measurement_document_names_the_window_and_the_log(self):
        doc = cachecost.origin_report(self.rows())
        self.assertEqual(doc["rows"], 4)
        self.assertEqual(doc["window"], [1.0, 4.0])
        self.assertIn("by_origin", doc)
        self.assertIn("per_landed_lane", doc)

    def test_origins_json_prints_the_report_of_this_repos_cpu_log(self):
        # T-6050: `cachecost.py --origins` crashed with a NameError (json was never imported), so the measurement
        # could not be re-run from trunk; the JSON text must parse and carry the same report
        with mock.patch.object(run, "read_cpu_log", return_value=self.rows()):
            text = cachecost.origins_json()
        doc = json.loads(text)
        self.assertEqual(doc["rows"], 4)
        self.assertIn("builder", doc["by_origin"])


class Builders(unittest.TestCase):
    """T-6052: how much of a builder's tokens come before its first edit (exploration), under three token definitions."""

    def setUp(self):
        self._tmp = tempfile.mkdtemp(prefix="cachecost-")
        self.addCleanup(shutil.rmtree, self._tmp, True)

    def transcript(self, name, agent_type, lines):
        sub = os.path.join(self._tmp, "proj", "sess", "subagents")
        os.makedirs(sub, exist_ok=True)
        base = os.path.join(sub, name)
        with open(base + ".meta.json", "w") as f:
            json.dump({"agentType": agent_type}, f)
        with open(base + ".jsonl", "w") as f:
            for line in lines:
                f.write(line + "\n")

    @staticmethod
    def turn(mid, tools, usage):
        content = [{"type": "tool_use", "name": n} for n in tools] or [{"type": "text", "text": "..."}]
        return json.dumps({"type": "assistant", "message": {"id": mid, "content": content, "usage": usage}})

    @staticmethod
    def usage(i, c, r, o):
        return {"input_tokens": i, "cache_creation_input_tokens": c, "cache_read_input_tokens": r, "output_tokens": o}

    def test_builder_command_emits_json_for_an_empty_directory(self):
        raw = subprocess.check_output([sys.executable, cachecost.__file__, "--builders", self._tmp], text=True)
        self.assertEqual(json.loads(raw)["builders"], 0)

    def test_exploration_is_the_tokens_before_the_first_edit(self):
        self.transcript("b1", "sampo:builder", [
            self.turn("m1", ["Read"], self.usage(10, 20, 30, 5)),
            self.turn("m2", ["Grep"], self.usage(10, 0, 100, 5)),
            json.dumps({"type": "user", "message": {"content": "tool result"}}),
            self.turn("m2", ["Glob"], self.usage(10, 0, 100, 5)),  # the same message's second block: counted once
            "not json {",
            self.turn("m3", ["Edit"], self.usage(1, 2, 3, 4)),
            self.turn("m4", ["Bash"], self.usage(7, 0, 0, 7)),  # after the first edit: in the total only
        ])
        got = cachecost.builder_exploration(self._tmp)
        self.assertEqual((got["builders"], got["with_edit"], got["without_edit"]), (1, 1, 0))
        all_ = got["definitions"]["all"]
        self.assertEqual(all_["median_exploration"], 180)  # m1 + m2 = 65 + 115
        self.assertEqual(all_["median_total"], 180 + 10 + 14)
        self.assertAlmostEqual(all_["median_share"], round(180 / 204, 4), places=4)
        self.assertAlmostEqual(got["definitions"]["uncached"]["median_share"], round(50 / (50 + 7 + 14), 4), places=4)
        self.assertAlmostEqual(got["definitions"]["fresh"]["median_share"], round(30 / (30 + 5 + 14), 4), places=4)

    def test_only_builders_count_and_a_builder_with_no_edit_is_left_out_of_shares(self):
        self.transcript("r1", "sampo:reviewer", [self.turn("x1", ["Edit"], self.usage(1, 1, 1, 1))])
        self.transcript("b2", "sampo:builder", [self.turn("y1", ["Read"], self.usage(5, 0, 0, 5))])
        got = cachecost.builder_exploration(self._tmp)
        self.assertEqual((got["builders"], got["with_edit"], got["without_edit"]), (1, 0, 1))
        self.assertIsNone(got["definitions"]["all"]["median_share"])


class Robust(unittest.TestCase):
    """T-6837 review: a torn field counts as 0 (the report still runs), and a mistyped flag is refused."""

    def test_a_non_numeric_field_counts_as_zero(self):
        rows = [{"origin": "builder", "cpu_s": "x", "ran": "y", "cached": 2, "worktree": "w"}]
        got = cachecost.origins(rows)
        self.assertEqual(got["builder"]["cpu_s"], 0.0)
        self.assertEqual(got["builder"]["ran"], 0)
        self.assertEqual(got["builder"]["cached"], 2)

    def test_a_mistyped_flag_is_not_read_as_a_cache_path(self):
        import subprocess
        import sys
        here = os.path.dirname(os.path.abspath(__file__))
        r = subprocess.run([sys.executable, os.path.join(here, "cachecost.py"), "--origin"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("--origins", r.stderr)


class ClassCostRecord(unittest.TestCase):
    def test_one_cache_decision_per_class_but_every_split_and_retry_costs_cpu(self):
        owner = run._owner_of({"test_a.Split": [], "test_b.Cold": [], "test_c.Sample": [], "test_d.Force": []})
        attempts = [("test_a.Split.first", 1.25, {}), ("test_a.Split.second", 0.5, {}),
                    ("test_a.Split.second", 1.5, {}), ("test_b.Cold", None, {}),
                    ("test_c.Sample", 0.25, {}), ("test_d.Force", 2., {})]
        with mock.patch.object(run, "ATTEMPTS", attempts), mock.patch.object(run, "REMOTE_RAN", {"test_a.Split.worker"}):
            got = run.class_costs(owner, {"test_e.Skip": 4}, {"test_f.Join": 9},
                                  {"test_a.Split": ["older"], "test_g.Stopped": ["older"]},
                                  {"test_c.Sample", "test_d.Force"}, {"test_c.Sample"})
        self.assertEqual(got, {"test_a.Split": ["changed", 3.25, 3, 0, 1], "test_b.Cold": ["cold", 0., 1, 1, 0],
                               "test_c.Sample": ["sampled", 0.25, 1, 0, 0], "test_d.Force": ["forced", 2., 1, 0, 0],
                               "test_e.Skip": ["hit", 0., 0, 0, 0], "test_f.Join": ["joined", 0., 0, 0, 0]})

    def test_no_lookup_and_unreadable_cpu_do_not_suggest_a_miss_or_a_free_run(self):
        with mock.patch.object(run, "ATTEMPTS", [("test_a.A", x, {}) for x in (float("inf"), -2, 0)]), \
                mock.patch.object(run, "REMOTE_RAN", set()):
            got = run.class_costs(lambda j: j, {}, {}, None, {}, set())
        self.assertEqual(got, {"test_a.A": ["bypass", 0., 3, 2, 0]})

    def test_optional_cost_file_follows_the_run_without_entering_the_green_record(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, XDG_CACHE_HOME=tmp), \
                mock.patch.object(run, "KEEP_RUNS", 1):
            folder = run.runs_dir(tmp)
            old = {"origin": "verify", "t": 1, "ok": False}
            cost = {"test_a.B": ["cold", 0.01, 1, 0, 0]}
            run.record_run(tmp, old, costs=cost)
            self.assertEqual(run.last_record(tmp), old)
            name, = [x for x in os.listdir(folder) if run.RUN_NAME.fullmatch(x)]
            side = os.path.join(folder, name + ".classes")
            with open(side) as f:
                self.assertEqual(json.load(f), {"t": 1, "origin": "verify", "classes": cost})
            extra = os.path.join(folder, "notes.json.classes")
            open(extra, "w").close()
            orphan = os.path.join(folder, "00000000000000000001-42.json.classes")
            open(orphan, "w").close()  # an older runner pruned the paired JSON
            for path in (extra, orphan):
                os.utime(path, (0, 0))
            run.record_run(tmp, {"t": 2, "ok": True})
            self.assertFalse(os.path.exists(side))
            self.assertFalse(os.path.exists(orphan))
            self.assertTrue(os.path.isfile(extra))
            self.assertTrue(run.last_record(tmp)["ok"])

    def test_a_cost_write_failure_never_loses_the_result_or_emits_a_partial_success(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, XDG_CACHE_HOME=tmp):
            row = {"origin": "land", "t": 4, "ok": False}
            write = run._write_json

            def broken(path, obj):
                if path.endswith(".classes"):
                    raise OSError("cost file unavailable")
                write(path, obj)

            with mock.patch.object(run, "_write_json", side_effect=broken):
                run.record_run(tmp, row, costs={"test_a.B": ["cold", 1, 1, 0, 0]})
            self.assertEqual(run.last_record(tmp), row)
            self.assertEqual(len(os.listdir(run.runs_dir(tmp))), 1)


class ClassCosts(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        env = mock.patch.dict(os.environ, XDG_CACHE_HOME=self.root)
        env.start()
        self.addCleanup(env.stop)
        self.folder = run.runs_dir(self.root)
        self.seq = 0

    def save(self, origin, costs=None):
        self.seq += 1
        run.record_run(self.root, {"t": self.seq, "origin": origin, "cpu_s": 10, "ok": False}, costs=costs)

    def test_split_retries_keep_counted_processes_separate_from_unmeasured_and_remote_jobs(self):
        cid = "test_x.Split"
        owners = run._owner_of({cid: []})
        counts = dict.fromkeys(run.SPAWN_KINDS, 0)
        attempts = [(cid + ".first", 1., dict(counts, git=4, fm=1)),
                    (cid + ".first", 1., dict(counts, git=2, fm=1)),
                    (cid + ".other", 1., {})]
        with mock.patch.object(run, "ATTEMPTS", attempts), mock.patch.object(run, "REMOTE_RAN", {cid + ".remote"}):
            rows = run.class_costs(owners, {}, {}, None, {}, set())
            starts = run.class_spawns(owners)
        self.assertEqual(rows[cid], ["bypass", 3., 3, 0, 1])
        run.record_run(self.root, {"t": 1, "origin": "land"}, costs=rows, starts=starts)
        self.save("land", {cid: ["cold", 2., 1, 0, 0]})
        group = cachecost.class_report(self.folder)["by_origin"]["land"]
        for row in (group["classes"][cid], group["totals"]):
            self.assertEqual(row["spawn_attempts"], 2)
            self.assertEqual(row["spawns"], dict(counts, git=6, fm=2))
            self.assertEqual(row["attempts"], 4)
            self.assertEqual(row["remote_jobs"], 1)
        self.assertEqual(group["top_spawns"][0], {"class": cid, "starts": 8})

    def test_invalid_spawn_rows_cannot_distort_cpu_or_invent_process_receipts(self):
        cid = "test_x.Cold"
        for n, invalid in enumerate(([1, True, 0, 0, 0, 0, 0], [2, 1, 1, 1, 1, 1, 1],
                                     [1, -1, 0, 0, 0, 0, 0], "bad", [1, 100])):
            run.record_run(self.root, {"t": n+1, "origin": "land"}, costs={cid: ["cold", 3., 1, 0, 0]},
                           starts={cid: invalid})
        group = cachecost.class_report(self.folder)["by_origin"]["land"]
        self.assertEqual(group["classes"][cid]["cpu_s"], 15.)
        self.assertNotIn("spawns", group["totals"])
        self.assertNotIn("top_spawns", group)

    def test_same_class_keeps_origins_and_only_eligible_lookups_supply_the_miss_share(self):
        name = "test_a.Split"
        for kind in ("cold", "changed", "forced", "sampled", "bypass"):
            self.save("verify", {name: [kind, 1.25, 2, 0, 0]})
        for kind in ("joined", "hit"):
            self.save("verify", {name: [kind, 0, 0, 0, 0]})
        self.save("verify")
        self.save("builder", {name: ["cold", 0, 1, 1, 0]})
        self.save("land", {name: ["cold", 2.25, 1, 0, 1]})
        self.save("ship", {name: ["bypass", 3., 1, 0, 0]})
        doc = cachecost.class_report(self.folder)
        self.assertEqual(doc["window"], [1, 11])
        self.assertEqual(doc["covered_window"], [1, 11])
        by = doc["by_origin"]
        self.assertEqual((by["verify"]["runs"], by["verify"]["covered_runs"]), (8, 7))
        entry = by["verify"]["classes"][name]
        self.assertEqual((entry["misses"], entry["miss_share"]), (2, 0.4))
        self.assertEqual((entry["cpu_s"], entry["miss_cpu_s"], entry["attempts"]), (6.25, 2.5, 10))
        self.assertEqual(by["verify"]["totals"], entry)
        self.assertEqual(by["builder"]["classes"][name]["missing_cpu"], 1)
        self.assertIsNone(by["builder"]["classes"][name]["cpu_s"])
        self.assertIsNone(by["builder"]["classes"][name]["miss_cpu_s"])
        self.assertEqual(by["land"]["classes"][name]["remote_jobs"], 1)
        self.assertIsNone(by["ship"]["classes"][name]["miss_share"])

    def test_torn_unpaired_and_legacy_records_supply_no_fake_class_costs(self):
        self.save("verify")
        self.save("probe")
        self.save("land")
        self.save(None)
        paths = [os.path.join(self.folder, n) for n in sorted(os.listdir(self.folder)) if run.RUN_NAME.fullmatch(n)]
        with open(paths[0] + ".classes", "w") as f:
            f.write('{"t":1')
        with open(paths[1] + ".classes", "w") as f:
            json.dump({"t": 1, "origin": "probe", "classes": {"test_a.A": ["cold", 2.3, 1, 0, 0]}}, f)
        with open(paths[2] + ".classes", "w") as f:
            json.dump({"t": 3, "origin": "land", "classes": {"test_a.B": ["hit", 0, 0, 0, 0],
                       "test_a.A": ["cold", float("nan"), 1, 0, 0]}}, f)
        got = cachecost.class_report(self.folder)
        self.assertEqual(set(got["by_origin"]), {"verify", "probe", "land", "unknown"})
        self.assertIsNone(got["covered_window"])
        for origin in got["by_origin"].values():
            self.assertEqual(origin["covered_runs"], 0)
            self.assertEqual(origin["classes"], {})
            self.assertIsNone(origin["totals"])

    def test_cli_is_read_only_costliest_first_and_keeps_more_than_sixty_four_hits(self):
        rows = {f"test_x.X{i}": ["hit", 0, 0, 0, 0] for i in range(70)}
        self.save("builder", {**rows, "test_y.Costly": ["cold", 9.75, 1, 0, 0]})
        before = sorted(os.listdir(self.folder))
        output = subprocess.check_output([sys.executable, cachecost.__file__, "--classes", self.folder])
        self.assertEqual(before, sorted(os.listdir(self.folder)))
        by = json.loads(output)["by_origin"]["builder"]
        self.assertEqual(next(iter(by["classes"])), "test_y.Costly")
        self.assertEqual((len(by["classes"]), by["totals"]["hit"]), (71, 70))
        self.assertEqual(by["totals"]["miss_cpu_s"], 9.75)
        self.assertNotIn(os.fsencode(self.root), output)

    def test_absent_telemetry_and_a_symlink_do_not_become_evidence(self):
        self.assertEqual(cachecost.class_report(self.folder)["by_origin"], {})
        self.save("land")
        path, = [os.path.join(self.folder, n) for n in os.listdir(self.folder)]
        other = os.path.join(self.root, "elsewhere")
        with open(other, "w") as f:
            json.dump({"t": 1, "origin": "land", "classes": {"test_a.B": ["cold", 2, 1, 0, 0]}}, f)
        os.symlink(other, path + ".classes")
        self.assertEqual(cachecost.class_report(self.folder)["by_origin"]["land"]["covered_runs"], 0)
