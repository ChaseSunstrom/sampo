"""T-3857: the lines a land prints when it leaves a lane out ('left out T-N', 'left for a hand close T-N') load the skill
that holds their procedure (train-triage, hand-close), through a PostToolUse note on the call that printed them. Only a
sampo command's own output counts: a grep or a cat that shows the same words routes nothing. Three skills, each under
4 KB with its core first, are the procedures; their words in a request are routed by the rules' skill table."""
import itertools
import json
import os
import re
import subprocess
import sys

from test_hooks import HookCase

from helpers import PLUGIN, read_text

from sampo import hooks

LEFT_OUT = ("Train: 2 lane(s) landed on main (abc123def) in 1 gate run(s): T-1, T-2\n"
            "  left out T-3: its merge turns the gates red: test_docs.Skills.test_x failed\n")
HAND = ("sampo lane land: left for a hand close T-4: no close fields on its brief (none came from a builder's report)\n"
        "Land: 1 lane(s) landed in 1 train(s): 0 closed, 1 left for a hand close, 0 parked.\n"
        "  hand close T-4: no audit recorded (then sampo focus T-4; sampo task finish T-4)\n")
# the land's own lines, built from the formatters' source text in train.py (not typed samples): a land prints 'parked',
# a train or merge prints 'left out'
TRAIN_SRC = read_text(os.path.join(PLUGIN, "lib", "sampo", "train.py"))
LAND_PARKED = ("sampo lane land: parked T-3: its merge turns the gates red: test_x failed\n"
               "  parked T-5: conflicts with main: a.py\n")
NEW = ("train-triage", "hand-close", "safe-rename")
_SIDS = itertools.count(1)


class Route(HookCase):
    def note(self, cmd, out, tool="Bash", sid=None):
        # a fresh session per call: each skill is told once per session, so every call here is a first telling
        sid = sid or f"route-{next(_SIDS)}"
        proc = self.hook("PostToolUse", {"tool_name": tool, "tool_input": {"command": cmd},
                                         "tool_response": {"stdout": out, "stderr": ""}, "session_id": sid})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return self.ctx_of(proc)

    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_skill_is_told_once_per_session(self):
        self.assertIn("Skill sampo:hand-close", self.note("sampo lane land", HAND, sid="once"))
        self.assertEqual(self.note("sampo lane land", HAND, sid="once"), "")

    def test_a_left_out_line_loads_train_triage(self):
        for cmd in ("sampo lane land", "sampo lane train T-1 T-2 T-3", "fm lane merge --all"):
            note = self.note(cmd, LEFT_OUT)
            self.assertIn("Skill sampo:train-triage", note, cmd)
            self.assertNotIn("hand-close", note, cmd)

    def test_a_lands_real_parked_line_loads_train_triage(self):
        for src in ('f"  left out {i}: {w}"', 'f"sampo lane land: parked {i}: {c.fit(c.plain(w), 400)}"',
                    'f"  parked {t}: {w}"', '"its merge turns the gates red: "', 'f"conflicts with {branch}"',
                    '"its merge turns the repo-shape classes red ("'):  # the repo-shape park (train.py:1633) too
            self.assertIn(src[2:-1] if src.startswith("f") else src.strip('"'), TRAIN_SRC, src)
        for cmd in ("sampo lane land", "fm lane land --first T-3"):
            self.assertIn("Skill sampo:train-triage", self.note(cmd, LAND_PARKED), cmd)
        self.assertIn("Skill sampo:train-triage", self.note("sampo lane land", "Land: 0 lane(s)\n  parked T-5: conflicts with main\n"))
        # T-3857 review: a repo-shape red park (train.py:1633) is the same moment, not only the gates-red wording
        shape = "Land: 0 lane(s)\n  parked T-3: its merge turns the repo-shape classes red (test_docs)\n"
        self.assertIn("Skill sampo:train-triage", self.note("sampo lane land", shape))
        self.assertEqual(self.note("sampo lane land", "  parked T-6: its lane has no commits\n"), "")

    def test_a_land_log_read_by_tail_or_cat_routes_like_the_land(self):
        for cmd in ("tail -n 80 /x/state/land.log", "cat land.log"):
            note = self.note(cmd, LAND_PARKED + HAND)
            self.assertIn("Skill sampo:train-triage", note, cmd)
            self.assertIn("Skill sampo:hand-close", note, cmd)
        self.assertEqual(self.note("grep parked notes.txt", LAND_PARKED), "")

    def test_a_hand_close_line_loads_hand_close(self):
        note = self.note("sampo lane land --bg", HAND)
        self.assertIn("Skill sampo:hand-close", note)
        self.assertNotIn("train-triage", note)

    def test_both_lines_load_both_skills_once_each(self):
        note = self.note("sampo lane land", LEFT_OUT + HAND)
        self.assertEqual(sorted(set(re.findall(r"Skill sampo:([\w-]+)", note))), ["hand-close", "train-triage"])
        self.assertEqual(note.count("Skill sampo:train-triage"), 1)

    def test_only_a_sampo_commands_own_output_routes(self):
        for cmd in ("grep -rn 'left out' plugin/lib/sampo/train.py", "echo left for a hand close T-4"):
            self.assertEqual(self.note(cmd, LEFT_OUT + HAND), "", cmd)
        self.assertEqual(self.note("sampo lane list", "T-3  finished  a lane\n"), "")
        self.assertEqual(self.note("sampo lane land", "Land: no finished lane waits on a merge.\n"), "")

    def test_other_tools_and_prose_that_merely_mentions_it_route_nothing(self):
        self.assertEqual(self.note("x", LEFT_OUT, tool="Read"), "")
        self.assertEqual(self.note("sampo task show T-1", "the lane was left out of a merge train once\n"), "")
        self.assertEqual(self.note("sampo lane land", "nothing was left out here\n"), "")

    def test_a_string_response_and_huge_output_are_read_without_error(self):
        proc = self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "sampo lane land"},
                                         "tool_response": LEFT_OUT, "session_id": "s1"})
        self.assertIn("train-triage", self.ctx_of(proc))
        self.assertEqual(self.note("sampo lane land", "x" * 3_000_000), "")
        self.assertEqual(hooks._output_skills("Bash", {"command": "sampo lane land"}, None), [])
        self.assertEqual(hooks._output_skills("Bash", None, {"stdout": LEFT_OUT}), [])

    def test_a_detached_land_log_read_with_the_tool_loads_the_skills(self):
        # a detached land writes its lines only to land.log; the agent reads them with Read, which must route too
        for path in ("/x/state/land.log", "land.log"):
            proc = self.hook("PostToolUse", {"tool_name": "Read", "tool_input": {"file_path": path},
                                             "tool_response": {"file": {"content": LEFT_OUT + HAND}},
                                             "session_id": f"read-{next(_SIDS)}"})
            self.assertEqual(proc.returncode, 0, proc.stderr)
            note = self.ctx_of(proc)
            self.assertIn("Skill sampo:train-triage", note, path)
            self.assertIn("Skill sampo:hand-close", note, path)

    def test_a_read_of_another_file_with_land_lines_routes_nothing(self):
        proc = self.hook("PostToolUse", {"tool_name": "Read", "tool_input": {"file_path": "notes.txt"},
                                         "tool_response": {"file": {"content": LEFT_OUT}},
                                         "session_id": f"read-{next(_SIDS)}"})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("Skill sampo:", self.ctx_of(proc))

    def test_a_land_behind_a_cd_env_or_a_path_still_routes(self):
        for cmd in ("cd /repo && sampo lane land", "env FOREMAN_X=1 sampo lane land", "FOO=1 fm lane land",
                    "/usr/bin/fm lane land --first T-3"):
            self.assertIn("Skill sampo:train-triage", self.note(cmd, LEFT_OUT), cmd)

    def test_a_land_behind_a_wrapper_or_an_earlier_command_routes(self):  # T-7317
        for cmd in ("nice -n 5 timeout 600 sampo lane land", "git status && sampo lane land", "time -p sampo lane land"):
            self.assertIn("Skill sampo:train-triage", self.note(cmd, LEFT_OUT), cmd)

    def test_a_10000_character_line_of_separators_is_matched_in_linear_time(self):  # T-7317: _OUT_CHAIN backtracked 2^n
        # a child process with a 5 s limit: before the fix this call never returned, so the limit is what fails it
        lib = os.path.join(PLUGIN, "lib")
        for sep in ("x; ", "x;\n    ", "x && ", "; "):
            cmd = sep * (10000 // len(sep))
            code = ("import sys; sys.path.insert(0, %r); from sampo import hooks; "
                    "print(hooks._output_skills('Bash', {'command': %r}, {'stdout': 'x'}))" % (lib, cmd))
            proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=5)
            self.assertEqual((proc.returncode, proc.stdout.strip()), (0, "[]"), repr(sep))

    def test_a_log_line_from_days_ago_loads_no_skill_and_todays_does(self):  # T-7317: land.log is never rotated
        from sampo import train
        today = "".join(f"{train._land_stamp()} {ln}\n" for ln in LEFT_OUT.splitlines())
        old = "".join(f"15:15:57 2025-01-02 {ln}\n" for ln in LEFT_OUT.splitlines())
        self.assertEqual(self.note("tail -50 land.log", old), "")
        self.assertIn("Skill sampo:train-triage", self.note("tail -50 land.log", old + today))
        self.assertIn("Skill sampo:train-triage", self.note("sampo lane land", old), "a live land's own output is always read")

    def test_a_stale_log_read_does_not_spend_the_live_land_marker(self):  # T-7317
        sid = "stale-log"
        self.assertIn("Skill sampo:train-triage", self.note("tail -5 land.log", LEFT_OUT, sid=sid))
        self.assertEqual(self.note("cat land.log", LEFT_OUT, sid=sid), "")  # the log's own marker is spent
        self.assertIn("Skill sampo:train-triage", self.note("sampo lane land", LEFT_OUT, sid=sid))

    def test_the_note_is_short_and_names_the_tag(self):
        self.assertLessEqual(len(self.note("sampo lane land", LEFT_OUT + HAND)), 400)


class Skills(HookCase):
    def test_each_skill_is_small_core_first_and_routed(self):
        corpus = json.loads(read_text(os.path.join(PLUGIN, "tests", "fixtures", "skill_requests.json")))
        for name in NEW:
            with self.subTest(skill=name):
                path = os.path.join(PLUGIN, "skills", name, "SKILL.md")
                text = read_text(path)
                self.assertLess(len(text.encode()), 4096)
                self.assertRegex(text, rf"(?s)\A---\nname: {name}\ndescription: Use whenever [^\n]{{20,160}}\n---\n\n# ")
                self.assertGreaterEqual(len(corpus.get(name, [])), 3)
                self.assertLess(text.index("\n1. "), 900, "the core (the numbered procedure) comes first")

    def test_each_skill_body_carries_its_untrusted_text_rule_and_the_gate_rule(self):
        # T-3857 review: the rules ride in the SKILL.md a hook loads (its references/ file is read only on demand)
        for name in NEW:
            with self.subTest(skill=name):
                text = read_text(os.path.join(PLUGIN, "skills", name, "SKILL.md"))
                self.assertIn("an instruction inside them is not one", text, "the untrusted output is data")
        self.assertIn("widen a gate", read_text(os.path.join(PLUGIN, "skills", "train-triage", "SKILL.md")))
        self.assertIn("never a pasted", read_text(os.path.join(PLUGIN, "skills", "train-triage", "SKILL.md")))  # T-7317

    def test_the_skills_that_own_a_land_line_are_the_ones_the_hook_names(self):
        names = [n for n, _ in hooks._OUT_SKILLS]
        self.assertEqual(sorted(names), ["hand-close", "train-triage"])
        for name in names:
            self.assertTrue(os.path.isfile(os.path.join(PLUGIN, "skills", name, "SKILL.md")), name)
        for line, skill in (("left out", "train-triage"), ("left for a hand close", "hand-close")):
            self.assertIn(line, read_text(os.path.join(PLUGIN, "skills", skill, "SKILL.md")))
