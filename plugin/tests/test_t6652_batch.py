"""T-6652: the batch of 'catch it earlier' members: each test is the one that would have failed before the shipped fix
(T-3462, T-3479, T-3498, T-3545, T-4035, T-4038) or fails before the fix made here (T-3681)."""
import json
import os
import re
import subprocess
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase, read_text
import fmguard as g
import test_movemod as tmm  # a module reference: its test classes are not names here, so none runs twice
from test_guard import GuardCase

from sampo import cli
from sampo import core as c
from sampo import doctor, movemod, risk, selfcheck
from sampo import lanes as slanes


class T3462PostMergeProbe(ForemanTestCase):
    """T-3462 (T-3456): after one revert every pending record carried after_reverts, which skipped the post-merge
    newest-first probe: 20 merges ran oldest first on trees without the slot-pool fix. A requeued record anywhere in the
    queue no longer disables the probe for the others."""
    RED = "if ls bad*.txt >/dev/null 2>&1; then echo 'FAIL: test_x (test_mod.Cls.test_x)'; exit 1; fi"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        os.environ["FM_POSTMERGE_CMD"] = self.RED
        self.addCleanup(os.environ.pop, "FM_POSTMERGE_CMD", None)
        self.tid = json.JSONDecoder().raw_decode(self.fm(
            "task", "new", "Landed", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
            "--json").stdout)[0]["id"]

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True).stdout.strip()

    def land(self, name):
        self.git("checkout", "-qb", f"b-{name}")
        with open(os.path.join(self.repo, f"{name}.txt"), "w") as f:
            f.write(name)
        self.git("add", "-A")
        self.git("commit", "-qm", name)
        self.git("checkout", "-q", "-")
        self.git("merge", "-q", "--no-ff", "-m", f"Merge {name}", f"b-{name}")
        sha = self.git("rev-parse", "HEAD")
        with mock.patch.object(slanes, "pm_spawn"):
            slanes.pm_record(self.p, sha, self.tid, self.repo)
        return sha

    def counted(self, requeued):
        """Land a, b, n, requeue the named ones after a revert, run the pass: the states and the suite runs it took."""
        runs = os.path.join(self.tmp, "runs.txt")
        os.environ["FM_POSTMERGE_CMD"] = f"echo run >> {runs}; " + self.RED
        shas = [self.land(n) for n in ("a", "b", "n")]
        for i in requeued:
            slanes.pm_set(self.p, shas[i], after_reverts=["0" * 40], requeued=True)
        slanes.pm_run(self.p, self.repo)
        recs = slanes.pm_records(self.p)
        return [recs[s]["state"] for s in shas], len(read_text(runs).splitlines())

    def settled(self, requeued):
        states, runs = self.counted(requeued)
        self.assertEqual(states, ["green"] * 3)
        self.assertEqual(runs, 1, "one suite run on HEAD stands for all three, not one per merge oldest first")

    def test_t3462_only_the_oldest_pending_record_requeued(self):
        self.settled([0])

    def test_t3462_only_the_middle_pending_record_requeued(self):
        self.settled([1])

    def test_t3462_only_the_newest_pending_record_requeued(self):
        self.settled([2])

    def test_t3462_every_pending_record_requeued(self):
        self.settled([0, 1, 2])


class T3479LaneTrainFound(ForemanTestCase):
    """T-3479 (T-3467): the lane help lists the verb as 'train [ID,ID…]': the comma hid it from sampo which and the
    covered check, and the next-step hint listed one 'lane merge' per finished lane."""

    def test_t3479_which_finds_lane_train_by_its_name_and_by_what_it_does(self):
        for query in ("lane train", "land several finished lanes at once", "train several lanes"):
            with self.subTest(query=query):
                self.assertIn("fm lane train", self.fm("which", query).stdout)

    def test_t3479_the_lane_help_lists_train_and_which_reads_the_verb_out_of_it(self):
        out = self.fm("lane", "--help").stdout
        self.assertRegex(out, r"\btrain\b", "the lane help lists the verb")
        self.assertIn("fm lane train", self.fm("which", "lane train").stdout)

    def test_t3479_a_set_of_finished_lanes_gets_one_land_hint_never_one_merge_each(self):
        done = [f"T-{n:04d}" for n in range(1, 10)]
        self.assertEqual(c.merge_hint(done[:1]), "sampo lane merge T-0001")
        hint = c.merge_hint(done)
        self.assertEqual(hint.count("lane merge"), 0, hint)
        self.assertEqual(hint.count("sampo lane land"), 1, hint)
        self.assertIn("9 lanes", hint)
        self.assertIn("fm lane land", self.fm("which", "land every finished lane through trains").stdout,
                      "the verb the hint names is one which finds")


class T3498LandingRate(ForemanTestCase):
    """T-3498 (T-3478): 'why is this taking so long just to push?' was asked with ~50 lanes waiting at ~15 min each: the
    self-check names the waiting lanes, the landings of the last window, minutes each and hours to clear."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def rate(self, waiting):
        with mock.patch.object(slanes, "awaiting_merge", return_value=waiting):
            return selfcheck.landing_rate(self.p, [], time.time())

    def merge(self, tid, undone=False, train=("T-0001",)):
        data = {"train": list(train)}
        if undone:
            data["undone"] = True
        c.log_event(self.p, "lane_merge", task=tid, data=data)

    def test_t3498_names_waiting_landed_minutes_each_and_hours_to_clear(self):
        waiting = [f"T-{n:04d}" for n in range(100, 112)]  # 12 lanes
        for tid in ("T-0001", "T-0002", "T-0003", "T-0004"):
            self.merge(tid)
        got = self.rate(waiting)
        self.assertEqual(got, "12 finished lanes wait; 4 landed in the last 2 h (~30 min each), so the pile clears in "
                              "~6 h at this rate → measure the slowest step and cut it")

    def test_t3498_a_landing_that_was_undone_is_no_landing(self):
        waiting = [f"T-{n:04d}" for n in range(100, 108)]
        self.merge("T-0001")
        self.merge("T-0002", undone=True)
        self.assertIn("1 landed in the last 2 h (~120 min each), so the pile clears in ~16 h", self.rate(waiting))

    def test_t3498_no_landing_in_the_window_still_names_the_pile_and_the_land_command(self):
        got = self.rate([f"T-{n:04d}" for n in range(100, 108)])
        self.assertIn("8 finished lanes wait and none landed in the last 2 h", str(got))
        self.assertIn("sampo lane land", str(got))

    def test_t3498_a_short_pile_says_nothing(self):
        self.assertIsNone(self.rate([f"T-{n:04d}" for n in range(100, 100 + selfcheck.WAIT_MIN - 1)]))

    def test_t3498_the_check_is_one_the_self_check_runs(self):
        self.assertIn(selfcheck.landing_rate, selfcheck.CHECKS)


class T3545UndoneRevert(ForemanTestCase):
    """T-3545 (T-3492): a revert that a re-land undid (it cites 'This reverts commit <sha>') was a false post-merge red:
    neither it nor the re-land spends risk points; a revert that stands still spends its three."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def commit(self, subject, body=None):
        args = ["-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "--allow-empty", "-m", subject]
        if body:
            args += ["-m", body]
        subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True,
                              text=True).stdout.strip()

    def spent(self):
        return self.fm_json("risk")["spent"]

    def test_t3545_a_revert_undone_by_a_re_land_costs_nothing_a_standing_one_costs_three(self):
        bad = self.commit('Revert "Merge T-1: a"')
        self.assertEqual(self.spent(), 3, "a revert that stands costs three")
        self.commit("Re-land T-1 after a false revert", f"This reverts commit {bad}.")
        self.assertEqual(self.spent(), 0, "undone by a re-land: nothing, and the re-land is no revert of work")
        self.commit('Revert "Merge T-3: b"')
        self.assertEqual(self.spent(), 3)

    def test_t3545_a_short_sha_in_the_re_land_undoes_it_too(self):
        bad = self.commit('Revert "Merge T-1: a"')
        self.commit("Re-land T-1", f"This reverts commit {bad[:9]}.")
        self.assertEqual(self.spent(), 0)

    def test_t3545_citing_another_commit_undoes_nothing(self):
        self.commit('Revert "Merge T-1: a"')
        self.commit("Re-land something else", "This reverts commit " + "0" * 12 + ".")
        self.assertEqual(self.spent(), 3)

    def test_t3545_the_day_count_is_what_the_budget_reads(self):
        bad = self.commit('Revert "Merge T-1: a"')
        today = time.strftime("%Y-%m-%d", time.gmtime())
        self.assertEqual(risk._revert_days(self.repo, today), {today: 1})
        self.commit("Re-land T-1", f"This reverts commit {bad[:7]}.")
        self.assertEqual(risk._revert_days(self.repo, today), {})
        self.assertEqual(risk._reverts(self.repo, today), 0)


class T3681BriefScratch(GuardCase):
    """T-3681: a builder in its lane worktree before `sampo focus` (ctx.unbriefed = the lane, confine = (lane, main)):
    the contract sends notes and `sampo edit` batches to the lane's git-ignored .fm-scratch/, and the brief guard
    refused them (13 blocks in a day, brief:path-py and brief:path-md). A source write there stays refused."""

    def lane_ctx(self):
        lane = os.path.join(self.home, "lane-t3681")
        os.makedirs(lane, exist_ok=True)
        return lane, g.Ctx(cwd=lane, project_root=lane, home=self.home, foreman_home=self.fhome, scratch=["/tmp"],
                           allow=set(), task_id=None, confine=(lane, self.repo), unbriefed=lane)

    def test_t3681_a_write_under_the_lanes_fm_scratch_passes_before_focus(self):
        lane, ctx = self.lane_ctx()
        for name in ("notes.md", "draft.py", "edits.json", "sub/deep/batch.py"):
            for tool in ("Write", "Edit"):
                with self.subTest(name=name, tool=tool):
                    args = {"file_path": f"{lane}/.fm-scratch/{name}", "content": "x", "old_string": "a", "new_string": "b"}
                    self.assertIsNone(g.check(tool, args, ctx))

    def test_t3681_a_bash_redirect_into_the_lanes_fm_scratch_passes_before_focus(self):
        lane, ctx = self.lane_ctx()
        for cmd in (f"echo x > {lane}/.fm-scratch/notes.md", "echo x > .fm-scratch/notes.md", f"printf x >> {lane}/.fm-scratch/n.py"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(g.check("Bash", {"command": cmd}, ctx))
        for cmd in (f"echo x > {lane}/notes.md", f"echo x > {lane}/.fm-scratch/../notes.md"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(g.check("Bash", {"command": cmd}, ctx))

    def test_t3681_a_source_write_in_the_lane_before_focus_is_still_refused(self):
        lane, ctx = self.lane_ctx()
        for rel in ("plugin/lib/core.py", "notes.md", "fm-scratch/x.py", ".fm-scratchx/x.py", ".fm-scratch"):
            with self.subTest(rel=rel):
                r = g.check("Write", {"file_path": f"{lane}/{rel}", "content": "x"}, ctx)
                self.assertIsNotNone(r)
                self.assertEqual(r.category, "brief")

    def test_t3681_a_path_that_climbs_out_of_the_scratch_folder_is_still_refused(self):
        lane, ctx = self.lane_ctx()
        for rel in (".fm-scratch/../plugin/x.py", ".fm-scratch/../.git/hooks/pre-commit"):
            with self.subTest(rel=rel):
                self.assertIsNotNone(g.check("Write", {"file_path": f"{lane}/{rel}", "content": "x"}, ctx))

    def test_t3681_the_main_checkouts_fm_scratch_is_no_exemption(self):
        lane, ctx = self.lane_ctx()
        self.assertIsNotNone(g.check("Write", {"file_path": f"{self.repo}/.fm-scratch/x.py", "content": "x"}, ctx))

    def test_t3681_a_link_under_fm_scratch_out_to_source_is_refused(self):
        lane, ctx = self.lane_ctx()
        os.makedirs(f"{lane}/.fm-scratch", exist_ok=True)
        os.makedirs(f"{lane}/src", exist_ok=True)
        link = f"{lane}/.fm-scratch/out"
        if not os.path.islink(link):
            os.symlink(f"{lane}/src", link)
        r = g.check("Write", {"file_path": f"{link}/x.py", "content": "x"}, ctx)
        self.assertIsNotNone(r, "a write through a link that leaves .fm-scratch/ lands in source")


class T4035FoldedHintStays(ForemanTestCase):
    """T-4035 (T-4026): an unknown top-level verb's did-you-mean widens to the spellings nearest it; a folded verb's new
    home (and a renamed one's) is the one answer and is never widened to look-alikes."""

    def did_you_mean(self, *words):
        r = self.fm(*words, check=False)
        err = r.stderr
        if r.returncode == 0 or f"unknown '{words[0]}'" not in err:
            return None  # a real verb now: the folded hint no longer applies
        m = re.search(r"did you mean (.+?)\? \(or: ", err, re.S)
        return m.group(1) if m else ""

    def test_t4035_a_folded_verb_names_its_one_home_and_nothing_else(self):
        seen = 0
        for word, home in cli.FOLDED.items():
            with self.subTest(word=word):
                got = self.did_you_mean(word)
                if got is None:
                    continue
                seen += 1
                self.assertEqual(got, home, "the folded verb's hint, never widened")
        self.assertGreaterEqual(seen, 3, "enough folded verbs are still unknown words to pin the rule")

    def test_t4035_a_renamed_hint_names_its_one_home_and_nothing_else(self):
        self.assertEqual(cli.RENAMED_HINTS["search"], "find")
        self.assertEqual(self.did_you_mean("search", "x"), "find")

    def test_t4035_an_unfolded_unknown_verb_still_widens_to_the_nearest_spellings(self):
        err = self.fm("sampl", check=False).stderr
        self.assertIn("did you mean", err)
        self.assertNotIn("FOLDED", err)


class T4038MoveWritesLongMapLine(unittest.TestCase):
    """T-4038 (T-4021): `sampo move` rewrites the old module name in MASTER.md's map bullet; a longer new name can push the
    line past the cap one Read shows, and doctor's map_shape names it."""

    def moved(self, bullet, new):
        root = tmm.make_repo()
        with open(os.path.join(root, "MASTER.md"), "w", encoding="utf-8") as f:
            f.write(bullet + "\n")
        tmm.git(root, "commit", "-qam", "bullet", "--allow-empty")
        movemod.run(root, "a", new, apply=True, pkg="plugin/lib/tiny")
        return root

    def test_t4038_a_move_that_pushes_a_map_line_over_the_cap_is_refused_by_doctor(self):
        cap = doctor.MAP_LINE_CHARS
        tail = " `fma` `fma`) [→ docs/a.md]"
        bullet = "- `fma` (" + "w" * (cap - 40 - len(tail)) + tail  # a line a few characters under the cap
        self.assertLess(len(bullet), cap)
        root = self.moved(bullet, "c")
        self.assertEqual(doctor.map_shape(root), [], "a move to a name as short fits")
        root = self.moved(bullet, "c" * 30)  # the three names grow by 29 characters each: the line is past the cap
        line = tmm.read(root, "MASTER.md").splitlines()[0]
        self.assertGreater(len(line), cap, "the move wrote the long line")
        self.assertIn(f"MASTER.md:1 is over {cap} characters", " ".join(doctor.map_shape(root)))

    def test_t4038_a_short_move_leaves_the_map_clean(self):
        root = self.moved("- `fma` (the old path) [→ docs/a.md]", "c")
        self.assertEqual(doctor.map_shape(root), [])


if __name__ == "__main__":
    unittest.main()
