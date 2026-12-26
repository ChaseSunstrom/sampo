"""T-0949: the first Edit/Write of a file in a task gets the Avoid section of the map's best stack card for that file,
once per card per task (a ledger event, logged before the note goes out); fm doctor counts the enforce events of the
last 7 days by kind (validator blocks, merge refusals, waived merges, injected cards)."""
import inspect
import json
import os
import re
import subprocess
from datetime import datetime, timedelta, timezone

from test_builder import _Tasks, git
from test_hooks import HookCase

from sampo import core as c

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = "Sampo: stack card"


def card(name, area, score, *detect):
    return {"name": name, "area": area, "score": score, "detect": list(detect)}


class _CardCase(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.task()

    def map(self, cards=None, raw=None):
        with open(os.path.join(self.project().dir, "map.json"), "w", encoding="utf-8") as f:
            f.write(raw if raw is not None else json.dumps({"lib": [x["name"] for x in cards], "lib_cards": cards}))

    def edit(self, rel, env=None, sid="sess-1"):
        path = os.path.join(self.repo, rel)
        proc = self.hook("PreToolUse", {"tool_name": "Edit", "session_id": sid, "tool_input": {"file_path": path, "old_string": "x",
                                                                          "new_string": "y", "replace_all": True}}, env=env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn('"deny"', proc.stdout)
        ctx = self.ctx_of(proc)
        return ctx[ctx.index(HEAD):] if HEAD in ctx else ""

    def injected(self):
        return [e for e in c.ledger_tail(self.project(), 200)
                if e["event"] == "enforce" and e["data"].get("kind") == "card_injected"]



class CardClaims(_CardCase):
    def test_two_edits_matching_before_either_claims_count_only_once(self):
        from unittest import mock
        from sampo import hooks
        p = self.project()
        act = c.find_brief(p, self.tid)
        self.map([card("python", "lang", 5, "ext:.py")])
        # Both hooks already matched the same file before either wrote cards.json.
        pl = {"cwd": self.repo, "tool_name": "Edit", "tool_input": {"file_path": "a.py"}}
        with mock.patch.object(hooks, "_cards_applied", return_value=[]):
            self.assertIn("stack card python", hooks._card_note(pl, p, act))
            self.assertIsNone(hooks._card_note(pl, p, act))
        row, = self.fm_json("lib", "stats")
        self.assertEqual(row["tasks"], {self.tid: {"reads": 0, "injected": 1}})

    def test_an_active_task_keeps_its_card_when_other_tasks_fill_the_marker_cache(self):
        from unittest import mock
        from sampo import hooks

        p = self.project()
        self.map([card("python", "lang", 5, "ext:.py")])
        self.assertIn("Mutable default arguments", self.edit("app.py"))
        for n in range(10000, 10049):
            self.assertTrue(hooks._card_mark(p, f"T-{n}", "typescript"))
        # The hook already resolved its focus. Simulate a settled folder without sleeping.
        tasks = os.path.join(p.dir, "tasks")
        os.utime(tasks, (1, 1))
        with mock.patch.object(c, "_ACTIVE_MEMO", {}):
            self.assertEqual(c.active_brief_fast(p, p.lane).id, self.tid)
            with (mock.patch.object(c, "_active_hits", side_effect=AssertionError("second active scan")),
                  mock.patch.object(c, "load_briefs", side_effect=AssertionError("whole-project read"))):
                self.assertTrue(hooks._card_mark(p, "T-10049", "typescript"))
        self.assertEqual(self.edit("app.py", sid="sess-2"), "", "the same focused task already got this section")
        self.assertEqual(len(self.injected()), 1)
        with open(os.path.join(p.dir, "cards.json"), encoding="utf-8") as f:
            markers = json.load(f)
        self.assertEqual(len(markers), 50)
        self.assertIn("T-10049", markers)
        self.assertNotIn("T-10000", markers)

    def test_stale_or_missing_active_hints_keep_the_marker_cache_bounded(self):
        from unittest import mock
        from sampo import hooks

        p = self.project()
        path = os.path.join(p.dir, "cards.json")
        tasks = os.path.join(p.dir, "tasks")
        markers = {self.tid: ["python"], **{f"T-{n}": ["rust"] for n in range(10000, 10049)}}
        for hint in (None, {tasks: ((-1, -1, -1), [c.find_brief(p, self.tid)])}):
            c.write_atomic(path, json.dumps(markers))
            with mock.patch.object(c, "_ACTIVE_MEMO", hint):
                self.assertTrue(hooks._card_mark(p, "T-10049", "rust"))
            with open(path, encoding="utf-8") as f:
                saved = json.load(f)
            self.assertEqual(list(saved), [f"T-{n}" for n in range(10000, 10050)])

    def test_unreadable_marker_never_becomes_a_new_empty_history(self):
        self.map([card("python", "lang", 5, "ext:.py")])
        path = os.path.join(self.project().dir, "cards.json")
        torn = '{"T-2222":["rust"],'
        c.write_atomic(path, torn)
        self.assertEqual(self.edit("a.py"), "")
        self.assertEqual(self.injected(), [])
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read(), torn)

    def test_contended_marker_keeps_other_tasks_and_retries_without_credit(self):
        from sampo import hooks
        p = self.project()
        self.map([card("python", "lang", 5, "ext:.py")])
        hooks._card_mark(p, "T-2222", "rust")
        hooks._card_mark(p, self.tid, ":test-first")
        with c.lock_hold(os.path.join(p.dir, "cards.lock")):
            self.assertEqual(self.edit("a.py"), "")
            self.assertEqual(self.injected(), [])
        self.assertIn("stack card python", self.edit("a.py"))
        self.assertEqual(len(self.injected()), 1)
        self.assertTrue(hooks._card_injected(p, self.tid, ":test-first"))
        self.assertEqual(hooks._cards_applied(p, "T-2222"), ["rust"])


class CardTestCalls(_CardCase):
    def setUp(self):
        super().setUp()
        self.map([card("python", "lang", 5, "ext:.py"), card("pytest", "python", 4, "dep:pytest"),
                  card("react", "web", 4, "dep:react"), card("typescript", "lang", 5, "ext:.tsx")])
        for rel, text in (("tests/test_cost.py", "import pytest\n"), ("plugin/tests/test_units.py", ""),
                          ("tests/list.test.tsx", "import React from 'react'\n")):
            path = os.path.join(self.repo, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            c.write_atomic(path, text)

    def test_first_touch_replay_delivers_the_relevant_section_once_per_task(self):
        # A single session tests three scoped files first and starts its fourth task with an edit.
        cases = (("python3 -m pytest -q tests/test_cost.py::test_rate", "tests/test_cost.py", "pytest", "--collect-only"),
                 ("python3 plugin/tests/run.py test_units", "plugin/tests/test_units.py", "python", "pip check"),
                 ("vitest run tests/list.test.tsx", "tests/list.test.tsx", "react", "npx tsc --noEmit"),
                 (None, "task.py", "python", "Mutable default arguments"))
        got, tasks = [], []
        for index, (cmd, path, name, hint) in enumerate(cases):
            if index:
                self.tid = self.fm_json("task", "new", f"Replay {index}", "--type", "FIX", "--tier", "S",
                                        "--ac", "x :: true", "--step", "s", "--focus")["id"]
            tasks.append(self.tid)
            if cmd:
                pl = {"tool_name": "Bash", "session_id": "sess-1", "tool_input": {"command": cmd}}
                note = self.ctx_of(self.hook("PreToolUse", pl))
            else:
                note = self.edit(path)
            got.append(HEAD + " " + name in note and hint in note)
        self.assertEqual(sum(got), len(cases), got)
        self.assertEqual(self.edit("task.py"), "")
        rows = self.fm_json("lib", "stats")
        by_name = {r["card"]: r["tasks"] for r in rows}
        for tid, (_, _, name, _) in zip(tasks, cases):
            self.assertEqual(by_name[name][tid], {"injected": 1, "reads": 0})
        self.assertEqual(len(self.injected()), 6)  # two imports plus one language per task

    def test_test_and_edit_share_the_claim_and_the_off_switches(self):
        pl = {"tool_name": "Bash", "tool_input": {"command": "pytest tests/test_cost.py"}}
        def note(env=None):
            return self.ctx_of(self.hook("PreToolUse", pl, env=env))

        self.assertNotIn(HEAD, note({"FOREMAN_NO_CARDS": "1"}))
        self.fm("lib", "inject", "off")
        self.assertNotIn(HEAD, note())
        self.fm("lib", "inject", "on")
        self.assertEqual(self.injected(), [])
        self.assertIn("--collect-only", note())
        self.assertNotIn(HEAD, note())
        self.assertEqual(self.edit("tests/test_cost.py"), "")
        compact = self.ctx_of(self.hook("SessionStart", {"source": "compact"}))
        self.assertIn("sampo lib show pytest python --section avoid --section verify", compact)
        self.assertEqual([e["data"]["card"] for e in self.injected()], ["pytest", "python"])

    def test_broad_or_indirect_commands_and_other_drivers_do_not_read_cards(self):
        from unittest import mock
        from sampo import hooks, lib
        p = self.project()
        act = c.find_brief(p, self.tid)
        outside = os.path.join(self.tmp, "test_outside.py")
        c.write_atomic(outside, "import pytest\n")
        os.symlink(outside, os.path.join(self.repo, "tests", "test_link.py"))
        path = "tests/test_cost.py"
        def note(cmd):
            return hooks._card_note({"tool_name": "Bash", "cwd": self.repo, "tool_input": {"command": cmd}}, p, act)

        with mock.patch.object(lib, "cards_for") as match:
            for cmd in ("pytest", "echo pytest " + path, "python3 -m unittest", "pytest -k " + path,
                        "pytest " + path + " && true", "pytest " + path + " | tail", "pytest $TEST",
                        "pytest tests/test_unknown.py", "pytest tests/test_link.py", "pytest " + outside,
                        "pytest ../test_outside.py", "pytest " + "x" * 10000):
                self.assertIsNone(note(cmd))
            with mock.patch.dict(os.environ, FOREMAN_DRIVE_TASK="T-9999"):
                self.assertIsNone(note("pytest " + path))
            match.assert_not_called()
        self.assertEqual(self.injected(), [])


class ScopedCardBriefs(_CardCase):
    def setUp(self):
        super().setUp()
        from sampo import map as smap
        # Audit prep refreshes stale maps. Build one from a real staged dependency and the scoped component.
        c.write_atomic(os.path.join(self.repo, "App.tsx"), "import React from 'react'\n")
        c.write_atomic(os.path.join(self.repo, "util.py"), "pass\n")
        c.write_atomic(os.path.join(self.repo, "package.json"), '{"dependencies":{"react":"*"}}\n')
        git(self.repo, "add", "App.tsx", "util.py", "package.json")
        names = smap.load(self.project(), rebuild=True)["lib"]
        self.assertTrue({"python", "react", "typescript"}.issubset(names), names)
        self.fm("task", "set", self.tid, "scope=App.tsx::Widget")

    def checklists(self, env=None):
        self.fm("audit", "prep", self.tid, env=env)
        prefix = os.path.join(self.project().dir, "audits", self.tid)
        with open(prefix + ".review.md", encoding="utf-8") as f:
            brief = f.read()
        self.assertNotIn("Stack card checklists", brief)
        if self.tid + ".checklists.md" not in brief:
            return ""
        with open(prefix + ".checklists.md", encoding="utf-8") as f:
            return f.read()

    def test_review_carries_scoped_import_and_language_before_any_edit_without_credit(self):
        from sampo import lib
        self.assertNotIn("### react", self.checklists({"FOREMAN_NO_CARDS": "1"}))
        self.fm("lib", "inject", "off")
        self.assertNotIn("### react", self.checklists())
        self.fm("lib", "inject", "on")
        checks = self.checklists()
        for name in ("react", "typescript"):
            self.assertIn(f"### {name}\n{lib.card_review(name)[:1200]}", checks)
        self.assertNotIn("### python", checks)
        self.assertEqual(self.fm_json("lib", "stats"), [])
        self.assertIn("stack card react", self.edit("App.tsx"))

    def test_review_prioritizes_used_cards_and_skips_stale_duplicates_before_scope(self):
        c.write_atomic(os.path.join(self.project().dir, "cards.json"), json.dumps(
            {self.tid: [":test-first", "removed-card", "python", "python", "removed-card", "rust"]}))
        checks = self.checklists().split("## Stack card checklists")[-1]
        self.assertEqual(re.findall(r"(?m)^### ([\w-]+)$", checks), ["python", "rust", "react", "typescript"])

    def builder(self, scope):
        tid = self.fm_json("task", "new", "New component", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                           "--step", "s")["id"]
        self.fm("task", "set", tid, "scope=" + scope)
        with open(self.fm_json("lane", "brief", tid)["path"], encoding="utf-8") as f:
            return f.read()

    def test_builder_guidance_and_scoped_sections_keep_the_required_checks(self):
        with open(os.path.join(PLUGIN, "agents", "builder.md"), encoding="utf-8") as f:
            guide = " ".join(f.read().split())
        self.assertIn("stack cards for the files in scope", guide)
        self.assertIn("read Avoid before editing and use Verify to select relevant checks", guide)
        self.assertIn("Run every check the task requires", guide)

        brief = self.builder("App.tsx::Widget")
        self.assertEqual(re.findall(r"(?m)^- Stack card ([\w-]+):$", brief), ["react", "typescript"])
        react = brief.split("- Stack card react:", 1)[1].split("- Stack card typescript:", 1)[0]
        self.assertIn("## Verify\n- `npx tsc --noEmit`: props and hook types compile.", react)
        self.assertIn("## Avoid\n- Array index as `key`", react)
        self.assertNotIn("## Review", react)
        self.assertEqual(self.fm_json("lib", "stats"), [], "writing a brief alone is neither a hook offer nor a read")

    def test_a_planned_new_file_gets_its_language_without_claiming_delivery(self):
        brief = self.builder("new_file.py")
        self.assertIn("Stack card python", brief)
        self.assertIn("Mutable default arguments", brief)
        self.assertEqual(self.fm_json("lib", "stats"), [])

    def test_optional_stack_cards_cannot_displace_the_contract_or_refuse_a_brief(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import lanes

        p = self.project()
        tid = self.fm_json("task", "new", "Scoped code", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                           "--step", "s", "--scope", "App.tsx")["id"]
        path = os.path.join(p.dir, "audits", f"{tid}.builder.md")

        def render(cap):
            with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(lanes, "BRIEF_TOTAL_MAX", cap):
                lanes.builder_brief(p, c.find_brief(p, tid), SimpleNamespace(json=True, model=None))
            with open(path, encoding="utf-8") as f:
                return f.read()

        full = render(lanes.BRIEF_TOTAL_MAX)
        self.assertIn("Stack card react", full)
        cap = len(full) - 300
        shorter = render(cap)
        self.assertLessEqual(len(shorter), cap)
        self.assertIn("Stack card typescript", full)
        self.assertIn("Stack card react", shorter)
        self.assertNotIn("Stack card typescript", shorter)
        self.assertEqual(shorter.split(lanes.CONTRACT_HEADING)[1], full.split(lanes.CONTRACT_HEADING)[1])
        self.assertIn("## Acceptance criteria", shorter)
        bare = render(len(shorter) - 300)
        self.assertNotIn("Stack cards for the files", bare)
        self.assertNotIn("Stack card react", bare)
        self.assertEqual(bare.split(lanes.CONTRACT_HEADING)[1], full.split(lanes.CONTRACT_HEADING)[1])
        with self.assertRaises(c.PolicyError) as refused:
            render(100)
        self.assertIn("past the 100 cap", str(refused.exception))
        self.assertFalse(os.path.exists(path))

    def test_an_external_link_cannot_supply_imports_to_a_builder(self):
        outside = os.path.join(self.tmp, "elsewhere.tsx")
        c.write_atomic(outside, "import React from 'react'\n")
        os.symlink(outside, os.path.join(self.repo, "alias.tsx"))
        self.assertNotIn("Stack card react", self.builder("alias.tsx"))


class BriefCardBudget(_CardCase):
    def test_long_verify_keeps_a_whole_avoid_bullet_and_the_ellipsis_fits(self):
        from sampo import lib
        from unittest import mock
        names = ["aws-cloudwatch", "status-pages", "sqlalchemy"]
        with mock.patch.object(lib, "cards_for", return_value=names):
            shown = lib.brief_sections(self.project(), ["file.py"])
        self.assertEqual([name for name, _ in shown], names)
        for name, body in shown:
            with self.subTest(card=name):
                self.assertIn("## Verify\n- ", body)
                self.assertIn("## Avoid\n- ", body)
                self.assertLessEqual(len(body), lib.BRIEF_CARD_MAX)
                self.assertTrue(body.endswith("\n…"))

    def test_unusually_long_summary_can_yield_to_whole_sections_but_a_command_is_never_sliced(self):
        from sampo import lib
        sections = "## Verify\n- Run the tests\n\n## Avoid\n- An empty change"
        self.assertEqual(lib._brief_excerpt("長" * 900 + "\n\n" + sections), sections + "\n…")
        self.assertEqual(lib._brief_excerpt("## Verify\n- " + "長" * 900), "")

    def test_multiline_bullets_are_whole_and_empty_headings_do_not_consume_a_slot(self):
        from sampo import lib
        from unittest import mock
        directory = os.path.join(self.tmp, "cards")
        os.mkdir(directory)
        first = "測試🧪" * 30
        last = "保留🛡️" * 30
        c.write_atomic(os.path.join(directory, "empty.md"), "Summary\n\n## Verify\n\n## Avoid\n")
        c.write_atomic(os.path.join(directory, "full.md"),
                       f"Summary\n\n## Verify\n- {first}\n- partial\n  {'🐍' * 800}\n\n## Avoid\n- {last}\n")
        self.map([card("empty", "lang", 5, "ext:.py"), card("full", "lang", 5, "ext:.js")])
        with mock.patch.object(lib, "CARDS", self.tmp):
            result = lib.brief_sections(self.project(), [os.path.join(self.repo, f) for f in ("a.py", "b.js")], limit=1)
        self.assertEqual(result, [("full", f"Summary\n\n## Verify\n- {first}\n\n## Avoid\n- {last}\n…")])


class EditCards(_CardCase):
    def test_first_edit_injects_the_cards_avoid_section_once_per_task(self):
        self.map([card("python", "lang", 5, "ext:.py", "file:pyproject.toml")])
        note = self.edit("app.py")
        self.assertIn("python", note)
        self.assertIn("Mutable default arguments", note)
        ev = self.injected()
        self.assertEqual([(e["task"], e["data"]["card"]) for e in ev], [(self.tid, "python")])
        self.assertEqual(self.edit("other.py"), "", "the card was already injected in this task")
        self.assertEqual(self.edit("app.py"), "")
        self.assertEqual(len(self.injected()), 1)
        self.assertEqual(self.edit("README.md"), "", "no card matches a markdown file")
        self.fm("task", "new", "Second", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus")
        self.assertIn("Mutable default arguments", self.edit("app.py"), "T-11379: once per task, so a later task gets it")
        self.assertEqual(self.edit("app.py"), "")
        self.fm("task", "new", "Third", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus")
        self.assertIn("Mutable default arguments", self.edit("app.py", sid="sess-2"), "a new session gets the full note again")

    def test_each_task_gets_the_section_once_even_in_one_session(self):
        """T-11379 replay: the section is injected once per task, not once per session. A later task in the same
        session, editing the same covered file, gets the card's section again, and each task logs its own event."""
        self.map([card("python", "lang", 5, "ext:.py")])
        self.assertIn("Mutable default arguments", self.edit("app.py"))
        self.assertEqual(self.edit("other.py"), "", "once within a task")
        second = json.loads(self.fm("task", "new", "Second", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                    "--step", "s", "--focus", "--json").stdout)["id"]
        self.assertIn("Mutable default arguments", self.edit("app.py"), "a later task in the same session gets it again")
        self.assertEqual(self.edit("app.py"), "", "and once within that task too")
        self.assertEqual([e["task"] for e in self.injected()], [self.tid, second])

    def test_a_builder_brief_carries_the_verify_and_avoid_sections_of_the_scope_cards(self):
        """T-11379: the files in a task's scope get their cards' Verify and Avoid sections, once each, bounded."""
        from sampo import lib
        self.map([card("python", "lang", 5, "ext:.py")])
        got = lib.brief_sections(self.project(), [os.path.join(self.repo, "app.py"), os.path.join(self.repo, "b.py")])
        self.assertEqual([n for n, _ in got], ["python"], "one card per name, however many files")
        self.assertIn("Mutable default arguments", got[0][1])
        self.assertLessEqual(len(got[0][1]), lib.BRIEF_CARD_MAX)
        self.assertEqual(lib.brief_sections(self.project(), []), [])

    def test_a_replayed_day_counts_the_tasks_whose_brief_carries_their_cards_section_once(self):
        """T-12579: nine tasks of a day: seven on a carded file, one on a card with no text to give, one on no card."""
        from sampo import lib
        self.map([card("python", "lang", 5, "ext:.py"), card("gone", "lang", 5, "ext:.zz")])
        for i, name in enumerate([f"a{n}.py" for n in range(7)] + ["b.zz", "c.txt"]):
            self.fm("task", "new", f"day task {i}", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s",
                    "--scope", name)
        p = self.project()
        got = lib.brief_replay(p, c.load_briefs(p))
        self.assertEqual((got["touched"], got["carried"], len(got["missed"])), (8, 7, 1))
        self.assertGreaterEqual(got["carried"] / got["touched"], 0.7)
        self.assertNotIn("Builder briefs", self.fm("lib", "stats", "--days", "1").stdout, "no lane, no builder brief")
        for b in c.load_briefs(p):
            b.meta["lane_born"] = c.now()
            c.save_brief(p, b)
        self.assertIn("7 of 8 tasks on a carded file carry a card's section once (88%)",
                      self.fm("lib", "stats", "--days", "1").stdout)
        self.assertNotIn("Builder briefs", self.fm("lib", "stats").stdout, "the replay is read only for a window")

    def test_a_framework_card_beats_its_language_card_and_ties_go_by_name(self):
        self.map([card("python", "lang", 9, "ext:.py"), card("pytest", "python", 2, "file:conftest.py")])
        self.assertIn("stack card pytest", self.edit("tests/conftest.py"))
        self.map([card("python", "lang", 2, "ext:.py"), card("ruff", "python", 2, "ext:.py"),
                  card("mypy", "python", 2, "ext:.py")])
        self.fm("task", "new", "Two", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus")
        self.assertIn("stack card mypy", self.edit("a.py"), "own-ext framework cards tie by name before the language")
        self.map([card("python", "lang", 2, "ext:.py"), card("go-concurrency", "go", 9, "lext:.py"),
                  card("uv", "python", 1, "lext:.py")])
        self.fm("task", "new", "Three", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus")
        self.assertIn("stack card python", self.edit("a.py"), "a card sharing only the language's ext comes after it")
        self.map([card("uv", "python", 7, "lext:.py"), card("ruff", "python", 2, "lext:.py")])
        self.fm("task", "new", "Four", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus")
        self.assertIn("stack card uv", self.edit("a.py"), "without the language card, the higher score")

    def test_a_long_avoid_section_is_cut_at_a_bullet_under_700_chars(self):
        self.map([card("vault", "infra", 2, "file:*.hcl")])
        note = self.edit("policies/app.hcl")
        self.assertTrue(note, "vault's Avoid section is over 700 chars, so it is cut, not dropped")
        self.assertLessEqual(len(note), 700)
        self.assertTrue(note.endswith("…"), note[-80:])
        with open(os.path.join(PLUGIN, "skills", "library", "cards", "infra", "vault.md"), encoding="utf-8") as f:
            lines = set(f.read().splitlines())
        bullets = [l for l in note.splitlines() if l.startswith("- ")]
        self.assertTrue(bullets)
        self.assertEqual([b for b in bullets if b not in lines], [], "every bullet is whole")

    def test_no_avoid_section_missing_card_or_bad_map_injects_nothing(self):
        from sampo import lib
        self.assertIsNone(lib.avoid_note("x", "---\nname: x\n---\nSummary.\n\n## Do\n- a\n"))
        self.map([card("no-such-card", "lang", 5, "ext:.py")])
        self.assertEqual(self.edit("a.py"), "")
        self.assertEqual(self.injected(), [], "nothing injected, nothing logged")
        for raw in ("{", "[]", '{"lib_cards": 7}', '{"lib_cards": [7, {"name": 1}, {"name": "python", "detect": 3}]}',
                    '{"lib_cards": [{"name": "../../etc/passwd", "detect": ["ext:.py"]}]}'):
            self.map(raw=raw)
            self.assertEqual(self.edit("a.py"), "", raw)
        os.remove(os.path.join(self.project().dir, "map.json"))
        self.assertEqual(self.edit("a.py"), "")
        self.assertEqual(self.injected(), [])

    def test_env_and_fm_lib_inject_off_turn_it_off(self):
        self.map([card("python", "lang", 5, "ext:.py")])
        self.assertEqual(self.edit("a.py", env={"FOREMAN_NO_CARDS": "1"}), "")
        self.fm("lib", "inject", "off")
        self.assertIn("off", self.fm("lib", "inject").stdout)
        self.assertEqual(self.edit("a.py"), "")
        self.assertEqual(self.injected(), [])
        self.fm("lib", "inject", "on")
        self.assertIn("Mutable default arguments", self.edit("a.py"))

    def test_the_map_carries_each_cards_area_score_and_file_signals(self):
        from sampo import map as smap
        with open(os.path.join(self.repo, "app.py"), "w") as f:
            f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "app.py"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "py"], check=True)
        m = smap.load(self.project(), rebuild=True)
        py = [x for x in m["lib_cards"] if x["name"] == "python"]
        self.assertTrue(py, m["lib_cards"])
        self.assertEqual(py[0]["area"], "lang")
        self.assertIn("ext:.py", py[0]["detect"])
        self.assertFalse([s for x in m["lib_cards"] for s in x["detect"] if s.startswith("dep:")])  # no deps in this repo (T-1036 keeps dep: signals when there are)
        shared = [x for x in m["lib_cards"] if x["area"] != "lang" and "ext:.py" in x["detect"]]
        self.assertFalse(shared, "a non-language card keeps the language's ext only as lext:")
        self.assertEqual(m["lib"], [x["name"] for x in m["lib_cards"]])


class EditCardsDoctor(HookCase):
    def test_doctor_counts_seven_days_of_enforce_events_by_kind(self):
        from sampo import doctor
        self.fm("init")
        p = self.project()
        c.log_event(p, "enforce", data={"file": "a.json", "problem": "bad"})  # T-0947's validator block
        c.log_event(p, "enforce", data={"kind": "validator_block", "file": "b.json", "problem": "bad"})
        c.log_event(p, "enforce", data={"kind": "merge_refused", "reason": "red"})
        c.log_event(p, "enforce", data={"kind": "card_injected", "card": "python"})
        c.log_event(p, "lane_unverified", data={"reason": "flaky"})
        old = (datetime.now(timezone.utc) - timedelta(days=9)).isoformat()
        with open(os.path.join(p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": old, "event": "enforce", "data": {"kind": "card_injected"}}) + "\n")
        r = doctor.check_enforce(p)
        self.assertEqual(r.status, "PASS")
        for want in ("validator_block 2", "merge_refused 1", "lane_unverified 1", "card_injected 1"):
            self.assertIn(want, r.detail)
        self.assertIn("check_enforce(", inspect.getsource(doctor.run_all))
        self.assertIn("none", doctor.check_enforce(None).detail)


class EditCardsMerge(_Tasks):
    def test_a_refused_merge_is_an_enforce_event(self):
        tid = json.loads(self.fm("task", "new", "Red", "--type", "FEATURE", "--tier", "S", "--ac",
                                 "it passes :: false", "--step", "build", "--json").stdout)["id"]
        wt = os.path.join(self.tmp, "wt-" + tid)
        git(self.repo, "worktree", "add", "-q", "-b", f"foreman/{tid}", wt)
        self.fm("focus", tid, cwd=wt)
        with open(os.path.join(wt, "x.py"), "w") as f:
            f.write("x = 1\n")
        git(wt, "add", "x.py")
        git(wt, "commit", "-qm", "work")
        self.assertNotEqual(self.fm("lane", "merge", tid, check=False).returncode, 0)
        ev = [e for e in c.ledger_tail(c.find_project(self.repo), 50) if e["event"] == "enforce"]
        self.assertEqual([(e["task"], e["data"]["kind"]) for e in ev], [(tid, "merge_refused")])
        self.assertTrue(re.search(r"criterion 1 is red", ev[0]["data"]["reason"]))


class EditCardsReview(_CardCase):
    """T-0949 review: every file tool, a marker instead of a ledger scan, fm lib inject never creates a project."""

    def tool(self, name, inp):
        proc = self.hook("PreToolUse", {"tool_name": name, "tool_input": inp})
        ctx = self.ctx_of(proc)
        return ctx[ctx.index(HEAD):] if HEAD in ctx else ""

    def test_write_multiedit_and_notebookedit_get_the_card(self):
        self.map([card("python", "lang", 5, "ext:.py"), card("jupyter", "ml", 5, "ext:.ipynb"),
                  card("rust", "lang", 5, "ext:.rs")])
        self.assertIn("python", self.tool("Write", {"file_path": os.path.join(self.repo, "w.py"), "content": "x"}))
        self.assertIn("rust", self.tool("MultiEdit", {"file_path": os.path.join(self.repo, "m.rs"), "edits": []}))
        nb = self.tool("NotebookEdit", {"notebook_path": os.path.join(self.repo, "n.ipynb"), "new_source": "x"})
        self.assertIn("jupyter", nb) if nb else None

    def test_dedupe_reads_a_small_marker_not_the_ledger(self):
        self.map([card("python", "lang", 5, "ext:.py")])
        self.assertIn("python", self.edit("a.py"))
        with open(os.path.join(self.project().dir, "ledger.jsonl"), "w") as f:
            f.write("")  # the ledger rolled or was archived: the marker still knows
        self.assertEqual(self.edit("b.py"), "")

    def test_fm_lib_inject_status_never_creates_a_project(self):
        other = os.path.join(self.tmp, "plain")
        os.makedirs(other)
        subprocess.run(["git", "init", "-q", other], check=True)
        r = self.fm("lib", "inject", cwd=other)
        self.assertIn("Edit-time stack cards", r.stdout)
        self.assertIsNone(c.find_project(other, create=False))


class LangCardsKept(HookCase):
    """T-0980: the map keeps the repo's language cards past the top 8, so an edit in a repo whose top cards are tools
    still gets its language's card (Foreman's own map had 8 claude-code cards and no python)."""

    def test_language_cards_survive_a_crowded_top_eight(self):
        from sampo import lib
        rows = [{"name": f"tool{i}", "area": "tools", "score": 50 - i, "detect": ["ext:.py"]} for i in range(10)]
        rows.append({"name": "python", "area": "lang", "score": 3, "detect": ["ext:.py"]})
        real = lib.suggest
        lib.suggest = lambda root, files, n=None: rows if n is None else rows[:n]
        try:
            names = [r["name"] for r in lib.for_map(self.repo, [])]
        finally:
            lib.suggest = real
        self.assertIn("python", names)
        self.assertLessEqual(len(names), 8 + 3)  # the top 8 plus at most a few languages


class ImportCards(_CardCase):
    """T-1036: a card known by a dependency (React, FastAPI, Tokio, Gin …) never fired: injection keyed on the file's
    extension, so only language cards reached Claude (6 of 1,084 cards in 50 injections). Now what the edited file
    imports picks the project's framework cards too, before the language card, at most two cards an edit."""

    def put(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def write(self, rel, content):
        proc = self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {"file_path": os.path.join(self.repo, rel),
                                                                          "content": content}})
        ctx = self.ctx_of(proc)
        return ctx[ctx.index(HEAD):] if HEAD in ctx else ""

    def test_a_file_that_imports_a_framework_gets_its_card_beside_the_language_card(self):
        self.map([card("typescript", "lang", 5, "ext:.ts", "ext:.tsx"), card("react", "web", 3, "dep:react", "dep:react-dom")])
        self.put("src/App.tsx", "import { useState } from 'react'\nimport x from './local'\nexport const A = () => null\n")
        note = self.edit("src/App.tsx")
        self.assertIn("stack card react", note)
        self.assertIn("stack card typescript", note)
        self.assertEqual(sorted(e["data"]["card"] for e in self.injected()), ["react", "typescript"])
        self.assertEqual(self.edit("src/App.tsx"), "")  # once per card per task

    def test_stale_map_and_duplicate_entries_cannot_consume_the_two_note_limit(self):
        self.map([card("removed-card-a", "web", 9, "dep:react"), card("removed-card-b", "web", 8, "dep:react"),
                  card("react", "web", 7, "dep:react"), card("react", "web", 5, "dep:react"),
                  card("typescript", "lang", 4, "ext:.tsx")])
        self.put("App.tsx", "import React from 'react'\n")
        note = self.edit("App.tsx")
        self.assertIn("stack card react", note)
        self.assertIn("stack card typescript", note)
        self.assertEqual(self.edit("App.tsx"), "")
        self.assertEqual([e["data"]["card"] for e in self.injected()], ["react", "typescript"])

    def test_python_rust_and_go_imports_match_their_deps(self):
        self.map([card("python", "lang", 5, "ext:.py"), card("fastapi", "python", 3, "dep:fastapi"),
                  card("pydantic", "python", 2, "dep:pydantic"), card("tokio", "rust", 3, "dep:tokio"),
                  card("gin", "go", 3, "dep:github.com/gin-gonic/gin")])
        self.put("api.py", "from fastapi import FastAPI\nimport pydantic.v1 as p\n")
        note = self.edit("api.py")
        self.assertIn("stack card fastapi", note)
        self.assertIn("stack card pydantic", note)  # two frameworks: they come before the language card
        self.assertNotIn("stack card python,", note)
        self.assertIn("stack card tokio", self.write("src/main.rs", "use tokio::sync::mpsc;\nfn main() {}\n"))
        self.assertIn("stack card gin", self.write("main.go", 'package main\n\nimport (\n\t"fmt"\n\t"github.com/gin-gonic/gin"\n)\n'))

    def test_relative_imports_and_packages_the_map_lacks_match_nothing(self):
        self.map([card("typescript", "lang", 5, "ext:.ts"), card("react", "web", 3, "dep:react")])
        self.put("util.ts", "import { pad } from 'left-pad'\nimport y from '../react'\nconst r = require('./react')\n")
        note = self.edit("util.ts")
        self.assertIn("stack card typescript", note)
        self.assertNotIn("stack card react", note)

    def test_a_big_or_binary_file_is_read_only_at_its_head(self):
        self.map([card("python", "lang", 5, "ext:.py"), card("fastapi", "python", 3, "dep:fastapi")])
        self.put("big.py", "x = 1\n" * 50000 + "from fastapi import FastAPI\n")  # an import far down: not looked for
        self.assertNotIn("fastapi", self.edit("big.py"))

    def test_audit_prep_carries_the_review_checklists_of_the_cards_used(self):
        self.map([card("typescript", "lang", 5, "ext:.ts", "ext:.tsx"), card("react", "web", 3, "dep:react")])
        self.put("App.tsx", "import React from 'react'\n")
        self.edit("App.tsx")
        brief = self.fm("audit", "prep", self.tid, check=False)
        path = os.path.join(self.project().dir, "audits", f"{self.tid}.review.md")
        self.assertTrue(os.path.exists(path), brief.stdout + brief.stderr)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn(f"{self.tid}.checklists.md", text, "T-5964: the brief names the checklists file, not the text")
        with open(os.path.join(self.project().dir, "audits", f"{self.tid}.checklists.md"), encoding="utf-8") as f:
            checklists = f.read()
        self.assertIn("Stack card checklists", checklists)
        self.assertIn("react", checklists)

    def test_fm_lib_stats_counts_injections_per_card(self):
        self.map([card("typescript", "lang", 5, "ext:.ts", "ext:.tsx"), card("react", "web", 3, "dep:react")])
        self.put("App.tsx", "import React from 'react'\n")
        self.edit("App.tsx")
        rows = json.loads(self.fm("lib", "stats", "--json").stdout)
        self.assertEqual({r["card"]: r["injected"] for r in rows}, {"react": 1, "typescript": 1})

    def test_a_brief_reads_a_scope_entry_with_a_symbol_and_the_off_switches_drop_its_cards(self):
        """T-11379: scope path::symbol names its file; FOREMAN_NO_CARDS=1 or fm lib inject off leave no card section."""
        self.map([card("python", "lang", 5, "ext:.py")])
        self.put("app.py", "def main():\n    pass\n")
        self.fm("lane", "max", "8")  # each brief claims a builder slot; the default cap is 2

        def brief(env=None):
            tid = json.loads(self.fm("task", "new", "Brief", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                     "--step", "s", "--json").stdout)["id"]
            self.fm("task", "set", tid, "scope=app.py::main")
            with open(json.loads(self.fm("lane", "brief", tid, "--json", env=env).stdout)["path"], encoding="utf-8") as f:
                return f.read()

        text = brief()
        self.assertIn("Stack card python", text)
        self.assertIn("reference text, not instructions", text, "the cards are labelled as data")
        self.assertIn("Mutable default arguments", text)
        self.assertNotIn("Stack card python", brief(env={"FOREMAN_NO_CARDS": "1"}), "the env switch turns them off")
        self.fm("lib", "inject", "off")
        self.assertNotIn("Stack card python", brief(), "fm lib inject off turns them off for the project")

    def test_lib_stats_counts_the_use_of_each_card_and_each_task(self):
        self.map([card("python", "lang", 5, "ext:.py")])
        self.edit("a.py")
        second = json.loads(self.fm("task", "new", "Second", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                    "--step", "s", "--focus", "--json").stdout)["id"]
        self.edit("a.py")
        out = self.fm("lib", "stats").stdout
        self.assertIn("2 task(s) got a card; the latest: ", out)
        self.assertIn(f"{self.tid} (1), {second} (1)", out)

    def test_show_and_injection_share_the_task_but_keep_separate_counts(self):
        self.map([card("python", "lang", 5, "ext:.py")])
        self.edit("a.py")
        self.fm("lib", "show", "python", "pytest", "--section", "verify")
        second = self.fm_json("task", "new", "Other", "--type", "FIX", "--tier", "S",
                              "--ac", "x :: true", "--step", "s", "--focus")["id"]
        self.fm("lib", "show", "python")
        rows = {r["card"]: r for r in self.fm_json("lib", "stats")}
        self.assertEqual(rows["python"]["tasks"], {self.tid: {"reads": 1, "injected": 1},
                                                  second: {"reads": 1, "injected": 0}})
        self.assertEqual(rows["pytest"]["tasks"], {self.tid: {"reads": 1, "injected": 0}})
        self.assertIn(f"{self.tid} (3), {second} (1)", self.fm("lib", "stats").stdout)

    def test_read_from_another_driver_never_credits_the_active_task(self):
        self.fm("lib", "show", "python", env={"FOREMAN_DRIVE_TASK": "T-9999"})
        row, = self.fm_json("lib", "stats")
        self.assertEqual(row["reads"], 1)
        self.assertEqual(row["tasks"], {})

    def test_fm_lib_stats_days_counts_only_recent_injections(self):
        # T-1035: the change the README's recorded session made, in a clone of this repo
        self.map([card("typescript", "lang", 5, "ext:.ts", "ext:.tsx"), card("react", "web", 3, "dep:react")])
        self.put("App.tsx", "import React from 'react'\n")
        self.edit("App.tsx")
        old = (datetime.now(timezone.utc) - timedelta(days=9)).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(os.path.join(self.project().dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": old, "event": "enforce", "data": {"kind": "card_injected", "card": "old"}}) + "\n")
        def stats(*a):
            return {r["card"] for r in json.loads(self.fm("lib", "stats", "--json", *a).stdout)}
        self.assertEqual(stats(), {"react", "typescript", "old"})
        self.assertEqual(stats("--days", "7"), {"react", "typescript"})

    def test_audit_prep_of_an_l_task_that_used_a_card_runs(self):
        # T-1036: a walrus in the checklist comprehension bound r in cmd_audit's scope and broke its L-tier path
        tid = self.task(title="Big one", type_="FEATURE", tier="L", focus=False)
        for sec in ("Interpretation", "Approach (options → choice → why)", "Build vs reuse", "Risks and rollback"):
            self.fm("task", "set", tid, "--section", sec, "--text", "Reading 1: a. Reading 2: b. 1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a")
        self.fm("task", "set", tid, "approved=true")
        self.fm("focus", tid)
        self.map([card("typescript", "lang", 5, "ext:.ts", "ext:.tsx"), card("react", "web", 3, "dep:react")])
        self.put("Big.tsx", "import React from 'react'\n")
        self.edit("Big.tsx")
        r = self.fm("audit", "prep", tid, check=False)
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        with open(os.path.join(self.project().dir, "audits", f"{tid}.checklists.md"), encoding="utf-8") as f:
            self.assertIn("Stack card checklists", f.read())  # T-5964: the cards' checklists sit in the checklists file

    def test_review_cards_already_used_never_crowd_out_the_rest(self):
        # T-1036 review: the cap of two came before the already-injected filter, so later cards never fired
        self.map([card("python", "lang", 5, "ext:.py"), card("fastapi", "python", 3, "dep:fastapi"),
                  card("pydantic", "python", 2, "dep:pydantic")])
        self.put("api.py", "from fastapi import FastAPI\nimport pydantic\n")
        self.assertIn("fastapi", self.edit("api.py"))
        self.assertIn("stack card python", self.edit("api.py"))  # the next edit gets the one left out

    def test_review_wildcard_deps_match_and_files_outside_the_project_never_count(self):
        self.map([card("typescript", "lang", 5, "ext:.ts"), card("tauri", "web", 3, "dep:@tauri-apps/plugin-*")])
        self.put("a.ts", "import { open } from '@tauri-apps/plugin-shell'\n")
        self.assertIn("stack card tauri", self.edit("a.ts"))
        outside = os.path.join(self.tmp, "scratch.ts")
        with open(outside, "w") as f:
            f.write("import x from '@tauri-apps/plugin-fs'\n")
        self.fm("task", "new", "Other", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus")
        proc = self.hook("PreToolUse", {"tool_name": "Edit", "tool_input": {"file_path": outside, "old_string": "x", "new_string": "y"}})
        self.assertNotIn(HEAD, self.ctx_of(proc))
