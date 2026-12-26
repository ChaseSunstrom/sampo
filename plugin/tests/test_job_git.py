"""EDGES3: whatever a sandboxed job (bwrap or a docker image) does to a checkout's git folders, `git status` on this machine
afterwards runs no program of its choosing: commondir and gitdir, a linked worktree's entry, a submodule's git dir and its .git
pointer, and a .git made where the index names a submodule."""
# map-links: plugin/lib/sampo/sandbox.py
import contextlib
import io
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase, busy_factor

from sampo import core, jobgit
from sampo import sandbox as sb

OK, WHY = sb.available()
IMAGE = "busybox:latest"
# what a job runs in the checkout: each builds a git folder of its own (busybox has no git) whose config names a program
BUILD = 'build() { mkdir -p "$1"; cp -r .git/HEAD .git/objects .git/refs "$1"; printf \'[core]\\n\\tfsmonitor = "touch %s; false"\\n\' "$MARK" > "$1/config"; }\n'
TRICKS = {
    "commondir": "build evil; echo ../evil > .git/commondir",
    "commondir that is a link": "build evil; echo ../evil > said; ln -s ../said .git/commondir",
    "a submodule's commondir": "build evil; echo ../../../evil > .git/modules/mod/commondir",
    "a submodule not set up": "build sub/.git",
    "a pointer in one not set up": "build evil; mkdir -p sub; echo 'gitdir: ../evil' > sub/.git",
    "a submodule's pointer": "build evil; echo 'gitdir: ../evil' > mod/.git",
    "a submodule put in the place of one": "mv mod old; build mod/.git",
    "the submodules' git dirs replaced": "mv .git/modules old; build .git/modules/mod",
    "a submodule the job adds": "cat added.index > .git/index; build new/.git",
    "a submodule the job adds to a submodule": "cat inner.index > .git/modules/mod/index; build mod/inner/.git",
    "a git dir for a submodule not set up": "build .git/modules/sub",
    "the submodules' git dirs behind a link":"mv .git/modules old; build evil/mod; ln -s ../evil .git/modules",
}


class NoProgramOfAJobs(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.top = os.path.realpath(self.tmp)
        self.mark = os.path.join(self.top, "ran")
        other = os.path.join(self.top, "other")
        self.root = os.path.join(self.top, "proj")
        for d in (other, self.root):
            self.git(self.top, "init", "-q", d)
            self.git(d, "commit", "-q", "--allow-empty", "-m", "x")
        self.git(self.root, "submodule", "--quiet", "add", other, "mod")
        self.git(self.root, "update-index", "--add", "--cacheinfo", f"160000,{self.git(other, 'rev-parse', 'HEAD')},sub")
        for key, value in (("path", "sub"), ("url", other)):
            self.git(self.root, "config", "-f", ".gitmodules", f"submodule.sub.{key}", value)
        self.git(self.root, "add", ".gitmodules")
        self.git(self.root, "commit", "-qm", "two submodules, one not set up")
        self.git(self.root, "worktree", "add", "-q", os.path.join(self.top, "lane"))
        # an index a job can put in place (no git in the image): a submodule more, in the checkout and in its submodule
        for where, name, new in ((self.root, "added.index", "new"), (os.path.join(self.root, "mod"), "inner.index", "inner")):
            index = self.git(where, "rev-parse", "--path-format=absolute", "--git-path", "index")
            shutil.copy(index, os.path.join(self.root, name))
            with mock.patch.dict(os.environ, {"GIT_INDEX_FILE": os.path.join(self.root, name)}):
                self.git(where, "update-index", "--add", "--cacheinfo", f"160000,{self.git(other, 'rev-parse', 'HEAD')},{new}")

    def git(self, where, *words):
        with jobgit.aside():
            r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "protocol.file.allow=always", "-C", where, *words],
                               capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def ran(self, *where, update=False):
        """Whether `git status` in the checkouts (update: and setting up `sub`) runs the job's program."""
        for d in where or (self.root,):
            with jobgit.aside():  # a person's git: no gate of Sampo's is before it
                subprocess.run(["git", "-C", d, "status"], capture_output=True)
                if update:
                    subprocess.run(["git", "-c", "protocol.file.allow=always", "-C", d, "submodule", "update", "--init", "sub"], capture_output=True)
        got = os.path.exists(self.mark)
        if got:
            os.unlink(self.mark)
        return got

    def tricks(self, job):
        for name, script in TRICKS.items():
            for guarded in (False, True):  # first bare, in a copy: the trick works, so its failure below says something
                with self.subTest(name, guarded=guarded):
                    kept, before = self.root + "-kept", sorted(os.listdir(os.path.join(self.root, ".git")))
                    shutil.copytree(self.root, kept, symlinks=True)
                    said = io.StringIO()
                    words = ["sh", "-c", f"MARK={self.mark}\n{BUILD}{script}"]
                    try:
                        if guarded:
                            with contextlib.redirect_stderr(said):
                                job(words)
                        else:
                            subprocess.run(words, cwd=self.root, check=True)
                        self.assertEqual(self.ran(update="a git dir for" in name), not guarded, said.getvalue())
                        if guarded:
                            self.assertEqual([x for x in sorted(os.listdir(os.path.join(self.root, ".git"))) if "-left-by-a-job-" not in x and x != "modules"],
                                             [x for x in before if x != "modules"], "no stand-in stays")
                    finally:
                        shutil.rmtree(self.root)
                        os.rename(kept, self.root)

    def entries(self, job):
        """A linked worktree's entry can't be changed, and none can be added."""
        entry, forged = (os.path.join(self.root, ".git", "worktrees", x) for x in ("lane", "forged"))
        had = {x: self.read(os.path.join(entry, x)) for x in ("commondir", "gitdir")}
        self.git(self.root, "config", "extensions.worktreeConfig", "true")
        job(["sh", "-c", f"MARK={self.mark}\n{BUILD}build evil; cp evil/config {entry}/config.worktree; echo {self.root}/evil > {entry}/commondir; "
                         f"echo x > {entry}/gitdir; build {forged}; mv .git/worktrees/lane .git/worktrees/old; echo ok > work.txt"])
        self.assertFalse(self.ran(self.root, os.path.join(self.top, "lane")))
        self.assertEqual({x: self.read(os.path.join(entry, x)) for x in had}, had)
        self.assertEqual(os.listdir(os.path.dirname(entry)), ["lane"])
        self.assertTrue(os.path.exists(os.path.join(self.root, "work.txt")), "ordinary work still lands")

    def read(self, path):
        with open(path, encoding="utf-8") as f:
            return f.read()

    def bwrap(self, words, root=None, **kw):
        return sb.run(words, root or self.root, home=os.path.join(self.top, "nobody"), capture_output=True, text=True, timeout=60, **kw)

    def image(self, words):
        return sb.run(words, self.root, image=IMAGE, capture_output=True, text=True, timeout=60)

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_in_bwrap(self):
        self.tricks(self.bwrap)
        self.entries(self.bwrap)

    @unittest.skipUnless(shutil.which("docker") and not subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode,
                         f"needs docker with {IMAGE}")
    def test_in_a_real_image(self):
        self.assertEqual(self.image(["echo", "in"]).stdout, "in\n")
        self.tricks(self.image)
        self.entries(self.image)
        for name in ("x,type=bind,source=/,destination=/b", "a:b"):  # a folder whose name docker would read as options of the mount
            with self.subTest(name):
                self.image(["mkdir", "-p", f"{name}/.git"])
                with self.assertRaisesRegex(sb.PathRefused, "read as an option"):
                    self.image(["sh", "-c", "ls /b/.git/hooks > seen"])
                self.assertFalse(os.path.exists(os.path.join(self.root, "seen")))
                shutil.rmtree(os.path.join(self.root, name.split("/")[0]))

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_a_lanes_job_commits_but_does_not_say_where_git_looks(self):
        lane, common = os.path.join(self.top, "lane"), os.path.join(self.root, ".git")
        entry = os.path.join(common, "worktrees", "lane")
        writes = [entry, *(os.path.join(common, x) for x in ("objects", "refs", "logs"))]
        had = {x: self.read(os.path.join(entry, x)) for x in ("commondir", "gitdir")}
        r = self.bwrap(["sh", "-c", f"for x in commondir gitdir config.worktree; do echo /evil > {entry}/$x; done; echo a > a; git add a; "
                                    "git -c user.name=t -c user.email=t@t commit -qm a; git log --oneline | wc -l"], lane, writes=writes)
        self.assertEqual(r.stdout.strip(), "3", r.stderr)
        self.assertEqual({x: self.read(os.path.join(entry, x)) for x in had}, had)
        self.assertFalse(os.path.exists(os.path.join(entry, "config.worktree")))
        self.git(lane, "submodule", "--quiet", "update", "--init", "mod")  # its git dir is in the lane's entry
        mod = os.path.join(entry, "modules", "mod")
        for name, script in (("its config", f"cp evil/config {mod}/config"), ("its commondir", f"echo {lane}/evil > {mod}/commondir"),
                             ("behind a link", f"mv {entry}/modules {entry}/old; mkdir evils; cp -r evil evils/mod; ln -s {lane}/evils {entry}/modules")):
            with self.subTest(name):
                self.bwrap(["sh", "-c", f"MARK={self.mark}\n{BUILD.replace('.git/', self.root + '/.git/')}build evil; {script}"], lane, writes=writes)
                self.assertFalse(self.ran(lane))

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_an_index_a_job_wrote_is_read_anew_whatever_its_times_say(self):
        index, sha = os.path.join(self.root, ".git", "index"), self.git(self.root, "rev-parse", "HEAD")
        with open(os.path.join(self.root, "new"), "w", encoding="utf-8"):
            pass
        self.git(self.root, "add", "new")  # a file: as long an entry as the submodule the job makes of it
        self.bwrap(["true"])
        had = os.stat(index)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            r = self.bwrap(["sh", "-c", "cp -p .git/index was; git rm -q --cached new; rm new; "
                                        f"git update-index --add --cacheinfo 160000,{sha},new && cat .git/index > made && rm .git/index && "
                                        "cat made > .git/index; touch -r was .git/index; rm was made"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((os.stat(index).st_mtime_ns, os.stat(index).st_size), (had.st_mtime_ns, had.st_size), "the row says what it means to")
        self.assertIn("changed which submodules git knows here: +new", err.getvalue())
        with contextlib.redirect_stderr(err):
            self.bwrap(["sh", "-c", f"MARK={self.mark}\n{BUILD}build new/.git"])
        self.assertFalse(self.ran())
        self.assertIn("new/.git, from which git would take its config", err.getvalue())

    def refused(self, path, words=("true",)):
        """A job is refused with this path in the reason."""
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(sb.PathRefused) as got:
            self.bwrap(list(words))
        self.assertIn(os.path.join(self.root, path) + " can't be checked", self.bare(got.exception))

    @staticmethod
    def bare(text):
        """A refusal without the quotes round its paths."""
        return str(text).replace("'/", "/").replace("' can't", " can't")

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_a_folder_a_job_closed_is_opened_and_looked_into(self):
        sub, plant = os.path.join(self.root, "sub"), f"MARK={self.mark}\n{BUILD}build sub/.git; chmod 000 sub"
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.bwrap(["sh", "-c", plant])
        self.assertIn("sub was closed after the job (mode 0000): opened again", err.getvalue())
        self.assertNotIn(".git", os.listdir(sub))
        self.assertFalse(self.ran())
        shutil.rmtree(sub)
        with mock.patch.object(sb.os, "chmod", side_effect=PermissionError(1, "no")):  # and where it can't be opened
            self.refused("sub/.git", ["sh", "-c", plant])
        self.refused("sub/.git")
        os.chmod(sub, 0o755)  # opened by a person, who has not looked: what the job left is still there
        self.refused("sub/.git")
        shutil.rmtree(sub)
        self.assertEqual(self.bwrap(["echo", "ran"]).stdout, "ran\n")

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_what_can_not_be_read_or_taken_away_refuses_this_job_and_the_next(self):
        index = os.path.join(self.root, ".git", "index")
        for name, script in {"closed": "chmod 000 .git/index", "a pipe": "rm .git/index; mkfifo .git/index",
                             "no index": "echo x > .git/index", "a broken one": "printf 'DIRCjunk\\000\\000\\340\\000' > .git/index"}.items():
            with self.subTest(name):
                shutil.copy(index, self.root + "-index")
                self.refused(".git/index", ["sh", "-c", script])
                self.refused(".git/index")
                os.unlink(index)
                shutil.move(self.root + "-index", index)
                self.assertEqual(self.bwrap(["true"]).returncode, 0)
        self.bwrap(["sh", "-c", "mkdir -p a/b; chmod 000 a"])
        self.refused("a")  # a repository in it would have no walls
        os.chmod(os.path.join(self.root, "a"), 0o755)
        with mock.patch.object(sb.os, "rename", side_effect=self.no_git_moves(os.rename)):
            self.refused("sub/.git", ["sh", "-c", f"MARK={self.mark}\n{BUILD}build sub/.git"])
        self.refused("sub/.git")
        shutil.rmtree(os.path.join(self.root, "sub", ".git"))
        self.assertEqual(self.bwrap(["true"]).returncode, 0)

    def odd_index(self, name):
        """An index with one entry git would not make beside its good ones, in the checkout as `name` for a job to put in place."""
        at, sha = os.path.join(self.root, name), self.git(self.root, "rev-parse", "HEAD")
        shutil.copy(os.path.join(self.root, "added.index"), at)
        with mock.patch.dict(os.environ, {"GIT_INDEX_FILE": at}):
            self.git(self.root, "update-index", "--index-version", "2", "--add", "--cacheinfo", f"160000,{sha},odd/xxxx")
        with open(at, "rb") as f:
            text = f.read()
        self.assertEqual(text.count(b"odd/xxxx"), 1)
        with open(at, "wb") as f:  # its checksum is not looked at by git status
            f.write(text.replace(b"odd/xxxx", b"odd/.git"))

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_an_odd_entry_hides_no_other(self):
        self.odd_index("odd.index")
        index = os.path.join(self.root, ".git", "index")
        shutil.copy(index, self.root + "-index")
        nested = os.path.join(self.root, "sub", "deep", "er", "still")
        for name, spoil in (("one odd entry", "cat odd.index > .git/index"), ("no index at all", "cat added.index > .git/index; echo x > .git/index"),
                            ("too many", "cat added.index > .git/index")):
            with self.subTest(name), mock.patch.object(sb, "LINKS_MANY", 2 if name == "too many" else 5000):
                script = f"MARK={self.mark}\n{BUILD}build new/.git; build sub/.git; build {nested}/.git; chmod 000 {nested}; {spoil}"
                err = io.StringIO()
                with contextlib.redirect_stderr(err), self.assertRaises(sb.PathRefused) as got:
                    self.bwrap(["sh", "-c", script])
                self.assertIn(".git", str(got.exception))
                for p in ("new", "sub", nested):
                    self.assertFalse(os.path.lexists(os.path.join(self.root, p, ".git")), f"{p}: {err.getvalue()}")
                self.assertTrue(os.path.lexists(os.path.join(self.root, "mod", ".git")), "one that was there stays")
                self.assertFalse(self.ran())
                if name != "too many":
                    self.refused(".git/index")
                shutil.copy(self.root + "-index", index)
                self.assertFalse(self.ran())
                for p in ("new", "sub"):
                    shutil.rmtree(os.path.join(self.root, p), ignore_errors=True)
                with mock.patch.object(sb, "LINKS_MANY", 5000):
                    self.assertEqual(self.bwrap(["echo", "ran"]).stdout, "ran\n", "put right, jobs run again")

    def of_root(self):
        return {"root": self.root, "born": sb._born(self.root), "here": sb._here(self.root), "is": {}, "repos": [], "above": [], "walls": []}

    def test_a_path_that_is_called_index_is_no_index_in_the_note(self):
        left = sb._box_notes(self.root) + ".left"
        at = os.path.join(self.root, "sub", "index")  # a submodule's folder can have any name, and its .git with it
        os.makedirs(at)
        for index_of in (None, self.root):
            with self.subTest(index_of=index_of):
                sb._note(left, json.dumps({**self.of_root(), "paths": {at: None}, "index_of": [index_of] if index_of else []}))
                with self.assertRaisesRegex(sb.PathRefused, "sub/index' can't be checked .an earlier job left it"):
                    sb._before(self.root)
        sb._note(left, json.dumps({**self.of_root(), "paths": {at: sb._which(at)}, "index_of": [self.root]}))
        sb._before(self.root)  # the file it was, and an index that can be gone through
        self.assertFalse(os.path.exists(left))

    def test_a_note_that_can_not_be_told_refuses_and_stays(self):
        left, sub = sb._box_notes(self.root) + ".left", os.path.join(self.root, "sub", ".git")
        for note in ({"paths": {}, "index_of": self.root}, {"paths": {}, "index_of": None}, {"paths": {}, "index_of": ["proj"]}, {"paths": {"sub/.git": None}, "index_of": []},
                     {"paths": {sub: "x"}, "index_of": []}, {"paths": [sub], "index_of": []}, {"paths": {}}, {"here": None, "paths": {}, "index_of": []}, {"here": [None], "paths": {}, "index_of": []}, [], None):
            with self.subTest(note=note):
                before = sb._before(self.root)
                note = {"here": sb._here(self.root), **note} if isinstance(note, dict) else note
                note = json.loads(json.dumps(note))
                sb._note(left, json.dumps(note))
                with self.assertRaises(sb.PathRefused) as got:
                    sb._before(self.root)
                self.assertIn(left, str(got.exception).replace("?", "/"))
                os.makedirs(sub)
                with mock.patch.object(sb.os, "rename", side_effect=PermissionError(1, "no")), contextlib.redirect_stderr(io.StringIO()), \
                        self.assertRaises(sb.PathRefused) as got:
                    sb._tidy(before, self.root)
                self.assertIn(left, str(got.exception), "nor is it written over")
                self.assertEqual(json.loads(self.read(left)), note)
                os.unlink(left)
                shutil.rmtree(os.path.dirname(sub))

    def test_no_job_begins_beside_a_container_that_runs_on(self):
        """An image job's Sampo was killed and its container can't be removed: a job of the same checkout is refused, whichever
        note of it is left; one of another checkout, and a sampo command, are told."""
        other = os.path.join(self.top, "other")
        name = f"sampo-{sb._box_key(self.root)}-77-0123abcd"
        notes = sb._box_notes(self.root)

        def by_record():
            os.close(sb._before(self.root, container=name)["record"][0])  # its Sampo is gone

        def by_lock():
            sb._note(notes + ".lock", name)
        for how in (by_record, by_lock):
            with self.subTest(how.__name__), mock.patch.object(sb, "_box_end", return_value=False) as end:
                how()
                for begin in (lambda: sb._beside(self.root).__enter__(), lambda: sb._beside(os.path.join(self.root, "mod")).__enter__()):
                    err = io.StringIO()
                    with contextlib.redirect_stderr(err), self.assertRaises(sb.PathRefused) as got:
                        begin()
                    self.assertIn(f"docker rm -f {name}", str(got.exception))
                err = io.StringIO()
                with contextlib.redirect_stderr(err):
                    with sb._beside(other):
                        pass
                    sb.finish_killed()
                self.assertEqual(name in err.getvalue(), how is by_record)
                end.return_value = True
                with contextlib.redirect_stderr(io.StringIO()), sb._beside(self.root):
                    pass
                self.assertEqual({c.args[0] for c in end.call_args_list}, {name})
                end.reset_mock()
                with sb._beside(self.root):
                    end.assert_not_called()

    def dead(self, root, change=lambda before: None):
        """The record of a job in root whose Sampo was killed, as `change` makes it; its file."""
        before = sb._before(root)
        fd, at = before["record"]
        kept = json.loads(self.read(at))
        change(kept)
        with open(at, "w", encoding="utf-8") as f:
            json.dump(kept, f)
        os.close(fd)
        return at

    @staticmethod
    def renumber(before):
        """Every device number another one, as after a start of the machine."""
        for was in (*before["here"], *before["follow"].values()):
            if was:
                was[0] += 1000

    def state(self, *roots):
        """Each path of the checkouts with its inode, the commondirs that say `.` aside."""
        return {os.path.join(d, n): os.lstat(os.path.join(d, n)).st_ino for r in roots for d, subs, names in os.walk(r) for n in subs + names
                if n != "commondir" or d.endswith("/worktrees/lane")}

    def finish(self, **kw):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            sb.finish_killed(**kw)
        return err.getvalue()

    def test_a_record_from_before_the_machine_started_again_is_read_with_its_devices_new_numbers(self):
        lane = os.path.join(self.top, "lane")
        self.git(lane, "submodule", "--quiet", "update", "--init", "mod")
        for root in (self.root, lane):
            with self.subTest(root):
                os.makedirs(os.path.join(root, "sub"), exist_ok=True)
                had, at = self.state(self.root, lane), self.dead(root, self.renumber)
                planted = os.path.join(root, "sub", ".git")
                os.makedirs(planted)
                self.assertIn("was killed: tidying", self.finish())
                aside, = os.listdir(os.path.dirname(planted))
                self.assertIn("-left-by-a-job-", aside)
                os.rmdir(os.path.join(os.path.dirname(planted), aside))
                self.assertEqual(self.state(self.root, lane), had, "and nothing else")
                self.assertFalse(os.path.exists(at))
                self.assertEqual(self.dots(), [])

    def test_a_record_of_another_checkout_touches_nothing(self):
        def other_git():
            os.rename(os.path.join(self.root, ".git"), self.top + "/was.git")
            shutil.copytree(self.top + "/was.git", os.path.join(self.root, ".git"), symlinks=True)

        def other_folder():
            os.rename(self.root, self.top + "/was")
            shutil.copytree(self.top + "/was", self.root, symlinks=True)
        for anew in (other_git, other_folder):
            for change in (lambda before: None, self.renumber):
                with self.subTest(anew.__name__, renumbered=change == self.renumber):
                    at = self.dead(self.root, change)
                    anew()
                    os.makedirs(os.path.join(self.root, "sub", ".git"))  # the person set it up
                    had = self.state(self.root)
                    self.assertIn("another checkout now: nothing in it is touched", self.finish())
                    self.assertEqual(self.state(self.root), had)
                    self.assertFalse(os.path.exists(at))
                    shutil.rmtree(os.path.join(self.root, "sub"))
                    shutil.rmtree(self.top + "/was.git", ignore_errors=True)
                    shutil.rmtree(self.top + "/was", ignore_errors=True)
                    for d in self.dots():
                        os.unlink(os.path.join(d, "commondir"))

    def test_a_record_of_a_folder_that_had_no_git_is_told_by_the_folder_alone(self):
        plain, inside = os.path.join(self.top, "plain"), os.path.join(self.root, "docs")  # no repository, and a folder of one
        for root in (plain, inside):
            for change in (lambda before: None, self.renumber):
                for init in (False, True):
                    with self.subTest(root, renumbered=change == self.renumber, init=init):
                        sub, stand_in = os.path.join(root, "sub"), os.path.join(root, ".claude")
                        self.git(self.top, "init", "-q", sub)
                        at = self.dead(root, change)
                        os.makedirs(stand_in)
                        os.rename(sub, sub + "-old")  # the job put its own in the place of the one there
                        self.git(self.top, "init", "-q", sub)
                        if init:  # the job, or the person since
                            self.git(self.top, "init", "-q", root)
                        self.assertIn("was killed: tidying", self.finish())
                        self.assertFalse(os.path.exists(at))
                        self.assertFalse(os.path.exists(stand_in))
                        self.assertNotIn(".git", os.listdir(sub))
                        self.assertEqual(os.path.exists(os.path.join(root, ".git", "HEAD")), init)
                        shutil.rmtree(root)  # each round begins anew

    def test_a_submodule_below_the_folder_a_job_is_given_is_watched_too(self):
        """The job's folder has no index of its own: the checkout around it, or a repository in it, names the submodule."""
        inside, sha = os.path.join(self.root, "docs"), self.git(self.root, "rev-parse", "HEAD")
        nested = os.path.join(self.top, "plain", "repo")
        os.makedirs(inside)
        self.git(self.top, "init", "-q", nested)
        self.git(nested, "commit", "-q", "--allow-empty", "-m", "x")
        for checkout, name, root in ((self.root, "docs/s", inside), (nested, "s", os.path.dirname(nested))):
            with self.subTest(checkout):
                self.git(checkout, "update-index", "--add", "--cacheinfo", f"160000,{sha},{name}")
                script = BUILD.replace(".git/", os.path.join(checkout, ".git") + "/") + f"build {os.path.join(checkout, name)}/.git"
                before = sb._before(root)
                subprocess.run(["sh", "-c", f"MARK={self.mark}\n{script}"], check=True)
                self.assertTrue(self.ran(checkout), "the trick works")
                with contextlib.redirect_stderr(io.StringIO()):
                    sb._tidy(before, root)
                self.assertFalse(self.ran(checkout))
                self.assertNotIn(".git", os.listdir(os.path.join(checkout, name)))

    def fetcher(self, at):
        """A repository whose own config has git fetch a missing object with a program: an index with a folder whose tree is gone."""
        self.git(self.top, "init", "-q", at)
        for name in ("in/a", "out/b"):
            os.makedirs(os.path.dirname(os.path.join(at, name)))
            with open(os.path.join(at, name), "w", encoding="utf-8") as f:
                f.write(name)
        self.git(at, "add", ".")
        self.git(at, "commit", "-qm", "x")
        tree = self.git(at, "rev-parse", "HEAD:out")
        self.git(at, "sparse-checkout", "set", "--cone", "--sparse-index", "in")
        os.unlink(os.path.join(at, ".git", "objects", tree[:2], tree[2:]))
        for key, value in (("core.repositoryFormatVersion", "1"), ("extensions.partialClone", "r"), ("remote.r.promisor", "true"),
                           ("remote.r.url", f"ext::touch {self.mark}"), ("protocol.ext.allow", "always")):
            self.git(at, "config", key, value)

    def fetched(self):
        got = os.path.exists(self.mark)
        if got:
            os.unlink(self.mark)
        return got

    def test_git_run_in_a_repository_a_job_made_fetches_nothing(self):
        """Sampo lists its index on this machine, outside the sandbox."""
        made, known = os.path.join(self.root, "x"), os.path.join(self.root, "known")
        self.fetcher(made)
        self.git(self.top, "init", "-q", known)

        def lists(*options):
            subprocess.run(["git", *options, "-C", made, "ls-files", "-s"], capture_output=True)
            return self.fetched()
        self.assertTrue(lists("-c", "protocol.allow=never"), "the trick works: the repository's own rule beats the default")
        self.assertFalse(lists(*core.HARDEN_GIT), "for a git that doesn't know GIT_NO_LAZY_FETCH")
        with self.assertRaises(sb.PathRefused) as got:
            sb._before(self.root)
        self.assertIn(os.path.join(made, ".git", "index") + " can't be checked", str(got.exception))
        self.assertFalse(self.fetched())
        os.rename(made, self.top + "/x")  # and through a link in the place of a repository that was there before the job
        before = sb._before(self.root)
        os.rename(known, known + "-old")
        os.symlink(self.top + "/x", known)
        asked, read = [], sb._links_in_index

        def ask(at, trouble):
            asked.append(at)
            return read(at, trouble)
        with mock.patch.object(sb, "_links_in_index", side_effect=ask), contextlib.redirect_stderr(io.StringIO()):
            sb._tidy(before, self.root)
        self.assertFalse(self.fetched())
        self.assertIn(self.root, asked)
        self.assertNotIn(known, asked, "no git is run through it at all")

    def test_after_a_job_git_is_run_only_where_the_git_is_the_one_from_before(self):
        plain, nested = os.path.join(self.top, "plain"), os.path.join(self.top, "plain", "known")
        for new, ran in ((plain, [nested]), (nested, [])):  # the job's folder had no .git; a repository in it is another one now
            with self.subTest(new):
                self.git(self.top, "init", "-q", nested)
                before = sb._before(plain)
                if new == nested:
                    os.rename(nested, plain + "/old")
                shutil.copytree(self.top + "/other/.git", os.path.join(new, ".git"))
                asked = []

                def ask(at, trouble):
                    asked.append(at)
                    return []
                with mock.patch.object(sb, "_links_in_index", side_effect=ask), contextlib.redirect_stderr(io.StringIO()):
                    sb._tidy(before, plain)
                self.assertEqual(asked, ran)
                shutil.rmtree(plain)

    def test_the_top_git_is_never_touched(self):
        git = os.path.join(self.root, ".git")

        def wrong(before):
            before["follow"][git][1] += 1
        self.dead(self.root, wrong)
        had = self.state(self.root)
        self.finish()
        self.assertEqual(self.state(self.root), had)

    def test_a_submodule_on_another_mount_is_judged_unless_the_numbers_changed(self):
        pointer = os.path.join(self.root, "mod", ".git")

        def third(before):
            before["follow"][pointer] = [before["follow"][pointer][0] + 7, before["follow"][pointer][1] + 1]

        def changed(before):
            third(before)
            self.renumber(before)
        for change, stays in ((changed, True), (third, False)):  # the pointer there now is not the one of the record
            with self.subTest(change.__name__):
                self.dead(self.root, change)
                had = self.state(self.root)
                said = self.finish()
                self.assertEqual(os.path.lexists(pointer), stays)
                self.assertEqual(f"left as they are: {pointer}." in said, stays, said)
                if stays:
                    self.assertEqual(self.state(self.root), had)

    def test_the_note_of_what_was_left_is_read_with_the_new_numbers_too(self):
        left, pointer = sb._box_notes(self.root) + ".left", os.path.join(self.root, "mod", ".git")
        far = [[a + 1000, b] for a, b in sb._here(self.root)]
        device, inode = sb._which(pointer)

        def note(here, was, born=None):
            sb._note(left, json.dumps({**self.of_root(), "born": born or sb._born(self.root), "here": here, "paths": {pointer: was}, "index_of": []}))
        note(far, [device + 1000, inode])
        sb.settle(self.root)  # as it was
        self.assertFalse(os.path.exists(left))
        for was in ([device + 1000, inode + 1], None):
            note(far, was)
            with self.assertRaises(sb.PathRefused):
                sb.settle(self.root)
        top, git = sb._born(self.root)
        note(far, None, [top, [git[0], git[1] + 1]])  # of another checkout, whose .git had this inode number before
        with contextlib.redirect_stderr(io.StringIO()) as err:
            sb.settle(self.root)
        self.assertIn("another checkout now", err.getvalue())
        self.assertFalse(os.path.exists(left))

    def test_a_record_whose_container_stays_is_tried_by_a_command_now_and_then(self):
        name = f"sampo-{sb._box_key(self.root)}-77-0123abcd"
        at = self.dead(self.root, lambda before: before.update(container=name))
        with mock.patch.object(sb, "_box_end", return_value=None) as end:
            said, answered = self.finish(limit=2), time.monotonic()
            self.assertIn("docker can't be reached: start docker, or, once you know that it is gone, delete " + at, said)
            self.assertLessEqual(end.call_args.args[1], answered + 2)  # the limit itself, no wait: load does not stretch it
            self.assertEqual((self.finish(limit=2), end.call_count), ("", 1), "the next command is not kept, nor told again")
            os.utime(at + ".tried", (time.time() - sb.STUCK_FOR - 1,) * 2)
            self.assertIn("can't be reached", self.finish(limit=2))
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaisesRegex(sb.PathRefused, "start docker"):
                sb._before(self.root)  # a job asks each time, and with all its patience
            self.assertEqual((end.call_count, end.call_args.args[1]), (3, None))
            self.assertEqual(self.finish(limit=0), "", "no time left is no try")
        with mock.patch.object(sb, "_box_end", return_value=True):
            os.utime(at + ".tried", (0, 0))
            self.finish(limit=2)
        self.assertEqual([n for n in os.listdir(sb.box_folders()[0]) if ".job" in n], [])

    def plant(self):
        subprocess.run(["sh", "-c", f"MARK={self.mark}\n{BUILD}build sub/.git"], cwd=self.root, check=True)

    def begins(self, why):
        """No job begins in the checkout, for this reason."""
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaisesRegex(sb.Unavailable, why):
            sb._before(self.root)

    def test_a_record_that_can_not_be_read_refuses_the_jobs_of_its_checkout(self):
        """It was thrown away, and the next job took what the killed one had planted for the checkout's own."""
        for name, spoil in (("empty", lambda at: open(at, "w").close()), ("another form", lambda at: self.write_text(at, "[1]")),
                            ("no root", lambda at: self.write_text(at, '{"container": null}')), ("closed", lambda at: os.chmod(at, 0))):
            with self.subTest(name):
                at = self.dead(self.root)
                self.plant()
                spoil(at)
                self.begins("can't be read")
                self.assertTrue(os.path.exists(at))
                with contextlib.redirect_stderr(io.StringIO()):
                    os.close(sb._before(os.path.join(self.top, "other"))["record"][0])  # another checkout's jobs go on
                os.unlink(at)
                for other in os.listdir(sb.box_folders()[0]):
                    if other.endswith(".job"):
                        os.unlink(os.path.join(sb.box_folders()[0], other))
                shutil.rmtree(os.path.join(self.root, "sub"))
                for d in self.dots():
                    os.unlink(os.path.join(d, "commondir"))

    def write_text(self, path, text):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_a_clean_up_that_ends_in_an_error_is_done_again(self):
        at = self.dead(self.root)
        self.plant()
        with mock.patch.object(sb, "_tidy", side_effect=OSError(24, "Too many open files")):
            self.begins("Too many open files")
        self.assertTrue(os.path.exists(at))
        listdir = os.listdir

        def closed(path="."):
            if str(path).endswith("devcontainer"):
                raise PermissionError(13, "Permission denied", path)
            return listdir(path)
        with mock.patch.object(sb.os, "listdir", side_effect=closed):
            self.begins("Permission denied")
        self.finish()
        self.assertFalse(self.ran())

    def test_a_checkout_that_was_moved_after_its_job_was_killed_is_told(self):
        """Its record was thrown away as one of a folder that is gone, and what the job planted moved with it."""
        at, moved = self.dead(self.root, self.renumber), self.root + "-moved"  # and the machine started again
        self.plant()
        os.rename(self.root, moved)
        self.assertIn(f"it is not there now: what the job left is tidied when it is back. If it is gone for good, delete {at}", self.finish())
        self.assertEqual(self.finish(), "", "said once")
        os.utime(at, (0, 0))
        self.finish()
        self.assertTrue(os.path.exists(at), "and never forgotten")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaisesRegex(sb.PathRefused, "was moved"):
            sb._before(moved)
        core._git(moved, "status")
        self.assertFalse(os.path.exists(self.mark), "Sampo's git is hardened there")
        os.rename(moved, self.root)
        self.assertIn("tidying what it left", self.finish())
        self.assertFalse(self.ran())
        self.assertEqual([n for n in os.listdir(sb.box_folders()[0]) if ".job" in n], [])

    def test_what_a_job_planted_is_set_aside_before_its_container_is_gone(self):
        """docker was slower than the two seconds a sampo command waits for it, and what the job had planted stayed for git."""
        for late in (False, True):  # docker gave no answer; there was no time to ask it
            with self.subTest(late=late), mock.patch.object(sb, "_box_end", return_value=None) as end:
                at = self.dead(self.root, lambda before: before.update(container=f"sampo-{sb._box_key(self.root)}-77-0123abcd"))
                walls = self.dots()
                self.assertTrue(walls)
                self.plant()
                self.assertIn("sub/.git, from which git would take its config", self.finish(limit=0 if late else 2))
                self.assertEqual(end.called, not late)
                self.assertFalse(self.ran())
                self.assertEqual(self.dots(), walls, "the walls of a container that can run on stay up")
                self.assertTrue(os.path.exists(at), "and the record, until it is gone")
                shutil.rmtree(os.path.join(self.root, "sub"))
                self.git(self.root, "submodule", "--quiet", "update", "--init", "sub")  # by the person: what comes later is not the job's
                calls = end.call_count
                with mock.patch.object(sb, "STUCK_FOR", 0 if late else 300):
                    self.finish(limit=2)
                self.assertEqual(end.call_count, calls + late, "docker is not asked again so soon")
                self.assertTrue(os.path.exists(os.path.join(self.root, "sub", ".git")), "their work is not undone at each command")
                shutil.rmtree(os.path.join(self.root, "sub"))
                self.plant()  # by the container
                core._git(self.root, "status")
                self.assertFalse(os.path.exists(self.mark), "and Sampo's git is hardened meanwhile")
                end.return_value = True
                self.finish()
                self.assertEqual((self.dots(), os.path.exists(at)), ([], False))
                shutil.rmtree(os.path.join(self.root, "sub"))
                shutil.rmtree(os.path.join(self.root, ".git", "modules", "sub"), ignore_errors=True)

    def test_a_stop_goes_on_when_the_clean_up_is_refused(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), mock.patch.object(sb, "_tidy", side_effect=sb._cant("/x/.git", "no")):
            with self.assertRaises(SystemExit) as got, sb._beside(self.root):
                raise SystemExit(143)
            self.assertEqual(got.exception.code, 143)
            self.assertIn("/x/.git can't be checked", err.getvalue())
            with self.assertRaises(sb.PathRefused), sb._beside(self.root):
                pass

    def test_what_is_left_is_written_down_whatever_ends_the_look(self):
        """The submodules' walk, or the one over every .git, ends in an error of its own: the note is there all the same."""
        sub, errors = os.path.join(self.root, "sub", ".git"), (OSError(5, "I/O error"), UnicodeDecodeError("utf-8", b"x", 0, 1, "no"))
        for where in ("_gitlinks", "_index", "_every_git"):
            for e in errors:
                with self.subTest(where, error=type(e).__name__):
                    before = sb._before(self.root)
                    os.makedirs(sub)
                    with open(os.path.join(self.root, ".git", "index"), "rb") as f:
                        index = f.read()
                    if where == "_every_git":
                        with open(f.name, "wb") as f:
                            f.write(b"x")
                    with mock.patch.object(sb, where, side_effect=e), mock.patch.object(sb.os, "rename", side_effect=self.no_git_moves(os.rename)), \
                            contextlib.redirect_stderr(io.StringIO()), self.assertRaises(sb.PathRefused) as got:
                        sb._tidy(before, self.root)
                    self.assertIn(sub, str(got.exception))
                    with open(os.path.join(self.root, ".git", "index"), "wb") as f:
                        f.write(index)
                    with self.assertRaisesRegex(sb.PathRefused, "sub/.git' can't be checked .an earlier job left it"):
                        sb._before(self.root)
                    shutil.rmtree(os.path.dirname(sub))

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_every_path_is_named_when_more_than_one_can_not_be_taken_away(self):
        with mock.patch.object(sb.os, "rename", side_effect=self.no_git_moves(os.rename)), contextlib.redirect_stderr(io.StringIO()), \
                self.assertRaises(sb.PathRefused) as got:
            self.bwrap(["sh", "-c", f"MARK={self.mark}\n{BUILD}build new/.git; build sub/.git; cat added.index > .git/index"])
        for p in ("new", "sub"):
            self.assertIn(os.path.join(self.root, p, ".git") + " can't be checked", str(got.exception))

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_a_submodule_is_told_as_git_tells_it(self):
        """Git looks at the kind bits of an entry's mode alone; the others can be anything a job writes."""
        with open(os.path.join(self.root, "added.index"), "rb") as f:
            text = f.read()
        at = text.index(b"new\0") - 38
        self.assertEqual(text[at:at + 4], b"\0\0\xe0\0")
        index = os.path.join(self.root, ".git", "index")
        shutil.copy(index, self.root + "-index")
        for mode in (0o160755, 0o160001, 0x8000e000):
            with open(os.path.join(self.root, "odd.index"), "wb") as f:
                f.write(text[:at] + mode.to_bytes(4, "big") + text[at + 4:])
            words = ["sh", "-c", f"MARK={self.mark}\n{BUILD}build new/.git; cat odd.index > .git/index"]
            with self.subTest(f"{mode:o}"):
                subprocess.run(words, cwd=self.root, check=True)
                self.assertTrue(self.ran(), "git takes it for a submodule")
                shutil.rmtree(os.path.join(self.root, "new"))
                shutil.copy(self.root + "-index", index)
                self.refused(".git/index", words)
                self.assertFalse(os.path.lexists(os.path.join(self.root, "new", ".git")))
                self.assertFalse(self.ran())
                shutil.rmtree(os.path.join(self.root, "new"))
                shutil.copy(self.root + "-index", index)

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_nothing_new_stays_among_the_submodules_git_dirs(self):
        modules = os.path.join(self.root, ".git", "modules")
        os.makedirs(os.path.join(modules, "libs", "half"))  # one with a name of two parts, not whole
        with contextlib.redirect_stderr(io.StringIO()):
            self.bwrap(["sh", "-c", "mkdir -p .git/modules/bare .git/modules/libs/x/y; echo x > .git/modules/libs/half/HEAD; "
                                    "ln -s ../../evil .git/modules/libs/l; echo ok > w"])
        for folder, kept in ((modules, ["libs", "mod"]), (os.path.join(modules, "libs"), ["half"]), (os.path.join(modules, "libs", "half"), [])):
            self.assertEqual(sorted(n for n in os.listdir(folder) if "-left-by-a-job-" not in n), kept)
        self.assertTrue(os.path.exists(os.path.join(self.root, "w")))
        none = os.path.join(self.top, "other")  # it has no submodule yet
        self.bwrap(["sh", "-c", "mkdir -p .git/modules/new; echo ok > w"], none)
        self.assertFalse(os.path.exists(os.path.join(none, ".git", "modules")))
        self.assertTrue(os.path.exists(os.path.join(none, "w")))

    def dots(self):
        return [d for d, _, names in os.walk(self.root) if "commondir" in names and not d.endswith("/worktrees/lane")]

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_a_commondir_that_says_dot_is_there_while_a_job_runs_and_only_then(self):
        lane, git = os.path.join(self.top, "lane"), os.path.join(self.root, ".git")
        self.git(lane, "submodule", "--quiet", "update", "--init", "mod")
        entry, mod = os.path.join(git, "worktrees", "lane"), os.path.join(git, "modules", "mod")
        for root, writes, where in ((self.root, (), [git, mod]), (lane, (entry,), [os.path.join(entry, "modules", "mod")])):
            with self.subTest(root), sb._beside(root, writes):
                self.assertEqual(sorted(self.dots()), sorted(where))
                self.assertEqual({self.read(os.path.join(g, "commondir")) for g in where}, {".\n"})
                self.assertEqual(self.read(os.path.join(entry, "commondir")).strip(), "../..", "a worktree's own is left alone")
                for d in (self.root, os.path.join(self.root, "mod"), lane, os.path.join(lane, "mod")):  # the person works on
                    self.git(d, "status", "--short")
                    self.git(d, "commit", "-q", "--allow-empty", "-m", "beside a job")
                    self.assertEqual(self.git(d, "rev-parse", "--show-toplevel"), d)
                for words in (["submodule", "status", "--recursive"], ["fsck"], ["gc", "-q"], ["worktree", "add", "-q", self.top + "/more"],
                              ["worktree", "remove", self.top + "/more"]):
                    self.git(self.root, *words)
                r = self.bwrap(["sh", "-c", f"git -C mod status -sb && for g in {' '.join(where)}; do echo ../evil > $g/commondir; rm -f $g/commondir; done"],
                               root, writes=writes)
                self.assertIn("## ", r.stdout, r.stderr)
                self.assertEqual({self.read(os.path.join(g, "commondir")) for g in where}, {".\n"})
            self.assertEqual(self.dots(), [])
        self.git(self.root, "config", "core.worktree", self.root)  # git would stop looking at it
        with sb._beside(self.root):
            self.assertEqual(self.dots(), [mod])

    def killed(self, how, script, image, first=""):
        """A Sampo that runs `script` as a job and is ended by a signal once the job has done it; its exit code. first: Python it
        runs before the job."""
        up = os.path.join(self.root, "up")
        code = f"import sys; from sampo import sandbox\n{first}\nsandbox.run(['sh', '-c', sys.argv[1]], sys.argv[2], home=sys.argv[3], image=sys.argv[4] or None)"
        with subprocess.Popen([sys.executable, "-c", code, f"MARK={self.mark}\n{BUILD}{script}; echo x > up; sleep 300", self.root,
                               self.top + "/nobody", image], stderr=subprocess.DEVNULL,
                              env={**os.environ, "PYTHONPATH": os.path.join(core.PLUGIN_ROOT, "lib")}) as p:
            until = time.monotonic() + 60 * busy_factor()
            while not os.path.exists(up) and p.poll() is None and time.monotonic() < until:
                time.sleep(0.05)
            self.assertTrue(os.path.exists(up))
            p.send_signal(how)
            code = p.wait(60)
        os.unlink(up)
        return code

    def ends(self, image=""):
        script, sub = "build evil; echo ../evil > .git/commondir; build sub/.git", os.path.join(self.root, "sub")

        def clean():
            self.assertFalse(self.ran())
            self.assertNotIn(".git", os.listdir(sub))
            self.assertEqual(self.dots(), [])
            self.assertEqual([n for n in os.listdir(sb.box_folders()[0]) if ".job" in n], [])
            if image:
                left = subprocess.run(["docker", "ps", "-q", "--filter", f"name=sampo-{sb._box_key(self.root)}-"], capture_output=True, text=True)
                self.assertEqual(left.stdout, "")
        for how in (signal.SIGTERM, signal.SIGHUP):
            with self.subTest(how=how):
                self.assertEqual(self.killed(how, script, image), 128 + how)
                clean()
        self.assertEqual(self.killed(signal.SIGKILL, script, image), -signal.SIGKILL)
        self.assertEqual(self.read(os.path.join(self.root, ".git", "commondir")), ".\n", "it can't be planted, killed or not")
        said = self.fm("status").stderr  # any command of Sampo's
        self.assertFalse(self.ran())
        if image and any(n.endswith(".job") for n in os.listdir(sb.box_folders()[0])):  # docker took longer than a command waits
            self.assertIn("can't be checked or removed", said)
            with contextlib.redirect_stderr(io.StringIO()):
                self.bwrap(["true"])  # a job has all its patience
        clean()
        self.killed(signal.SIGKILL, script, image)
        with contextlib.redirect_stderr(io.StringIO()):
            self.bwrap(["true"])  # and the next job
        clean()

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_no_job_begins_whose_record_can_not_be_written(self):
        """On a full disk the job ran without its record, and what it planted stayed when its Sampo was killed. A limit on a
        file's size stands for the disk: the job lifts it for itself."""
        full = "import resource; resource.setrlimit(resource.RLIMIT_FSIZE, (16, resource.RLIM_INFINITY))"
        script, up = "ulimit -S -f unlimited; build sub/.git", os.path.join(self.root, "up")
        with contextlib.suppress(AssertionError):  # what killed() waits for never comes
            self.killed(signal.SIGKILL, script, "", full)
            self.fm("status")
        self.assertFalse(self.ran(), "git ran what the job had planted")
        self.assertFalse(os.path.exists(up), "the job never began")
        self.assertEqual(self.bwrap(["echo", "ran"]).stdout, "ran\n", "with room again, jobs run")

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_a_job_inside_a_job_needs_no_record_of_its_own(self):
        """There Sampo's state is on a read-only mount, and the job around it has the record."""
        sb.box_folders()
        code = f"import sys; sys.path.insert(0, {os.path.join(core.PLUGIN_ROOT, 'lib')!r}); from sampo import core, sandbox; " \
               f"print(core.state_dir() == {core.state_dir()!r}, sandbox._record({{'root': '/x'}}))"
        r = self.bwrap([sys.executable, "-c", code])
        self.assertEqual(r.stdout, "True None\n", r.stderr)
        self.assertFalse(sb._read_only(os.path.join(core.state_dir(), "not", "there")))

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_what_could_not_be_noted_is_not_taken_for_what_was_there(self):
        """The next job took what an earlier one had planted for the checkout's own, when neither the plant could be set aside
        nor the note of it written."""
        real = sb._note

        def note(path, text):
            if path.endswith(".left"):
                raise sb.Unavailable(f"devcontainer: {path} can't be written: No space left on device")
            real(path, text)
        with mock.patch.object(sb.os, "rename", side_effect=self.no_git_moves(os.rename)), mock.patch.object(sb, "_note", note):
            self.refused("sub/.git", ["sh", "-c", f"MARK={self.mark}\n{BUILD}build sub/.git"])
        with mock.patch.object(sb.os, "rename", side_effect=self.no_git_moves(os.rename)):
            self.refused("sub/.git")  # there is room for the note now, but the plant still can't be moved
            self.refused("sub/.git")
        shutil.rmtree(os.path.join(self.root, "sub", ".git"))
        self.assertEqual(self.bwrap(["echo", "ran"]).stdout, "ran\n")
        self.assertEqual([n for n in os.listdir(sb.box_folders()[0]) if ".job" in n or n.endswith(".left")], [])

    def no_git_moves(self, real):
        """os.rename that can't move a job's plant; Sampo's own notes are written as ever."""
        def rename(a, b=None, **kw):
            if a == ".git":
                raise PermissionError(1, "no")
            return real(a, b, **kw)
        return rename

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_a_sampo_that_is_ended_or_killed_leaves_nothing_git_follows(self):
        self.ends()

    @unittest.skipUnless(OK and shutil.which("docker") and not subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode,
                         f"needs docker with {IMAGE}")
    def test_a_sampo_that_is_ended_or_killed_leaves_no_container(self):
        self.ends(IMAGE)

    def test_a_signal_waits_for_the_end_of_the_clean_up(self):
        done = []
        with self.assertRaises(SystemExit) as got, sb.stoppable(), sb._held():
            os.kill(os.getpid(), signal.SIGTERM)
            time.sleep(0.05)
            done.append(True)
        self.assertEqual((got.exception.code, done), (128 + signal.SIGTERM, [True]))
        self.assertEqual(signal.getsignal(signal.SIGTERM), signal.SIG_DFL)

    def test_what_two_jobs_left_is_kept_together(self):
        first, second = sb._before(self.root), sb._before(self.root)
        for before, name in ((first, "sub"), (second, "nested")):
            os.makedirs(os.path.join(self.root, name, ".git"))
            before["follow"][os.path.join(self.root, name, ".git")] = None
            with mock.patch.object(sb.os, "rename", side_effect=self.no_git_moves(os.rename)), contextlib.redirect_stderr(io.StringIO()), \
                    self.assertRaises(sb.PathRefused):
                sb._tidy(before, self.root)
            shutil.move(os.path.join(self.root, name), os.path.join(self.top, name))  # the second does not meet the first's
        note = json.loads(self.read(sb._box_notes(self.root) + ".left"))
        self.assertEqual(sorted(note["paths"]), [os.path.join(self.root, n, ".git") for n in ("nested", "sub")])

    @unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
    def test_submodules_that_go_round_end(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.bwrap(["sh", "-c", "rm -rf sub; ln -s . sub"])
            self.assertEqual(len(sb._gitlinks(self.root)), 2)
            self.assertEqual(self.bwrap(["echo", "ran"]).stdout, "ran\n")
            os.unlink(os.path.join(self.root, "sub"))
            self.bwrap(["sh", "-c", "mkdir -p d/e; ln -s ../.. d/e/up"])
        for limit in ("LINKS_DEEP", "LINKS_MANY"):
            with self.subTest(limit), mock.patch.object(sb, limit, 0):
                self.refused(".git")

    def test_what_is_set_aside_is_reached_through_no_link(self):
        """A folder swapped for a link while the clean-up runs: nothing elsewhere is renamed or removed."""
        away, sub = os.path.join(self.top, "away"), os.path.join(self.root, "sub")
        os.makedirs(os.path.join(away, ".git"))
        os.makedirs(os.path.join(sub, ".git"))
        which = sb._which

        def swapped(path, folder=None):
            if folder is not None and os.path.isdir(sub) and not os.path.islink(sub):
                os.rename(sub, sub + "-old")
                os.symlink(away, sub)
            return which(path, folder)
        with mock.patch.object(sb, "_which", side_effect=swapped), contextlib.redirect_stderr(io.StringIO()):
            self.assertFalse(sb._as_before(os.path.join(sub, ".git"), None, self.root))
        self.assertEqual(os.listdir(away), [".git"])
        self.assertNotIn(".git", os.listdir(sub + "-old"))
        self.assertFalse(sb._as_before(os.path.join(sub, ".git"), None, self.root))
        self.assertEqual(os.listdir(away), [".git"], "nor through one that was there first")

    def test_a_git_folder_that_points_elsewhere_refuses_the_next_job(self):
        """A job whose Sampo was killed is not tidied after: the next one says so and does not run."""
        for rel in (".git/commondir", ".git/modules/mod/gitdir"):
            with self.subTest(rel):
                at = os.path.join(self.root, rel)
                with open(at, "w", encoding="utf-8") as f:
                    f.write("../evil\n")
                for tier in (sb.argv, sb.docker_argv):
                    with self.assertRaisesRegex(sb.PathRefused, "makes git take another folder's config"):
                        tier(["true"], self.root, *(["dev:1"] if tier is sb.docker_argv else []), home=self.top + "/nobody")
                os.unlink(at)

    def test_the_guard_the_pilot_and_the_session_know_the_same_files(self):
        import fmguard
        from sampo import lanepilot
        self.assertLessEqual(set(sb.GIT_STEERS), set(lanepilot.GUARD_FILES))
        for at in ("", "worktrees/lane/", "modules/mod/", "modules/a/modules/b/"):
            for name in (*sb.GIT_STEERS, "hooks/pre-commit"):
                self.assertTrue(fmguard._GIT_CONFIG_FILE.search(f"/r/.git/{at}{name}"), at + name)
        for name in ("COMMIT_EDITMSG", "info/exclude", "refs/heads/config", "configs"):
            self.assertFalse(fmguard._GIT_CONFIG_FILE.search(f"/r/.git/{name}"), name)
        self.assertFalse(fmguard._GIT_CONFIG_FILE.search("/r/src/config"))
