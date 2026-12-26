"""T-9060: `sampo capture --new` always files a task, even when its title nearly repeats an open one. Without --new a
discovered or followup capture folds into an open task on a matching title or on a scope overlap beyond one shared
file; one named file in an open task's scope files a task of its own.

T-8176 and T-8177: the pilot's cheap checks refuse a review before a paid child starts, and a second pilot of the same
lane tip reuses the first verdict."""
import contextlib
import datetime
import io
import os
import re
import subprocess
from unittest import mock

from helpers import ForemanTestCase
from test_lanepilot import PilotCase

from sampo import cli
from sampo import core as c
from sampo import eco, lanepilot, serve


class CaptureNew(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def tasks(self):
        return c.load_briefs(self.p)

    def host(self, title, scope):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "S", "--scope", scope)["id"]

    def test_new_never_folds_onto_a_task_whose_scope_names_the_file(self):
        tid = self.host("Make the scratch tree reset survive a red union proof", "plugin/lib/sampo/train.py")
        before = len(self.tasks())
        out = self.fm("capture", "FIX: trunk is red: the scratch tree reset in plugin/lib/sampo/train.py fails after a "
                      "red union proof", "--new", "--source", "discovered").stdout
        self.assertIn("Captured as", out)
        self.assertNotIn(f"appended to {tid}", out)
        self.assertEqual(len(self.tasks()), before + 1, "a new task")
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.section("Follow-ups captured").strip(), "", "the host's follow-ups are untouched")

    def test_small_followup_joins_open_task(self):  # T-4104: a small unit whose scope an open task covers joins its log
        tid = self.host("Make the scratch tree reset survive a red union proof", "plugin/lib/sampo/train.py")
        before = len(self.tasks())
        r = self.fm("capture", "FIX: a stale lock file is left behind after a red union proof", "--source", "followup",
                    "--scope", "plugin/lib/sampo/train.py")
        self.assertEqual(r.returncode, 0, r.stderr[:400])
        self.assertIn(f"joined {tid}", r.stdout)
        self.assertEqual(len(self.tasks()), before, "no new task")
        self.assertIn("(f-", c.find_brief(self.p, tid).section("Follow-ups captured"))
        self.assertNotIn("joined from a followup capture", c.find_brief(self.p, tid).section("Log"))

    def test_T4104_a_long_followup_join_keeps_its_whole_text(self):
        tid = self.host("Make the scratch tree reset survive a red union proof", "plugin/lib/sampo/train.py")
        long_text = "FIX: " + "a stale lock file is left behind after a red union proof, " * 6
        r = self.fm("capture", long_text, "--source", "followup", "--scope", "plugin/lib/sampo/train.py")
        self.assertEqual(r.returncode, 0, r.stderr[:400])
        self.assertIn(f"joined {tid}", r.stdout)
        section = c.find_brief(self.p, tid).section("Follow-ups captured")
        rel = re.search(r"whole text: (audits/\S+\.md)", section)
        self.assertIsNotNone(rel, section)
        with open(os.path.join(self.p.dir, rel.group(1))) as f:
            self.assertEqual(f.read().count("stale lock file"), 6, "the sidecar holds the whole finding, not a title")

    def test_T4104_requested_by_is_checked_before_a_followup_joins(self):
        tid = self.host("Make the scratch tree reset survive a red union proof", "plugin/lib/sampo/train.py")
        before = len(self.tasks())
        r = self.fm("capture", "FIX: a stale lock file is left behind after a red union proof", "--source", "followup",
                    "--scope", "plugin/lib/sampo/train.py", "--requested-by", "other/T-1", check=False)
        self.assertNotEqual(r.returncode, 0, "refused, as a non-cross-project capture with a requester is")
        self.assertEqual(len(self.tasks()), before)
        self.assertNotIn("(f-", c.find_brief(self.p, tid).section("Follow-ups captured"), "nothing joined")

    def test_user_request_with_the_same_scope_files_its_own_task(self):  # T-4104: the user's ask is never joined
        tid = self.host("Make the scratch tree reset survive a red union proof", "plugin/lib/sampo/train.py")
        before = len(self.tasks())
        r = self.fm("capture", "FIX: a stale lock file is left behind after a red union proof", "--scope",
                    "plugin/lib/sampo/train.py")
        self.assertEqual(r.returncode, 0, r.stderr[:400])
        self.assertIn("Captured as", r.stdout)
        self.assertEqual(len(self.tasks()), before + 1, "a new task")
        self.assertNotIn("joined from", c.find_brief(self.p, tid).section("Log"))

    def test_new_never_folds_a_near_repeat_of_an_open_task(self):
        # --new files a task even when its title nearly repeats an open task of the same type: no refusal, no fold
        tid = self.host("Make the scratch tree reset survive a red union proof", "plugin/lib/sampo/train.py")
        before = len(self.tasks())
        r = self.fm("capture", "FIX: make the scratch tree reset survive a red union proof again", "--new",
                    "--source", "discovered")
        self.assertEqual(r.returncode, 0, "filed, not refused with exit 5")
        self.assertIn("Captured as", r.stdout)
        self.assertNotIn(f"folded into {tid}", r.stdout)
        self.assertNotIn("again", c.find_brief(self.p, tid).section("Log"))
        self.assertEqual(len(self.tasks()), before + 1, "a new task")


class PreReviewChecks(PilotCase):
    """T-8176: a review whose diff conflicts with trunk, whose changed test module does not parse, or whose criteria command does
    not resolve is refused before a paid review child starts; the pilot's exception names the check. A clean lane is not
    refused by the checks."""

    def criteria(self, text):
        x = self.brief()
        x.set_section("Acceptance criteria", text)
        c.save_brief(c.find_project(self.repo), x)

    def commit(self, name, text):
        lane = os.path.join(self.tmp, "lane1")
        os.makedirs(os.path.dirname(os.path.join(lane, name)), exist_ok=True)
        with open(os.path.join(lane, name), "w") as f:
            f.write(text)
        self.git("add", name, cwd=lane)
        subprocess.run(["git", "-C", lane, "commit", "-qm", f"lane 1 ({self.tid})"], check=True, capture_output=True)

    def test_a_criterion_command_that_does_not_resolve_starts_no_review_child(self):
        self.criteria("- [ ] the thing works — verify with `nosuchcmd_zz9 --check`\n")
        r = self.pilot()
        self.assertEqual(r["outcome"], "exception", r)
        self.assertIn("nosuchcmd_zz9", r["reason"], r)
        self.assertEqual(self.calls(), [], "no reviewer child was started")

    def test_a_missing_command_after_a_plain_test_starts_no_review_child(self):
        self.criteria("- [ ] both — verify with `test -f README.md && nosuchcmd_zz9 --check`\n")
        r = self.pilot()
        self.assertEqual(r["outcome"], "exception", r)
        self.assertIn("nosuchcmd_zz9", r["reason"], r)
        self.assertEqual(self.calls(), [])

    def test_pasted_separators_and_setup_steps_do_not_predict_a_missing_tool(self):
        b = mock.Mock()
        b.verify_cmds.return_value = [(1, "test -n 'yes && more'"), (2, "export PATH=local && generated")]
        with mock.patch.object(lanepilot, "lane_diff", return_value=([], "")), \
                mock.patch.object(lanepilot.shutil, "which", return_value=None) as which:
            self.assertEqual(lanepilot._pre_review(self.repo, b, "tip"), "")
        which.assert_not_called()

    def test_shell_negation_and_a_for_loop_are_not_executable_names(self):
        self.criteria("- [ ] absent — verify with `! grep -q obsolete README.md`\n"
                      "- [ ] loop — verify with `for i in a b; do test -n \"$i\"; done`\n")
        r = self.pilot()
        self.assertEqual(r["outcome"], "accepted", r)
        self.assertEqual(len(self.calls()), 2)

    def test_a_missing_command_under_negation_still_blocks_the_review(self):
        self.criteria("- [ ] absent — verify with `  !  ! nosuchcmd_zz9 --check`\n")
        r = self.pilot()
        self.assertEqual(r["outcome"], "exception", r)
        self.assertIn("nosuchcmd_zz9", r["reason"], r)
        self.assertEqual(self.calls(), [])

    def test_a_quoted_bang_is_a_literal_command(self):
        b = mock.Mock()
        b.verify_cmds.return_value = [(3, "'!' grep")]
        with mock.patch.object(lanepilot, "lane_diff", return_value=([], "")), \
                mock.patch.object(lanepilot.shutil, "which", return_value=None) as which:
            why = lanepilot._pre_review(self.repo, b, "tip")
        which.assert_called_once_with("!")
        self.assertIn("criterion 3", why)

    def test_a_changed_test_module_that_does_not_parse_starts_no_review_child(self):
        self.commit("plugin/tests/test_broken_pre.py", "def broken(:\n")
        r = self.pilot()
        self.assertEqual(r["outcome"], "exception", r)
        self.assertIn("test_broken_pre.py", r["reason"], r)
        self.assertEqual(self.calls(), [], "no reviewer child was started")

    def test_a_changed_test_module_that_parses_but_imports_nothing_real_starts_no_review_child(self):
        self.commit("plugin/tests/test_missing_pre.py", "from sampo import nosuchmod_zz9\n")
        r = self.pilot()
        self.assertEqual(r["outcome"], "exception", r)
        self.assertIn("test_missing_pre.py", r["reason"], r)
        self.assertIn("nosuchmod_zz9", r["reason"], r)
        self.assertEqual(self.calls(), [], "no reviewer child was started")

    def trunk_commit(self, name, text):
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)
        self.git("add", name, cwd=self.repo)
        self.git("commit", "-qm", f"trunk: {name} ({self.tid})", cwd=self.repo)

    def test_a_lane_that_conflicts_with_trunk_starts_no_review_child(self):
        """T-11317: a same-line conflict with trunk (both add shared.txt) is refused by the trial merge, not by a mocked diff."""
        self.trunk_commit("shared.txt", "trunk\n")
        self.commit("shared.txt", "lane\n")
        r = self.pilot()
        self.assertEqual(r["outcome"], "exception", r)
        self.assertIn("conflicts with trunk", r["reason"], r)
        self.assertEqual(self.calls(), [], "no reviewer child was started")

    def test_a_clean_lane_with_resolving_criteria_is_not_refused(self):
        self.criteria("- [ ] the thing works — verify with `true`\n")
        r = self.pilot()
        self.assertEqual(r["outcome"], "accepted", r)
        self.assertEqual(len(self.calls()), 2, "the two lenses were reviewed")


class VerdictDedupe(PilotCase):
    """T-8177: a second pilot for the same lane, tip and lens set reuses the first pilot's verdict and starts no review
    child; a new tip is reviewed again."""

    def test_a_second_pilot_on_the_same_tip_starts_no_review_child(self):
        self.no_fix_rounds()
        os.environ["STUB_BAD_LENS"] = "adversary"
        self.addCleanup(os.environ.pop, "STUB_BAD_LENS", None)
        first = self.pilot()
        self.assertEqual(first["outcome"], "changes", first)
        n = len(self.calls())
        self.assertEqual(n, 2)
        x = self.brief()
        x.meta.pop("pilot_tip", None)  # the gate's own stamp cleared: the same tip, the same lenses, the same brief
        c.save_brief(c.find_project(self.repo), x)
        again = self.pilot()
        self.assertEqual(again["findings"], first["findings"], "the first pilot's verdict stands")
        self.assertEqual(len(self.calls()), n, "no review child for the same tip and lens set")

    def test_a_new_tip_is_reviewed_again(self):
        self.no_fix_rounds()
        os.environ["STUB_BAD_LENS"] = "adversary"
        self.addCleanup(os.environ.pop, "STUB_BAD_LENS", None)
        self.assertEqual(self.pilot()["outcome"], "changes")
        n = len(self.calls())
        lane = os.path.join(self.tmp, "lane1")
        with open(os.path.join(lane, "f2.txt"), "w") as f:
            f.write("two\n")
        self.git("add", "f2.txt", cwd=lane)
        subprocess.run(["git", "-C", lane, "commit", "-qm", f"lane 1 ({self.tid}) again"], check=True, capture_output=True)
        self.assertEqual(self.pilot()["outcome"], "changes")
        self.assertEqual(len(self.calls()), n + 2, "a new tip is a new review")


class CrossProjectRequester(ForemanTestCase):  # T-8767: a cross-project capture names who asked, as a note
    def test_capture_from_a_names_its_requester_in_b_without_a_dependency_or_lane(self):
        self.fm("init")  # project A: the requester, with a focused task
        tid = self.fm_json("task", "new", "Requester work", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                           "--step", "s")["id"]
        self.fm("focus", tid)
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        subprocess.run(["git", "-C", other, "init", "-q"], check=True)
        subprocess.run(["git", "-C", other, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty",
                        "-m", "init"], check=True)
        self.fm("init", cwd=other)  # project B: the target
        slug_a, slug_b = c.find_project(self.repo).slug, c.find_project(other).slug
        out = self.fm("-p", slug_b, "capture", "FIX: a follow-up another project asked for", "--source", "cross-project").stdout
        new = out.split("Captured as ", 1)[1].split()[0]
        b = c.find_brief(c.find_project(other), new)
        self.assertEqual(b.meta.get("requested_by"), f"{slug_a}/{tid}")
        self.assertFalse(b.meta.get("depends_on"), "the requester is a note, never a dependency")
        self.assertEqual(b.status, "captured")
        self.assertFalse(b.meta.get("lane"))
        self.assertIn(f"requested by {slug_a}/{tid}", self.fm("task", "show", new, cwd=other).stdout)

        # a later unattended pass of B, in full autonomy, leaves it queued until somebody in B says yes
        from sampo import lanes
        self.fm("autonomy", "full", cwd=other)
        pb = c.find_project(other)
        self.fm("task", "set", new, "tier=S", "--section", "Interpretation", "--text", "Reading 1: do it.", cwd=other)
        self.fm("task", "ac", new, "add", "works", "--verify", "true", cwd=other)
        self.fm("task", "step", new, "add", "do it in a.py", cwd=other)
        self.fm("task", "set", new, "status=planned", cwd=other)
        told = io.StringIO()
        with contextlib.redirect_stdout(told):
            self.assertIsNone(serve._next_runnable(pb, set(), set()), "planned, still nobody's to start")
        self.assertIn(f"asked by {slug_a}/{tid}", told.getvalue())
        self.assertFalse(lanes._idle_ready(c.find_brief(pb, new), set(), "full", other))
        self.fm("task", "set", new, "approved=true", cwd=other)
        self.assertTrue(lanes._idle_ready(c.find_brief(pb, new), set(), "full", other))
        self.assertEqual(serve._next_runnable(pb, set(), set()).id, new)

    def test_the_requester_hears_of_the_close_and_a_block_on_it_is_lifted(self):  # T-8768
        self.fm("init")
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        subprocess.run(["git", "-C", other, "init", "-q"], check=True)
        self.fm("init", cwd=other)
        a, b = c.find_project(self.repo), c.find_project(other)
        asked = {}
        for name in ("waits", "waits for another", "works on"):
            tid = self.fm_json("task", "new", f"Requester that {name}", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")["id"]
            out = self.fm("-p", b.slug, "capture", f"FIX: a follow-up for one that {name}", "--source", "cross-project", "--new",
                          "--requested-by", f"{a.slug}/{tid}").stdout
            asked[name] = tid, out.split("Captured as ", 1)[1].split()[0]
        self.fm("task", "block", asked["waits"][0], f"needs {b.slug}/{asked['waits'][1]} first")
        self.fm("task", "block", asked["waits for another"][0], f"needs {b.slug}/{asked['waits'][1]}9 first")
        for tid, new in asked.values():
            cli.mutate(b, new, lambda x: x.meta.update(status="done"), "task_done")
        got = {name: c.find_brief(a, tid) for name, (tid, _) in asked.items()}
        self.assertNotEqual(got["waits"].status, "blocked")
        self.assertEqual(got["waits for another"].status, "blocked", "its block names another task")
        for name, brief in got.items():
            self.assertEqual(brief.section("Log").count(f"{b.slug}/{asked[name][1]}, asked for by this task, is done"), 1, name)

    def test_a_requester_that_is_gone_never_fails_the_close(self):  # T-8768
        self.fm("init")
        p = c.find_project(self.repo)
        new = self.fm("capture", "FIX: asked for by nobody left", "--new").stdout.split("Captured as ", 1)[1].split()[0]
        cli.mutate(p, new, lambda x: x.meta.update(requested_by="gone-slug/T-0001"), None)
        b, _ = cli.mutate(p, new, lambda x: x.meta.update(status="done"), "task_done")
        self.assertEqual(b.status, "done")
        self.assertEqual(len(c.ledger_events(p, ["request_untold"])), 1)

    def test_an_unknown_requester_project_is_refused_before_anything_is_filed(self):
        self.fm("init")
        before = len(c.load_briefs(c.find_project(self.repo)))
        r = self.fm("capture", "FIX: from nowhere", "--source", "cross-project", "--requested-by", "nosuch-slug/T-0001",
                    check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no registered project", r.stdout + r.stderr)
        self.assertEqual(len(c.load_briefs(c.find_project(self.repo))), before)


class FollowUpSweep(ForemanTestCase):
    """T-10414: a discovered follow-up records its parent and its files as they stand; one whose parent closed, or whose
    files changed since, is dropped with a logged reason (sweep_follow_ups) before the plan pass or the digest sees it."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def host(self, title, scope):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "S", "--scope", scope)["id"]

    def write(self, rel, text):
        path = os.path.join(self.p.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def follow_up(self, parent):
        self.write("plugin/net/retry.py", "a = 1\n")
        fu, new = eco.capture_once(self.p, "FIX: the retry loop in plugin/net/retry.py drops its level", "FIX",
                                   "discovered", bound=parent, scope=("plugin/net/retry.py",))
        self.assertTrue(new)
        return fu.id

    def test_a_bound_discovered_capture_records_its_parent_and_the_files_as_they_stand(self):
        parent = self.host("Rework the retry loop", "plugin/net/retry.py")
        fu = c.find_brief(self.p, self.follow_up(parent))
        self.assertEqual(fu.meta.get("follows"), parent)
        self.assertEqual(fu.meta.get("scope_sig"), [f"plugin/net/retry.py={eco.file_sig(self.p, 'plugin/net/retry.py')}"])

    def test_a_follow_up_whose_parent_closed_is_dropped_with_a_logged_reason(self):
        parent = self.host("Rework the retry loop", "plugin/net/retry.py")
        fu = self.follow_up(parent)
        with c.lock(self.p.dir):
            x = c.find_brief(self.p, parent)
            x.meta["status"] = "done"
            c.save_brief(self.p, x)
        self.assertEqual(eco.sweep_follow_ups(self.p), [(fu, f"parent {parent} closed")])
        self.assertEqual(c.find_brief(self.p, fu).status, "dropped")
        self.assertIn(f"parent {parent} closed", c.find_brief(self.p, fu).section("Log"))
        self.assertEqual(eco.sweep_follow_ups(self.p), [], "dropped once, not again")

    def test_a_did_not_hold_note_bound_to_a_done_parent_survives_the_sweep(self):  # T-10414 review: the note is always bound to a done fix
        parent = self.host("Rework the retry loop", "plugin/net/retry.py")
        with c.lock(self.p.dir):
            x = c.find_brief(self.p, parent)
            x.meta["status"] = "done"
            c.save_brief(self.p, x)
        fu, new = eco.capture_once(self.p, "Fix did not hold: T-1", "FIX", "discovered", key="did-not-hold T-1 x",
                                   trigger="did-not-hold", bound=parent)
        self.assertTrue(new)
        self.assertEqual(eco.sweep_follow_ups(self.p), [], "filed under a closed parent: kept")
        self.assertEqual(c.find_brief(self.p, fu.id).status, "captured")

    def test_a_security_follow_up_survives_the_sweep_even_when_its_parent_closed(self):  # T-10414 review
        parent = self.host("Rework the retry loop", "plugin/net/retry.py")
        fu, new = eco.capture_once(self.p, "SECURITY: the retry loop leaks a token", "SECURITY", "discovered", bound=parent)
        self.assertTrue(new)
        with c.lock(self.p.dir):
            x = c.find_brief(self.p, parent)
            x.meta["status"] = "done"
            c.save_brief(self.p, x)
        self.assertEqual(eco.sweep_follow_ups(self.p), [])
        self.assertEqual(c.find_brief(self.p, fu.id).status, "captured")

    def test_a_follow_up_whose_parent_is_missing_from_the_snapshot_is_kept(self):  # T-10414 review: archived or missing is not closed
        parent = self.host("Rework the retry loop", "plugin/net/retry.py")
        fu = self.follow_up(parent)
        briefs = [b for b in c.load_briefs(self.p, include_archive=True) if b.id != parent]
        self.assertEqual(eco.sweep_follow_ups(self.p, briefs=briefs), [])
        self.assertEqual(c.find_brief(self.p, fu).status, "captured")

    def test_a_follow_up_whose_scope_files_changed_is_dropped_with_a_logged_reason(self):
        parent = self.host("Rework the retry loop", "plugin/net/retry.py")
        fu = self.follow_up(parent)
        self.assertEqual(eco.sweep_follow_ups(self.p), [], "parent open, files hold: kept")
        self.write("plugin/net/retry.py", "a = 2\n")
        self.assertEqual(eco.sweep_follow_ups(self.p), [(fu, "scope changed: plugin/net/retry.py")])
        self.assertEqual(c.find_brief(self.p, fu).status, "dropped")

    def test_the_plan_pass_drops_a_stale_follow_up_before_it_can_be_planned(self):
        parent = self.host("Rework the retry loop", "plugin/net/retry.py")
        fu = self.follow_up(parent)
        self.write("plugin/net/retry.py", "a = 2\n")
        group = serve._plan_group(self.p, None, c.load_briefs(self.p), set(), 4)
        self.assertNotIn(fu, [b.id for b in group])
        self.assertEqual(c.find_brief(self.p, fu).status, "dropped", "the plan pass sweeps before it selects")

    def test_the_digest_command_drops_a_stale_follow_up_and_reports_the_queue(self):
        """T-10414 review: cmd_digest must not hold a lock the sweep takes per drop (the lock is not reentrant)."""
        parent = self.host("Rework the retry loop", "plugin/net/retry.py")
        fu = self.follow_up(parent)
        with c.lock(self.p.dir):
            x = c.find_brief(self.p, parent)
            x.meta["status"] = "done"
            c.save_brief(self.p, x)
        out = self.fm("digest").stdout
        self.assertEqual(c.find_brief(self.p, fu).status, "dropped", "fm digest itself runs the sweep")
        self.assertIn("Follow-ups dropped: 1", out)
        self.assertIn("Queue per day (UTC, last 7 days)", out)


class PlanAgeAndFlow(ForemanTestCase):
    """T-10414: the plan pass takes the oldest queued task first (not type order), and the digest's flow reports what was
    created and closed per day and how many captured tasks have waited past 48 h."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def age(self, tid, when):
        with c.lock(self.p.dir):
            x = c.find_brief(self.p, tid)
            x.meta["created"] = when
            c.save_brief(self.p, x, touch=False)

    def test_the_plan_pass_takes_the_oldest_queued_task_first(self):
        newer = self.fm_json("task", "new", "Sweep the net package retry", "--type", "FIX", "--tier", "S")["id"]
        older = self.fm_json("task", "new", "Sweep the log package flush", "--type", "FIX", "--tier", "S")["id"]
        self.age(newer, "2026-12-07T09:00:00Z")
        self.age(older, "2026-12-01T09:00:00Z")
        group = serve._plan_group(self.p, None, c.load_briefs(self.p), set(), 1)
        self.assertEqual([b.id for b in group], [older], "the older one is planned first, whatever the type order")

    def test_the_flow_reports_the_day_counts_and_the_captured_older_than_48_hours(self):
        old = self.fm_json("task", "new", "Sweep the net package retry", "--type", "FIX", "--tier", "S")["id"]
        self.age(old, "2026-12-01T09:00:00Z")
        report = eco.flow(self.p, now=datetime.datetime(2026, 12, 8, 12, 0, tzinfo=datetime.timezone.utc))
        self.assertEqual(report["captured_over_48h"], 1)
        self.assertEqual(report["created"]["2026-12-08"], 0)
        self.assertIn("per day", " ".join(report["lines"]))
        self.assertIn("1 captured older than 48 h", " ".join(report["lines"]))
