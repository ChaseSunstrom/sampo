"""T-5835 (part 1 of T-5768): the spawn table. One pure module says which model each agent type runs on, fills a spawn
that named none, and refuses a lookup sent to a general agent; the hook, the headless builders and the cost view read it."""
import contextlib
import io
import json
import os
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the import path)
from sampo import core as c
from sampo import spawn

AGENTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agents")
HAIKU = ("scout", "resolver", "Explore", "claude-code-guide", "Plan")  # resolver follows its agent file (haiku)
# Sampo's agents and Plan all default to haiku now (T-6101): their files and the TABLE say so.
AGENT_FILES = ("builder", "reviewer", "recon", "fixer", "reproducer")


def spawn_of(type_=None, prompt="Where is cmd_x defined?", **more):
    d = {"description": "look", "prompt": prompt}
    if type_ is not None:
        d["subagent_type"] = type_
    d.update(more)
    return d


class Fill(unittest.TestCase):
    def setUp(self):
        env = {k: v for k, v in os.environ.items() if k != "SAMPO_SPAWN_TABLE"}
        p = mock.patch.dict(os.environ, env, clear=True)
        p.start()
        self.addCleanup(p.stop)

    def test_fill_gives_each_type_its_table_model(self):
        for t in HAIKU:
            with self.subTest(t=t):
                self.assertEqual(spawn.fill(spawn_of(t))["model"], "haiku")
        for t in AGENT_FILES:
            with self.subTest(t=t):
                self.assertEqual(spawn.fill(spawn_of(t))["model"], "haiku")

    def test_fill_reads_sampo_and_foreman_namespaced_types(self):
        for ns in ("sampo", "foreman"):
            self.assertEqual(spawn.fill(spawn_of(ns + ":scout"))["model"], "haiku")
            self.assertEqual(spawn.fill(spawn_of(ns + ":builder"))["model"], "haiku")
        self.assertEqual(spawn.model_for("sampo:scout"), "haiku")
        self.assertEqual(spawn.model_for("scout"), "haiku")

    def test_fill_leaves_an_explicit_model_alone(self):
        for model in ("opus", "sonnet", "haiku", "claude-opus-4-1"):
            tin = spawn_of("scout", model=model)
            out = spawn.fill(tin)
            self.assertEqual(out["model"], model)
            self.assertEqual(out, tin)

    def test_fill_keeps_the_other_fields_and_never_changes_its_input(self):
        tin = spawn_of("scout", run_in_background=True)
        before = dict(tin)
        out = spawn.fill(tin)
        self.assertEqual(tin, before, "the input stays as it came")
        self.assertEqual({k: v for k, v in out.items() if k != "model"}, before)

    def test_fill_an_unknown_spawn_is_returned_untouched(self):  # a named type the table lacks (an untyped one: UntypedHaiku)
        for tin in (spawn_of("some-plugin:thing"), spawn_of("unknown-type")):
            with self.subTest(tin=tin):
                self.assertIs(spawn.fill(tin), tin)
                self.assertNotIn("model", tin)

    def test_fill_a_blank_model_counts_as_none(self):
        self.assertEqual(spawn.fill(spawn_of("scout", model=""))["model"], "haiku")
        self.assertEqual(spawn.fill(spawn_of("scout", model=None))["model"], "haiku")

    def test_fill_off_switch_returns_the_input_untouched(self):
        for off in ("off", "OFF", "0", "false"):
            with mock.patch.dict(os.environ, {"SAMPO_SPAWN_TABLE": off}):
                tin = spawn_of("scout")
                self.assertFalse(spawn.enabled())
                self.assertIs(spawn.fill(tin), tin)
                self.assertNotIn("model", tin)
        with mock.patch.dict(os.environ, {"SAMPO_SPAWN_TABLE": "on"}):
            self.assertTrue(spawn.enabled())
            self.assertEqual(spawn.fill(spawn_of("scout"))["model"], "haiku")
        self.assertTrue(spawn.enabled(), "unset: on")

    def test_fill_malformed_input_never_raises(self):
        for bad in (None, "x", 7, [], [1], {"subagent_type": 5}, {"subagent_type": ["scout"]},
                    {"subagent_type": "a:b:c:scout"}):
            with self.subTest(bad=bad):
                self.assertIs(spawn.fill(bad), bad)
        self.assertEqual(spawn.fill({"subagent_type": "sampo:scout", "model": 5})["model"], "haiku",
                         "a non-string model names none (T-6308): the table fills it, so it can't reach the harness as it came")
        self.assertEqual(spawn.fill({})["model"], "haiku", "an empty launch is untyped: haiku (T-6308)")
        self.assertEqual(spawn.fill({"subagent_type": None})["model"], "haiku", "a None type is untyped (T-6308)")

    def test_the_table_names_only_models_a_spawn_accepts(self):
        for t, m in spawn.TABLE.items():
            self.assertIn(m, ("haiku", "sonnet", "opus"), t)
        self.assertIsNone(spawn.model_for("general-purpose"))
        self.assertIsNone(spawn.model_for(None))
        self.assertIsNone(spawn.model_for(["scout"]))


def frontmatter_model(path):
    """The `model:` line of a file's frontmatter, read independently of spawn.py."""
    with open(path) as f:
        lines = f.read().split("\n")
    if lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            return None
        if line.startswith("model:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return None


class AgentFiles(unittest.TestCase):
    """T-5835: plugin/agents/*.md frontmatter is the one source for Sampo's own agent types; the table holds built-ins."""

    def setUp(self):
        env = {k: v for k, v in os.environ.items() if k != "SAMPO_SPAWN_TABLE"}
        p = mock.patch.dict(os.environ, env, clear=True)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(spawn.reset)
        spawn.reset()

    def test_fill_every_agent_file_with_a_model_line_resolves_to_that_model(self):
        names = sorted(f for f in os.listdir(AGENTS) if f.endswith(".md"))
        self.assertGreaterEqual(len(names), 8)
        seen = 0
        for f in names:
            model = frontmatter_model(os.path.join(AGENTS, f))
            if not model:
                continue
            seen += 1
            for t in (f[:-3], "sampo:" + f[:-3], "foreman:" + f[:-3]):
                with self.subTest(t=t):
                    self.assertEqual(spawn.fill(spawn_of(t))["model"], model)
                    self.assertEqual(spawn.model_for(t), model)
        self.assertGreaterEqual(seen, 8)

    def test_fill_the_table_holds_no_row_for_a_sampo_agent(self):
        self.assertEqual({t for t in spawn.TABLE if t.startswith("fm-")}, set())

    def test_fill_a_changed_agent_file_changes_the_model_after_a_reset(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "fm-x.md"), "w") as f:
                f.write("---\nname: fm-x\ndescription: d\nmodel: opus\n---\nbody\n")
            with open(os.path.join(d, "fm-nomodel.md"), "w") as f:
                f.write("---\nname: fm-nomodel\ndescription: d\n---\nbody model: haiku\n")
            with mock.patch.object(spawn, "AGENTS_DIR", d):
                spawn.reset()
                self.assertEqual(spawn.fill(spawn_of("fm-x"))["model"], "opus")
                tin = spawn_of("fm-nomodel")
                self.assertIs(spawn.fill(tin), tin, "a body line is no frontmatter")
                tin = spawn_of("scout")
                self.assertIs(spawn.fill(tin), tin, "an agent the folder lacks has no row")
            spawn.reset()

    def test_fill_a_missing_or_unreadable_agents_dir_falls_back_to_the_table_without_raising(self):
        with tempfile.TemporaryDirectory() as d:
            afile = os.path.join(d, "afile")
            with open(afile, "w") as f:
                f.write("x")
            for bad in (os.path.join(d, "nope"), afile, None, ""):
                with self.subTest(bad=bad), mock.patch.object(spawn, "AGENTS_DIR", bad):
                    spawn.reset()
                    self.assertEqual(spawn.fill(spawn_of("Explore"))["model"], "haiku")
                    self.assertEqual(spawn.fill(spawn_of("Plan"))["model"], "haiku")
                    tin = spawn_of("scout")
                    self.assertIs(spawn.fill(tin), tin)
                    self.assertIsNone(spawn.model_for("builder"))
                    self.assertIsNone(spawn.lookup_refusal(spawn_of("scout")))
                    self.assertIn("scout", spawn.lookup_refusal(spawn_of(None, prompt="Where is x?")))

    def test_fill_a_binary_or_odd_agent_file_never_raises(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "bin.md"), "wb") as f:
                f.write(b"---\n\xff\xfe\nmodel: haiku\n---\n")
            with open(os.path.join(d, "empty.md"), "w"):
                pass
            os.mkdir(os.path.join(d, "dir.md"))
            with open(os.path.join(d, "ok.md"), "w") as f:
                f.write("---\nname: ok\nmodel: 'sonnet'\n---\n")
            with mock.patch.object(spawn, "AGENTS_DIR", d):
                spawn.reset()
                self.assertEqual(spawn.fill(spawn_of("ok"))["model"], "sonnet")
                self.assertEqual(spawn.fill(spawn_of("bin"))["model"], "haiku")
            spawn.reset()

    def test_fill_reads_the_agents_dir_once_per_process(self):
        real = os.listdir
        calls = []

        def counting(p="."):
            calls.append(p)
            return real(p)
        with mock.patch.object(os, "listdir", counting):
            spawn.reset()
            for _ in range(5):
                spawn.fill(spawn_of("scout"))
                spawn.lookup_refusal(spawn_of(None))
                spawn.model_for("builder")
        self.assertEqual(len([c for c in calls if c == spawn.AGENTS_DIR]), 1)


class Lookup(unittest.TestCase):
    def setUp(self):
        env = {k: v for k, v in os.environ.items() if k != "SAMPO_SPAWN_TABLE"}
        p = mock.patch.dict(os.environ, env, clear=True)
        p.start()
        self.addCleanup(p.stop)

    LOOKUPS = ("Where is cmd_which defined?", "where is the ledger written", "Which files touch the budget gate?",
               "Find the file that defines HookCase", "find all callers of fm_edit", "Find where SAMPO_HOME is read.",
               "Which files use core.atomic_write? file:line only.")

    def test_lookup_a_lookup_prompt_to_a_general_or_untyped_agent_is_refused_naming_fm_scout(self):
        for p in self.LOOKUPS:
            for t in (None, "general-purpose", "", "sampo:general-purpose"):
                with self.subTest(p=p, t=t):
                    msg = spawn.lookup_refusal(spawn_of(t, prompt=p))
                    self.assertIsInstance(msg, str)
                    self.assertIn("scout", msg)

    def test_lookup_a_build_or_research_prompt_passes(self):
        for p in ("Implement a retry in sampo/ci.py and add a test", "Find and fix the off-by-one in budget.py",
                  "Find out why the hook is slow and explain the cause", "Investigate why test_hooks flakes",
                  "Write a script that finds all dead imports", "Refactor the ledger and find a better name for it",
                  "Review the diff and say which files need more tests", "Design a cache: where should it live and why?",
                  "Research how other tools do this", "", "   "):
            with self.subTest(p=p):
                self.assertIsNone(spawn.lookup_refusal(spawn_of("general-purpose", prompt=p)))

    def test_lookup_a_long_prompt_is_not_a_lookup(self):
        long = "Where is cmd_x defined? " + "Context about the whole migration we are in. " * 30
        self.assertIsNone(spawn.lookup_refusal(spawn_of(None, prompt=long)))

    def test_lookup_a_typed_agent_passes(self):
        for t in ("scout", "sampo:scout", "recon", "Explore", "Plan", "builder", c.ns_names("reviewer")[-1], "some:thing"):
            with self.subTest(t=t):
                self.assertIsNone(spawn.lookup_refusal(spawn_of(t, prompt="Where is cmd_x defined?")))

    def test_lookup_malformed_input_never_raises_and_gives_none(self):
        for bad in (None, "x", 7, [], {}, {"prompt": None}, {"prompt": 5}, {"prompt": ["where is x"]},
                    {"prompt": "Where is x?", "subagent_type": 5}, {"prompt": b"where is x"}, {"prompt": "\x00" * 50}):
            with self.subTest(bad=bad):
                self.assertIsNone(spawn.lookup_refusal(bad))

    def test_lookup_off_switch_refuses_nothing(self):
        with mock.patch.dict(os.environ, {"SAMPO_SPAWN_TABLE": "off"}):
            self.assertIsNone(spawn.lookup_refusal(spawn_of(None, prompt="Where is cmd_x defined?")))

    def test_lookup_the_refusal_names_the_namespaced_agent_to_call(self):
        msg = spawn.lookup_refusal(spawn_of("general-purpose", prompt="Which files touch the ledger?"))
        self.assertIn("sampo:scout", msg)
        self.assertLess(len(msg), 600)


class UntypedHaiku(unittest.TestCase):
    """T-6308: an untyped or general-purpose Agent launch that names no model inherits the session's Opus. The table fills it
    haiku (opus only with a ledger grant for its brief's task, T-6147) in bypassPermissions; any other mode denies it with
    the one-line fix that names the model to add, instead of passing it on. A Workflow stage that names no type or model
    is refused in every mode with a fix that names haiku."""

    def setUp(self):
        env = {k: v for k, v in os.environ.items() if k != "SAMPO_SPAWN_TABLE"}
        p = mock.patch.dict(os.environ, env, clear=True)
        p.start()
        self.addCleanup(p.stop)

    def rule(self, tin, mode="bypassPermissions"):
        from sampo import hooks
        with mock.patch.object(hooks, "_event"):
            return hooks._spawn_rule({"tool_input": tin, "permission_mode": mode})

    def test_fill_an_untyped_or_general_spawn_with_no_model_is_haiku(self):
        for t in (None, "", "general-purpose", "sampo:general-purpose"):
            with self.subTest(t=t):
                self.assertEqual(spawn.fill(spawn_of(t))["model"], "haiku")

    def test_fill_a_purpose_ui_or_design_stamp_alone_is_haiku_and_a_ledger_grant_is_opus(self):  # T-6147: the stamp grants nothing
        for stamp in ('purpose: ui', 'purpose: "design"'):
            with self.subTest(stamp=stamp):
                self.assertEqual(spawn.fill(spawn_of(None, prompt=f"{stamp}\n\nbuild the panel"))["model"], "haiku")
                self.assertEqual(spawn.fill(spawn_of(None, prompt=f"{stamp}\n\nbuild the panel"), ("opus",))["model"], "opus")

    def test_an_explicit_opus_is_kept_only_for_a_grant_and_a_stamp_is_no_grant(self):  # T-6147
        self.assertEqual(spawn.haiku(spawn_of(None, model="opus", prompt="purpose: ui\n\nlay it out"), "haiku")["model"],
                         "haiku")
        self.assertEqual(spawn.haiku(spawn_of(None, model="opus", prompt="purpose: ui\n\nlay it out"), "haiku", ("opus",))
                         ["model"], "opus")
        self.assertEqual(spawn.haiku(spawn_of(None, model="opus", prompt="lay it out"), "haiku")["model"], "haiku")

    def test_an_escalated_stamp_is_no_grant_and_a_sonnet_grant_keeps_sonnet(self):  # T-6147
        tin = spawn_of(None, model="sonnet", prompt="escalated: sonnet (2 failed rounds). build it")
        self.assertEqual(spawn.haiku(tin, "haiku")["model"], "haiku")
        self.assertEqual(spawn.haiku(tin, "haiku", ("sonnet",))["model"], "sonnet")
        self.assertEqual(spawn.haiku(tin, "haiku", ("opus",))["model"], "haiku")  # an opus grant keeps no sonnet launch

    def test_brief_task_reads_the_task_a_brief_launch_names(self):  # T-6147
        self.assertEqual(spawn.brief_task('prompt: "Read X (the brief of task T-6147)."'), "T-6147")
        self.assertIsNone(spawn.brief_task("Task text: escalated: sonnet and purpose: ui"))
        self.assertIsNone(spawn.brief_task(None))

    def test_a_typed_spawn_or_a_model_named_is_not_filled_as_untyped(self):
        tin = spawn_of("some-plugin:thing")
        self.assertIs(spawn.fill(tin), tin)
        self.assertEqual(spawn.fill(spawn_of("general-purpose", model="opus"))["model"], "opus")

    def test_bypass_fills_an_untyped_spawn_with_haiku_in_the_hook(self):
        for t in (None, "general-purpose"):
            with self.subTest(t=t):
                out = self.rule(spawn_of(t, prompt="Build the parser for the ledger."))
                self.assertEqual(out["permissionDecision"], "allow")
                self.assertEqual(out["updatedInput"]["model"], "haiku")

    def test_bypass_a_purpose_stamp_alone_gets_haiku_in_the_hook(self):  # T-6147: only a ledger grant keeps opus
        out = self.rule(spawn_of(None, prompt="purpose: ui\n\nbuild the panel"))
        self.assertEqual(out["updatedInput"]["model"], "haiku")

    def test_outside_bypass_an_untyped_spawn_is_denied_with_the_one_line_fix(self):
        for mode in ("default", "acceptEdits", "plan"):
            for t in (None, "general-purpose"):
                with self.subTest(mode=mode, t=t):
                    out = self.rule(spawn_of(t, prompt="Build the parser for the ledger."), mode)
                    self.assertEqual(out["permissionDecision"], "deny")
                    self.assertIn('model: "haiku"', out["permissionDecisionReason"])
                    self.assertNotIn("\n", out["permissionDecisionReason"])

    def test_outside_bypass_a_purpose_stamp_alone_names_haiku_in_the_fix(self):  # T-6147: the stamp is no grant
        out = self.rule(spawn_of(None, prompt="purpose: ui\n\nbuild the panel"), "default")
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn('model: "haiku"', out["permissionDecisionReason"])

    def test_outside_bypass_a_typed_or_model_named_spawn_is_left_alone(self):
        self.assertIsNone(self.rule(spawn_of("scout"), "default"))
        self.assertIsNone(self.rule(spawn_of("general-purpose", model="sonnet", prompt="Build the parser."), "default"))

    def test_a_workflow_stage_with_no_type_or_model_is_refused_naming_haiku(self):
        from sampo import budget
        probs = budget.workflow_problems({"script": "agent('build the parser')"})
        self.assertEqual(len(probs), 1)
        self.assertIn("haiku", probs[0][1])
        self.assertEqual(budget.workflow_problems({"script": "agent('find x', {model: 'haiku'})"}), [])

    def test_a_workflow_untyped_stage_is_denied_in_bypass_and_elsewhere_with_the_fix(self):
        # the Agent parity: an untyped Workflow stage gets the same deny outside bypass, and in bypass too, since a hook
        # cannot fill a script's agent() stage (the call would run on Opus otherwise); the reason names haiku
        from sampo import hooks
        for script in ("agent('build the parser')", "agent('build it', {agentType: 'general-purpose'})"):
            for mode in ("bypassPermissions", "default", "acceptEdits"):
                with self.subTest(script=script, mode=mode):
                    out = io.StringIO()
                    with contextlib.redirect_stdout(out):
                        rc = hooks._workflow_stages({"tool_input": {"script": script}, "permission_mode": mode})
                    self.assertEqual(rc, 0)
                    reply = json.loads(out.getvalue())["hookSpecificOutput"]
                    self.assertEqual(reply["permissionDecision"], "deny")
                    self.assertIn("haiku", reply["permissionDecisionReason"])

    def test_a_namespaced_untyped_type_with_a_space_after_the_colon_is_untyped(self):
        # the name after the namespace's colon is stripped, as the type is: the same spelling as the native gate (T-6308)
        self.assertTrue(spawn.untyped_type("sampo: general-purpose"))
        self.assertTrue(spawn.untyped_type("foreman:  General-Purpose "))
        self.assertEqual(spawn.untyped_model(spawn_of("sampo: general-purpose", prompt="Build it.")), "haiku")
        self.assertFalse(spawn.untyped_type("some-plugin: general-purpose"))

    def test_an_untyped_launch_that_says_inherit_or_nothing_names_no_model_and_a_typed_one_keeps_inherit(self):
        # T-6308: an empty or non-string model names none: the table fills it (haiku in bypass, a deny elsewhere). T-7129: so
        # does `inherit` or a blank one on an untyped launch (it is the session's Opus either way); a typed launch keeps it
        build = "Build the parser for the ledger."
        for model in ("", None, False, 0, [], "inherit", " Inherit ", " "):
            with self.subTest(model=model):
                self.assertEqual(spawn.fill(spawn_of(None, model=model, prompt=build))["model"], "haiku")
                self.assertEqual(spawn.untyped_model(spawn_of(None, model=model, prompt=build)), "haiku")
                self.assertEqual(self.rule(spawn_of(None, model=model, prompt=build), "default")["permissionDecision"],
                                 "deny")
                self.assertEqual(self.rule(spawn_of(None, model=model, prompt=build))["updatedInput"]["model"], "haiku")
        self.assertIsNone(self.rule(spawn_of(None, model="claude-inherit-9", prompt=build), "default"), "another name stands")
        for model in ("inherit", "Inherit", " "):
            with self.subTest(model=model):
                tin = spawn_of("Explore", model=model, prompt=build)
                self.assertTrue(spawn.names_model(model))
                self.assertIs(spawn.fill(tin), tin)
                self.assertIsNone(spawn.untyped_model(tin))
                self.assertIsNone(self.rule(tin, "default"))
                self.assertIsNone(self.rule(tin))

    def test_a_byte_order_mark_is_blank_in_a_type(self):
        # U+FEFF is stripped as JS's trim strips it (Claude Code's own lookup may trim it): a blank or general type with one
        # is untyped, and a named type with one keeps its table row
        build = "Build the parser for the ledger."
        for t in ("﻿", "﻿general-purpose", "﻿ sampo:general-purpose ﻿"):
            with self.subTest(t=t):
                self.assertTrue(spawn.untyped_type(t))
                self.assertEqual(self.rule(spawn_of(t, prompt=build))["updatedInput"]["model"], "haiku")
        self.assertEqual(spawn.fill(spawn_of("﻿Explore"))["model"], "haiku")
        # the spelt-out set is Python's isspace set plus U+FEFF (every code point up to the last Unicode space, U+3000)
        for i in range(0x3100):
            ch = chr(i)
            self.assertEqual(ch in spawn._BLANK, ch.isspace() or ch == "﻿", hex(i))

    def test_the_blank_set_is_spelt_out_and_a_blank_type_logs_one_label(self):  # T-7129
        from sampo import hooks
        with open(spawn.__file__, encoding="utf-8") as f:  # no invisible character sits in the source: escapes only
            self.assertTrue(f.read().isascii())
        labels = []
        for tin in (spawn_of("   ", prompt="Build it."), spawn_of("   ", model="haiku", prompt="Build it.")):
            with mock.patch.object(hooks, "_event") as ev:
                hooks._spawn_rule({"tool_input": tin, "permission_mode": "default", "session_id": "s1"})
            labels.append([c[0][0]["type"] for c in ev.call_args_list])
        self.assertEqual(labels, [["general-purpose"], ["general-purpose"]])  # the denied path and the logged path agree

    def test_every_spelling_of_an_untyped_type_is_untyped(self):
        # blank, any case of general-purpose, and the general type under either plugin namespace in any case: all filled haiku
        # in bypass and denied elsewhere (a non-string type is malformed and stays as it came: Fill's malformed test)
        build = "Build the parser for the ledger."
        for t in (" ", "General-Purpose", "Sampo:general-purpose", "FOREMAN:General-Purpose"):
            with self.subTest(t=t):
                self.assertEqual(spawn.fill(spawn_of(t, prompt=build))["model"], "haiku")
                self.assertEqual(self.rule(spawn_of(t, prompt=build))["updatedInput"]["model"], "haiku")
                self.assertEqual(self.rule(spawn_of(t, prompt=build), "default")["permissionDecision"], "deny")

    def test_a_typed_spawn_in_any_case_or_namespace_is_not_untyped(self):
        build = "Build the parser for the ledger."
        for t in ("Explore", "some-plugin:general-purpose", "sampo:scout"):
            with self.subTest(t=t):
                self.assertIsNone(spawn.untyped_model(spawn_of(t, prompt=build)))
                self.assertIsNone(self.rule(spawn_of(t, prompt=build), "default"))

    def test_the_deny_names_the_session_model_not_opus(self):
        # the lead may run on Sonnet or Haiku: the one-line fix states the session's model, and Opus only as the usual case
        out = self.rule(spawn_of(None, prompt="Build the parser for the ledger."), "default")
        reason = out["permissionDecisionReason"]
        self.assertIn("session's model", reason)
        self.assertNotIn("would run on the session's Opus", reason)

    def test_a_denied_untyped_launch_writes_one_spawn_event(self):
        # the $1,151 signal reads the spawn events: a refused untyped launch must show as refused, not vanish
        from sampo import hooks
        with mock.patch.object(hooks, "_event") as ev:
            hooks._spawn_rule({"tool_input": spawn_of(None, prompt="Build it."), "permission_mode": "default",
                               "session_id": "s1"})
        self.assertEqual(ev.call_count, 1)
        rec = ev.call_args[0][0]
        self.assertEqual((rec["kind"], rec["type"], rec["model"], rec["filled"]), ("spawn", "general-purpose", "", 0))
        self.assertEqual(rec["reason"], "untyped denied")

    def test_a_denied_untyped_launch_is_still_denied_when_its_event_write_fails(self):
        # the event is a record, not the decision: a write that raises must not let the launch through to run on Opus
        from sampo import hooks
        tin = spawn_of(None, prompt="Build it.")
        with mock.patch.object(hooks, "_event", side_effect=OSError("disk full")), mock.patch.object(hooks, "log_error"):
            out = hooks._spawn_rule({"tool_input": tin, "permission_mode": "default", "session_id": "s1"})
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn('model: "haiku"', out["permissionDecisionReason"])

    def test_a_fork_launch_is_not_untyped_the_request_did_not_ask_for_it(self):
        # a fork is left as it was before T-6308: a typed launch, never filled or denied by the untyped rule
        build = "Build the parser for the ledger."
        tin = spawn_of("fork", prompt=build)
        self.assertFalse(spawn.untyped_type("fork"))
        self.assertIsNone(spawn.untyped_model(tin))
        self.assertIs(spawn.fill(tin), tin)
        self.assertIsNone(self.rule(tin, "default"))

    def test_the_fit_note_says_the_table_fills_when_the_check_runs(self):
        from sampo import hooks
        note = hooks.fit_flag(spawn_of(None, prompt="Build the parser for the ledger."))
        self.assertIn("Sampo's table fills its model when its check runs", note)
        self.assertNotIn("runs on the session's Opus", note)
        self.assertIn("table fills", hooks.fit_flag(spawn_of("general-purpose", model=False, prompt="Build it.")))
        self.assertIn("table fills", hooks.fit_flag(spawn_of("general-purpose", model="inherit", prompt="Build it.")))  # T-7129
        self.assertIn("and no model, so it runs on the session's Opus", hooks.fit_flag(spawn_of(5, prompt="Build it.")),
                      "a malformed type is not filled: its note says Opus runs it")
        self.assertNotIn("and no model", hooks.fit_flag(spawn_of("general-purpose", model="sonnet", prompt="Build it.")))


    def test_a_typed_spawn_outside_bypass_logs_the_table_answer_as_not_filled(self):  # T-6308 review: the log as before
        from sampo import hooks
        tin = spawn_of("Explore", prompt="Find where the budget is read.")
        with mock.patch.object(hooks, "_event") as ev:
            self.assertIsNone(hooks._spawn_rule({"tool_input": tin, "permission_mode": "default", "session_id": "s1"}))
        rec = ev.call_args[0][0]
        self.assertEqual((rec["model"], rec["filled"], rec["reason"]), ("haiku", 0, "not bypass"))
        self.assertNotIn("asked", rec)

    def test_a_filled_spawn_still_fills_when_its_event_write_fails(self):  # T-6308: a record is not the decision
        from sampo import hooks
        tin = spawn_of("Explore", prompt="Find where the budget is read.")
        with mock.patch.object(hooks, "_event", side_effect=OSError("disk full")), mock.patch.object(hooks, "log_error"):
            out = hooks._spawn_rule({"tool_input": tin, "permission_mode": "bypassPermissions", "session_id": "s1"})
        self.assertEqual(out["updatedInput"]["model"], "haiku")

    def test_a_held_untyped_launch_outside_bypass_is_denied_not_allowed_on_haiku(self):
        # the usage hold's allow on haiku would skip the deny's fix line (and a prompt): the spawn rule decides it instead
        from sampo import hooks
        tin = spawn_of(None, prompt="Build the parser for the ledger.")
        for mode in ("default", "acceptEdits", "plan"):
            with self.subTest(mode=mode), mock.patch.object(hooks, "_event"):
                with mock.patch("sampo.budget.subagent_pause", return_value="pace"):
                    self.assertIsNone(hooks._subagent_route({"tool_input": tin, "permission_mode": mode, "cwd": "."}))


class StaleRole(unittest.TestCase):  # T-6016: a session gives its agents the role files it read when it began
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(__import__("shutil").rmtree, self.tmp)
        self.role = os.path.join(self.tmp, "builder.md")
        with open(self.role, "w") as f:
            f.write("---\nname: builder\n---\n")
        for patch in (mock.patch.object(spawn, "AGENTS_DIR", self.tmp), mock.patch.object(c, "state_dir", return_value=self.tmp)):
            patch.start()
            self.addCleanup(patch.stop)

    def at(self, began, changed):
        os.utime(self.role, (changed, changed))
        with mock.patch("sampo.live._started", side_effect=lambda pid: began):
            return spawn.stale_note("builder", pid=4242)

    def test_a_role_changed_after_the_session_began_is_said_once_per_change(self):
        self.assertIsNone(self.at(1000, 900), "read at its start: nothing to say")
        self.assertIn("/reload-plugins", self.at(1000, 1100))
        self.assertIsNone(self.at(1000, 1100), "said already")
        self.assertIn("builder's role file changed", self.at(1000, 1200))
        self.assertIsNone(self.at(1300, 1200), "the session was started anew")
        with mock.patch.object(spawn, "stale_note", side_effect=["old text", None]):
            self.assertEqual((spawn.stale_line("builder"), spawn.stale_line("builder")), ("\nnote: old text", ""))

    def test_it_never_fails_a_launch(self):
        self.assertIsNone(spawn.stale_note("no-such-role", pid=4242))
        with open(os.path.join(self.tmp, "agents-told.json"), "w") as f:
            f.write("[1]")
        self.assertIsNone(self.at(None, 1100), "a process whose start can't be read")
        self.assertIn("/reload-plugins", self.at(1000, 1100), "a record of another shape is written anew")


if __name__ == "__main__":
    unittest.main()
