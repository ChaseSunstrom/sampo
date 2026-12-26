"""T-11376: the skills a hook names are followed, measured per skill over a recorded day. The fixture is one day of
skill_named, slash and Skill-call events (sanitized: session ids are short and no project is named)."""
import json
import os

from helpers import ForemanTestCase

from sampo import core as c
from sampo import skillfollow as sf

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "skill_day_2026-12-02.jsonl")


def day_rows():
    with open(FIXTURE, encoding="utf-8") as f:
        return [json.loads(ln) for ln in f if ln.strip()]


class SkillFollowed(ForemanTestCase):
    def test_december_2_observation_and_threshold_are_unchanged(self):
        self.assertEqual((sf.MIN_NAMED, sf.FOLLOW_MIN), (5, 0.7))
        observed = {s: (r["followed"], r["named"], r["rate"]) for s, r in sf.measure(day_rows()).items()
                    if r["named"] >= sf.MIN_NAMED}
        self.assertEqual(observed, {"debug-test": (0, 26, 0.0), "intake": (1, 17, 0.059),
                                    "next": (2, 44, 0.045), "review": (0, 14, 0.0)})

    # The recorded day can never change, so no test here can show that 70% is met, and a green run of this file is no proof
    # of it: `sampo usage --followed --days 7` reads the live sessions and exits 1 under 70%. T-11376 closes on that command.
    def verdict(self, *sessions, days="7"):
        """`sampo usage --followed` over sessions of (skill named, command run after it), in a fresh event log."""
        self.fm("init")
        slug = json.loads(self.fm("state", "--json").stdout)["project"]
        with open(os.path.join(c.state_dir(), "events.jsonl"), "w") as f:
            for i, (skill, *ran) in enumerate(sessions):
                rows = [{"kind": "skill_named", "skills": [skill]}, *({"kind": "tool", "tool": t, "target": x} for t, x in ran)]
                f.writelines(json.dumps({"ts": c.now(), "session_id": f"s{i}", "project": slug, **r}) + "\n" for r in rows)
        r = self.fm("usage", "--followed", "--days", days, check=False)
        return r.returncode, r.stdout

    def test_the_live_check_is_red_under_seventy_percent_and_green_from_there(self):
        ran, idle = ("debug-test", ("Bash", "pytest | sampo fail")), ("debug-test", ("Bash", "sampo task prove T-1"))
        code, said = self.verdict(*[ran] * 6, *[idle] * 4)
        self.assertEqual(code, 1, said)
        self.assertIn("debug-test: 6 of 10 sessions (60%), under 70%", said)
        code, said = self.verdict(*[ran] * 6, *[("debug-test", ("Skill", "sampo:debug-test"))], *[idle] * 3)
        self.assertEqual(code, 0, said)
        self.assertIn("debug-test: 7 of 10 sessions (70%)", said)

    def test_the_live_check_is_red_with_too_few_sessions_and_for_a_skill_it_cannot_measure(self):
        ran = ("debug-test", ("Bash", "sampo fail"))
        code, said = self.verdict(*[ran] * 4)
        self.assertEqual(code, 1, said)
        self.assertIn("nothing to judge", said)
        code, said = self.verdict(*[ran] * 5, *[("readme-visuals", ("Bash", "sampo readme plan"))] * 5)
        self.assertEqual(code, 1, said)
        self.assertIn("readme-visuals: loaded in 0 of 5 sessions; not measurable otherwise", said)

    def test_the_skill_every_idle_line_names_is_shown_and_never_decides(self):
        code, said = self.verdict(*[("debug-test", ("Bash", "sampo fail"))] * 5,
                                  *[("next", ("Bash", "sampo next"), ("Bash", "sampo task finish T-1"))] * 9)
        self.assertEqual(code, 0, said)
        self.assertIn("next: loaded in 0 of 9 sessions; not measurable otherwise (every idle session names it: not judged)", said)

    def test_a_command_most_sessions_run_is_no_sign_of_a_skill(self):
        # shares of the 1,212 sessions of 9 to 23 December that ran it: focus 37%, task finish 36%, audit 32%, capture 23%,
        # next 22%, task prove 14%; none of the kept ones is over 6%
        common = {"focus", "task finish", "audit", "capture", "next", "task prove", "check", "task evidence", "queue", "task drop"}
        self.assertEqual({s: v & common for s, v in sf.STEP_VERBS.items() if v & common}, {})
        rows = [{"kind": "skill_named", "session_id": "a", "skills": ["next"]},
                {"kind": "tool", "tool": "Bash", "session_id": "a", "target": "sampo next"}]
        self.assertEqual(sf.measure(rows)["next"], {"named": 1, "followed": 0, "rate": 0.0, "used": None})

    def test_a_session_that_names_a_skill_without_loading_it_is_not_followed(self):
        rows = [{"kind": "skill_named", "session_id": "a", "skills": ["debug-test"]},
                {"kind": "tool", "tool": "Bash", "session_id": "a", "target": "sampo state"},
                {"kind": "skill_named", "session_id": "b", "skills": ["debug-test"]},
                {"kind": "tool", "tool": "Skill", "session_id": "b", "target": "sampo:debug-test"}]
        self.assertEqual(sf.measure(rows)["debug-test"], {"named": 2, "followed": 1, "rate": 0.5, "used": 1})

    def test_a_session_that_runs_a_named_skills_own_step_after_it_was_named_used_it(self):
        named = lambda sid: {"kind": "skill_named", "session_id": sid, "skills": ["debug-test"]}
        rows = [{"kind": "tool", "tool": "Bash", "session_id": "before", "target": "sampo fail"}, named("before"),
                named("verb"), {"kind": "tool", "tool": "Bash", "session_id": "verb", "verb": "task hypo", "target": "cd /x"},
                named("old"), {"kind": "tool", "tool": "Bash", "session_id": "old", "target": "pytest -q 2>&1 | sampo fail"},
                {"kind": "tool", "tool": "Bash", "session_id": "never-named", "target": "sampo fail"}]
        self.assertEqual(sf.measure(rows)["debug-test"], {"named": 3, "followed": 0, "rate": 0.0, "used": 2})

    def test_every_step_verb_stands_in_its_own_skill(self):
        for name, verbs in sf.STEP_VERBS.items():
            with open(os.path.join(c.PLUGIN_ROOT, "skills", name, "SKILL.md"), encoding="utf-8") as f:
                text = f.read()
            for verb in verbs:
                self.assertIn(f"sampo {verb}", text, name)

    def test_the_next_command_gives_the_steps_of_the_skill_it_names(self):
        self.assertEqual(sf.steps("debug-test"), "Read the failure, not the whole log → Reproduce → Narrow it down → "
                                                 "One hypothesis at a time → Fix test-first → Prove it")
        self.assertTrue(sf.steps("intake").startswith("Capture → Expand"), sf.steps("intake"))
        self.assertEqual(sf.steps("no-such-skill"), "")
        for hint in (*c.SKILL_FOR.values(), *c.THINK_FOR.values()):
            self.assertLessEqual(len(sf.hint_steps(hint)), sf.STEPS_CHARS + 40, hint)
        self.fm("init")
        self.fm("task", "new", "Fix the login", "--type", "FIX", "--tier", "S", "--ac", "green :: true", "--step", "do it",
                "--scope", "a.py", "--focus")
        said = self.fm("next").stdout
        self.assertIn("Skill sampo:debug-test", said)
        self.assertIn("\n  its steps: " + sf.steps("debug-test"), said)
        self.assertIn("its steps: ", self.fm("next", env={"CLAUDE_CODE_SESSION_ID": ""}).stdout, "no session: told each time")
        one = {"CLAUDE_CODE_SESSION_ID": "sess-one"}
        self.assertIn("its steps: ", self.fm("next", env=one).stdout)
        again = self.fm("next", env=one).stdout
        self.assertNotIn("its steps: ", again, "once a session for each skill")
        self.assertIn("Skill sampo:debug-test", again)
        self.assertIn("its steps: ", self.fm("next", env={"CLAUDE_CODE_SESSION_ID": "sess-two"}).stdout)

    def test_a_loaded_skill_and_a_typed_one_both_count(self):
        rows = [{"kind": "skill_named", "session_id": "a", "skills": ["next"]},
                {"kind": "tool", "tool": "Skill", "session_id": "a", "target": "sampo:next"},
                {"kind": "skill_named", "session_id": "b", "skills": ["next"]},
                {"kind": "slash", "session_id": "b", "skills": ["next"]}]
        self.assertEqual(sf.measure(rows)["next"], {"named": 2, "followed": 2, "rate": 1.0, "used": None})

    def test_the_inlined_core_is_the_skills_numbered_steps_under_its_budget(self):
        text = sf.core_text("debug-test")
        self.assertTrue(text.startswith("1. **Read the failure"), text[:80])
        self.assertIn("6. **Prove it:**", text)
        block = sf.cores(["debug-test", "no-such-skill"])
        self.assertTrue(block.startswith("Sampo skill debug-test, its steps"), block[:80])
        self.assertNotIn("no-such-skill", block)
        self.assertLessEqual(len(block), sf.CORE_BYTES + 200)

    def test_a_fix_brief_stage_names_debug_test_and_a_feature_names_none(self):
        self.assertEqual(sf.stage_skills("FIX"), ["debug-test"])
        self.assertEqual(sf.stage_skills("FEATURE"), [])
