"""fm ideas: tool-less brainstorm children (claude -p with no tools and no MCP), one per lens, in parallel."""
import json
import os
import time

from helpers import ForemanTestCase, read_text

from sampo import core as c

STUB = r'''#!/usr/bin/env python3
import json, os, sys, time
args = sys.argv[1:]
lens = next(l for l in args if l.startswith("Lens: ")).split("\n")[0][6:] if any(a.startswith("Lens: ") for a in args) else "?"
stdin = sys.stdin.read()
lens = next((l for l in stdin.splitlines() if l.startswith("Lens: ")), "Lens: ?")[6:]
system = open(args[args.index("--append-system-prompt-file") + 1]).read() if "--append-system-prompt-file" in args else ""
stdin = system + "\n" + stdin  # T-1265: what the child reads in all, pack included
with open(os.environ["STUB_LOG"], "a") as f:
    f.write(json.dumps({"args": args, "stdin": stdin, "system": system, "cwd": os.getcwd(), "t": time.time()}) + "\n")
time.sleep(float(os.environ.get("STUB_SLEEP", "0")))
if lens == os.environ.get("STUB_FAIL_LENS"):
    sys.exit(3)
if lens == os.environ.get("STUB_SLOW_LENS"):  # T-0831: a child that runs past --timeout
    time.sleep(5)
subtypes = dict(x.split("=", 1) for x in os.environ.get("STUB_SUBTYPES", "").split(",") if "=" in x)
if lens in subtypes:  # T-0831: claude -p's json envelope for a child cut short (max budget, max turns)
    print(json.dumps({"type": "result", "subtype": subtypes[lens], "is_error": True, "result": "", "total_cost_usd": 0.01}))
    sys.exit(1)
if lens == os.environ.get("STUB_CHAT_LENS"):
    print("Could you tell me more about the project first?")
    sys.exit(0)
phrases = ["apple banana cherry", "delta echo foxtrot", "golf hotel india", "juliet kilo lima", "mike november oscar"]
vary = " " + phrases[stdin.count(chr(10) + '- ') // 2 % 5] if os.environ.get("STUB_VARY") else ""
cat = "speed" if "user" in lens or "deepen" in lens else "looks"
idea = f"- **Idea for {lens}{vary}** — FEATURE — value 4 — effort S — risk low — category: {cat}"
if os.environ.get("STUB_JSON"):  # T-1265: claude -p's json, with the prompt cache's token counts
    print(json.dumps({"type": "result", "result": idea, "total_cost_usd": float(os.environ.get("STUB_COST", "0.01")),
                      "usage": {"cache_read_input_tokens": 200, "cache_creation_input_tokens": 100}}))
else:  # as claude -p does, the reply tells what it cost: a child that tells none is counted at its own cap
    if os.environ.get("STUB_QUESTION"):  # T-2076: the question this lens says the next brainstorm should ask
        idea += "\nNext question: " + os.environ["STUB_QUESTION"]
    print(idea if os.environ.get("STUB_NO_COST") else json.dumps({"type": "result", "result": idea, "total_cost_usd": 0}))
sys.exit(2 if lens == os.environ.get("STUB_PARTIAL_LENS") else 0)
'''


class Stubbed(ForemanTestCase):
    def setUp(self):
        super().setUp()
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "claude"), "w") as f:
            f.write(STUB)
        os.chmod(os.path.join(bindir, "claude"), 0o755)
        self.log = os.path.join(self.tmp, "stub.log")
        self.env = {"PATH": bindir + os.pathsep + os.environ["PATH"], "STUB_LOG": self.log}
        self.pack = os.path.join(self.tmp, "pack.md")
        with open(self.pack, "w") as f:
            f.write("Project: a tiny calculator app.\nUser: super improve it\n")
        self.fm("init")

    def calls(self):
        return [json.loads(l) for l in read_text(self.log).splitlines()]


class Ideas(Stubbed):

    def test_each_lens_charges_the_project(self):
        from sampo import budget, core
        p = core.find_project(self.repo)
        self.fm("ideas", "--pack", self.pack, "--lens", "user value", "--lens", "bold bets", env=self.env)
        rows = [r for r in budget.ledger(1) if r["feature"] == "ideas"]
        self.assertEqual([r["project"] for r in rows], [p.slug, p.slug])

    def test_super_brainstorm_rounds_build_on_earlier_ideas_until_dry(self):
        # T-0071: each round sees every idea so far and is asked only for new ones; a round with nothing new ends it
        two = ["--lens", "user value", "--lens", "bold bets"]
        res = json.loads(self.fm("ideas", "--pack", self.pack, *two, "--rounds", "4", "--json", env=self.env).stdout)
        self.assertEqual(res["rounds"], 2, "round 2 repeated round 1: dry")
        later = [x for x in self.calls() if "Ideas so far" in x["stdin"]]
        self.assertTrue(later and "Idea for user value" in later[0]["stdin"])
        self.assertIn("Idea for bold bets", read_text(os.path.join(res["dir"], "ideas.md")))
        res = json.loads(self.fm("ideas", "--pack", self.pack, *two, "--rounds", "3", "--dry", "1", "--json",
                                 env=dict(self.env, STUB_VARY="1")).stdout)
        self.assertEqual(res["rounds"], 3)
        index = read_text(os.path.join(res["dir"], "ideas.md"))
        self.assertEqual(index.split("## New ideas per lens")[0].count("- "), 6)
        self.assertEqual(res["yield"], {"user value": 3, "bold bets": 3})

    def test_one_toolless_child_per_lens_in_parallel(self):
        env = dict(self.env, STUB_SLEEP="1", FOREMAN_IDEAS_WARM="0")
        start = time.time()
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "reliability", "--lens", "bold bets",
                                 "--json", env=env).stdout)
        self.assertLess(time.time() - start, 1.9, "children run concurrently")  # wall clock: children sleep, and run in parallel
        calls = self.calls()
        self.assertEqual(len(calls), 2)
        for call in calls:
            a = call["args"]
            self.assertEqual(a[a.index("--tools") + 1], "")
            self.assertIn("--strict-mcp-config", a)
            self.assertEqual(a[a.index("--setting-sources") + 1], "project,local", "no user plugins/hooks leak in")
            self.assertEqual(json.loads(a[a.index("--mcp-config") + 1]), {"mcpServers": {}})
            self.assertIn("-p", a)
            self.assertIsNone(c.find_project(call["cwd"]), "children run outside any Foreman project")
        self.assertEqual(sorted(r["lens"] for r in res["results"]), ["bold bets", "reliability"])
        for r in res["results"]:
            self.assertIn(f"Idea for {r['lens']}", read_text(r["file"]))
        self.assertIn("super improve it", calls[0]["system"], "the pack goes in a file (no argv size limit)")
        self.assertNotIn("super improve it", " ".join(calls[0]["args"]))

    def test_the_grid_lens_sends_its_note_to_the_child(self):  # T-2672
        from sampo import ideas
        self.assertIn("one idea per cell", ideas.LENS_NOTES["grid"])
        self.fm("ideas", "--pack", self.pack, "--lens", "grid", env=self.env)
        stdin = self.calls()[0]["stdin"]
        self.assertIn("Lens: grid", stdin)
        self.assertIn(ideas.LENS_NOTES["grid"], stdin)

    def test_the_pack_is_one_cached_system_prompt_and_the_first_child_warms_it(self):  # T-1265
        env = dict(self.env, STUB_SLEEP="1", FOREMAN_IDEAS_WARM="5", STUB_JSON="1")
        three = ["--lens", "reliability", "--lens", "bold bets", "--lens", "delight"]
        out = self.fm("ideas", "--pack", self.pack, *three, env=env).stdout
        calls = sorted(self.calls(), key=lambda x: x["t"])
        self.assertEqual(len({x["system"] for x in calls}), 1, "one system text: the cache's shared prefix")
        self.assertIn("super improve it", calls[0]["system"])
        for x in calls:
            self.assertNotIn("super improve it", x["stdin"][len(x["system"]):], "the message is the lens alone")
            self.assertTrue(x["stdin"][len(x["system"]):].strip().startswith("Lens: "))
        self.assertGreater(calls[1]["t"] - calls[0]["t"], 0.9, "the rest wait for the first child to write the cache")
        self.assertLess(calls[1]["t"] - calls[0]["t"], 4, "it ended before the warm time: no longer wait")
        self.assertLess(calls[2]["t"] - calls[1]["t"], 0.8, "then the rest run together")
        self.assertIn("prompt cache: 600 tokens read, 300 written", out)
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "delight", "--json", env=env).stdout)
        manifest = json.loads(read_text(os.path.join(res["dir"], "manifest.json")))
        self.assertEqual(manifest["cache"], {"read": 200, "written": 100})

    def test_a_mission_pack_with_its_trimmed_users_words_gets_no_second_block(self):  # T-6696: mission writes n=8
        from sampo import core as c
        from sampo import ideas
        self.fm("task", "new", "make the totals add up", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                "--step", "s")
        voice = ideas.user_voice(c.find_project(self.repo), n=8)
        self.assertIn("make the totals add up", voice)
        with open(self.pack, "a") as f:  # what fm mission writes (its trimmed block: not a substring of the n=20 one)
            f.write(voice)
        self.fm("ideas", "--pack", self.pack, "--lens", "delight", env=self.env)
        self.assertEqual(self.calls()[0]["system"].count("## The user's own words"), 1)

    def test_a_pack_that_already_carries_the_users_words_gets_them_once(self):  # T-2249
        from sampo import core as c
        from sampo import ideas
        self.fm("task", "new", "make the totals add up", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                "--step", "s")
        voice = ideas.user_voice(c.find_project(self.repo))
        self.assertIn("make the totals add up", voice)
        with open(self.pack, "a") as f:  # what fm mission writes
            f.write(voice)
        self.fm("ideas", "--pack", self.pack, "--lens", "delight", env=self.env)
        head = "## The user's own words"
        self.assertEqual(self.calls()[0]["system"].count(head), 1)
        os.remove(self.log)
        with open(self.pack, "w") as f:  # a plain pack still gets them
            f.write("Project: a tiny calculator app.\n")
        self.fm("ideas", "--pack", self.pack, "--lens", "delight", env=self.env)
        self.assertEqual(self.calls()[0]["system"].count(head), 1)

    def test_missing_claude_is_a_clear_error(self):
        empty = os.path.join(self.tmp, "empty-bin")
        os.makedirs(empty)
        env = dict(self.env, PATH=empty)  # fm itself runs via sys.executable; no `claude` anywhere on PATH
        p = self.fm("ideas", "--pack", self.pack, "--lens", "reliability", env=env, check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("claude", p.stderr)
        self.assertNotIn("Traceback", p.stderr)

    def test_lenses_with_the_same_slug_get_separate_files(self):
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "ünïcode", "--lens", "日本",
                                 "--json", env=self.env).stdout)
        self.assertEqual(len({r["file"] for r in res["results"]}), 2)

    def test_failed_lens_is_reported_and_others_kept(self):
        env = dict(self.env, STUB_FAIL_LENS="performance")
        p = self.fm("ideas", "--pack", self.pack, "--lens", "performance", "--lens", "simplicity", env=env, check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("performance", p.stderr)
        out = os.path.join(c.find_project(self.repo).dir, "research")
        files = [f for _, _, fs in os.walk(out) for f in fs]
        self.assertTrue(any("simplicity" in f for f in files))

    def test_an_answer_without_ideas_counts_as_a_failed_lens(self):
        env = dict(self.env, STUB_CHAT_LENS="simplicity")
        p = self.fm("ideas", "--pack", self.pack, "--lens", "simplicity", "--lens", "reliability", env=env, check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("simplicity", p.stderr)
        self.assertIn("no ideas in the required format", p.stdout)

    def test_seen_ideas_seed_the_pack_and_the_dedupe(self):
        old = os.path.join(self.tmp, "old-ideas.md")
        with open(old, "w") as f:
            f.write("# Ideas by round\n\n## Round 1\n- Idea for user value\n- Cache the parser\n\n"
                    "## New ideas per lens\n- user value: 2\n")
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "user value", "--lens", "bold bets",
                                 "--seen", old, "--json", env=self.env).stdout)
        self.assertEqual(res["ideas"], 1, "the user-value idea was already seen; only bold bets is new")
        stdin = self.calls()[0]["stdin"]
        self.assertIn("- Cache the parser", stdin)
        self.assertNotIn("- user value: 2", stdin, "the per-lens tally isn't an idea")

    def test_seen_latest_reads_the_newest_earlier_runs_without_typed_paths(self):  # T-2559
        p = c.find_project(self.repo, create=True)
        idea = "# Ideas by round\n\n## Round 1\n- {}\n"
        for stamp, text in (("20260101-000000", "An old idea nobody repeats"), ("20260102-000000", "Idea for user value"),
                            ("20260103-000000", None)):  # the newest run has no ideas.md (it failed): skipped
            d = os.path.join(p.dir, "research", f"brainstorm-{stamp}")
            os.makedirs(d, exist_ok=True)
            if text:
                with open(os.path.join(d, "ideas.md"), "w") as f:
                    f.write(idea.format(text))
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "user value", "--lens", "bold bets",
                                 "--seen-latest", "1", "--json", env=self.env).stdout)
        self.assertEqual(res["ideas"], 1, "the newest run with ideas (user value) was seen; only bold bets is new")
        stdin = self.calls()[0]["stdin"]
        self.assertIn("Idea for user value", stdin)
        self.assertNotIn("An old idea nobody repeats", stdin, "only the newest 1")

    def test_ideas_name_the_finished_task_they_resemble(self):
        # T-0208: most ideas in a dry run were already built; say which before the main thread greps for it
        tid = json.loads(self.fm("task", "new", "Idea for user value", "--type", "FEATURE", "--tier", "S", "--ac",
                                 "works :: true", "--step", "do it", "--json").stdout)["id"]
        self.fm("focus", tid)
        self.fm("task", "step", tid, "done", "1", "--evidence", "true", "ok")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "true", "ok")
        self.fm("task", "audit", tid, "self", "x", "ok")
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")
        self.fm("task", "done", tid)
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "user value", "--lens", "bold bets",
                                 "--json", env=self.env).stdout)
        index = read_text(os.path.join(res["dir"], "ideas.md"))
        self.assertIn(f"- Idea for user value — near {tid} (done)", index)
        self.assertRegex(index, r"(?m)^- Idea for bold bets$", "no finished task shares its words")
        self.env["STUB_VARY"] = ""
        again = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "user value", "--seen",
                                   os.path.join(res["dir"], "ideas.md"), "--json", env=self.env).stdout)
        self.assertIn("- Idea for user value\n", self.calls()[-1]["stdin"], "the note isn't part of the title")
        self.assertEqual(again["ideas"], 0)

    def test_brainstorms_learn_from_the_asks_they_missed(self):
        # T-2076: the user had to ask for skills, playbooks and a site refresh that 104 brainstorms never surfaced; the
        # asks no idea predicted feed the next brainstorm, with a lens that turns each into the question that would have
        # caught it, and each run leaves questions for the next ("prompt yourself on how to prompt yourself")
        import re
        from sampo import ideas
        p = c.find_project(self.repo)
        d = os.path.join(p.dir, "research", "brainstorm-20250101-000000")
        os.makedirs(d)
        with open(os.path.join(d, "ideas.json"), "w") as f:
            json.dump({"lenses": {"user value": ["Add a skills catalogue Claude reaches for"]},
                       "questions": ["What does a user meet first?"], "created": "2025-01-01T00:00:00Z"}, f)
        cap = lambda text, src="user": re.search(r"T-\d+", self.fm("capture", text, "--source", src).stdout).group(0)
        old = cap("Refresh the onboarding tour")
        import glob  # before any brainstorm: nothing could predict it
        path = glob.glob(os.path.join(p.dir, "tasks", old + "-*.md"))[0]
        with open(path) as f:
            text = re.sub(r"(?m)^created: .*$", "created: 2020-01-01T00:00:00Z", f.read(), count=1)
        with open(path, "w") as f:
            f.write(text)
        cap("Add a skills catalogue that Claude reaches for")  # predicted
        miss = cap("Refresh the website docs for the code UI")
        cap("Clean the cache folder", "discovered")  # not the user's ask
        self.assertEqual(ideas.misses(p), [(miss, "Refresh the website docs for the code UI")])
        from sampo import mission  # fm mission passes its own lenses, so it adds the blind-spots one itself
        self.assertIn("blind spots", mission.compose(p)["lenses"])
        self.env["STUB_QUESTION"] = "Which screen did nobody open?"
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--json", env=self.env).stdout)
        lenses = {next(l for l in x["stdin"].splitlines() if l.startswith("Lens: "))[6:].split(" — ")[0]
                  for x in self.calls()}
        self.assertIn("blind spots", lenses)
        stdin = self.calls()[0]["stdin"]
        missed = stdin.split("## What earlier brainstorms missed", 1)[1].split("\n## ", 1)[0]
        self.assertIn(f"- {miss}: Refresh the website docs for the code UI", missed)
        self.assertNotIn("onboarding", missed)
        self.assertNotIn("skills catalogue", missed)
        self.assertIn("- What does a user meet first?", stdin.split("## Questions earlier brainstorms left", 1)[1])
        with open(os.path.join(res["dir"], "ideas.json")) as f:
            self.assertEqual(json.load(f)["questions"], ["Which screen did nobody open?"])
        self.fm("ideas", "--pack", self.pack, "--lens", "user value", env=self.env)
        last = self.calls()[-1]["stdin"]
        self.assertIn("- Which screen did nobody open?", last)
        self.assertNotIn("Lens: blind spots", last, "a caller's own lenses stay as given")
        prompt = read_text(ideas.PROMPT)
        self.assertIn("Next question:", prompt)
        self.assertIn('"blind spots"', prompt)

    def test_default_lenses(self):
        self.fm("ideas", "--pack", self.pack, env=self.env)
        # T-0061 four; T-0099 adds unspoken needs and delight; T-0364 capability map and approaches
        self.assertEqual(len(self.calls()), 8)

    def test_default_lenses_cover_capabilities_and_approaches(self):
        # T-0364: "it doesn't think of every possible solution/capability": no lens looked at the whole space of what
        # a complete version has, or at every way to solve the problem; 8-12 ideas per lens capped the breadth
        self.fm("ideas", "--pack", self.pack, env=self.env)
        lenses = {next(l for l in x["stdin"].splitlines() if l.startswith("Lens: "))[6:] for x in self.calls()}
        self.assertTrue({"capability map", "approaches"} <= lenses, lenses)
        self.assertIn("10-15 ideas", self.calls()[0]["stdin"])
        from sampo import ideas
        prompt = read_text(ideas.PROMPT)
        self.assertIn('"capability map"', prompt)
        self.assertIn('"approaches"', prompt)

    def test_default_lenses_look_for_unspoken_needs_and_delight(self):
        # T-0099: the user wanted ideas they can't put into words, and more creative ones
        self.fm("ideas", "--pack", self.pack, env=self.env)
        lenses = {next(l for l in x["stdin"].splitlines() if l.startswith("Lens: "))[6:] for x in self.calls()}
        self.assertTrue({"unspoken needs", "delight", "user value", "bold bets"} <= lenses, lenses)

    def test_every_pack_carries_the_users_own_words(self):
        self.fm("capture", "make the dashboard feel alive")
        self.hook("UserPromptSubmit", {"prompt": "no, don't stop after one task"})
        self.fm("ideas", "--pack", self.pack, "--lens", "user value", env=self.env)
        stdin = self.calls()[0]["stdin"]
        self.assertIn("The user's own words", stdin)
        self.assertIn("make the dashboard feel alive", stdin)
        self.assertIn("don't stop after one task", stdin)

    def test_deepen_builds_off_the_biggest_categories(self):
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "user value", "--lens", "user value 2",
                                 "--lens", "delight", "--deepen", "1", "--json", env=self.env).stdout)
        deep = [x for x in self.calls() if "Lens: deepen: speed" in x["stdin"]]
        self.assertEqual(len(deep), 1, "one yes-and round for the top category (speed: 2 ideas)")
        self.assertIn("Idea for user value", deep[0]["stdin"])
        self.assertIn("## Deepened: speed", read_text(os.path.join(res["dir"], "ideas.md")))


class PromptOnlyEnvironment(ForemanTestCase):
    def test_only_an_exact_toolless_child_drops_the_builder_identity(self):
        import contextlib
        from sampo import ideas, budget, session
        from unittest import mock
        inherited = {prefix + key: "fixture" for prefix in ("FOREMAN_", "SAMPO_")
                     for key in ("PILOT_HEADLESS", "PILOT_LANE", "PILOT_MAIN", "DRIVE_TASK")}
        env = dict(inherited, FOREMAN_NO_BACKGROUND="1", CLAUDE_CODE_SAFE_MODE="1")
        with mock.patch.object(ideas, "child_env", return_value=env), \
                mock.patch.object(ideas, "_popen", side_effect=OSError("test stop")) as popen, \
                mock.patch.object(budget, "check"), mock.patch.object(ideas, "fresh_cwd",
                        return_value=contextlib.nullcontext(self.tmp)):
            with self.assertRaises(ValueError):
                ideas.run_child("ideas", "system", "prompt", "haiku", 5)
            direct = popen.call_args.kwargs["env"]
            self.assertFalse(set(inherited) & direct.keys())
            self.assertEqual(direct["CLAUDE_CODE_SAFE_MODE"], "1")
            command = ideas.child_cmd("haiku", None, "prompt.md")
            for argv, isolated in ((command, True), (command + ["--tools", "Read"], False)):
                with self.assertRaises(OSError):
                    ideas.run_children([(argv, "prompt", "lens")], 5, "ideas")
                sent = popen.call_args.kwargs["env"]
                self.assertEqual(set(inherited) & sent.keys(), set() if isolated else set(inherited))
            self.assertTrue(set(inherited) <= env.keys())
        with mock.patch.dict(os.environ, inherited):
            self.assertIn("FOREMAN_PILOT_LANE", session._child_env("claude"))


class DeliberationChildren(ForemanTestCase):
    """T-2544. Exercise actual argv and receipt handling without launching a process."""

    def setUp(self):
        super().setUp()
        import contextlib
        from types import SimpleNamespace
        from unittest import mock
        from sampo import budget, ideas

        self.project = SimpleNamespace(slug="fixture")
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        for patch in (mock.patch.dict(os.environ, {"SAMPO_LOCAL_ONLY": "0", "FOREMAN_LOCAL_ONLY": "0"}),
                      mock.patch.object(c, "launch_target", return_value=self.project),
                      mock.patch.object(c, "refuse_if_paused"),
                      mock.patch.object(ideas, "fresh_cwd", side_effect=lambda f: contextlib.nullcontext(self.tmp)),
                      mock.patch.object(ideas, "child_env", return_value={}),
                      mock.patch.object(ideas, "_forget"), mock.patch.object(ideas, "_reap"),
                      mock.patch.object(ideas.accounts, "usage_limited", return_value=False),
                      mock.patch.object(budget, "check"), mock.patch.object(budget, "estimate", return_value=0.01),
                      mock.patch.object(budget, "effective", return_value=({"run": 1}, None)),
                      mock.patch.object(budget, "_free_receipt_models", return_value=set())):
            stack.enter_context(patch)
        self.launch = stack.enter_context(mock.patch.object(ideas, "_popen"))
        self.spend = stack.enter_context(mock.patch.object(budget, "record"))

    @staticmethod
    def response(family, text="private answer", code=0):
        from unittest import mock
        proc = mock.Mock(returncode=code)
        data = dict(type="result", result=text, total_cost_usd=0.25,
                    modelUsage={f"claude-{family}-4": dict(outputTokens=5, cacheReadInputTokens=11)})
        proc.communicate.return_value = (json.dumps(data), "private stderr")
        return proc

    def test_rival_cold_read_and_serial_ideas_reject_after_one_charge(self):
        from sampo import cli, ideas, second
        self.launch.side_effect = [self.response("haiku"), self.response("opus", "HOLDS"), self.response("opus")]
        with self.assertRaisesRegex(ValueError, "^model mismatch: requested sonnet, reported haiku$"):
            second._child(self.project, "second-rival", "system", "prompt", "sonnet", 30, task="T-1", role="rival")
        agreed, why = cli._cold_read(self.project, "claim", "proof")
        self.assertFalse(agreed)
        self.assertEqual(why, "model mismatch: requested haiku, reported opus")
        with self.assertRaisesRegex(ValueError, "^model mismatch: requested haiku, reported opus$"):
            ideas.run_child("ideas", "system", "prompt", "haiku", 30)
        self.assertEqual(self.launch.call_count, 3)
        self.assertEqual([x.args for x in self.spend.call_args_list],
                         [("second-rival", 0.25), ("assume-cold-read", 0.25), ("ideas", 0.25)])
        first = self.spend.call_args_list[0].kwargs["child"]
        self.assertEqual((first["task"], first["role"], first["model"]), ("T-1", "rival", "claude-haiku-4"))
        self.assertEqual(first["use"]["output"], 5)
        self.assertNotIn("private", str(self.spend.call_args_list))

    def test_parallel_ideas_reject_even_partial_wrong_text_without_losing_good_siblings_or_usage(self):
        from sampo import ideas
        self.launch.side_effect = [self.response("sonnet", code=2), self.response("sonnet", "keep")]
        jobs = [(ideas.child_cmd(model, "system"), "prompt", "lens") for model in ("haiku", "sonnet")]
        cache, usage = {}, []
        results = ideas.run_children(jobs, 30, "ideas", cache=cache, usage=usage)
        self.assertEqual(results, [(None, "model mismatch: requested haiku, reported sonnet"), ("keep", None)])
        self.assertEqual([x["output"] for x in usage], [5, 5])
        self.assertEqual((cache["read"], self.launch.call_count, self.spend.call_count), (22, 2, 2))
        self.assertIn("model_mismatch", self.spend.call_args_list[0].kwargs["child"])
        self.assertNotIn("model_mismatch", self.spend.call_args_list[1].kwargs["child"])

    def test_genesis_cold_read_by_another_model_is_no_reading(self):  # T-2544: rune's judge then calls the file unread
        from sampo import ideas
        self.launch.return_value = self.response("haiku", "FAIL nothing")
        with self.assertRaisesRegex(ValueError, "^model mismatch: requested sonnet, reported haiku$"):
            ideas.run_child("genesis-read", "system", "prompt", "sonnet", 30)

    def test_an_unrelated_callers_policy_is_unchanged(self):
        from sampo import ideas
        self.launch.return_value = self.response("sonnet", "keep")
        self.assertEqual(ideas.run_child("fix-probe", "system", "prompt", "haiku", 30), "keep")
        self.assertNotIn("model_mismatch", self.spend.call_args.kwargs["child"])


class ChildCommand(ForemanTestCase):
    def test_children_carry_the_run_cap(self):
        """T-0776: a runaway child stops at fm budget's per-command cap."""
        from sampo import budget
        from sampo import ideas
        from sampo import research
        cap = f"{budget.effective()[0]['run']:g}"
        for argv in (ideas.child_cmd("haiku", "s"), research._child("haiku", "WebFetch", "s")):
            self.assertEqual(argv[argv.index("--max-budget-usd") + 1], cap)


class BoardIdeas(Stubbed):
    """T-0959: a child's partial answer kept, a run manifest, cache-bust causes, friction minutes, unused verbs."""

    def test_a_child_that_fails_after_printing_keeps_its_text_flagged_partial(self):
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "reliability", "--lens", "bold bets", "--json",
                                 env=dict(self.env, STUB_PARTIAL_LENS="reliability")).stdout)
        r = next(r for r in res["results"] if r["lens"] == "reliability")
        self.assertTrue(r["ok"] and r["partial"])
        self.assertEqual(r["titles"], ["Idea for reliability"])
        self.assertIn("exit 2", r["error"])
        self.assertIn("PARTIAL", read_text(r["file"]))
        self.assertIn("Idea for reliability", read_text(r["file"]))
        self.assertFalse(next(r for r in res["results"] if r["lens"] == "bold bets")["partial"])

    def test_ideas_writes_a_run_manifest_beside_ideas_json(self):
        import hashlib
        seen = os.path.join(self.tmp, "old.md")
        with open(seen, "w") as f:
            f.write("- An older idea\n")
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--lens", "reliability", "--seen", seen,
                                 "--model", "haiku", "--json", env=self.env).stdout)
        self.assertTrue(os.path.isfile(os.path.join(res["dir"], "ideas.json")))
        m = json.loads(read_text(os.path.join(res["dir"], "manifest.json")))
        self.assertEqual(m["pack_sha256"], hashlib.sha256(read_text(self.pack).encode()).hexdigest())
        self.assertEqual((m["model"], m["lenses"], m["seen"]), ("haiku", ["reliability"], [seen]))
        self.assertTrue(m["created"].startswith("20"))

    def test_cost_labels_each_cache_bust_ttl_or_context_edit(self):
        import datetime
        import re
        folder = os.path.join(self.tmp, "cfg", "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(self.repo)))
        os.makedirs(folder)
        now = datetime.datetime.now(datetime.timezone.utc)
        rows = ((20, 0, 40000), (19, 40000, 2000), (18, 1000, 45000), (8, 1000, 46000))  # 1 min gap, then 10 min
        with open(os.path.join(folder, "sess-a.jsonl"), "w") as f:
            for n, (ago, r, w) in enumerate(rows):
                ts = (now - datetime.timedelta(minutes=ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
                f.write(json.dumps({"type": "assistant", "timestamp": ts, "sessionId": "sess-a", "message": {
                    "id": f"m{n}", "role": "assistant", "content": [], "usage": {
                        "cache_read_input_tokens": r, "cache_creation_input_tokens": w, "input_tokens": 0,
                        "output_tokens": 500}}}) + "\n")
        env = {"CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "cfg")}
        s = json.loads(self.fm("cost", "--sessions", "--json", env=env).stdout)["sessions"][0]
        self.assertEqual((s["busts"], s["bust_causes"]), (2, {"context edit": 1, "ttl": 1}))
        self.assertIn("2 busts (1 context edit, 1 ttl)", self.fm("cost", "--sessions", env=env).stdout)

    def events(self, *rows):
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")

    def test_friction_minutes_estimates_minutes_lost_per_week(self):
        now, old = c.now(), c.iso(time.time() - 10 * 86400)
        self.events({"ts": now, "kind": "guard_block", "category": "x"}, {"ts": now, "kind": "guard_block"},
                    {"ts": old, "kind": "guard_block"}, {"ts": now, "kind": "tool_fail", "tool": "Bash", "ms": 60000},
                    {"ts": now, "kind": "hook_ms", "ms": 30000}, {"ts": now, "kind": "hook_ms", "ms": 30000})
        d = json.loads(self.fm("friction", "--minutes", "--json").stdout)
        self.assertEqual(d["minutes"], 3.5)  # 2 blocks x 30 s + (60 s + 30 s retry) + 60 s of hooks
        self.assertEqual(d["by_kind"], {"guard blocks": 1.0, "failed tool calls": 1.5, "hook time": 1.0})
        self.assertIn("3.5 min lost per week", self.fm("friction", "--minutes").stdout)

    def test_burden_by_verb_lists_fm_verbs_never_called(self):
        self.events({"ts": c.now(), "kind": "tool", "tool": "Bash", "target": "fm queue"})
        d = json.loads(self.fm("burden", "--by-verb", "--json").stdout)
        self.assertIn("orders", d["unused"])
        self.assertNotIn("queue", d["unused"])

    def test_rotated_event_logs_count_too(self):
        logs = os.path.join(c.state_dir(), "logs")
        os.makedirs(logs, exist_ok=True)
        with open(os.path.join(logs, "events-20990101-000000.jsonl"), "w") as f:  # fm tidy rotated it today
            f.write(json.dumps({"ts": c.now(), "kind": "tool", "tool": "Bash", "target": "fm orders"}) + "\n")
            f.write(json.dumps({"ts": c.now(), "kind": "guard_block"}) + "\n")
        self.events({"ts": c.now(), "kind": "guard_block"})
        self.assertNotIn("orders", json.loads(self.fm("burden", "--by-verb", "--json").stdout)["unused"])
        self.assertEqual(json.loads(self.fm("friction", "--minutes", "--json").stdout)["by_kind"]["guard blocks"], 1.0)


class SeenIndex(ForemanTestCase):
    INDEX = ("# Ideas by round\nIdeas: 3 distinct\n\n## Round 1\n- Cache the parser\n- Quote shell paths — near T-0004 (done): x\n"
             "\n## Deepened: speed\n- Warm the cache at start\n\n## New ideas per lens\n- bold bets: 40\n"
             "\n## Coverage (ideas per category)\n- capability map 23\nThin (0-1 ideas): none\n"
             "\n## Kill it fast (the quickest test that would show it isn't worth building)\n- Cache the parser — time it\n")

    def test_seen_reads_only_the_idea_sections(self):
        # T-1056: coverage and kill bullets were read back as idea titles
        from sampo import ideas
        self.assertEqual(ideas.seen_titles(self.INDEX), ["Cache the parser", "Quote shell paths", "Warm the cache at start"])


class IdeasLocal(Stubbed):  # T-2910: --model local answers every child through moonscale's routing
    PROFILE = {"name": "jarvis", "kind": "openai", "base_url": "https://127.0.0.1:9/v1", "model": "m",
               "key_env": "MOONS_TEST_KEY", "context": 8192, "tools": False, "slots": 2}

    def run_local(self, up=True, sensitive=False, host="127.0.0.1"):
        import argparse
        from unittest import mock
        from sampo import ideas, models, moonscale
        if sensitive:
            self.fm("sensitive", "on")
        args = argparse.Namespace(pack=self.pack, lens=["reliability", "bold bets"], model="local", rounds=1, dry=3,
                                  seen=None, seen_latest=None, deepen=1, falsify=True, crossbreed=True, timeout=30,
                                  project=c.find_project(self.repo).slug, json=False)
        asked = []

        def complete(prof, msgs, **k):
            asked.append(msgs[-1]["content"])
            if msgs[-1]["content"].startswith("KILL"):
                return {"text": "1: run it once"}
            return {"text": "- **Local idea %d** — FEATURE — value 4 — effort S — risk low — category: speed" % len(asked)}
        with mock.patch.dict(os.environ, {"MOONS_LOCAL": "jarvis", "MOONS_TEST_KEY": "k", **self.env}), \
                mock.patch.object(models, "resolve", return_value=dict(self.PROFILE, base_url=f"https://{host}:9/v1", own=True)), \
                mock.patch.object(moonscale, "_up", return_value=up), \
                mock.patch.object(models, "complete", side_effect=complete) as comp, \
                mock.patch("sys.stdout") as out:
            try:
                ideas.cmd_ideas(args)
                err = None
            except Exception as e:
                err = e
        return comp, "".join(x.args[0] for x in out.write.call_args_list), err

    def manifest(self):
        import glob
        m = sorted(glob.glob(os.path.join(c.find_project(self.repo).dir, "research", "brainstorm-*", "manifest.json")))[-1]
        return json.loads(read_text(m))

    def test_every_child_goes_to_the_local_profile_and_is_booked(self):
        comp, _, err = self.run_local()
        self.assertIsNone(err, err)
        self.assertGreaterEqual(comp.call_count, 5, "2 lenses, a deepen, a falsify and a crossbreed")
        self.assertFalse(os.path.exists(self.log), "no claude -p child ran")
        kids = self.manifest()["children"]
        self.assertEqual(len(kids), comp.call_count)
        self.assertEqual({k["model"] for k in kids}, {"jarvis"})

    def test_no_local_model_falls_back_to_haiku_and_says_so(self):
        _, said, err = self.run_local(up=False)
        self.assertIsNone(err, err)
        self.assertTrue(self.calls(), "claude -p answered")
        self.assertIn("Haiku", said)
        self.assertEqual({k["model"] for k in self.manifest()["children"]}, {"haiku"})

    def test_follow_ups_workers_timeout_paid_and_oracle(self):  # T-2952
        import argparse
        import concurrent.futures as cf
        from unittest import mock
        from sampo import cli, ideas, moonscale
        pools, asks = [], []
        real_pool, real_ask = cf.ThreadPoolExecutor, moonscale._ask

        def pool(n, *a, **k):
            pools.append(n)
            return real_pool(n, *a, **k)

        def ask(*a, **k):
            asks.append(k)
            return real_ask(*a, **k)
        with mock.patch.object(cf, "ThreadPoolExecutor", side_effect=pool), \
                mock.patch.object(moonscale, "_ask", side_effect=ask):
            self.run_local(up=False)
        self.assertEqual(pools[0], 2, "no local profile: one worker per lens, not one thread")
        self.assertTrue(all(k.get("timeout") == 30 for k in asks), "args.timeout reaches every child")
        self.assertGreater(max(k.get("paid", 0) for k in asks), 0, "the Haiku children so far count to the cap")
        # cmd_oracle takes --model local
        p = c.find_project(self.repo)
        b = mock.Mock(title="t", type="FIX")
        b.section.return_value = "text"
        b.id = "T-1"
        args = argparse.Namespace(id="T-1", model="local", timeout=7)
        with mock.patch.object(cli, "resolve", return_value=p), mock.patch.object(cli, "need_brief", return_value=b), \
                mock.patch.object(moonscale, "_ask", return_value=("## Examples\n- GIVEN a WHEN b THEN c", "jarvis")) as m, \
                mock.patch.object(ideas, "run_child") as rc, mock.patch.object(cli, "mutate") as mut, \
                mock.patch.object(cli, "out"):
            ideas.cmd_oracle(args)
        m.assert_called_once()
        self.assertEqual((m.call_args.kwargs["feature"], m.call_args.kwargs["timeout"]), ("oracle", 7))
        rc.assert_not_called()
        mut.assert_called_once()  # the section was saved after the routed call

    def test_file_map_hint_names_the_shard(self):  # T-2952
        self.assertNotIn("add a MASTER.md File map row", read_text(os.path.join(os.path.dirname(__file__), "..", "lib", "sampo", "cli.py")))

    def test_a_sensitive_project_fails_closed_with_no_loopback(self):
        comp, said, err = self.run_local(sensitive=True, host="llm.example.com")  # an own profile, but not loopback
        comp.assert_not_called()
        self.assertFalse(os.path.exists(self.log), "no cloud child")
        # T-14154 (Dec 21) refuses a hosted profile first, as not a local profile, before the sensitive check: the refusal
        # is the same fail-closed path (nothing sent), named by that rule now
        self.assertIn("not a local profile", said + str(err))


class DeepenLensKeepsIdeas(ForemanTestCase):
    """T-7078: the deepen reliability lens of brainstorm-20261126-201208 (round 3) failed "no ideas in the required format"
    though its reply was idea lines: `**Title** — FIX — 5 — M — low — category: x`, with no bullet. Those are ideas."""

    REPLY = ("**Render every transcript row type in the mod's style, held by a coverage ledger** — FIX — 5 — M — low — "
             "category: reliability\n  Why: the ran-3-stop-hooks row renders unlike the mod's text.\n\n"
             "2. **Spike which unstyled rows the mod API can reach** — FIX — 5 — S — low — category: host limits\n"
             "- **Keep the bulleted form** — FIX — 4 — S — low — category: reliability\n"
             "**Next question:** which rows are host-painted?\n")

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def round(self, text):
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, ideas
        args = SimpleNamespace(proj=self.p, model="haiku", timeout=5, tower=False)
        with tempfile.TemporaryDirectory() as out, mock.patch.object(ideas, "run_children", return_value=[(text, None)]):
            return ideas._run_round(["deepen: reliability"], "pack", "system", args, out, "deep-1-", cli)[0]

    def test_a_held_project_cannot_start_a_deepen_lens(self):
        c.set_project_pause(self.p, True)
        with self.assertRaises(c.PolicyError) as stopped:
            self.round(self.REPLY)
        self.assertEqual(str(stopped.exception), c.PAUSED_PROJECT)

    def test_a_reply_of_bare_bold_idea_lines_parses_into_ideas(self):
        r = self.round(self.REPLY)
        self.assertTrue(r["ok"], r["error"])
        self.assertEqual(r["titles"], ["Render every transcript row type in the mod's style, held by a coverage ledger",
                                       "Spike which unstyled rows the mod API can reach", "Keep the bulleted form"])
        self.assertEqual(r["categories"]["Keep the bulleted form"], "reliability")
        self.assertEqual(r["questions"], ["which rows are host-painted?"])

    def test_a_reply_with_no_idea_line_still_fails_as_no_ideas(self):
        r = self.round("**Next question:** should I look at the code first?\nCould you tell me more?")
        self.assertFalse(r["ok"])
        self.assertIn("no ideas in the required format", r["error"])

    def test_numbered_replies_keep_the_category_without_retrying(self):
        from sampo import ideas
        text = "1. **Cache the parser** — FEATURE — 5 — S — low — category: speed"
        self.assertEqual(ideas._TITLE.findall(text), ["Cache the parser"])
        self.assertEqual(ideas._CATEGORY.findall(text), [("Cache the parser", "speed")])
        r = self.round(text.replace("1.", "1)"))
        self.assertEqual(r["categories"], {"Cache the parser": "speed"})
        self.assertTrue(r["ok"])


class FormatRetry(ForemanTestCase):
    """T-14005: a lens whose answer has no idea line in the required format gets one retry with the format restated;
    a failed answer keeps its full text in the round file."""

    GOOD = "- **Keep the sync local** — FEATURE — 4 — S — low — category: privacy\n"
    BAD = "Could you tell me more about the project first? " + "The answer runs on. " * 12 + "ENDS HERE"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def round(self, answers):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, ideas
        args = SimpleNamespace(proj=self.p, model="haiku", timeout=5, tower=False)
        out = os.path.join(self.tmp, "round")
        os.makedirs(out)
        with mock.patch.object(ideas, "run_children", side_effect=answers) as run:
            r = ideas._run_round(["privacy"], "pack", "system", args, out, "r-1-", cli)[0]
        return r, run, read_text(r["file"])

    def test_a_wrong_format_answer_is_retried_once_with_the_format_restated(self):
        from sampo import ideas
        r, run, _ = self.round([[(self.BAD, None)], [(self.GOOD, None)]])
        self.assertTrue(r["ok"], r["error"])
        self.assertEqual(r["titles"], ["Keep the sync local"])
        self.assertEqual(run.call_count, 2)
        self.assertIn(ideas.FORMAT_AGAIN.strip(), run.call_args_list[1][0][0][0][1])
        self.assertNotIn(ideas.FORMAT_AGAIN.strip(), run.call_args_list[0][0][0][0][1])

    def test_a_second_wrong_format_answer_fails_and_keeps_its_full_text(self):
        r, run, text = self.round([[(self.BAD, None)], [(self.BAD, None)]])
        self.assertFalse(r["ok"])
        self.assertEqual(run.call_count, 2, "exactly one retry")
        self.assertIn("no ideas in the required format", r["error"])
        self.assertIn("FAILED: ", text)
        self.assertIn("ENDS HERE", text, "the whole answer, not the 150-character cut")

    def test_an_answer_with_no_format_problem_is_not_retried(self):
        r, run, _ = self.round([[(self.GOOD, None)]])
        self.assertTrue(r["ok"])
        self.assertEqual(run.call_count, 1)

    def test_ideas_after_a_preamble_still_parse(self):
        r, run, _ = self.round([[("Here are my ideas for this lens.\n\n" + self.GOOD, None)]])
        self.assertTrue(r["ok"], r["error"])
        self.assertEqual(r["titles"], ["Keep the sync local"])
        self.assertEqual(run.call_count, 1)


class Gaps(Stubbed):  # T-3315: the distinct ideas and the thin axes come from one gaps() call, and the next round asks first
    def test_gaps_counts_distinct_ideas_and_thin_axes(self):
        from sampo import ideas
        got = ideas.gaps([{"categories": {"A": "ui", "B": "ui"}}, {"categories": {"A": "ui", "C": "security"}}])
        self.assertEqual(got["ideas"], 3, "A repeated in a later round counts once")
        self.assertIn("security", got["thin"])
        self.assertNotIn("ui", got["thin"])

    def test_later_round_pack_names_thin_axes_first(self):
        from sampo import ideas
        pack = ideas.later_round_pack("PACK", ["an idea"], 2, ["security"])
        self.assertLess(pack.index("Thin so far"), pack.index("Ideas so far"))
        self.assertIn("- an idea", pack)

    def test_summary_names_total_and_thin_axes(self):
        out = self.fm("ideas", "--pack", self.pack, "--lens", "user value", env=self.env).stdout
        self.assertIn("1 new distinct over 1 round", out)
        self.assertRegex(out, r"thin axes \(0-1 ideas\): \S")


class SitOut(Stubbed):  # T-0829: a default lens that added nothing sits the next round out; a failed one always runs
    @staticmethod
    def lenses_in(stdin):
        return {line[6:].split(" — ")[0] for line in stdin.splitlines() if line.startswith("Lens: ")}

    def test_a_default_lens_that_added_nothing_sits_out_the_next_round(self):
        seen = os.path.join(self.tmp, "old-ideas.md")
        with open(seen, "w", encoding="utf-8") as f:  # delight's idea is one an earlier run already has
            f.write("# Old\n## Round 1\n- Idea for delight\n")  # the ideas.md bullet form: the title alone
        res = json.loads(self.fm("ideas", "--pack", self.pack, "--rounds", "2", "--dry", "0", "--seen", seen, "--json",
                                 env=dict(self.env, STUB_SUBTYPES="reliability=error_during_execution"), check=False).stdout)
        calls = self.calls()
        round1 = set().union(*(self.lenses_in(x["stdin"]) for x in calls if "Round 1: propose" in x["stdin"]))
        round2 = set().union(*(self.lenses_in(x["stdin"]) for x in calls if "Round 2: propose" in x["stdin"]))
        self.assertIn("delight", round1, "round 1 runs every default lens")
        self.assertNotIn("delight", round2, "its round added no idea, so it sits round 2 out")
        self.assertIn("reliability", round2, "a lens whose child failed is never dropped")
        self.assertIn("user value", round2, "a lens that added ideas runs again")
        self.assertEqual(json.loads(read_text(os.path.join(res["dir"], "manifest.json")))["dropped"], ["round 2: delight"])

    def test_a_lens_that_sat_a_round_out_is_back_in_the_one_after(self):
        seen = os.path.join(self.tmp, "old-ideas.md")
        with open(seen, "w", encoding="utf-8") as f:
            f.write("# Old\n## Round 1\n- Idea for delight\n")
        self.fm("ideas", "--pack", self.pack, "--rounds", "3", "--dry", "0", "--seen", seen, env=self.env)
        ran = {n: set().union(*(self.lenses_in(x["stdin"]) for x in self.calls() if f"Round {n}: propose" in x["stdin"]))
               for n in (2, 3)}
        self.assertNotIn("delight", ran[2])
        self.assertIn("delight", ran[3])

    def rated(self, rates, last):
        """A project whose saved brainstorms gave these lens rates and whose newest one ran the lenses in `last`."""
        from unittest import mock
        from sampo import ideas
        with mock.patch.object(ideas, "_brainstorms", return_value=[("2026-12-01", {"lenses": dict.fromkeys(last, ["x"])})]):
            return ideas.scaled_lenses(None, ["a", "b", "c", "d", "e", "f"],
                                       {k: {"ideas": n, "built": b, "open": 0, "dropped": 0} for k, (n, b) in rates.items()})

    def test_the_default_lenses_are_scaled_by_what_their_past_ideas_became(self):
        rates = {"a": (100, 5), "b": (100, 9), "c": (100, 6), "d": (100, 1), "e": (100, 5), "f": (10, 0)}
        kept, rested = self.rated(rates, "abcdef")
        self.assertEqual(kept, ["b", "c", "a", "e", "f"], "best first; f has too few ideas to be judged")
        self.assertEqual(rested, ["d (1 of 100 past ideas built or open)"])
        kept, rested = self.rated(rates, "abcef")
        self.assertEqual((kept[-1], rested), ("d", []), "left out of the last run, so it is tried again in this one")
        self.assertEqual(len(self.rated({x: (100, 9 if x == "a" or x == "b" or x == "c" or x == "d" else 0) for x in "abcdef"},
                                        "abcdef")[0]), 4, "two in three stay")
        self.assertEqual(self.rated({}, ""), (["a", "b", "c", "d", "e", "f"], []), "no history: as listed")

    def test_a_run_leaves_a_dry_default_lens_out_and_says_so(self):
        from sampo import ideas
        self.fm("task", "new", "Speed up the parser", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        folder = os.path.join(c.find_project(self.repo).dir, "research", "brainstorm-20260101-000000")
        os.makedirs(folder)
        with open(os.path.join(folder, "ideas.json"), "w", encoding="utf-8") as f:
            json.dump({"created": "2026-01-01T00:00:00Z", "lenses": {
                x: ["Paint the moon"] * 45 + ["Paint the moon" if x == "delight" else "Speed up the parser"] * 5
                for x in ideas.DEFAULT_LENSES}}, f)
        r = self.fm("ideas", "--pack", self.pack, "--json", env=self.env)
        self.assertIn("leaves out the lenses that went dry: delight (0 of 50 past ideas", r.stderr)
        ran = set().union(*(self.lenses_in(x["stdin"]) for x in self.calls()))
        self.assertEqual(ran & set(ideas.DEFAULT_LENSES), set(ideas.DEFAULT_LENSES) - {"delight"})

    def test_a_lens_named_with_lens_is_never_dropped(self):
        seen = os.path.join(self.tmp, "old-ideas.md")
        with open(seen, "w", encoding="utf-8") as f:
            f.write("# Old\n## Round 1\n- Idea for user value\n")
        self.fm("ideas", "--pack", self.pack, "--lens", "user value", "--lens", "bold bets", "--rounds", "2", "--dry", "0",
                "--seen", seen, env=self.env)
        round2 = set().union(*(self.lenses_in(x["stdin"]) for x in self.calls() if "Round 2: propose" in x["stdin"]))
        self.assertIn("user value", round2)


class RoundBudget(Stubbed):  # T-8099: a round's children are budget-checked before the round starts, against the spend so far
    def test_round_two_never_starts_once_round_one_has_passed_the_run_cap(self):
        self.fm("budget", "set", "--run", "0.13", "--because", "T-8099 test: the run cap")
        # the start checks both rounds (0.12 estimated); round 1 spends 0.09, so round 2's 0.06 no longer fits 0.13
        env = dict(self.env, STUB_JSON="1", STUB_COST="0.09")
        r = self.fm("ideas", "--pack", self.pack, "--lens", "delight", "--rounds", "2", "--dry", "0", "--json", env=env)
        res = json.loads(r.stdout)
        self.assertEqual(res["rounds"], 1, "round 2 never starts")
        self.assertNotIn("Round 2: propose", "".join(x["stdin"] for x in self.calls()))
        self.assertIn("the ideas run stops before round 2", r.stderr)
        self.assertIn("Idea for delight", read_text(os.path.join(res["dir"], "ideas.md")), "round 1's ideas are kept")


class CutShort(Stubbed):  # T-0831: a child cut short by its budget, its turns or its timeout says why, and is counted
    def test_each_stop_is_in_its_receipt_and_the_batch_counts_them(self):
        from sampo import budget
        env = dict(self.env, FOREMAN_IDEAS_WARM="0", STUB_SLOW_LENS="delight",
                   STUB_SUBTYPES="user value=error_max_budget_usd,bold bets=error_max_turns")
        r = self.fm("ideas", "--pack", self.pack, "--lens", "user value", "--lens", "bold bets", "--lens", "delight",
                    "--lens", "approaches", "--timeout", "2", env=env, check=False)
        self.assertEqual(r.returncode, 1, "failed lenses are refused after the round is saved")
        self.assertIn("sampo: ideas: 3 of 4 children stopped short (max budget 1, max turns 1, timeout 1)", r.stderr)
        rows = [x for x in budget.ledger(1) if x["feature"] == "ideas"]
        stops = {x["detail"].split(" (timed out")[0]: x.get("stop") for x in rows}
        self.assertEqual(stops, {"user value": "max budget", "bold bets": "max turns", "delight": "timeout",
                                 "approaches": None}, "a normal child's receipt has no stop")
