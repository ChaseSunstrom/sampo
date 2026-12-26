"""T-3855: the category skills (skill-writing, problem-solving, coverage) load at the moment they fit, once a session:
on the prompt's own words, at the plan stage of an M or L task, and when a step's second evidence run fails."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import test_hooks  # the module, not its classes: a class imported by name would run twice
from helpers import ForemanTestCase, read_json

from sampo import core as c

PS = "Skill sampo:problem-solving"
COV = "Skill sampo:coverage"
SW = "Skill sampo:skill-writing"
ALL = (PS, COV, SW)


class Routing(ForemanTestCase):
    def test_the_think_table_is_sound_and_every_hint_names_a_skill_the_model_may_load(self):
        r = read_json(os.path.join(c.PLUGIN_ROOT, "skills", "routing.json"))
        self.assertEqual(set(r["think_words"]), {"problem-solving", "coverage", "skill-writing", "build", "improve",
                                                 "architect", "release", "resume"})  # T-8344: build; T-8345: improve;
        # T-11016: architect; T-14178: release, resume
        self.assertIsNone(c.routing_problem(r))
        self.assertIn("think_words must", c.routing_problem(dict(r, think_words={"coverage": "all"})))
        self.assertIn("think_words must", c.routing_problem(dict(r, think_words=["why is"])))
        self.assertEqual(set(c.THINK_FOR), set(r["think_words"]))
        for key, hint in c.THINK_FOR.items():
            if key == "build":  # T-8344: names the build index's book, not a skill
                self.assertIn("sampo playbooks show build/INDEX", hint)
                continue
            name = hint.split("sampo:")[1]
            self.assertEqual(name, key)
            with open(os.path.join(c.PLUGIN_ROOT, "skills", name, "SKILL.md"), encoding="utf-8") as f:
                self.assertNotIn("\ndisable-model-invocation: true", f.read())

    def test_words_pick_the_skill_and_near_misses_pick_none(self):
        for text, want in (("why does the cache miss on every second call?", "problem-solving"),
                           ("Why won't the login redirect work", "problem-solving"),
                           ("no idea why this keeps failing", "problem-solving"),
                           ("bisect it, it passed on Monday", "problem-solving"),
                           ("how come the export drops a column", "problem-solving"),
                           ("make it comprehensive: cover the whole space", "coverage"),
                           ("handle every edge case, nothing missed", "coverage"),
                           ("add a ton of benchmarks", "coverage"),
                           ("make it fully featured", "coverage"),
                           ("what did I leave unasked? list the unasked needs", "coverage"),
                           ("write a skill for release notes", "skill-writing"),
                           ("review the skill's description and SKILL.md", "skill-writing"),
                           ("create a skill that checks changelogs", "skill-writing")):
            with self.subTest(text=text):
                self.assertEqual(c.think_request(text), want)
        for text in ("", "fix the build", "add a --verbose flag", "that is why we kept the old name",
                     "why not add a flag?", "learn a new skill this year", "her skills are strong",
                     "the whole thing is slow", "a lot more readable", "everything is fine", "a cover letter",
                     "the test coverage report is green", "no big deal", "explain the bisection of the tree in the docs",
                     "add a test for the empty edge case", "write a comprehensive changelog entry",
                     "the hypothesis section of the paper is long", "I saw the same error message in the logs",
                     "change the skill level setting to expert"):
            with self.subTest(text=text):
                self.assertEqual(c.think_request(text), "", text)
        self.assertEqual(c.think_request(None), "")
        self.assertEqual(c.step_fails(None), 0)

    def test_architect_words_load_the_architect_skill_and_near_misses_do_not(self):  # T-11016
        for text in ("should we rewrite this whole system in Rust or re-architect it in place",
                     "rewrite it in Rust",
                     "should we rewrite the whole system in Rust?",
                     "rewrite this whole system in Go",
                     "split the monolith files into packages with a target architecture",
                     "this is a big ball of mud, redesign the system",
                     "plan a rearchitect of the sync layer",
                     "splitting the monolith into two services first",
                     "split a monolith into packages",
                     "splitting a monolith",
                     "rebuild the system from scratch in Go",
                     "rebuild from scratch instead of patching it",  # T-11901: the title's phrase; already in routing.json's architect list on the base, this guards it against regression
                     "weighing a rewrite of the sync layer or patching it",  # T-11901: the description's own words route
                     "should we weigh a rewrite or keep patching in place",
                     "weighing the rewrite against an in-place refactor"):
            with self.subTest(text=text):
                self.assertEqual(c.think_request(text), "architect")
        for text in ("refactor this function", "draw an architecture diagram for the README",
                     "architecture overview of the dashboard panels", "rewrite this docstring in plain words",
                     "the architecture of the test is fine", "split a monolithic test case",
                     "rewrite it in plain English", "rewrite it in rustic prose",
                     "rebuild the system from scratchpad notes",
                     "redesign the system settings page", "rewrite sampo's README"):  # T-13955: a UI or document object
            with self.subTest(text=text):
                self.assertNotEqual(c.think_request(text), "architect")
        self.assertEqual(c.think_request("redesign the whole system around one queue"), "architect")  # T-13955
        self.assertEqual(c.think_request("should we rewrite sampo in Rust?"), "architect")  # T-13955

    def test_architect_close_example_previews_real_medium_review_groups(self):  # T-11016
        import shlex
        from sampo import cli

        procedure = Path(c.PLUGIN_ROOT, "skills/architect/references/procedure.md").read_text(encoding="utf-8")
        example = procedure.split("`sampo task finish ", 1)[1].split("`", 1)[0]
        with cli.silent_refusals():
            args = cli.build_parser().parse_args(["task", "finish", *shlex.split(example)])
        self.assertTrue(args.dry)
        provided = {text.partition(":")[0] for text in args.lens}
        for group in c.audit_groups("M", "normal"):
            self.assertTrue(group & provided, group)
        self.assertIn("adversary", provided)


class ArchitectCensus(ForemanTestCase):
    """T-11016: exercise the checked-in example from scratch, with no imports from the measured tree."""

    def census(self, folder, files):
        root = Path(self.repo) / folder
        for name, content in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        doc = Path(c.PLUGIN_ROOT, "skills/architect/references/procedure.md").read_text(encoding="utf-8")
        code = doc.split("```python\n", 1)[1].split("\n```", 1)[0]
        script = Path(self.tmp, "census.py")
        script.write_text(code, encoding="utf-8")
        result = subprocess.run([sys.executable, "-I", str(script), str(root)], cwd=self.tmp, timeout=5,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("\x1b", result.stdout + result.stderr)
        return {row["path"]: row for row in map(json.loads, result.stdout.splitlines())}

    def test_package_initializers_and_relative_imports_are_counted_once(self):
        rows = self.census("pkg", {"__init__.py": "from . import lib\n",
                                   "lib.py": "async def get():\n    return 0\n",
                                   "sub/use.py": "from ..lib import get\nimport pkg.lib\n",
                                   "sub/__init__.py": ""})
        self.assertEqual(rows["lib.py"]["fan_in"], 2)
        self.assertEqual(rows["lib.py"]["definitions"], 1)
        self.assertEqual(rows["sub/use.py"]["fan_out"], 1)
        self.assertEqual(rows["__init__.py"]["imports"], ["lib.py"])

    def test_scripts_work_without_a_package_and_bad_sources_do_not_abort_the_report(self):
        rows = self.census("scripts", {"cli.py": "import lib\n", "lib.py": "raise RuntimeError()\n",
                                       "broken.py": "def broken(\n", "bad\x1b.py": "\0"})
        self.assertEqual(rows["cli.py"]["imports"], ["lib.py"])
        self.assertEqual(rows["lib.py"]["fan_in"], 1)
        self.assertIsNone(rows["broken.py"]["fan_out"])

    def test_other_languages_get_sizes_without_fabricated_dependency_counts(self):
        rows = self.census("sources", {"a.ts": "export const a = 1\n", "b.rs": "fn b() {}\n", "c.go": "package main\n",
                                       "vendor/x.ts": "", "node_modules/y.ts": "", ".local/z.ts": ""})
        self.assertEqual(set(rows), {"a.ts", "b.rs", "c.go"})
        for row in rows.values():
            self.assertEqual(row["lines"], 1)
            self.assertIsNone(row["fan_in"])

    def test_links_and_special_files_are_left_alone(self):
        root = Path(self.repo, "src")
        root.mkdir()
        Path(root, "missing.py").symlink_to(Path(self.tmp, "absent"))
        Path(root, "link.py").symlink_to("entry.py")
        if hasattr(os, "mkfifo"):
            os.mkfifo(root / "zpipe.py")
        self.assertEqual(list(self.census("src", {"entry.py": "pass\n"})), ["entry.py"])


class Hooks(test_hooks.HookCase):
    def ups(self, prompt, sid="s1", **kw):
        return self.ctx_of(self.hook("UserPromptSubmit", dict({"prompt": prompt, "session_id": sid}, **kw)))

    def failing_run(self, tid, step=1, cmd="false"):
        """One failed fm evidence run on a step: the ledger line the CLI writes, then the hook the failure fires."""
        self.fm("task", "evidence", tid, "--step", str(step), "--run", cmd, check=False)

    def failure_note(self, tid, sid="s1", **kw):
        return self.ctx_of(self.hook("PostToolUseFailure", dict(
            {"tool_name": "Bash", "tool_input": {"command": f'sampo task evidence {tid} --step 1 --run "false"'},
             "error": "Exit code 1", "session_id": sid}, **kw)))

    def test_prompt_words_load_the_fitting_skill_once_a_session(self):
        self.fm("init")
        for prompt, skill in (("why does the cache miss on every second call?", PS),
                              ("make it comprehensive, cover every edge case", COV),
                              ("write a skill for release notes", SW),
                              ("splitting the monolith into packages", "Skill sampo:architect"),
                              ("cut a release of the CLI", "Skill sampo:release"),  # T-14178
                              ("where were we?", "Skill sampo:resume")):
            with self.subTest(prompt=prompt):
                sid = "w-" + skill.split(":")[1]
                ctx = self.ups(prompt, sid)
                self.assertIn(skill, ctx)
                self.assertLessEqual(len(ctx.split("\nThink it through. ")[0]), 400)  # a thought may follow (T-4169)
                self.assertNotIn(skill, self.ups(prompt, sid), "said once a session")
                self.assertIn(skill, self.ups(prompt, sid + "-new"), "a new session hears it again")
                for other in ALL:
                    if other != skill:
                        self.assertNotIn(other, ctx)

    def test_architect_handles_a_rewrite_question_without_a_second_trigger(self):
        self.fm("init")
        skill = "Skill sampo:architect"
        self.assertNotIn(skill, self.ups("rewrite it in rustic prose", "rewrite"))
        self.assertIn(skill, self.ups("Should we rewrite it in Rust?", "rewrite"))
        self.assertNotIn(skill, self.ups("split the monolith", "rewrite"))

    def test_near_miss_words_load_nothing(self):
        self.fm("init")
        for i, prompt in enumerate(("fix the build", "that is why we kept the old name", "why not add a flag?",
                                    "learn a new skill this year", "a lot more readable", "the test coverage is green")):
            ctx = self.ups(prompt, f"nm-{i}")
            for skill in ALL:
                self.assertNotIn(skill, ctx, prompt)

    def test_a_note_that_does_not_fit_waits_rather_than_cutting_the_next_line(self):
        self.fm("init")
        self.task(title="x" * 150, steps=("s" * 150,))
        ctx = self.ups("why does it fail", "room")
        self.assertLessEqual(len(ctx), 400)
        self.assertIn("Next: ", ctx)
        self.assertIn('--run "<verify cmd>"', ctx, "the Next line stays whole")

    def plan_needed(self, tier):
        tid = json.loads(self.fm("task", "new", f"Plan a {tier} thing", "--type", "FEATURE", "--tier", tier,
                                 "--json").stdout)["id"]
        return tid

    def test_the_plan_stage_of_an_m_or_l_task_loads_coverage_once_and_s_does_not(self):
        self.fm("init")
        tid = self.plan_needed("M")
        nxt = json.loads(self.fm("next", "--json").stdout)
        self.assertEqual(nxt["stage"], "planning", nxt)
        self.assertEqual(nxt["skill"], c.THINK_FOR["coverage"])
        ctx = self.ups("carry on", "p1")
        self.assertIn(COV, ctx)
        self.assertNotIn(COV, self.ups("carry on again", "p1"), "once a session")
        self.assertIn(COV, self.ups("carry on", "p2"), "a new session")
        self.fm("task", "drop", tid, "not needed", "--force")
        self.plan_needed("S")
        nxt = json.loads(self.fm("next", "--json").stdout)
        self.assertEqual(nxt["stage"], "planning", nxt)
        self.assertFalse(nxt["skill"], "a small task needs no space map")
        self.assertNotIn(COV, self.ups("carry on", "p3"))

    def test_a_steps_second_failed_run_loads_problem_solving_once_and_the_first_loads_nothing(self):
        self.fm("init")
        tid = self.task(steps=("reproduce", "fix"))
        self.failing_run(tid)
        self.assertNotIn(PS, self.failure_note(tid), "one failed run is a try, not a stall")
        self.assertNotIn(PS, json.loads(self.fm("next", "--json").stdout)["skill"] or "")
        self.failing_run(tid)
        note = self.failure_note(tid)
        self.assertIn(PS, note)
        self.assertLessEqual(len(note), 300)
        self.assertEqual(json.loads(self.fm("next", "--json").stdout)["skill"], c.THINK_FOR["problem-solving"])
        self.failing_run(tid)
        self.assertNotIn(PS, self.failure_note(tid), "once a session")
        self.assertIn(PS, self.failure_note(tid, sid="s2"), "counts from the ledger: a new session still hears it")
        self.assertNotIn(PS, self.failure_note(tid, sid="s3", agent_id="a1"), "a subagent's failure is its own")

    def test_failures_on_another_step_or_a_pass_since_do_not_add_up(self):
        self.fm("init")
        tid = self.task(steps=("reproduce", "fix"))
        self.failing_run(tid)
        self.fm("task", "evidence", tid, "--step", "1", "--run", "true")  # a pass resets the step's count
        self.failing_run(tid)
        self.assertNotIn(PS, self.failure_note(tid, sid="reset"))
        self.assertEqual(c.step_fails(c.find_brief(self.project(), tid)), 1)

    def test_the_next_line_names_problem_solving_when_the_second_failure_is_already_in_the_ledger(self):
        self.fm("init")
        tid = self.task(steps=("reproduce", "fix"))
        self.failing_run(tid)
        self.failing_run(tid)
        ctx = self.ups("carry on", "next-line")
        self.assertIn(PS, ctx)
        self.assertLessEqual(len(ctx), 400)
        self.assertNotIn(PS, self.ups("carry on", "next-line"), "once a session")


class UnusedSkills(ForemanTestCase):  # T-8661: what the listing costs every turn and nobody loads
    def test_a_plugin_that_only_lists_skills_nobody_loads_here_is_named_with_the_setting_that_turns_it_off(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import doctor
        folders = {}
        for pid, skills, extra in (("slides@m", {"deck": "", "hidden": "disable-model-invocation: true\n"}, None), ("maps@m", {"atlas": ""}, None),
                                   ("guarding@m", {"scan": ""}, "hooks")):
            folders[pid] = os.path.join(self.tmp, pid)
            for name, more in skills.items():
                os.makedirs(os.path.join(folders[pid], "skills", name))
                with open(os.path.join(folders[pid], "skills", name, "SKILL.md"), "w", encoding="utf-8") as f:
                    f.write(f"---\nname: {name}\ndescription: {'words ' * 40}\n{more}---\nbody\n")
            if extra:
                os.makedirs(os.path.join(folders[pid], extra))
        here = SimpleNamespace(slug="app")

        def load(n, target, project="app"):
            return {"session_id": f"s{n}", "project": project, "kind": "tool", "tool": "Skill", "target": target}
        events = [load(n, "maps:atlas") for n in range(5)] + [load(9, "slides:deck", "another")]
        with mock.patch.object(doctor, "_enabled_plugin_paths", return_value=folders):
            r = doctor.check_unused_skills({}, here, events)
            self.assertEqual(r.status, "WARN")
            self.assertIn('{"enabledPlugins": {"slides@m": false}} in .claude/settings.local.json', r.detail)
            self.assertIn("about 60 tokens", r.detail, "the user-only skill is not in the listing")
            for name in ("maps@m", "guarding@m"):  # one is used here, one does more than list skills
                self.assertNotIn(name, r.detail)
            self.assertIn("Sampo's own not loaded here: ", r.detail)
            self.assertEqual(doctor.check_unused_skills({}, here, events + [load(3, "slides:deck")]).status, "PASS")
            few = doctor.check_unused_skills({}, here, events[:4])
            self.assertEqual((few.status, "too few" in few.detail), ("PASS", True))


class UnusedOwnSkills(ForemanTestCase):  # T-8661: doctor named them, nothing took them out of the listing
    def plugin(self, root):
        for name, extra in (("used", ""), ("idle", ""), ("typed", ""), ("ruled", ""), ("young", ""), ("aided", ""), ("release", ""), ("marked", "disable-model-invocation: true\n")):
            folder = os.path.join(root, "plugin", "skills", name)
            os.makedirs(folder)
            with open(os.path.join(folder, "SKILL.md"), "w", encoding="utf-8") as f:
                f.write(f"---\nname: {name}\ndescription: Use whenever {name} is asked for.\n{extra}---\n\n# {name}\n---\n")
        for rel, text in (("rules/r.md", "Broad work: `/sampo:ruled`.\n"), ("lib/sampo/x.py", ""), ("agents/a.md", "Load sampo:aided.\n")):
            path = os.path.join(root, "plugin", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        return os.path.join(root, "plugin")

    def events(self, days=14):
        from sampo import cost
        start = cost._since(days)
        rows = [{"ts": start + "Z", "session_id": f"s{n}", "project": f"p{n}", "kind": "tool", "tool": "Skill", "target": "sampo:used"} for n in range(5)]
        return rows + [{"ts": start + "Z", "session_id": "s1", "project": "p1", "kind": "slash", "skills": ["typed"]}]

    def test_a_skill_no_project_s_model_started_is_named_and_one_that_is_needed_is_not(self):
        from sampo import cost
        plugin, since = self.plugin(self.tmp), cost._since(14)
        self.assertEqual(cost.unused_own_skills(plugin, self.events(), since, fresh={"young"}), {"idle": 31, "typed": 32})
        elsewhere = self.events() + [dict(self.events()[0], project="another", target="sampo:idle")]
        self.assertEqual(cost.unused_own_skills(plugin, elsewhere, since, fresh={"young"}), {"typed": 32}, "every project counts")
        self.assertEqual(cost.unused_own_skills(plugin, self.events()[:4], since), {}, "too few sessions to say")
        self.assertEqual(cost.unused_own_skills(plugin, self.events(days=3), since), {}, "the log does not reach back")
        self.assertEqual(cost.unused_own_skills(plugin, [], since), {})

    def test_without_git_an_installed_copy_still_names_them_and_a_lane_marks_none(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, cost
        plugin, said = self.plugin(self.repo), []
        before = cost.listing_bytes(plugin)
        with mock.patch.object(c, "global_events", lambda since, kinds=None: iter(self.events())), \
                mock.patch.object(c, "git_names", return_value=None), \
                mock.patch.object(c, "PLUGIN_ROOT", plugin), mock.patch.object(cli, "out", lambda args, data, text: said.append((data, text)) or 0):
            cost._mark_unused(None, SimpleNamespace(root=self.repo, lane=None), cli)
            self.assertEqual((sorted(said[-1][0]["skills"]), said[-1][0]["marked"]), (["idle", "typed", "young"], False))
            self.assertIn("a new skill may be among them", said[-1][1])
            with self.assertRaisesRegex(c.PolicyError, "nothing is marked"):
                cost._mark_unused(None, SimpleNamespace(root=self.repo, lane=self.repo), cli)
        self.assertEqual(cost.listing_bytes(plugin), before)

    def test_the_mark_is_written_in_a_lane_only_and_takes_the_skill_out_of_the_listing(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, cost, which
        plugin = self.plugin(self.repo)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "x",
                        "--date=2020-01-01T00:00:00Z"], check=True, env=dict(os.environ, GIT_COMMITTER_DATE="2020-01-01T00:00:00Z"))
        said, before = [], cost.listing_bytes(plugin)
        with mock.patch.object(c, "global_events", lambda since, kinds=None: iter(self.events())), \
                mock.patch.object(c, "PLUGIN_ROOT", plugin), mock.patch.object(cli, "out", lambda args, data, text: said.append((data, text)) or 0):
            cost._mark_unused(None, SimpleNamespace(root=self.repo, lane=None), cli)
            self.assertEqual((said[-1][0]["marked"], cost.listing_bytes(plugin)), (False, before), "the main checkout is only read")
            self.assertIn("in a lane", said[-1][1])
            cost._mark_unused(None, SimpleNamespace(root=self.repo, lane=self.repo), cli)
            self.assertEqual((said[-1][0]["marked"], sorted(said[-1][0]["skills"])), (True, ["idle", "typed", "young"]))
            cost._mark_unused(None, SimpleNamespace(root=self.repo, lane=self.repo), cli)
            self.assertEqual(said[-1][0]["skills"], {}, "once")
        self.assertEqual(cost.listing_bytes(plugin), before - said[-2][0]["bytes"])
        with open(os.path.join(plugin, "skills", "idle", "SKILL.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "---\nname: idle\ndescription: Use whenever idle is asked for.\ndisable-model-invocation: true\n---\n\n# idle\n---\n")
        self.assertFalse(set(said[-2][0]["skills"]) & cost.skills_sent_to(plugin), "what test_docs asks of every marked skill")
        os.rename(os.path.join(plugin, "lib"), os.path.join(plugin, "src"))
        with mock.patch.object(cost, "unused_own_skills", return_value={"used": 1}), mock.patch.object(c, "global_events", lambda *a, **k: iter(())), \
                mock.patch.object(cli, "out", lambda args, data, text: said.append((data, text)) or 0):
            cost._mark_unused(None, SimpleNamespace(root=self.repo, lane=self.repo), cli)
        self.assertFalse(said[-1][0]["marked"], "a lane of another plugin's repository")
        loads = {s["name"]: s["load"] for s in which.skills(os.path.join(plugin, "skills"))}
        self.assertTrue(loads["idle"].startswith("Read "), "sampo which still names it, by its file")
        self.assertEqual(loads["used"], "Skill sampo:used")


class RoutingFiles(unittest.TestCase):  # T-13955: the frontmatter a skill's description is read from, and the routing seed
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def skill(self, name, text):
        path = os.path.join(self.tmp, name, "SKILL.md")
        os.makedirs(os.path.dirname(path))
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        return path

    def test_a_folded_literal_and_crlf_description_are_each_read_whole(self):
        from sampo import doctor
        folded = self.skill("folded", "---\nname: folded\ndescription: >\n  Use whenever a plan\n  is made.\n---\nbody\n")
        literal = self.skill("literal", "---\nname: literal\ndescription: |\n  line one\n  line two\n---\nbody\n")
        crlf = self.skill("crlf", "---\r\nname: crlf\r\ndescription: Plain words\r\n---\r\nbody\r\n")
        self.assertEqual(doctor._frontmatter(folded)["description"], "Use whenever a plan is made.")
        self.assertEqual(doctor._frontmatter(literal)["description"], "line one line two")
        self.assertEqual(doctor._frontmatter(crlf), {"name": "crlf", "description": "Plain words"})

    def test_two_seeds_at_once_keep_every_row(self):
        import threading
        from sampo import skillroute
        root = os.path.join(self.tmp, "project")
        os.makedirs(root)
        names = [f"skill-{i}" for i in range(8)]
        start = threading.Barrier(len(names))

        def seed(name):
            start.wait()
            skillroute.seed(root, name)

        threads = [threading.Thread(target=seed, args=(n,)) for n in names]
        for t in threads:
            t.start()
        for t in threads:
            t.join(60)
        with open(os.path.join(root, ".sampo", "skill_triggers.json"), encoding="utf-8") as f:
            self.assertEqual(sorted(json.load(f)), names, "a seed read the file before another wrote, and its row was lost")
