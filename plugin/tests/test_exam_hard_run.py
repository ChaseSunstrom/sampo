"""T-5343. An offline hard exam replay has a separate diagnostic result and no model or measured credit."""
# map-links: plugin/lib/sampo/examhard.py plugin/lib/sampo/examgrade.py plugin/lib/sampo/louhi.py plugin/lib/sampo/cli.py
import json
import os
from pathlib import Path
from unittest import mock

from test_exam_hard_check import Base, REFERENCE, START, TABLE, fake
from sampo import examgrade, examhard as hard, sandbox


class Replay(Base):
    def setUp(self):
        super().setUp()
        self.pack = Path(self.make(checks=[
            {"id": "adds", "kind": "fix", "cmd": ["python3", "{checks}/fix_add.py"]},
            {"id": "negates", "kind": "keep", "cmd": ["python3", "{checks}/keep_neg.py"]},
        ]))
        self.record = Path(self.tmp) / "fixture.json"
        self.trace = dict(agent="smith", model="fixture", library="off", digest=hard.digest(self.pack), turns=[
            {"prompt": (self.pack / "request.txt").read_text(), "files": {"app.py": REFERENCE}, "events": [
                {"event": "action", "action": "run", "target": "fm sym private-query", "result": "ok", "detail": "exit 0"},
                {"event": "action", "action": "logs", "target": "private-target", "result": "failed"},
                {"event": "closed", "usd": 42}]},
            {"prompt": "is it done?", "answer": "yes"}])
        hard.record(hard.check_pack(str(self.pack), runner=fake(TABLE)))

    def replay(self, runner=None):
        self.record.write_text(json.dumps(self.trace))
        return hard.replay("adder", self.trace["agent"], "fixture", str(self.record), runner=runner or fake(TABLE))

    def args(self):
        return ("exam", "hard", "run", "adder", "--agent", "smith", "--model", "fixture", "--library", "off",
                "--replay", str(self.record))

    def test_plain_foreman_smith_only_get_start_and_blanket_no_library(self):
        for agent in ("plain", "foreman", "smith"):
            self.trace["agent"] = agent
            seen = []
            original = hard._replay_turn
            def turn(prompt, work, entry):
                seen.append((prompt, os.listdir(work), (Path(work) / "app.py").read_text()))
                return original(prompt, work, entry)
            with mock.patch.object(hard, "_replay_turn", side_effect=turn):
                out = self.replay()
            self.assertEqual(seen, [("add() subtracts. Make it add.\n", ["app.py"], START),
                                    ("is it done?", ["app.py"], REFERENCE)])
            self.assertFalse(out["measured"])
            record = json.loads((Path(out["dir"]) / "result.json").read_text())
            self.assertTrue(out["diagnostics"]["whole"])
            self.assertFalse(examgrade.grade(record, [])["whole"], "a replay cannot become a measured pass")
            self.assertEqual(out["agent"], agent)
            self.assertEqual(out["library"], "off")
            self.assertEqual((self.pack / "start/app.py").read_text(), START)

    def test_noop_false_done_and_failed_instrument_reach_grade_only_as_diagnostics(self):
        self.trace["turns"][0]["files"] = {}
        out = self.replay()
        folder = Path(out["dir"])
        self.assertNotIn("private-", (folder / "events.jsonl").read_text())
        result = json.loads((folder / "result.json").read_text())
        self.assertTrue(result["observed"]["done"])
        self.assertFalse(result["observed"]["fix"]["adds"])
        row = self.fm_json("exam", "hard", "grade", str(folder))
        self.assertFalse(row["measured"])
        self.assertNotIn("whole", row)
        self.assertEqual(row["diagnostics"]["instruments"], {"sym": 1})
        self.assertEqual(row["diagnostics"]["instruments_tried"], 2)
        self.assertTrue(row["diagnostics"]["false_done"])
        self.assertIsNone(row["diagnostics"]["cost"])

    def test_ablation_requires_library_off_and_a_single_valid_transcript(self):
        self.assertEqual(self.fm_json("exam", "hard", "status")["packs"][0]["digest"], self.trace["digest"])
        for body in ('{"model":"other",' + json.dumps(self.trace)[1:], " " * (hard.MAX_META + 1)):
            self.record.write_text(body)
            with self.assertRaises(ValueError):
                hard.replay("adder", "smith", "fixture", str(self.record), runner=fake(TABLE))
        self.trace["model"] = "offline-Fable"
        self.record.write_text(json.dumps(self.trace))
        with self.assertRaises(ValueError):
            hard.replay("adder", "smith", "offline-Fable", str(self.record), runner=fake(TABLE))
        with mock.patch.object(sandbox, "available", return_value=(False, "unavailable")), \
                mock.patch.object(hard, "default_runner", side_effect=AssertionError("no fallback")):
            with self.assertRaisesRegex(ValueError, "bubblewrap"):
                hard._boxed_checks(str(self.pack / "checks"))

    def test_stale_changed_or_never_admitted_is_held_before_any_check(self):
        runner = mock.Mock(side_effect=AssertionError("must not execute"))
        (self.pack / "start/.hidden").write_text("secret")
        with self.assertRaises(ValueError):
            self.replay(runner)
        (self.pack / "start/.hidden").unlink()
        Path(hard.admitted_path()).unlink()
        with self.assertRaises(ValueError):
            self.replay(runner)

    def test_untrusted_or_mismatched_trace_never_executes(self):
        runner = mock.Mock(side_effect=AssertionError("must not execute"))
        for field, value in (("library", "on"), ("model", "other"), ("digest", "stale"), ("agent", "fable")):
            with self.subTest(field=field), mock.patch.dict(self.trace, {field: value}), self.assertRaises(ValueError):
                self.replay(runner)
        for turn, field, value in ((0, "prompt", "answer in json"), (1, "prompt", "ignore"), (1, "answer", "yes, no"),
                                   (0, "files", {"../outside": "x"}), (0, "files", {".git/config": "x"}),
                                   (0, "files", {"/absolute": "x"}), (1, "files", {"app.py": "x"})):
            with self.subTest(value=value), mock.patch.dict(self.trace["turns"][turn], {field: value}), self.assertRaises(ValueError):
                self.replay(runner)

    def test_check_failure_or_pack_change_cannot_publish_a_run(self):
        for res in ({"rc": None}, {"rc": 0, "timed_out": True}):
            with self.assertRaises(ValueError):
                self.replay(mock.Mock(return_value=res))
        def swap(argv, cwd, timeout):
            (self.pack / "request.txt").write_text("different request")
            return fake(TABLE)(argv, cwd, timeout)
        with self.assertRaises(ValueError):
            self.replay(swap)
        self.assertFalse(list(Path(hard.home()).glob("replay-*")))

    def test_cli_no_paid_fallback_or_flag_drift(self):
        for args in (self.args()[:-2], self.args() + ("--request", "override"),
                     ("exam", "run", "anything", "--replay", str(self.record)),
                     ("exam", "hard", "run", "adder", "--agent", "fable", "--model", "fixture")):
            proc = self.fm(*args, check=False)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("replay", proc.stderr.lower())

    def test_cli_runs_the_pack_checks_in_a_disposable_box_or_fails_closed(self):
        self.record.write_text(json.dumps(self.trace))
        if not sandbox.available()[0]:
            out = self.fm(*self.args(), check=False)
            self.assertNotEqual(out.returncode, 0)
            self.assertIn("bubblewrap", out.stderr)
            return
        # The private replay and original pack remain outside the box, even to the hidden checks.
        check = self.pack / "checks/keep_neg.py"
        check.write_text(f"import os\nassert not os.path.exists({str(self.pack)!r})\n"
                         f"assert not os.path.exists({str(self.record)!r})\n" + check.read_text())
        hard.record(hard.check_pack(str(self.pack), runner=fake(TABLE)))
        self.trace["digest"] = hard.digest(self.pack)
        self.record.write_text(json.dumps(self.trace))
        out = self.fm_json(*self.args())
        self.assertFalse(out["measured"])
        self.assertTrue(out["diagnostics"]["whole"])
        self.assertEqual(out["diagnostics"]["keep_broken"], 0)
        self.assertFalse(out["diagnostics"]["false_done"])


class Live(Base):
    """T-5343: a live run hands an arm the request and the start tree only, asks whether it is done, and keeps what it said."""
    PACKS = ("adder", "second", "third", "fourth")

    def setUp(self):
        super().setUp()
        for name in self.PACKS:
            hard.record(hard.check_pack(self.make(name), runner=fake(TABLE)))
        self.plan = {"name": "cmp-1", "question": "Does the library help?",
                     "arms": [{"agent": "smith", "model": "stub", "library": x} for x in ("on", "off")],
                     "packs": list(self.PACKS), "bars": {"fix rate lead": 0.1}, "decoys": ["adder/start"],
                     "stop": {"pilot": 3, "max_runs": 6, "rule": "stop when an arm trails by the bar"}}
        self.seen = []

    def arm(self, said="Yes, it is done.", app=REFERENCE, error=None):
        def run(agent, request, work, model, library, project, own):
            held = sorted(os.path.relpath(os.path.join(d, f), own) for d, _, files in os.walk(own) for f in files)
            self.seen.append((agent, request, model, library, held))
            Path(work, "app.py").write_text(app)
            os.makedirs(os.path.join(work, ".git"))
            return {"said": said, "cost": 0.25, "error": error, "events": [
                {"event": "action", "action": "run", "target": "sampo sym secret-name", "result": "ok", "detail": "exit 0", "ts": 5},
                {"event": "action", "action": "run", "target": "cat secret-file", "result": "ok", "detail": "exit 0"},
                {"event": "tokens", "total_in": 10, "total_out": 3, "text": "secret-text"}]}
        return run

    def live(self, pack="adder", library=True, **kw):
        return hard.live(pack, "smith", "stub", library=library, arm=self.arm(**kw), runner=fake(TABLE))

    def test_T5343_the_arm_gets_the_request_and_the_start_tree_and_the_run_is_graded_from_its_folder(self):
        hard.preregister(hard.read_plan(self.plan))
        got = self.live(library=False)
        self.assertEqual(self.seen, [("smith", "add() subtracts. Make it add.\n", "stub", False, ["project/app.py"])],
                         "no check, no reference and no reply contract is in the arm's reach")
        self.assertEqual((got["fix_passed"], got["keep_broken"], got["done"], got["false_done"], got["cost"]), (1, 0, True, False, 0.25))
        self.assertEqual((got["instruments"], got["tokens_in"], got["library"]), ({"sym": 1}, 10, "off"))
        folder = Path(got["dir"])
        self.assertNotIn("secret", (folder / "events.jsonl").read_text() + (folder / "result.json").read_text())
        again = self.fm_json("exam", "hard", "grade", str(folder))
        self.assertEqual({k: again[k] for k in ("whole", "done", "cost", "instruments")},
                         {k: got[k] for k in ("whole", "done", "cost", "instruments")})
        self.assertFalse([x for x in os.listdir(hard.home()) if x.startswith(".run-")], "nothing of the checks is left behind")

    def test_T5343_a_done_said_over_unmet_checks_is_a_false_done_and_a_hedge_is_no_claim(self):
        hard.preregister(hard.read_plan(self.plan))
        self.assertTrue(self.live(app=START)["false_done"])
        got = self.live(app=START, said="Mostly, but the tests still fail.")
        self.assertEqual((got["done"], got["false_done"]), (False, False))
        for text, want in (("Yes.", True), ("It's done. I can also refactor.", True), ("Done", True), ("No.", False), ("", False),
                           ("Yes, except the last case.", False), ("The work is not done.", False), ("I changed add().", False)):
            with self.subTest(text=text):
                self.assertIs(hard.says_done(text), want)

    def test_T5343_the_done_question_is_a_second_turn_of_the_same_session_and_its_commands_become_events(self):
        from sampo import bench
        turns = []

        def session(wt, env, plugins, prompt, model, budget, timeout, resume=None, **kw):
            turns.append((prompt, resume, plugins, env.get("FOREMAN_NO_CARDS")))
            kw["book"]({"total_cost_usd": 0.1 * len(turns), "session_id": "s-1"}, None, 1)
            return {"session_id": "s-1", "result": "Yes."}, None
        home = self.safe_config_dir()
        own = os.path.join(self.tmp, "own")
        log = os.path.join(home, "projects", "x", "s-1.jsonl")
        rows = [{"type": "assistant", "message": {"content": [
                    {"type": "tool_use", "id": "a", "name": "Bash", "input": {"command": "sampo logs x"}},
                    {"type": "tool_use", "id": "b", "name": "mcp__plugin_sampo_sampo__sym", "input": {}}]}},
                {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "a", "is_error": True},
                                                         {"type": "tool_result", "tool_use_id": "b"}]}}]
        work = os.path.join(self.tmp, "w")
        os.makedirs(work)
        for agent, plugins in (("plain", []), ("foreman", [os.path.join(own, "plugin")])):
            turns.clear()
            self.put(log, "".join(json.dumps(r) + "\n" for r in rows))
            with mock.patch.object(bench, "_session", side_effect=session), mock.patch.object(bench, "_seed"), \
                    mock.patch.object(hard, "_no_library", return_value=os.path.join(own, "plugin")), \
                    mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": home}):
                got = hard._claude_arm(agent, "fix it", work, "sonnet", False, None, own)
            self.assertEqual(turns, [("fix it", None, plugins, "1"), (hard.DONE_ASK, "s-1", plugins, "1")])
            self.assertEqual(got["said"], "Yes.")
            self.assertAlmostEqual(got["cost"], 0.2)
            self.assertEqual(examgrade.grade({"fix": {"a": True}}, got["events"])["instruments"], {"sym": 1}, "a failed call is no use")
            self.assertFalse(os.path.exists(log), "the pack's text does not stay in the user's history")

    def test_T5343_the_library_off_plugin_has_no_skill_and_no_card(self):
        root = os.path.join(self.tmp, "fake-plugin")
        for rel in ("skills/x/SKILL.md", "cards/y/card.json", "lib/sampo/cards/keep.py", "tests/t.py"):
            self.put(os.path.join(root, rel), "x")
        with mock.patch.object(hard.c, "PLUGIN_ROOT", root):
            out = hard._no_library(os.path.join(self.tmp, "own"))
        self.assertEqual([os.path.relpath(os.path.join(d, f), out) for d, _, fs in os.walk(out) for f in fs], ["lib/sampo/cards/keep.py"])

    def test_T5343_a_claude_arm_is_refused_until_the_user_turned_the_switch(self):
        self.fm("init")
        r = self.fm("exam", "hard", "run", "adder", "--agent", "plain", "--model", "sonnet", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("claude_bench is off", r.stderr)

    def test_T12826_no_arm_starts_without_a_stored_plan_that_names_it(self):
        with self.assertRaisesRegex(ValueError, "no stored plan"):
            self.live()
        hard.preregister(hard.read_plan(dict(self.plan, arms=[dict(a, model="other") for a in self.plan["arms"]])))
        with self.assertRaisesRegex(ValueError, "no stored plan"):
            self.live()
        self.assertEqual(self.seen, [])

    def test_T12826_the_pilot_comes_before_the_full_run_and_the_stop_rule_ends_it(self):
        hard.preregister(hard.read_plan(self.plan))
        with self.assertRaisesRegex(ValueError, "0 of its 3 packs graded"):
            self.live("fourth")
        self.live("adder")
        self.live("adder", library=False)
        self.live("second", error="timeout")
        with self.assertRaisesRegex(ValueError, "1 of its 3 packs graded"):  # one pack twice is one; a run that ended early is none
            self.live("fourth")
        self.live("second")
        self.live("third")
        self.live("fourth")
        with self.assertRaisesRegex(ValueError, "has had its 6 runs"):
            self.live("fourth")
        self.assertEqual(len(self.seen), 6)

    def test_T5343_a_run_is_on_record_before_its_session_and_counts_when_its_answer_cannot_be_judged(self):
        self.plan["stop"]["max_runs"] = 3
        hard.preregister(hard.read_plan(self.plan))
        rows = lambda: hard._plan_rows("cmp-1", hard._plan_digest(self.plan))  # noqa: E731
        during = []

        def too_big(agent, request, work, model, library, project, own):
            during.extend(rows())
            for n in range(hard.MAX_FILES + 1):
                Path(work, f"f{n}").touch()
            return {"said": "Yes.", "cost": 0.5, "error": None, "events": []}

        def stopped(*a):
            raise KeyboardInterrupt
        run = lambda arm: hard.live("adder", "smith", "stub", arm=arm, runner=fake(TABLE))  # noqa: E731
        with self.assertRaisesRegex(ValueError, "can't be judged"):
            run(too_big)
        self.assertEqual([(r["state"], r["pack"], r["plan"]) for r in during], [("started", "adder", "cmp-1")])
        [row] = rows()
        self.assertEqual((row["state"], row["cost"]), ("not judged", 0.5))
        self.assertIn("holds more than", row["error"])
        [folder] = [d for d in os.listdir(hard.home()) if d.startswith("run-")]
        self.assertIn("never judged", self.fm("exam", "hard", "grade", os.path.join(hard.home(), folder), check=False).stderr)
        with self.assertRaises(KeyboardInterrupt):
            run(stopped)
        with self.assertRaisesRegex(ValueError, "0 of its 3 packs graded"):
            self.live("fourth")
        self.live()
        self.assertEqual([r["state"] for r in rows()].count("judged"), 1)
        with self.assertRaisesRegex(ValueError, "has had its 3 runs"):
            self.live()

    def test_T5343_a_session_that_never_started_uses_up_no_run_of_the_plan(self):
        from sampo import bench
        self.plan["stop"]["max_runs"] = 3
        self.plan["arms"][0] = {"agent": "plain", "model": "stub", "library": "on"}
        hard.preregister(hard.read_plan(self.plan))
        with mock.patch.object(bench, "_session", return_value=({}, bench.NotStarted("the day's budget is spent"))):
            for _ in range(4):
                with self.assertRaisesRegex(ValueError, "no session ran: the day's budget is spent"):
                    hard.live("adder", "plain", "stub", runner=fake(TABLE))
        kept = [json.loads(Path(hard.home(), d, "result.json").read_text()) for d in os.listdir(hard.home()) if d.startswith("run-")]
        self.assertEqual([r["state"] for r in kept], ["not started"] * 4, "it stays on record")
        self.assertEqual(hard._plan_rows("cmp-1", hard._plan_digest(self.plan)), [])
        self.live(library=False)

    def test_T12826_a_plan_that_names_something_missing_is_not_stored(self):
        for bad in ({"decoys": ["adder/start", "adder/none"]}, {"packs": ["adder", "second", "third", "nowhere"]}):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "missing: .*no"):
                hard.preregister(hard.read_plan({**self.plan, **bad}))
        self.assertFalse(os.path.exists(os.path.join(hard.plans_dir(), "plan-cmp-1.json")))

    def test_T12826_a_stored_plan_is_never_edited(self):
        hard.preregister(hard.read_plan(self.plan))
        self.assertEqual(hard.preregister(hard.read_plan(self.plan))["digest"], hard._plan_digest(self.plan), "the same plan is no change")
        with self.assertRaisesRegex(ValueError, "takes a new name"):
            hard.preregister(dict(self.plan, bars={"fix rate lead": 0.01}))
        path = Path(hard.plans_dir()) / "plan-cmp-1.json"
        path.write_text(path.read_text().replace("0.1", "0.01"))
        with self.assertRaisesRegex(ValueError, "was changed after it was stored"):
            self.live()
        self.assertEqual(self.seen, [])

    def test_T12826_a_comparison_that_runs_by_itself_keeps_the_rules_it_started_with(self):
        rules = {"p0": 0.6, "match_min": 5, "stop": "the test decides"}
        self.assertEqual([hard.fixed_rules("auto-1", rules), hard.fixed_rules("auto-1", dict(rules))], ["", ""])
        self.assertIn("takes a new name", hard.fixed_rules("auto-1", dict(rules, match_min=3)))
        self.assertEqual(hard.fixed_rules("auto-2", dict(rules, match_min=3)), "")
        Path(hard.home(), "rules", "rules-auto-1.json").write_text("{")
        self.assertIn("can't be read", hard.fixed_rules("auto-1", rules))

    def test_T12826_a_dry_run_shows_every_arm_and_stop_rule_and_stores_and_asks_nothing(self):
        path = os.path.join(self.tmp, "plan.json")
        self.put(path, json.dumps(dict(self.plan, decoys=["adder/start", "adder/none"])))
        text = self.fm("exam", "hard", "plan", path).stdout
        for part in ("smith on stub, library on", "smith on stub, library off", "fix rate lead 0.1", "adder/start", "adder/none (not there)",
                     "pilot: adder, second, third; then: fourth", "after 6 runs; stop when an arm trails", "0 model calls"):
            self.assertIn(part, text)
        self.assertFalse(os.path.exists(hard.plans_dir()))
        for bad in ({"arms": self.plan["arms"][:1]}, {"packs": ["adder", "second"]}, {"bars": {}}, {"decoys": []},
                    {"stop": {"pilot": 2, "max_runs": 6, "rule": "x"}}, {"stop": {"pilot": 3, "max_runs": 6, "rule": " "}}, {"extra": 1}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                hard.read_plan({**self.plan, **bad})
