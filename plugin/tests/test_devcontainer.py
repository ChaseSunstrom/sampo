"""T-10595: a lane reads .devcontainer/devcontainer.json (JSONC) for its image, env, mounts and postCreateCommand, and
refuses a file that asks for a privileged container, host networking, added capabilities, an unlisted runArgs flag or a
mount outside the lane. No file is no plan."""
import contextlib
import csv
import io
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo import core, lanes
from sampo import devcontainer as dc
from sampo import sandbox

FAKE = """#!/bin/sh
# docker, as far as this test needs it: writes its words down and runs the command in the folder of -w
echo "$@" >> "$FAKE_LOG"
[ "$1" = run ] || exit 0
shift
while [ $# -gt 0 ]; do case "$1" in
  -w) cd "$2" || exit 125; shift 3; break;;
  -e) export "$2"; shift 2;;
  *) shift;;
esac; done
exec env INSIDE=image "$@"
"""


HOSTILE = ("x,type=bind,source=/,destination=/b", "/a,type=bind,source=/,destination=/b")  # EDGES3: a folder's name, a mount's target


def _in(path, folder):
    return path.startswith(folder.rstrip(os.sep) + os.sep)


class Checks(ForemanTestCase):
    """T-10595: once a project asks, its checks run in the image its main checkout's devcontainer.json names."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        os.makedirs(os.path.join(self.repo, ".devcontainer"))
        self.plan(image="dev:1", containerEnv={"CC": "gcc"}, postCreateCommand='echo made >> "$HOME/made"')
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "dev"], check=True)
        self.lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", self.lane], check=True, stderr=subprocess.DEVNULL)
        shims = os.path.join(self.tmp, "shims")
        os.makedirs(shims)
        with open(os.path.join(shims, "docker"), "w", encoding="utf-8") as f:
            f.write(FAKE)
        os.chmod(f.name, 0o755)
        self.log = os.path.join(self.tmp, "docker.log")
        env = mock.patch.dict(os.environ, {"PATH": shims + os.pathsep + os.environ["PATH"], "FAKE_LOG": self.log})
        env.start()
        self.addCleanup(env.stop)

    def plan(self, root=None, **data):
        with open(os.path.join(root or self.repo, ".devcontainer", "devcontainer.json"), "w", encoding="utf-8") as f:
            json.dump(data, f)

    def said(self):
        try:
            with open(self.log, encoding="utf-8") as f:
                return f.read().splitlines()
        except FileNotFoundError:
            return []

    def check(self, cmd='echo "${INSIDE:-here} $CC"', root=None, **kw):
        code, out = core.run_command(root or self.lane, cmd, 60, **kw)
        return code, out.strip()

    def test_a_lanes_checks_run_in_the_image_once_asked_and_postcreate_runs_once_per_checkout(self):
        self.assertEqual(self.check()[1].split()[0], "here")  # nobody asked: nothing changes
        self.assertEqual(self.said(), [])
        self.assertIn("dev:1", self.fm("sandbox", "on", "--checks").stdout)
        self.assertEqual(self.check(), (0, "image gcc"))
        self.assertEqual(self.check("exit 3")[0], 3)  # a red check stays red
        self.assertEqual(self.check("false | cat", pipefail=True)[0], 1)
        self.assertEqual(self.check('cat "$HOME/made"')[1], "made")  # its HOME is kept between runs, made once
        runs = [x for x in self.said() if x.startswith("run ")]
        self.assertEqual(sum("--network bridge" in x for x in runs), 1)  # postCreateCommand alone has the network
        self.assertTrue(all("--pull never" in x and f"-v {os.path.realpath(self.lane)}:" in x for x in runs), runs)
        self.assertEqual(len([x for x in self.said() if x.startswith("rm -f sampo-")]), len(runs))  # none is left running
        self.assertEqual(self.check(root=self.repo), (0, "image gcc"))  # the main checkout's too, with its own HOME
        self.assertEqual(self.check('cat "$HOME/made"', root=self.repo)[1], "made")
        dirty = subprocess.run(["git", "-C", self.lane, "status", "--short"], capture_output=True, text=True).stdout
        self.assertEqual(dirty, "")
        self.fm("sandbox", "off", "--checks")
        self.assertEqual(self.check()[1].split()[0], "here")

    def test_the_notes_beside_the_images_home_follow_no_link_and_its_folders_are_the_users_own(self):  # EDGES3
        from sampo import sandbox
        self.fm("sandbox", "on", "--checks")
        home, notes = (f(os.path.realpath(self.lane)) for f in (sandbox._box_home, sandbox._box_notes))
        victim =os.path.join(self.tmp, "victim")
        for ext in (".root", ".made"):
            with self.subTest(note=ext):
                with open(victim, "w", encoding="utf-8") as f:
                    f.write("/no/such/checkout")
                if os.path.lexists(notes + ext):
                    os.unlink(notes + ext)
                os.symlink(victim, notes + ext)
                code, out = self.check()
                self.assertEqual(code, 126, out)
                self.assertIn(f"{notes}{ext} can't be written", out)
                with open(victim, encoding="utf-8") as f:
                    self.assertEqual(f.read(), "/no/such/checkout", "nothing is written through the link")
                self.assertTrue(os.path.isdir(home), "nor read: its words would have removed the home")
                os.unlink(notes + ext)
        self.assertEqual(self.check(), (0, "image gcc"))
        for folder in (home, os.path.dirname(home), os.path.dirname(notes)):
            os.chmod(folder, 0o777)
            self.assertIn("is not a folder that is yours alone to write", self.check()[1])
            os.chmod(folder, 0o700)
        with mock.patch.object(sandbox.os, "getuid", return_value=os.getuid() + 1), self.assertRaisesRegex(sandbox.Unavailable, "yours alone"):
            sandbox._own_folder(home)
        os.rename(home, home + ".away")
        os.symlink(home + ".away", home)
        self.assertIn("is not a folder that is yours alone to write", self.check()[1])

    def test_what_postcreate_puts_in_a_mounts_place_is_never_mounted(self):  # EDGES3: judged before that code ran, used after it
        away = os.path.join(self.tmp, "away")
        for d in (away, os.path.join(self.lane, "x"), os.path.join(self.lane, "y")):
            os.makedirs(d)
        self.fm("sandbox", "on", "--checks")
        self.plan(image="dev:1", mounts=["type=bind,source=x,target=/x"], postCreateCommand="true")
        self.assertEqual(self.check()[0], 0)
        self.assertTrue(any(f"-v {os.path.realpath(self.lane)}/x:/x" in x for x in self.said()))
        for swap in (f"rmdir x && ln -s {away} x", f"rmdir y && ln -s {away} y"):  # the plan is not read again: its first answer is used
            with self.subTest(swap):
                name = swap.split()[1]
                self.plan(image="dev:1", mounts=[f"type=bind,source={name},target=/x"], postCreateCommand=swap)
                code, out = self.check()
                self.assertEqual(code, 126, out)
                self.assertIn("a mount outside the project is refused", out)
        self.assertFalse([x for x in self.said() if f"{away}:" in x])

    def test_a_link_at_a_protected_name_is_never_followed_into_the_image(self):  # EDGES3
        key = os.path.join(self.tmp, "netrc")
        with open(key, "w", encoding="utf-8") as f:
            f.write("a login")
        self.fm("sandbox", "on", "--checks")
        for name in (".envrc", ".claude", ".mcp.json", ".vscode"):
            with self.subTest(committed=name):
                os.symlink(key, os.path.join(self.lane, name))
                code, out = self.check()
                self.assertEqual(code, 126, out)
                self.assertIn(f"{name} is a link", out)
                self.assertFalse([x for x in self.said() if x.startswith("run ")])
                os.unlink(os.path.join(self.lane, name))
        self.plan(image="dev:1", postCreateCommand=f"ln -s {key} .envrc")
        code, out = self.check()  # planted by the first container, before the second
        self.assertEqual((code, len([x for x in self.said() if x.startswith("run ")])), (126, 1), out)
        self.assertFalse([x for x in self.said() if f"{key}:" in x])
        with self.assertRaises(sandbox.Unavailable):
            sandbox.run(["true"], self.lane, image="dev:1", fallback=True)
        self.assertEqual(len([x for x in self.said() if x.startswith("run ")]), 1)

    def test_one_job_at_a_time_in_a_checkouts_image_and_a_container_left_running_goes_first(self):  # EDGES3
        self.fm("sandbox", "on", "--checks")
        os.makedirs(os.path.join(self.lane, "sub"))
        _, end = sandbox.check_box(self.lane, "true")
        name = self.running()
        for what, job in {"by name": lambda: sandbox.run(["true"], self.lane, image="dev:1", timeout=0.2),
                          "of a folder in it": lambda: sandbox.run(["true"], os.path.join(self.lane, "sub"), image="dev:1", timeout=0.2),
                          "a check": lambda: sandbox.check_box(self.lane, "true", wait=0.2)}.items():
            with self.subTest(what):
                why, said = self.waits(job)
                self.assertIn(name, said, "a person sees at once what is waited for")
                self.assertIn(name, why)
        began = time.monotonic()
        code, out = core._run_bash(self.lane, "true", dict(os.environ), subprocess.DEVNULL, False, 1, None, 30.0)  # no CPU slot to wait for
        self.assertEqual(code, 126, out)
        self.assertLess(time.monotonic() - began, 20, "it waits within its own timeout, not the image's")
        self.assertIn(f"docker stop {name}", out)
        self.assertEqual(self.check(root=self.repo)[0], 0)  # another checkout has its own turn
        end()
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.running(), "", "nothing is left running")
        lock = sandbox._box_notes(os.path.realpath(self.lane)) + ".lock"
        mine, other = (f"sampo-{sandbox._box_key(os.path.realpath(d))}-77-0123abcd" for d in (self.lane, self.repo))
        for left, goes in ((mine, True), (other, False), ("sampo-77-0123abcd", False)):  # a Sampo that was killed while its container ran
            with self.subTest(left=left):
                with open(lock, "w", encoding="utf-8") as f:
                    f.write(left)
                before = len(self.said())
                self.assertEqual(self.check()[0], 0)
                self.assertEqual(self.said()[before] == f"rm -f {left}", goes)
                self.assertEqual(f"rm -f {left}" in self.said()[before:], goes, "only this checkout's own container")
        with open(lock, "w", encoding="utf-8") as f:
            f.write(mine)
        self.fake("|| { echo cannot stop it >&2; exit 1; }")
        code, out = self.check()
        self.assertEqual(code, 126)
        self.assertIn(f"{mine} of an earlier job can't be removed", out)

    def running(self):
        """The name of the container that has the lane's image."""
        with open(sandbox._box_notes(os.path.realpath(self.lane)) + ".lock", encoding="utf-8") as f:
            return f.read()

    def fake(self, removal):
        with open(os.path.join(self.tmp, "shims", "docker"), "w", encoding="utf-8") as f:
            f.write(FAKE.replace("|| exit 0", removal))

    def waits(self, job):
        """What `job`, given a fifth of a second, is refused with, and what it said on stderr while it waited."""
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(sandbox.Busy) as got:
            job()
        return str(got.exception), err.getvalue()

    def test_a_removal_that_has_begun_is_waited_out(self):  # EDGES3: the container may run until its end
        going = os.path.join(self.tmp, "going")
        self.fake(f"|| {{ [ -e {going}2 ] && exit 0; [ -e {going} ] && : > {going}2; : > {going}; "
                  "echo 'removal of container x is already in progress' >&2; exit 1; }")
        self.assertTrue(sandbox._box_end("x"))
        self.assertEqual(self.said().count("rm -f x"), 3)
        os.unlink(going + "2")
        with mock.patch.object(sandbox, "BOX_GOING", 0):
            self.assertFalse(sandbox._box_end("x"), "not gone, so nothing is judged beside it")

    def test_docker_out_of_reach_is_told_from_a_container_that_stays(self):  # EDGES3
        for words, gone in (("Error response from daemon: No such container: x", True), ("Error response from daemon: permission denied", False),
                            ("Cannot connect to the Docker daemon at tcp://127.0.0.1:1. Is the docker daemon running?", None),
                            ("failed to connect to the docker API at unix:///run/docker.sock; check if the path is correct and if the daemon is running", None),
                            ("permission denied while trying to connect to the Docker daemon socket", None)):
            with self.subTest(words):
                self.fake(f"|| {{ echo '{words}' >&2; exit 1; }}")
                self.assertIs(sandbox._box_end("x"), gone)
        with mock.patch.dict(os.environ, {"PATH": "/nonexistent"}):
            self.assertIsNone(sandbox._box_end("x"))
        self.fake("|| exec sleep 30")  # it doesn't answer: a sampo command goes on after about 2 s
        lane = os.path.realpath(self.lane)
        os.close(sandbox._before(lane, container=f"sampo-{sandbox._box_key(lane)}-77-0123abcd")["record"][0])
        began = time.monotonic()
        r = self.fm("sandbox", "--json")
        self.assertIn("start docker", r.stderr)
        self.assertLess(time.monotonic() - began, 20)
        self.assertNotIn("start docker", self.fm("sandbox", "--json").stderr)

    def test_a_check_that_is_stopped_ends_as_stopped_when_its_clean_up_is_refused(self):  # EDGES3
        self.fm("sandbox", "on", "--checks")
        self.plan(image="dev:1")
        err = io.StringIO()
        with contextlib.redirect_stderr(err), mock.patch.object(core, "_spawn_bash", side_effect=SystemExit(143)), \
                mock.patch.object(sandbox, "_tidy", side_effect=sandbox._cant("/x/.git", "no")), self.assertRaises(SystemExit) as got:
            self.check()
        self.assertEqual(got.exception.code, 143)
        self.assertIn("/x/.git can't be checked", err.getvalue())

    def test_an_image_job_that_mounts_a_folder_never_runs_beside_a_sandboxed_job_of_the_checkout(self):  # EDGES3
        x = os.path.join(self.lane, "x")
        os.makedirs(x)
        with sandbox._beside(x):  # a bwrap job, of a folder in the checkout
            sandbox.run(["true"], self.lane, image="dev:1")  # nothing it could swap is mounted
            why, _ = self.waits(lambda: sandbox.run(["true"], x, image="dev:1", timeout=0.2))
            self.assertIn("a sandboxed job of this checkout runs", why)
            self.plan(self.lane, image="dev:1", mounts=["type=bind,source=x,target=/x"])
            self.waits(lambda: sandbox.run(["true"], self.lane, image="dev:1", timeout=0.2))
        self.plan(self.lane, image="dev:1")
        subprocess.run(["git", "init", "-q", os.path.join(self.lane, "vendored", "r")], check=True)
        with sandbox._beside(self.lane):  # a nested repository's git folder is a mount too
            self.waits(lambda: sandbox.run(["true"], self.lane, image="dev:1", timeout=0.2))
        self.fm("sandbox", "on", "--checks")
        _, end = sandbox.check_box(self.lane, "true")  # and the other way round
        with mock.patch.object(sandbox, "available", return_value=(True, "")), mock.patch.object(sandbox, "argv") as argv:
            why, said = self.waits(lambda: sandbox.run(["true"], self.lane, timeout=0.2))
            self.assertIn(self.running(), said)
            argv.assert_not_called()
        end()
        with sandbox._beside(self.lane, wait=0.2):
            pass

    def test_no_job_can_write_the_notes_or_another_checkouts_image_home(self):  # EDGES3
        notes, homes = sandbox.box_folders()
        self.assertTrue(_in(notes, core.state_dir()), "read-only in the job tier, as the rest of the state")
        cache = os.path.dirname(homes)
        a = sandbox.argv(["true"], self.lane, writes=(cache,), home=os.path.join(self.tmp, "nobody"))
        at = [i for i, w in enumerate(a) if w == homes and a[i - 1] == "--tmpfs"]
        self.assertTrue(at and at[0] > a.index(os.path.realpath(cache)), a)
        from sampo import serve
        p = core.find_project(self.repo)
        git_dir = core._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        self.assertLessEqual({notes, homes}, set(serve._sandbox_denied(p, git_dir, p.root)))

    def test_what_a_job_left_is_no_reason_to_run_its_check_on_this_machine(self):  # EDGES3
        self.fm("sandbox", "on", "--checks")
        os.symlink("/etc/hostname", os.path.join(self.lane, ".envrc"))
        code, out = self.check()
        self.assertEqual(code, 126)
        self.assertNotIn("sandbox off", out)
        os.unlink(os.path.join(self.lane, ".envrc"))
        with mock.patch.object(sandbox, "_tidy", side_effect=[None, sandbox._cant("/x/sub/.git", "no")]):  # after postCreateCommand, and the check
            code, out = self.check("echo said")
        self.assertEqual(code, 126, "a check whose leavings can't be looked at has no answer")
        self.assertIn("said\nnot taken: /x/sub/.git can't be checked", out)
        self.assertEqual(self.check()[0], 0)

    def test_a_note_another_process_is_writing_does_not_remove_its_home_or_its_lock(self):  # EDGES3
        lane = os.path.realpath(self.lane)
        home, notes = sandbox._box_home(lane), sandbox._box_notes(lane)
        for text, held, stays in (("", False, True), ("/no/such/checkout", True, True), ("/no/such/checkout", False, False)):
            with self.subTest(text, held=held):
                for ext in (".root", ".lock"):
                    with open(notes + ext, "w", encoding="utf-8") as f:
                        f.write(text if ext == ".root" else "")
                with core.lock_hold(notes + ".lock") if held else contextlib.nullcontext():
                    sandbox._box_notes(os.path.realpath(self.repo))
                self.assertEqual((os.path.isdir(home), os.path.isfile(notes + ".lock")), (stays, stays))

    def test_an_image_job_by_name_has_a_name_and_is_removed(self):  # EDGES3: a killed client leaves its container running
        sandbox.run(["true"], self.lane, image="dev:1")
        run, rm = self.said()
        self.assertRegex(run, r"^run --name sampo-[0-9a-f]{16}-\d+-[0-9a-f]{8} ")
        self.assertEqual(rm, "rm -f " + run.split()[2])

    def test_a_lane_cannot_name_its_own_image_and_a_check_never_falls_back_to_this_machine(self):
        self.fm("sandbox", "on", "--checks")
        r = self.fm("sandbox", "on", "--checks", "--net=on", check=False, env={"CLAUDECODE": "1"})
        self.assertIn("sampo sandbox on --net: refused", r.stderr)
        self.assertNotEqual(r.returncode, 0)
        p = core.find_project(self.repo)  # the user's own: an agent's process may run this test, so it is written here
        self.assertFalse(core.read_meta(p)["sandbox"]["checks_net"])
        core.update_meta(p, sandbox=dict(core.read_meta(p)["sandbox"], checks_net=True))
        self.plan(self.lane, image="evil:1")
        self.assertEqual(self.check()[0], 0)
        self.assertFalse([x for x in self.said() if "evil:1" in x])
        self.assertTrue(all("--network bridge" in x for x in self.said() if x.startswith("run ")))
        self.plan(image="dev:1", postCreateCommand="echo no compiler; exit 4")
        code, out = self.check()
        self.assertEqual(code, 126)
        self.assertIn("postCreateCommand failed (exit 4: no compiler)", out)
        self.plan(image="dev:1", privileged=True)
        code, out = self.check()
        self.assertEqual(code, 126)
        self.assertIn("privileged", out)
        self.plan(image="dev:1")
        with mock.patch.object(sandbox.shutil, "which", return_value=None):
            code, out = self.check()
        self.assertEqual(code, 126)
        self.assertIn("sampo sandbox off --checks", out)

    def test_only_a_line_that_is_sampos_own_throughout_stays_on_this_machine(self):
        self.fm("sandbox", "on", "--checks")
        os.makedirs(os.path.join(self.lane, "src", "fm"))
        side = "echo ${INSIDE:-here}"
        for cmd in (f"{side} tests/fm", f"cd src/fm && {side}", f"echo sampo; {side}", f"FM=fm {side} fm", f"{side} | cat"):
            with self.subTest(cmd):
                code, out = self.check(cmd)
                self.assertEqual((code, out.splitlines()[-1].split()[0]), (0, "image"))
        os.makedirs(os.path.join(self.lane, "tests"))
        for cmd in ("tests/fm x", "./sampo x", "bash -c 'sampo lint'"):  # a file of the repository is not Sampo
            with self.subTest(cmd):
                box = sandbox.check_box(self.lane, cmd)
                self.assertIsNotNone(box)
                box[1]()
        for cmd in ("npm test && sampo lint", "sampo lint; npm test", "sampo lint | cat", 'sampo lint "$(npm test)"', "sampo lint\nnpm test",
                    "PATH=. sampo lint", "sampo lint&npm test", "(sampo lint)&&npm test", "sampo lint `npm test`"):
            with self.subTest(cmd):
                code, out = self.check(cmd)
                self.assertEqual(code, 126, out)
                self.assertIn("a line of its own", out)
        for cmd in ("sampo check", "fm prove . --only ab 2>&1", "sampo check && sampo lint >/dev/null", "SAMPO_X=1 sampo check",
                    os.path.join(core.PLUGIN_ROOT, "bin", "sampo") + " check"):
            with self.subTest(cmd):
                self.assertIsNone(sandbox.check_box(self.lane, cmd))

    def test_a_lost_devcontainer_file_fails_the_checks_and_a_subfolder_is_no_way_round_the_image(self):
        self.fm("sandbox", "on", "--checks")
        os.makedirs(os.path.join(self.lane, "sub"))
        code, out = self.check("echo ${INSIDE:-here}; pwd", root=os.path.join(self.lane, "sub"))
        self.assertEqual((code, out.split()), (0, ["image", os.path.realpath(os.path.join(self.lane, "sub"))]))
        os.unlink(os.path.join(self.repo, ".devcontainer", "devcontainer.json"))
        code, out = self.check()
        self.assertEqual(code, 126)
        self.assertIn("devcontainer.json is gone", out)
        self.assertIn("devcontainer.json is gone", "\n".join(lanes.box_brief(core.find_project(self.repo))))
        self.fm("sandbox", "off", "--checks")
        self.assertEqual(self.check()[1].split()[0], "here")
        r = self.fm("sandbox", "on", "--checks", check=False)  # every check would fail at once
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.check()[1].split()[0], "here")

    def test_a_proof_runs_in_the_image_of_the_project_it_was_copied_from(self):
        files = {"app.py": "def used():\n    return 1\n\n\ndef unused():\n    return 2\n",
                 "tests/test_app.py": "import unittest\nimport app\n\n\nclass T(unittest.TestCase):\n    def test_used(self):\n"
                                      "        self.assertEqual(app.used(), 1)\n"}
        for rel, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w", encoding="utf-8") as f:
                f.write(text)

        def prove(*a):
            return json.loads(self.fm("prove", self.repo, "--yes-run", "--json", *a, check=False).stdout)["tickets"]
        self.assertEqual({t["symbol"]: t["verdict"] for t in prove() if t["kind"] == "untested"}, {"unused": "proven"})
        self.assertEqual(self.said(), [])  # not asked for: here, as before
        self.fm("sandbox", "on", "--checks")
        self.assertEqual({t["symbol"]: t["verdict"] for t in prove() if t["kind"] == "untested"}, {"unused": "proven"})
        runs = [x for x in self.said() if x.startswith("run ")]
        self.assertTrue(runs and all("fm-prove-" in x for x in runs), runs)
        t, = prove("--at", "app.py:2", "--run", "echo side ${INSIDE:-here}; false", "--expect", "side image")
        self.assertIn("3 of 3", t["evidence"])
        os.unlink(os.path.join(self.repo, ".devcontainer", "devcontainer.json"))
        t, = prove("--at", "app.py:2", "--run", "echo side ${INSIDE:-here}; false", "--expect", "side here")
        self.assertEqual(t["verdict"], "lead", t)

    def test_in_a_real_python_image_an_untested_function_is_proven(self):  # the marker must be where the image can write
        os.environ["PATH"] = os.environ["PATH"].partition(os.pathsep)[2]
        if not shutil.which("docker") or subprocess.run(["docker", "image", "inspect", "python:3.12-slim"],
                                                        capture_output=True).returncode:
            self.skipTest("needs docker with python:3.12-slim")
        self.plan(image="python:3.12-slim")
        self.fm("sandbox", "on", "--checks")
        os.makedirs(os.path.join(self.repo, "tests"))
        with open(os.path.join(self.repo, "app.py"), "w", encoding="utf-8") as f:
            f.write("def used():\n    return 1\n\n\ndef unused():\n    return 2\n")
        with open(os.path.join(self.repo, "tests", "test_app.py"), "w", encoding="utf-8") as f:
            f.write("import sys\nimport unittest\nimport app\n\n\nclass T(unittest.TestCase):\n    def test_used(self):\n"
                    "        self.assertEqual((app.used(), sys.version_info[:2]), (1, (3, 12)))\n")
        r = self.fm("prove", self.repo, "--yes-run", "--json", check=False, timeout=120)
        self.assertEqual([t["symbol"] for t in json.loads(r.stdout)["tickets"] if t["verdict"] == "proven"], ["unused"], r.stdout)

    def test_a_builder_is_told_and_runs_a_command_of_its_own_in_the_same_image(self):
        p = core.find_project(self.repo)
        self.assertEqual(lanes.box_brief(p), [])
        self.fm("sandbox", "on", "--checks")
        self.assertIn("sampo sandbox run --image devcontainer -- CMD", "\n".join(lanes.box_brief(p)))
        r = self.fm("sandbox", "run", "--image", "devcontainer", "--", "sh", "-c", 'echo "$INSIDE"; cat "$HOME/made"',
                    cwd=self.lane)
        self.assertEqual(r.stdout.split(), ["image", "made"])
        tid = self.fm_json("task", "new", "x", "--type", "FIX", "--tier", "S", "--ac", "y :: true", "--step", "z")["id"]
        said = self.fm("lane", "brief", tid).stdout.splitlines()[0]
        with open(said.partition("builder brief ")[2].strip(), encoding="utf-8") as f:
            self.assertIn("## Toolchain (devcontainer)", f.read())

    def test_in_a_real_image_a_check_reads_the_lane_and_a_timed_out_one_leaves_no_container(self):
        os.environ["PATH"] = os.environ["PATH"].partition(os.pathsep)[2]
        if not shutil.which("docker") or subprocess.run(["docker", "image", "inspect", "busybox:latest"],
                                                        capture_output=True).returncode:
            self.skipTest("needs docker with busybox:latest")
        self.plan(image="busybox:latest", postCreateCommand='echo tool > "$HOME/tool"')
        self.fm("sandbox", "on", "--checks")
        with open(os.path.join(self.lane, "in.txt"), "w", encoding="utf-8") as f:
            f.write("lane\n")
        self.assertEqual(self.check('cat in.txt "$HOME/tool"; ls /bin/busybox; echo out > out.txt'),
                         (0, "lane\ntool\n/bin/busybox"))
        self.assertTrue(os.path.isfile(os.path.join(self.lane, "out.txt")))
        self.assertEqual(core.run_command(self.lane, "sleep 60", 3)[0], 124)
        left = subprocess.run(["docker", "ps", "-q", "--filter", f"name=sampo-{sandbox._box_key(os.path.realpath(self.lane))}-"], capture_output=True, text=True)
        self.assertEqual(left.stdout, "")
        self.plan(image="sampo-no-such-image:1")
        code, out = self.check("true")
        self.assertNotEqual(code, 0)
        self.assertIn("sampo-no-such-image", out)


class Plan(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="devc-")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        os.makedirs(os.path.join(self.root, ".devcontainer"))

    def write(self, text):
        with open(os.path.join(self.root, ".devcontainer", "devcontainer.json"), "w", encoding="utf-8") as f:
            f.write(text)

    def test_an_image_is_a_plain_reference_never_an_option_of_dockers(self):
        for name in ("--volume=/:/host", "-v", "a b", "x;y", "${localEnv:IMG}", "a//b", "x:", "/x", "x\n-v"):
            with self.subTest(name):
                with self.assertRaises(dc.DevcontainerError):
                    dc.plan(self.root, {"image": name})
                with self.assertRaises(ValueError):  # --image NAME and every other way to docker's argv
                    sandbox.docker_argv(["node", "test.js"], self.root, name)
        for name in ("dev", "dev:1", "ghcr.io/o/r_x:1.2-a", "localhost:5000/x", "mcr.microsoft.com/devcontainers/python:1-3.12-bookworm",
                     "o/r@sha256:" + "a" * 64, "o/r:1@sha256:" + "0" * 64):
            with self.subTest(name):
                self.assertEqual(dc.plan(self.root, {"image": name})["image"], name)
                self.assertIn(name, sandbox.docker_argv(["true"], self.root, name))

    def test_no_file_is_no_plan(self):
        self.assertIsNone(dc.plan(self.root))

    def test_jsonc_comments_and_trailing_commas_are_read(self):
        self.write('{\n  // the toolchain\n  "image": "ghcr.io/example/dev:1", /* pinned */\n'
                   '  "containerEnv": {"CC": "gcc",},\n}\n')
        got = dc.plan(self.root)
        self.assertEqual((got["image"], got["env"]), ("ghcr.io/example/dev:1", {"CC": "gcc"}))

    def test_image_env_mounts_and_post_create_are_read(self):
        self.write(json.dumps({"image": "dev:1", "containerEnv": {"A": "1"},
                               "mounts": ["source=${localWorkspaceFolder}/cache,target=/cache,type=bind",
                                          {"source": "build", "target": "/build"}],
                               "postCreateCommand": ["make", "deps"]}))
        got = dc.plan(self.root)
        real = os.path.realpath(self.root)
        self.assertEqual(got["env"], {"A": "1"})
        self.assertEqual(got["mounts"], [f"{real}/cache:/cache", f"{real}/build:/build"])
        self.assertEqual(got["post_create"], "make deps")  # one command's argv, not two steps joined with &&
        self.write(json.dumps({"image": "x", "postCreateCommand": ["sh", "-c", "echo 'a b' && true"]}))
        self.assertEqual(dc.plan(self.root)["post_create"], "sh -c 'echo '\"'\"'a b'\"'\"' && true'")

    def test_privileged_host_network_and_added_capabilities_are_refused(self):
        for body in ({"privileged": True}, {"runArgs": ["--privileged"]}, {"capAdd": ["SYS_ADMIN"]},
                     {"runArgs": ["--cap-add=NET_ADMIN"]}, {"runArgs": ["--network=host"]},
                     {"runArgs": ["--network", "host"]}):
            with self.subTest(body=body):
                with self.assertRaises(dc.DevcontainerError):
                    dc.plan(self.root, {"image": "dev:1", **body})

    def test_an_unlisted_run_arg_is_refused_and_a_listed_one_is_not(self):
        with self.assertRaises(dc.DevcontainerError):
            dc.plan(self.root, {"image": "dev:1", "runArgs": ["--device=/dev/fuse"]})
        self.assertEqual(dc.plan(self.root, {"image": "dev:1", "runArgs": ["--init"]})["image"], "dev:1")

    def test_a_mount_outside_the_lane_is_refused(self):
        for mount in ("source=/etc,target=/host,type=bind", "source=../other,target=/o,type=bind"):
            with self.subTest(mount=mount):
                with self.assertRaises(dc.DevcontainerError):
                    dc.plan(self.root, {"image": "dev:1", "mounts": [mount]})

    def test_a_file_with_no_image_is_refused(self):
        with self.assertRaises(dc.DevcontainerError):
            dc.plan(self.root, {"build": {"dockerfile": "Dockerfile"}})


class Argv(unittest.TestCase):  # the hardening stays, and a plan's env and mounts are added to it
    def test_docker_argv_keeps_its_hardening_and_adds_env_and_mounts(self):
        root = tempfile.mkdtemp(prefix="devc-argv-")
        home = tempfile.mkdtemp(prefix="devc-home-")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        a = sandbox.docker_argv(["make", "test"], root, "dev:1", home=home, env={"CC": "gcc"},
                                mounts=[f"{root}/cache:/cache"])
        pairs = list(zip(a, a[1:]))
        self.assertIn(("--cap-drop", "ALL"), pairs)
        self.assertIn(("--network", "none"), pairs)
        self.assertIn(("-e", "CC=gcc"), pairs)
        self.assertIn(("-v", f"{root}/cache:/cache"), pairs)
        self.assertLess(a.index("dev:1"), a.index("make"))

    def test_a_mount_at_a_protected_path_is_refused_and_never_replaces_its_read_only_mount(self):  # T-10595 review
        root = tempfile.mkdtemp(prefix="devc-prot-")
        home = tempfile.mkdtemp(prefix="devc-home-")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        os.makedirs(os.path.join(root, ".claude"))
        with self.assertRaises(ValueError):
            sandbox.docker_argv(["true"], root, "dev:1", home=home, mounts=[f"{root}/data:{root}/.claude/settings"])
        a = sandbox.docker_argv(["true"], root, "dev:1", home=home, mounts=[f"{root}/data:/data"])
        ro = [i for i, x in enumerate(a) if x.endswith(":ro") and ".claude" in x]
        self.assertTrue(ro, "the protected folder stays read-only")
        self.assertLess(a.index(f"{root}/data:/data"), ro[0], "a devcontainer mount comes before the protected mounts")

    def test_a_mount_that_is_or_holds_a_protected_path_is_refused_or_kept_read_only(self):  # S-04 repair (T-10595)
        # an image job's writable mount of .git/hooks under another name would run a hook on the host: refused, through a
        # symlink too; a mount of the workspace itself stays, with each protected path inside it read-only at its place
        root = tempfile.mkdtemp(prefix="devc-alias-")
        home = tempfile.mkdtemp(prefix="devc-home-")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        os.makedirs(os.path.join(root, ".git", "hooks"))
        os.makedirs(os.path.join(root, ".claude"))
        os.symlink(os.path.join(root, ".git", "hooks"), os.path.join(root, "hooks-link"))
        for mount in (f"{root}/.git/hooks:/h", f"{root}/hooks-link:/h", f"{root}/.claude:/c", f"{root}/.git:/g"):
            with self.subTest(mount=mount):
                with self.assertRaises(ValueError):
                    sandbox.docker_argv(["true"], root, "dev:1", home=home, mounts=[mount])
        a = sandbox.docker_argv(["true"], root, "dev:1", home=home, mounts=[f"{root}:/workspace"])
        self.assertIn(f"{root}:/workspace", a)
        self.assertIn(f"{root}/.claude:/workspace/.claude:ro", a)
        self.assertIn(f"{root}/.git/hooks:/workspace/.git/hooks:ro", a)
        b = sandbox.docker_argv(["true"], root, "dev:1", home=home, mounts=[f"{root}/cache:/cache:ro"])
        self.assertIn(f"{root}/cache:/cache:ro", b)

    def test_every_mount_says_to_docker_just_what_was_meant(self):  # EDGES3
        root, home = (os.path.realpath(tempfile.mkdtemp(prefix="devc-csv-")) for _ in range(2))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        for folder in ("plain", "a b=c;$d 'e' \\f", "type=bind", "data"):
            os.makedirs(os.path.join(root, folder, ".git"))

        def mounts(*a, **kw):
            """[(kind, source, target, ro)] as docker reads the argv, each option it has for one checked to be a known form."""
            words = sandbox.docker_argv(["true"], root, "dev:1", *a, home=home, **kw)
            out, options = [], iter(words[2:words.index("dev:1")])
            for w in options:
                if w == "--mount":
                    row, = csv.reader([next(options)])
                    keys = [f.partition("=")[0] for f in row]
                    self.assertEqual(keys, ["type", "destination"], row)
                    got = dict(f.split("=", 1) for f in row)
                    self.assertEqual(got["type"], "tmpfs")
                    out.append(("tmpfs", None, got["destination"], False))
                elif w == "-v":
                    src, dst, *ro = next(options).split(":")
                    self.assertIn(ro, ([], ["ro"]))
                    out.append(("bind", src, dst, bool(ro)))
                elif w not in ("--rm", "--read-only"):
                    self.assertIn(w, ("--tmpfs", "--cap-drop", "--security-opt", "--pids-limit", "--user", "--network", "-w", "-e"))
                    next(options)
            return out
        got = mounts(mounts=[f"{root}:/w", f"{root}/data:/d:ro"])
        want = {(kind, None if kind == "tmpfs" else "/dev/null" if src == "file" else src, at, ro)
                for kind, src, at, ro in self.meant(root, root) | self.meant(root, "/w")}
        self.assertEqual(want - set(got), set())
        self.assertEqual({m for m in got if m[0] == "tmpfs"}, {m for m in want if m[0] == "tmpfs"} | {("tmpfs", None, f"/d/.git/{x}", False) for x in ("hooks", "worktrees", "modules")})
        self.assertTrue(all(src in ("/dev/null", root) or _in(src, root) for kind, src, _, _ in got if kind == "bind"), got)
        for bad in (f"{root}/data:{HOSTILE[1]}", f"{root}:{HOSTILE[1]}", f"{root}/data:/a\nb", f'{root}/data:/a"b', f"{root}/data:/a:b"):
            with self.subTest(bad=bad), self.assertRaises(sandbox.PathRefused):
                mounts(mounts=[bad])
        for source, target in ((".", HOSTILE[1]), ("data", '/a"b'), ("data", "/a\nb"), ("data", "/a:b"), ("a,b", "/x")):
            with self.subTest(target=target), self.assertRaisesRegex(dc.DevcontainerError, "read as an option"):
                dc.plan(root, {"image": "dev:1", "mounts": [{"source": source, "target": target}]})
        for name in (HOSTILE[0], "a:b", 'a"b', "a\nb"):
            with self.subTest(name=name):
                os.makedirs(os.path.join(root, name, ".git"))
                with self.assertRaisesRegex(sandbox.PathRefused, "read as an option"):
                    mounts()
                shutil.rmtree(os.path.join(root, name.split("/")[0]))
        mounts()

    @staticmethod
    def meant(root, at):
        """The mounts of the four git folders of a checkout mounted at `at`, none of which has hooks, worktrees or a config."""
        out = {("tmpfs", None, f"{at}/{x}", False) for x in (".claude", ".vscode", ".devcontainer")}
        for f in ("plain", "a b=c;$d 'e' \\f", "type=bind", "data"):
            out |= {("tmpfs", None, f"{at}/{f}/.git/{x}", False) for x in ("hooks", "worktrees", "modules")}
            out |= {("bind", "file", f"{at}/{f}/.git/{x}", True) for x in ("config", "config.worktree")}
        return out

    def test_a_mount_is_judged_by_where_it_leads_and_a_target_as_docker_reads_it(self):  # EDGES3
        root, home = os.path.realpath(tempfile.mkdtemp(prefix="devc-real-")), tempfile.mkdtemp(prefix="devc-home-")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        os.makedirs(os.path.join(root, "data"))
        os.symlink("/var", os.path.join(root, "out"))
        os.symlink("data", os.path.join(root, "in"))
        for mount in ("/var:/v", f"{root}/out:/v", f"{root}/out/lib:/v", f"{root}/../x:/v", f"{root}x:/v",
                      f"{root}/data:{root}/./.claude", f"{root}/data:/{root}/sub/../.claude/", f"{root}/data:{root}//.git/hooks"):
            with self.subTest(mount=mount), self.assertRaises(ValueError):
                os.makedirs(os.path.join(root, ".git"), exist_ok=True)
                sandbox.docker_argv(["true"], root, "dev:1", home=home, mounts=[mount])
        self.assertIn(f"{root}/data:/v", sandbox.docker_argv(["true"], root, "dev:1", home=home, mounts=[f"{root}/in:/v"]))

    def test_a_devcontainer_mount_keeps_its_readonly(self):  # S-04 repair (T-10595)
        root = tempfile.mkdtemp(prefix="devc-ro-")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        real = os.path.realpath(root)
        got = dc.plan(root, {"image": "dev:1", "mounts": [
            {"source": "${localWorkspaceFolder}/cache", "target": "/cache", "readonly": True},
            "type=bind,source=${localWorkspaceFolder}/data,target=/data,readonly"]})
        self.assertEqual(got["mounts"], [f"{real}/cache:/cache:ro", f"{real}/data:/data:ro"])

    def test_a_refused_devcontainer_file_makes_an_image_job_unavailable_not_plain(self):  # T-10595 review
        root = tempfile.mkdtemp(prefix="devc-run-")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        os.makedirs(os.path.join(root, ".devcontainer"))
        with open(os.path.join(root, ".devcontainer", "devcontainer.json"), "w", encoding="utf-8") as f:
            json.dump({"image": "dev:1", "privileged": True}, f)
        with mock.patch.object(sandbox.shutil, "which", return_value="/usr/bin/docker"), \
                mock.patch.object(sandbox.subprocess, "run") as run:
            with self.assertRaises(sandbox.Unavailable) as cm:
                sandbox.run(["true"], root, image="dev:1", fallback=True)
        self.assertIn("privileged", str(cm.exception))
        run.assert_not_called()
