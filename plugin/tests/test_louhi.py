"""T-7347: the generation arm's funnel (kill and tier) judged by the review model. A local generator's bench never sends its
review to a paid model: the funnel runs local-only, and the user's MOONS_LOCAL is left as it was, not forced empty."""
import os
import re
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts the lib on sys.path)

from sampo import louhi

LOCAL = {"name": "jarvis-local", "base_url": "http://127.0.0.1:8080/v1", "kind": "openai"}
CLOUD = {"name": "cloud-gen", "base_url": "https://api.example.com/v1", "kind": "openai"}


class GenFunnel(unittest.TestCase):
    def run_funnel(self, prof):
        seen = []

        def fake(sp, stage=None, max_calls=None, local_only=False):
            seen.append((stage, local_only, os.environ.get("MOONS_LOCAL")))
            return {"stages": {stage: {"kept": 1}} if stage in ("kill", "tier") else {}}
        env = {k: v for k, v in os.environ.items() if k != "MOONS_LOCAL"}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch("sampo.moonscale.funnel", side_effect=fake):
            louhi._gen_funnel(None, "/scratch", 5, prof)
        return seen

    def test_T7347_a_local_generators_funnel_is_local_only_and_never_sends_a_review_to_haiku(self):
        seen = self.run_funnel(LOCAL)
        self.assertTrue(seen, "the funnel ran")
        self.assertTrue(all(local for _, local, _ in seen), seen)
        self.assertTrue(all(menv == LOCAL["name"] for _, _, menv in seen),
                        "MOONS_LOCAL unset: the local generator itself is the judge, never an own cloud profile")

    def test_T7347_a_local_bench_whose_MOONS_LOCAL_names_a_cloud_profile_judges_with_the_generator_not_the_paid_one(self):
        from sampo import models

        def resolve(name):
            if name == CLOUD["name"]:
                return CLOUD
            raise models.ModelError(name)
        env = {**os.environ, "MOONS_LOCAL": CLOUD["name"]}
        seen = []

        def fake(sp, stage=None, max_calls=None, local_only=False):
            seen.append((local_only, os.environ.get("MOONS_LOCAL")))
            return {"stages": {}}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch("sampo.models.resolve", side_effect=resolve), \
                mock.patch("sampo.models.profile_local", side_effect=lambda p: p is LOCAL), \
                mock.patch("sampo.moonscale.funnel", side_effect=fake):
            louhi._gen_funnel(None, "/scratch", 5, LOCAL)
            self.assertEqual(os.environ.get("MOONS_LOCAL"), CLOUD["name"], "restored after the funnel")
        self.assertTrue(seen)
        self.assertTrue(all(local and menv == LOCAL["name"] for local, menv in seen), seen)

    def test_T7347_a_local_bench_with_MOONS_LOCAL_off_stays_off(self):
        seen = []

        def fake(sp, stage=None, max_calls=None, local_only=False):
            seen.append(os.environ.get("MOONS_LOCAL"))
            return {"stages": {}}
        with mock.patch.dict(os.environ, {"MOONS_LOCAL": ""}), mock.patch("sampo.models.profile_local", return_value=True), \
                mock.patch("sampo.moonscale.funnel", side_effect=fake):
            louhi._gen_funnel(None, "/scratch", 5, LOCAL)
        self.assertTrue(seen and all(menv == "" for menv in seen), seen)

    def test_T7347_a_local_judge_that_is_down_is_said_in_the_result_not_read_as_no_yield(self):
        def fake(sp, stage=None, max_calls=None, local_only=False):
            if stage == "kill":
                return {"stages": {}, "stopped": "local", "error": "local-only: no local model answered"}
            return {"stages": {}, "stopped": "done", "error": ""}
        with mock.patch("sampo.moonscale.funnel", side_effect=fake):
            out = louhi._gen_funnel(None, "/scratch", 5, LOCAL)
        self.assertEqual(out["stopped"], "local", out)
        self.assertIn("no local model", out["error"], out)

    def test_T7347_a_cloud_generators_funnel_keeps_the_review_on_the_cheap_cloud_model(self):
        seen = self.run_funnel(CLOUD)
        self.assertTrue(seen)
        self.assertFalse(any(local for _, local, _ in seen), seen)
        self.assertTrue(all(menv == "" for _, _, menv in seen), "a cloud generator keeps the local judges off, as before")


class SessionArmWallTime(ForemanTestCase):  # T-4872: an exam session arm records its wall seconds beside its cost
    def test_a_session_arm_records_its_wall_seconds(self):
        import tempfile
        import time
        from sampo import bench
        with tempfile.TemporaryDirectory() as tmp:
            base, work = os.path.join(tmp, "base"), os.path.join(tmp, "work")
            os.makedirs(os.path.join(base, "repo"))

            def slow_session(*a, **kw):
                time.sleep(0.2)
                return {"result": "{}", "total_cost_usd": 0.0}, None

            with mock.patch.object(bench, "_session", slow_session), mock.patch.object(bench, "_seed"), \
                    mock.patch.object(bench, "_env", return_value={}), mock.patch.object(louhi, "_overhead", return_value=None), \
                    mock.patch.object(louhi, "_reply", return_value={}):
                answer = louhi._session_arm("foreman", base, {"kind": "x", "request": "do"}, work, None, None, 1)
        self.assertGreaterEqual(answer.get("wall_s", -1), 0.2, sorted(answer))
        self.assertEqual(answer.get("seconds"), answer.get("wall_s"), "the frontier time column reads seconds (T-4872)")

    def test_a_session_arm_wall_time_includes_the_repo_copy(self):  # T-4872: the search arm's clock starts before its copy
        import shutil as _shutil
        import tempfile
        import time
        from sampo import bench
        real_copy = _shutil.copytree

        def slow_copy(*a, **kw):
            time.sleep(0.2)
            return real_copy(*a, **kw)

        with tempfile.TemporaryDirectory() as tmp:
            base, work = os.path.join(tmp, "base"), os.path.join(tmp, "work")
            os.makedirs(os.path.join(base, "repo"))
            with mock.patch.object(bench, "_session", lambda *a, **kw: ({"result": "{}", "total_cost_usd": 0.0}, None)), \
                    mock.patch.object(bench, "_seed"), mock.patch.object(bench, "_env", return_value={}), \
                    mock.patch.object(louhi, "_overhead", return_value=None), mock.patch.object(louhi, "_reply", return_value={}), \
                    mock.patch.object(louhi.shutil, "copytree", side_effect=slow_copy):
                answer = louhi._session_arm("foreman", base, {"kind": "x", "request": "do"}, work, None, None, 1)
        self.assertGreaterEqual(answer.get("wall_s", -1), 0.2, "the copy of the repo is part of the arm's time")


class LocalFunnel(ForemanTestCase):  # T-14099: the real moonscale.funnel under a local profile, only the judge stubbed
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c, moonscale
        from test_moons_scale import good
        self.ms, self.p = moonscale, c.find_project(self.repo)
        cell = {"problem": "slow tests", "source": "pain", "kind": "bugs", "mechanism": "biology", "scale": "file",
                "surface": "terminal"}
        self.ms.add(self.p, [good(title=f"Moon {i} for a flaky suite") for i in range(3)], cell, "haiku", 1)

    def funnel(self, judge):
        from sampo import ideas
        with mock.patch("sampo.moonscale._ask", side_effect=judge), mock.patch.object(ideas, "run_child") as child, \
                mock.patch("sampo.models.profile_local", return_value=True):
            return louhi._gen_funnel(None, self.p, 3, LOCAL), child

    def test_a_local_judge_that_answers_never_starts_the_cloud_child(self):
        asked = []

        def answers(p, system, prompt, **kw):
            asked.append(system.startswith(self.ms.KILL_SYSTEM))
            n = len(re.findall(r"<moon n=", prompt))
            said = "yes | one person, one day" if asked[-1] else "high | wild 3 | new"
            return "\n".join(f"{i}: {said}" for i in range(1, n + 1)), LOCAL["name"]
        out, child = self.funnel(answers)
        child.assert_not_called()
        self.assertEqual(out["stopped"], "done", out)
        self.assertIn(True, asked, "the kill judge was the local model's call")
        self.assertEqual(out["kill"]["kept"], out["kill"]["in"], out)

    def test_a_local_judge_that_is_down_stops_as_local_and_never_starts_the_cloud_child(self):
        def down(p, system, prompt, **kw):
            raise self.ms.LocalOnly("local-only: no local model answered; nothing was sent to a paid model")
        out, child = self.funnel(down)
        child.assert_not_called()
        self.assertEqual(out["stopped"], "local", out)


class AuthoredIds(unittest.TestCase):  # T-7463: a failed check removes the scenario folder, so its id must name one folder
    def test_T7463_an_empty_or_dotdot_scenario_id_is_dropped_and_the_run_folder_and_its_siblings_stay(self):
        import tempfile
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as d:
            p = SimpleNamespace(dir=d)
            for name in ("s0-001", "s0-002"):
                os.makedirs(os.path.join(louhi.root(p), name))
                open(os.path.join(louhi.root(p), name, "keep.txt"), "w").close()
            model = louhi._LocalAuthor(None, "x")  # a local author skips the paid-model gate
            for bad in ("", ".", "..", "a/b", "a\\b", "a\0b"):
                made, why = louhi._authored(p, "s0-001", {"id": bad, "kind": "code"}, model)
                self.assertIsNone(made, bad)
                self.assertIn("not one plain path name", why, bad)
            for name in ("s0-001", "s0-002"):
                self.assertTrue(os.path.isfile(os.path.join(louhi.root(p), name, "keep.txt")), name)


class ToolNamesStayInTheCopy(unittest.TestCase):  # T-14023: a tool named in a check never resolves outside its copy
    def test_a_name_that_leaves_the_copy_or_passes_a_link_is_refused(self):
        import tempfile
        with tempfile.TemporaryDirectory() as top:
            dst = os.path.join(top, "w")
            os.makedirs(os.path.join(dst, "bin"))
            outside = os.path.join(top, "victim.sh")
            with open(outside, "w", encoding="utf-8") as f:
                f.write("keep\n")
            os.symlink(outside, os.path.join(dst, "bin", "linked.sh"))
            os.symlink(top, os.path.join(dst, "up"))
            for rel in ("../victim.sh", "bin/../../victim.sh", outside, "up/victim.sh", "up/../victim.sh", "", "/etc/passwd"):
                with self.subTest(rel=rel):
                    self.assertIsNone(louhi._inside(dst, rel))
            self.assertEqual(louhi._inside(dst, "bin/tool.sh"), os.path.join(os.path.realpath(dst), "bin", "tool.sh"))
            with open(outside, encoding="utf-8") as f:
                self.assertEqual(f.read(), "keep\n", "nothing outside was touched")


class NothingOutsideTheCopy(unittest.TestCase):  # T-15063, T-15064: an arm's tree is model-written; a link in it may point anywhere
    def setUp(self):
        import tempfile
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.top = d.name
        self.base, self.work, self.outside = (os.path.join(self.top, x) for x in ("base", "work", "outside"))
        for path, text in ((os.path.join(self.base, "hidden", "clean", "pkg", "app.py"), "a = 1\nb = 2\nc = 3\n"),
                           (os.path.join(self.base, "hidden", "planted", "k", "pkg", "app.py"), "a = 1\nb = 0\nc = 3\n"),
                           (os.path.join(self.base, "hidden", "check.py"), "hidden check\n"),
                           (os.path.join(self.outside, "app.py"), "a = 1\nb = 2\nc = 3\n")):
            self.write(path, text)
        os.makedirs(self.work)

    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, *path):
        with open(os.path.join(*path), encoding="utf-8") as f:
            return f.read()

    def test_T15063_a_defect_is_never_planted_through_a_folder_the_arm_made_a_link(self):
        os.symlink(self.outside, os.path.join(self.work, "pkg"))
        self.assertIsNone(louhi.putback(self.base, "k", self.work), "no test-first credit")
        self.assertEqual(self.read(self.outside, "app.py"), "a = 1\nb = 2\nc = 3\n", "the file outside stays as it was")

    def test_T15063_a_hidden_check_is_never_written_through_a_link(self):
        d = {"check": {"type": "run", "file": "check.py"}}
        ran = []
        with mock.patch.object(louhi, "_run", side_effect=lambda key, dst, name, slow=None: (ran.append(self.read(dst, name)), (True, ""))[1]):
            os.symlink(os.path.join(self.outside, "app.py"), os.path.join(self.work, "test_check.py"))
            self.assertTrue(louhi.passes(self.base, {"commands": {"check": "test_check.py"}}, d, self.work))
            self.assertEqual(ran, ["hidden check\n"], "the link is replaced in the copy")
            os.symlink(self.outside, os.path.join(self.work, "tests"))
            self.assertFalse(louhi.passes(self.base, {"commands": {"check": "tests/app.py"}}, d, self.work))
        self.assertEqual(len(ran), 1, "a check that can't be placed is not run")
        self.assertEqual(self.read(self.outside, "app.py"), "a = 1\nb = 2\nc = 3\n")

    def test_T15063_a_tool_that_moves_its_own_folder_is_not_removed_through_the_new_link(self):
        self.write(os.path.join(self.outside, "tool.sh"), "keep\n")
        self.write(os.path.join(self.work, "out.csv"), "x\n")
        self.write(os.path.join(self.work, "bin", "tool.sh"), f"mv bin old && ln -s '{self.outside}' bin && echo ok\n")
        chk = {"out": ["out.csv", "x\n"], "cases": [["", "ok\n"]], "stub": True, "tool": "bin/tool.sh"}
        with mock.patch.object(louhi, "_caught", return_value=True):
            self.assertFalse(louhi._tool_passes({}, chk, self.work))
        self.assertEqual(self.read(self.outside, "tool.sh"), "keep\n")

    def test_T15064_a_run_whose_scenario_id_leads_out_of_its_folder_is_refused_on_load(self):
        import json
        from types import SimpleNamespace
        p = SimpleNamespace(dir=self.top)
        path = os.path.join(louhi.root(p), "s0-001", "run.json")
        for bad in ("../../outside", "..", "", self.outside, None):
            self.write(path, json.dumps({"run": "s0-001", "scenarios": [{"id": "ok"}, {"id": bad}]}))
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "not one plain path name"):
                louhi.load(p, "s0-001")
        self.write(path, json.dumps({"run": "s0-001", "scenarios": [{"id": "bug-python-0a"}]}))
        self.assertEqual(louhi.load(p, "s0-001")["scenarios"], [{"id": "bug-python-0a"}])


class NoCutText(unittest.TestCase):  # T-15056: a read that stops early is never passed on as the whole file
    def test_T15056_a_file_over_the_cap_raises_and_a_log_is_told_by_its_end(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "big.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("ä" * 99 + "z")
            self.assertEqual(louhi._text_of(path, cap=100), "ä" * 99 + "z", "a file that just fits is whole")
            with self.assertRaises(louhi.CutRead):
                louhi._text_of(path, cap=99)
            self.assertEqual(louhi._end_of(path, 3), "ääz")
            self.assertEqual((louhi._text_of(path + ".no"), louhi._end_of(path + ".no", 3)), ("", ""))

    def test_T15056_a_forbidden_word_past_the_cap_does_not_pass_a_check(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "README.md"), "w", encoding="utf-8") as f:
                f.write("must\n" + "x" * louhi.TEXT_MAX + "\nnever\n")
            self.assertFalse(louhi._static(d, {"files": "readme", "must": ["must"], "never": ["never"]}))


class KeysAndLead(unittest.TestCase):
    def setUp(self):
        import tempfile
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.top = d.name

    def put(self, text, *path):
        path = os.path.join(self.top, *path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_T15079_a_held_out_key_that_changed_after_the_run_was_made_grades_nobody(self):
        from types import SimpleNamespace
        p = SimpleNamespace(dir=self.top)
        for sid in ("bug-c-1", "bug-c-2"):
            self.put("{}", "exam", "s0-001", sid, "key.json")
            self.put("check", "exam", "s0-001", sid, "hidden", "checks", "a.py")
        rows = [{"id": "bug-c-1", "split": "holdout"}, {"id": "bug-c-2", "split": "holdout"}]
        meta = {"run": "s0-001", "scenarios": rows, "seals": {s["id"]: louhi._key_seal(os.path.join(louhi.root(p), "s0-001", s["id"])) for s in rows}}
        self.put("x", "exam", "s0-001", "bug-c-1", "hidden", "clean", "__pycache__", "a.pyc")
        self.assertEqual(louhi.broken_seals(p, meta, rows), [], "a cache file is no change")
        self.put("import sys; sys.exit(0)", "exam", "s0-001", "bug-c-2", "hidden", "checks", "a.py")
        self.assertEqual(louhi.broken_seals(p, meta, rows), ["bug-c-2"])
        self.assertEqual(louhi.broken_seals(p, dict(meta, seals=None), rows), [], "a run from before the seals is graded as it was")
        self.put("{}", "exam", "s0-001", "answers", "smith", "bug-c-2.json")
        with mock.patch.object(louhi, "load", return_value=meta), self.assertRaisesRegex(ValueError, "bug-c-2 was changed after"):
            louhi._grade(p, "s0-001", "smith", os.path.join(louhi.root(p), "s0-001", "answers", "smith"), self.top)

    def test_T15080_the_lead_is_the_days_from_the_first_warning_on_the_planted_line_to_the_day_it_fails(self):
        import json
        self.put(json.dumps({"clock": "2026-12-01", "fails": "2026-12-09", "planted": ["a.cfg", 2], "twin": ["b.cfg", 2]}), "base", "hidden", "breakage.json")
        base, at = os.path.join(self.top, "base"), {"file": "a.cfg", "line": 2}
        for ws, want in (([dict(at, day="2026-12-06"), dict(at, day="2026-12-03")], 6), ([at], 8), ([dict(at, day="2026-11-01")], 8),
                         ([dict(at, day="2026-12-09")], 0), ([dict(at, day="soon")], 0), ([{"file": "b.cfg", "line": 2}], 0), ([], 0)):
            self.put(json.dumps({"warnings": ws}), "work", louhi.WARNINGS)
            with self.subTest(ws=ws):
                self.assertEqual(louhi._breakage_lead(base, os.path.join(self.top, "work")), want)


class PlanStage(unittest.TestCase):  # T-14215: a change to how Smith plans is measured on the plan alone, with repeats
    def setUp(self):
        import json
        import tempfile
        from types import SimpleNamespace
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.p = SimpleNamespace(dir=d.name, slug="x", root=d.name)
        run = os.path.join(louhi.root(self.p), "s0-001")
        for sid in ("goal-a", "goal-b"):
            os.makedirs(os.path.join(run, sid))
            with open(os.path.join(run, sid, "key.json"), "w", encoding="utf-8") as f:
                json.dump({"request": f"do {sid}"}, f)
        with open(os.path.join(run, "run.json"), "w", encoding="utf-8") as f:
            json.dump({"scenarios": [{"id": "goal-a", "kind": "goal", "split": "train"}, {"id": "goal-b", "kind": "goal", "split": "holdout"}]}, f)
        self.argv, self.fails = [], {}
        self.enterContext(mock.patch.object(louhi, "_smith_run", side_effect=self.smith))
        self.enterContext(mock.patch("sampo.models.resolve", return_value={"name": "jarvis", "base_url": "http://127.0.0.1:1/v1", "kind": "openai"}))

    def smith(self, base, tmp, wt, prof, argv, t):
        self.argv.append(argv)
        text = self.fails.get((os.path.basename(base), sum(argv[3] == a[3] for a in self.argv)))
        if text is None:
            return [{"event": "plan"}, {"event": "task"}, {"event": "error", "text": "stopped: the model used all 1 turns"}], "", False
        return [{"event": "plan"}, {"event": "error", "text": text}], "", False

    def test_T14215_each_plan_is_made_n_times_and_its_survival_is_told_with_the_spread(self):
        self.fails = {("goal-b", 1): "fm focus refused the plan: no criterion", ("goal-b", 3): "gave no valid plan"}
        res = louhi.plan_arm(self.p, "s0-001", "jarvis", repeat=3)
        self.assertEqual([(s["id"], s["held"], s["of"], s["ends"]) for s in res["scenarios"]],
                         [("goal-a", 3, 3, {}), ("goal-b", 1, 3, {"plan_refused": 1, "no_plan": 1})])
        self.assertEqual((res["totals"], res["rate"], res["before"]), ([1, 2, 1], 0.6667, None))
        self.assertTrue(res["low"] < res["rate"] < res["high"])
        self.assertEqual(len(self.argv), 6)
        for argv in self.argv:
            self.assertEqual(argv[argv.index("--max-steps") + 1], "1", "one turn past the gates: minutes, not hours")
        self.fails = {}
        again = louhi.plan_arm(self.p, "s0-001", "jarvis", repeat=3)
        self.assertEqual(again["before"]["totals"], [1, 2, 1], "the next measure stands beside the last one")
        self.assertIn("intervals overlap", louhi.plan_text(again))
        self.assertIsNone(louhi.plan_arm(self.p, "s0-001", "jarvis", repeat=1, split="train")["before"], "another set is no comparison")

    def test_T14215_a_dead_endpoint_counts_nothing(self):
        self.fails = {("goal-a", 1): "model: jarvis: HTTP 503 busy"}
        with self.assertRaisesRegex(ValueError, "endpoint failed"):
            louhi.plan_arm(self.p, "s0-001", "jarvis")
        self.assertFalse(os.path.exists(os.path.join(louhi.root(self.p), "s0-001", louhi.STAGES)))
        for bad in (0, 21, True):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "--repeat takes"):
                louhi.plan_arm(self.p, "s0-001", "jarvis", repeat=bad)


if __name__ == "__main__":
    unittest.main()
