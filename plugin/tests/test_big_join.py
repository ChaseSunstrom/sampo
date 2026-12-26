"""TREE 2.3: the runner joins a big task's finished children and closes the parent by itself, off by default."""
# map-links: plugin/lib/sampo/bigjoin.py plugin/lib/sampo/big.py plugin/lib/sampo/serve.py plugin/lib/sampo/train.py
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
from unittest import mock

from helpers import after
import test_big_plan as plan
import test_lane_train as trains

from sampo import big, bigjoin, cli, core as c, hitl, lanes, serve


class Base(trains.AffectedBase):
    make = plan.Base.make
    plan = plan.Base.plan

    def setUp(self):
        super().setUp()
        self.log = Path(self.tmp) / "integration"
        (Path(self.repo) / "pair.sh").write_text(
            f'git rev-parse HEAD >> "{self.log}"\ntest -f test_a.py && test -f test_b.py\n')
        (Path(self.repo) / "CHANGELOG.md").write_text("# Changes\n\n## Unreleased\n\n")
        self.git("add", "pair.sh", "CHANGELOG.md")
        self.git("commit", "-qm", "integration contract")
        self.head = self.git("rev-parse", "HEAD")
        self.bin = Path(self.tmp) / "bin"
        self.bin.mkdir()
        self.uhome = Path(self.tmp) / "uhome"
        self.uhome.mkdir()
        self.stub("claude", "exit 0\n")
        self.assertFalse(bigjoin.on(self.p), "off by default")
        self.fm("autonomy", "full")  # an XL waits for the owner's yes otherwise
        self.fm("big", "join", "on")

    def stub(self, name, body):
        path = self.bin / name
        path.write_text("#!/usr/bin/env bash\n" + body)
        path.chmod(0o755)

    def split(self, *names, after=""):
        """An expanded big task with one child per name, each writing test_NAME.py."""
        self.tid = self.make(acs=len(names))
        blocks = [f"[{name}] Test {name}\ntier: S\nfiles: test_{name}.py, mod_{name}.py\ncovers: {i}\n"
                  + (f"after: {after}\n" if after and name != after else "") +
                  f"criterion: defines tests :: grep -q 'class ' test_{name}.py\nstep: add test_{name}.py\n"
                  for i, name in enumerate(names, 1)]
        self.plan(self.tid, plan.breakdown(*blocks), integration="criterion: both actions work :: sh pair.sh\n")
        self.fm("big", "expand", self.tid)
        self.fm("lane", "max", "4")
        self.branch = f"big/{self.tid}"
        self.kids = [i for _, (i, _) in sorted(big._children(c.find_brief(self.p, self.tid)).items())]

    def build(self, name, kid, red=False, reviewed=True, checked=True):
        """The child's lane as a builder leaves it: one commit, reviewed and checked at its tip."""
        folder = Path(self.tmp) / kid
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", f"foreman/{kid}", folder, self.branch],
                       check=True)
        self.fm("lane", "start", kid, cwd=str(folder))
        body = trains.OK.format(name.upper())
        if red:
            body = body.replace("pass", "self.fail('red')")
        (folder / f"test_{name}.py").write_text(body)
        self.git("add", f"test_{name}.py", cwd=str(folder))
        self.git("commit", "-qm", f"exercise {name} ({kid})", cwd=str(folder))
        self._stamp_tip(kid, str(folder), reviewed=reviewed, checked=checked)
        return folder

    def wave(self, **kw):
        self.split("a", "b")
        self.fm("big", "run", self.tid, "--json")
        return [self.build(name, kid, **(kw if name == "b" else {})) for name, kid in zip("ab", self.kids)]

    def runner(self, *args, env=None, timeout=60):
        return self.fm("run", *args, check=False, timeout=timeout, env={
            "HOME": str(self.uhome), "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
            "FM_POSTMERGE_CMD": "sh suite.sh", **(env or {})})

    def merges(self):
        return [s for s in self.git("log", "--first-parent", "--format=%s", f"{self.head}..HEAD").splitlines()
                if s.startswith(f"Merge {self.tid}:")]


class Joins(Base):
    def test_wave_joined_and_closed_once_by_the_runner(self):
        """test_big_land's test_wave_train_then_verified_close_once, without its two typed commands."""
        self.wave()
        result = self.runner()
        said = result.stdout + result.stderr
        merge = self.git("rev-parse", "HEAD")
        self.assertNotEqual(merge, self.head, said)
        tip = self.git("rev-parse", self.branch)
        self.assertEqual(self.git("show", "-s", "--format=%P").split(), [self.head, tip], said)
        self.assertEqual(self.gate_args(), ["test_doctor test_rename_aliases test_a test_b"])
        self.assertEqual([e["data"]["children"] for e in c.ledger_events(self.p, ("big_train",))], [self.kids])
        self.assertEqual(lanes.pm_records(self.p)[merge]["state"], "green")
        self.assertEqual(self.meta(self.tid)["big_closed"], merge)
        self.assertEqual(self.log.read_text().splitlines(), [tip])
        self.assertEqual(self.git("show", "HEAD:CHANGELOG.md").count(f"({self.tid})"), 1)
        self.runner()
        self.assertEqual(self.git("rev-parse", "HEAD"), merge, "a second run finds nothing to join")

    def test_the_switch_is_off_by_default_and_without_the_owners_yes_nothing_moves(self):
        self.wave()
        for words in (("big", "join", "off"), ("autonomy", "standard")):
            with self.subTest(words=words):
                self.fm("big", "join", "on")
                self.fm(*words)
                self.runner()
                self.assertEqual(self.git("rev-parse", "HEAD", self.branch).split(), [self.head, self.head])


class Typed(Base):
    def join(self, **env):
        r = self.fm("big", "join", self.tid, check=False, env={"FM_POSTMERGE_CMD": "sh suite.sh", **env})
        return r.stdout + r.stderr

    def first_line(self):
        return self.fm("big", "status", self.tid).stdout.splitlines()[0]

    def suite_runs(self):
        return len(Path(self.suite).read_text().splitlines()) if os.path.exists(self.suite) else 0

    def untouched(self):
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)
        self.assertNotIn("big_closed", self.meta(self.tid))

    def rec(self):
        return json.loads((Path(self.p.dir) / bigjoin.STATE).read_text())[self.tid]

    def script(self, name, body):
        path = Path(self.tmp) / name
        path.write_text(body)
        return f"sh {path}"


class Holds(Typed):
    """What keeps a tree open, each written down and tried again only when something changed."""

    def test_a_missing_check_is_asked_for_in_live_mode_too_and_a_missing_review_holds(self):
        self.wave(checked=False)
        self.fm("lane", "mode", "live")
        b = c.find_brief(self.p, self.kids[0])
        tip = b.meta.pop("accepted_tip")
        b.meta["returned_tip"] = tip
        c.save_brief(self.p, b)
        said = self.join(FOREMAN_NO_BACKGROUND="", SAMPO_LANE_PILOT="off")  # b's check is asked for, passes, and b joins
        self.assertIn("test_b.py", self.git("ls-tree", "--name-only", self.branch), said)
        self.assertEqual(self.meta(self.kids[1])["check_state"], "green")
        self.assertNotIn("test_a.py", self.git("ls-tree", "--name-only", self.branch), "live mode never joins an unreviewed child")
        self.assertIn(self.kids[0], self.first_line())
        self.assertIn("not reviewed", self.first_line())
        self.untouched()
        self._stamp_tip(self.kids[0], None, reviewed=True, checked=True)
        self.assertIn("closed", self.join())
        self.assertEqual(len(self.merges()), 1)

    def test_a_check_that_stays_red_never_joins_in_live_mode(self):
        self.wave(checked=False, red=True)
        self.fm("lane", "mode", "live")
        said = self.join(FOREMAN_NO_BACKGROUND="", SAMPO_LANE_PILOT="off")
        self.assertNotIn("test_b.py", self.git("ls-tree", "--name-only", self.branch), said)
        self.assertIn(self.kids[1], self.first_line())
        self.untouched()

    def test_a_refusal_is_written_down_and_tried_again_only_when_something_changed(self):
        folder = self.wave(red=True)[1]
        self.join()
        self.assertIn("test_a.py", self.git("ls-tree", "--name-only", self.branch))
        self.assertIn(self.kids[1], self.first_line())
        self.assertIn("big join: join refused", c.find_brief(self.p, self.tid).section("Log"))
        runs = self.suite_runs()
        self.join()
        self.assertEqual(self.suite_runs(), runs, "nothing changed, so no gate ran again")
        (folder / "test_b.py").write_text(trains.OK.format("B"))
        self.git("commit", "-qam", f"repair b ({self.kids[1]})", cwd=str(folder))
        self._stamp_tip(self.kids[1], str(folder), reviewed=True, checked=True)
        self.assertIn("closed", self.join())
        self.assertEqual(len(self.merges()), 1)

    def test_no_child_joins_while_a_sibling_is_being_built(self):
        self.wave(reviewed=False)
        said = self.join()
        self.assertIn(self.kids[1], said)
        self.assertEqual(self.git("rev-parse", self.branch), self.head)
        self.untouched()

    def test_a_child_closed_without_joining_is_named_not_taken_for_finished(self):
        self.wave()
        b = c.find_brief(self.p, self.kids[1])
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        self.join()
        self.assertIn(f"{self.kids[1]} [b] Test b: it is closed, but its work is not on", self.first_line())
        self.untouched()

    def test_unsaved_changes_in_the_main_checkout_are_named_and_left_alone(self):
        self.wave()
        (Path(self.repo) / "pair.sh").write_text("mine\n")
        self.assertIn("unsaved changes", self.join())
        self.assertIn("stuck: unsaved changes", self.first_line())
        self.assertEqual(self.git("rev-parse", self.branch), self.head)
        self.assertEqual((Path(self.repo) / "pair.sh").read_text(), "mine\n")
        self.git("checkout", "--", "pair.sh")
        self.assertIn("closed", self.join())

    def test_a_dropped_child_keeps_the_parent_open_until_a_later_one_lands_for_its_criterion(self):
        self.split("a", "b")
        self.fm("big", "run", self.tid, "--json")
        self.build("a", self.kids[0])
        self.fm("task", "drop", self.kids[1], "gave up")
        said = self.join()
        self.assertIn("test_a.py", self.git("ls-tree", "--name-only", self.branch))
        self.assertIn(f"missing: {self.kids[1]} [b]", said)
        self.assertIn(self.kids[1], self.first_line())
        self.assertIn("criterion 2", self.first_line())
        self.untouched()
        text = c.find_brief(self.p, self.tid).section("Breakdown").replace("[b] Test b", "[d] Test b again")
        self.fm("task", "set", self.tid, "--section", "Breakdown", "--text", text)
        self.fm("big", "expand", self.tid)
        self.fm("big", "run", self.tid, "--json")
        again = big._children(c.find_brief(self.p, self.tid))["d"][0]
        self.build("b", again)
        self.assertIn("closed", self.join())
        self.assertEqual(len(self.merges()), 1)


REVIEWER = """import fcntl, json, os, subprocess, sys
from sampo import core as c
tid, log = sys.argv[3], {log!r}
turn = open(log + ".lock", "w")  # one review of a lane at a time, and one of a commit, as the real pilot: the run and the join both ask
fcntl.flock(turn, fcntl.LOCK_EX)
p = c.find_project({repo!r})
b = c.find_brief(p, tid)
def git(*a):
    return subprocess.run(["git", "-C", b.meta["lane"], *a], capture_output=True, text=True, check=True).stdout.strip()
tip = git("rev-parse", "HEAD")
good = "# read twice" in open(os.path.join(b.meta["lane"], b.meta["scope"][0])).read()
if b.meta.get("pilot_tip") == tip and b.meta.get("pilot_outcome") in ("accepted", "changes"):
    print(json.dumps({{"tid": tid, "outcome": b.meta["pilot_outcome"], "rounds": 0, "why": "reviewed at this commit already"}}))
    sys.exit()
with open(log, "a") as f:
    f.write(f"{{tid}} {{tip}} {{'ok' if good else 'changes'}}\\n")
for k in c.ASKED_KEYS:
    b.meta.pop(k, None)
if good:
    b.meta.update(accepted_tip=tip, reviewed_tip=tip, pilot_tip=tip, pilot_outcome="accepted")
else:
    b.meta.update(pilot_tip=tip, pilot_outcome="changes", changes_asked="lane-pilot", changes_asked_at=c.now(),
                  changes_asked_tree=git("rev-parse", "HEAD^{{tree}}")[:12])
c.save_brief(p, b)
print(json.dumps({{"tid": tid, "outcome": "accepted" if good else "changes", "rounds": 1, "why": "" if good else "read it twice"}}))
"""


class PieceLane(Base):
    def test_a_lane_for_a_piece_starts_on_the_parents_branch_and_waits_for_its_sibling(self):
        self.split("a", "b", after="a")
        big.branch(self.p, c.find_brief(self.p, self.tid))
        (Path(self.repo) / "later.txt").write_text("trunk moved\n")
        self.git("add", "later.txt")
        self.git("commit", "-qm", "trunk moves on")
        waits = self.fm("lane", "new", self.kids[1], check=False)
        self.assertNotEqual(waits.returncode, 0)
        self.assertIn(f"{self.kids[1]} waits on {self.kids[0]}", waits.stderr)
        path = json.loads(self.fm("lane", "new", self.kids[0], "--json").stdout)["path"]
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=path), self.head)
        meta = self.meta(self.kids[0])
        self.assertEqual((meta["lane_cut"], meta["big_base"], meta["base"]), (self.head,) * 3)

    def held(self):
        briefs = c.load_briefs(self.p)
        by = {b.id: b for b in briefs}
        return serve._gate_deps(by[self.kids[1]], by, serve._Gate(self.p, briefs))[0]

    def test_fit_starts_a_piece_only_after_its_sibling_reaches_the_parent(self):
        self.split("a", "b", after="a")
        a, b = self.kids
        self.fm("big", "run", self.tid, "--json")
        self.build("a", a)
        self.fm("big", "join", "off")

        def pick():
            head = serve._next_runnable(self.p, {self.tid, a}, set(), fit=True, preview=True)
            return head and head.id

        self.assertIsNone(pick(), "a lane having finished is insufficient")
        self.fm("lane", "train", a, env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        self.assertNotIn(self.meta(a)["status"], c.CLOSED)
        self.assertEqual(pick(), b)
        with mock.patch.object(big, "_history", side_effect=c.PolicyError("unreadable")):
            self.assertIsNone(pick())
        started = Path(self.tmp) / "started-fit"
        self.stub("claude", f'[ "$FOREMAN_DRIVE_TASK" = {b} ] && git rev-parse HEAD >> "{started}"\nexit 0\n')
        said = self.runner("--fit", "--parallel", "2")
        self.assertTrue(started.exists(), said.stdout + said.stderr)
        # The empty stub leaves the task active. The pool resumes it once, then holds the lane without a close.
        self.assertEqual(started.read_text().splitlines(), [self.git("rev-parse", self.branch)] * 2)
        self.assertEqual(said.stdout.count(f"{b}: resuming in its lane"), 1, said.stdout)
        self.assertIn("0 tasks done", said.stdout)
        self.assertNotIn(self.meta(b)["status"], c.CLOSED)

    def test_a_join_by_hand_frees_the_next_piece_with_the_switch_off_and_the_runner_starts_it(self):
        self.split("a", "b", after="a")
        self.fm("big", "run", self.tid, "--json")
        self.build("a", self.kids[0])
        self.fm("big", "join", "off")
        self.assertEqual(self.held(), [self.kids[0]], "a finished lane is no base for a sibling")
        self.fm("lane", "train", self.kids[0], env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        self.assertEqual(self.held(), [], "it is joined; its own close comes after the parent's")
        started = Path(self.tmp) / "started"
        self.stub("claude", f'[ "$FOREMAN_DRIVE_TASK" = {self.kids[1]} ] && git rev-parse HEAD >> "{started}"\nexit 0\n')
        said = self.runner("--parallel", "2")
        self.assertTrue(started.exists(), said.stdout + said.stderr)
        self.assertEqual(started.read_text().split()[0], self.git("rev-parse", self.branch), "from the parent's branch")

    def test_the_first_piece_gets_a_lane_too_when_a_sibling_waits_for_it_with_the_switch_off(self):
        """Built on trunk it could never be joined, so the piece after it waited for ever (seen in a rehearsal of the first run)."""
        self.split("a", "b", after="a")
        self.fm("big", "join", "off")
        started = Path(self.tmp) / "started"
        self.stub("claude", f'[ "$FOREMAN_DRIVE_TASK" = {self.kids[0]} ] && pwd >> "{started}"\nexit 0\n')
        said = self.runner("--parallel", "2", "--max", "1")
        self.assertTrue(started.exists(), said.stdout + said.stderr)
        self.assertNotIn(os.path.realpath(self.repo), started.read_text().split(), "never in the main checkout")
        self.assertEqual(self.meta(self.kids[0])["lane_cut"], self.git("rev-parse", self.branch))

    def test_a_piece_nobody_waits_for_is_built_as_before_with_the_switch_off(self):
        self.split("a")
        self.fm("big", "join", "off")
        started = Path(self.tmp) / "started"
        self.stub("claude", f'[ "$FOREMAN_DRIVE_TASK" = {self.kids[0]} ] && pwd >> "{started}"\nexit 0\n')
        self.runner("--parallel", "2", "--max", "1")
        self.assertEqual(set(started.read_text().split()), {os.path.realpath(self.repo)})

    def test_a_piece_active_in_the_main_checkout_is_named_and_the_run_ends(self):
        self.split("a", "b", after="a")
        self.fm("big", "run", self.tid, "--json")
        self.build("a", self.kids[0])
        self.fm("lane", "train", self.kids[0], env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        self.fm("big", "join", "off")
        b = c.find_brief(self.p, self.kids[1])
        b.meta["status"] = "active"  # a serial run that died, or a focus by hand
        c.save_brief(self.p, b)
        try:
            said = self.runner(timeout=40).stdout
        except subprocess.TimeoutExpired:
            self.fail("the run picks the piece again and again")
        self.assertIn(f"sampo task set {self.kids[1]} status=planned", said)
        self.assertEqual(said.count("status=planned"), 1, said)
        self.fm("task", "set", self.kids[1], "status=planned")
        self.assertEqual(self.meta(self.kids[1])["status"], "planned", "the way out it names is one")

    def test_a_joined_piece_frees_its_files_only_while_its_lane_stands_where_it_joined(self):
        self.split("a", "b")
        self.fm("big", "run", self.tid, "--json")
        folder = self.build("a", self.kids[0])
        self.fm("lane", "train", self.kids[0], env={"FM_POSTMERGE_CMD": "sh suite.sh"})

        def waits():
            every = c.load_briefs(self.p)
            with mock.patch.object(c, "finished_lanes", return_value=[self.kids[0]]):  # its own rules decide when, not whose files
                return set(serve._unlanded(self.p, every)), serve._still_unlanded(self.p, every, [self.kids[0]])
        self.assertEqual(waits(), (set(), set()))
        (folder / "test_a.py").write_text(trains.OK.format("A") + "# again\n")
        self.git("commit", "-qam", f"exercise a again ({self.kids[0]})", cwd=str(folder))
        self._stamp_tip(self.kids[0], str(folder), reviewed=True, checked=True)
        self.assertEqual(waits(), ({self.kids[0]}, {self.kids[0]}))

    def test_ten_waiting_pieces_do_not_ask_git_the_same_again(self):
        self.split(*"abcdefghijk", after="a")
        self.fm("big", "run", self.tid, "--json")
        self.build("a", self.kids[0])
        self.fm("lane", "train", self.kids[0], env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        real, calls = subprocess.Popen.__init__, []

        def counted(self, args, *rest, **kw):
            calls.append(args[0] if isinstance(args, (list, tuple)) else args)
            return real(self, args, *rest, **kw)

        def pick():
            """One pick's question for each waiting piece, and how many git processes it took."""
            calls.clear()
            briefs = c.load_briefs(self.p)
            by, gate = {b.id: b for b in briefs}, serve._Gate(self.p, briefs)
            with mock.patch.object(subprocess.Popen, "__init__", counted):
                self.assertEqual([serve._gate_deps(by[k], by, gate)[0] for k in self.kids[1:]], [[]] * 10)
                self.assertEqual([serve._serial_deps(self.p, by[k], by, gate.refs) for k in self.kids[1:]], [[]] * 10)
            return calls.count("git")
        first, second = pick(), pick()
        self.assertLessEqual(first, 5, f"git calls: {first} for the first pick, {second} for the next")
        self.assertLessEqual(second, 1, "one look at where the branch stands")

    def test_a_siblings_commit_that_names_a_piece_does_not_free_the_one_that_waits_for_it(self):
        self.split("a", "b", after="a")
        self.fm("big", "run", self.tid, "--json")
        tree = Path(self.tmp) / "tree"
        self.git("worktree", "add", "-q", str(tree), self.branch)
        self.git("commit", "-q", "--allow-empty", "-m", f"prepare the ground ({self.kids[0]})", cwd=str(tree))
        self.assertEqual(self.held(), [self.kids[0]])
        self.assertIsNone(serve._next_runnable(self.p, {self.tid, self.kids[0]}, set(), fit=True, preview=True))

    def test_with_the_switch_off_the_runner_holds_a_piece_the_lane_would_refuse_and_says_what_frees_it(self):
        self.split("a", "b", after="a")
        self.fm("big", "run", self.tid, "--json")
        self.build("a", self.kids[0])
        self.fm("big", "join", "off")
        briefs = c.load_briefs(self.p)
        by = {b.id: b for b in briefs}
        self.assertEqual(serve._gate_deps(by[self.kids[1]], by, serve._Gate(self.p, briefs))[0], [self.kids[0]])
        said = self.runner("--parallel", "2").stdout
        self.assertIn(f"sampo lane train {self.kids[0]}", said)
        self.assertNotIn("no lane", said)


class Proof(Typed):
    """A piece counts as joined on its own record only."""

    def test_a_siblings_commit_that_names_a_piece_does_not_join_it(self):
        (Path(self.repo) / "pair.sh").write_text("test -f test_a.py\n")  # nothing but the record tells that b is missing
        self.git("commit", "-qam", "a looser integration")
        self.head = self.git("rev-parse", "HEAD")
        self.split("a", "b")
        self.fm("big", "run", self.tid, "--json")
        folder = self.build("a", self.kids[0])
        self.git("commit", "-q", "--amend", "-m", f"exercise a, as b needs it ({self.kids[1]})", cwd=str(folder))
        self._stamp_tip(self.kids[0], str(folder), reviewed=True, checked=True)
        b = c.find_brief(self.p, self.kids[1])  # b was never handed out
        for k in ("builder", "lane_cut", "big_base"):
            b.meta.pop(k, None)
        c.save_brief(self.p, b)
        said = self.join()
        self.assertIn("test_a.py", self.git("ls-tree", "--name-only", self.branch), said)
        self.assertIn(self.kids[1], self.first_line())
        self.untouched()

    def test_a_join_whose_record_a_stop_left_out_is_recorded_from_the_pieces_own_commit(self):
        self.wave()
        self.fm("lane", "train", ",".join(self.kids), env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        for kid in self.kids:
            b = c.find_brief(self.p, kid)
            for k in ("lane_stop", "lane_stop_tip"):
                b.meta.pop(k)
            c.save_brief(self.p, b)
        self.assertIn("closed", self.join())
        self.assertEqual(len(self.merges()), 1)

    def test_a_lane_nobody_works_in_holds_back_only_itself_and_says_why(self):
        folder = self.wave()[1]
        shutil.rmtree(folder)
        self.join()
        self.assertIn("test_a.py", self.git("ls-tree", "--name-only", self.branch))
        self.assertIn("its lane folder is missing", self.first_line())
        self.untouched()

    def test_unsaved_changes_in_a_returned_lane_are_named(self):
        folder = self.wave()[1]
        (folder / "test_b.py").write_text("half an edit\n")
        self.join()
        self.assertIn("test_a.py", self.git("ls-tree", "--name-only", self.branch))
        self.assertIn("unsaved changes in its lane", self.first_line())


class Reverted(Typed):
    """A piece whose work was taken back on the parent's branch is not joined there."""

    def setUp(self):
        super().setUp()
        self.folders = self.wave()
        self.fm("lane", "train", ",".join(self.kids), env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        self.merge = self.git("log", "--format=%H", f"--grep=^Merge {self.kids[1]}:", self.branch).split()[0]

    def revert(self, *what):
        tree = str(Path(self.tmp) / "tree")
        self.git("worktree", "add", "-q", tree, self.branch)
        self.git("revert", "--no-edit", *what, cwd=tree)
        self.git("worktree", "remove", tree)  # the train refuses a branch that stands checked out

    def test_it_is_not_joined_the_reason_names_the_revert_until_that_is_undone(self):
        self.revert("-m", "1", self.merge)
        with mock.patch.object(bigjoin, "_type", side_effect=AssertionError("nothing to train or to close")):
            bigjoin.run(self.p, self.tid, say=lambda _: None, auto=False)
        self.assertIn(self.kids[1], self.first_line())
        self.assertIn(f"its work was reverted on {self.branch}", self.first_line())
        self.assertEqual(big._brought(self.p, c.find_brief(self.p, self.tid), self.kids), {self.kids[0]})
        self.revert(self.branch)
        self.assertEqual(big._brought(self.p, c.find_brief(self.p, self.tid), self.kids), set(self.kids))
        self.join()
        self.assertNotIn("reverted", self.first_line())
        self.assertIn("no child's reviewed work", self.first_line(), "commits by hand: the close's own rule")

    def test_a_lane_built_again_on_top_of_the_revert_joins(self):
        self.revert("-m", "1", self.merge)
        folder = str(self.folders[1])
        self.git("commit", "-q", "--allow-empty", "-m", "one more commit brings nothing back", cwd=folder)
        self._stamp_tip(self.kids[1], folder, reviewed=True, checked=True)
        self.join()
        self.assertIn("its work was reverted", self.first_line())
        self.git("merge", "-q", "--no-edit", self.branch, cwd=folder)
        (Path(folder) / "test_b.py").write_text(trains.OK.format("B"))
        self.git("add", "test_b.py", cwd=folder)
        self.git("commit", "-qm", f"exercise b again ({self.kids[1]})", cwd=folder)
        self._stamp_tip(self.kids[1], folder, reviewed=True, checked=True)
        self.join()
        self.assertIn("test_b.py", self.git("ls-tree", "--name-only", self.branch))
        self.assertNotIn("its work was reverted", self.first_line())
        self.assertIn("1 commit(s) on", self.first_line(), "all joined; the revert by hand is the close's own matter")


class Endings(Typed):
    """What a pass that ends early leaves behind: no old pause, no old line, no question that is never asked again."""

    def over(self):
        state = bigjoin._load(self.p)
        (state[self.tid].get("pause") or {})["until"] = 0
        bigjoin._save(self.p, state)

    def settled(self, passes, **times):
        """How often an idle runner starts a join process, each start being one pass of `passes` here."""
        starts = []

        def start(p, args):
            args._join_proc = subprocess.Popen(["true"])
            args._join_proc.wait()
            starts.append(time.monotonic())
            passes(len(starts))
        with mock.patch.multiple(bigjoin, _start=start, POLL_S=0.02, LOOK_S=0.02, **times), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertFalse(bigjoin.settle(self.p, argparse.Namespace(), lambda: False))
        return len(starts)

    def test_a_wait_then_unsaved_changes_starts_no_process_after_process(self):
        self.wave()

        def one(n):
            if n == 2:
                (Path(self.repo) / "pair.sh").write_text("mine\n")
            bigjoin.run(self.p, say=lambda _: None)
        with mock.patch.object(bigjoin, "_type", return_value=("busy", "wait")):
            self.assertEqual(self.settled(one, TICK_S=0.3, WAIT_S=0.1, SETTLE_S=4), 2)
        self.assertNotIn("pause", self.rec())
        self.assertEqual(self.rec()["waits"], 1, "the count stays until something is decided")
        self.assertIn("unsaved changes", self.first_line())

    def test_an_idle_runner_starts_no_two_processes_within_one_tick_whatever_the_records_say(self):
        self.wave()
        with mock.patch.object(bigjoin, "_wake_at", return_value=1.0):
            self.assertLessEqual(self.settled(lambda n: None, TICK_S=0.5, SETTLE_S=1.2), 3)

    def test_an_idle_runner_shows_that_it_lives(self):
        self.wave()
        beats = []
        with mock.patch.object(bigjoin, "BEAT_S", 0.2, create=True), mock.patch.object(bigjoin, "_wake_at", return_value=after(99)), \
                mock.patch.object(serve, "beat", lambda p, name, secs, doing: beats.append((name, doing))):
            self.settled(lambda n: None, SETTLE_S=1)
        self.assertGreaterEqual(len(beats), 3)
        self.assertEqual(beats[0][0], "run")
        self.assertIn(self.tid, beats[0][1])

    def test_no_gate_of_an_unattended_join_or_close_sees_the_wait_setting(self):
        self.wave()
        seen = Path(self.tmp) / "seen"
        self.assertIn("closed", self.join(FM_POSTMERGE_CMD=self.script("see.sh", f'echo "${{{cli.WAIT_ENV}-unset}}" >> "{seen}"\n')))
        self.assertEqual(set(seen.read_text().split()), {"unset"})

    def test_after_five_lost_closes_the_owner_is_told_once_and_only_a_quiet_trunk_is_tried(self):
        self.wave()
        self.fm("lane", "train", ",".join(self.kids), env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        real, closes = serve._fm, []

        def moving(cwd, *words, **kw):
            if words[:2] != ("big", "close"):
                return real(cwd, *words, **kw)
            closes.append(words)
            return subprocess.CompletedProcess(words, 76, "", "sampo: refused: HEAD moved while the gates ran")
        with mock.patch.object(serve, "_fm", moving):
            def one():
                self.over()
                bigjoin.run(self.p, self.tid, say=lambda _: None)
            for n in range(1, 7):
                bigjoin._save(self.p, {**(s := bigjoin._load(self.p)), self.tid: s.get(self.tid) or {}})
                one()
            self.assertEqual(len(closes), 6, "a close that took no time needs no quiet time")
            told = "closes ran their gates and could not land"
            self.assertEqual(c.find_brief(self.p, self.tid).section("Log").count(told), 1)
            self.assertEqual(self.fm("decide", "--review", check=False).stdout.count(told), 1)
            state = bigjoin._load(self.p)
            state[self.tid]["lost"]["took"] = 3600
            bigjoin._save(self.p, state)
            waits = self.rec()["waits"]
            one()
            self.assertEqual(len(closes), 6, "the trunk moved a moment ago")
            self.assertIn("must be quiet for 60 min", self.first_line())
            self.assertEqual(self.rec()["waits"], waits)
            self.assertGreater(self.rec()["pause"]["until"], after(1800))

    def test_a_reviewer_that_could_not_run_is_asked_again_and_not_for_ever(self):
        self.wave()
        b = c.find_brief(self.p, self.kids[1])
        tip = b.meta.pop("accepted_tip")
        b.meta["returned_tip"] = tip
        c.save_brief(self.p, b)
        from sampo import pilotsig
        asked = []

        def verb(p, tid):
            asked.append(tid)
            return {"outcome": "waiting" if len(asked) == 1 else "exception", "rounds": 0, "why": "no model answered"}
        with mock.patch.object(pilotsig, "_off", return_value=False), mock.patch.object(pilotsig, "_verb", verb), \
                mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}):
            for n in range(1, 8):
                bigjoin.run(self.p, self.tid, say=lambda _: None)
                self.assertEqual(len(asked), min(n, 4), "one question a pass, and its turn is no try")
                self.over()
        self.assertIn("test_a.py", self.git("ls-tree", "--name-only", self.branch), "its sibling joins meanwhile")
        self.assertIn("without an answer", self.first_line())

    def test_a_lane_that_moves_during_every_review_is_a_wait_and_is_given_up_after_nine(self):
        folder = self.wave()[1]
        from sampo import pilotsig
        asked = []

        def stamp(tip):
            b = c.find_brief(self.p, self.kids[1])
            b.meta.pop("accepted_tip", None)
            b.meta["returned_tip"] = tip
            c.save_brief(self.p, b)

        def verb(p, tid):
            asked.append(tid)
            if len(asked) > 12:
                raise KeyboardInterrupt("no end")
            self.git("commit", "-q", "--allow-empty", "-m", f"round {len(asked)}", cwd=str(folder))
            stamp(self.git("rev-parse", "HEAD", cwd=str(folder)))
            return {"outcome": "changes", "rounds": 1, "why": "again"}
        stamp(self.git("rev-parse", "HEAD", cwd=str(folder)))
        with mock.patch.object(pilotsig, "_off", return_value=False), mock.patch.object(pilotsig, "_verb", verb), \
                mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}):
            for n in range(1, 12):
                bigjoin.run(self.p, self.tid, say=lambda _: None)
                self.assertEqual(len(asked), min(n, 9), "one a pass, then a pause")
                self.assertEqual("pause" in self.rec(), n <= 9)
                self.over()
        self.assertIn("asked 9 times for this lane, and not again by itself", self.first_line())
        self.assertIn(f"sampo lane accept {self.kids[1]}", self.first_line())

    def test_the_parents_line_is_the_last_passes_and_goes_with_the_switch(self):
        self.wave(reviewed=False)
        self.join()
        self.assertIn(self.kids[1], self.first_line())
        self.fm("autonomy", "standard")
        self.join()
        self.assertIn("its plan waits for the owner's yes", self.first_line())
        with mock.patch.object(bigjoin, "step", side_effect=RuntimeError("no such luck")):
            bigjoin.run(self.p, self.tid, say=lambda _: None, auto=False)
        self.assertIn("no such luck", self.first_line())
        self.assertIn("pause", self.rec())
        self.fm("big", "join", "off")
        self.assertNotIn("can't close yet", self.first_line())
        self.assertNotIn("pause", self.rec())

    def test_the_record_of_a_closed_tree_goes(self):
        self.wave()
        self.assertIn("closed", self.join())
        bigjoin.run(self.p, say=lambda _: None)
        self.assertNotIn(self.tid, bigjoin._load(self.p))


class Waits(Typed):
    """A wait is no verdict; a verdict is not asked for again on the same facts."""

    def test_a_trunk_that_moves_during_every_close_uses_up_no_try(self):
        self.wave()
        moves = self.script("moves.sh", f'git -C "{self.repo}" commit -q --allow-empty -m "another landing"\n')
        untils = []
        for n in range(1, 5):
            self.join(FM_POSTMERGE_CMD=moves)
            rec = self.rec()
            self.assertEqual((rec["waits"], rec["lost"]["n"]), (n, n))
            untils.append(rec["pause"]["until"] - time.time())
        self.assertNotIn("close", self.rec())
        self.assertGreater(untils[3], untils[0] * 3, "the pauses grow")
        self.assertIn("moved while the gates ran", self.first_line())
        self.assertIn("closed", self.join())
        self.assertEqual(len(self.merges()), 1)

    def test_a_capped_first_close_waits_and_a_free_second_one_closes(self):
        self.wave()
        real, calls = serve._fm, []

        def capped(cwd, *words, **kw):
            if words[:2] == ("big", "close"):
                calls.append(words)
                if len(calls) == 1:
                    return subprocess.CompletedProcess(words, cli.WAIT_EXIT, "", "sampo: refused: Full suite held.")
            return real(cwd, *words, **kw)
        with mock.patch.object(serve, "_fm", capped), mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}):
            bigjoin.run(self.p, self.tid, say=lambda _: None)
            self.assertNotIn("close", self.rec())
            bigjoin.run(self.p, self.tid, say=lambda _: None)
            self.assertEqual(len(calls), 1, "it rests until its pause is over")
            state = bigjoin._load(self.p)
            state[self.tid]["pause"]["until"] = 0
            bigjoin._save(self.p, state)
            bigjoin.run(self.p, self.tid, say=lambda _: None)
        self.assertEqual(len(self.merges()), 1)

    def test_the_command_reports_a_wait_only_to_a_caller_that_asks(self):
        self.wave()
        self.fm("lane", "train", ",".join(self.kids), env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        held = c.PolicyError("Full suite held. Wait for the rule to lift.", wait=True)
        for env, code in (({}, 2), ({cli.WAIT_ENV: "1"}, cli.WAIT_EXIT)):
            with self.subTest(env=env), mock.patch.dict(os.environ, env), mock.patch.object(cli, "_admit_suite", side_effect=held), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(self.main("big", "close", self.tid), code)
        self.untouched()

    def main(self, *words):
        here = os.getcwd()
        os.chdir(self.repo)
        try:
            return cli.main(list(words))
        finally:
            os.chdir(here)

    def test_when_the_real_tries_are_used_up_the_parents_line_says_so(self):
        self.wave()
        for n in range(bigjoin.TRUNK_TRIES):
            self.join(FM_POSTMERGE_CMD="false")
            self.git("commit", "-q", "--allow-empty", "-m", f"landing {n}")
        self.assertEqual(self.rec()["close"]["tries"], bigjoin.TRUNK_TRIES)
        self.assertIn("not again by itself", self.first_line())
        said = self.join()
        self.assertNotIn("closed in one merge", said)
        self.assertIn("not again by itself", self.first_line())

    def test_a_refused_merge_commit_is_aborted_and_its_gates_never_run_twice_for_the_same_facts(self):
        self.wave()
        hook = Path(self.repo) / ".git" / "hooks" / "pre-commit"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\n[ -f "$(git rev-parse --git-dir)/MERGE_HEAD" ] && { echo "no merges today" >&2; exit 1; }\nexit 0\n')
        hook.chmod(0o755)
        self.join()
        self.assertIn("the merge was aborted", self.first_line())
        self.assertIn("no merges today", self.first_line())
        self.assertNotEqual(subprocess.run(["git", "-C", self.repo, "rev-parse", "-q", "--verify", "MERGE_HEAD"],
                                           capture_output=True).returncode, 0)
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no"), "")
        self.untouched()
        gates = self.suite_runs()
        self.join()
        self.join()
        self.assertEqual(self.suite_runs(), gates)
        hook.unlink()
        self.git("commit", "-q", "--allow-empty", "-m", "the hook is gone")
        self.assertIn("closed", self.join())
        self.assertEqual(len(self.merges()), 1)


class Stopped(Typed):
    """The pause and the switch are read again before each step that acts."""

    def paused(self):
        c.update_meta(self.p, paused=True)

    def off(self):
        c.update_meta(self.p, big_join=False)

    def between(self, stop):
        """A pass during which `stop` happens while the train runs."""
        self.wave()
        real, typed = bigjoin._type, []

        def watched(p, *words, timeout):
            typed.append(words[:2])
            got = real(p, *words, timeout=timeout)
            stop()
            return got
        with mock.patch.object(bigjoin, "_type", watched):
            bigjoin.run(self.p, self.tid, say=lambda _: None)
        self.assertEqual(typed, [("lane", "train")])
        self.assertTrue(all(self.meta(kid)["lane_stop"].startswith("integrated") for kid in self.kids))
        self.untouched()

    def test_the_switch_taken_back_during_the_train_stops_the_close(self):
        self.between(self.off)

    def test_a_pause_during_the_train_stops_the_close(self):
        self.between(self.paused)

    def test_the_close_asks_again_under_the_merge_lock(self):
        self.wave()
        self.fm("lane", "train", ",".join(self.kids), env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        for stop in (self.off, self.paused):
            def gate(*_, **__):
                stop()
                return 0, ""
            with self.subTest(stop=stop.__name__), mock.patch.object(big, "_in_scratch", gate), \
                    mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}), self.assertRaises(c.PolicyError) as held:
                big.task_close(self.p, argparse.Namespace(id=self.tid, json=True, unattended="on"))
            self.assertTrue(held.exception.wait)
            self.untouched()
            c.update_meta(self.p, big_join=True, paused=False)

    def test_a_switch_taken_back_ends_the_pass_before_the_next_tree(self):
        seen = []

        def step(p, tid, rec, auto=True):
            seen.append(tid)
            self.off()
            return "waits", "", False
        trees = [mock.Mock(id="T-1"), mock.Mock(id="T-2")]
        with mock.patch.object(bigjoin, "parents", return_value=trees), mock.patch.object(bigjoin, "step", step):
            bigjoin.run(self.p, say=lambda _: None)
        self.assertEqual(seen, ["T-1"])

    def test_an_idle_runner_leaves_the_join_process_for_new_work_and_after_its_limit(self):
        self.split("a", "b")
        procs = []

        def start(p, args):
            args._join_proc = subprocess.Popen(["sleep", "30"])
            procs.append(args._join_proc)
        self.addCleanup(lambda: [(x.kill(), x.wait()) for x in procs])
        with mock.patch.object(bigjoin, "_start", start), mock.patch.object(bigjoin, "LOOK_S", 0), \
                mock.patch.object(bigjoin, "POLL_S", 0.05), contextlib.redirect_stdout(io.StringIO()):
            args = argparse.Namespace()
            self.assertTrue(bigjoin.settle(self.p, args, lambda: True), "a task filed meanwhile is picked up")
            self.assertIsNone(procs[0].poll(), "the join goes on")
            with mock.patch.object(bigjoin, "SETTLE_S", 0.3):
                self.assertFalse(bigjoin.settle(self.p, args, lambda: False))
        self.assertEqual(len(procs), 1, "one join process at a time")


class FromNothing(Base):
    def test_children_not_yet_built_are_built_reviewed_joined_and_closed_by_the_runner(self):
        """The runner's real path with a stand-in builder and reviewer; a's first review is rejected, and b is built on a. The
        lane pilot answers that hand-back with a fix round of its own (T-14054), so the stand-in is that session too: it starts
        in a scratch folder with no task in its environment, and its prompt names the task and the lane. Every session tells its
        cost, as claude does: a fix round that tells none counts as five dollars, and three of them are the day's cap."""
        self.split("a", "b", after="a")
        reviews, builds = Path(self.tmp) / "reviews", Path(self.tmp) / "builds"
        verb = Path(self.tmp) / "reviewer.py"
        verb.write_text(REVIEWER.format(log=str(reviews), repo=self.repo))
        self.stub("claude", f"""echo '{{"type":"result","total_cost_usd":0.01,"result":"ok"}}'
t=$FOREMAN_DRIVE_TASK
if [ -z "$t" ]; then
  t=$(printf %s "$*" | grep -o 'T-[0-9]*[.]builder[.]md' | head -n 1 | cut -d. -f1)
  cd "$(printf %s "$*" | grep -o 'Your worktree is [^ ]*[.] Use cd' | head -n 1 | cut -d' ' -f4 | sed 's/[.]$//')" || exit 1
fi
case $t in {self.kids[0]}) n=a;; {self.kids[1]}) n=b; test -f test_a.py || exit 1;; *) exit 1;; esac
echo "$t" >> {builds}
if [ ! -f mod_$n.py ]; then
  echo "X = 1" > mod_$n.py
  printf "import unittest\\nimport mod_$n\\nclass X(unittest.TestCase):\\n    def test_x(self):\\n        self.assertEqual(mod_$n.X, 1)\\n" > test_$n.py
  [ $n = b ] && echo "# read twice" >> test_$n.py
elif grep -q "$t .* changes" {reviews} 2>/dev/null; then grep -q "read twice" test_$n.py || echo "# read twice" >> test_$n.py; fi
git add -A mod_$n.py test_$n.py; git diff --cached --quiet || git commit -qm "work on $n ($t)"
""")
        (Path(self.p.dir) / "pilot-sweep.tick").write_text("")  # the stand-in reviewer is the only one: no real pilot sweep
        env = {"FOREMAN_NO_BACKGROUND": "", "FOREMAN_PILOT_VERB": str(verb)}
        said = ""
        for _ in range(4):  # a run ends while a review or a fix round still goes, and the next one takes up what it left
            result = self.runner("--parallel", "2", env=env, timeout=120)
            said += result.stdout + result.stderr
            if self.merges():
                break
        self.assertEqual(len(self.merges()), 1, said)
        self.assertEqual(self.meta(self.tid)["big_closed"], self.git("rev-parse", "HEAD"))
        got = [(x.split()[0], x.split()[2]) for x in reviews.read_text().splitlines()]
        self.assertEqual(got, [(self.kids[0], "changes"), (self.kids[0], "ok"), (self.kids[1], "ok")], said)
        self.assertIn("# read twice", self.git("show", "HEAD:test_a.py"))
        self.assertEqual(self.meta(self.kids[1])["lane_cut"], self.meta(self.kids[1])["big_base"])


class PieceNobodyReviewed(Typed):
    """big/ID has no lane tip of its own to review: its review is its pieces', on both roads to the trunk."""

    def setUp(self):
        super().setUp()
        self.wave()
        self.enterContext(mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}))
        self.unreviewed = self.kids[1]
        b = c.find_brief(self.p, self.unreviewed)
        self.tip = b.meta.pop("accepted_tip")
        b.meta["returned_tip"] = self.tip
        c.save_brief(self.p, b)

    def test_the_join_leaves_it_out_and_never_closes_the_parent(self):
        for stage in ("auto", "ask"):
            with self.subTest(stage=stage):
                c.update_meta(self.p, stages={"land": stage})
                said = self.join(FOREMAN_NO_BACKGROUND="", SAMPO_LANE_PILOT="off")
                self.assertNotIn("test_b.py", self.git("ls-tree", "--name-only", self.branch), said)
                self.assertIn("not reviewed", self.first_line())
                self.untouched()

    def test_the_close_refuses_it_even_when_it_stands_on_the_branch_and_the_person_said_yes(self):
        self.git("checkout", "-q", self.branch)
        for kid in self.kids:
            self.git("merge", "-q", "--no-ff", "--no-edit", f"foreman/{kid}")
        self.git("checkout", "-q", "main")

        def close():
            with contextlib.redirect_stdout(io.StringIO()):
                big.task_close(self.p, argparse.Namespace(id=self.tid, json=True))
        with self.assertRaisesRegex(c.PolicyError, "no child's reviewed work"):  # nobody is asked at the land stage
            close()
        self.untouched()
        c.update_meta(self.p, stages={"land": "ask"})
        with self.assertRaisesRegex(c.PolicyError, "land stage asks"):
            close()
        LandStage.yes(self)
        with self.assertRaisesRegex(c.PolicyError, "no child's reviewed work"):
            close()
        self.untouched()
        b = c.find_brief(self.p, self.unreviewed)
        b.meta["accepted_tip"] = self.tip
        c.save_brief(self.p, b)
        close()  # the review was all it lacked
        self.assertEqual(len(self.merges()), 1)


class LandStage(Typed):
    """The whole goes to the trunk by its own close: the person's land stage is asked about it, not about its pieces only."""

    def setUp(self):
        super().setUp()
        self.wave()
        self.fm("lane", "train", ",".join(self.kids), env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        self.enterContext(mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}))
        self.stage("ask")

    def stage(self, mode):
        c.update_meta(self.p, stages={"land": mode})

    def close(self):
        with contextlib.redirect_stdout(io.StringIO()):
            big.task_close(self.p, argparse.Namespace(id=self.tid, json=True))

    def refused(self):
        with self.assertRaises(c.PolicyError) as e:
            self.close()
        self.untouched()
        return e.exception

    def yes(self):
        (card,) = [a for a in hitl.pending_asks(self.p) if a["stage"] == "land"]
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            self.assertTrue(hitl._answer_in(self.p, meta, card["id"], "yes", "terminal")[1])
            c.write_meta(self.p, meta)

    def test_the_close_waits_for_the_persons_yes_before_any_gate_runs(self):
        why = self.refused()
        self.assertIn("land stage asks", str(why))
        self.assertIs(why.wait, True)
        self.assertFalse(self.log.exists(), "no gate ran for a close that may not land")
        said = []

        def typed(p, *words, timeout):  # in this process: a child of a test's command reads no stage of a state that was moved
            with self.assertRaises(c.PolicyError) as e:
                self.close()
            return str(e.exception), "wait" if e.exception.wait is True else ""
        with mock.patch.object(bigjoin, "_type", typed):
            bigjoin.run(self.p, self.tid, say=said.append)
        self.assertIn("big join: waits: ", said[0])
        self.assertIn("land stage asks", said[0])
        self.assertIn("pause", self.rec(), "the join rests, it is not refused")
        self.untouched()
        self.yes()
        self.close()
        self.assertEqual(len(self.merges()), 1)

    def test_a_yes_stands_when_the_close_merged_nothing_and_ends_when_the_work_changes(self):
        self.refused()
        self.yes()
        with mock.patch.object(big, "_run_integration", side_effect=c.PolicyError("red")):
            self.assertIn("red", str(self.refused()))
        with mock.patch.object(big, "_ref", side_effect=lambda p, name: self.head), \
                mock.patch.object(hitl, "_tip", side_effect=lambda p, ref: self.head):
            self.assertIn("land stage asks", str(self.refused()), "other work than the yes was about")
        self.close()
        self.assertEqual(len(self.merges()), 1)

    def test_a_stage_tightened_while_the_gates_run_holds_the_merge(self):
        self.stage("auto")
        with mock.patch.object(big, "_run_integration", side_effect=lambda *a: self.stage("ask")):
            self.assertEqual(self.refused().wait, "lost")


class Stops(Base):
    """A pass that is killed: the next one finishes the same merge."""

    def killed_at(self, patch):
        def typed(p, *words, timeout):
            if words[:2] == ("lane", "train"):
                return real(p, *words, timeout=timeout)
            with patch, mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}):
                big.task_close(p, argparse.Namespace(id=words[2], json=True))
        real = bigjoin._type
        self.wave()
        with mock.patch.object(bigjoin, "_type", typed), self.assertRaises(KeyboardInterrupt):
            bigjoin.run(self.p, self.tid, say=lambda _: None)
        self.assertNotIn("big_closed", self.meta(self.tid))
        result = self.runner()
        self.assertEqual(len(self.merges()), 1, result.stdout + result.stderr)
        self.assertEqual(self.meta(self.tid).get("big_closed"), self.git("rev-parse", "HEAD"), result.stdout + result.stderr)
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no"), "")

    def test_stopped_after_the_merge_commit(self):
        self.killed_at(mock.patch.object(big, "_record", side_effect=KeyboardInterrupt))

    def test_stopped_with_the_merge_still_in_the_index(self):
        real = big._g

        def git(p, *args):
            if "commit" in args:
                raise KeyboardInterrupt
            return real(p, *args)
        self.killed_at(mock.patch.object(big, "_g", git))
