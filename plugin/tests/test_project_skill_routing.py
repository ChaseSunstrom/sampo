"""T-3877: a skill a project writes under .claude/skills (what `fm new skill` makes) is routed like Sampo's own skills:
its requests live in the project's routing file (.sampo/skill_triggers.json, {skill: [requests]}), are loaded beside
Sampo's corpus, and are measured with the same description-word ranking (a request routes to the one skill whose
description shares the most words with it, and only when that lead is strict). Rows are tagged by origin, so a project's
numbers read apart from Sampo's."""
import json
import os
import shutil
import sys
import types
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import skillroute  # noqa: E402
from test_hooks import HookCase  # noqa: E402  (T-3868: the prompt hook's own line)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def skill(root, name, description, extra=""):
    write(os.path.join(root, ".claude", "skills", name, "SKILL.md"),
          f"---\nname: {name}\ndescription: {description}\n{extra}---\n\n# {name}\n")


class T3877Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="t3877-")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        skill(self.root, "rune-page", "Build the rune page for the kalevala runes and their tablets.")
        skill(self.root, "dock-panel", "Lay out the dock panel of a dashboard with its tanks and gauges.")


class T3877ProjectSkills(T3877Base):
    def test_T_3877_project_skills_are_read_from_claude_skills_with_their_description(self):
        found = skillroute.project_skills(self.root)
        self.assertEqual(sorted(found), ["dock-panel", "rune-page"])
        self.assertIn("kalevala", found["rune-page"])

    def test_T_3877_a_skill_the_model_may_not_invoke_is_not_routed(self):
        skill(self.root, "private-notes", "Keep the private notes of the kalevala runes.",
              extra="disable-model-invocation: true\n")
        self.assertNotIn("private-notes", skillroute.project_skills(self.root))


class T3877ProjectRows(T3877Base):
    def test_T_3877_project_rows_load_from_the_project_routing_file(self):
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"),
              json.dumps({"rune-page": ["build the kalevala rune page", "show the tablets of the runes"]}))
        rows = skillroute.project_rows(self.root)
        self.assertEqual(rows, [("project", "rune-page", "build the kalevala rune page"),
                                ("project", "rune-page", "show the tablets of the runes")])

    def test_T_3877_no_routing_file_means_no_project_rows(self):
        self.assertEqual(skillroute.project_rows(self.root), [])


class T3877Route(T3877Base):
    def test_T_3877_a_request_routes_to_the_skill_whose_description_it_shares_most_with(self):
        skills = {**skillroute.project_skills(self.root)}
        self.assertEqual(skillroute.route("build the rune page with the kalevala tablets", skills), "rune-page")

    def test_T_3877_a_tie_routes_to_nothing(self):
        skills = {"a": "shared words here", "b": "shared words here"}
        self.assertIsNone(skillroute.route("shared words", skills))

    def test_T_3877_a_request_sharing_no_word_routes_to_nothing(self):
        self.assertIsNone(skillroute.route("zzz qqq", skillroute.project_skills(self.root)))


class T3877Measure(T3877Base):
    def test_T_3877_project_rows_are_measured_per_origin_beside_sampos(self):
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"), json.dumps({
            "rune-page": ["build the kalevala rune page", "show the runes and their tablets"],
            "dock-panel": ["lay out the dashboard dock with gauges"],
        }))
        report = skillroute.measure(self.root)
        self.assertEqual(report["project"]["rows"], 3)
        self.assertEqual(report["project"]["hits"], 3, report["project"])
        self.assertIn("sampo", report)
        self.assertGreater(report["sampo"]["rows"], 0)

    def test_T_3877_a_project_request_that_misroutes_is_listed_as_a_miss(self):
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"),
              json.dumps({"rune-page": ["lay out the dashboard dock"]}))
        report = skillroute.measure(self.root)
        self.assertEqual((report["project"]["hits"], report["project"]["rows"]), (0, 1))
        self.assertEqual(report["project"]["misses"], [["rune-page", "lay out the dashboard dock", "dock-panel"]])


class T3877SeedLinks(T3877Base):
    def test_T_3877_a_routing_folder_that_is_a_link_out_of_the_project_is_never_written_through(self):
        outside = tempfile.mkdtemp(prefix="t3877-out-")
        self.addCleanup(shutil.rmtree, outside, ignore_errors=True)
        os.symlink(outside, os.path.join(self.root, ".sampo"))
        with self.assertRaises(ValueError):
            skillroute.seed(self.root, "rune-page")
        self.assertFalse(os.path.exists(os.path.join(outside, "skill_triggers.json")))


class T3877Seed(T3877Base):
    def test_T_3877_a_new_skill_gets_an_empty_routing_row_that_is_not_overwritten(self):
        skillroute.seed(self.root, "rune-page")
        skillroute.seed(self.root, "dock-panel")
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"),
              json.dumps({"rune-page": ["build the kalevala rune page"], "dock-panel": []}))
        skillroute.seed(self.root, "rune-page")
        with open(os.path.join(self.root, ".sampo", "skill_triggers.json"), encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data, {"rune-page": ["build the kalevala rune page"], "dock-panel": []})

    def test_T_3877_fm_new_skill_writes_the_routing_row(self):
        from sampo import new
        from sampo import cli

        class Args:
            json = False
            text = ""

        argv = ["skill", "kiln-notes", self.root]
        orig = cli.out
        cli.out = lambda *a, **k: 0
        try:
            new._scaffold(Args(), argv)
        finally:
            cli.out = orig
        self.assertTrue(os.path.isfile(os.path.join(self.root, ".claude", "skills", "kiln-notes", "SKILL.md")))
        with open(os.path.join(self.root, ".sampo", "skill_triggers.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"kiln-notes": []})


class T3877Doctor(T3877Base):
    def check(self):
        from sampo import doctor
        return doctor.check_skill_routing(types.SimpleNamespace(root=self.root))

    def test_T_3877_doctor_names_a_project_request_that_misroutes(self):
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"),
              json.dumps({"rune-page": ["lay out the dashboard dock"]}))
        r = self.check()
        self.assertEqual(r.status, "WARN", r)
        self.assertIn("rune-page", r.detail)

    def test_T_3877_doctor_escapes_a_skill_name_with_control_bytes(self):
        # a cloned repo's skill folder named with an ESC byte: the warning shows it escaped, never raw
        name = "rune\x1bpage"
        skill(self.root, name, "Keep the kiln of gauges.")
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"), json.dumps({name: ["zzz qqq"]}))
        r = self.check()
        self.assertEqual(r.status, "WARN", r)
        self.assertNotIn("\x1b", r.detail)
        self.assertIn("'rune\\x1bpage'", r.detail)

    def test_T_3877_doctor_passes_when_every_project_request_routes(self):
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"),
              json.dumps({"dock-panel": ["lay out the dashboard dock with gauges"]}))
        self.assertEqual(self.check().status, "PASS")

    def test_T_3877_doctor_names_a_damaged_routing_file_rather_than_reading_it_empty(self):
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"), "{")
        r = self.check()
        self.assertEqual(r.status, "WARN", r)
        self.assertIn("can't be read", r.detail)


class T3868PromptSkill(T3877Base):  # T-3868: the prompt names the project skill its trigger rows match
    def routing(self, data):
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"), data if isinstance(data, str) else json.dumps(data))

    def test_T_3868_a_prompt_matching_a_trigger_row_names_its_skill(self):
        self.routing({"rune-page": ["build the kalevala rune page"]})
        self.assertEqual(skillroute.prompt_skill("please build the kalevala rune page", self.root), "rune-page")

    def test_T_3868_a_near_miss_names_nothing(self):
        self.routing({"rune-page": ["build the kalevala rune page"]})
        self.assertIsNone(skillroute.prompt_skill("refactor the billing ledger", self.root))

    def test_T_3868_a_tie_names_nothing(self):
        self.routing({"rune-page": ["kalevala tablets"], "dock-panel": ["kalevala tablets"]})
        self.assertIsNone(skillroute.prompt_skill("the kalevala tablets", self.root))

    def test_T_3868_a_damaged_routing_file_names_nothing(self):
        self.routing("{not json")
        self.assertIsNone(skillroute.prompt_skill("build the kalevala rune page", self.root))

    def test_T_3868_an_oversized_routing_file_is_not_read_and_names_nothing(self):
        self.routing({"rune-page": ["build the kalevala rune page"], "pad": ["x " * 40000]})
        self.assertIsNone(skillroute.prompt_skill("build the kalevala rune page", self.root))

    def test_T_3868_a_row_for_a_skill_not_installed_names_nothing(self):
        self.routing({"ghost": ["build the kalevala rune page"]})
        self.assertIsNone(skillroute.prompt_skill("build the kalevala rune page", self.root))

    def test_T_3868_a_skill_the_model_may_not_invoke_is_not_named(self):
        skill(self.root, "private-notes", "Keep the private notes of the kalevala runes.",
              extra="disable-model-invocation: true\n")
        self.routing({"private-notes": ["keep the kalevala runes notes"]})
        self.assertIsNone(skillroute.prompt_skill("keep the kalevala runes notes", self.root))


class T3868Hook(HookCase):  # T-3868: the prompt hook's line, once a session
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.root = self.project().root
        skill(self.root, "rune-page", "Build the rune page for the kalevala runes and their tablets.")

    def test_T_3868_the_matching_skill_is_named_once_in_a_session(self):
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"),
              json.dumps({"rune-page": ["build the kalevala rune page"]}))
        first = self.ctx_of(self.hook("UserPromptSubmit", {"prompt": "build the kalevala rune page", "session_id": "sess-t"}))
        again = self.ctx_of(self.hook("UserPromptSubmit", {"prompt": "build the kalevala rune page", "session_id": "sess-t"}))
        self.assertIn("Skill for this request: rune-page", first)
        self.assertNotIn("Skill for this request", again)

    def test_T_3868_a_damaged_routing_file_keeps_the_which_hint(self):
        write(os.path.join(self.root, ".sampo", "skill_triggers.json"), "{not json")
        ctx = self.ctx_of(self.hook("UserPromptSubmit", {"prompt": "add a --verbose flag to the CLI", "session_id": "sess-d"}))
        self.assertNotIn("Skill for this request", ctx)
        self.assertIn("Unsure which skill fits", ctx)


if __name__ == "__main__":
    unittest.main()
