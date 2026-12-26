"""T-3285 (moon C-005835): two open builder lanes that add the same function, or touch the same file, overlap. The lead
sees one OVERLAP line per pair in fm lane list, so one of them is merged or stopped before the other conflicts. Review
fixes: uncommitted and untracked work counts, hub files every lane edits don't pair two lanes, generic and test names
aren't defs, a lane git can't read is named (OVERLAP ?), and a long name list is cut before the advice."""
# map-links: plugin/lib/sampo/lane_overlap.py plugin/lib/sampo/lanes.py
import json
import os
import subprocess
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lane_overlap as ov

G = ["git", "-c", "user.name=t", "-c", "user.email=t@localhost", "-c", "commit.gpgsign=false"]


class Overlap(unittest.TestCase):
    def lanes(self):
        return {
            "T-1": {"files": ["plugin/lib/a.py"], "defs": ["shared_helper", "only_one"]},
            "T-2": {"files": ["plugin/lib/b.py"], "defs": ["shared_helper"]},  # same new function as T-1
            "T-3": {"files": ["plugin/lib/a.py"], "defs": ["other"]},  # same file as T-1
            "T-4": {"files": ["docs/x.md"], "defs": ["unrelated"]},  # shares nothing
        }

    def test_a_shared_def_or_a_shared_file_pairs_two_lanes_and_an_unrelated_lane_stays_out(self):
        rows = ov.overlap(self.lanes())
        self.assertEqual({(r["a"], r["b"]) for r in rows}, {("T-1", "T-2"), ("T-1", "T-3")})
        self.assertEqual((rows[0]["a"], rows[0]["b"]), ("T-1", "T-2"), "a shared new function ranks above a shared file")
        self.assertEqual(rows[0]["defs"], ["shared_helper"])
        self.assertEqual(rows[0]["files"], [])
        self.assertEqual(rows[1]["files"], ["plugin/lib/a.py"])

    def test_the_line_names_both_tasks_and_what_they_share(self):
        lines = ov.lines({"overlaps": ov.overlap(self.lanes()), "unscanned": []})
        self.assertTrue(lines[0].startswith("OVERLAP T-1 and T-2"), lines)
        self.assertIn("shared_helper", lines[0])
        self.assertIn("merge", lines[0].lower(), "the advice says what to do with the pair")
        self.assertIn("plugin/lib/a.py", lines[1])
        self.assertNotIn("T-4", "\n".join(lines))

    def test_no_shared_def_or_file_prints_nothing(self):
        self.assertEqual(ov.overlap({"T-1": {"files": ["a.py"], "defs": ["x"]},
                                     "T-2": {"files": ["b.py"], "defs": ["y"]}}), [])
        self.assertEqual(ov.lines({"overlaps": [], "unscanned": []}), [])
        self.assertEqual(ov.overlap({}), [])

    def test_hub_files_every_lane_edits_never_pair_two_lanes_but_a_shared_code_file_still_does(self):
        hub = {"files": ["CHANGELOG.md", "MASTER.md", "docs/map/files-lib-2.md"], "defs": []}
        self.assertEqual(ov.overlap({"T-1": dict(hub), "T-2": dict(hub)}), [])
        rows = ov.overlap({"T-1": {"files": ["CHANGELOG.md", "a.py"], "defs": []},
                           "T-2": {"files": ["a.py", "CHANGELOG.md"], "defs": []}})
        self.assertEqual(rows[0]["files"], ["a.py"], "the hub file drops out of the shared list")

    def test_pairs_are_capped_at_MAX_PAIRS(self):
        rows = ov.overlap({f"T-{i}": {"files": [], "defs": ["x"]} for i in range(10)})
        self.assertEqual(len(rows), ov.MAX_PAIRS, "45 pairs share x; the line list stops at MAX_PAIRS")

    def test_a_long_name_list_is_cut_and_the_advice_tail_stays(self):
        names = [f"plugin/lib/some_long_module_name_{i}_with_a_long_tail.py" for i in range(4)]
        rows = ov.overlap({"T-1": {"files": names, "defs": []}, "T-2": {"files": names, "defs": []}})
        line = ov.lines({"overlaps": rows, "unscanned": []})[0]
        self.assertLessEqual(len(line), 240, line)
        self.assertTrue(line.endswith("merge one first; the other rebases on it"), line)

    def test_a_lane_that_could_not_be_scanned_prints_a_question_note(self):
        self.assertEqual(ov.lines({"overlaps": [], "unscanned": ["T-9"]}), ["OVERLAP ?: T-9 not scanned"])

    # T-10639: two lanes that edit the same rule bullet or the same list share no def and (hub files aside) no file, and
    # merge clean, and still break each other: the pair is named by its rule keys
    def test_a_shared_rule_key_pairs_two_lanes_that_share_no_def_or_file(self):
        rows = ov.overlap({"T-1": {"files": ["MASTER.md", "a.py"], "defs": [], "rules": ["rule:fmlane_overlap", "list:a.py::ENVS"]},
                           "T-2": {"files": ["MASTER.md", "b.py"], "defs": [], "rules": ["rule:fmlane_overlap", "rule:other"]}})
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["defs"], rows[0]["files"], rows[0]["rules"]), ([], [], ["rule:fmlane_overlap"]))
        line = ov.lines({"overlaps": rows, "unscanned": []})[0]
        self.assertTrue(line.startswith("OVERLAP T-1 and T-2"), line)
        self.assertIn("fmlane_overlap", line)
        self.assertNotIn("rule:", line, "the line names the rule, not its key prefix")

    def test_distinct_rule_keys_and_lanes_without_rules_pair_nothing(self):
        self.assertEqual(ov.overlap({"T-1": {"files": [], "defs": [], "rules": ["rule:a"]},
                                     "T-2": {"files": [], "defs": [], "rules": ["rule:b"]},
                                     "T-3": {"files": [], "defs": []}}), [])

    def test_a_shared_def_still_ranks_above_a_shared_rule(self):
        rows = ov.overlap({"T-1": {"files": [], "defs": [], "rules": ["rule:a"]}, "T-2": {"files": [], "defs": [], "rules": ["rule:a"]},
                           "T-3": {"files": [], "defs": ["x"]}, "T-4": {"files": [], "defs": ["x"]}})
        self.assertEqual([(r["a"], r["b"]) for r in rows], [("T-3", "T-4"), ("T-1", "T-2")])


class Repo(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.write(self.repo, "plugin/lib/a.py", "def old():\n    return 1\n\ndef gone():\n    return 2\n")
        self.git("add", "-A", cwd=self.repo)
        self.git("commit", "-qm", "base", cwd=self.repo)
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *a, cwd=None):
        return subprocess.run(G + list(a), cwd=cwd or self.repo, capture_output=True, text=True, check=True).stdout

    def write(self, root, rel, text):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def branch(self, name, files):
        """A lane folder on a new branch with files committed; returns the folder."""
        path = os.path.join(self.tmp, name.replace("/", "-"))
        self.git("worktree", "add", "-q", "-b", name, path, cwd=self.repo)
        for rel, text in files.items():
            self.write(path, rel, text)
        self.git("add", "-A", cwd=path)
        self.git("commit", "-qm", name, cwd=path)
        return path


class Facts(Repo):
    def test_facts_list_the_files_and_the_defs_a_branch_adds_and_not_the_context_or_removed_ones(self):
        path = self.branch("foreman/T-1", {"plugin/lib/a.py": "def old():\n    return 3\n\ndef shared_helper():\n    return 4\n",
                                           "plugin/lib/new.py": "class Thing:\n    pass\n"})
        got = ov.facts(path, self.base)
        self.assertEqual(got["files"], ["plugin/lib/a.py", "plugin/lib/new.py"])
        self.assertEqual(got["defs"], ["Thing", "shared_helper"], "old is only context, gone is removed")
        self.assertTrue(got["scanned"])

    def test_uncommitted_edits_and_untracked_files_in_the_lane_folder_count(self):
        path = self.branch("foreman/T-2", {"plugin/lib/a.py": "def old():\n    return 1\n"})
        self.write(path, "plugin/lib/a.py", "def old():\n    return 1\n\ndef pending_helper():\n    return 5\n")
        self.write(path, "plugin/lib/fresh.py", "def untracked_helper():\n    return 6\n")
        got = ov.facts(path, self.base)
        self.assertEqual(got["files"], ["plugin/lib/a.py", "plugin/lib/fresh.py"], "a live builder's uncommitted work")
        self.assertEqual(got["defs"], ["pending_helper", "untracked_helper"])

    def test_prose_that_starts_with_a_def_keyword_is_not_a_def(self):
        path = self.branch("foreman/T-3", {"docs/notes.md": "function returns the total here\nsub total is computed\n"})
        got = ov.facts(path, self.base)
        self.assertEqual(got["files"], ["docs/notes.md"])
        self.assertEqual(got["defs"], [], "a word after the keyword with no '(', ':', '{' or '=' is prose")

    def test_generic_and_test_names_are_not_defs(self):
        path = self.branch("foreman/T-4", {"plugin/lib/g.py": "def main():\n    pass\n\ndef setUp(self):\n    pass\n\n"
                                                              "def test_x():\n    pass\n\ndef unique_name():\n    pass\n"})
        self.assertEqual(ov.facts(path, self.base)["defs"], ["unique_name"], "main, setUp and test_* are everywhere")

    def test_tracked_paths_and_budget_use_one_nul_delimited_read(self):
        files = {"a\tb.py": "def helper_tab():\n    pass\n", "image.bin": "\0binary"}
        path = self.branch("foreman/stats", files)
        with mock.patch.object(ov, "_git", wraps=ov._git) as git:
            got = ov.facts(path, self.base)
        self.assertTrue(got["scanned"])
        self.assertEqual(got["files"], sorted(files))
        self.assertEqual(sum(call.args[1] == "diff" for call in git.call_args_list), 2)
        with mock.patch.object(ov, "MAX_LINES", 1), mock.patch.object(ov, "_git", wraps=ov._git) as git:
            over = ov.facts(path, self.base)
        self.assertFalse(over["scanned"])
        self.assertEqual(over["files"], sorted(files))
        self.assertEqual(sum(call.args[1] == "diff" for call in git.call_args_list), 1)

    def read(self, path, base):
        """(facts, the git verbs it ran), through the memo on disk: each call opens it anew, as a new process does."""
        with ov.kept() as memo, mock.patch.object(ov, "_git", wraps=ov._git) as git:
            got = ov.facts(path, base, memo)
        return got, [next(a for a in call.args[1:] if not a.startswith("-")) for call in git.call_args_list]

    def test_facts_memo_answers_an_unchanged_lane_with_one_git_call_and_every_edit_is_read_again(self):  # T-12193
        path = self.branch("foreman/T-7", {"plugin/lib/n.py": "def first_one():\n    pass\n"})
        fresh, calls = self.read(path, self.base)
        self.assertEqual((fresh["defs"], calls), (["first_one"], ["status", "merge-base", "diff", "diff"]))
        self.assertEqual(self.read(path, self.base), (fresh, ["status"]))
        self.git("commit", "-q", "--allow-empty", "-m", "trunk moves")
        moved = self.git("rev-parse", "HEAD").strip()
        self.assertEqual(self.read(path, moved), (fresh, ["status", "merge-base"]), "the fork point did not move")
        self.write(path, "plugin/lib/new.py", "def unsaved():\n    pass\n")  # an untracked file, then an edit to it
        self.assertEqual(self.read(path, moved)[0]["defs"], ["first_one", "unsaved"])
        self.write(path, "plugin/lib/new.py", "def later_one():\n    pass\n")
        self.assertEqual(self.read(path, moved)[0]["defs"], ["first_one", "later_one"])
        self.write(path, "plugin/lib/n.py", "def other_one():\n    pass\n")  # a tracked one, uncommitted
        self.assertEqual(self.read(path, moved)[0]["defs"], ["later_one", "other_one"])
        self.git("add", "-A", cwd=path)
        self.git("commit", "-qm", "more", cwd=path)
        self.assertEqual(self.read(path, moved)[0]["defs"], ["later_one", "other_one"])
        self.assertEqual(self.read(path, moved)[1], ["status"])
        with mock.patch.object(ov, "MAX_LINES", 1):
            self.assertFalse(self.read(path, moved)[0]["scanned"], "another cap is another answer")

    def test_a_memo_that_is_damaged_or_of_a_failed_read_is_never_the_answer(self):  # T-12193
        path = self.branch("foreman/T-8", {"plugin/lib/n.py": "def first_one():\n    pass\n"})
        with mock.patch.object(ov, "TIMEOUT", 0.000001):
            self.assertFalse(self.read(path, self.base)[0]["scanned"])
        want = ov.facts(path, self.base)
        self.assertEqual(self.read(path, self.base)[0], want)
        kept = os.path.join(c.state_dir(), "cache", "lane-overlap.json")
        with open(kept, encoding="utf-8") as f:
            rows = json.load(f)
        for broken in ("{", "[]", json.dumps({path: 3}), json.dumps({path: dict(rows[path], facts={"files": []})})):
            with open(kept, "w", encoding="utf-8") as f:
                f.write(broken)
            self.assertEqual(self.read(path, self.base)[0], want, broken)

    def test_a_lane_read_never_uses_translated_shortstat_to_decide_its_budget(self):
        path = self.branch("foreman/locale", {"docs/a.md": "text\n" * 12})
        git = ov._git

        def translated(*args):
            if "--shortstat" in args:
                return " 1 Datei geändert, 12 Zeilen hinzugefügt\n"
            return git(*args)

        with mock.patch.object(ov, "_git", side_effect=translated), mock.patch.object(ov, "MAX_LINES", 10):
            self.assertFalse(ov.facts(path, self.base)["scanned"])

    def test_a_lane_with_nothing_new_is_scanned_and_empty(self):
        self.assertEqual(ov.facts(self.repo, "HEAD"), {"files": [], "defs": [], "rules": [], "scanned": True})

    def test_a_folder_git_cannot_read_is_unscanned_not_empty(self):
        self.assertEqual(ov.facts(os.path.join(self.tmp, "nowhere"), self.base),
                         {"files": [], "defs": [], "rules": [], "scanned": False})

    def test_a_diff_over_the_line_cap_is_unscanned(self):
        path = self.branch("foreman/T-5", {"plugin/lib/big.py": "x = 1\n" * 10})
        with mock.patch.object(ov, "MAX_LINES", 3):
            self.assertFalse(ov.facts(path, self.base)["scanned"])

    def test_a_lane_over_the_line_cap_still_holds_the_files_it_changed(self):  # review: the hold must not fail open on size
        path = self.branch("foreman/T-5b", {"plugin/lib/big.py": "x = 1\n" * 10})
        with mock.patch.object(ov, "MAX_LINES", 3):
            self.assertEqual(ov.holds(path, self.base), ["plugin/lib/big.py"])

    def test_a_git_call_past_the_timeout_is_unscanned(self):
        path = self.branch("foreman/T-6", {"plugin/lib/t.py": "def t():\n    pass\n"})
        with mock.patch.object(ov, "TIMEOUT", 0.000001):
            self.assertFalse(ov.facts(path, self.base)["scanned"])


ENVS = ('OPERATOR_SWITCHES = {"LOAD_GATE", "LOAD_WAIT",\n'
        '                     "FULL_GATE", "SENTINEL"}\n'
        'OPERATOR_SWITCHES.add("BUDGET_S")\n'
        'OTHER = {"X", "Y"}\nMAX_CAP = 5\n\n\ndef f():\n    return 1\n')
MASTER = "# Map\n\n- `fmalpha` (T-1): alpha\n- `fmbeta` (T-2): beta\n- Overlapping lanes (T-3285, `x`): text\n"
SHARD = "| Path | Purpose |\n|---|---|\n| `plugin/lib/a.py` | one |\n| `plugin/lib/b.py` | two |\n"


class RuleRepo(Repo):
    def setUp(self):
        super().setUp()
        self.write(self.repo, "plugin/tests/run.py", ENVS)
        self.write(self.repo, "MASTER.md", MASTER)
        self.write(self.repo, "docs/map/files-1.md", SHARD)
        self.git("add", "-A")
        self.git("commit", "-qm", "rules base")
        self.base = self.git("rev-parse", "HEAD").strip()


class RuleFacts(RuleRepo):
    """T-10639: facts()['rules'] names the rule bullets (MASTER.md, docs/map) and the module-level lists and caps a lane's
    diff edits: a hub file is no file overlap, but a bullet id or a list two lanes edit is."""

    def rules(self, name, files):
        return ov.facts(self.branch(name, files), self.base)["rules"]

    def test_an_edited_map_bullet_or_table_row_is_a_rule_key_whether_it_was_changed_or_added(self):
        got = self.rules("foreman/T-1", {
            "MASTER.md": MASTER.replace(": alpha", ": ALPHA") +"- `fmnew` (T-9): new\n",
            "docs/map/files-1.md": SHARD.replace("| one |", "| uno |")})
        self.assertEqual(got, ["rule:fmalpha", "rule:fmnew", "rule:plugin/lib/a.py"])

    def test_a_bullet_without_a_backtick_id_is_keyed_by_its_name_and_a_removed_bullet_counts(self):
        got = self.rules("foreman/T-2", {"MASTER.md": "# Map\n\n- `fmalpha` (T-1): alpha\n- `fmbeta` (T-2): beta\n"})
        self.assertEqual(got, ["rule:Overlapping lanes"])

    def test_an_entry_added_inside_a_module_level_list_and_a_list_method_call_key_that_list(self):
        edited = ENVS.replace('"SENTINEL"}', '"SENTINEL", "NEW_ONE"}')
        self.assertEqual(self.rules("foreman/T-3", {"plugin/tests/run.py": edited}),
                         ["list:plugin/tests/run.py::OPERATOR_SWITCHES"])
        edited = ENVS.replace('add("BUDGET_S")', 'add("BUDGET_S")\nOPERATOR_SWITCHES.add("MORE")')
        self.assertEqual(self.rules("foreman/T-3b", {"plugin/tests/run.py": edited}),
                         ["list:plugin/tests/run.py::OPERATOR_SWITCHES"])

    def test_a_cap_a_function_and_a_new_name_are_each_their_own_key_or_none(self):
        edited = ENVS.replace("MAX_CAP = 5", "MAX_CAP = 6").replace("return 1", "return 2")
        self.assertEqual(self.rules("foreman/T-4", {"plugin/tests/run.py": edited}), ["list:plugin/tests/run.py::MAX_CAP"])
        self.assertEqual(self.rules("foreman/T-4b", {"plugin/tests/run.py": ENVS + "NEWLY = {1}\n"}),
                         ["list:plugin/tests/run.py::NEWLY"])

    def test_two_lanes_adding_env_names_to_one_list_share_a_key_and_a_lane_on_another_list_does_not(self):
        one = self.rules("foreman/T-5", {"plugin/tests/run.py": ENVS.replace('"FULL_GATE"', '"FULL_GATE", "ONE"')})
        two = self.rules("foreman/T-6", {"plugin/tests/run.py": ENVS.replace('"SENTINEL"}', '"SENTINEL", "TWO"}')})
        other = self.rules("foreman/T-7", {"plugin/tests/run.py": ENVS.replace('"X"', '"XX"')})
        self.assertEqual(one, two)
        self.assertTrue(one)
        self.assertFalse(set(one) & set(other), other)

    def test_distinct_new_bullets_share_nothing_and_a_hub_file_is_still_no_file_overlap(self):
        one = ov.facts(self.branch("foreman/T-8", {"MASTER.md": MASTER + "- `fmone` (T-8): x\n"}), self.base)
        two = ov.facts(self.branch("foreman/T-9", {"MASTER.md": MASTER + "- `fmtwo` (T-9): y\n"}), self.base)
        self.assertEqual(ov.overlap({"T-8": one, "T-9": two}), [])

    def test_uncommitted_edits_count_and_a_file_that_does_not_parse_or_is_too_big_names_no_list(self):
        path = self.branch("foreman/T-10", {"plugin/lib/a.py": "def old():\n    return 1\n"})
        self.write(path, "plugin/tests/run.py", ENVS.replace('"X"', '"XX"'))
        self.assertEqual(ov.facts(path, self.base)["rules"], ["list:plugin/tests/run.py::OTHER"])
        self.write(path, "plugin/tests/run.py", ENVS.replace('"X"', '"XX"') + "def broken(:\n")
        self.assertEqual(ov.facts(path, self.base)["rules"], [], "a syntax error: no list can be named")
        self.write(path, "plugin/tests/run.py", ENVS.replace('"X"', '"XX"'))
        with mock.patch.object(ov, "MAX_RULE_FILE", 10):
            self.assertEqual(ov.facts(path, self.base)["rules"], [])

    def test_the_rule_keys_of_one_lane_are_capped(self):
        many = MASTER + "".join(f"- `fm{i}` (T-1): x\n" for i in range(20))
        with mock.patch.object(ov, "MAX_RULES", 5):
            self.assertEqual(len(self.rules("foreman/T-11", {"MASTER.md": many})), 5)


class BriefRules(RuleRepo):
    """T-10639: a lane's brief lists the other open lanes whose diff edits a rule or list its scope or text names, stamped
    with the base sha the diffs were read at."""

    def brief(self, scope, steps=("do the work",), title="Task"):
        import types
        return types.SimpleNamespace(id="T-1", title=title, meta={"scope": scope},
                                     steps=lambda: [types.SimpleNamespace(text=t) for t in steps])

    def other(self, tid, files, status="active"):
        import types
        path = self.branch(f"foreman/{tid}", files)
        return types.SimpleNamespace(id=tid, title=f"Other {tid}", status=status, meta={"lane": path})

    def warn(self, mine, *others):
        return ov.brief_lines(mine, self.base, [mine, *others])

    def test_a_lane_on_a_list_in_the_scope_is_named_with_the_base_sha(self):
        o = self.other("T-2", {"plugin/tests/run.py": ENVS.replace('"SENTINEL"}', '"SENTINEL", "TWO"}')})
        out = self.warn(self.brief(["plugin/tests/run.py"]), o)
        self.assertEqual(len(out), 1, out)
        self.assertIn("T-2", out[0])
        self.assertIn("OPERATOR_SWITCHES", out[0])
        self.assertIn(self.base[:9], out[0], "stamped with the base sha")

    def test_a_rule_bullet_the_task_text_names_is_listed_and_one_it_does_not_name_is_not(self):
        o = self.other("T-3", {"MASTER.md": MASTER.replace(": alpha", ": ALPHA")})
        self.assertEqual(len(self.warn(self.brief([], steps=["document `fmalpha` better"]), o)), 1)
        self.assertEqual(self.warn(self.brief([], steps=["document fmgamma"]), o), [])
        self.assertEqual(self.warn(self.brief(["plugin/lib/*.py"]), o), [], "a scope that names neither the list nor the bullet")

    def test_a_closed_dropped_or_own_lane_and_a_lane_with_no_rule_edit_are_not_listed(self):
        mine = self.brief(["plugin/tests/run.py"])
        quiet = self.other("T-4", {"plugin/lib/a.py": "def old():\n    return 9\n"})
        dropped = self.other("T-5", {"plugin/tests/run.py": ENVS.replace('"X"', '"XX"')}, status="dropped")
        self.assertEqual(self.warn(mine, quiet, dropped), [])
        self.assertEqual(self.warn(mine), [], "no other lanes")


class Scan(Repo):
    def row(self, tid, status, branch, path, missing=False):
        return {"tasks": [{"id": tid, "status": status, "title": ""}], "branch": branch, "path": path, "missing": missing}

    def test_two_open_lanes_that_share_a_def_pair_and_nothing_is_unscanned(self):
        p1 = self.branch("foreman/T-1", {"plugin/lib/one.py": "def shared_helper():\n    return 1\n"})
        p2 = self.branch("foreman/T-2", {"plugin/lib/two.py": "def shared_helper():\n    return 2\n"})
        got = ov.scan(self.repo, [self.row("T-1", "doing", "foreman/T-1", p1), self.row("T-2", "doing", "foreman/T-2", p2)])
        self.assertEqual([(r["a"], r["b"]) for r in got["overlaps"]], [("T-1", "T-2")])
        self.assertEqual(got["unscanned"], [])
        rows = [self.row("T-1", "doing", "foreman/T-1", p1), self.row("T-2", "doing", "foreman/T-2", p2)]
        with mock.patch.object(ov, "_git", wraps=ov._git) as git:  # T-12193: the next lane list reads what this one kept
            self.assertEqual(ov.scan(self.repo, rows), got)
        self.assertEqual(sum("diff" in call.args for call in git.call_args_list), 0)

    def test_a_closed_lane_and_a_missing_lane_are_not_scanned(self):
        p1 = self.branch("foreman/T-1", {"plugin/lib/one.py": "def shared_helper():\n    return 1\n"})
        p2 = self.branch("foreman/T-2", {"plugin/lib/two.py": "def shared_helper():\n    return 2\n"})
        rows = [self.row("T-1", "doing", "foreman/T-1", p1), self.row("T-2", "done", "foreman/T-2", p2),
                self.row("T-3", "doing", "foreman/T-2", p2, missing=True)]
        self.assertEqual(ov.scan(self.repo, rows), {"overlaps": [], "unscanned": []})

    def test_an_open_lane_whose_folder_git_cannot_read_is_unscanned_and_paired_with_nothing(self):
        p1 = self.branch("foreman/T-1", {"plugin/lib/one.py": "def only_here():\n    return 1\n"})
        gone = os.path.join(self.tmp, "nowhere")
        got = ov.scan(self.repo, [self.row("T-1", "doing", "foreman/T-1", p1),
                                  self.row("T-2", "doing", "foreman/T-2", gone)])
        self.assertEqual(got, {"overlaps": [], "unscanned": ["T-2"]})

    def test_a_repo_git_cannot_read_leaves_every_open_lane_unscanned(self):
        p1 = self.branch("foreman/T-1", {"plugin/lib/one.py": "def only_here():\n    return 1\n"})
        got = ov.scan(os.path.join(self.tmp, "nowhere"), [self.row("T-1", "doing", "foreman/T-1", p1)])
        self.assertEqual(got, {"overlaps": [], "unscanned": ["T-1"]})


class LaneList(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def lane(self, title, files, commit=True):
        args = ["task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--json"]
        tid = json.JSONDecoder().raw_decode(self.fm(*args).stdout)[0]["id"]
        data = json.loads(self.fm("lane", "new", tid, "--json").stdout)
        for rel, text in files.items():
            path = os.path.join(data["path"], rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)
        if commit:
            subprocess.run(G + ["add", "-A"], cwd=data["path"], check=True, capture_output=True)
            subprocess.run(G + ["commit", "-qm", title], cwd=data["path"], check=True, capture_output=True)
        return tid

    def test_fm_lane_list_prints_an_overlap_line_for_a_pair_sharing_a_def_and_none_for_an_unrelated_lane(self):
        t1 = self.lane("First", {"plugin/lib/one.py": "def shared_helper():\n    return 1\n"})
        t2 = self.lane("Second", {"plugin/lib/two.py": "def shared_helper():\n    return 2\n"})
        t3 = self.lane("Third", {"docs/three.md": "text\n"})
        out = self.fm("lane", "list").stdout
        lines = [x for x in out.splitlines() if x.startswith("OVERLAP ")]
        self.assertEqual(len(lines), 1, out)
        self.assertIn(t1, lines[0])
        self.assertIn(t2, lines[0])
        self.assertIn("shared_helper", lines[0])
        self.assertNotIn(t3, "\n".join(lines))
        js = json.loads(self.fm("lane", "list", "--json").stdout)
        self.assertEqual([(r["a"], r["b"]) for r in js["overlaps"]], [(t1, t2)])
        self.assertEqual(js["unscanned"], [])

    def test_fm_lane_list_prints_no_overlap_line_when_no_two_lanes_share_anything(self):
        self.lane("Alone", {"plugin/lib/alone.py": "def only_here():\n    return 1\n"})
        self.lane("Apart", {"plugin/lib/apart.py": "def elsewhere():\n    return 2\n"})
        self.assertNotIn("OVERLAP", self.fm("lane", "list").stdout)
        self.assertEqual(json.loads(self.fm("lane", "list", "--json").stdout)["overlaps"], [])

    def test_uncommitted_lanes_overlap_too(self):
        t1 = self.lane("Wip A", {"plugin/lib/wa.py": "def wip_shared():\n    return 1\n"}, commit=False)
        t2 = self.lane("Wip B", {"plugin/lib/wb.py": "def wip_shared():\n    return 2\n"}, commit=False)
        lines = [x for x in self.fm("lane", "list").stdout.splitlines() if x.startswith("OVERLAP ")]
        self.assertEqual(len(lines), 1, lines)
        self.assertIn(t1, lines[0])
        self.assertIn(t2, lines[0])
        self.assertIn("wip_shared", lines[0])

    def test_lanes_that_only_share_hub_files_do_not_overlap(self):
        self.lane("Hub A", {"CHANGELOG.md": "a\n", "MASTER.md": "a\n"})
        self.lane("Hub B", {"CHANGELOG.md": "b\n", "MASTER.md": "b\n"})
        self.assertNotIn("OVERLAP", self.fm("lane", "list").stdout)


class EmptyScopeHold(Repo):  # T-5703: a working lane with no scope still holds the files its branch already changed
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("lane", "max", "3")

    def task(self, title, typ="FEATURE", scope=None):
        args = ["task", "new", title, "--type", typ, "--tier", "S", "--ac", "ok :: true", "--step", "s", "--json"]
        tid = json.JSONDecoder().raw_decode(self.fm(*args).stdout)[0]["id"]
        if scope:
            self.fm("task", "set", tid, f"scope={scope}")
        return tid

    def test_a_working_lane_with_an_empty_scope_holds_a_ready_brief_that_touches_a_file_its_branch_changed(self):
        lane_task = self.task("Lane work")  # no scope: the lane's branch is the only record of what it touches
        data = json.loads(self.fm("lane", "new", lane_task, "--json").stdout)
        self.write(data["path"], "plugin/lib/a.py", "def old():\n    return 3\n\ndef gone():\n    return 2\n")
        self.git("add", "-A", cwd=data["path"])
        self.git("commit", "-qm", "lane work", cwd=data["path"])
        p = c.find_project(self.repo)
        b = c.find_brief(p, lane_task)
        b.meta["builder"] = c.now()  # a builder out on it: working, with its lane folder
        c.save_brief(p, b)
        planned = self.task("Planned touches a", typ="FIX", scope="plugin/lib/a.py")  # FIX: not batched into the lane's task
        out = json.loads(self.fm("lane", "brief", "--ready", "--json").stdout)
        self.assertNotIn(planned, {x["id"] for x in out["briefed"]}, out)
        self.assertEqual({x["id"]: x["reason"] for x in out["skipped"]}[planned], f"scope overlaps {lane_task}")

    def working(self, tid, lane):  # a builder out on tid, its folder at lane: working, as brief --ready reads it
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["builder"] = c.now()
        b.meta["lane"] = lane
        c.save_brief(p, b)

    def test_a_working_lane_with_no_commits_holds_nothing_as_before(self):  # T-5703 edge: nothing to hold yet
        lane_task = self.task("Fresh lane")
        lane = json.loads(self.fm("lane", "new", lane_task, "--json").stdout)["path"]
        self.working(lane_task, lane)
        planned = self.task("Planned touches a", typ="FIX", scope="plugin/lib/a.py")
        out = json.loads(self.fm("lane", "brief", "--ready", "--json").stdout)
        self.assertIn(planned, {x["id"] for x in out["briefed"]}, out)

    def test_a_working_lane_git_cannot_read_holds_nothing_as_before(self):  # T-5703 edge: unscanned, so never paired
        lane_task = self.task("Gone lane")
        self.working(lane_task, os.path.join(self.tmp, "nowhere"))
        planned = self.task("Planned touches a", typ="FIX", scope="plugin/lib/a.py")
        out = json.loads(self.fm("lane", "brief", "--ready", "--json").stdout)
        self.assertIn(planned, {x["id"] for x in out["briefed"]}, out)

    def lane_with_a_change(self, title, scope=None):  # a lane whose branch edits plugin/lib/a.py; returns its task id
        tid = self.task(title, scope=scope)
        data = json.loads(self.fm("lane", "new", tid, "--json").stdout)
        self.write(data["path"], "plugin/lib/a.py", "def old():\n    return 3\n\ndef gone():\n    return 2\n")
        self.git("add", "-A", cwd=data["path"])
        self.git("commit", "-qm", title, cwd=data["path"])
        return tid

    def test_a_lane_that_waits_on_its_merge_with_an_empty_scope_still_holds_the_files_it_changed(self):  # T-5703
        lane_task = self.lane_with_a_change("Waiting lane")
        p = c.find_project(self.repo)
        b = c.find_brief(p, lane_task)
        b.meta["builder"] = c.now()  # launched, then returned: open, waiting on the merge
        b.meta["builder_returned"] = c.now()
        c.save_brief(p, b)
        planned = self.task("Planned touches a", typ="FIX", scope="plugin/lib/a.py")
        out = json.loads(self.fm("lane", "brief", "--ready", "--json").stdout)
        self.assertNotIn(planned, {x["id"] for x in out["briefed"]}, out)
        self.assertEqual({x["id"]: x["reason"] for x in out["skipped"]}[planned], f"scope overlaps {lane_task}")

    def test_a_lane_with_a_glob_only_scope_holds_nothing_as_before(self):  # T-5703: a named scope, even a glob, is not empty
        lane_task = self.lane_with_a_change("Glob lane", scope="plugin/lib/*.py")
        p = c.find_project(self.repo)
        b = c.find_brief(p, lane_task)
        b.meta["builder"] = c.now()
        c.save_brief(p, b)
        planned = self.task("Planned touches a", typ="FIX", scope="plugin/lib/a.py")
        out = json.loads(self.fm("lane", "brief", "--ready", "--json").stdout)
        self.assertIn(planned, {x["id"] for x in out["briefed"]}, out)

    def test_a_lane_that_renamed_a_file_still_holds_the_old_name(self):  # T-5703: rename detection must not hide a.py
        self.write(self.repo, "plugin/lib/a.py", "def old():\n    return 3\n")
        self.git("add", "-A", cwd=self.repo)
        self.git("commit", "-qm", "base a", cwd=self.repo)
        lane_task = self.task("Rename lane")
        data = json.loads(self.fm("lane", "new", lane_task, "--json").stdout)
        self.git("mv", "plugin/lib/a.py", "plugin/lib/b.py", cwd=data["path"])
        self.git("commit", "-qm", "rename", cwd=data["path"])
        p = c.find_project(self.repo)
        b = c.find_brief(p, lane_task)
        b.meta["builder"] = c.now()
        c.save_brief(p, b)
        planned = self.task("Planned touches a", typ="FIX", scope="plugin/lib/a.py")
        out = json.loads(self.fm("lane", "brief", "--ready", "--json").stdout)
        self.assertNotIn(planned, {x["id"] for x in out["briefed"]}, out)
        self.assertEqual({x["id"]: x["reason"] for x in out["skipped"]}[planned], f"scope overlaps {lane_task}")

    def test_an_inherited_git_dir_does_not_hide_what_a_lane_changed(self):  # T-5703: git reads the lane, not the caller's env
        lane_task = self.lane_with_a_change("Env lane")
        p = c.find_project(self.repo)
        b = c.find_brief(p, lane_task)
        b.meta["builder"] = c.now()
        c.save_brief(p, b)
        planned = self.task("Planned touches a", typ="FIX", scope="plugin/lib/a.py")
        with mock.patch.dict(os.environ, {"GIT_DIR": os.path.join(self.tmp, "nowhere"), "GIT_INDEX_FILE": "/nonexistent"}):
            out = json.loads(self.fm("lane", "brief", "--ready", "--json").stdout)
        self.assertNotIn(planned, {x["id"] for x in out["briefed"]}, out)

    def test_a_lane_that_only_changed_hub_files_holds_nothing(self):  # T-5703: hub files are every lane's, as in overlap
        self.write(self.repo, "CHANGELOG.md", "base\n")  # on the base, so the planned brief's file exists there
        self.git("add", "-A", cwd=self.repo)
        self.git("commit", "-qm", "changelog", cwd=self.repo)
        lane_task = self.task("Hub lane")
        data = json.loads(self.fm("lane", "new", lane_task, "--json").stdout)
        self.write(data["path"], "CHANGELOG.md", "a\n")
        self.git("add", "-A", cwd=data["path"])
        self.git("commit", "-qm", "hub", cwd=data["path"])
        p = c.find_project(self.repo)
        b = c.find_brief(p, lane_task)
        b.meta["builder"] = c.now()
        c.save_brief(p, b)
        planned = self.task("Planned touches the changelog", typ="FIX", scope="CHANGELOG.md")
        out = json.loads(self.fm("lane", "brief", "--ready", "--json").stdout)
        self.assertIn(planned, {x["id"] for x in out["briefed"]}, out)


class GitQuotedDiffNames(unittest.TestCase):  # T-13947: a git-quoted name is read back, so two lanes' edits to it overlap
    def test_a_quoted_diff_header_names_its_file_and_two_lanes_meet_on_it(self):
        self.assertEqual(ov._diff_name("diff --git a/x y.py b/x y.py"), "x y.py")
        self.assertEqual(ov._diff_name('diff --git "a/n\\tm.py" "b/n\\tm.py"'), "n\tm.py")
        self.assertEqual(ov._diff_name('diff --git "a/q\\"r.py" "b/q\\"r.py"'), 'q"r.py')
        self.assertEqual(ov._diff_name('diff --git "a/o\\303\\251.py" "b/o\\303\\251.py"'), "o\u00e9.py")
        quoted = 'diff --git "a/n\\tm.py" "b/n\\tm.py"\n+++ b/n\\tm.py\n+def load_x(a):\n'
        self.assertIn("n\tm.py", ov._added(quoted))
