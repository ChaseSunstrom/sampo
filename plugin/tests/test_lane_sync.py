"""T-4349: sampo lane sync ID [--onto ID2]: a finished lane that conflicts with trunk (or with an accepted lane that must land
first) gets trunk (or that lane's tip) merged into its own worktree. Mechanical docs hunks (whole lines both sides added)
keep both sides; anything else stops with nothing changed and its hunks named. The land syncs such a lane before it parks it."""
import os
import re
import shlex
import subprocess
import time

from test_lane_land import OLD, LandCase  # first: it puts sampo on the path

from sampo import core as c


class SyncCase(LandCase):
    def setUp(self):
        super().setUp()
        self.trunk("docs/map/x.md", "- a\n- b\n")

    def trunk(self, name, text):
        """A commit on trunk (the main checkout), written after the lanes it will clash with were made."""
        path = os.path.join(self.repo, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        self.git("add", name)
        self.git("commit", "-qm", f"trunk {name}")

    def sync(self, *a, check=True):
        return self.fm("lane", "sync", *a, check=check, timeout=120)

    def lane_dir(self, tid):
        return self.brief(tid).meta["lane"]

    def read(self, tid, name):
        with open(os.path.join(self.lane_dir(tid), name)) as f:
            return f.read()

    def merging(self, tid):
        """True while the lane's worktree holds a merge in progress."""
        return subprocess.run(["git", "-C", self.lane_dir(tid), "rev-parse", "-q", "--verify", "MERGE_HEAD"],
                              capture_output=True).returncode == 0


class Clean(SyncCase):
    def test_clean_merge_brings_trunk_into_the_lane(self):
        tid = self.lane(1, "lane.txt", "lane\n")
        self.trunk("trunk.txt", "trunk\n")
        r = self.sync(tid)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("WARNING: the merge took back", r.stdout)
        self.assertEqual(self.read(tid, "trunk.txt"), "trunk\n")
        self.assertFalse(self.merging(tid))

    def test_a_silent_revert_names_the_lost_lane_edit_in_the_result_and_warning(self):
        from unittest import mock
        from sampo import lanes

        tid = self.lane(1, "lane.txt", "only here\n")
        lane = self.lane_dir(tid)
        self.trunk("main.txt", "only on trunk\n")
        before = self.git("rev-parse", "HEAD", cwd=lane).strip()
        lane_git = lanes._lane_git

        def wrong_side(path, *args):
            result = lane_git(path, *args)
            if "merge" in args and "--no-commit" in args and result.returncode == 0:
                # Model a clean Git merge whose index silently lost a lane-only file.
                self.git("rm", "-q", "--", "lane.txt", cwd=lane)
            return result

        with mock.patch.object(lanes, "_lane_git", side_effect=wrong_side):
            result = lanes.sync_lane(c.find_project(self.repo), self.brief(tid), self.repo)
        self.assertEqual(result["state"], "merged")
        self.assertEqual(result["reverted"], ["lane.txt"])
        self.assertIn("WARNING: the merge took back the lane's own change to 1 file", result["text"])
        self.assertIn("no conflict was shown): lane.txt", result["text"])
        self.assertEqual(self.git("rev-parse", "HEAD^1", cwd=lane).strip(), before)
        self.assertFalse(os.path.exists(os.path.join(lane, "lane.txt")))
        self.assertFalse(self.merging(tid))

    def test_docs_union_keeps_both_sides_lines_and_names_the_file(self):
        tid = self.lane(1, "docs/map/x.md", "- a\n- lane\n- b\n")
        self.trunk("docs/map/x.md", "- a\n- main\n- b\n")
        r = self.sync(tid)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = self.read(tid, "docs/map/x.md")
        self.assertIn("- lane\n", text)
        self.assertIn("- main\n", text)
        self.assertNotIn("<<<<<<<", text)
        self.assertIn("docs/map/x.md", r.stdout)
        self.assertIn("docs/map/x.md", self.git("log", "-1", "--format=%B", cwd=self.lane_dir(tid)))

    def test_docs_union_in_changelog_keeps_both_lines(self):
        tid = self.lane(1, "CHANGELOG.md", self.changelog_text("- lane one\n"))
        self.trunk("CHANGELOG.md", self.changelog_text("- main one\n"))
        r = self.sync(tid)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = self.read(tid, "CHANGELOG.md")
        self.assertIn("- lane one\n", text)
        self.assertIn("- main one\n", text)

    def changelog_text(self, added):
        return f"# Changelog\n\n## Unreleased\n### Highlights\n\n- big\n{added}\n### Everything else\n\n- older (T-9999).\n"


class Stops(SyncCase):
    def test_stops_on_a_code_conflict_with_nothing_changed(self):
        tid = self.lane(1, "code.py", "x = 1\n")
        self.trunk("code.py", "x = 2\n")
        r = self.sync(tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("code.py", r.stdout + r.stderr)
        self.assertFalse(self.merging(tid))
        self.assertEqual(self.read(tid, "code.py"), "x = 1\n")

    def test_stops_on_two_edits_of_one_docs_line(self):
        tid = self.lane(1, "docs/map/x.md", "- a\n- lane\n")
        self.trunk("docs/map/x.md", "- a\n- main\n")
        r = self.sync(tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("docs/map/x.md", r.stdout + r.stderr)
        self.assertFalse(self.merging(tid))
        self.assertNotIn("<<<<<<<", self.read(tid, "docs/map/x.md"))

    def test_stops_on_a_docs_line_over_its_cap(self):
        long = "- " + "x" * 2100 + "\n"
        tid = self.lane(1, "docs/map/x.md", "- a\n" + long + "- b\n")
        self.trunk("docs/map/x.md", "- a\n- main\n- b\n")
        r = self.sync(tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.merging(tid))
        self.assertNotIn("<<<<<<<", self.read(tid, "docs/map/x.md"))

    def test_a_docs_line_of_equals_signs_is_content_not_a_separator(self):  # T-4349 review: '=======' read as a separator
        tid = self.lane(1, "docs/map/x.md", "- a\n=======\n- lane\n- b\n")
        self.trunk("docs/map/x.md", "- a\n- main\n- b\n")
        r = self.sync(tid, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.read(tid, "docs/map/x.md"), "- a\n=======\n- lane\n- main\n- b\n")
        self.assertFalse(self.merging(tid))

    def test_a_code_stop_names_a_launch_line_for_its_hunks(self):  # T-4349 review: a builder told exactly those hunks
        tid = self.lane(1, "code.py", "x = 1\n")
        self.trunk("code.py", "x = 2\n")
        r = self.sync(tid, check=False)
        self.assertIn("sampo task new", r.stdout + r.stderr)
        self.assertIn("code.py", r.stdout + r.stderr)
        self.assertRegex(r.stderr.strip().splitlines()[-1], r"^Next: cd \S+/lane1 && git merge [0-9a-f]{9}$")  # T-12265


class Review(SyncCase):
    """T-4349 review of c73ec7e1e: the stale-evidence mark, a conflict with no text hunks, and the quoting of what git names."""

    def test_stops_on_a_docs_conflict_git_cannot_show_as_text(self):  # a binary merge has no hunks: no side is picked
        tid = self.lane(1, "docs/map/x.md", "- a\n\0lane\n")
        self.trunk("docs/map/x.md", "- a\n\0main\n")
        r = self.sync(tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(self.merging(tid))
        self.assertEqual(self.read(tid, "docs/map/x.md"), "- a\n\0lane\n")

    def test_a_conflicted_path_is_printed_quoted(self):  # a newline in a name must not forge a line of the output
        tid = self.lane(1, "bad\nname.py", "x = 1\n")
        self.trunk("bad\nname.py", "x = 2\n")
        r = self.sync(tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("bad\\nname.py", r.stdout + r.stderr)
        self.assertNotIn("bad\nname.py", r.stdout + r.stderr)

    def test_the_launch_line_quotes_the_file_names(self):
        tid = self.lane(1, "a b$x.py", "x = 1\n")
        self.trunk("a b$x.py", "x = 2\n")
        r = self.sync(tid, check=False)
        self.assertIn(shlex.quote(f"resolve the sync conflict in {tid}: a b$x.py"), r.stdout + r.stderr)

    def test_a_merged_sync_marks_the_check_stale_and_names_the_command(self):  # no background here: the command is printed
        tid = self.lane(1, "lane.txt", "lane\n")
        self.trunk("trunk.txt", "trunk\n")
        r = self.sync(tid)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"sampo check --affected --hold --evidence {tid}", r.stdout)
        self.assertIn("stale", r.stdout)
        m = self.brief(tid).meta
        self.assertNotEqual(m.get("check_state"), "green")
        self.assertEqual(m.get("check_tip") or None, None)


class Refuses(SyncCase):
    def test_refuses_a_lane_whose_worktree_is_detached(self):  # T-4349 review: the sync would commit to a detached HEAD
        tid = self.lane(1, "a.txt", "a\n")
        self.git("checkout", "-q", "--detach", cwd=self.lane_dir(tid))
        self.trunk("trunk.txt", "trunk\n")
        r = self.sync(tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not on", r.stdout + r.stderr)
        self.assertNotIn("trunk.txt", os.listdir(self.lane_dir(tid)))

    def test_refuses_an_onto_lane_that_is_not_accepted(self):
        tid = self.lane(1, "a.txt", "a\n")
        other = self.lane(2, "b.txt", "b\n", reviewed=False)
        r = self.sync(tid, "--onto", other, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("accept", r.stdout + r.stderr)

    def test_onto_an_accepted_lane_merges_its_tip(self):
        tid = self.lane(1, "a.txt", "a\n")
        other = self.lane(2, "b.txt", "b\n")
        r = self.sync(tid, "--onto", other)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.read(tid, "b.txt"), "b\n")

    def test_refuses_a_lane_whose_builder_is_still_running(self):
        tid = self.lane(1, "a.txt", "a\n")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["builder"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())  # launched, not yet returned
        c.save_brief(p, b)
        self.trunk("trunk.txt", "trunk\n")
        r = self.sync(tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("builder", r.stdout + r.stderr)
        self.assertEqual(r.stderr.strip().splitlines()[-1], f"Next: sampo lane list {tid}")  # T-12265
        self.assertNotIn("trunk.txt", os.listdir(self.lane_dir(tid)))

    def test_refuses_inside_a_lane(self):
        tid = self.lane(1, "a.txt", "a\n")
        self.trunk("trunk.txt", "trunk\n")
        r = self.fm("lane", "sync", tid, check=False, cwd=self.lane_dir(tid))
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("trunk.txt", os.listdir(self.lane_dir(tid)))


class DryRun(SyncCase):
    def test_dry_run_changes_nothing(self):
        tid = self.lane(1, "docs/map/x.md", "- a\n- lane\n- b\n")
        self.trunk("docs/map/x.md", "- a\n- main\n- b\n")
        head = self.git("rev-parse", "HEAD", cwd=self.lane_dir(tid))
        before = self.read(tid, "docs/map/x.md")
        r = self.sync(tid, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.lane_dir(tid)), head)
        self.assertFalse(self.merging(tid))
        self.assertEqual(self.read(tid, "docs/map/x.md"), before)


class Land(SyncCase):
    def test_land_syncs_a_docs_only_conflict_and_trains_it(self):
        tid = self.lane(1, "CHANGELOG.md", self.changelog_text("- lane one\n"), when=OLD)
        self.trunk("CHANGELOG.md", self.changelog_text("- main one\n"))
        self.returned(tid)
        self.audited(tid)
        # T-15019: the audit is a minute old when the land's sync makes the new tip. In the same second the audit never
        # "predated" that tip; in the next one it did, and the lane was left for a hand close: red in 2 of 5 file runs
        # until 4d4d2b9504 left the land's own docs-only sync out of the comparison (lanes.own_last_commit).
        b = self.brief(tid)
        with open(b.path, encoding="utf-8") as f:
            text = f.read()
        old = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 60))
        aged, n = re.subn(r"(?m)^(- \(audit self\).*\()[^()]*(\))$", rf"\g<1>{old}\2", text)
        self.assertEqual(n, 1, text)
        with open(b.path, "w", encoding="utf-8") as f:
            f.write(aged)
        r = self.land()
        text = self.log()
        self.assertIn("- lane one\n", text)
        self.assertIn("- main one\n", text)
        self.assertEqual(self.brief(tid).status, "done", r.stdout + r.stderr)

    def test_land_parks_a_lane_whose_sync_stops_with_its_hunks(self):
        tid = self.lane(1, "code.py", "x = 1\n", when=OLD)
        self.trunk("code.py", "x = 2\n")
        self.returned(tid)
        self.audited(tid)
        r = self.land(check=False)
        self.assertIn("code.py", r.stdout + r.stderr)
        self.assertNotEqual(self.brief(tid).status, "done")

    def test_land_holds_a_lane_whose_sync_brought_trunk_code(self):  # T-4349 review: a review does not carry over trunk code
        tid = self.lane(1, "CHANGELOG.md", self.changelog_text("- lane one\n"), when=OLD)
        self.trunk("CHANGELOG.md", self.changelog_text("- main one\n"))
        self.trunk("trunk.txt", "trunk\n")
        self.returned(tid)
        self.audited(tid)
        self.land(check=False)
        self.assertNotEqual(self.brief(tid).status, "done")

    def test_the_carried_review_keeps_a_stamp_the_pilot_wrote_during_the_sync(self):  # T-8781: no save of the land's old copy
        from unittest import mock
        from sampo import cli, lanes
        tid = self.lane(1, "CHANGELOG.md", self.changelog_text("- lane one\n"), when=OLD)
        self.trunk("CHANGELOG.md", self.changelog_text("- main one\n"))
        self.returned(tid)
        self.audited(tid)
        p, real = c.find_project(self.repo), lanes.sync_lane
        b = c.find_brief(p, tid)

        def sync(p, b, main):
            out = real(p, b, main)
            cli.mutate(p, tid, lambda x: x.meta.__setitem__("changes_asked", "lane-pilot"), "test_stamp", {})
            return out

        with mock.patch.object(lanes, "sync_lane", sync):
            hold = lanes.land_sync(p, b, self.repo)
        now = c.find_brief(p, tid)
        self.assertEqual(now.meta["reviewed_tip"], self.git("rev-parse", "HEAD", cwd=self.lane_dir(tid)).strip())
        self.assertEqual(now.meta["changes_asked"], "lane-pilot")
        self.assertTrue(hold, "a lane whose changes were asked meanwhile does not train")

    def test_a_failed_diff_does_not_transfer_a_review_on_sync(self):
        from unittest import mock
        from sampo import lanes
        tid = self.lane(1, "lane.txt", "new\n", when=OLD)
        p = c.find_project(self.repo)
        b = self.brief(tid)
        b.meta["reviewed_tip"] = "a" * 40
        old = b.meta["reviewed_tip"]
        after = "b" * 40
        def git(_lane, *args):
            if args[0] == "diff":
                return subprocess.CompletedProcess(args, 1, "", "diff failed")
            return subprocess.CompletedProcess(args, 0, next(tips), "")
        tips = iter((old, after))
        with mock.patch.object(lanes, "_git", git), mock.patch.object(lanes, "sync_lane"), \
                mock.patch.object(lanes, "_review_hold", side_effect=lambda x, rev: "" if x.meta["reviewed_tip"] == rev else "held"):
            self.assertTrue(lanes.land_sync(p, b, self.repo))
        self.assertEqual(b.meta["reviewed_tip"], old)

    def test_land_holds_a_lane_whose_sync_renamed_trunk_code_into_docs(self):  # T-8778: a rename lists only its new path
        self.trunk("plugin/code.py", "x = 1\n")
        tid = self.lane(1, "CHANGELOG.md", self.changelog_text("- lane one\n"), when=OLD)
        self.git("mv", "plugin/code.py", "docs/map/code.md")
        self.trunk("CHANGELOG.md", self.changelog_text("- main one\n"))  # a conflict, so the land syncs the lane (land_sync)
        self.returned(tid)
        self.audited(tid)
        self.land(check=False)
        self.assertNotEqual(self.brief(tid).status, "done")

    def test_dry_run_on_land_is_refused_and_runs_nothing(self):  # T-4349 review: --dry-run is sync's; land would merge
        tid = self.lane(1, "lane.txt", "lane\n", when=OLD)
        self.returned(tid)
        self.audited(tid)
        main = self.git("rev-parse", "HEAD", cwd=self.repo)
        r = self.fm("lane", "land", "--dry-run", check=False, timeout=120)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("has no --dry-run", r.stdout + r.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.repo), main)
        self.assertNotEqual(self.brief(tid).status, "done")

    def test_onto_on_another_verb_is_refused(self):  # T-4349 review: --onto names an accepted tip for sync only
        tid = self.lane(1, "lane.txt", "lane\n")
        r = self.fm("lane", "rm", tid, "--onto", tid, check=False, timeout=120)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("has no --onto", r.stdout + r.stderr)
        self.assertTrue(os.path.isdir(self.lane_dir(tid)))

    def changelog_text(self, added):
        return f"# Changelog\n\n## Unreleased\n### Highlights\n\n- big\n{added}\n### Everything else\n\n- older (T-9999).\n"


class SyncAll(SyncCase):  # T-13905 review: `lane sync --all` leaves a lane someone is using, and starts few checks per run
    def run_all(self, busy=()):
        from unittest import mock
        from sampo import lanes
        p = c.find_project(self.repo)
        main = c.main_worktree(p.root) or p.root
        with mock.patch.object(lanes, "_cwds", return_value=None if busy is None else list(busy)):
            return {r["id"]: r for r in lanes._sync_idle(p, main)}

    def tip(self, lane):
        return subprocess.run(["git", "-C", lane, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def test_a_lane_the_lead_claimed_keeps_its_tip_and_the_others_still_sync(self):
        claimed = self.lane(1, "a.txt", "a\n")
        free = self.lane(2, "b.txt", "b\n")
        p = c.find_project(self.repo)
        b = self.brief(claimed)
        b.meta["lead_claim"] = "lead"
        c.save_brief(p, b)
        self.trunk("trunk.txt", "trunk\n")
        held_tip = self.tip(self.lane_dir(claimed))
        rows = self.run_all()
        self.assertEqual(rows[claimed]["state"], "skipped")
        self.assertEqual(self.tip(self.lane_dir(claimed)), held_tip, "a lead's claim: the lane's tip does not move")
        self.assertNotEqual(rows[free]["state"], "skipped")
        self.assertTrue(os.path.isfile(os.path.join(self.lane_dir(free), "trunk.txt")), "the free lane takes trunk")

    def test_an_occupied_lane_keeps_its_tip_and_no_read_of_the_folders_skips_every_lane(self):
        occupied = self.lane(1, "a.txt", "a\n")
        other = self.lane(2, "b.txt", "b\n")
        self.trunk("trunk.txt", "trunk\n")
        held_tip = self.tip(self.lane_dir(occupied))
        rows = self.run_all(busy=[os.path.realpath(self.lane_dir(occupied))])
        self.assertEqual(rows[occupied]["state"], "skipped")
        self.assertEqual(self.tip(self.lane_dir(occupied)), held_tip, "a process stands in it: its tip does not move")
        self.assertTrue(os.path.isfile(os.path.join(self.lane_dir(other), "trunk.txt")))
        rows = self.run_all(busy=None)
        self.assertTrue(all(r["state"] == "skipped" for r in rows.values()), "unread folders: nothing is merged")


class LaneFlagVerbs(LandCase):  # T-8782: every lane option is classified in LANE_FLAG_VERBS, so a new one is never unread
    @staticmethod
    def options():
        import argparse
        from sampo import cli
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction)).choices["lane"]
        verbs = next(a for a in sub._actions if a.dest == "action").choices
        return verbs, {a.dest: a for a in sub._actions if a.option_strings and not isinstance(a, argparse._HelpAction)}

    def test_every_lane_option_has_a_row_in_the_flag_table(self):
        from sampo import lanes
        _, dests = self.options()
        self.assertEqual(sorted(set(dests) - set(lanes.LANE_FLAG_VERBS)), [], "a lane option with no row in LANE_FLAG_VERBS")
        self.assertEqual(lanes.LANE_FLAG_VERBS["dry_run"], ("sync",))
        self.assertEqual(lanes.LANE_FLAG_VERBS["onto"], ("sync",))

    def test_a_flag_is_refused_on_every_verb_that_never_reads_it(self):
        from types import SimpleNamespace
        from sampo import lanes
        verbs, dests = self.options()
        for dest, readers in lanes.LANE_FLAG_VERBS.items():
            if readers is None:
                continue
            self.assertLessEqual(set(readers), set(verbs), f"{dest}: a reader that is no lane verb")
            self.assertFalse(dests[dest].default, f"{dest}: its default would refuse a command that never gave it")
            for verb in verbs:
                args = SimpleNamespace(action=verb, **{dest: "x"})
                with self.subTest(verb=verb, dest=dest):
                    if verb in readers:
                        lanes._refuse_unread_flag(args)
                    else:
                        with self.assertRaisesRegex(c.PolicyError, "nothing was run"):
                            lanes._refuse_unread_flag(args)
        r = self.fm("lane", "land", "--unattended", check=False)
        self.assertIn("sampo lane land has no --unattended: nothing was run", r.stdout + r.stderr)

    def test_the_options_any_verb_takes_are_few_and_every_option_is_read_somewhere(self):
        """A new option is named with the verbs that read it. One that no lane code reads fails here."""
        import ast
        from sampo import lanes
        self.assertEqual({d for d, v in lanes.LANE_FLAG_VERBS.items() if v is None},
                         {"all", "json", "project", "why", "model", "runner", "force", "oversize", "no_verify", "no_preview",
                          "approval_ino"}, "name the verbs that read a new option, not None")
        read, lib = set(), os.path.dirname(lanes.__file__)
        for name in ("lanes", "lanepilot", "lanedrive", "train", "batchland"):
            with open(os.path.join(lib, name + ".py"), encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for n in ast.walk(tree):
                if isinstance(n, ast.Attribute) and getattr(n.value, "id", "") == "args":
                    read.add(n.attr)
                elif isinstance(n, ast.Call) and getattr(n.func, "id", "") == "getattr" and len(n.args) > 1 \
                        and getattr(n.args[0], "id", "") == "args" and isinstance(n.args[1], ast.Constant):
                    read.add(n.args[1].value)
        self.assertEqual(sorted(set(self.options()[1]) - read), [], "a lane option no lane code reads")
