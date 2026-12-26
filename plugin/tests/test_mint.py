"""T-2978: scenario minting in real repos. One deterministic mutation per scenario, kept only when the project's own
tests go red on the mutant and stay green unmutated; a mutant the tests miss is dropped and counted; the main checkout
and HEAD stay untouched. Minted scenarios are graded like seeded ones (test_exam covers the grading)."""
# map-links: plugin/lib/sampo/mint.py plugin/lib/sampo/louhi.py plugin/lib/sampo/cli.py

import json
import os
import subprocess
import sys

from helpers import ForemanTestCase, git_repo, read_text

CALC = '''def clamp(x, lo, hi):
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def window(xs, k):
    out = []
    for i in range(len(xs) - k + 1):
        out.append(xs[i:i + k])
    return out
'''

TEST_CALC = '''import unittest

from calc import clamp, window


class Calc(unittest.TestCase):
    def test_clamp_low(self):
        self.assertEqual(clamp(-1, 0, 10), 0)

    def test_clamp_high(self):
        self.assertEqual(clamp(11, 0, 10), 10)

    def test_clamp_inside(self):
        self.assertEqual(clamp(5, 0, 10), 5)

    def test_window(self):
        self.assertEqual(window([1, 2, 3], 2), [[1, 2], [2, 3]])
'''

RUN = '''import os
import sys
import unittest

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, ".."))
suite = unittest.defaultTestLoader.discover(here)
sys.exit(0 if unittest.TextTestRunner(verbosity=0).run(suite).wasSuccessful() else 1)
'''


class _MintRepo(ForemanTestCase):
    """The fixture repo (setUp), write(), git() and mint(): no tests of its own (T-3815), so a subclass shares them."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.repo = git_repo(self.tmp, "proj")
        os.makedirs(os.path.join(self.repo, "tests"))
        self.write("calc.py", CALC)
        self.write(os.path.join("tests", "test_calc.py"), TEST_CALC)
        self.write(os.path.join("tests", "run.py"), RUN)
        self.git("add", ".")
        self.git("commit", "-qm", "calc with tests")
        self.head = self.git("rev-parse", "HEAD").strip()

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True, text=True).stdout

    def mint(self, *args):
        return self.fm_json("exam", "gen", "--from-repo", self.repo, "--n", "6", "--seed", "3", *args)

class MintFromRepo(_MintRepo):
    def test_keeps_caught_mutants_drops_and_counts_missed_ones(self):
        # the <=/>= swaps at the clamp bounds are never tested at x == lo or x == hi, so the suite stays green: missed
        r = self.mint()
        m = r["minted"]
        self.assertGreaterEqual(m["kept"], 1)
        self.assertGreaterEqual(m["missed"], 1)
        self.assertEqual(m["tried"], m["kept"] + m["missed"] + m["skipped"])
        self.assertEqual(len(r["scenarios"]), m["kept"])
        self.assertLessEqual(m["kept"], 6)  # --n bounds the kept scenarios

    def test_each_minted_scenario_is_a_bug_planted_in_a_real_file_and_symbol(self):
        r = self.mint()
        self.assertTrue(r["scenarios"])
        for s in r["scenarios"]:
            key = json.loads(read_text(os.path.join(os.path.dirname(s["repo"]), "key.json")))
            self.assertEqual(s["kind"], "bug")
            self.assertEqual(key["origin"], "minted")
            self.assertEqual(key["exec_t"], 120)  # mint's CAP_S: grading gives the real suite the cap minting gave it
            # T-3004: a bug report names what went red; without it a model hunts the wrong suite in a big repo
            self.assertIn(key["commands"]["exec"], key["request"])
            self.assertIn(key["commands"]["exec"], s["request"])
            self.assertEqual(len(key["defects"]), 1)
            d = key["defects"][0]
            self.assertEqual(d["files"], ["calc.py"])
            self.assertIn(d["symbols"][0], ("clamp", "window"))
            # the planted file differs from the clean one and still compiles (a mutant is one valid edit)
            planted = read_text(os.path.join(s["repo"], "calc.py"))
            clean = read_text(os.path.join(os.path.dirname(s["repo"]), "hidden", "clean", "calc.py"))
            self.assertEqual(clean, CALC)
            self.assertNotEqual(planted, CALC)
            compile(planted, "calc.py", "exec")

    def test_minted_scenarios_run_and_grade_by_planted_file_and_symbol(self):
        # the oracle answers from the key: closes every minted scenario; a finding in the wrong file or the wrong
        # symbol closes none of them (the grade reads the planted file and symbol, as seeded scenarios do)
        r = self.mint()
        ids = sorted(s["id"] for s in r["scenarios"])
        o = self.fm_json("exam", "run", r["run"], "--agent", "oracle")
        self.assertEqual(sorted(o["closed"]["train"] + o["closed"]["holdout"]), ids)
        self.assertEqual(self.fm_json("exam", "check", r["run"])["checked"], len(ids))
        run_dir = os.path.join(os.path.dirname(os.path.dirname(r["scenarios"][0]["repo"])))
        for sid, wrong in ((ids[0], {"file": "calc.py", "symbol": "nope"}), (ids[1], {"file": "other.py", "symbol": "clamp"})):
            ans = os.path.join(run_dir, "answers", "oracle", sid + ".json")
            a = json.loads(read_text(ans))
            a["findings"] = [dict(wrong, says="wrong place")]
            with open(ans, "w", encoding="utf-8") as f:
                json.dump(a, f)
        g = self.fm_json("exam", "grade", r["run"], "--agent", "oracle")
        closed = g["closed"]["train"] + g["closed"]["holdout"]
        self.assertNotIn(ids[0], closed)
        self.assertNotIn(ids[1], closed)
        self.assertEqual(sorted(closed), ids[2:])

    def test_is_deterministic_per_seed(self):
        a = self.mint()["minted"]["mutations"]
        b = self.mint()["minted"]["mutations"]
        self.assertTrue(a)
        self.assertEqual(a, b)

    def test_main_checkout_and_head_are_untouched(self):
        before = self.git("status", "--porcelain")
        self.mint()
        self.assertEqual(self.git("rev-parse", "HEAD").strip(), self.head)
        self.assertEqual(self.git("status", "--porcelain"), before)
        self.assertEqual(read_text(os.path.join(self.repo, "calc.py")), CALC)
        self.assertEqual(self.git("branch", "--format=%(refname:short)").split(), ["main"])
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1)

    def test_a_sensitive_repo_is_never_minted(self):  # T-2995 review: its journals would become training data
        os.makedirs(os.path.join(self.repo, ".claude"))
        self.write(os.path.join(".claude", "settings.json"), '{"permissions": {"defaultMode": "default"}}')
        r = self.fm("exam", "gen", "--from-repo", self.repo, "--n", "2", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("sensitive", r.stderr)

    def test_red_at_head_mints_nothing(self):
        self.write(os.path.join("tests", "test_calc.py"), TEST_CALC + "\n    def test_broken(self):\n        self.fail()\n")
        self.git("commit", "-qam", "a red test at HEAD")
        r = self.mint()
        self.assertEqual(r["minted"]["kept"], 0)
        self.assertEqual(r["scenarios"], [])
        self.assertIn("red", r["minted"]["reason"])


class MintWithUntrackedDeps(_MintRepo):  # T-2987: real projects keep their deps out of git (.venv, node_modules)
    def setUp(self):
        from sampo import landlock
        ok, why = landlock.available()
        if not ok:  # a linked repo is minted only confined; elsewhere (no Landlock) the mint refuses, by design
            self.skipTest(why)
        super().setUp()
        lib =os.path.join(self.repo, ".venv", "lib")
        os.makedirs(lib)
        os.makedirs(os.path.join(self.repo, ".venv", "bin"))
        with open(os.path.join(lib, "helperlib.py"), "w") as f:
            f.write("ONE = 1\n")
        py = os.path.join(self.repo, ".venv", "bin", "python3")  # a venv's interpreter: its lib is on the path
        with open(py, "w") as f:
            f.write(f'#!/bin/sh\nPYTHONPATH="$(dirname "$0")/../lib:$PYTHONPATH" exec {sys.executable} "$@"\n')
        os.chmod(py, 0o755)
        self.write(".gitignore", ".venv/\n")
        self.write(os.path.join("tests", "test_calc.py"), "import helperlib  # only in the untracked venv\n" + TEST_CALC)
        self.git("add", ".")
        self.git("commit", "-qm", "tests need the venv")
        self.head = self.git("rev-parse", "HEAD").strip()

    def test_mints_through_the_linked_venv_and_leaves_it_untouched(self):
        before = sorted(os.listdir(os.path.join(self.repo, ".venv", "lib")))
        r = self.mint()
        self.assertGreaterEqual(r["minted"]["kept"], 1, r["minted"])
        self.assertEqual(sorted(os.listdir(os.path.join(self.repo, ".venv", "lib"))), before)  # no __pycache__ written
        key = json.loads(read_text(os.path.join(os.path.dirname(r["scenarios"][0]["repo"]), "key.json")))
        self.assertEqual(key["env"]["PYTHONPATH"], "src:.")  # the copy's sources shadow an editable install
        self.assertTrue(os.path.islink(os.path.join(r["scenarios"][0]["repo"], ".venv")))

    def test_a_uv_run_becomes_the_linked_venvs_interpreter(self):  # uv would re-sync the venv; its bin runs python instead
        r = self.mint("--test-cmd", "uv run python3 -B tests/run.py")
        self.assertEqual(r["minted"]["command"], "python3 -B tests/run.py")
        self.assertGreaterEqual(r["minted"]["kept"], 1, r["minted"])  # green only if python3 is the venv's (helperlib)
        key = json.loads(read_text(os.path.join(os.path.dirname(r["scenarios"][0]["repo"]), "key.json")))
        self.assertEqual(key["env"]["PATH"].split(os.pathsep)[0], os.path.join(self.repo, ".venv", "bin"))

    def test_a_given_test_command_replaces_the_detected_one(self):  # a slow suite mints against a fast subset
        r = self.mint("--test-cmd", "uv run python3 -B tests/run.py")
        self.assertEqual(r["minted"]["command"], "python3 -B tests/run.py")
        self.assertGreaterEqual(r["minted"]["kept"], 1, r["minted"])

    def test_only_limits_the_mutated_files(self):  # a big repo mints from one module and the tests that cover it
        self.write("other.py", "def twice(x):\n    if x > 0:\n        return x * 2\n    return 0\n")
        self.git("add", ".")
        self.git("commit", "-qm", "an uncovered module")
        r = self.mint("--only", "other.py")
        self.assertEqual(r["minted"]["kept"], 0)  # its mutants exist, but no test covers other.py
        self.assertGreaterEqual(r["minted"]["missed"], 1)
        self.assertTrue(all(m.startswith("other.py:") for m in r["minted"]["mutations"]))

    def test_grading_copies_keep_a_linked_dep_dir_and_skip_a_real_one(self):  # a minted TS repo graded without tsc
        from sampo import louhi
        src = os.path.join(self.tmp, "graded")
        os.makedirs(os.path.join(src, "real", "node_modules"))
        os.makedirs(os.path.join(src, "deps"))
        os.symlink(os.path.join(src, "deps"), os.path.join(src, "node_modules"))
        tmp, dst = louhi._copy(src)
        self.assertTrue(os.path.islink(os.path.join(dst, "node_modules")))
        self.assertFalse(os.path.exists(os.path.join(dst, "real", "node_modules")))

    def test_a_test_that_writes_into_the_linked_venv_cannot_change_it(self):  # T-2987 review: the link reaches the source's venv
        helper = os.path.join(self.repo, ".venv", "lib", "helperlib.py")
        before = read_text(helper)
        # the write goes through the copy's link (tests/../.venv), so it lands in the source's venv unless refused
        self.write(os.path.join("tests", "test_calc.py"),
                   "import os\n"
                   "with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.venv', 'lib', "
                   "'helperlib.py'), 'a') as f:\n    f.write('# written\\n')\n" + TEST_CALC)
        self.git("commit", "-qam", "a test that writes into the venv")
        r = self.mint()
        self.assertEqual(r["minted"]["kept"], 0)
        self.assertIn("red", r["minted"]["reason"])  # the write is refused, so the suite is red at HEAD and mints nothing
        self.assertEqual(read_text(helper), before)  # the source's venv is byte-for-byte what it was

    def test_a_suite_that_uses_a_temp_folder_mints_and_grades_confined(self):  # T-11115: it was red at HEAD before
        from sampo import louhi
        self.write(os.path.join("tests", "test_calc.py"), "import tempfile\ntempfile.mkdtemp()\n" + TEST_CALC)
        self.git("commit", "-qam", "a test with a temp folder")
        r = self.mint()
        self.assertGreater(r["minted"]["kept"], 0, r["minted"])
        target = os.path.join(self.tmp, "graded-tmp")
        os.makedirs(target)
        with open(os.path.join(target, "t.py"), "w") as f:
            f.write("import tempfile\ntempfile.mkdtemp()\n")
        ok, why = louhi._run({"commands": {"exec": f"{sys.executable} t.py"}, "confined": True}, target, "t.py")
        self.assertTrue(ok, why)

    def test_a_grading_run_cannot_write_into_the_linked_venv(self):  # T-2987: a minted repo is graded confined too
        from sampo import louhi
        victim = os.path.join(self.repo, ".venv", "lib", "helperlib.py")
        before = read_text(victim)
        target = os.path.join(self.tmp, "graded")
        os.makedirs(target)
        with open(os.path.join(target, "write.sh"), "w") as f:
            f.write(f"echo '# written' >> {victim}\n")
        key = {"commands": {"exec": "sh write.sh"}, "env": {}, "confined": True}
        ok, why = louhi._run(key, target, "write.sh")
        self.assertFalse(ok, why)
        self.assertEqual(read_text(victim), before)
        key["confined"] = False  # the control: unconfined, the same run lands its write (what confinement prevents)
        self.assertTrue(louhi._run(key, target, "write.sh")[0])
        self.assertIn("# written", read_text(victim))

    def test_an_old_kernels_missing_truncate_right_is_made_up_by_the_read_only_view(self):  # T-14434: ABI below 3 raised
        from unittest import mock
        from sampo import landlock
        mine, dep = os.path.join(self.tmp, "mine"), os.path.join(self.tmp, "dep")
        os.makedirs(mine)
        with open(dep, "w") as f:
            f.write("whole")
        with mock.patch.object(landlock, "abi", return_value=2):
            rs, pre = landlock.confine([mine])
            self.addCleanup(os.close, rs)
            for how in ("import os; os.truncate(DEP, 0)", "open(DEP, 'w')"):
                r = subprocess.run([sys.executable, "-c", how.replace("DEP", repr(dep))], preexec_fn=pre, cwd=mine,
                                   capture_output=True, text=True)
                self.assertNotEqual(r.returncode, 0, how)
                self.assertEqual(read_text(dep), "whole", how)
        for gone in (mock.patch.object(landlock, "abi", return_value=0),
                     mock.patch.object(landlock, "_view_refused", return_value="user namespaces off")):
            with gone, self.assertRaises(OSError):  # one bound alone is not the bound: refused, as before
                landlock.confine([mine])

    def test_a_confined_run_changes_no_mode_time_or_attribute_outside_its_folders(self):  # T-14434
        from sampo import landlock, louhi
        dep, target = os.path.join(self.repo, ".venv", "lib", "helperlib.py"), os.path.join(self.tmp, "graded-meta")
        os.makedirs(target)
        os.chmod(dep, 0o640)
        os.utime(dep, (1_000_000_000, 1_000_000_000))
        was = os.stat(dep)
        for name, act in (("chmod", "os.chmod(P, 0o600)"), ("utime", "os.utime(P, (5, 5))"),
                          ("xattr", "os.setxattr(P, 'user.sampo', b'x')"),
                          ("chmod by descriptor", "os.fchmod(os.open(P, os.O_RDONLY), 0o600)"),
                          ("a mount made writable again", "import ctypes; l = ctypes.CDLL(None); "
                           "l.mount(None, b'/', None, ctypes.c_ulong(0x1020), None); os.chmod(P, 0o600)")):
            with self.subTest(name):
                with open(os.path.join(target, "t.py"), "w") as f:
                    f.write(f"import os\nP = {dep!r}\n{act}\n")
                ok, why = louhi._run({"commands": {"exec": f"{sys.executable} t.py"}, "confined": True}, target, "t.py")
                self.assertFalse(ok, why)
                now = os.stat(dep)
                self.assertEqual((now.st_mode, now.st_mtime), (was.st_mode, was.st_mtime))
                self.assertEqual(os.listxattr(dep), [])
        with open(os.path.join(target, "t.py"), "w") as f:  # the run's own files keep every one of those calls
            f.write("import os\nopen('own', 'w').close()\nos.chmod('own', 0o600)\nos.utime('own', (5, 5))\n")
        ok, why = louhi._run({"commands": {"exec": f"{sys.executable} t.py"}, "confined": True}, target, "t.py")
        self.assertTrue(ok, why)
        self.assertEqual(landlock._view_refused(), "")

    def test_the_copys_sources_stay_on_the_path_when_a_test_changes_its_folder(self):  # T-14434: PYTHONPATH was relative
        from sampo import louhi
        self.write(os.path.join("tests", "test_calc.py"), "import os, subprocess, sys\n"
                   "subprocess.run([sys.executable, '-c', 'import calc'], cwd=os.path.dirname(os.path.abspath(__file__)), check=True)\n"
                   + TEST_CALC)
        self.git("commit", "-qam", "a test that starts a child in another folder")
        self.assertGreater(self.mint()["minted"]["kept"], 0)
        target = os.path.join(self.tmp, "graded-path")
        os.makedirs(os.path.join(target, "sub"))
        with open(os.path.join(target, "calc.py"), "w") as f:
            f.write(CALC)
        with open(os.path.join(target, "t.py"), "w") as f:
            f.write("import os, subprocess, sys\nsubprocess.run([sys.executable, '-c', 'import calc'], cwd='sub', check=True)\n")
        ok, why = louhi._run({"commands": {"exec": f"{sys.executable} t.py"}, "env": {"PYTHONPATH": "src:."}}, target, "t.py")
        self.assertTrue(ok, why)

    def test_a_machine_that_cannot_bound_a_run_starts_no_suite_and_says_why(self):  # T-14434: it raised for the repo
        from unittest import mock
        from sampo import core as c, landlock, louhi, mint
        with mock.patch.object(landlock, "confine", side_effect=OSError("no bound here")), \
                mock.patch.object(mint, "_verdict", side_effect=AssertionError("a suite was started without its bound")):
            meta = mint.gen(c.find_project(self.repo, create=True), self.repo, n=2, seed=3)
            ok, why = louhi._run({"commands": {"exec": "touch ran"}, "confined": True}, self.tmp, "t.py")
        self.assertEqual((meta["scenarios"], meta["minted"]["kept"], meta["minted"]["tried"]), ([], 0, 0))
        self.assertIn("no bound here", meta["minted"]["reason"])
        self.assertFalse(ok, why)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "ran")), "a grading run is refused the same way")
        for s in self.mint()["scenarios"]:  # and where a bound is there, each key asks for it again
            self.assertIs(json.loads(read_text(os.path.join(os.path.dirname(s["repo"]), "key.json")))["confined"], True)

    def test_a_runner_wrapper_is_unwrapped(self):
        from sampo import mint
        self.assertEqual(mint._unwrap("uv run pytest -q"), "pytest -q")
        self.assertEqual(mint._unwrap("uv run --no-sync --python=3.12 python3 -B tests/run.py"), "python3 -B tests/run.py")
        self.assertEqual(mint._unwrap("poetry run python -m pytest"), "python -m pytest")
        self.assertEqual(mint._unwrap("cargo test"), "cargo test")


class MintWithEditableInstall(_MintRepo):  # T-2987: a venv's editable install points at the source; the copy's src shadows it
    def setUp(self):
        from sampo import landlock
        ok, why = landlock.available()
        if not ok:
            self.skipTest(why)
        super().setUp()
        venv = os.path.join(self.repo, ".venv")
        subprocess.run([sys.executable, "-m", "venv", "--without-pip", venv], check=True, capture_output=True)
        site = subprocess.run([os.path.join(venv, "bin", "python3"), "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"],
                              check=True, capture_output=True, text=True).stdout.strip()
        with open(os.path.join(site, "calc-editable.pth"), "w") as f:  # what `pip install -e <repo>/src` leaves behind
            f.write(os.path.join(self.repo, "src") + "\n")
        os.makedirs(os.path.join(self.repo, "src"))
        self.git("mv", "calc.py", "src/calc.py")
        self.write(".gitignore", ".venv/\n")
        self.git("add", ".")
        self.git("commit", "-qm", "calc moves into src, installed editable")
        self.site = site

    def test_mutants_in_src_shadow_the_editable_install(self):
        before = sorted(os.listdir(self.site))
        r = self.mint()
        self.assertGreaterEqual(r["minted"]["kept"], 1, r["minted"])  # without the copy's src first, every mutant is missed
        self.assertTrue(all(m.startswith("src/calc.py:") for m in r["minted"]["mutations"]))
        self.assertEqual(sorted(os.listdir(self.site)), before)  # the source's venv is untouched
        self.assertEqual(read_text(os.path.join(self.repo, "src", "calc.py")), CALC)

    def test_deps_names_one_cargo_target_for_a_rust_repo_and_no_pythonpath_without_python(self):  # a mutant rebuilds one crate
        from sampo import mint
        src, clean = os.path.join(self.tmp, "src-repo"), os.path.join(self.tmp, "clean")
        os.makedirs(src)
        os.makedirs(clean)
        env = mint._deps(src, clean, "/run/target", ["Cargo.toml", "src/lib.rs"])
        self.assertEqual(env["CARGO_TARGET_DIR"], "/run/target")
        self.assertNotIn("PYTHONPATH", env)  # no .py file, so no PYTHONPATH to shadow anything with

    def test_both_venvs_stay_on_path(self):  # T-14434: the second venv's bin no longer overwrites the first's
        from sampo import mint
        src, clean = os.path.join(self.tmp, "src-repo"), os.path.join(self.tmp, "clean")
        for d in (".venv", "venv"):
            os.makedirs(os.path.join(src, d, "bin"))
        os.makedirs(clean)
        parts = mint._deps(src, clean, "/run/target", ["x.py"])["PATH"].split(os.pathsep)
        self.assertIn(os.path.join(src, ".venv", "bin"), parts)
        self.assertIn(os.path.join(src, "venv", "bin"), parts)

    def test_a_candidate_that_is_a_link_is_refused_and_its_target_untouched(self):  # T-14434: never written through
        from sampo import mint
        outside, root = os.path.join(self.tmp, "outside.py"), os.path.join(self.tmp, "copy")
        with open(outside, "w") as f:
            f.write("x = 1\n")
        os.makedirs(root)
        os.symlink(outside, os.path.join(root, "m.py"))
        x = {"rel": "m.py", "line": 1, "start": 4, "end": 5, "old": "1", "new": "2"}
        with self.assertRaises(ValueError):
            mint._apply(os.path.join(root, "m.py"), x, root)
        self.assertEqual(read_text(outside), "x = 1\n")
        with open(os.path.join(root, "p.py"), "w") as f:
            f.write("x = 1\n")
        mint._apply(os.path.join(root, "p.py"), dict(x, rel="p.py"), root)  # a plain file inside the copy is rewritten
        self.assertEqual(read_text(os.path.join(root, "p.py")), "x = 2\n")
