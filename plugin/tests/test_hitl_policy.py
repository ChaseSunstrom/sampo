"""T-10552: the stage table. hitl.policy_for(p, stage, task) answers auto, ask, notify or off for each of the seven stages
from the task key, the project's meta, the machine profile and the default the autonomy level implies, with ask winning
over auto and an organization floor only tightening; off is refused at build and land; sampo gate show, set and explain
read and write it and name the deciding layer."""
import json
import os
from unittest import mock

from helpers import SampoTestCase

from sampo import core as c
from sampo import hitl


class Fixture(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def task(self, tier="S"):
        r = self.fm("task", "new", "a thing", "--type", "FEATURE", "--tier", tier, "--ac", "it works :: true",
                    "--step", "do it", "--json")
        return json.loads(r.stdout)["id"]

    def settings(self, **keys):  # the machine profile's settings.json, as the user's machine holds it
        from sampo import profile
        os.makedirs(profile.folder(), exist_ok=True)
        with open(profile.settings_path(), "w", encoding="utf-8") as f:
            json.dump(keys, f)

    def settings_stages(self):
        from sampo import profile
        with open(profile.settings_path(), encoding="utf-8") as f:
            return json.load(f).get("stages")

    def project(self, **stages):
        meta = c.read_meta(self.p)
        meta["stages"] = stages
        c.write_meta(self.p, meta)

    def task_key(self, tid, stage, mode):
        b = c.find_brief(self.p, tid)
        b.meta[f"stage_{stage}"] = mode
        c.save_brief(self.p, b)

    def mode(self, stage, task=None):
        return hitl.policy_for(self.p, stage, task)["mode"]


class Shape(Fixture):
    def test_each_of_the_seven_stages_answers_a_mode_with_every_key(self):
        self.assertEqual(hitl.STAGES, ("intake", "plan", "build", "review", "land", "ship", "outward"))
        self.assertEqual(hitl.MODES, ("auto", "ask", "notify", "off"))
        for stage in hitl.STAGES:
            with self.subTest(stage=stage):
                got = hitl.policy_for(self.p, stage)
                self.assertIn(got["mode"], hitl.MODES)
                self.assertEqual(set(got), {"mode", "timeout", "on_timeout", "channels", "why", "layer"})
                self.assertEqual(got["layer"], "default")
                self.assertGreater(got["timeout"], 0)
                self.assertEqual(got["on_timeout"], "pause")
                self.assertTrue(got["channels"] and got["why"])

    def test_an_unknown_stage_is_refused_with_the_list(self):
        with self.assertRaises(c.PolicyError) as e:
            hitl.policy_for(self.p, "deploy")
        self.assertIn("intake, plan, build, review, land, ship, outward", str(e.exception))


class Defaults(Fixture):
    def test_the_default_follows_the_autonomy_level_and_the_task(self):
        s, big = self.task("S"), self.task("L")
        self.assertEqual(self.mode("plan", s), "auto")
        self.assertEqual(self.mode("plan", big), "ask")  # standard: an L plan waits for the user (needs_approval)
        self.assertEqual(self.mode("plan"), "auto")  # no task named: nothing to hold
        self.assertEqual(self.mode("outward"), "ask")
        for stage in ("intake", "build", "review", "land", "ship"):
            self.assertEqual(self.mode(stage, big), "auto", stage)  # as before: only the plan and outward ask by default
        c.update_meta(self.p, autonomy="full")
        self.assertEqual(self.mode("plan", big), "auto")
        self.assertEqual(self.mode("outward"), "auto")
        self.assertIn("full", " ".join(hitl.policy_for(self.p, "outward")["why"]))

    def test_a_task_id_stands_for_its_brief(self):
        big = self.task("L")
        self.assertEqual(self.mode("plan", big), "ask")
        self.assertEqual(self.mode("plan", c.find_brief(self.p, big)), "ask")
        self.assertEqual(self.mode("plan", "T-9999"), "auto")  # no such task: no task layer, no default hold


class Layers(Fixture):
    def test_the_machine_profile_is_a_layer_over_the_default(self):
        self.settings(stages={"land": "ask"})
        got = hitl.policy_for(self.p, "land")
        self.assertEqual((got["mode"], got["layer"]), ("ask", "machine"))

    def test_project_over_machine_for_notify_and_off(self):
        self.settings(stages={"review": "notify"})
        self.project(review="off")
        self.assertEqual(self.mode("review"), "off")  # off at a nearer layer is not ask: precedence decides
        self.project(review="auto")
        self.assertEqual(self.mode("review"), "auto")  # neither is ask: the nearer layer decides

    def test_task_key_over_project_over_machine(self):
        tid = self.task("S")
        self.settings(stages={"review": "off"})
        self.project(review="notify")
        self.assertEqual(hitl.policy_for(self.p, "review")["layer"], "project")
        self.assertEqual(self.mode("review"), "notify")
        self.task_key(tid, "review", "off")
        got = hitl.policy_for(self.p, "review", tid)
        self.assertEqual((got["mode"], got["layer"]), ("off", "task"))
        self.assertEqual(self.mode("review"), "notify")  # the task key is that task's only

    def test_ask_wins_over_auto_at_every_layer(self):
        tid = self.task("S")
        self.settings(stages={"intake": "ask"})
        self.project(intake="auto")
        got = hitl.policy_for(self.p, "intake")
        self.assertEqual((got["mode"], got["layer"]), ("ask", "machine"))  # the nearer auto does not loosen it
        self.settings(stages={})
        self.project(ship="ask")
        self.task_key(tid, "ship", "auto")
        self.assertEqual(hitl.policy_for(self.p, "ship", tid)["mode"], "ask")
        self.task_key(tid, "ship", "notify")  # notify is no ask either
        self.assertEqual(hitl.policy_for(self.p, "ship", tid)["mode"], "ask")
        self.project(ship="auto")
        self.task_key(tid, "ship", "ask")  # a task key tightens any layer
        self.assertEqual(hitl.policy_for(self.p, "ship", tid)["layer"], "task")

    def test_a_table_entry_loosens_what_the_autonomy_default_asked(self):
        big = self.task("L")
        self.assertEqual(self.mode("plan", big), "ask")
        self.project(plan="auto")  # review of S-A6: an entry no words of the user's set frees no large plan
        got = hitl.policy_for(self.p, "plan", big)
        self.assertEqual((got["mode"], got["layer"]), ("ask", "default"))
        self.assertTrue(any("without the user's own words" in w for w in got["why"]))
        self.project(plan={"mode": "auto", "granted": "a-mac:plan"})
        c.update_meta(self.p, gate_grants=["a-mac:plan:project"])
        got = hitl.policy_for(self.p, "plan", big)
        self.assertEqual((got["mode"], got["layer"]), ("auto", "project"))

    def test_the_organization_floor_only_tightens(self):
        self.settings(org_stages={"land": "ask", "review": "notify", "ship": "auto"})
        self.assertEqual(hitl.policy_for(self.p, "land")["mode"], "ask")
        self.assertEqual(hitl.policy_for(self.p, "land")["layer"], "organization")
        self.project(land="auto", review="auto", ship="ask")
        self.assertEqual(self.mode("land"), "ask")  # the project's auto does not loosen the floor
        self.assertEqual(self.mode("review"), "notify")
        self.assertEqual(self.mode("ship"), "ask")  # a floor of auto is no floor: the project's ask stands
        self.assertEqual(hitl.policy_for(self.p, "ship")["layer"], "project")
        self.settings(org_stages={"review": "ask"}, stages={"review": "notify"})
        self.assertEqual(self.mode("review"), "ask")

    def test_the_floor_is_not_a_task_or_project_key(self):
        self.project(land="ask")  # a project saying ask is its own layer, never the organization's
        self.assertEqual(hitl.policy_for(self.p, "land")["layer"], "project")

    def test_a_corrupt_settings_file_fails_closed(self):
        from sampo import profile
        os.makedirs(profile.folder(), exist_ok=True)
        with open(profile.settings_path(), "w", encoding="utf-8") as f:
            f.write("{not json")
        got = hitl.policy_for(self.p, "build")
        self.assertEqual((got["mode"], got["layer"]), ("ask", "organization"))
        self.assertIn("unreadable", " ".join(got["why"]))

    def test_an_unknown_floor_mode_reads_as_ask(self):
        self.settings(org_stages={"land": "askk"})
        self.assertEqual(self.mode("land"), "ask")

    def test_a_floor_of_off_at_build_or_land_holds_for_a_human_not_nothing(self):
        self.settings(org_stages={"build": "off", "land": "off", "ship": "off"})
        self.assertEqual((self.mode("build"), self.mode("land")), ("ask", "ask"))
        self.assertEqual(self.mode("ship"), "off")  # legal where skipping loses nothing

    def test_a_state_override_ignores_the_project_and_machine_layers(self):
        self.settings(stages={"land": "off"}, org_stages={"review": "ask"})
        self.project(intake="off")
        with mock.patch.object(c, "consent_overridden", return_value=True):
            self.assertEqual(self.mode("intake"), "auto")
            self.assertEqual(self.mode("land"), "auto")
            self.assertEqual(self.mode("review"), "ask")  # tightening still holds


class Refusals(Fixture):
    def test_off_is_refused_for_build_and_land_in_every_layer(self):
        tid = self.task("S")
        for stage in ("build", "land"):
            for layer in ("project", "machine", "task"):
                with self.subTest(stage=stage, layer=layer), self.assertRaises(c.PolicyError) as e:
                    hitl.set_stage(self.p, stage, "off", layer=layer, task=tid)
                self.assertIn("off", str(e.exception))
                self.assertIn(stage, str(e.exception))

    def test_a_hand_written_off_at_build_or_land_is_ignored_and_says_why(self):
        tid = self.task("S")
        self.project(build="off", land="off")
        self.settings(stages={"build": "off"})
        self.task_key(tid, "land", "off")
        for stage in ("build", "land"):
            got = hitl.policy_for(self.p, stage, tid)
            self.assertEqual((got["mode"], got["layer"]), ("auto", "default"), stage)
            self.assertIn("refused", " ".join(got["why"]))

    def test_off_is_legal_where_skipping_loses_nothing(self):
        for stage in ("intake", "review", "ship", "outward"):
            hitl.set_stage(self.p, stage, "off", granted=True)
            self.assertEqual(self.mode(stage), "off", stage)

    def test_an_unknown_mode_or_stage_is_refused(self):
        with self.assertRaises(c.PolicyError):
            hitl.set_stage(self.p, "land", "always")
        with self.assertRaises(c.PolicyError):
            hitl.set_stage(self.p, "deploy", "ask")
        with self.assertRaises(c.PolicyError):
            hitl.set_stage(self.p, "land", "ask", layer="project", on_timeout="hang")
        with self.assertRaises(c.PolicyError):
            hitl.set_stage(self.p, "land", "ask", timeout=0)

    def test_a_task_layer_needs_a_task_that_exists(self):
        with self.assertRaises(c.PolicyError):
            hitl.set_stage(self.p, "plan", "ask", layer="task", task="T-9999")
        with self.assertRaises(c.PolicyError):
            hitl.set_stage(self.p, "plan", "ask", layer="task")


class Fields(Fixture):
    def test_timeout_on_timeout_and_channels_ride_the_deciding_layer(self):
        hitl.set_stage(self.p, "land", "ask", timeout=600, on_timeout="deny", channels=["terminal", "inbox"])
        got = hitl.policy_for(self.p, "land")
        self.assertEqual((got["timeout"], got["on_timeout"], got["channels"]), (600, "deny", ["terminal", "inbox"]))

    def test_a_field_the_deciding_layer_lacks_comes_from_the_next_one(self):
        self.settings(stages={"land": {"mode": "ask", "timeout": 120, "on_timeout": "proceed"}})
        self.project(land={"mode": "ask"})
        got = hitl.policy_for(self.p, "land")
        self.assertEqual((got["layer"], got["timeout"], got["on_timeout"]), ("project", 120, "proceed"))

    def test_bad_field_values_are_ignored_not_trusted(self):
        self.project(land={"mode": "ask", "timeout": "soon", "on_timeout": "shrug", "channels": ["ok", "a b", 7, "x" * 99]})
        got = hitl.policy_for(self.p, "land")
        self.assertEqual((got["mode"], got["timeout"], got["on_timeout"], got["channels"]), ("ask", 1800, "pause", ["ok"]))

    def test_a_huge_or_boolean_timeout_is_bounded(self):
        self.project(land={"mode": "ask", "timeout": 10 ** 12})
        self.assertEqual(hitl.policy_for(self.p, "land")["timeout"], hitl.TIMEOUT_MAX)
        self.project(land={"mode": "ask", "timeout": True})
        self.assertEqual(hitl.policy_for(self.p, "land")["timeout"], hitl.TIMEOUT_DEFAULT)
        self.project(land={"mode": "ask", "timeout": float("inf")})  # json.load reads Infinity; int(inf) would raise
        self.assertEqual(hitl.policy_for(self.p, "land")["timeout"], hitl.TIMEOUT_MAX)
        self.project(land={"mode": "ask", "timeout": float("nan")})
        self.assertEqual(hitl.policy_for(self.p, "land")["timeout"], hitl.TIMEOUT_DEFAULT)

    def test_a_malformed_table_reads_as_no_table(self):
        c.update_meta(self.p, stages=["land"])
        self.assertEqual(self.mode("land"), "auto")
        c.update_meta(self.p, stages={"land": 7, "plan": None})
        self.assertEqual(self.mode("land"), "auto")


class SetStage(Fixture):
    def test_set_writes_each_layer_and_unset_removes_it(self):
        tid = self.task("S")
        hitl.set_stage(self.p, "review", "ask")
        self.assertEqual(c.read_meta(self.p)["stages"]["review"]["mode"], "ask")
        hitl.set_stage(self.p, "review", "unset", granted=True)
        self.assertNotIn("review", c.read_meta(self.p).get("stages") or {})
        hitl.set_stage(self.p, "review", "notify", layer="machine")
        from sampo import profile
        with open(profile.settings_path(), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["stages"]["review"]["mode"], "notify")
        self.assertEqual(oct(os.stat(profile.settings_path()).st_mode & 0o777), "0o600")
        hitl.set_stage(self.p, "review", "ask", layer="task", task=tid)
        self.assertEqual(c.find_brief(self.p, tid).meta["stage_review"], "ask")
        hitl.set_stage(self.p, "review", "unset", layer="task", task=tid, granted=True)
        self.assertNotIn("stage_review", c.find_brief(self.p, tid).meta)

    def test_set_keeps_the_machine_files_other_keys(self):
        self.settings(autonomy="full", org_stages={"land": "ask"})
        hitl.set_stage(self.p, "review", "ask", layer="machine")
        from sampo import profile
        with open(profile.settings_path(), encoding="utf-8") as f:
            got = json.load(f)
        self.assertEqual((got["autonomy"], got["org_stages"]), ("full", {"land": "ask"}))

    def test_set_never_writes_the_organization_floor(self):
        with self.assertRaises(c.PolicyError):
            hitl.set_stage(self.p, "land", "ask", layer="organization")

    def test_a_set_is_a_ledger_event(self):
        hitl.set_stage(self.p, "review", "ask")
        events = c.ledger_events(self.p, kinds=("gate_set",))
        self.assertEqual((events[-1]["data"]["stage"], events[-1]["data"]["mode"], events[-1]["data"]["layer"]),
                         ("review", "ask", "project"))


class Cli(Fixture):
    def test_show_lists_all_seven_stages_with_their_deciding_layer(self):
        r = self.fm("gate", "show", "--json")
        got = json.loads(r.stdout)
        self.assertEqual(list(got["stages"]), list(hitl.STAGES))
        self.assertEqual({v["layer"] for v in got["stages"].values()}, {"default"})
        text = self.fm("gate", "show").stdout
        for stage in hitl.STAGES:
            self.assertIn(stage, text)

    def test_bare_gate_is_show(self):
        self.assertIn("outward", self.fm("gate").stdout)

    def test_set_then_show_and_explain_name_the_layer(self):
        self.fm("gate", "set", "land", "ask", "--timeout", "900", "--on-timeout", "deny")
        got = json.loads(self.fm("gate", "show", "land", "--json").stdout)["stages"]["land"]
        self.assertEqual((got["mode"], got["layer"], got["timeout"], got["on_timeout"]), ("ask", "project", 900, "deny"))
        text = self.fm("gate", "explain", "land").stdout
        self.assertIn("project", text)
        self.assertIn("ask", text)
        self.fm("gate", "set", "land", "notify", "--machine")  # ask wins: the machine's notify does not loosen the project's ask
        exp = json.loads(self.fm("gate", "explain", "land", "--json").stdout)
        self.assertEqual((exp["mode"], exp["layer"]), ("ask", "project"))
        self.assertTrue(any("machine" in line for line in exp["why"]))

    def test_set_for_a_task(self):
        tid = self.task("S")
        self.fm("gate", "set", "ship", "notify", "--task", tid)
        got = json.loads(self.fm("gate", "show", "ship", "--task", tid, "--json").stdout)["stages"]["ship"]
        self.assertEqual((got["mode"], got["layer"]), ("notify", "task"))
        self.assertEqual(json.loads(self.fm("gate", "show", "ship", "--json").stdout)["stages"]["ship"]["layer"], "default")

    def test_set_off_for_build_exits_two_and_says_why(self):
        r = self.fm("gate", "set", "build", "off", check=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("build", r.stderr + r.stdout)
        self.assertIn("off", r.stderr + r.stdout)

    def test_bad_words_are_usage_errors(self):
        for args in (("set",), ("set", "land"), ("set", "deploy", "ask"), ("explain",), ("explain", "deploy"),
                     ("show", "deploy"), ("set", "land", "ask", "--machine", "--task", "T-1")):
            with self.subTest(args=args):
                r = self.fm("gate", *args, check=False)
                self.assertNotEqual(r.returncode, 0)

    def test_why_is_a_flag_of_the_real_parser(self):
        from sampo import cli
        ns = cli.build_parser().parse_args(["gate", "set", "review", "auto", "--why", "set the review stage to auto"])
        self.assertEqual(ns.why, "set the review stage to auto")
        self.assertIsNone(cli.build_parser().parse_args(["gate", "show"]).why)
        r = self.fm("gate", "set", "review", "auto", "--why", "set the review stage to auto", check=False)
        self.assertNotIn("unrecognized", r.stderr)  # parsed; refused by the grant (no signed prompt in a child's ledger)

    def test_a_lane_or_pilot_only_tightens(self):
        self.fm("gate", "set", "review", "notify")
        pilot = {"FOREMAN_PILOT_HEADLESS": "1"}
        r = self.fm("gate", "set", "review", "auto", env=pilot, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(hitl.policy_for(self.p, "review")["mode"], "notify")
        r = self.fm("gate", "set", "review", "unset", env=pilot, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.fm("gate", "set", "review", "ask", env=pilot)  # tightening is allowed from there
        self.assertEqual(hitl.policy_for(self.p, "review")["mode"], "ask")
        r = self.fm("gate", "set", "review", "auto", check=False)  # T-10552 security: not even the main checkout loosens on its cwd
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--why", r.stderr + r.stdout)
        self.assertEqual(hitl.policy_for(self.p, "review")["mode"], "ask")


class Grant(Fixture):
    """T-10552 security: loosening a stage (a mode less strict than now, off, unset, on-timeout proceed, a longer timeout,
    a dropped channel) takes the user's own words, found in a signed prompt on the ledger, as `sampo ship auto on --why`
    does (T-5938); tightening is free anywhere; a lane, the headless pilot or a moved state loosens nothing."""

    SAID = "please set the review stage to auto"

    def say(self, text, session="s-1", headless=False):
        c.log_event(self.p, "prompt", data={"text": text, "mode": "default", "headless": headless}, session=session,
                    seal=c.prompt_sealer()[0])

    def gate(self, *words, why=None, env=None, lane=False, **kw):
        """`sampo gate WORDS` run in this process (the signed prompts verify under this test's own key, which a child never
        has): the refusal's text or "" ."""
        import argparse
        import contextlib
        import io
        from sampo import cli
        ns = dict(action=words[0], words=list(words[1:]), task=None, machine=False, timeout=None, on_timeout=None, channel=None,
                  why=why, json=False, project=None)
        ns.update(kw)
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(c, "caller_is_lane", return_value=lane), \
                mock.patch.dict(os.environ, env or {}), contextlib.redirect_stdout(io.StringIO()):
            try:
                hitl.cmd_gate(argparse.Namespace(**ns))
                return ""
            except (cli.UsageError, c.PolicyError) as e:
                return str(e) or "refused"

    def test_loosening_from_the_main_checkout_without_the_users_words_is_refused(self):
        self.project(review="ask")
        err = self.gate("set", "review", "auto")
        self.assertIn("--why", err)
        self.assertEqual(self.mode("review"), "ask")
        for words in (("review", "notify"), ("review", "off"), ("review", "unset")):
            with self.subTest(words=words):
                self.assertTrue(self.gate("set", *words))
                self.assertEqual(self.mode("review"), "ask")

    def test_with_the_users_words_the_same_loosening_passes_and_the_quote_is_kept(self):
        self.project(review="ask")
        self.say(self.SAID)
        self.assertEqual(self.gate("set", "review", "auto", why="set the review stage to auto"), "")
        self.assertEqual(self.mode("review"), "auto")
        ev = c.ledger_events(self.p, kinds=("gate_set",))[-1]["data"]
        self.assertEqual(ev["granted_by"], "the user's words")
        self.assertIn("review stage to auto", ev["why"])

    def test_the_quote_must_be_the_users_own_four_words_about_that_stage(self):
        self.project(review="ask", land="ask")
        self.say(self.SAID)
        for stage, why in (("review", "stage to auto"), ("review", "review"), ("review", "set the stage to auto from there"),
                           ("land", "set the review stage to auto"), ("review", "the user said it is fine for the stage"),
                           ("review", None)):
            with self.subTest(stage=stage, why=why):
                self.assertTrue(self.gate("set", stage, "auto", why=why))
        self.assertEqual((self.mode("review"), self.mode("land")), ("ask", "ask"))

    def test_a_prompt_that_is_not_a_plain_ask_is_no_grant(self):
        self.project(review="ask")
        for said in ("should I set the review stage to auto?", "never set the review stage to auto",
                     "do not set the review stage to auto yet", "please set the review stage to auto " + "x " * 400):
            self.say(said)
            with self.subTest(said=said[:40]):
                self.assertTrue(self.gate("set", "review", "auto", why="set the review stage to auto"))
        self.assertEqual(self.mode("review"), "ask")

    def test_a_prompt_a_program_sent_or_one_hand_written_is_no_grant(self):
        self.project(review="ask")
        self.say(self.SAID, headless=True)  # the lane pilot's prompt
        self.assertTrue(self.gate("set", "review", "auto", why="set the review stage to auto"))
        c.log_event(self.p, "prompt", data={"text": self.SAID, "mode": "default", "headless": False}, session="s-2")  # no MAC
        self.assertTrue(self.gate("set", "review", "auto", why="set the review stage to auto"))
        self.assertEqual(self.mode("review"), "ask")

    def test_an_old_prompt_is_no_grant(self):
        self.project(review="ask")
        self.say(self.SAID)
        with mock.patch.object(hitl, "GRANT_TTL", -1):
            self.assertIn("older", self.gate("set", "review", "auto", why="set the review stage to auto"))
        self.assertEqual(self.mode("review"), "ask")

    def test_a_grant_is_spent_once_per_stage_and_layer(self):
        self.project(review="ask", ship="ask")
        self.say("please set the review stage to auto and the ship stage to auto too")
        why = "set the review stage to auto and the ship stage to auto too"
        self.assertEqual(self.gate("set", "review", "auto", why=why), "")
        self.project(review="ask", ship="ask")
        self.assertIn("already", self.gate("set", "review", "auto", why=why))  # replayed
        self.assertEqual(self.mode("review"), "ask")
        self.assertEqual(self.gate("set", "ship", "auto", why=why), "")  # its own stage: its own spend

    def test_tightening_passes_from_everywhere_with_no_words(self):
        for lane in (False, True):
            for env in ({}, {"FOREMAN_PILOT_HEADLESS": "1"}):
                with self.subTest(lane=lane, env=env):
                    self.project()
                    self.assertEqual(self.gate("set", "review", "notify", lane=lane, env=env), "")
                    self.assertEqual(self.gate("set", "review", "ask", lane=lane, env=env), "")
                    self.assertEqual(self.gate("set", "land", "ask", lane=lane, env=env), "")
                    self.assertEqual(self.mode("review"), "ask")
        self.assertEqual(self.gate("set", "review", "ask", timeout=60, on_timeout="deny", channel=["terminal", "inbox"]), "")
        self.assertEqual(self.gate("set", "review", "ask", machine=True), "")

    def test_a_lane_a_pilot_or_a_marker_never_loosens_even_with_the_users_words(self):
        self.project(review="ask")
        self.say(self.SAID)
        why = "set the review stage to auto"
        for label, kw in (("lane cwd", {"lane": True}), ("headless pilot", {"env": {"FOREMAN_PILOT_HEADLESS": "1"}}),
                          ("pilot lane marker", {"env": {"FOREMAN_PILOT_LANE": "/x"}}),
                          ("pilot main marker", {"env": {"FOREMAN_PILOT_MAIN": "/x"}}),
                          ("sampo-prefixed marker", {"env": {"SAMPO_PILOT_HEADLESS": "1"}})):
            with self.subTest(label), mock.patch.object(c, "find_project", return_value=self.p):
                self.assertIn("lane", self.gate("set", "review", "auto", why=why, **kw))
                self.assertEqual(self.mode("review"), "ask")

    def test_a_state_override_loosens_nothing(self):
        self.project(review="ask")
        self.say(self.SAID)
        with mock.patch.object(c, "consent_overridden", return_value=True):
            self.assertTrue(self.gate("set", "review", "auto", why="set the review stage to auto"))
        self.assertEqual(self.mode("review"), "ask")

    def test_each_kind_of_loosening_needs_the_words(self):
        self.project(land={"mode": "ask", "timeout": 600, "on_timeout": "pause", "channels": ["terminal", "inbox"]})
        for label, kw in (("on-timeout proceed", {"on_timeout": "proceed"}), ("a longer timeout", {"timeout": 3600}),
                          ("a dropped channel", {"channel": ["inbox"]})):
            with self.subTest(label):
                self.assertIn("--why", self.gate("set", "land", "ask", **kw))
        before = c.read_meta(self.p)["stages"]["land"]
        self.assertEqual(before, {"mode": "ask", "timeout": 600, "on_timeout": "pause", "channels": ["terminal", "inbox"]})

    def test_the_machine_layer_loosens_only_on_the_words_too(self):
        self.settings(stages={"review": "ask"})
        self.assertIn("--why", self.gate("set", "review", "auto", machine=True))
        self.say(self.SAID)
        self.assertEqual(self.gate("set", "review", "auto", machine=True, why="set the review stage to auto"), "")
        self.assertEqual(self.mode("review"), "auto")

    def test_a_layers_own_entry_is_judged_not_the_merged_answer(self):
        """A nearer ask masks a looser write at a farther layer: the merged answer stays ask, but the layer itself loosened
        and surfaces the day the nearer entry goes."""
        tid = self.task()
        self.project(review="ask")
        self.settings(stages={"review": "ask"})
        self.task_key(tid, "review", "ask")
        for label, words, kw in (("machine auto under a project ask", ("review", "auto"), {"machine": True}),
                                 ("machine off under a project ask", ("review", "off"), {"machine": True}),
                                 ("machine unset under a project ask", ("review", "unset"), {"machine": True}),
                                 ("task auto under a project ask", ("review", "auto"), {"task": tid}),
                                 ("task unset under a project ask", ("review", "unset"), {"task": tid}),
                                 ("project notify under a machine ask", ("review", "notify"), {})):
            with self.subTest(label):
                self.assertIn("--why", self.gate("set", *words, **kw))
        self.assertEqual(self.settings_stages(), {"review": "ask"})
        self.assertEqual(c.read_meta(self.p)["stages"], {"review": "ask"})
        self.assertEqual(c.find_brief(self.p, tid).meta["stage_review"], "ask")
        # tightening a masked layer stays free
        self.settings(stages={"review": "notify"})
        self.assertEqual(self.gate("set", "review", "ask", machine=True), "")

    def test_timeout_and_on_timeout_are_judged_together(self):
        """With on-timeout proceed in effect a shorter timeout goes on sooner: a loosening; deny > pause > proceed."""
        self.project(land={"mode": "ask", "timeout": 600, "on_timeout": "proceed"})
        self.assertIn("--why", self.gate("set", "land", "ask", timeout=60))
        self.project(land={"mode": "ask", "timeout": 600, "on_timeout": "pause"})
        self.assertEqual(self.gate("set", "land", "ask", timeout=60), "")  # pause: shorter is stricter
        self.assertIn("--why", self.gate("set", "land", "ask", timeout=3600))
        self.project(land={"mode": "ask", "timeout": 600, "on_timeout": "deny"})
        self.assertIn("--why", self.gate("set", "land", "ask", on_timeout="pause"))  # deny to pause is a loosening
        self.assertEqual(c.read_meta(self.p)["stages"]["land"]["on_timeout"], "deny")
        self.project(land={"mode": "ask", "timeout": 600, "on_timeout": "pause"})
        self.assertEqual(self.gate("set", "land", "ask", on_timeout="deny"), "")
        self.assertEqual(c.read_meta(self.p)["stages"]["land"]["on_timeout"], "deny")

    def test_off_to_ask_tightens_and_needs_no_words(self):
        self.project(review="off")
        self.assertEqual(self.gate("set", "review", "ask"), "")
        self.assertEqual(self.mode("review"), "ask")

    def test_the_quote_names_the_target_mode(self):
        self.project(review="ask", land={"mode": "ask", "on_timeout": "pause"})
        self.say("please set the review stage to something else")
        self.say("please let the land stage move on")
        for words, why, kw in ((("review", "auto"), "set the review stage to something else", {}),
                               (("review", "unset"), "set the review stage to something else", {}),
                               (("land", "ask"), "let the land stage move on", {"on_timeout": "proceed"})):
            with self.subTest(words=words, kw=kw):
                self.assertIn("auto" if words[1] == "auto" else "unset" if words[1] == "unset" else "proceed",
                              self.gate("set", *words, why=why, **kw))
        self.assertEqual(self.mode("review"), "ask")
        self.say("please let the land stage proceed on timeout")
        self.assertEqual(self.gate("set", "land", "ask", why="let the land stage proceed on timeout", on_timeout="proceed"), "")
        self.say("please set the review stage to off for now")
        self.assertIn("auto", self.gate("set", "review", "auto", why="set the review stage to off for now"))  # off is not auto
        self.assertEqual(self.gate("set", "review", "off", why="set the review stage to off for now"), "")

    def test_a_grant_is_spent_per_prompt_and_stage_across_layers(self):
        self.project(review="ask")
        self.settings(stages={"review": "ask"})
        self.say(self.SAID)
        why = "set the review stage to auto"
        self.assertEqual(self.gate("set", "review", "auto", why=why), "")
        self.assertIn("already", self.gate("set", "review", "auto", machine=True, why=why))
        self.assertEqual(self.settings_stages(), {"review": "ask"})

    def test_settings_json_has_one_writer_at_a_time(self):
        """`sampo autonomy --standing` and `gate set --machine` both rewrite settings.json: each takes the profile folder's
        lock, so neither drops the other's key."""
        from sampo import profile
        seen = []
        real = c.lock

        def spy(directory, *a, **kw):
            seen.append(directory)
            return real(directory, *a, **kw)
        self.settings(stages={"review": "ask"})
        with mock.patch.object(c, "lock", spy):
            profile.set_standing_autonomy("full")
            self.assertEqual(self.gate("set", "land", "ask", machine=True), "")
        self.assertEqual([d for d in seen if d == profile.folder()], [profile.folder(), profile.folder()])
        got = self.settings_stages()
        self.assertEqual(sorted(got), ["land", "review"])

    def test_the_default_plan_hold_is_not_loosened_by_a_project_notify(self):
        self.task("L")
        self.assertIn("--why", self.gate("set", "plan", "notify"))  # standard autonomy holds an L plan: notify would free it
        self.assertNotIn("plan", c.read_meta(self.p).get("stages") or {})

    def test_a_quote_is_a_whole_sentence_of_the_prompt_holding_the_instruction(self):
        """T-10552 03:18: words lifted from a prompt that merely mentions the stage grant nothing; the quote is a whole
        sentence of a signed prompt, and in it the stage and the target mode stand as an instruction."""
        self.project(review="ask", plan="ask")
        self.say("the plan stage is slow today, I think. please set the review stage to auto. but not now")
        self.say("the plan stage is slow today, I think, so the auto mode would help")
        for stage, mode, why in (
                ("plan", "auto", "the plan stage is slow today, I think"),  # mentions the stage, no instruction
                ("plan", "auto", "the plan stage is slow today, I think, so the auto mode would help"),  # no instruction verb
                ("review", "auto", "set the review stage to auto"),  # the prompt's sentence holds a negation elsewhere
                ("review", "auto", "review stage to auto"),  # a fragment
                ("review", "auto", "please set the review stage to auto. but not now"),  # spans two sentences
                ("review", "off", "please set the review stage to auto")):  # names a different mode
            with self.subTest(stage=stage, mode=mode, why=why):
                self.assertTrue(self.gate("set", stage, mode, why=why))
        self.assertEqual((self.mode("review"), self.mode("plan")), ("ask", "ask"))

    def test_a_whole_sentence_passes_and_a_fragment_or_a_neighbour_sentence_does_not(self):
        self.project(review="ask", plan="ask", ship="ask")
        self.say("It is slow here! Set the plan stage to auto\nthanks a lot")
        self.assertTrue(self.gate("set", "plan", "auto", why="set the plan stage to"))  # a fragment
        self.assertTrue(self.gate("set", "plan", "auto", why="stage to auto thanks a lot"))  # across a line break
        self.assertTrue(self.gate("set", "plan", "auto", why="slow here set the plan stage to auto"))  # across sentences
        self.assertEqual(self.gate("set", "plan", "auto", why="Set the plan stage to auto."), "")  # whole, any case, any end
        self.say("make the ship stage automatic. also the review stage to auto。 whatever")
        self.assertEqual(self.gate("set", "ship", "auto", why="make the ship stage automatic"), "")
        self.assertTrue(self.gate("set", "review", "auto", why="also the review stage to auto"))  # no instruction verb
        self.assertTrue(self.gate("set", "review", "auto", why="also the review stage to auto。 whatever"))  # unicode stop
        self.assertEqual((self.mode("plan"), self.mode("ship"), self.mode("review")), ("auto", "auto", "ask"))

    def test_a_sentence_in_the_past_or_a_condition_is_no_instruction(self):
        self.project(review="ask")
        for said in ("the review stage was set to auto yesterday", "if the review stage is set to auto we save time",
                     "maybe set the review stage to auto at some point", "I wonder whether to set the review stage to auto"):
            self.say(said)
            with self.subTest(said=said):
                self.assertTrue(self.gate("set", "review", "auto", why=said))
        self.assertEqual(self.mode("review"), "ask")

    def test_the_quote_is_redacted_and_capped_in_the_ledger(self):
        self.project(review="ask")
        said = "please set the review stage to auto " + "token=sk-" + "a1b2c3d4e5f6" * 4
        self.say(said)
        self.assertEqual(self.gate("set", "review", "auto", why=said), "")
        ev = c.ledger_events(self.p, kinds=("gate_set",))[-1]["data"]
        self.assertNotIn("a1b2c3d4e5f6a1b2c3d4e5f6", ev["why"])
        self.assertLessEqual(len(ev["why"]), 300)
