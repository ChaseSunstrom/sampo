"""T-5012 (slice of T-4315): sampo steward classify reads a task's type and tier from its title in milliseconds. A
project with no history gets the built-in keyword priors at once; `sampo steward train` learns a hashed naive Bayes
model from the project's finished tasks, blended with the priors with the prior's weight shrinking as the count grows.
A model that is missing or unreadable falls back to the priors, and nothing here writes a task."""
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

from helpers import SampoTestCase, cpu_scale

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import core as c  # noqa: E402
from sampo import steward as sw  # noqa: E402

OBVIOUS = [
    ("Fix the crash when the login form is submitted empty", "FIX"),
    ("Add a dark mode toggle to the settings page", "FEATURE"),
    ("Speed up the index build, it is too slow on large repos", "PERFORMANCE"),
    ("Harden the token check against a path traversal", "SECURITY"),
    ("Remove the dead helpers from the parser", "CLEAN"),
    ("Investigate why the cache misses after a restart", "RESEARCH"),
]


class MonitorHistory(unittest.TestCase):
    now = 1800000000

    def event(self, ago, kind, tid=None, **data):
        return dict(ts=c.iso(self.now - ago), event=kind, task=tid, data=data)

    def train(self, i, seconds):
        # A quick lane published before the train finished. Use its own merge time as status does.
        tid = f"T-{1000 + i}"
        end = self.now - 10000 - i * 10
        return self.event(self.now - end, "land_train", lanes=[tid], at=end,
                          accepted={tid: end - 1000 - seconds}, lane_at={tid: end - 1000})

    def test_monitor_flags_only_over_one_and_a_half_typical_accept_to_merge_times(self):
        from sampo import steward_stall as stall
        events = [self.train(i, seconds) for i, seconds in enumerate((700, 750, 800, 850, 60000))]
        events += [self.event(1200, "accepted", "T-1"), self.event(1201, "accepted", "T-2")]
        alerts = stall.monitor(reversed(events), self.now)
        self.assertEqual([r["task"] for r in alerts], ["T-2"])
        self.assertEqual(alerts[0]["threshold_s"], 1200)
        self.assertEqual(alerts[0]["samples"], 5)

    def test_monitor_slow_history_and_cold_project_have_different_cutoffs(self):
        from sampo import steward_stall as stall
        current = self.event(stall.DEFAULT_S, "accepted", "T-2")
        four = [self.train(i, 2400) for i in range(4)]
        broken = [self.train(10, -30), self.train(11, stall.DORMANT_S),
                  self.event(5, "land_train", at=self.now + 1, accepted={"T-7": self.now - 1}),
                  self.event(5, "land_train", at=self.now, accepted={"T-7": False}),
                  self.event(5, "land_train", at=self.now, accepted={})]
        self.assertTrue(stall.monitor(four + broken + [current], self.now))
        self.assertFalse(stall.monitor(four + [self.train(5, 2400), current], self.now))

    def test_monitor_reopened_blocker_stops_a_false_park_warning(self):
        from sampo import steward_stall as stall
        history = [self.event(4000, "lane_parked", "T-1", **{"for": "T-2"}),
                   self.event(3000, "task_done", "T-2"),
                   self.event(2800, "task_set", "T-2", changes={"priority": "high"}),
                   self.event(2700, "task_set", "T-2", changes={"status": []}),
                   self.event(2600, "task_set", "T-9", changes={"status": "planned"})]
        self.assertEqual(stall.monitor(history, self.now)[0]["kind"], "possible false park")
        history.append(self.event(2500, "task_set", "T-2", changes={"status": "planned"}))
        self.assertFalse(stall.monitor(history, self.now))
        history.append(self.event(2000, "task_done", "T-2"))
        self.assertEqual(stall.monitor(history, self.now)[0]["seconds"], 2000)
        history.append(self.event(1000, "run_lane", "T-2", live=1))
        self.assertFalse(stall.monitor(history, self.now))

    def test_monitor_actual_run_lane_dispatch_breaks_the_idle_streak(self):
        from sampo import steward_stall as stall
        stops = [self.event(1800, "idle_stop", queue=2), self.event(30, "idle_stop", queue=1)]
        self.assertTrue(stall.monitor(stops, self.now))
        self.assertFalse(stall.monitor(stops + [self.event(800, "run_lane", "T-1", live=1)], self.now))


class Steward(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.p = c._project(c.slug_for(self.repo), self.repo)
        os.makedirs(os.path.join(self.p.dir, "tasks"))
        self.n = 0

    def test_monitor_replays_an_unlanded_accept_a_false_park_and_idle_builders(self):
        from sampo import steward_stall as stall
        now = c.clock().timestamp()

        def event(ago, kind, tid=None, **data):
            return dict(ts=c.iso(now - ago), event=kind, task=tid, data=data)

        sample = [event(4000, "accepted", "T-1001"),
                  event(3000, "lane_parked", "T-1002", **{"for": "T-1003"}),
                  event(2700, "task_done", "T-1003"),
                  event(2400, "idle_stop", queue=2), event(120, "idle_stop", queue=3)]
        alerts = stall.monitor(list(reversed(sample)), now)
        self.assertEqual([(r["kind"], r.get("task")) for r in alerts],
                         [("stalled land", "T-1001"), ("possible false park", "T-1002"), ("idle builders", None)])
        self.assertEqual(alerts[1]["blocker"], "T-1003")
        self.assertEqual(alerts[2]["queue"], 3)
        # The land names the train in data, not a single task. An unrelated release is insufficient.
        sample += [event(90, "lane_landed", "T-1001,T-0001", tasks=["T-1001", "T-0001"]),
                   event(65, "lane_released", "T-1002", **{"for": "T-0001"}),
                   event(30, "stage", "T-1004", **{"from": "ready", "to": "executing"})]
        self.assertEqual([r["kind"] for r in stall.monitor(sample, now)], ["possible false park"])
        sample.append(event(10, "lane_released", "T-1002", **{"for": "T-1003"}))
        self.assertFalse(stall.monitor(sample, now))

    def test_monitor_honors_holds_activity_and_the_observation_window(self):
        from sampo import steward_stall as stall
        now = c.clock().timestamp()
        values = [(4000, "accepted_tip", {"no_land": True}), (3900, "accepted", {}),
                  (3600, "idle_stop", {"queue": 5}), (3300, "run_resume", {}),
                  (100, "idle_stop", {"queue": 5}), (-5, "accepted", {}),
                  (stall.DORMANT_S + 1, "accepted", {})]
        events = [dict(ts=c.iso(now - age), event=kind, task="T-1001", data=d) for age, kind, d in values]
        self.assertFalse(stall.monitor(events + [None, {}, {"ts": "broken"}], now))
        # Also age the event dated five seconds after the first observation out of the window.
        self.assertFalse(stall.monitor(events, now + 5 + stall.DORMANT_S))

    def model_path(self):
        return os.path.join(self.p.root, "research", "models", "steward.json")

    def task(self, title, typ, tier="S", status="done", raw=None):
        self.n += 1
        tid = f"T-{100 + self.n:04d}"
        b = c.Brief.new(tid, title, typ, tier, raw=raw, status=status)
        with open(os.path.join(self.p.dir, "tasks", f"{tid}.md"), "w") as f:
            f.write(b.render())
        return tid

    def plant(self, n_fix, n_feature):
        for i in range(n_fix):
            self.task(f"Frobnicator queue drops item {i}", "FIX", "S", raw=f"The frobnicator queue drops item {i}")
        for i in range(n_feature):
            self.task(f"Add export option number {i} to the report", "FEATURE", "M")

    def test_cold_start_classifies_obvious_titles(self):
        for title, want in OBVIOUS:
            got = sw.classify(self.p, title)
            self.assertEqual(got["type"], want, (title, got))

    def test_unseen_words_cannot_promote_a_rare_class(self):
        for i in range(50):
            self.task("widget " * 20 + str(i), "FEATURE", "M")
        for i in range(3):
            self.task(f"Survey wombat {i}", "RESEARCH", "S")
        sw.train(self.p)
        unknown = "zorblax " * sw.MAX_TOKENS
        for title, want in (("Glorp", "FEATURE"), ("Wombat", "RESEARCH")):
            base = sw.classify(self.p, title)
            padded = sw.classify(self.p, title, unknown)
            self.assertEqual(base["type"], want)
            for key in ("type", "type_p", "tier", "tier_p"):
                self.assertEqual(padded[key], base[key], key)

    def test_cold_priors_match_whole_words_in_hyphenated_titles(self):
        self.assertEqual(sw.classify(self.p, "Build the cross-platform framework")["tier"], "XL")
        self.assertEqual(sw.classify(self.p, "Add auth-token rotation")["type"], "SECURITY")
        self.assertEqual(sw.classify(self.p, "Add a fixture loader")["type"], "FEATURE")
        self.assertNotEqual(sw.classify(self.p, "Show the author of each task")["type"], "SECURITY")

    def test_cold_start_says_it_is_cold(self):
        got = sw.classify(self.p, "Fix the crash when the login form is submitted empty")
        self.assertEqual((got["source"], got["trained_on"]), ("priors", 0), got)
        self.assertIn(got["tier"], sw.TIER_LABELS)

    def test_a_tiny_title_still_gives_a_type_and_a_tier(self):
        got = sw.classify(self.p, "x")
        self.assertIn(got["type"], sw.TYPE_LABELS)
        self.assertIn(got["tier"], sw.TIER_LABELS)

    def test_training_on_the_history_beats_the_priors(self):
        title = "Tune the frobnicator retry"  # no keyword prior knows "frobnicator" or "tune"
        before = sw.classify(self.p, title)
        self.plant(15, 15)
        self.assertGreater(sw.train(self.p)["trained_on"], 0)
        after = sw.classify(self.p, title)
        self.assertEqual(after["type"], "FIX", after)
        self.assertEqual(after["source"], "trained", after)
        self.assertGreater(after["type_p"], before["type_p"], (before, after))

    def test_a_trained_model_can_name_every_tier_of_the_project_scale(self):
        self.assertEqual(sw.TIER_LABELS, c.TIERS)
        for i in range(15):
            self.task(f"Megaprogram rollout step {i}", "FEATURE", "GIANT")
            self.task(f"Tidy the doc wording {i}", "CLEAN", "S")
        sw.train(self.p)
        got = sw.classify(self.p, "Megaprogram rollout across the towers")
        self.assertEqual((got["tier"], got["source"]), ("GIANT", "trained"), got)

    def test_a_learned_tier_head_alone_reports_the_source_as_trained(self):
        os.makedirs(os.path.dirname(self.model_path()))
        model = {"v": 1, "trained_on": {"type": 0, "tier": 20},
                 "heads": {"type": sw._empty_head(), "tier": {"docs": {"S": 20}, "total": {}, "words": {}}}}
        with open(self.model_path(), "w", encoding="utf-8") as f:
            json.dump(model, f)
        got = sw.classify(self.p, "Fix the crash on login")
        self.assertEqual((got["source"], got["trained_on"]), ("trained", 20), got)

    def test_the_prior_weight_shrinks_as_the_count_grows(self):
        self.assertEqual(sw.prior_weight(0), 1.0)
        self.assertGreater(sw.prior_weight(2), sw.prior_weight(200))
        self.assertLess(sw.prior_weight(10_000), 0.05)

    def test_train_writes_the_model_and_a_fresh_read_uses_it(self):
        self.plant(5, 5)
        res = sw.train(self.p)
        self.assertEqual(res["path"], self.model_path())
        with open(self.model_path(), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["trained_on"]["type"], 10)
        self.assertEqual(sw.classify(self.p, "Tune the frobnicator retry")["source"], "trained")

    def test_only_done_tasks_train(self):
        self.task("Frobnicator queue drops item", "FIX", status="planned")
        self.assertEqual(sw.train(self.p)["trained_on"], 0)

    def test_an_empty_project_trains_to_nothing(self):
        self.assertEqual(sw.train(self.p)["trained_on"], 0)
        self.assertEqual(sw.classify(self.p, "Fix the crash on login")["source"], "priors")

    def test_an_unreadable_model_falls_back_to_the_priors(self):
        os.makedirs(os.path.dirname(self.model_path()))
        with open(self.model_path(), "w", encoding="utf-8") as f:
            f.write("{not json")
        got = sw.classify(self.p, "Fix the crash when the login form is submitted empty")
        self.assertEqual((got["type"], got["source"]), ("FIX", "priors"), got)
        self.assertTrue(got.get("model_unreadable"), got)

    def test_a_model_of_the_wrong_shape_is_not_read(self):
        os.makedirs(os.path.dirname(self.model_path()))
        with open(self.model_path(), "w", encoding="utf-8") as f:
            json.dump({"trained_on": {"type": "many"}, "heads": ["x"]}, f)
        self.assertEqual(sw.classify(self.p, "Fix the crash on login")["source"], "priors")
        with open(self.model_path(), "w", encoding="utf-8") as f:
            json.dump({"trained_on": {"type": "many"}, "heads": {"type": {}, "tier": {}}}, f)
        got = sw.classify(self.p, "Fix the crash on login")
        self.assertEqual((got["source"], got["model_unreadable"]), ("priors", True), got)

    def test_classify_is_milliseconds_on_a_trained_model(self):
        for i in range(300):
            self.task(f"Frobnicator queue item {i} drops rows", "FIX" if i % 2 else "FEATURE", "M",
                      raw=("word " * 40) + f" item {i}")
        sw.train(self.p)
        title = " ".join(["Tune the frobnicator retry under load"] * 8)
        times = []
        for _ in range(5):
            t0 = time.perf_counter()
            sw.classify(self.p, title)
            times.append(time.perf_counter() - t0)
        self.assertLess(min(times), 0.02 * cpu_scale(), times)

    def test_a_huge_title_is_clipped_not_read_whole(self):
        got = sw.classify(self.p, "fix " * 200000)
        self.assertEqual(got["type"], "FIX")
        self.assertLess(got["ms"], 250 * cpu_scale())

    def write_model(self, model):
        os.makedirs(os.path.dirname(self.model_path()), exist_ok=True)
        with open(self.model_path(), "w", encoding="utf-8") as f:
            f.write(model if isinstance(model, str) else json.dumps(model))

    def trained_model(self):
        self.plant(4, 4)
        sw.train(self.p)
        with open(self.model_path(), encoding="utf-8") as f:
            return json.load(f)

    def test_a_model_with_negative_or_bool_counts_reads_as_no_model(self):
        for bad in (-1, True):
            model = self.trained_model()
            model["heads"]["type"]["docs"]["FIX"] = bad
            self.write_model(model)
            got = sw.classify(self.p, "Fix the crash on login")
            self.assertEqual((got["source"], got["model_unreadable"]), ("priors", True), (bad, got))
        model = self.trained_model()
        word = next(iter(model["heads"]["type"]["words"]["FIX"]))
        model["heads"]["type"]["words"]["FIX"][word] = -5
        self.write_model(model)
        self.assertEqual(sw.classify(self.p, "Fix the crash on login")["source"], "priors")
        model = self.trained_model()
        model["trained_on"]["type"] = -3
        self.write_model(model)
        self.assertEqual(sw.classify(self.p, "Fix the crash on login")["source"], "priors")

    def test_a_count_that_is_infinite_text_or_past_any_history_reads_as_no_model(self):  # T-7166
        for bad in (float("inf"), float("nan"), "3", 3.0, 10 ** 400):  # json reads Infinity and 1e400 as inf, and any length of digits
            for where in ("docs", "words", "trained_on"):
                with self.subTest(bad=str(bad)[:9], where=where):
                    model = self.trained_model()
                    head = model["heads"]["type"]
                    at = {"docs": head["docs"], "words": head["words"]["FIX"], "trained_on": model["trained_on"]}[where]
                    at["type" if where == "trained_on" else next(iter(at))] = bad
                    self.write_model(model)
                    got = sw.classify(self.p, "Fix the crash on login")
                    self.assertEqual((got["source"], got["model_unreadable"]), ("priors", True), got)

    def test_a_folder_in_place_of_the_model_file_is_named_by_both_verbs(self):  # T-7166
        os.makedirs(self.model_path())
        r = self.fm("steward", "classify", "Fix the crash on login")
        self.assertIn("the model file is unreadable, so the priors answer", r.stdout)
        r = self.fm("steward", "train", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("steward.json", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_a_model_with_an_unknown_label_reads_as_no_model(self):
        model = self.trained_model()
        model["heads"]["type"]["docs"]["BOGUS"] = 3
        self.write_model(model)
        self.assertTrue(sw.classify(self.p, "Fix the crash on login")["model_unreadable"])

    def test_a_deeply_nested_model_file_reads_as_no_model(self):
        self.write_model("[" * 200000)
        got = sw.classify(self.p, "Fix the crash when the login form is submitted empty")
        self.assertEqual((got["type"], got["source"], got["model_unreadable"]), ("FIX", "priors", True), got)

    def test_train_refuses_a_models_dir_that_is_a_symlink_out_of_the_project(self):
        outside = tempfile.mkdtemp(prefix="steward-out-")
        self.addCleanup(shutil.rmtree, outside, True)
        os.makedirs(os.path.join(self.p.root, "research"), exist_ok=True)
        os.symlink(outside, os.path.join(self.p.root, "research", "models"))
        self.plant(2, 2)
        with self.assertRaises(sw.ModelPathError):
            sw.train(self.p)
        self.assertEqual(os.listdir(outside), [])

    def test_train_refuses_a_model_file_that_is_a_symlink(self):
        outside = tempfile.mkdtemp(prefix="steward-out-")
        self.addCleanup(shutil.rmtree, outside, True)
        os.makedirs(os.path.dirname(self.model_path()))
        target = os.path.join(outside, "victim.json")
        os.symlink(target, self.model_path())
        with self.assertRaises(sw.ModelPathError):
            sw.train(self.p)
        self.assertFalse(os.path.exists(target))

    def test_the_verb_says_why_when_train_is_refused(self):
        outside = tempfile.mkdtemp(prefix="steward-out-")
        self.addCleanup(shutil.rmtree, outside, True)
        os.makedirs(os.path.join(self.p.root, "research"), exist_ok=True)
        os.symlink(outside, os.path.join(self.p.root, "research", "models"))
        r = self.fm("steward", "train", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("symlink", r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stdout + r.stderr)

    def test_a_failed_write_leaves_no_temp_file(self):
        self.plant(2, 2)
        real = os.replace

        def boom(*a, **k):
            raise OSError("disk full")
        os.replace = boom
        try:
            with self.assertRaises(OSError):
                sw.train(self.p)
        finally:
            os.replace = real
        self.assertEqual([n for n in os.listdir(os.path.dirname(self.model_path())) if n.startswith(".steward-")], [])

    def test_the_written_model_is_world_readable_like_any_repo_file(self):
        self.plant(2, 2)
        sw.train(self.p)
        self.assertEqual(os.stat(self.model_path()).st_mode & 0o777, 0o644)

    def test_a_tier_the_priors_never_name_starts_low(self):
        probs = sw._kw_probs(sw.TIER_WORDS, sw.TIER_BASE, sw.TIER_LABELS, "Megaprogram rollout",
                              sw.TIER_EPS)
        self.assertLessEqual(probs["GIANT"], 0.02, probs)
        self.assertLessEqual(probs["HUGE"], 0.02, probs)
        self.assertGreater(probs["S"], probs["GIANT"])
        self.assertAlmostEqual(sum(probs.values()), 1.0)

    def test_a_title_no_prior_knows_says_it_is_a_guess_not_a_prior_win(self):
        got = sw.classify(self.p, "Frobnicator zzz")
        self.assertIn("type", got["unsure"], got)
        sure = sw.classify(self.p, "Fix the crash on login")
        self.assertNotIn("type", sure["unsure"], sure)

    def test_the_verb_text_flags_a_guess(self):
        r = self.fm("steward", "classify", "Frobnicator", "zzz")
        self.assertIn("guess", r.stdout)

    def test_the_verb_classifies_through_the_cli(self):
        sw.train(self.p)  # T-7166: time the trained model a user runs, not the untrained priors
        r = self.fm("steward", "classify", "Fix", "the", "crash", "on", "login", "--json")
        got = json.loads(r.stdout)
        self.assertEqual(got["type"], "FIX", got)
        self.assertIn("tier", got)
        self.assertIn("ms", got)
        self.assertLess(got["ms"], 250 * cpu_scale(), got)
        text = self.fm("steward", "classify", "Fix", "the", "crash", "on", "login").stdout
        self.assertRegex(text, r"\d+(\.\d+)? ms", "the text output prints the ms figure")

    def test_classify_raw_changes_the_features_without_echoing_its_content(self):
        for i in range(12):
            self.task(f"Handle alpha {i}", "SECURITY", "XL")
            self.task(f"Handle beta {i}", "RESEARCH", "S")
        sw.train(self.p)
        title, raw = "Zorblax item", "alpha request detail"
        cold = json.loads(self.fm("steward", "classify", title, "--json").stdout)
        measured = self.fm("steward", "classify", title, "--raw", raw, "--json")
        got = json.loads(measured.stdout)
        self.assertNotIn(raw, measured.stdout + measured.stderr)
        self.assertEqual(got["title"], title)
        self.assertEqual((got["type"], got["tier"]), ("SECURITY", "XL"))
        self.assertNotEqual((cold["type_p"], cold["tier_p"]), (got["type_p"], got["tier_p"]))
        self.assertEqual(got["type_p"], sw.classify(self.p, title, raw)["type_p"])

    def test_raw_is_only_for_classification(self):
        result = self.fm("steward", "dup", "--raw", "fixture", check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("classify", result.stderr)

    def test_the_verb_trains_through_the_cli(self):
        self.plant(3, 3)
        r = self.fm("steward", "train", "--json")
        self.assertEqual(json.loads(r.stdout)["trained_on"], 6)
        self.assertTrue(os.path.exists(self.model_path()))

    def test_the_dup_verb_still_runs_through_the_dispatch(self):
        r = self.fm("steward", "dup", "--json")
        self.assertIn("rows", json.loads(r.stdout))


if __name__ == "__main__":
    unittest.main()
