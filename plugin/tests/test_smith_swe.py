"""bench/smith_swe.py: a local model on public tasks in containers. No container and no network here: docker is a stand-in."""
import contextlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT / "plugin" / "lib")]
import smith_swe as swe  # noqa: E402


class Fake:
    """A container that applies every patch and prints this test log."""
    def __init__(self, log, refuses=()):
        self.log, self.refuses, self.ran = log, refuses, []

    def raw(self, command, seconds=150, stdin=None):
        self.ran.append(command)
        if command == "run the tests":
            return self.log.encode(), 1
        return b"0" * 40 if "rev-parse" in command else b"said no", int(any(x in command for x in self.refuses))


class Grading(unittest.TestCase):
    KEY = dict(test_patch="--- a/tests/test_a.py\n+++ b/tests/test_a.py\n--- /dev/null\n+++ b/tests/test new.py\n", install_config=dict(test_cmd="run the tests"),
               FAIL_TO_PASS=["tests/test_a.py::test_fixed"], PASS_TO_PASS=json.dumps(["tests/test_a.py::test_kept[a"]))

    def grade(self, log, patch=b"x", key=None, **options):
        self.box = Fake(log, **options)

        @contextlib.contextmanager
        def opened(image):
            yield self.box
        with mock.patch.object(swe, "opened", opened):
            return swe.grade(dict(docker_image="i", base_commit="c"), key or self.KEY, patch)

    def test_a_task_with_no_test_to_fix_is_not_resolved(self):
        got = self.grade("PASSED tests/test_a.py::test_kept[a b]\n", key=dict(self.KEY, FAIL_TO_PASS="[]"))
        self.assertFalse(got["resolved"])
        self.assertIn("FAIL_TO_PASS is empty", got["why"])

    def test_a_task_counts_only_when_every_named_test_passes(self):
        good = "PASSED tests/test_a.py::test_fixed\nPASSED tests/test_a.py::test_kept[a b]\n"
        self.assertTrue(self.grade(good)["resolved"])
        self.assertIn("rm -f -- 'tests/test new.py'", "\n".join(self.box.ran))  # the answer's own version of a hidden test goes
        for bad in (good.replace("PASSED tests/test_a.py::test_kept", "FAILED tests/test_a.py::test_kept"), good.split("\n")[0], ""):
            self.assertFalse(self.grade(bad)["resolved"])

    def test_a_patch_that_does_not_apply_is_a_miss_with_its_reason(self):
        got = self.grade("", refuses=("answer.patch",))
        self.assertEqual((got["resolved"], "does not apply" in got["why"]), (False, True))
        self.assertNotIn("answer.patch", "\n".join(self.grade("", patch=b"\n") and self.box.ran))  # nothing to apply

    def test_the_log_is_read_as_the_leaderboard_reads_it(self):
        self.assertEqual(swe.results("PASSED a::b\nFAILED c::d - assert 1 == 2\nERROR e.py\nPASSED\nxPASSED f\n"),
                         {"a::b": "PASSED", "c::d": "FAILED", "e.py": "ERROR"})


class Runs(unittest.TestCase):
    def test_a_solver_run_never_opens_the_answers(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "tasks-m.json").write_text(json.dumps([dict(instance_id="t1", docker_image="i"), dict(instance_id="t2", docker_image="i")]))
            asked = []
            with mock.patch.object(sys, "argv", ["swe", d, "m", "--evidence", d + "/e", "--part", "1/2"]), mock.patch.object(swe, "have"), \
                    mock.patch.object(swe, "work", lambda task, place, config, tries: asked.append(task["instance_id"]) or place.mkdir(parents=True) or dict(terminal="done")), \
                    mock.patch("builtins.print"):
                swe.main()  # keys-m.json does not exist: opening it would raise
            self.assertEqual(asked, ["t2"])
            self.assertEqual(json.loads((folder / "e/m/t2/run.json").read_text()), dict(task="t2", terminal="done"))

    def test_a_mixed_order_is_the_same_each_time_and_each_task_gets_the_minutes_asked_for(self):
        names, orders = [f"org{n // 4}__t{n}" for n in range(12)], []
        for _ in range(2):
            with tempfile.TemporaryDirectory() as d:
                Path(d, "tasks-m.json").write_text(json.dumps([dict(instance_id=x, docker_image="i") for x in names]))
                asked = []
                with mock.patch.object(sys, "argv", ["swe", d, "m", "--evidence", d + "/e", "--mixed", "--minutes", "90"]), mock.patch.object(swe, "have"), \
                        mock.patch.object(swe, "work", lambda task, place, config, tries: asked.append((task["instance_id"], config["minutes"])) or place.mkdir(parents=True) or {}), \
                        mock.patch("builtins.print"):
                    swe.main()
                orders.append(asked)
        self.assertEqual(orders[0], orders[1])
        self.assertEqual({m for _, m in orders[0]}, {90})
        self.assertEqual(sorted(x for x, _ in orders[0]), sorted(names))
        self.assertNotEqual([x for x, _ in orders[0]], names)

    def test_one_huge_file_does_not_cost_the_whole_answer(self):
        with tempfile.TemporaryDirectory() as d:
            def git(*args):
                return subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True, text=True).stdout.strip()
            git("init", "-q")
            Path(d, "a.py").write_text("x = 1\n")
            git("add", "-A")
            git("commit", "-q", "-m", "start")
            base = git("rev-parse", "HEAD")
            Path(d, "a.py").write_text("x = 2\n")
            Path(d, "new file.py").write_text("y = 1\n")
            Path(d, "link").symlink_to("a.py")
            with open(Path(d, "core.123"), "wb") as f:
                f.truncate(swe.SMALL + 1)
            box, asked = object.__new__(swe.Box), []

            def raw(command, seconds=0, stdin=None):
                asked.append(command)
                if "add -A" in command:
                    return b"File size limit exceeded(core dumped) git add -A -N .", 153
                got = subprocess.run(["bash", "-c", command], cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                return got.stdout, got.returncode
            box.raw = raw
            patch = box.patch(base).decode()
        self.assertEqual(len(asked), 2)
        self.assertTrue(patch.startswith("diff --git"), patch[:80])
        for want in ("+x = 2", "+y = 1", "b/link"):
            self.assertIn(want, patch)
        self.assertNotIn("core.123", patch)

    def many(self, patches, said):
        """work() with these patches from its attempts and this answer from the judge."""
        def attempt(task, place, ask, n, plain, seconds):
            (place / f"answer-{n}.patch").write_bytes(patches[n])
            return dict(terminal="done", calls=1, input_tokens=2, output_tokens=3)

        @contextlib.contextmanager
        def opened(image):
            yield Fake("")
        with tempfile.TemporaryDirectory() as d, mock.patch.object(swe, "attempt", attempt), mock.patch.object(swe, "opened", opened), \
                mock.patch.object(swe.repo, "talk", lambda messages, *a: dict(reply=said)), \
                mock.patch.object(swe.native, "lan_call", lambda *a, **k: dict(reply="BEST: 1", input_tokens=0, output_tokens=0)):
            got = swe.work(dict(docker_image="i", problem_statement="p"), Path(d) / "t", {}, len(patches))
            return got["picked"], got["of"], (Path(d) / "t" / "answer.patch").read_bytes()

    def test_of_several_attempts_the_picked_one_is_the_answer(self):
        self.assertEqual(self.many([b"a", b"b", b"c"], "2 is wrong.\nBEST: 3"), (2, 3, b"c"))
        self.assertEqual(self.many([b"a", b"", b"a"], "never asked"), (0, 1, b"a"))  # the same patch twice and an empty one: nothing to pick
        self.assertEqual(self.many([b"", b"b", b"c"], "BEST: 2"), (2, 2, b"c"))
        self.assertEqual(self.many([b"a", b"b"], "I can't say"), (0, 2, b"a"))
        self.assertEqual(self.many([b"a", b"b"], "BEST: 7"), (0, 2, b"a"))

    def test_a_task_named_like_a_path_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "tasks-m.json").write_text(json.dumps([dict(instance_id="../x", docker_image="i")]))
            with mock.patch.object(sys, "argv", ["swe", d, "m", "--evidence", d + "/e"]), self.assertRaisesRegex(SystemExit, "not a task's name"):
                swe.main()

    def test_an_image_named_like_an_option_never_reaches_docker(self):
        for image in ("--privileged", "-v", "a b", "", None, 7):
            with self.subTest(image=image), tempfile.TemporaryDirectory() as d:
                Path(d, "tasks-m.json").write_text(json.dumps([dict(instance_id="t", docker_image=image)]))
                ran = []
                with mock.patch.object(sys, "argv", ["swe", d, "m", "--evidence", d + "/e", "--drop-images"]), mock.patch.object(swe, "docker", lambda *a, **k: ran.append(a)), \
                        self.assertRaisesRegex(SystemExit, "not an image's name"):
                    swe.main()
                self.assertEqual(ran, [])

    def test_a_container_that_did_not_start_is_removed(self):
        for ends in (subprocess.TimeoutExpired("docker", 120), mock.Mock(returncode=125, stdout=b"no")):
            ran = []

            def docker(*argv, **kw):
                ran.append(argv)
                if argv[0] == "run" and isinstance(ends, Exception):
                    raise ends
                return ends
            with self.subTest(ends=ends), mock.patch.object(swe, "docker", docker):
                self.assertRaisesRegex(RuntimeError, "no container", swe.Box, "image")
                self.assertEqual(ran[1], ("rm", "-f", ran[0][ran[0].index("--name") + 1]))

    def test_a_copy_that_takes_too_long_leaves_no_image(self):
        ran = []

        def docker(*argv, **kw):
            ran.append(argv[0])
            if argv[0] == "commit":
                raise subprocess.TimeoutExpired("docker", 600)
            return mock.Mock(returncode=0)
        with mock.patch.object(swe, "docker", docker):
            with self.assertRaisesRegex(RuntimeError, "could not be copied"), swe.Box("image").copy():
                pass
        self.assertEqual(ran, ["run", "commit", "rmi"])

    def test_a_docker_that_hangs_while_cleaning_up_costs_no_answer(self):
        def docker(*argv, **kw):
            if argv[0] in ("rm", "rmi"):
                raise subprocess.TimeoutExpired("docker", 120)
            return mock.Mock(returncode=0)
        with mock.patch.object(swe, "docker", docker):
            with swe.opened("image") as box, box.copy():
                answer = "kept"
        self.assertEqual(answer, "kept")

    def test_a_garbled_answer_ends_one_try_and_keeps_its_patch(self):
        import http.client
        for broken in (json.JSONDecodeError("bad", "x", 0), http.client.IncompleteRead(b"")):
            box = mock.Mock(patch=lambda base: b"kept")
            with self.subTest(broken=broken), tempfile.TemporaryDirectory() as d, mock.patch.object(swe, "opened", lambda image: contextlib.nullcontext(box)), \
                    mock.patch.object(swe, "prepare"), mock.patch.object(swe.repo, "solve", side_effect=broken):
                got = swe.attempt(dict(docker_image="i", problem_statement="p"), Path(d), None, 0)
                self.assertEqual((got["terminal"], Path(d, "answer-0.patch").read_bytes()), ("error", b"kept"))

    def test_a_goal_named_like_a_path_removes_nothing(self):
        for name in ("", "..", "a/b"):  # never a real absolute path here: without the check, the code under test removes it
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d, mock.patch.object(swe.repo.shutil, "rmtree"):
                goals, evidence = Path(d, "goals"), Path(d, "e", "goals")
                goals.mkdir()
                evidence.mkdir(parents=True)
                (evidence / "kept").write_text("x")
                (goals / "run.json").write_text(json.dumps(dict(scenarios=[dict(id=name)])))
                with mock.patch.object(sys, "argv", ["repo", str(goals), "--evidence", d + "/e"]), self.assertRaisesRegex(SystemExit, "not a goal's name"):
                    swe.repo.main()
                self.assertTrue((evidence / "kept").exists())

    def test_the_start_holds_no_later_commit(self):
        with tempfile.TemporaryDirectory() as d:
            tree = Path(d, "tree")
            tree.mkdir()
            env = dict(PATH=os.environ["PATH"], HOME=d, GIT_CONFIG_NOSYSTEM="1")

            def git(*args):
                return subprocess.run(["git", "-C", str(tree), "-c", "user.name=t", "-c", "user.email=t@t", *args], env=env, capture_output=True, text=True)

            def commit(text):
                (tree / "a.py").write_text(text)
                git("add", "-A")
                git("commit", "-q", "-m", text)
                return git("rev-parse", "HEAD").stdout.strip()
            git("init", "-q")
            first, fix = commit("x = 1\n"), commit("x = 2\n")
            git("tag", "fixed")
            git("gc", "-q")  # packed, as an image holds it
            for pack in (tree / ".git/objects/pack").glob("*.pack"):
                pack.with_suffix(".keep").write_text("")
            git("reset", "-q", "--hard", first)

            def raw(command, seconds=0, stdin=None):
                command = command.replace("rm -f /issue.md", "true")  # this runs outside a container
                got = subprocess.run(["bash", "-c", command], cwd=tree, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                return got.stdout, got.returncode
            start = swe.prepare(mock.Mock(raw=raw))
            self.assertEqual(git("cat-file", "-e", start).returncode, 0)
            self.assertNotEqual(git("cat-file", "-e", fix).returncode, 0, "the later commit is still there")

    def test_a_container_gets_no_network_and_no_folder_of_this_machine(self):
        ran = []
        with mock.patch.object(swe, "docker", lambda *a, **k: ran.append(a) or mock.Mock(returncode=0)):
            swe.Box("image")
        argv = ran[0]
        self.assertEqual(argv[argv.index("--network") + 1], "none")
        self.assertEqual(argv[argv.index("--cap-drop") + 1], "ALL")
        self.assertFalse({"-v", "--volume", "--mount", "--privileged"} & set(argv))


if __name__ == "__main__":
    unittest.main()
