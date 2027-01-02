"""The person's land stage is asked at every door to the trunk, and the yes and the merge are about the same commits at the same
moment. Doors that are no `sampo lane` land go through hitl.landing: a run's own merge (here), a race's pick (test_race) and a
big task's close (test_big_join.LandStage). Everything in the library that can move a ref is listed here, so a new door shows."""
# map-links: plugin/lib/sampo/serve.py plugin/lib/sampo/hitl.py plugin/lib/sampo/lanes.py plugin/lib/sampo/big.py plugin/lib/sampo/train.py
import ast
import contextlib
import glob
import io
import os
import time
from types import SimpleNamespace
import unittest
from unittest import mock

import test_lane_land as finished
import test_lane_train as trains

from sampo import cli, core as c, hitl, lanes, serve, train

LIB = os.path.dirname(os.path.abspath(serve.__file__))
# What moves the main line, and how the person is asked. A call of one of these from a new place is a new door.
TRUNK = {
    "serve.py::_integrate_asked": "hitl.landing", "big.py::_merge": "its caller", "lanes.py::merge": "its callers",
    "train.py::_fast_forward": "its callers", "pr.py::train": "the user's publish yes, spent for each run",
    "release.py::_push": "the ship stage", "release.py::ship": "the ship stage", "lanes.py::_pm_revert": "none: it takes a red merge back",
    "update.py::_apply": "none: Sampo's own update"}
CALLERS = {
    ("big.py", "_merge"): {"big.py::_close_task.put": "hitl.landing"},
    ("lanes.py", "merge"): {"lanes.py::pick": "hitl.landing", "lanes.py::_cmd_lane": "hitl.landing, in cmd_lane (GATED_LAND_ACTIONS)"},
    ("train.py", "_fast_forward"): {"train.py::_run": "hitl.landing, in cmd_lane (GATED_LAND_ACTIONS)", "fastmerge.py::_publish": "merge_now's callers"},
    ("fastmerge.py", "merge_now"): {"lanes.py::_cmd_lane": "hitl.landing, in cmd_lane (GATED_LAND_ACTIONS)", "train.py::_quick_land": "the land that calls it",
                                    "lanedrive.py::_land": "hitl.landing"}}
# These move a lane, a scratch tree, big/ID or a ref of Sampo's own, never the main line.
ELSEWHERE = {
    "big.py::_advance_giant", "big.py::_publish_sync", "big.py::branch", "core.py::snapshot", "greenref.py::mark", "hooks.py::_pre_tool_use",
    "hooks.py::undo_point", "landlock.py::lane_begin", "landlock.py::refs_undo", "lanepilot.py::_drain_escalation",
    "lanes.py::_archive_leftovers", "lanes.py::_start", "lanes.py::_sync_merge", "lanes.py::_trial_verify", "lanes.py::changes_brief",
    "lanes.py::restack_stale", "louhi.py::_lanes_drill.do", "pr.py::_retest", "recover.py::_snapshot", "recover.py::retire_lane_checkpoint",
    "series.py::_Replay.__init__", "series.py::_Replay.commits", "serve.py::CodeLane._open", "serve.py::_hubs", "shadow.py::_isolated_clone",
    "smith.py::Run.judge", "stack.py::commit", "tidy.py::_prune_snapshots", "train.py::_fresh_run", "train.py::_merge_in",
    "train.py::_probe_once", "train.py::_publish_wave", "train.py::speculate",
    # T-15227, T-15253: a new branch sealed/ID and nothing else (update-ref with an all-zero old value); refs of the exam's own bare copy
    "sealed.py::as_commit", "leadexam.py::Team.deliver", "reviewexam.py::make",
    # T-15181: these only name the word, to switch the hooks off for it: core._MOVES_REFS, and the judge's runner, whose callers are above
    "core.py::", "landlock.py::_jgit"}


def _moves(words):
    if "update-ref" in words:
        return True
    rest = words[words.index("merge") + 1:] if "merge" in words and "lane" not in words else []
    return any(w.startswith("-") for w in rest) and "--abort" not in rest


def _sites():
    """(the functions that give git a merge or an update-ref, {(file, function): the functions that call it})."""
    movers, calls = set(), {k: set() for k in CALLERS}
    for path in sorted(glob.glob(os.path.join(LIB, "**", "*.py"), recursive=True)):
        rel = os.path.relpath(path, LIB)

        def walk(node, name):
            for ch in ast.iter_child_nodes(node):
                here = ".".join(filter(None, (name, ch.name))) if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else name
                if isinstance(ch, (ast.Call, ast.List, ast.Tuple)):
                    items = ch.args if isinstance(ch, ast.Call) else ch.elts
                    if _moves([x.value if isinstance(x, ast.Constant) and isinstance(x.value, str) else "" for x in items]):
                        movers.add(f"{rel}::{here}")
                if isinstance(ch, ast.Call):
                    fn, by = (ch.func.attr, getattr(ch.func.value, "id", "?")) if isinstance(ch.func, ast.Attribute) else (getattr(ch.func, "id", ""), "")
                    for home, called in calls:
                        if fn == called and (rel == home if not by else by.lstrip("s") == home[:-3] and by != "?"):
                            calls[home, called].add(f"{rel}::{here}")
                walk(ch, here)
        with open(path, encoding="utf-8") as f:
            walk(ast.parse(f.read()), "")
    return movers, calls


class Doors(unittest.TestCase):
    def test_a_new_way_to_the_trunk_is_named_here_with_how_the_person_is_asked(self):
        movers, calls = _sites()
        self.assertEqual(movers - set(TRUNK) - ELSEWHERE, set(), "does it move the main line? then it goes through hitl.landing")
        self.assertEqual((set(TRUNK) | ELSEWHERE) - movers, set(), "gone: take it off the list")
        for door, known in CALLERS.items():
            with self.subTest(door=door):
                self.assertEqual(calls[door], set(known))

    def test_each_door_with_the_helper_merges_by_its_put_alone(self):
        from sampo import big, lanes
        import inspect
        for fn, merge in ((serve._integrate_asked, 'git(p.root, "merge"'), (big._close_task, " _merge(p, changelog"), (lanes.pick, " merge(p, win")):
            with self.subTest(fn=fn.__name__):
                text = inspect.getsource(fn)
                self.assertIn("door.ask()", text)
                self.assertEqual((text.count("door.put("), text.count(merge)), (1, 1))
                self.assertLess(text.index("door.ask()"), text.index("door.put("))
        self.assertLessEqual({"land", "train"}, set(lanes.GATED_LAND_ACTIONS))
        self.assertIn("merge", lanes.GATED_LAND_ACTIONS)


PROCEED = {"mode": "ask", "timeout": 600, "on_timeout": "proceed"}


class Landing(trains.AffectedBase):
    """The helper on one real lane."""

    def setUp(self):
        super().setUp()
        self.tid = self.lane(1, "test_a.py", trains.OK.format("A"))
        self.path = c.find_brief(self.p, self.tid).meta["lane"]
        self.stage("ask")

    def stage(self, mode):
        c.update_meta(self.p, stages={"land": mode})

    def yes(self):
        card = hitl.pending_asks(self.p)[-1]  # an ask about an older tip may still stand before it
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            hitl._answer_in(self.p, meta, card["id"], "yes", "terminal")
            c.write_meta(self.p, meta)
        return card["id"]

    def answer(self, ask, word):
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            hitl._answer_in(self.p, meta, ask, word, "terminal")
            c.write_meta(self.p, meta)
        return ask

    def answers(self):
        return [a["id"] for a in c.read_meta(self.p).get("stage_answers") or []]

    def commit(self, where, name):
        with open(os.path.join(where, name), "w") as f:
            f.write("x\n")
        self.git("add", name, cwd=where)
        self.git("commit", "-qm", name, cwd=where)

    def door(self):
        return hitl.landing(self.p, [self.tid], "fm run", "sampo lane land")

    def many(self, *ids):
        return hitl.landing(self.p, ids, "lane land", "sampo lane land")

    def branch(self, tid):
        return c.find_brief(self.p, tid).meta["lane_branch"]

    def asked(self):
        """A door that the person let this lane through; the id of their yes."""
        with self.door() as door, self.assertRaises(c.PolicyError) as e:
            door.ask()
        self.assertIs(e.exception.wait, True)
        return self.yes()

    def test_a_tip_that_moved_after_the_yes_is_not_merged(self):
        said, merged = self.asked(), []
        with self.assertRaisesRegex(c.PolicyError, "moved after the land stage was asked"), self.door() as door:
            door.ask()
            self.commit(self.path, "later.txt")
            door.put(lambda: merged.append(1))
        self.assertEqual((merged, self.answers()), ([], [said]))

    def test_a_stage_that_closed_meanwhile_holds_and_nothing_merges_unasked(self):
        self.stage("auto")
        for before in (lambda door: None, lambda door: (door.ask(), self.stage("ask"))):
            with self.assertRaises(c.PolicyError), self.door() as door:
                before(door)
                door.put(lambda: self.fail("merged"))

    def test_the_yes_is_spent_by_a_trunk_that_moved_and_by_nothing_the_merge_says(self):
        said = self.asked()
        with self.door() as door:
            door.ask()
            self.assertEqual(self.answers(), [])
            door.put(lambda: "merged into main")  # it only says so
        self.assertEqual(self.answers(), [said], "the trunk stands where it stood")

        def lands_and_breaks():
            self.commit(self.repo, "landed.txt")
            raise RuntimeError("after the merge")
        with self.assertRaises(RuntimeError), self.door() as door:
            door.ask()
            door.put(lands_and_breaks)
        self.assertEqual(self.answers(), [], "it landed: that yes is spent")

    def test_a_merge_with_gates_of_its_own_looks_again_before_the_trunk_moves(self):
        self.asked()
        self.assertEqual(hitl.at_the_door(), "")
        with self.door() as door:
            door.ask()

            def merge():
                self.assertEqual(hitl.at_the_door(), "")
                self.commit(self.path, "later.txt")
                self.assertIn("moved", hitl.at_the_door())
            door.put(merge)
        self.assertEqual(hitl.at_the_door(), "")

    def test_a_big_tasks_yes_is_about_its_own_branch_whatever_its_brief_says_of_a_lane(self):
        b = c.find_brief(self.p, self.tid)
        b.meta["tier"] = "XL"
        c.save_brief(self.p, b)
        self.assertEqual(hitl._subject(self.p, "land", [self.tid]), "", "there is no such branch, and a stale lane_branch is not it")
        self.git("branch", f"big/{self.tid}")
        one = hitl._subject(self.p, "land", [self.tid])
        self.commit(self.path, "later.txt")
        self.assertEqual(hitl._subject(self.p, "land", [self.tid]), one)
        self.git("branch", "-f", f"big/{self.tid}", b.meta["lane_branch"])
        self.assertNotEqual(hitl._subject(self.p, "land", [self.tid]), one)

    def lands(self, *words, moves=None):
        """`sampo lane WORDS` in this process, `moves` run after the land stage let it through. (its exit, what it said)."""
        real, said = lanes._cmd_lane, io.StringIO()

        def go(args):
            if moves:
                moves()
            return real(args)
        with contextlib.chdir(self.repo), mock.patch.object(lanes, "_cmd_lane", go), \
                contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = cli.main(["lane", *words])
        return code, said.getvalue()

    def later(self, tid=None):
        """One more commit on the lane, with its review and its check."""
        path = c.find_brief(self.p, tid or self.tid).meta["lane"]
        self.commit(path, "later.txt")
        self._stamp_tip(tid or self.tid, path, reviewed=True, checked=True)

    def on_trunk(self, *names):
        return [n for n in names if os.path.exists(os.path.join(self.repo, n))]

    def test_a_lane_land_leaves_a_lane_that_moved_and_asks_about_the_new_tip(self):
        for words in (("train", self.tid), ("merge", self.tid), ("merge", self.tid, "--now", "--why", "w")):
            with self.subTest(words=words):
                self.assertIn("land stage asks", self.lands(*words)[1])
                old = self.yes()
                said = self.lands(*words, moves=self.later)[1]
                self.assertEqual(self.on_trunk("test_a.py", "later.txt"), [], said)
                self.assertIn("moved after the land stage was asked", said)
                self.assertNotEqual(hitl.pending_asks(self.p)[-1]["id"], old)
                self.git("reset", "-q", "--hard", "HEAD~1", cwd=self.path)
                self._stamp_tip(self.tid, self.path, reviewed=True, checked=True)
                c.update_meta(self.p, pending_asks=[], stage_answers=[])
        self.lands("train", self.tid)
        self.yes()
        self.lands("train", self.tid, moves=self.later)
        self.yes()  # to what it asks about now
        said = self.lands("train", self.tid)[1]
        self.assertEqual(self.on_trunk("test_a.py", "later.txt"), ["test_a.py", "later.txt"], said)
        self.assertEqual(self.answers(), [], "both are spent or gone")

    def test_the_other_lanes_of_a_land_go_on_without_the_one_that_moved(self):
        two = self.lane(2, "test_b.py", trains.OK.format("B"))
        self.lands("train", f"{self.tid},{two}")
        self.yes()
        said = self.lands("train", f"{self.tid},{two}", moves=self.later)[1]
        self.assertEqual(self.on_trunk("test_a.py", "later.txt", "test_b.py"), ["test_b.py"], said)

    def test_an_answer_to_many_lanes_is_each_lanes_own(self):
        two = self.lane(2, "test_b.py", trains.OK.format("B"))
        both = f"{self.tid},{two}"
        self.lands("train", both)
        said = self.yes()
        with mock.patch.object(lanes, "_cmd_lane", side_effect=c.PolicyError("a full disk")):
            self.lands("train", self.tid)
            self.assertEqual(self.answers(), [said], "nothing landed: one answer, whole again")
            self.assertEqual(c.read_meta(self.p)["stage_answers"][0]["task"], both)
        self.lands("train", self.tid)
        self.assertEqual(self.on_trunk("test_a.py", "test_b.py"), ["test_a.py"])
        self.assertEqual([a["task"] for a in c.read_meta(self.p)["stage_answers"]], [two], "the other lane's yes stands")
        self.answer(said, "no")
        held = self.lands("train", two)[1]
        self.assertIn(f"you said no (ask {said})", held)
        self.answer(said, "yes")
        self.lands("train", two)
        self.assertEqual((self.on_trunk("test_b.py"), self.answers()), (["test_b.py"], []), "changed by its id, for what is left of it")
        self.assertEqual(hitl.pending_asks(self.p), [])

    def test_a_no_to_many_lanes_holds_each_and_no_other(self):
        two, three = (self.lane(n, f"test_{x}.py", trains.OK.format(x.upper())) for n, x in ((2, "b"), (3, "c")))
        self.lands("train", f"{self.tid},{two}")
        no = self.answer(hitl.pending_asks(self.p)[-1]["id"], "no")
        held = self.lands("train", f"{self.tid},{two},{three}")[1]
        self.assertEqual(held.count(f"you said no (ask {no})"), 1, held)
        self.assertEqual([a["task"] for a in hitl.pending_asks(self.p)], [three])
        self.yes()
        said = self.lands("train", f"{self.tid},{two},{three}")[1]
        self.assertEqual(self.on_trunk("test_a.py", "test_b.py", "test_c.py"), ["test_c.py"], said)
        self.assertIn(f"you said no (ask {no})", said)

    def test_a_lane_that_did_not_land_keeps_its_yes_beside_one_that_did(self):
        two = self.lane(2, "test_b.py", trains.OK.format("B"))
        with self.many(self.tid, two) as door, self.assertRaises(c.PolicyError):
            door.ask(each=True)
        said = self.yes()
        with self.many(self.tid, two) as door:
            door.ask(each=True)
            self.assertEqual(self.answers(), [])
            with door.scope():
                self.git("merge", "-q", "--no-ff", "-m", "land", self.branch(self.tid))
        self.assertEqual([(a["id"], a["task"]) for a in c.read_meta(self.p)["stage_answers"]], [(said, two)])
        with self.many(self.tid, two) as door:  # what this land handed on, or put on a big task's branch, is spent all the same
            door.ask(each=True)
            with door.scope():
                hitl.landed()
        self.assertEqual(self.answers(), [])

    def test_a_child_that_finds_one_more_lane_lands_the_ones_it_was_given_and_asks_about_that_one(self):
        two = self.lane(2, "test_b.py", trains.OK.format("B"))
        self.asked()
        with self.door() as door:
            door.ask()
            with door.scope():
                ap = hitl.mint_approval(self.p, [self.tid])
        with mock.patch.dict(os.environ, ap.env), mock.patch.object(hitl, "agent_session", return_value=""), \
                mock.patch.object(hitl, "_is_land_process", return_value=True):
            given = hitl.approved_for(self.p, [self.tid, two], ap.ino, some=True)
        self.assertEqual(given, {self.tid: self.git("rev-parse", "HEAD", cwd=self.path)})
        with self.many(self.tid, two) as child, contextlib.redirect_stderr(io.StringIO()):
            child.ask(approved=given, each=True)
            with child.scope():
                self.assertEqual(hitl.scope_filter([self.tid, two], "lane land", self.p), [self.tid])
        self.assertEqual(hitl.pending_asks(self.p)[-1]["task"], two)
        for each in (False, True):  # an approval that names no yes lets none of them through
            with self.many(self.tid, two) as child, self.assertRaisesRegex(c.PolicyError, "land stage asks"):
                child.ask(approved=given if not each else {self.tid: ""}, each=each)

    def test_a_merge_of_main_alone_is_not_the_lanes_own_work_and_one_with_more_in_it_is(self):
        def sync(own):
            self.commit(self.repo, "trunk.txt")
            self.git("merge", "-q", "--no-commit", "--no-ff", "main", cwd=self.path)
            if own:
                with open(os.path.join(self.path, "slipped.txt"), "w") as f:
                    f.write("in the merge\n")
                self.git("add", "slipped.txt", cwd=self.path)
            self.git("commit", "-qm", "Merge main", cwd=self.path)
            self._stamp_tip(self.tid, self.path, reviewed=True, checked=True)
        start = self.git("rev-parse", "HEAD", cwd=self.path)
        self.lands("train", self.tid)
        self.yes()
        said = self.lands("train", self.tid, moves=lambda: sync(True))[1]
        self.assertEqual(self.on_trunk("test_a.py", "slipped.txt"), [], said)
        self.git("reset", "-q", "--hard", start, cwd=self.path)
        self.git("reset", "-q", "--hard", "HEAD~1")
        self._stamp_tip(self.tid, self.path, reviewed=True, checked=True)
        c.update_meta(self.p, pending_asks=[], stage_answers=[])
        self.lands("train", self.tid)
        self.yes()
        said = self.lands("train", self.tid, moves=lambda: sync(False))[1]
        self.assertEqual(self.on_trunk("test_a.py"), ["test_a.py"], said)

    def test_the_same_work_is_the_same_to_the_byte(self):
        """What a rebase leaves alone is the same; a file's bytes, white space, mode or a converted view of them are not."""
        root, base = self.repo, self.git("rev-parse", "HEAD")
        self.git("config", "diff.loose.textconv", "true")  # says nothing of any file: two contents read alike through it
        self.git("config", "diff.loose.binary", "true")
        text = "def f(x):\n    if x:\n        g()\n    h()\n"

        def work(top="", *, code=text, blob=b"\0\1", mode=0o644, conv="one\n"):
            """The lane's one commit, made anew on `base` or on a main line that moved."""
            self.git("reset", "-q", "--hard", top or base, cwd=self.path)
            for name, data in (("code.py", code.encode()), ("a.bin", blob), ("v.conv", conv.encode()), (".gitattributes", b"*.conv diff=loose\n")):
                with open(os.path.join(self.path, name), "wb") as f:
                    f.write(data)
            os.chmod(os.path.join(self.path, "code.py"), mode)
            self.git("add", "-A", cwd=self.path)
            self.git("commit", "-qm", "work", cwd=self.path)
            return self.git("rev-parse", "HEAD", cwd=self.path)
        asked = work()
        for name, tip in (("a changed binary", work(blob=b"\0\2")), ("an indented line", work(code=text.replace("    h()", "        h()"))),
                          ("trailing white space", work(code=text.replace("h()", "h() "))), ("a mode", work(mode=0o755)),
                          ("what a textconv hides", work(conv="two\n"))):
            with self.subTest(name):
                self.assertNotEqual(hitl._own_commits(root, asked), hitl._own_commits(root, tip))
                self.assertFalse(hitl._same_work(root, asked, tip))
        self.commit(root, "trunk.txt")
        self.assertTrue(hitl._same_work(root, asked, work(self.git("rev-parse", "HEAD"))), "put on the main line that moved")
        moved = work()
        self.commit(self.path, "gone.txt")
        self.git("rm", "-q", "gone.txt", cwd=self.path)
        self.git("commit", "-qm", "taken out", cwd=self.path)
        self.assertFalse(hitl._same_work(root, moved, self.git("rev-parse", "HEAD", cwd=self.path)), "the same tree by other commits")
        self.assertFalse(hitl._same_work(root, "0" * 40, asked), "a commit git can't read")

    def test_only_a_yes_that_was_used_covers_a_tip(self):
        two = self.lane(2, "test_b.py", trains.OK.format("B"))
        tips = {i: c.find_brief(self.p, i).meta["accepted_tip"] for i in (self.tid, two)}
        self.stage("auto")
        b = c.find_brief(self.p, self.tid)
        b.meta["stage_land"] = "ask"
        c.save_brief(self.p, b)
        with hitl.landing(self.p, [], "lane land", "sampo lane land") as door:
            door.ask()
            with door.scope():
                self.assertIsNotNone(hitl.extend_land_scope(self.p, [self.tid], "lane land", "x"))
                self.yes()
                self.assertIsNone(hitl.extend_land_scope(self.p, [self.tid], "lane land", "x"))
                self.assertIsNone(hitl.extend_land_scope(self.p, [two], "lane land", "x"))
                self.assertEqual(hitl._LAND_SCOPE, {self.tid: tips[self.tid], two: ""})
                hitl._LAND_SCOPE[two] = "x"
                self.assertEqual((hitl._ask_again(self.p, two, tips[two]), hitl._LAND_SCOPE[two]), ("", ""), "let through, not answered")
                self.assertEqual([hitl.not_covered(self.p, i, t) for i, t in tips.items()], ["", ""])
                self.stage("ask")
                self.assertEqual(hitl.not_covered(self.p, self.tid, tips[self.tid]), "")
                self.assertIn("nobody was asked", hitl.not_covered(self.p, two, tips[two]))
        self.stage("auto")
        real = hitl.stage_hold

        def tightened(*a, **kw):  # right after the read that let it through
            got = real(*a, **kw)
            self.stage("ask")
            return got
        with mock.patch.object(hitl, "stage_hold", tightened), hitl.landing(self.p, [two], "lane land", "x") as door:
            door.ask()
            self.assertEqual((door.tips, door.mode), ({two: ""}, "auto"))

    def test_what_a_land_hands_on_names_the_commits_too(self):
        """A --bg start, a restart and a successor carry the yes in a pipe: the child lands those commits and no later one."""
        self.asked()
        with self.door() as door:
            door.ask()
            with door.scope():
                ap = hitl.mint_approval(self.p, [self.tid])
        self.assertEqual(self.answers(), [], "the child has it now")
        with mock.patch.dict(os.environ, ap.env), mock.patch.object(hitl, "agent_session", return_value=""), \
                mock.patch.object(hitl, "_is_land_process", return_value=True):
            given = hitl.approved_for(self.p, [self.tid], ap.ino)
        self.assertEqual(given, {self.tid: self.git("rev-parse", "HEAD", cwd=self.path)})
        self.later()
        with self.door() as child:
            child.ask(approved=given)
            with child.scope(), contextlib.redirect_stderr(io.StringIO()) as said:
                self.assertEqual(hitl.scope_filter([self.tid], "lane land", self.p), [])
        self.assertIn("moved after the land stage was asked", said.getvalue())

    def test_a_stage_that_tightens_during_a_train_stops_it_before_the_trunk_moves(self):
        self.stage("auto")
        real = train._run

        def run(*a, **kw):  # the look at the start of the train was let through
            self.stage("ask")
            return real(*a, **kw)
        with mock.patch.object(train, "_run", run), mock.patch.object(train, "_fast_forward") as ff:
            said = self.lands("train", self.tid)[1]
        self.assertEqual((ff.called, self.on_trunk("test_a.py")), (False, []), said)
        self.assertIn("the land stage asks now", said)

    def test_a_land_that_merges_nothing_gives_the_yes_back(self):
        self.lands("train", self.tid)
        said = self.yes()
        with mock.patch.object(lanes, "_cmd_lane", side_effect=c.PolicyError("a full disk")):
            self.lands("train", self.tid)
        self.assertEqual(self.answers(), [said])

    def overlap(self, meanwhile, *more):
        """Run one uses the yes and then lands nothing; `meanwhile(the yes)` is what another run and the person do before it ends."""
        ids = ",".join((self.tid, *more))
        self.lands("train", ids)
        said = self.yes()
        self.at = c.read_meta(self.p)["stage_answers"][-1]["at"]

        def breaks(args):
            with mock.patch.dict(hitl._SPENT, clear=True):  # the other run is another process
                meanwhile(said)
            raise c.PolicyError("a full disk")
        with mock.patch.object(lanes, "_cmd_lane", breaks):
            self.assertIn("a full disk", self.lands("train", ids)[1])
        return said

    def asked_again(self, word):
        self.assertIn("land stage asks", self.lands("train", self.tid)[1])
        return self.answer(hitl.pending_asks(self.p)[-1]["id"], word)

    def rows(self):
        return [(a["id"], a["task"], a["answer"]) for a in c.read_meta(self.p).get("stage_answers") or []]

    def test_a_yes_that_comes_back_does_not_beat_a_newer_no(self):
        no = []
        self.overlap(lambda said: no.append(self.asked_again("no")))
        said = self.lands("train", self.tid)[1]
        self.assertEqual((self.on_trunk("test_a.py"), self.rows()), ([], [(no[0], self.tid, "no")]), said)
        self.assertIn(f"you said no (ask {no[0]})", said)

    def test_a_yes_that_was_withdrawn_while_a_run_used_it_does_not_come_back(self):
        yes = self.overlap(lambda said: self.answer(said, "no"))
        said = self.lands("train", self.tid)[1]
        self.assertEqual((self.on_trunk("test_a.py"), self.rows()), ([], [(yes, self.tid, "no")]), said)
        self.answer(yes, "yes")
        self.lands("train", self.tid)
        self.assertEqual((self.on_trunk("test_a.py"), self.rows()), (["test_a.py"], []), "their own word to it changes it")
        with c.lock(self.p.dir):  # no yes is made of one that a run used
            note, done = hitl._answer_in(self.p, c.read_meta(self.p), yes, "yes", "terminal")
        self.assertFalse(done, note)

    def test_a_yes_does_not_come_back_beside_a_newer_one_about_another_tip(self):
        new = []

        def moves(said):
            self.later()
            new.append(self.asked_again("yes"))
        self.overlap(moves)
        self.assertEqual(self.rows(), [(new[0], self.tid, "yes")])
        self.git("reset", "-q", "--hard", "HEAD~1", cwd=self.path)
        self._stamp_tip(self.tid, self.path, reviewed=True, checked=True)
        self.assertIn("land stage asks", self.lands("train", self.tid)[1])
        self.assertEqual(self.on_trunk("test_a.py"), [])

    def test_a_yes_comes_back_by_the_time_of_the_answers_and_not_by_their_place(self):
        def other(word, at):
            def write(said):
                with c.lock(self.p.dir):
                    meta = c.read_meta(self.p)
                    meta["stage_answers"] = [dict(self.about(), id="0" * 8, tool="lane land", answer=word, at=at(self.at))]
                    c.write_meta(self.p, meta)
            return write
        for name, word, at, back in (("an older no", "no", lambda t: t - 1, True), ("a no at the same time", "no", lambda t: t, False),
                                     ("a no at no time", "no", lambda t: None, False), ("a no at a time that is no number", "no", lambda t: "1", False),
                                     ("a newer wait", "wait", lambda t: t + 1, False), ("an older wait", "wait", lambda t: t - 1, True),
                                     ("a newer yes to the same", "yes", lambda t: t + 1, True)):
            with self.subTest(name):
                c.update_meta(self.p, pending_asks=[], stage_answers=[], stage_spent=[])
                said = self.overlap(other(word, at))
                self.assertEqual((said, self.tid, "yes") in self.rows(), back)
        self.assertEqual(hitl._find_answer({"stage_answers": [dict(id="1", answer="no", at=2.0, **self.about()), dict(id="2", answer="yes", at=1.0, **self.about())]},
                                           "land", self.tid, "lane train", self.about()["subject"])["id"], "1", "the newest, wherever it stands")

    def about(self):
        return {"stage": "land", "task": self.tid, "tool": "lane train", "subject": hitl._subject(self.p, "land", [self.tid])}

    def test_a_timers_yes_leaves_out_each_lane_the_person_refused(self):
        """The land stage goes on when nobody answers in time: silence is no word over the no they gave, whatever verb it was to."""
        self.stage(PROCEED)
        two, three = (self.lane(n, f"test_{x}.py", trains.OK.format(x.upper())) for n, x in ((2, "b"), (3, "c")))
        times_out = self.times_out
        self.lands("train", f"{self.tid},{two}")
        self.lands("train", f"{self.tid},{two},{three}")
        no = self.answer(hitl.pending_asks(self.p)[0]["id"], "no")
        ran_out = times_out()
        self.assertEqual(self.rows(), [(no, f"{self.tid},{two}", "no"), (ran_out, three, "yes")])
        said = self.lands("train", f"{self.tid},{two},{three}")[1]
        self.assertEqual(self.on_trunk("test_a.py", "test_b.py", "test_c.py"), ["test_c.py"], said)
        with self.door() as door, self.assertRaises(c.PolicyError):
            door.ask()  # the same lane, another verb
        ran_out = times_out()
        self.assertEqual(self.rows(), [(no, f"{self.tid},{two}", "no")], "none is left: it pauses")
        self.assertEqual([(a["id"], a["late"]) for a in hitl.pending_asks(self.p)], [(ran_out, True)])
        self.answer(ran_out, "yes")  # their own later word
        with self.many(self.tid, two) as door, self.assertRaises(c.PolicyError):
            door.ask()
        times_out()
        self.assertEqual([(t, a) for _, t, a in self.rows()][1:], [(self.tid, "yes")], "a pair that lands together waits for both")
        self.answer(no, "yes")
        with self.many(self.tid, two) as door, self.assertRaises(c.PolicyError):
            door.ask(each=False)
        c.update_meta(self.p, pending_asks=[dict(a, kept=None, late=None) for a in hitl.pending_asks(self.p)])
        ran_out = times_out()
        self.assertIn((ran_out, f"{self.tid},{two}", "yes"), self.rows())

    def times_out(self):
        """The newest open ask runs out of time, after it was told."""
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            meta["pending_asks"][-1].update(told=True, kept=None, late=None, expires=time.time() - 1)
            c.write_meta(self.p, meta)
        hitl._settle(self.p)
        return meta["pending_asks"][-1]["id"]

    def refuses(self, *ids, verb="lane pick"):
        """The person's no to a landing of these lanes together, under another verb."""
        with hitl.landing(self.p, ids, verb, "x") as door, self.assertRaises(c.PolicyError):
            door.ask()
        return self.answer(hitl.pending_asks(self.p)[-1]["id"], "no")

    def test_a_no_to_two_lanes_together_stands_for_one_when_the_other_moved(self):
        self.stage(PROCEED)
        two = self.lane(2, "test_b.py", trains.OK.format("B"))
        self.refuses(self.tid, two)
        self.later(two)
        for known in (True, False):  # an answer from before the tips were kept: what it was about can't be told, so it counts
            with self.subTest(known=known):
                self.lands("train", self.tid)
                self.times_out()
                self.assertEqual([a for _, _, a in self.rows()], ["no"])
                self.lands("train", self.tid)
                self.assertEqual(self.on_trunk("test_a.py"), [])
                c.update_meta(self.p, stage_answers=[{k: v for k, v in a.items() if k != "tips"} for a in c.read_meta(self.p)["stage_answers"]])
        c.update_meta(self.p, stage_answers=[], pending_asks=[{k: v for k, v in a.items() if k != "tips"} for a in hitl.pending_asks(self.p)])
        self.times_out()
        self.assertEqual(self.rows(), [], "an ask that does not say what it is about only pauses")

    def test_a_no_after_the_timers_yes_takes_it_away(self):
        self.stage(PROCEED)
        two = self.lane(2, "test_b.py", trains.OK.format("B"))
        self.lands("train", f"{self.tid},{two}")
        ran_out = self.times_out()
        no = self.refuses(self.tid, verb="fm run")
        said = self.lands("train", f"{self.tid},{two}")[1]
        self.assertEqual(self.on_trunk("test_a.py", "test_b.py"), ["test_b.py"], said + ran_out)
        self.answer(no, "yes")
        self.lands("train", self.tid)
        self.times_out()
        self.lands("train", self.tid)
        self.assertEqual(self.on_trunk("test_a.py"), ["test_a.py"], "their own later yes to it frees the timer's")

    def test_a_no_follows_the_work_over_a_merge_of_main_and_not_to_other_work(self):
        self.stage(PROCEED)
        self.refuses(self.tid, verb="lane train")
        self.commit(self.repo, "trunk.txt")
        self.git("merge", "-q", "--no-ff", "-m", "Merge main", "main", cwd=self.path)
        self._stamp_tip(self.tid, self.path, reviewed=True, checked=True)
        self.lands("train", self.tid)
        with mock.patch.object(hitl, "_own_commits", return_value=None):  # git can't tell
            self.times_out()
        self.assertEqual([a for _, _, a in self.rows()], ["no"])
        self.times_out()
        self.lands("train", self.tid)
        self.assertEqual(([a for _, _, a in self.rows()], self.on_trunk("test_a.py")), (["no"], []), "the same work, refused before the merge")
        self.later()
        self.lands("train", self.tid)
        self.times_out()
        self.lands("train", self.tid)
        self.assertEqual(self.on_trunk("test_a.py", "later.txt"), ["test_a.py", "later.txt"], "other work: nobody refused it")

    def test_a_no_during_a_run_says_what_the_run_still_does_and_what_stops_it(self):
        notes = []

        def no(said):
            with c.lock(self.p.dir):
                meta = c.read_meta(self.p)
                notes.append(hitl._answer_in(self.p, meta, said, "no", "terminal")[0])
                c.write_meta(self.p, meta)
        self.overlap(no)
        self.assertIn("it lands nothing more of it", notes[0])
        self.assertIn("sampo pause --now", notes[0])

    def test_a_no_while_a_run_is_on_keeps_what_it_has_not_landed_off_the_trunk(self):
        two = self.lane(2, "test_b.py", trains.OK.format("B"))
        self.lands("train", f"{self.tid},{two}")
        yes = self.yes()
        said = self.lands("train", f"{self.tid},{two}", moves=lambda: self.answer(yes, "no"))[1]
        self.assertEqual(self.on_trunk("test_a.py", "test_b.py"), [], said)
        self.assertIn(f"you said no (ask {yes})", said)
        self.assertEqual({a for _, _, a in self.rows()}, {"no"}, "the yes does not come back over it")
        self.answer(yes, "yes")
        said = self.lands("train", f"{self.tid},{two}", moves=lambda: self.refuses(self.tid))[1]
        self.assertEqual(self.on_trunk("test_a.py", "test_b.py"), ["test_b.py"], said)

    def test_a_merge_at_the_door_stops_for_a_no_and_goes_on_for_a_later_yes(self):
        self.asked()
        with self.assertRaisesRegex(c.PolicyError, "said no"), self.door() as door:
            door.ask()
            no = self.refuses(self.tid)
            door.put(lambda: self.fail("merged"))
        self.answer(no, "yes")
        with self.door() as door, self.assertRaises(c.PolicyError):
            door.ask()  # nobody gave the first yes back over the no
        self.yes()
        with self.door() as door:
            door.ask()

            def merge():
                self.assertEqual(hitl.at_the_door(), "")
                self.answer(no, "no")
                self.assertIn("said no", hitl.at_the_door())
                self.answer(no, "yes")
                self.assertEqual(hitl.at_the_door(), "")
            door.put(merge)

    def test_a_yes_typed_at_the_lands_own_prompt_beats_an_older_no_and_not_a_later_one(self):
        with self.door() as door, self.assertRaises(c.PolicyError):
            door.ask()
        no = self.answer(hitl.pending_asks(self.p)[-1]["id"], "no")
        typed = (mock.patch.object(hitl, "agent_session", return_value=""), mock.patch.object(hitl, "_terminal_yes", return_value=True))
        with typed[0], typed[1], self.door() as door:
            door.ask()

            def merge():
                self.assertEqual(hitl.at_the_door(), "", "they said no, then yes")
                self.answer(no, "no")
                self.assertIn("said no", hitl.at_the_door())
            door.put(merge)
        with typed[0], typed[1], self.door() as door:
            door.ask()
            with door.scope():
                self.assertEqual(hitl.not_covered(self.p, self.tid, self.git("rev-parse", "HEAD", cwd=self.path)), "")

    def test_a_prompt_is_recorded_before_an_overdue_ask_that_git_has_to_judge(self):
        """The prompt hook has five seconds. An overdue ask that git must compare first would take the typed no down with it."""
        self.stage(PROCEED)
        self.refuses(self.tid)
        self.later(self.tid)
        for text in ("no {}", "how is it going?"):
            with self.subTest(text=text):
                self.lands("train", self.tid)
                with c.lock(self.p.dir):
                    meta = c.read_meta(self.p)
                    ask = meta["pending_asks"][-1]
                    ask.update(told=True, kept=None, late=None, expires=time.time() - 1)
                    with mock.patch.object(hitl, "_on_main", side_effect=AssertionError("git ran in the hook")):
                        hitl.resolve_asks(self.p, meta, text.format(ask["id"]))
                    c.write_meta(self.p, meta)
                typed = text.startswith("no")
                self.assertEqual((ask["id"], self.tid, "no") in self.rows(), typed)
                self.assertEqual(ask["id"] in [a["id"] for a in meta["pending_asks"]], not typed, "left for the next command")
                c.update_meta(self.p, stage_answers=[a for a in meta["stage_answers"] if a["id"] != ask["id"]])
        hitl._settle(self.p)
        self.assertIn((ask["id"], self.tid, "yes"), self.rows(), "other work: the next command settles it as before")

    def test_only_the_lane_with_a_newer_no_loses_its_part_of_a_yes(self):
        two = self.lane(2, "test_b.py", trains.OK.format("B"))
        no = []
        yes = self.overlap(lambda said: no.append(self.asked_again("no")), two)
        self.assertEqual(self.rows(), [(no[0], self.tid, "no"), (yes, two, "yes")])
        self.lands("train", f"{self.tid},{two}")
        self.assertEqual(self.on_trunk("test_a.py", "test_b.py"), ["test_b.py"])

    def test_a_run_without_the_pilot_asks_before_it_rebases_and_a_failed_try_keeps_the_yes(self):
        with mock.patch.object(serve, "_fm", return_value=SimpleNamespace(returncode=1)) as gates:
            held = serve._integrate(self.p, self.tid, self.path)
            self.assertIn("land stage asks", held)
            self.assertIsInstance(held, serve._Wait)
            gates.assert_not_called()
            said = self.yes()
            self.assertIn("the gates failed", serve._integrate(self.p, self.tid, self.path))
            self.assertEqual(self.answers(), [said], "nothing was merged, so the yes stands")
            gates.assert_called_once()

    def test_a_runs_own_merge_stops_at_the_review_hold_whatever_the_land_stage_said(self):
        def unreviewed():
            b = c.find_brief(self.p, self.tid)
            b.meta.pop("accepted_tip", None)
            c.save_brief(self.p, b)
        green = SimpleNamespace(returncode=0, stdout="", stderr="")
        self.assertIn("land stage asks", serve._integrate(self.p, self.tid, self.path))
        yes = self.yes()
        unreviewed()
        for mode in ("ask", "auto"):  # with the person's yes, and with nobody asked
            self.stage(mode)
            with self.subTest(mode=mode), mock.patch.object(serve, "_fm", return_value=green) as gates:
                self.assertIn(lanes.REVIEW_HELD, serve._integrate(self.p, self.tid, self.path))
                gates.assert_not_called()
                self.assertEqual((self.on_trunk("test_a.py"), self.answers()), ([], [yes]))

        def turned(*a, **kw):  # the review is taken back while the gates run
            unreviewed()
            return green
        self._stamp_tip(self.tid, self.path, reviewed=True, checked=True)
        with mock.patch.object(serve, "_fm", side_effect=turned) as gates:
            said = serve._integrate(self.p, self.tid, self.path)
        self.assertTrue(gates.called)
        self.assertEqual(self.on_trunk("test_a.py"), [], said)

    def test_a_run_lands_the_asked_commits_over_its_own_rebase_and_spends_the_yes(self):
        self.commit(self.repo, "trunk.txt")
        self.assertIn("land stage asks", serve._integrate(self.p, self.tid, self.path))
        self.yes()
        with mock.patch.object(serve, "_fm", return_value=SimpleNamespace(returncode=0, stdout="", stderr="")):
            said = serve._integrate(self.p, self.tid, self.path)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_a.py")), said)
        self.assertEqual(self.answers(), [])


class LandRoad(finished.LandCase):
    """`sampo lane land` itself, on lanes whose builder has finished."""
    stage, yes, answers, on_trunk, lands = Landing.stage, Landing.yes, Landing.answers, Landing.on_trunk, Landing.lands

    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        self.tid = self.ready(1, "one.txt")
        self.stage("ask")

    def ready(self, n, name):
        tid = self.lane(n, name, when=finished.OLD)
        self.audited(tid)
        self.returned(tid, f"Lane {n}")
        return tid

    def later(self):
        path = self.brief(self.tid).meta["lane"]
        with open(os.path.join(path, "later.txt"), "w") as f:
            f.write("x\n")
        self.git("add", "later.txt", cwd=path)
        with mock.patch.dict(os.environ, GIT_COMMITTER_DATE=finished.OLD, GIT_AUTHOR_DATE=finished.OLD):
            self.git("commit", "-qm", f"later ({self.tid})", cwd=path)
        self._stamp_tip(self.tid, path, reviewed=True, checked=True)
        self.record_clean_run(self.tid)

    def test_a_bare_land_leaves_the_lane_that_moved_and_takes_the_others(self):
        self.ready(2, "two.txt")
        with self.in_project():
            self.assertIn("land stage asks", self.lands("land")[1])
            self.yes()
            said = self.lands("land", moves=self.later)[1]
        self.assertEqual(self.on_trunk("one.txt", "later.txt", "two.txt"), ["two.txt"], said)
        self.assertFalse(str(self.brief(self.tid).meta.get("lane_stop") or "").startswith("refused"), "it waits, it is not parked")

    def test_a_lane_that_finishes_after_the_yes_is_asked_about_alone_and_the_others_land(self):
        two = self.ready(2, "two.txt")
        with self.in_project():
            self.assertIn("land stage asks", self.lands("land")[1])
            self.assertEqual(hitl.pending_asks(self.p)[-1]["task"], f"{self.tid},{two}")
            self.yes()
            three = self.ready(3, "three.txt")
            said = self.lands("land")[1]
            self.assertEqual(self.on_trunk("one.txt", "two.txt", "three.txt"), ["one.txt", "two.txt"], said)
            self.assertEqual([a["task"] for a in hitl.pending_asks(self.p)], [three])
            self.assertIn(f"{three} left out: the land stage asks", said)
            self.assertFalse(str(self.brief(three).meta.get("lane_stop") or "").startswith("refused"), "it waits, it is not parked")
            self.yes()
            said = self.lands("land")[1]
        self.assertEqual((self.on_trunk("three.txt"), self.answers()), (["three.txt"], []), said)

    def test_a_keep_waits_for_the_answer_about_a_lane_that_finished_later_and_lands_it_after_the_yes(self):
        rounds, two = [], []

        def between(p, seen, until, poll, retry=False, **kw):
            stop = str(self.brief(two[0]).meta.get("lane_stop") or "") if two else ""
            rounds.append((retry, self.on_trunk("one.txt", "two.txt"), stop.partition(" ")[0]))
            if len(rounds) == 1:
                two.append(self.ready(2, "two.txt"))
            elif len(rounds) == 2:
                self.yes()
            return "" if len(rounds) < 3 else "enough"
        with self.in_project():
            self.lands("land", "--keep")
            self.yes()
            with mock.patch.object(train, "_keep_stop", between):
                said = self.lands("land", "--keep")[1]
        self.assertEqual(rounds[0][1], ["one.txt"], said)
        self.assertEqual(rounds[1], (True, ["one.txt"], ""), f"it waits for its answer, and it is not parked: {said}")
        self.assertEqual(rounds[2][1], ["one.txt", "two.txt"], said)

    def test_a_keep_asks_again_for_a_lane_that_moved_and_lands_it_after_the_yes(self):
        rounds = []

        def between(p, seen, until, poll, retry=False, **kw):
            rounds.append((retry, self.on_trunk("one.txt", "later.txt")))
            if len(rounds) == 1:
                self.yes()
                return ""
            return "enough"
        with self.in_project():
            self.lands("land", "--keep")
            self.yes()
            with mock.patch.object(train, "_keep_stop", between):
                said = self.lands("land", "--keep", moves=self.later)[1]
        self.assertEqual(rounds, [(True, []), (rounds[-1][0], ["one.txt", "later.txt"])], said)
