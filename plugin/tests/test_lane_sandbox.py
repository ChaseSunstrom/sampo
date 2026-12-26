"""T-13991: a lane's headless worker, under its sandbox settings (serve._sandbox), cannot write the git config or hooks of
its repo, keeps its own worktree writable, and keeps the same deny list when an unattended run also grants Bash."""
import json
import os
import subprocess
import types
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c
from sampo import lanes, serve


def _lane(case):
    """(project, lane folder): a linked worktree of case's repo, the way a lane is made (its own branch)."""
    case.fm("init")
    p = c.find_project(case.repo)
    lane = os.path.join(os.path.realpath(case.repo) + ".lanes", "T-13991")  # the one shape a lane worker may write (serve._worker_tree)
    os.makedirs(os.path.dirname(lane), exist_ok=True)
    subprocess.run(["git", "-C", case.repo, "worktree", "add", "-q", "-b", "foreman/T-13991", lane], check=True,
                   capture_output=True)
    return p, lane


def _git_dir(p):
    """The repo's git common dir (realpath): where .git/config and the shared hooks live."""
    return os.path.realpath(c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())


def _real(paths):
    return {os.path.realpath(d) for d in paths}


class GitWrites(ForemanTestCase):
    """A lane write to the repo's .git/config or hooks is denied to the worker's sandbox."""

    def test_the_git_config_and_hooks_are_denied_to_a_lane_worker(self):
        p, lane = _lane(self)
        cfg = serve._sandbox(p, lane, "T-13991")
        deny = _real(cfg["filesystem"]["denyWrite"])
        self.assertIn(os.path.join(_git_dir(p), "config"), deny, "the shared .git/config is refused")
        self.assertIn(os.path.join(_git_dir(p), "hooks"), deny, "the shared hooks folder is refused")

    def test_the_lane_admin_config_worktree_is_denied_though_its_folder_is_writable(self):
        p, lane = _lane(self)
        cfg = serve._sandbox(p, lane, "T-13991")
        admin = os.path.join(_git_dir(p), "worktrees", os.path.basename(lane))
        self.assertIn(admin, _real(cfg["filesystem"]["allowWrite"]), "the lane's own admin folder is writable for its commits")
        self.assertIn(os.path.join(admin, "config.worktree"), _real(cfg["filesystem"]["denyWrite"]),
                      "its config.worktree is refused: git reads it as config")

    def _moves_nothing(self, *before_it):
        """The denied refs bound read-only by hand, as the worker's sandbox has them: git itself is asked, not the list. before_it: git
        commands run in the main checkout before the worker's policy is made."""
        import shutil

        from sampo import greenref, sandbox
        p, lane = _lane(self)
        if not sandbox.available()[0]:
            self.skipTest("no bubblewrap here")
        git_dir = _git_dir(p)
        trunk = c._git(p.root, "symbolic-ref", "-q", "HEAD").strip()
        before = c._git(p.root, "rev-parse", trunk).strip()
        subprocess.run(["git", "-C", p.root, "update-ref", "refs/foreman/shipped", before], check=True)
        for args in before_it:
            subprocess.run(["git", "-C", p.root, *args], check=True, capture_output=True)
        denied = serve._refs_denied(p, git_dir, True)
        self.assertLessEqual(set(denied), set(serve._sandbox(p, lane, "T-13991")["filesystem"]["denyWrite"]))
        self.assertNotIn(os.path.join(git_dir, *trunk.split("/")), serve._refs_denied(p, git_dir, False), "a serial worker commits on it")
        self.assertEqual(c._git(p.root, "rev-parse", trunk, fresh=True).strip(), before)

        def git(*args, at=lane):
            binds = [x for d in denied for x in ("--ro-bind", d, d)]
            return subprocess.run([shutil.which("bwrap"), "--dev-bind", "/", "/", *binds, "git", "-c", "user.name=t", "-c",
                                   "user.email=t@t", "-C", at, *args], capture_output=True, text=True, timeout=60)
        r = git("commit", "--allow-empty", "-q", "-m", "the lane's own work")
        self.assertEqual(r.returncode, 0, r.stderr)
        new = c._git(lane, "rev-parse", "HEAD", fresh=True).strip()
        self.assertNotEqual(new, before)
        for args in (("update-ref", trunk, new), ("tag", "v9"), ("replace", before, new), ("update-ref", greenref.HOOK_REF, new),
                     ("update-ref", "refs/remotes/origin/main", new), ("update-ref", "refs/foreman/shipped", new)):
            self.assertNotEqual(git(*args).returncode, 0, args)
        for args in (("symbolic-ref", "HEAD", "refs/heads/foreman/T-13991"), ("read-tree", "--empty")):  # the main checkout's own HEAD and index
            self.assertNotEqual(git(*args, at=p.root).returncode, 0, args)
        self.assertEqual(c._git(p.root, "symbolic-ref", "-q", "HEAD", fresh=True).strip(), trunk)
        self.assertEqual(c._git(p.root, "rev-parse", trunk, fresh=True).strip(), before)
        subprocess.run(["git", "-C", p.root, "commit", "--allow-empty", "-q", "-m", "the trunk goes on"], check=True, capture_output=True)

    def test_a_lane_worker_commits_but_moves_no_trunk_tag_replacement_or_green_ref(self):
        self._moves_nothing()

    def test_a_trunk_that_stands_only_in_packed_refs_is_held_too(self):  # as in the owner's own repository
        self._moves_nothing(("pack-refs", "--all"))

    def test_a_packed_trunk_whose_ref_is_locked_refuses_the_worker(self):
        p, _ = _lane(self)
        git_dir = _git_dir(p)
        trunk = c._git(p.root, "symbolic-ref", "-q", "HEAD").strip()
        subprocess.run(["git", "-C", p.root, "pack-refs", "--all"], check=True, capture_output=True)
        lock = os.path.join(git_dir, *trunk.split("/")) + ".lock"
        os.makedirs(os.path.dirname(lock), exist_ok=True)
        open(lock, "w").close()  # a git that writes it now, or one that died
        with mock.patch.object(serve, "REF_WAIT", 0.2), self.assertRaisesRegex(c.PolicyError, "locked"):
            serve._refs_denied(p, git_dir, True)
        self.assertTrue(os.path.isfile(lock), "another git's lock is not taken away")
        self.assertFalse(os.path.exists(lock[:-len(".lock")]))
        os.unlink(lock)
        self.assertIn(lock[:-len(".lock")], serve._refs_denied(p, git_dir, True))
        self.assertFalse(os.path.exists(lock))


def _failing(wanted, code=124, times=99):
    """c._git, but the calls whose words hold wanted end with code (124: git took too long), the first times of them."""
    real, left = c._git, [times]

    def git(root, *args, **kw):
        if wanted in " ".join(map(str, args)) and left[0]:
            left[0] -= 1
            r = subprocess.CompletedProcess(args, code, "", "timed out" if code == 124 else "fatal: broken")
            return r if kw.get("proc") else kw.get("fail", "")
        return real(root, *args, **kw)
    return mock.patch.object(c, "_git", git)


class TrunkAnswers(ForemanTestCase):
    """T-13991, second review: a git that fails is never read as "there is no such ref"."""

    def test_a_git_that_does_not_answer_refuses_the_worker(self):
        p, _ = _lane(self)
        git_dir = _git_dir(p)
        trunk = c._git(p.root, "symbolic-ref", "-q", "HEAD").strip()
        subprocess.run(["git", "-C", p.root, "pack-refs", "--all"], check=True, capture_output=True)
        for wanted in ("symbolic-ref", "--verify " + trunk, "--verify refs/heads/master", "--verify refs/foreman/shipped"):
            for code in (124, 128):
                with self.subTest(call=wanted, code=code), _failing(wanted, code), mock.patch.object(serve, "ASK_AGAIN", 0.0), \
                        self.assertRaisesRegex(serve.TrunkUnsure, "no answer"):
                    serve._refs_denied(p, git_dir, True)
        self.assertFalse(os.path.exists(os.path.join(git_dir, *trunk.split("/")) + ".lock"))
        self.assertIn(os.path.join(git_dir, *trunk.split("/")), serve._refs_denied(p, git_dir, True), "no master and nothing shipped is an answer")

    def test_the_main_checkout_must_stand_on_something(self):
        p, _ = _lane(self)
        git_dir = _git_dir(p)
        subprocess.run(["git", "-C", p.root, "checkout", "-q", "--detach"], check=True, capture_output=True)
        self.assertIn(os.path.join(git_dir, "HEAD"), serve._refs_denied(p, git_dir, True), "a plain commit is fine")
        subprocess.run(["git", "-C", p.root, "symbolic-ref", "HEAD", "refs/heads/nowhere"], check=True)
        with self.assertRaisesRegex(c.PolicyError, "nowhere"):
            serve._refs_denied(p, git_dir, True)

    def test_reftable_is_said_when_a_worker_starts(self):
        import contextlib
        import io
        p, _ = _lane(self)
        os.makedirs(os.path.join(_git_dir(p), "reftable"))
        with contextlib.redirect_stderr(io.StringIO()) as said, mock.patch.object(serve, "_REFTABLE_SAID", set()):
            self.assertEqual(serve._refs_denied(p, _git_dir(p), True), [])
            serve._refs_denied(p, _git_dir(p), True)
        self.assertEqual(said.getvalue().count("reftable"), 1)


class TrunkWatched(ForemanTestCase):
    """T-13991, second review: what a worker did to the trunk is looked at after its run, whatever held or did not hold it."""

    def setUp(self):
        super().setUp()
        self.p, self.lane = _lane(self)
        self.trunk = c._git(self.p.root, "symbolic-ref", "-q", "HEAD").strip()

    def git(self, *args, at=None):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", at or self.p.root, *args], check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, at, text):
        self.git("commit", "--allow-empty", "-q", "-m", text, at=at)
        return self.git("rev-parse", "HEAD", at=at)

    def watch(self):
        return serve._TrunkWatch(self.p, self.lane, "T-13991")

    def test_a_trunk_packed_in_the_middle_of_a_run_is_held_again_at_the_next_look(self):
        w = self.watch()
        self.git("pack-refs", "--all")
        path = os.path.join(_git_dir(self.p), *self.trunk.split("/"))
        self.assertFalse(os.path.exists(path))
        w.look()
        self.assertTrue(os.path.isfile(path))
        self.assertIsNone(w.moved())

    def test_a_look_never_ends_a_run(self):
        w = self.watch()
        self.git("pack-refs", "--all")
        open(os.path.join(_git_dir(self.p), *self.trunk.split("/")) + ".lock", "w").close()
        with mock.patch.object(serve, "REF_WAIT", 0.0):
            w.look()

    def test_ordinary_work_is_no_finding(self):
        w = self.watch()
        one = self.commit(self.lane, "the lane's work")
        w.look()
        self.commit(self.p.root, "the lead's own commit")
        w.look()
        self.git("merge", "-q", self.trunk.rpartition("/")[2], "-m", "trunk into lane", at=self.lane)  # the lane takes the trunk in
        w.look()
        self.assertIsNone(w.moved())
        base = self.git("rev-parse", "HEAD")
        self.git("merge", "-q", "--no-ff", "-m", "land", "foreman/T-13991")
        self.assertIn("no land recorded", w.moved()["why"])
        lanes.log_landed(self.p, "T-13991", base, self.git("rev-parse", "HEAD"))
        self.assertIsNone(w.moved(), "a land recorded it")

    def test_a_lane_that_only_took_the_trunk_in_is_no_finding(self):
        w = self.watch()
        self.commit(self.p.root, "the lead's own commit")
        w.look()
        self.git("merge", "-q", "--ff-only", self.trunk.rpartition("/")[2], at=self.lane)
        w.look()
        self.assertIsNone(w.moved())

    def test_each_change_nobody_explains_names_the_old_and_the_way_back(self):
        old = self.commit(self.p.root, "the last good one")
        w = self.watch()
        self.git("merge", "-q", "--ff-only", old, at=self.lane)
        new = self.commit(self.lane, "by mistake on the trunk")
        self.git("update-ref", self.trunk, new, at=self.lane)
        w.look()
        for change, says in ((None, "no land recorded"), (("update-ref", self.trunk, old + "~1"), "no longer holds"),
                             (("update-ref", "-d", self.trunk), "is gone")):
            if change:
                self.git(*change)
            with self.subTest(says=says):
                got = w.moved()
                self.assertIn(says, got["why"])
                self.assertEqual(got["old"], old)
                self.assertIn(old, got["look"])
                self.git(*got["back"].split()[1:])  # the command as it is given
                self.assertEqual(self.git("rev-parse", self.trunk), old)
                self.assertIsNone(w.moved())
        self.git("symbolic-ref", "HEAD", "refs/heads/foreman/T-13991")
        got = w.moved()
        self.assertEqual(got["new"], "refs/heads/foreman/T-13991")
        self.git(*got["back"].split()[1:])
        self.assertIsNone(w.moved())

    def test_a_check_that_git_does_not_answer_is_said_and_one_slip_is_not(self):
        w = self.watch()
        self.commit(self.p.root, "the lead's own commit")
        with mock.patch.object(serve, "ASK_AGAIN", 0.0):
            with _failing("merge-base"):
                self.assertIn("could not be checked", w.moved()["why"])
            with _failing("merge-base", times=1):
                self.assertIsNone(w.moved(), "asked a second time")

    def test_the_mark_holds_this_lanes_merge_until_it_is_taken_off(self):
        self.fm("task", "new", "x", "--type", "FIX", "--tier", "S")
        b = c.load_briefs(self.p)[0]
        serve._trunk_notice(self.p, b.id, self.lane, {"ref": self.trunk, "old": "1" * 40, "new": "2" * 40, "why": "the trunk went",
                                                      "look": "git log A..B", "back": "git update-ref X"})
        main, tip = self.p.root, self.git("rev-parse", "HEAD", at=self.lane)
        held = lanes.land_holds(self.p, c.find_brief(self.p, b.id), main, tip, review=False, self_gate=False)
        self.assertIn("1" * 40, str(held))
        for verb in (("next",), ("state",)):
            said = self.fm(*verb).stdout
            for part in ("TRUNK CHANGED", b.id, "1" * 40, "2" * 40, "git log A..B", "git update-ref X"):
                self.assertIn(part, said, verb)
        self.assertEqual(len(c.ledger_events(self.p, ("run_trunk_moved",))), 1)
        self.fm("task", "set", b.id, "trunk_moved=")
        self.assertNotIn("TRUNK CHANGED", self.fm("next").stdout + self.fm("state").stdout)
        self.assertNotIn("1" * 40, str(lanes.land_holds(self.p, c.find_brief(self.p, b.id), main, tip, review=False, self_gate=False)))


class WorktreeWrite(ForemanTestCase):
    """A worker's write to its own worktree is allowed, and the lane is not on the deny list."""

    def test_the_lane_worktree_is_writable_and_not_denied(self):
        p, lane = _lane(self)
        cfg = serve._sandbox(p, lane, "T-13991")
        self.assertIn(lane, _real(cfg["filesystem"]["allowWrite"]))
        self.assertNotIn(lane, _real(cfg["filesystem"]["denyWrite"]), "the worker's own worktree is writable, never denied")


class DenyWithBash(ForemanTestCase):
    """A headless lane worker's --settings carries its permissions block (unattended: deny instead of prompting, which is
    the one tool rule trunk gives a lane worker: no Bash grant of its own) and the sandbox block, whose deny list still
    applies beside it. Bash runs inside that sandbox, so the deny list is what a shell in the lane meets."""

    def test_the_deny_list_still_applies_beside_the_worker_permissions(self):
        p, lane = _lane(self)
        args = types.SimpleNamespace(permission_mode=None, sandbox=False, no_sandbox=False, unattended=True,
                                     max_usd=None, stall_usd=None)
        with mock.patch.object(serve, "_sandbox_available", lambda: True), \
                mock.patch.object(serve, "_prompt", lambda *a, **kw: "x"), \
                mock.patch.dict(os.environ, {"ANTHROPIC_BASE_URL": "https://api.anthropic.com"}):
            argv = serve._claude_cmd(p, types.SimpleNamespace(id="T-13991", tier="S"), args, {}, cwd=lane)
        cfg = json.loads(argv[argv.index("--settings") + 1])
        self.assertTrue(cfg.get("permissions", {}).get("denyInsteadOfPrompting"), "the unattended permissions block rides along")
        deny = _real(cfg["sandbox"]["filesystem"]["denyWrite"])
        self.assertIn(os.path.join(_git_dir(p), "config"), deny, "the git config stays denied beside the permissions block")
        self.assertIn(os.path.join(_git_dir(p), "hooks"), deny, "the hooks stay denied beside the permissions block")
