"""T-10644: `sampo lane preflight [ID]` prints each refusal `sampo lane accept`, the close and the land would give a lane at
its present tip, one line each, and exits 1 when there is any. Read only: it records, starts, checks out and merges
nothing. Its accept and close lines are the list the real accept refuses with, on five fixture lanes (no check, scope
gap, no CHANGELOG, no red-to-green, clean)."""
# map-links: plugin/lib/sampo/lanes.py plugin/lib/sampo/train.py plugin/lib/sampo/cli.py
import contextlib
import hashlib
import io
import os
import subprocess
import tempfile
import types
import unittest
from unittest import mock

from test_accept_check import AcceptCase

from sampo import cli
from sampo import core as c
from sampo import lanes
from sampo import selfgate
from sampo import train


def gap_text(rows):
    """The gap lines accept refuses with, joined as its message joins them: the accept's, then the close's."""
    gaps = [(k, r) for s, k, r in rows if s in ("accept", "close") and k not in STAGE_CLASSES]
    return "; ".join(r if k == "gap" else f"{k}: {r}" for k, r in gaps)


DERIVED = (c.BRIEF_OPEN, c.BRIEF_ACTIVE, "map.json")  # the reads' own index caches (core.BRIEF_OPEN, BRIEF_ACTIVE, the map), rebuilt on a read after a save: no task, evidence or lane state


STAGE_CLASSES = ("no-lane", "head", "git-failed", "no-check", "dirty", "no-branch")  # the refusals that are not gap lines


def refused_gaps(message):
    """The gap part of an accept refusal's message ('' when the message names no gaps)."""
    if "would refuse this lane: " not in message:
        return ""
    return message.split("would refuse this lane: ", 1)[1].split(". Accept again", 1)[0]


class Preflight(AcceptCase):
    def preflight(self, tid, no_check=False):
        return lanes.preflight(self.p, self.brief(tid), self.repo, types.SimpleNamespace(no_check=no_check, json=False))[0]

    def real_refusal(self, tid, no_check=False):
        """What the real accept refuses with, '' when it queues or starts the lane's check (its check is stubbed)."""
        args = types.SimpleNamespace(audit=None, json=False, no_check=no_check)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                train.accept(self.p, self.brief(tid), self.repo, args)
        except (c.PolicyError, cli.UsageError) as e:
            return str(e)
        return ""

    def state_digest(self):
        """Every file of the project's folder and state, and the lanes' heads and status: a read that writes changes this."""
        files = {}
        for root in (self.p.dir, c.state_dir()):
            for dirpath, dirnames, names in os.walk(root):
                dirnames.sort()
                for name in sorted(names):
                    path = os.path.join(dirpath, name)
                    try:
                        with open(path, "rb") as f:
                            files[path] = hashlib.sha256(f.read()).hexdigest()
                    except OSError:
                        files[path] = "unreadable"
        for n in range(1, 7):
            lane = os.path.join(self.tmp, f"lane{n}")
            if os.path.isdir(lane):
                files[f"lane{n}:head"] = self.git("rev-parse", "HEAD", cwd=lane)
                files[f"lane{n}:status"] = self.git("status", "--porcelain", "--ignored", cwd=lane)
        return files

    def assert_same_refusals(self, tid, no_check=False, gaps=True):
        rows = self.preflight(tid, no_check)
        msg = self.real_refusal(tid, no_check)
        if gaps:  # a gap fixture must name gaps, so the equality is not vacuous
            self.assertTrue(gap_text(rows), f"a gap fixture names gaps: {rows!r}")
        self.assertEqual(gap_text(rows), refused_gaps(msg), f"preflight rows {rows!r} vs accept's refusal {msg!r}")
        return rows, msg

    def test_clean_lane_has_no_refusal_and_accept_does_not_refuse_it(self):
        tid = self.lane(1, "f1.txt", when=OLD)
        self.record_clean_run(tid)
        rows, msg = self.assert_same_refusals(tid, gaps=False)
        self.assertEqual(rows, [])
        self.assertEqual(msg, "")

    def test_no_check_lane_is_refused_by_no_check_alone_as_accept_stops_there(self):
        tid = self.lane(2, "f2.txt", when=OLD)  # no clean run on record
        rows = self.preflight(tid, no_check=True)
        self.assertEqual([(s, k) for s, k, _ in rows if s == "accept"], [("accept", "no-check")], rows)
        self.assertIn("--no-check would queue it", self.real_refusal(tid, no_check=True))

    def test_scope_gap_lane_gets_the_close_refusal_accept_gives(self):
        tid = self.lane(3, "f3.txt", when=OLD)
        self.record_clean_run(tid)
        b = self.brief(tid)
        b.meta["scope"] = ["other.txt"]  # the lane edits f3.txt, outside its scope
        c.save_brief(self.p, b)
        rows, msg = self.assert_same_refusals(tid)
        self.assertTrue(any(s == "close" for s, _, _ in rows), rows)
        self.assertIn("would refuse this lane", msg)

    def test_a_refused_merge_names_what_the_accept_and_the_close_would_refuse_too(self):  # T-12244, the merge half
        tid = self.lane(3, "f3.txt", when=OLD)
        self.record_clean_run(tid)
        b = self.brief(tid)
        b.meta["scope"] = ["other.txt"]
        c.save_brief(self.p, b)
        row = next(r for s, k, r in self.preflight(tid) if s == "close" and "scope" in f"{k} {r}")
        first = c.PolicyError("the lane's own reason", then="sampo lane sync X")
        with self.assertRaises(c.PolicyError) as got, mock.patch.object(lanes, "_verify_once", side_effect=first), \
                lanes.every_reason(self.p, b, self.repo):
            lanes.merge(self.p, b, self.repo)
        said = str(got.exception)
        self.assertTrue(said.startswith("the lane's own reason\nAlso open on this lane"), said)
        self.assertIn(row, said)
        self.assertEqual(got.exception.then, "sampo lane sync X", "the first reason keeps its own next command")

    def test_the_reasons_of_a_refused_merge_are_said_once_and_a_wait_gets_none(self):  # T-12244
        b = types.SimpleNamespace(id="T-1")
        rows = [("accept", "gap", "one thing is missing"), ("land", "held", "the review is not at this tip")]
        with mock.patch.object(lanes, "preflight", return_value=(rows, [])) as read:
            for err, want in ((c.PolicyError("T-1: one thing is missing"), ["the review is not at this tip"]),
                              (c.PolicyError("the lock is held", wait=True), [])):
                with self.assertRaises(c.PolicyError) as got, lanes.every_reason(self.p, b, self.repo):
                    raise err
                extra = str(got.exception).splitlines()[2:]
                self.assertEqual([x.partition("): ")[2] for x in extra], want)
            self.assertEqual(read.call_count, 1, "a wait judges nothing, so nothing is read for it")
        with self.assertRaises(c.PolicyError) as got, mock.patch.object(lanes, "preflight", side_effect=OSError), \
                lanes.every_reason(self.p, b, self.repo):
            raise c.PolicyError("the first reason")
        self.assertEqual(str(got.exception), "the first reason", "a read that fails never hides the refusal")

    def test_close_reads_the_changelog_from_the_lane_and_still_rejects_stray_lines(self):
        tid = self.lane(1, "f1.txt", when=OLD)
        b = self.brief(tid)
        b.meta["scope"] = ["f1.txt"]
        c.save_brief(self.p, b)
        lane = b.meta["lane"]

        def append(line):
            with open(os.path.join(lane, "CHANGELOG.md"), "a", encoding="utf-8") as f:
                f.write("\n" + line + "\n")
            self.git("add", "CHANGELOG.md", cwd=lane)
            self.git("commit", "-qm", "Record the change", cwd=lane)
            return [g for g in train._close_refusals(self.p, b, lane) if "outside scope" in g]

        self.assertEqual(append(f"- Describe the lane's change ({tid})."), [])
        self.assertTrue(append("- Unrelated change (T-99999)."))

    def test_no_changelog_lane_gets_the_close_refusal_accept_gives(self):
        tid = self.lane(4, "f4.txt", when=OLD, bare=True)
        self.untitle(tid)  # neither a subject nor a brief title to derive the missing line from
        self.record_clean_run(tid)
        rows, msg = self.assert_same_refusals(tid)
        self.assertTrue(any(s == "close" for s, _, _ in rows), rows)

    def test_preflight_derives_a_title_without_recording_a_landing(self):
        tid = self.lane(4, "f4.txt", when=OLD, bare=True)
        self.record_clean_run(tid)
        with mock.patch.object(lanes, "log_landed") as record, mock.patch.object(lanes, "land_holds", wraps=lanes.land_holds) as holds:
            self.assertEqual(self.preflight(tid), [])
        record.assert_not_called()
        holds.assert_called_once()
        self.assertIs(holds.call_args.kwargs["record"], False)
        self.assertFalse(c.ledger_events(self.p, ("lane_landed",), since=""))

    def test_no_red_to_green_lane_gets_the_proof_refusal_accept_gives(self):
        with open(os.path.join(self.repo, ".fmproved"), "w", encoding="utf-8") as f:
            f.write("f5.txt\n")  # the repo names this path: a close that changes it needs a red-to-green proof
        tid = self.lane(5, "f5.txt", when=OLD)
        self.record_clean_run(tid)
        rows, msg = self.assert_same_refusals(tid)
        self.assertTrue(any(s == "close" for s, _, _ in rows), rows)

    def test_preflight_writes_nothing_on_a_refused_lane(self):
        tid = self.lane(3, "f3.txt", when=OLD)
        self.record_clean_run(tid)
        b = self.brief(tid)
        b.meta["scope"] = ["other.txt"]
        c.save_brief(self.p, b)
        before = self.state_digest()
        rows = self.preflight(tid)
        self.assertTrue(rows)
        after = self.state_digest()
        changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k)
                         and os.path.basename(k) not in DERIVED)
        self.assertEqual(changed, [], "a preflight changes no file, brief, evidence or lane head")

    def test_a_plugin_lane_runs_no_self_change_replay_and_names_the_gap(self):
        """The land's self-change gate replays the hooks and records what it judges: a read runs neither."""
        tid = self.lane(7, "plugin/lib/x.py", when=OLD)
        self.record_clean_run(tid)
        before = self.state_digest()
        with mock.patch.object(selfgate, "gate", side_effect=AssertionError("preflight ran the self-change gate")):
            rows, notes = lanes.preflight(self.p, self.brief(tid), self.repo, types.SimpleNamespace(no_check=False, json=False))
        after = self.state_digest()
        changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k)
                         and os.path.basename(k) not in DERIVED)
        self.assertEqual(changed, [], "a preflight of a plugin lane changes no state")
        self.assertTrue(any("self-change gate" in n for n in notes), notes)
        self.assertFalse([r for r in rows if r[0] == "land" and r[1] == "self"], rows)

    def test_an_unreviewed_lane_gets_the_review_as_a_note_not_a_row(self):
        """The review hold is one the builder cannot clear (the lane pilot or accept --audit clears it), so it is a note,
        not a row: a builder that fixes each row must not be sent to fix a review it cannot give."""
        tid = self.lane(6, "f6.txt", when=OLD, reviewed=False)
        self.record_clean_run(tid)
        rows = self.preflight(tid)
        self.assertNotIn(("land", "review"), [(s, k) for s, k, _ in rows], rows)

    def test_preflight_logs_no_scan_event_when_the_term_list_is_unreadable(self):
        """The land's private check logs private_scan_failed when it holds a lane; a read holds it too but logs nothing."""
        tid = self.lane(1, "f1.txt", when=OLD)
        self.record_clean_run(tid)
        before = self.state_digest()
        with mock.patch.object(c, "private_list", return_value=([], "unreadable")):
            rows = self.preflight(tid)
        after = self.state_digest()
        changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k)
                         and os.path.basename(k) not in DERIVED)
        self.assertEqual(changed, [], "a preflight with an unreadable term list logs no scan event")
        self.assertIn(("land", "scan"), [(s, k) for s, k, _ in rows], rows)

    def test_an_andon_line_with_an_escape_sequence_prints_no_control_character(self):
        tid = self.lane(1, "f1.txt", when=OLD)
        self.record_clean_run(tid)
        with open(os.path.join(self.tmp, "lane1", "ANDON.md"), "w", encoding="utf-8") as f:
            f.write("\x1b]0;owned\x07 question?\n")
        rows = self.preflight(tid)
        text = " ".join(r for _, _, r in rows)
        self.assertIn("question?", text, rows)
        self.assertFalse([ch for ch in text if ord(ch) < 32 or ord(ch) == 127], rows)

    def test_a_git_that_cannot_run_is_not_read_as_no_branch(self):
        tid = self.lane(1, "f1.txt", when=OLD)
        self.record_clean_run(tid)
        timed_out = subprocess.CompletedProcess(["git"], 124, "", "timed out after 2 s")
        with mock.patch.object(train, "_lane_tip_proc", return_value=timed_out):
            rows = self.preflight(tid)
        kinds = [(s, k) for s, k, _ in rows]
        self.assertIn(("land", "git-failed"), kinds, rows)
        self.assertNotIn(("land", "no-branch"), kinds, rows)

    def test_a_dirty_lane_under_no_check_is_a_note_since_accept_refuses_nothing(self):
        tid = self.lane(8, "f8.txt", when=OLD)
        self.record_clean_run(tid)
        with open(os.path.join(self.tmp, "lane8", "scratch.txt"), "w", encoding="utf-8") as f:
            f.write("uncommitted\n")  # the lane is dirty; accept --no-check says not queued and stamps nothing
        rows, notes = lanes.preflight(self.p, self.brief(tid), self.repo, types.SimpleNamespace(no_check=True, json=False))
        self.assertFalse([r for r in rows if r[1] == "dirty"], rows)
        self.assertTrue(any("not queue" in n for n in notes), notes)
        self.assertEqual(self.real_refusal(tid, no_check=True), "", "accept --no-check on a dirty lane refuses nothing")

    def test_accept_names_every_cheap_refusal_in_one_run_before_any_criterion(self):  # T-12244 step 1
        """A lane with a scope miss, an unsettled follow-up and an uncommitted file gets ONE accept refusal naming all
        three, and no criterion runs: the lead learned them one accept run at a time before."""
        tid = self.lane(3, "f3.txt", when=OLD)
        self.record_clean_run(tid)
        b = self.brief(tid)
        b.meta["scope"] = ["other.txt"]
        b.set_section("Follow-ups captured", "- [ ] tidy the helper (f-0123abcd capture)")
        c.save_brief(self.p, b)
        with open(os.path.join(self.tmp, "lane3", "scratch.txt"), "w", encoding="utf-8") as f:
            f.write("uncommitted\n")
        with mock.patch.object(train, "_criteria_red", side_effect=AssertionError("a criterion ran")):
            msg = self.real_refusal(tid)
        self.assertIn("Nothing filed yet: accept files 1 open follow-up(s)", msg, msg)  # a refusal files nothing
        self.assertIn("edited outside scope", msg, msg)
        self.assertIn("uncommitted or ignored changes", msg, msg)
        from sampo import triggers
        self.assertEqual(len([x for x in triggers.follow_items(self.brief(tid)) if triggers._is_open(x)]), 1,
                         "the refused accept left the follow-up open: no task was filed")

    CMD = "python3 plugin/tests/run.py test_lane3"  # the criterion: runs plugin/tests/test_lane3.py

    def _with_cmd(self, tid, cmd=CMD, scope=("other.txt",)):
        """The lane's brief with its scope set and its one verify command as cmd (the saved brief is read again)."""
        b = self.brief(tid)
        b.meta["scope"] = list(scope)
        c.save_brief(self.p, b)
        return b

    def test_an_added_test_file_the_criterion_runs_is_waived_and_named(self):  # T-12244 review: named with its line count
        tid = self.lane(3, "plugin/tests/test_lane3.py", text="a\nb\nc\n", when=OLD)
        lane = os.path.join(self.tmp, "lane3")
        b = self._with_cmd(tid)
        with mock.patch.object(type(b), "verify_cmds", return_value=[(1, self.CMD)]):
            waived = lanes.waived_tests(self.brief(tid), self.repo, lane, ["plugin/tests/test_lane3.py"],
                                        snapshot=c.worktree_tree(lane))
            self.assertEqual(waived, [("plugin/tests/test_lane3.py", 3)], waived)
            settled, lines = lanes.settle_mechanical(self.p, self.brief(tid), self.repo, lane, [], waived)
        self.assertTrue(any("plugin/tests/test_lane3.py" in ln and "(3 lines)" in ln for ln in lines), lines)
        self.assertIn("scope: plugin/tests/test_lane3.py", c.find_brief(self.p, tid).render(), "the reason is logged")
        self.assertEqual(settled.id, tid)

    def test_preflight_names_a_waiver_even_with_a_short_scope_label(self):
        tid = self.lane(3, "plugin/tests/test_lane3.py", text="pass\n", when=OLD)
        b = self._with_cmd(tid)
        # The first script is in a different folder. The test needs the added-file waiver.
        command = "python3 tools/check.py && " + self.CMD
        with mock.patch.object(type(b), "verify_cmds", return_value=[(1, command)]):
            lane = os.path.join(self.tmp, "lane3")
            keys, waived = lanes.settle_plan(self.p, b, self.repo, lane, snapshot=c.worktree_tree(lane))
            self.assertEqual(waived, [("plugin/tests/test_lane3.py", 1)])
            rows, notes = lanes.preflight(self.p, b, self.repo, types.SimpleNamespace(no_check=False))
        self.assertNotIn("edited outside scope", gap_text(rows))
        self.assertTrue(any("waives the scope of plugin/tests/test_lane3.py" in n for n in notes), notes)

    def test_waiver_and_close_read_reviewed_companion_lines(self):
        tid = self.lane(3, "plugin/tests/test_lane3.py", text="pass\n", when=OLD)
        b = self._with_cmd(tid, scope=("ours.py",))
        path = b.meta["lane"]
        rel = "plugin/tests/test_lane3.py"
        command = "python3 tools/check.py && " + self.CMD
        for name in ("CHANGELOG.md", "MASTER.md", "docs/map/modules.md"):
            with self.subTest(name=name), mock.patch.object(type(b), "verify_cmds", return_value=[(1, command)]):
                f = os.path.join(path, name)
                os.makedirs(os.path.dirname(f), exist_ok=True)
                old = self.git("show", "HEAD:" + name, cwd=path)
                own = (old + "\n" if old else "") + f"- ours.py ({tid})\n"
                stray = own + "- other.py (T-9999)\n"

                def put(text):
                    with open(f, "w", encoding="utf-8") as fh:
                        fh.write(text)

                put(own)
                clean = c.worktree_tree(path)
                put(stray)
                bad = c.worktree_tree(path)
                self.assertTrue(clean and bad and clean != bad)
                try:
                    for tree, disk, expected in ((bad, own, []), (clean, stray, [(rel, 1)])):
                        with self.subTest(tree=tree):
                            put(disk)
                            plan = lanes.settle_plan(self.p, b, self.repo, path, snapshot=tree)
                            close = train._close_refusals(self.p, b, path, snapshot=tree)
                            scope = [g for g in close if g.startswith("edited outside scope")]
                            self.assertEqual(len(scope), 1, close)
                            self.assertEqual(name in scope[0], tree == bad, scope)
                            self.assertEqual(plan[1], expected)
                            self.assertEqual(bool(lanes.settled_gaps(scope, [], [(rel, 1)])), tree == bad)
                finally:
                    if old:
                        put(old + "\n")
                    else:
                        os.remove(f)

    def test_only_the_complete_set_of_reviewed_files_can_clear_a_scope_refusal(self):
        tid = self.lane(3, "plugin/tests/test_lane3.py", when=OLD)
        b = self._with_cmd(tid)
        paths = [f"plugin/tests/test_file{i}.py" for i in range(10)]
        gaps = cli._scope_gaps(self.p, b, dict.fromkeys(paths, ""))
        self.assertTrue(gaps)
        waived = [(f, 1) for f in paths]
        self.assertEqual(lanes.settled_gaps(gaps, [], waived[:-1]), gaps)
        self.assertEqual(lanes.settled_gaps(gaps, [], waived + [("extra.py", 1)]), gaps)
        self.assertEqual(lanes.settled_gaps(gaps, [], waived[::-1]), [])
        other = ["a separate refusal mentioning edited outside scope", "contains follow-up(s) captured"]
        follow = "1 follow-up(s) captured on T-0001 are unsettled (f-1234abcd)"
        self.assertEqual(lanes.settled_gaps(other + [follow], ["1234abcd"], waived), other)

    def test_waiver_needs_proof_of_absence_and_counts_only_reviewed_lines(self):
        rel = "plugin/tests/test_lane3.py"
        tid = self.lane(3, rel, text="one\ntwo\n", when=OLD)
        b = self._with_cmd(tid)
        path = b.meta["lane"]
        tree = c.worktree_tree(path)
        self.assertTrue(tree)
        with open(os.path.join(path, rel), "w", encoding="utf-8") as f:
            f.write("only one\n")
        git = c._git

        def timeout(root, *args, **kwargs):
            if root == path and "ls-tree" in args and args[-1] == rel:
                return subprocess.CompletedProcess(args, 124, "", "") if kwargs.get("proc") else kwargs.get("fail", "")
            return git(root, *args, **kwargs)

        def settle():
            return lanes.settle_plan(self.p, b, self.repo, path, snapshot=tree)[1]

        command = "python3 tools/check.py && " + self.CMD
        with mock.patch.object(type(b), "verify_cmds", return_value=[(1, command)]):
            with self.subTest("base timeout"), mock.patch.object(c, "_git", side_effect=timeout):
                self.assertEqual(settle(), [])
            self.assertEqual(settle(), [(rel, 2)])
            self.assertEqual(lanes.waived_tests(b, self.repo, path, [rel], snapshot="a" * 40), [])

    def test_scope_waiver_sees_the_outside_edit_even_if_it_temporarily_disappears(self):
        tid = self.lane(3, "plugin/tests/test_lane3.py", text="pass\n", when=OLD)
        b = self._with_cmd(tid)
        lane = os.path.join(self.tmp, "lane3")
        extra = os.path.join(lane, "outside.py")
        parked = os.path.join(self.tmp, "outside.py")
        with open(extra, "w", encoding="utf-8") as f:
            f.write("unrelated = True\n")
        settle = lanes.settle_plan

        def during_waiver(*args, **kwargs):
            os.rename(extra, parked)
            try:
                return settle(*args, **kwargs)
            finally:
                os.rename(parked, extra)

        with mock.patch.object(type(b), "verify_cmds", return_value=[(1, "python3 tools/check.py && " + self.CMD)]), \
                mock.patch.object(lanes, "settle_plan", side_effect=during_waiver) as read, \
                mock.patch.object(train, "_criteria_red", side_effect=AssertionError("a criterion ran")):
            # Only the added test qualifies for a waiver. Both readers saw the extra file.
            preview = gap_text(self.preflight(tid))
            refused = refused_gaps(self.real_refusal(tid))
        self.assertEqual(read.call_count, 2)
        self.assertIn("edited outside scope", preview)
        self.assertIn("outside.py", preview)
        self.assertIn("edited outside scope", refused)
        self.assertIn("outside.py", refused)

    def test_scope_waiver_cannot_substitute_a_different_checkout_or_a_missing_tree(self):
        tid = self.lane(3, "plugin/tests/test_lane3.py", when=OLD)
        lane = os.path.join(self.tmp, "lane3")
        b = self._with_cmd(tid)
        snapshot = c.worktree_tree(lane)
        self.assertTrue(snapshot)
        with mock.patch.object(cli, "_task_view", side_effect=AssertionError("wrong input")):
            self.assertEqual(lanes.settle_plan(self.p, b, self.repo, lane, snapshot="")[1], [])
            with mock.patch.object(c, "find_project", return_value=None):
                self.assertEqual(lanes.settle_plan(self.p, b, self.repo, lane, snapshot=snapshot)[1], [])

    def test_a_same_named_test_in_another_folder_is_refused(self):  # only plugin/tests/<name> is a test module the run names
        tid = self.lane(3, "plugin/lib/test_lane3.py", when=OLD)
        b = self._with_cmd(tid)
        with mock.patch.object(type(b), "verify_cmds", return_value=[(1, self.CMD)]):
            lane = os.path.join(self.tmp, "lane3")
            keys, waived = lanes.settle_plan(self.p, self.brief(tid), self.repo, lane, snapshot=c.worktree_tree(lane))
            _acc, close, _tier = lanes.accept_gaps(self.p, self.brief(tid), self.repo, os.path.join(self.tmp, "lane3"))
        self.assertEqual(waived, [], "a file of that name outside the test folder is not waived")
        self.assertTrue(any("edited outside scope" in g for g in lanes.settled_gaps(close, keys, waived)), close)

    def _waiver_after_catching_up(self, trunk_has_test):
        rel = "plugin/tests/test_lane3.py"
        tid = self.lane(3, "ours.txt", when=OLD)
        b = self._with_cmd(tid, scope=("ours.txt",))
        lane = b.meta["lane"]

        def commit(root, name, text):
            file = os.path.join(root, name)
            os.makedirs(os.path.dirname(file), exist_ok=True)
            with open(file, "w", encoding="utf-8") as f:
                f.write(text)
            subprocess.run(["git", "-C", root, "add", name], check=True)
            subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                            "commit", "-qm", "change"], check=True)

        commit(self.repo, rel if trunk_has_test else "other.txt", "assert check()\n")
        trunk = self.git("rev-parse", "HEAD")
        subprocess.run(["git", "-C", lane, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                        "merge", "-q", "--no-edit", trunk], check=True)
        commit(lane, rel, "pass\n")
        tree = c.worktree_tree(lane)
        self.assertTrue(tree)
        self.assertNotEqual(c.task_base(self.repo, b), trunk)
        self.assertEqual(c.lane_base(lane, b, own=True, snapshot=tree), trunk)
        command = "python3 tools/check.py && " + self.CMD
        with mock.patch.object(type(b), "verify_cmds", return_value=[(1, command)]):
            keys, waived = lanes.settle_plan(self.p, b, self.repo, lane, snapshot=tree)
            close = train._close_refusals(self.p, b, lane, snapshot=tree)
            scope = [g for g in close if g.startswith("edited outside scope")]
            self.assertEqual(len(scope), 1, close)
            self.assertIn(rel, scope[0])
            return waived, lanes.settled_gaps(scope, keys, waived)

    def test_an_edit_to_a_test_inherited_from_trunk_is_not_an_addition(self):
        waived, remaining = self._waiver_after_catching_up(True)
        self.assertEqual(waived, [])
        self.assertTrue(remaining)

    def test_a_test_added_by_the_lane_after_merging_trunk_still_qualifies(self):
        waived, remaining = self._waiver_after_catching_up(False)
        self.assertEqual(waived, [("plugin/tests/test_lane3.py", 1)])
        self.assertEqual(remaining, [])

    def test_an_edited_existing_test_file_is_never_waived(self):  # the base holds it: an edit, however small
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "test_lane3.py"), "w", encoding="utf-8") as f:
            f.write("old\n")
        subprocess.run(["git", "-C", self.repo, "add", "plugin/tests/test_lane3.py"], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm",
                        "base test"], check=True)
        tid = self.lane(3, "plugin/tests/test_lane3.py", text="edited\n", when=OLD)
        lane = os.path.join(self.tmp, "lane3")
        b = self._with_cmd(tid)
        with mock.patch.object(type(b), "verify_cmds", return_value=[(1, self.CMD)]):
            waived = lanes.waived_tests(self.brief(tid), self.repo, lane, ["plugin/tests/test_lane3.py"],
                                        snapshot=c.worktree_tree(lane))
        self.assertEqual(waived, [], "an edit of an existing test file is not waived: it stays refused with the widen-scope line")

    def test_a_scope_edit_outside_the_criteria_tests_is_still_refused(self):
        tid = self.lane(3, "f3.txt", when=OLD)
        b = self._with_cmd(tid)
        with mock.patch.object(type(b), "verify_cmds", return_value=[(1, self.CMD)]):
            lane = os.path.join(self.tmp, "lane3")
            keys, waived = lanes.settle_plan(self.p, self.brief(tid), self.repo, lane, snapshot=c.worktree_tree(lane))
        self.assertEqual(waived, [], "a scope miss that no criteria test explains is no waiver")
        self.assertEqual(keys, [], "no follow-up here")

    def test_T12244_a_settle_files_from_the_brief_read_under_the_lock(self):  # review: a stale copy must not undo a write
        tid = self.lane(3, "f3.txt", when=OLD)
        b = self.brief(tid)
        b.set_section("Follow-ups captured", "- [ ] tidy the helper (f-0123abcd capture)")
        c.save_brief(self.p, b)
        stale = self.brief(tid)  # accept's read, taken before its criteria run
        lane = os.path.join(self.tmp, "lane3")
        keys, waived = lanes.settle_plan(self.p, stale, self.repo, lane, snapshot=c.worktree_tree(lane))
        self.assertEqual(keys, ["0123abcd"])
        from sampo import triggers
        other = self.brief(tid)  # another process meanwhile records a stamp, and files the follow-up
        other.meta["stamp"] = "recorded meanwhile"
        c.save_brief(self.p, other)
        with c.lock(self.p.dir):
            triggers.drain_follow_ups(self.p, self.brief(tid), keys)
        _, lines = lanes.settle_mechanical(self.p, stale, self.repo, lane, keys, waived)
        self.assertTrue(any("filed 0 open follow-up(s)" in ln for ln in lines), lines)
        self.assertEqual(c.find_brief(self.p, tid).meta.get("stamp"), "recorded meanwhile", "the stamp survives the settle")

    def test_a_map_line_over_the_cap_is_refused_with_the_shortened_line(self):  # T-12244 step 3
        head = "### plugin/lib modules\n"
        long_line = "- `fmfoo` (the module: " + "x" * 200 + " — its detail)\n"
        with tempfile.TemporaryDirectory() as main, tempfile.TemporaryDirectory() as lane:
            with open(os.path.join(main, "MASTER.md"), "w", encoding="utf-8") as f:
                f.write(head)
            with open(os.path.join(lane, "MASTER.md"), "w", encoding="utf-8") as f:
                f.write(head + long_line)
            gaps = lanes._map_line_gaps(lane, main)
            self.assertEqual(len(gaps), 1, gaps)
            self.assertIn("MASTER.md:2 is a", gaps[0])
            short = lanes.shorten_map_line(long_line.rstrip("\n"))
            self.assertLessEqual(len(short.encode("utf-8")), c.MAP_LINE_MAX)
            self.assertIn(f"shorten it to `{short}`", gaps[0])
            with open(os.path.join(main, "MASTER.md"), "w", encoding="utf-8") as f:
                f.write(head + long_line)  # the trunk already has the line: it is the base's, not the lane's
            self.assertEqual(lanes._map_line_gaps(lane, main), [])

    def test_the_verb_prints_one_line_per_refusal_and_exits_1(self):
        tid = self.lane(3, "f3.txt", when=OLD)
        self.record_clean_run(tid)
        b = self.brief(tid)
        b.meta["scope"] = ["other.txt"]
        c.save_brief(self.p, b)
        r = self.fm("lane", "preflight", tid, check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("close refuses", r.stdout)

    def test_the_builder_brief_tells_builders_to_run_preflight_before_they_return(self):  # step 3
        with open(os.path.join(c.PLUGIN_ROOT, "agents", "builder.md"), encoding="utf-8") as f:
            text = f.read()
        line = next((ln for ln in text.splitlines() if "sampo lane preflight" in ln), "")
        self.assertTrue(line, "the builder brief names sampo lane preflight")
        self.assertIn("Before you return", line)

    def test_a_builder_runs_it_from_its_own_lane_with_no_id(self):  # the lane guard lets a read through
        tid = self.lane(3, "f3.txt", when=OLD)
        self.record_clean_run(tid)
        b = self.brief(tid)
        b.meta["scope"] = ["other.txt"]
        c.save_brief(self.p, b)
        r = self.fm("lane", "preflight", cwd=os.path.join(self.tmp, "lane3"), check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("close refuses", r.stdout)

    def test_a_run_from_a_lane_ignores_an_open_task_that_has_no_lane(self):  # T-10644 review: "" was the lane's folder
        tid = self.lane(3, "f3.txt", when=OLD)
        self.record_clean_run(tid)
        b = self.brief(tid)
        b.meta["scope"] = ["other.txt"]  # a scope gap, so there is a refusal to print
        c.save_brief(self.p, b)
        self.fm("task", "new", "Unlaned work", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        r = self.fm("lane", "preflight", cwd=os.path.join(self.tmp, "lane3"), check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("UsageError", r.stderr)
        self.assertIn("close refuses", r.stdout)

    def test_the_verb_exits_0_on_a_clean_lane(self):
        tid = self.lane(1, "f1.txt", when=OLD)
        self.record_clean_run(tid)
        r = self.fm("lane", "preflight", tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


OLD = "2026-01-01T00:00:00"  # a lane quiet this long counts as finished (core.finished_lanes)


if __name__ == "__main__":
    unittest.main()
