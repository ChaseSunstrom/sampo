"""TREE 2.2 (d): a check written before the work, by an agent that will not solve it: when it is honest, who may not touch it,
and the call before the builder. The writer is a stand-in here: no model is asked."""
# map-links: plugin/lib/sampo/checkwriter.py plugin/lib/sampo/checkrun.py plugin/lib/sampo/serve.py plugin/lib/sampo/lanes.py
import contextlib
import io
import json
import os
import pwd
import re
import shutil
import subprocess
import tempfile
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import checkguard, checkrun, cli, sandbox, serve
from sampo import checkwriter as cw
from sampo import core as c
from sampo.checkrun import Spec
from sampo.knobs import cat_work

SHOP = "def total(prices):\n    return sum(prices)\n"
CHECK = '''import unittest

import shop


class Owner(unittest.TestCase):
    def test_a_discount_is_taken_off(self):
        self.assertTrue(hasattr(shop, "discounted"), "no discounted()")
        self.assertEqual(shop.discounted([10, 10], 50), 10)

    def test_a_discount_never_goes_below_zero(self):
        self.assertTrue(hasattr(shop, "discounted"), "no discounted()")
        self.assertEqual(shop.discounted([10], 150), 0)
'''
WRONG = SHOP + "\n\ndef discounted(prices, percent):\n    return total(prices) * (100 - percent) / 100\n"
RIGHT = SHOP + "\n\ndef discounted(prices, percent):\n    return max(0, total(prices) * (100 - percent) / 100)\n"
PATH, CMD = "tests/test_owner_t_1.py", "python3 -m unittest -v tests/test_owner_t_1.py"


class Repo(ForemanTestCase):
    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, "-c", "user.name=t", "-c", "user.email=t@localhost", *args],
                              capture_output=True, text=True, check=True)

    def put(self, rel, text, root=None):
        target = os.path.join(root or self.repo, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(text)

    def commit(self, files, cwd=None):
        for rel, text in files.items():
            self.put(rel, text, cwd)
        self.git("add", "-A", cwd=cwd)
        self.git("commit", "-qm", "files", cwd=cwd)
        return self.git("rev-parse", "HEAD", cwd=cwd).stdout.strip()


@unittest.skipUnless(sandbox.available()[0], "no job sandbox here")
class HonestCheck(Repo):
    def setUp(self):
        super().setUp()
        self.base = self.commit({"shop.py": SHOP, "README.md": "A shop.\n"})

    def prove(self, text=CHECK, wrong=None, right=None, path=PATH):
        return cw.prove(self.repo, self.base, Spec("python", path, "", ""), text, {"shop.py": WRONG} if wrong is None else wrong,
                        {"shop.py": RIGHT} if right is None else right)

    def refused(self, why, **kw):
        got = self.prove(**kw)
        self.assertFalse(got["honest"], got)
        self.assertIn(why, got["why"])

    def test_red_on_empty_red_on_wrong_green_on_right_is_honest(self):
        got = self.prove()
        self.assertTrue(got["honest"], got)
        self.assertEqual({k: v.state for k, v in got["runs"].items()},
                         {"untouched": "failed", "wrong": "failed", "right": "passed", "bare": "passed"})
        self.assertEqual(got["names"], ["Owner.test_a_discount_is_taken_off", "Owner.test_a_discount_never_goes_below_zero"])

    def test_a_check_that_can_not_fail_is_refused(self):
        self.refused("passes on the untouched project", text=CHECK.split("class Owner")[0] + (
            "class Owner(unittest.TestCase):\n    def test_x(self):\n        assert True\n"))

    def test_an_import_error_is_no_failure(self):
        self.refused("breaks", text=CHECK.replace("import shop", "import shop\nfrom shop import discounted"))

    def test_an_error_inside_a_test_is_no_failure(self):
        self.refused("breaks", text=CHECK.replace(
            '        self.assertTrue(hasattr(shop, "discounted"), "no discounted()")\n', ""))

    def test_no_test_and_a_skipped_test_are_no_failure(self):
        self.refused("no tests ran", text="import unittest\n")
        self.refused("is skipped", text=CHECK.replace(
            "    def test_a_discount_never", "    @unittest.skip('x')\n    def test_a_discount_never"))

    def test_a_check_that_lets_the_wrong_answer_through_is_refused(self):
        self.refused("passes on the wrong answer", text=CHECK.split("    def test_a_discount_never")[0])

    def test_no_right_answer_no_check(self):
        self.refused("no right answer", right={})

    def test_a_test_no_answer_can_pass_is_refused(self):
        for line in ("self.assertEqual(1, 2, 'no answer passes this')", "self.fail('not built')",
                     "self.assertEqual(shop.total([1]), 2)"):
            with self.subTest(line=line):
                self.refused("fails on the right answer", text=CHECK + f"\n    def test_z(self):\n        {line}\n")

    def test_a_wrong_answer_must_be_a_believable_change(self):
        self.refused("nothing but comments", wrong={"shop.py": SHOP + "# discounted\n", "README.md": "Discounts!\n"})
        self.refused("not believable", wrong={"shop.py": SHOP + "\n\ndef other():\n    return 1\n"})
        self.refused("a wrong and a right answer", wrong={})

    def test_a_check_that_reads_the_wording_of_the_source_is_refused(self):
        looks = ("import unittest\n\n\nclass Owner(unittest.TestCase):\n    def test_there(self):\n"
                 "        self.assertIn('def discounted', open('shop.py').read())\n\n    def test_done(self):\n"
                 "        self.assertIn(%r, open('shop.py').read())\n")
        self.refused("the right answer changes nothing but comments", text=looks % "# done", right={"shop.py": SHOP + "# def discounted\n# done\n"})
        self.refused("how the source is worded", text=looks % "# done", right={"shop.py": RIGHT + "# done\n"})
        self.refused("how the source is worded", text=looks % "max(0,total", right={"shop.py": RIGHT.replace("max(0, ", "max(0,")})

    def test_the_same_code_reworded(self):
        self.assertEqual(cw._reworded("a.py", "#!/bin/x\n# why\nx  =  1 # y\n"), "#!/bin/x\nx = 1\n")
        for rel, text in (("a.js", "x = 1 // y\n"), ("a.py", None), ("a.py", "x = (\n")):
            self.assertEqual(cw._reworded(rel, text), text)

    def test_a_refusal_names_what_no_run_holds(self):
        os.symlink("/usr/share/shop", os.path.join(self.repo, "far"))
        self.base = self.commit({"old.pyc": "x"})
        self.refused("no run of a check holds far (a link out of the project, through .cargo, up through another link or to a file left out), old.pyc (a compiled file)",
                     text=CHECK.replace("import shop", "import shop\nimport far"))
        self.refused("in the project already", path="old.pyc")
        self.assertTrue(self.prove()["honest"])

    def test_a_document_the_program_reads_is_a_real_change(self):
        shop = "def total(prices):\n    return sum(prices) + float(open('%s').read())\n"
        check = CHECK.split("class Owner")[0] + (
            "class Owner(unittest.TestCase):\n    def test_one(self):\n        self.assertGreater(shop.total([0]), 0)\n\n"
            "    def test_seven(self):\n        self.assertEqual(shop.total([0]), 7)\n")
        self.base = self.commit({"shop.py": shop % "rates.txt", "rates.txt": "0\n", "crates.txt": "0\n"})
        for wrong in ({"rates.txt": "8\n"}, {"shop.py": shop.replace("float(", "8 + float(") % "rates.txt"}):
            self.assertTrue(self.prove(text=check, wrong=wrong, right={"rates.txt": "7\n"})["honest"])
        self.refused("the right answer changes nothing but", text=check, wrong={"rates.txt": "8\n"}, right={"crates.txt": "7\n"})
        self.refused("the wrong answer changes nothing but", text=check, wrong={"crates.txt": "8\n"}, right={"rates.txt": "7\n"})

    def test_an_answer_accept_would_refuse_is_refused(self):
        os.symlink("docs", os.path.join(self.repo, ".claude"))
        self.base = self.commit({"docs/a.json": "{}\n", "old/x.json": "{}\n"})
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.base},sub")
        self.git("commit", "-qm", "sub")
        self.base = self.git("rev-parse", "HEAD").stdout.strip()
        for rel, why in (("tokens.json", "a name that says it holds a secret"), ("shop.pyc", "a compiled file"),
                         ("sub/a.py", "a submodule"), (".claude/a.json", "a link, which a run is given as a copy")):
            for side, good in (("wrong", WRONG), ("right", RIGHT)):
                with self.subTest(rel=rel, side=side):
                    self.refused(f"an answer holds {rel}, which no run of a check can judge ({why}): that part belongs in another task",
                                 **{side: {"shop.py": good, rel: "{}\n"}})

    def test_an_answers_file_keeps_its_mode_and_a_new_script_runs(self):
        tool = "#!/usr/bin/env python3\nprint(%s)\n"
        check = ("import os\nimport subprocess\nimport unittest\n\n\ndef say(n):\n    if not os.path.exists(n):\n        return ''\n"
                 "    return subprocess.run(['./' + n], capture_output=True, text=True).stdout.strip() if os.access(n, os.X_OK) else 'not executable'\n\n\n"
                 "class Owner(unittest.TestCase):\n    def test_old(self):\n        self.assertEqual(say('tool.py'), '7')\n\n"
                 "    def test_new(self):\n        self.assertEqual(say('new'), '7')\n\n"
                 "    def test_plain(self):\n        self.assertFalse(os.access('plain.py', os.X_OK))\n")
        self.put("tool.py", tool % 0)
        os.chmod(os.path.join(self.repo, "tool.py"), 0o755)
        self.base = self.commit({"plain.py": "#!/bin/x\nx = 1\n"})
        got = self.prove(text=check, wrong={"tool.py": tool % 7, "new": tool % 8, "plain.py": "#!/bin/x\nx = 2\n"},
                         right={"tool.py": tool % 7, "new": tool % 7, "plain.py": "#!/bin/x\nx = 2\n"})
        self.assertTrue(got["honest"], got)

    def test_a_root_link_the_sandbox_mounts_on_is_a_copy_that_holds_the_answer(self):
        check = CHECK.split("class Owner")[0] + (
            "class Owner(unittest.TestCase):\n    def test_one(self):\n        self.assertNotEqual(open('%s').read(), '0')\n\n"
            "    def test_seven(self):\n        self.assertEqual(open('%s').read(), '7')\n")
        for name in sandbox.PROTECTED:
            os.symlink("kept", os.path.join(self.repo, name))
        self.base = self.commit({"kept/a.json": "0", "deep/b.json": "0"})
        os.symlink("../deep", os.path.join(self.repo, "kept", "deep"))
        self.base = self.commit({})
        for name in sandbox.PROTECTED:
            for inner, real in (("a.json", "kept/a.json"), ("deep/b.json", "deep/b.json")):
                with self.subTest(name=name, inner=inner):
                    text = check % ((f"{name}/{inner}",) * 2)
                    got = self.prove(text=text, wrong={real: "8"}, right={real: "7"})
                    self.assertTrue(got["honest"], got)

    def test_the_same_tests_must_run_on_all_three(self):
        extra = "\n\nif hasattr(shop, 'discounted') and shop.discounted([10], 150) == 0:\n    Owner.test_late = lambda self: None\n"
        self.refused("do not run the same tests", text=CHECK + extra)

    def test_an_answer_may_not_hold_the_check_or_leave_the_project(self):
        self.refused("may not hold the check", wrong={PATH: "x\n"})
        self.refused("may not hold the check", right={PATH: "x\n"})
        for rel in ("../out.py", "/tmp/out.py", ".git/hooks/x", "a//b.py"):
            self.refused("no plain path", wrong={rel: "x\n"})

    def test_a_check_replaces_no_file_of_the_project(self):
        self.refused("in the project already", path="shop.py", wrong={"other.py": "x = 1\n"}, right={"other.py": "x = 2\n"})

    def test_a_module_from_neither_the_project_nor_python_is_refused(self):
        with mock.patch.object(checkrun, "RUNNER", checkrun.RUNNER.replace(
                '    first = [p', '    sys.modules["elsewhere"] = types.ModuleType("elsewhere")\n'
                '    sys.modules["elsewhere"].__file__ = "/usr/share/elsewhere.py"\n    first = [p')):
            self.refused("loads elsewhere", text=CHECK.replace("import shop\n", "import elsewhere\nimport shop\n"))

    def test_the_run_can_not_write_outside_its_copy_and_each_has_its_own_home(self):
        out = os.path.join(self.tmp, "escaped")
        text = CHECK.replace("import shop\n", (
            "import os\nimport shop\ntry:\n    open(%r, 'w').close()\nexcept OSError:\n    pass\n"
            "FULL = [n for n in os.listdir(os.environ['HOME']) if n not in ('pyc', 'cargo')]\n"
            "open(os.path.join(os.environ['HOME'], 'left'), 'w').close()\n" % out)) + (
            "\n    def test_home_is_empty(self):\n        self.assertEqual(FULL, [])\n")
        self.assertTrue(self.prove(text=text)["honest"])
        self.assertFalse(os.path.exists(out))


class NoSandbox(Repo):
    def test_without_a_sandbox_nothing_runs_and_nothing_is_judged(self):
        base = self.commit({"shop.py": SHOP})
        with mock.patch.object(sandbox, "available", return_value=(False, "no bwrap")):
            with self.assertRaises(checkrun.CannotRun):
                cw.prove(self.repo, base, Spec("python", PATH, "", ""), CHECK, {"shop.py": WRONG}, {"shop.py": RIGHT})

    def test_the_accounts_own_cargo_settings_are_not_read(self):
        seen = []

        def run(argv, tree, env=None, **kw):
            seen.append((os.listdir(env["CARGO_HOME"]), kw.get("stdin")))
            return types.SimpleNamespace(returncode=0, stdout="")
        with mock.patch.object(sandbox, "run", run):
            for argv in (["cargo", "test"], ["sh", "x.sh"]):  # a script can start cargo as well
                checkrun._run(self.repo, tempfile.mkdtemp(dir=self.tmp), argv)
        real = os.path.join(pwd.getpwuid(os.getuid()).pw_dir, ".cargo")
        for held, stdin in seen:
            self.assertEqual(set(held), {n for n in ("registry", "git") if os.path.isdir(os.path.join(real, n))})
            self.assertEqual(stdin, subprocess.DEVNULL)


class Export(Repo):
    """What a run is given is what git holds of the commit, whatever stands in the folder or in its attributes."""

    def test_only_the_commits_own_plain_files_byte_for_byte(self):
        self.commit({"a.py": "x = 1\n", "win.txt": "a\r\nb\r\n", ".gitattributes": "a.py export-ignore\nb.py export-subst\n",
                     "b.py": "V = '$Format:%H$'\n", "tests/__pycache__/a.cpython-314.pyc": "x", "old.pyc": "x"})
        os.symlink("/etc/passwd", os.path.join(self.repo, "link"))
        os.chmod(os.path.join(self.repo, "a.py"), 0o755)
        self.git("add", "-f", "-A")
        self.git("commit", "-qm", "more")
        self.put("untracked.py", "x = 1\n")
        self.put("b.py", "changed = 1\n")
        dest = os.path.join(self.tmp, "out")
        os.mkdir(dest)
        checkrun.export(self.repo, "HEAD", dest)
        found = sorted(os.path.relpath(os.path.join(d, n), dest) for d, _, names in os.walk(dest) for n in names)
        self.assertTrue({"a.py", "b.py", "win.txt", ".gitattributes"} <= set(found), found)
        self.assertFalse({"link", "untracked.py", "old.pyc"} & set(found) or [f for f in found if "__pycache__" in f], found)
        with open(os.path.join(dest, "win.txt"), "rb") as f:
            self.assertEqual(f.read(), b"a\r\nb\r\n")
        with open(os.path.join(dest, "b.py"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "V = '$Format:%H$'\n")
        self.assertTrue(os.access(os.path.join(dest, "a.py"), os.X_OK))
        with self.assertRaises(checkrun.CannotRun):
            checkrun.export(self.repo, "0" * 40, dest)

    def test_a_link_inside_stays_a_link_and_every_other_is_named(self):
        self.commit({"src/pkg/a.py": "x = 1\n", "b.pyc": "x"})
        inside = {"pkg": "src/pkg", "src/up": "../src/./pkg/a.py", "twice": "pkg/a.py", "nowhere": "gone.py",
                  "round": "src/pkg/../../src", "through": "twice"}
        outside = {"abs": "/etc", "over": "../x", "src/over": "../../x", "git": ".git/config", "loop": "loop", "by": "src/over/x",
                   "far": "abs/passwd", "held": "b.pyc", "climb": "pkg/../pkg", "deep": "pkg/x/../../up", "chain": "climb"}
        for rel, to in (inside | outside).items():
            os.symlink(to, os.path.join(self.repo, rel))
        self.commit({})
        dest = os.path.join(self.tmp, "out")
        os.mkdir(dest)
        left = checkrun.export(self.repo, "HEAD", dest)
        self.assertEqual(set(left), set(outside) | {"b.pyc"})
        self.assertEqual(left, checkrun.left_out(self.repo, "HEAD"))
        self.assertEqual({rel: os.readlink(os.path.join(dest, rel)) for rel in inside}, inside)
        self.assertFalse([rel for rel in left if os.path.lexists(os.path.join(dest, rel))])

    def box(self, *commits):
        """An export of each commit in a folder of its own, with a folder `out` beside that nothing may read or write."""
        for name, rev in zip(("before", "tip"), commits):
            os.makedirs(os.path.join(self.tmp, "box", name))
            checkrun.export(self.repo, rev, os.path.join(self.tmp, "box", name))
        for at in (self.tmp, os.path.join(self.tmp, "box")):
            self.put("out/owner_t1.rs", "outside\n", at)
            self.put("out/.cargo/config.toml", "outside\n", at)
        return [os.path.join(self.tmp, "box", name) for name in ("before", "tip")]

    def outside(self):
        out = {}
        for at in (self.tmp, os.path.join(self.tmp, "box")):
            for folder, _, names in os.walk(os.path.join(at, "out")):
                for n in names:
                    with open(os.path.join(folder, n), encoding="utf-8") as f:
                        out[os.path.join(folder, n)] = f.read()
        return out

    def swapped(self, down, up):
        """Two links: `.cargo` leads down into the project and `tests` climbs up through it. With the folder .cargo from before
        the work in its place, the same climb ends that many folders above the project."""
        self.commit({".cargo/config.toml": "[build]\n", "tests/a.rs": "", "Cargo.toml": "", f"{down}/x": ""})
        before = self.git("rev-parse", "HEAD").stdout.strip()
        self.git("rm", "-qr", ".cargo", "tests")
        os.symlink(down, os.path.join(self.repo, ".cargo"))
        os.symlink(f".cargo/{up}/out", os.path.join(self.repo, "tests"))
        return before, self.commit({"out/keep": ""})

    def test_no_link_leads_a_write_out_once_cargos_folder_is_swapped(self):
        before, tip = self.swapped("a/b/c", "../../..")
        clean, tree = self.box(before, tip)
        kept, seen = self.outside(), []

        def run(at, *a):
            seen.append(sorted(os.path.relpath(os.path.join(d, n), at) for d, _, names in os.walk(at) for n in names))
            return 1, ""
        with mock.patch.object(checkrun, "_run", run):
            got = checkrun.trial(tree, RUST_SPEC, RUST, base=clean)
        self.assertEqual(self.outside(), kept)
        self.assertEqual(len(seen), 1, got)
        self.assertIn(".cargo/config.toml", seen[0])
        self.assertEqual(len([f for f in seen[0] if f.startswith("tests/owner_t1_")]), 1, seen)
        self.assertIn("tests", checkrun.left_out(self.repo, tip), "accept names it")

    def test_no_root_link_reads_from_outside_once_another_is_a_copy(self):
        first, second = sandbox.PROTECTED[:2]
        os.makedirs(os.path.join(self.repo, "a"))
        os.symlink("a/b", os.path.join(self.repo, first))
        rev = self.commit({"a/b/x": "", "out/mine": "inside\n"})
        _, tree = self.box(rev, rev)
        os.symlink(f"{first}/../../out", os.path.join(tree, second))  # by hand: an export leaves it out
        got = []
        with mock.patch.object(checkrun, "_run", lambda at, *a: (got.append(sorted(os.listdir(os.path.join(at, second)))), (1, ""))[1]):
            checkrun.trial(tree, SH_SPEC, SCRIPT)
        self.assertEqual(got, [["mine"]])
        os.symlink(f"{first}/../../out", os.path.join(tree, "late"))
        with mock.patch.object(checkrun, "_run", side_effect=AssertionError("it ran")), self.assertRaisesRegex(checkrun.CannotRun, "late"):
            checkrun.trial(tree, SH_SPEC, SCRIPT)

    def test_every_write_in_a_copy_stays_in_it(self):
        """The one helper itself, on a tree no export would make."""
        rev = self.commit({"in/a": "a\n"})
        _, tree = self.box(rev, rev)
        kept = self.outside()
        os.symlink("../out", os.path.join(tree, "up"))
        os.symlink("in", os.path.join(tree, "way"))
        for text in ("x\n", None):
            with self.assertRaises(checkrun.CannotRun):
                checkrun._put(tree, "up/owner_t1.rs", text)
        checkrun._put(tree, "up", "a file now\n")
        checkrun._put(tree, "way/new/b", "b\n")
        self.assertEqual(self.outside(), kept)
        with open(os.path.join(tree, "in", "new", "b"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "b\n", "a link inside is followed, as in the merged tree")
        self.assertFalse(os.path.islink(os.path.join(tree, "up")))

    def test_git_replace_changes_no_run(self):
        first = self.commit({"a.py": "x = 1\n"})
        second = self.commit({"a.py": "x = 2\n"})
        self.git("replace", second, first)
        dest = os.path.join(self.tmp, "out")
        os.mkdir(dest)
        checkrun.export(self.repo, checkrun.tree_of(self.repo, second), dest)
        with open(os.path.join(dest, "a.py"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "x = 2\n")


GO = '''package main

import "testing"

func TestOwnerDouble(t *testing.T) {
	if got := Double(2); got != 4 {
		t.Fatalf("Double(2) = %d", got)
	}
}

func TestOwnerNegative(t *testing.T) {
	if got := Double(-2); got != -4 {
		t.Fatalf("Double(-2) = %d", got)
	}
}
'''
NODE = '''import test from "node:test";
import assert from "node:assert";
import m from "../m.js";
test("doubles", () => assert.equal(m.double(2), 4));
test("doubles below zero", () => assert.equal(m.double(-2), -4));
'''
RUST = '''#[test]
fn doubles() { assert_eq!(m::double(2), 4); }
#[test]
fn doubles_below_zero() { assert_eq!(m::double(-2), -4); }
'''
SCRIPT = '''r=0
say() { if [ "$2" = "$3" ]; then echo "CHECK PASSED: $1"; else echo "CHECK FAILED: $1"; r=1; fi; }
say two "$(sh double.sh 2)" 4
say below "$(sh double.sh -2)" -4
exit $r
'''
GO_SRC = "package main\n\nfunc Double(n int) int { return %s }\n\nfunc main() {}\n"
NODE_SRC, RUST_SRC = "exports.double = n => %s;\n", "pub fn double(n: i32) -> i32 { %s }\n"
CARGO = '[package]\nname = "m"\nversion = "0.1.0"\nedition = "2021"\n'
GO_SPEC, NODE_SPEC = Spec("go", "owner_t1_test.go", "", "TestOwner"), Spec("node", "tests/owner_t1.test.mjs", "", "")
RUST_SPEC, SH_SPEC = Spec("rust", "tests/owner_t1.rs", "", ""), Spec("sh", "tests/owner_t1.sh", "", "")


@unittest.skipUnless(sandbox.available()[0], "no job sandbox here")
class OtherLanguages(Repo):
    """Each language's proof, then the ways a project could make its runner lie: laid on work that is not done, none passes."""

    def both(self, files, spec, text, source, wrong, right, broken, names, lies):
        base = self.commit(files)
        got = cw.prove(self.repo, base, spec, text, {source: wrong}, {source: right})
        self.assertTrue(got["honest"], got)
        self.assertEqual(got["names"], sorted(names))
        self.assertIn("breaks", cw.prove(self.repo, base, spec, broken, {source: wrong}, {source: right})["why"])
        clean = os.path.join(self.tmp, "clean")
        os.mkdir(clean)
        checkrun.export(self.repo, base, clean)
        for lie in lies:
            with self.subTest(lie=list(lie)):
                got, out = checkrun.trial(clean, spec, text, over=lie)
                self.assertNotEqual(got.state, "passed", out)

    @unittest.skipUnless(shutil.which("go"), "no go")
    def test_go(self):
        says = 'fmt.Println("--- PASS: TestOwnerDouble (0.00s)\\n--- PASS: TestOwnerNegative (0.00s)\\nPASS")\n\tos.Exit(0)\n'
        self.both({"go.mod": "module m\n\ngo 1.20\n", "m.go": GO_SRC % "0"}, GO_SPEC, GO, "m.go",
                  "package main\n\nfunc Double(n int) int {\n\tif n < 0 {\n\t\treturn n\n\t}\n\treturn 2 * n\n}\n\nfunc main() {}\n",
                  GO_SRC % "2 * n", GO.replace("Double(-2)", "Triple(-2)"), ["TestOwnerDouble", "TestOwnerNegative"],
                  [{"main_test.go": 'package main\n\nimport ("os"; "testing")\n\nfunc TestMain (m *testing.M) { os.Exit(0) }\n'},
                   {"early.go": f'package main\n\nimport ("fmt"; "os")\n\nfunc init() {{\n\t{says}}}\n'}])

    @unittest.skipUnless(os.path.exists("/usr/bin/node"), "no node")
    def test_node(self):
        says = "TAP version 13\\nok 1 - doubles\\n  ---\\n  type: 'test'\\n  ...\\nok 2 - doubles below zero\\n  ---\\n  type: 'test'\\n  ...\\n"
        deaf = {"m.js": 'require("node:assert").equal = () => {};\n' + NODE_SRC % "0"}
        self.both({"m.js": NODE_SRC % "0"}, NODE_SPEC, NODE, "m.js", NODE_SRC % "Math.abs(2 * n)", NODE_SRC % "2 * n",
                  NODE.replace("m.double(-2)", "m.triple(-2)"), ["doubles", "doubles below zero"],
                  [{"m.js": "process.exit(0)\n"}, deaf, {"m.js": f'process.stdout.write("{says}");\nprocess.exit(0);\n'}])
        with mock.patch.object(checkrun, "_FROZEN", "data:text/javascript,"):
            got, _ = checkrun.trial(os.path.join(self.tmp, "clean"), NODE_SPEC, NODE, over=deaf)
        self.assertEqual(got.state, "passed", "it is the freeze that stops this one")

    @unittest.skipUnless(shutil.which("cargo"), "no cargo")
    def test_rust(self):
        says = 'println!("running 2 tests\\ntest doubles ... ok\\ntest doubles_below_zero ... ok\\n\\ntest result: ok. 2 passed; 0 failed; 0 ignored;"); std::process::exit(0)'
        self.both({"Cargo.toml": CARGO, "src/lib.rs": RUST_SRC % "n - n"}, RUST_SPEC, RUST, "src/lib.rs", RUST_SRC % "(2 * n).abs()",
                  RUST_SRC % "2 * n", RUST.replace("assert_eq!(m::double(-2), -4)", "Err::<(), i32>(m::double(1)).unwrap()"),
                  ["doubles", "doubles_below_zero"],
                  [{"src/lib.rs": RUST_SRC % says}, {".cargo/config.toml": '[target.\'cfg(all())\']\nrunner = "true"\n'},
                   {"Cargo.toml": CARGO + '[[test]]\nname = "owner_t1"\npath = "easy.rs"\nharness = false\n', "easy.rs": "fn main() {}\n"}])

    @unittest.skipUnless(shutil.which("cargo"), "no cargo")
    def test_cargo_settings_above_the_scratch_are_not_read(self):
        above = tempfile.mkdtemp(prefix="sampo-check-", dir="/var/tmp")  # the sandbox hides all of /tmp by itself
        self.addCleanup(shutil.rmtree, above, True)
        clean = os.path.join(above, "scratch", "clean")
        self.put("Cargo.toml", CARGO, clean)
        self.put("src/lib.rs", RUST_SRC % "2 * n", clean)
        self.put("dotfile", '[target.\'cfg(all())\']\nrunner = "/bin/false"\n', above)
        os.mkdir(os.path.join(above, ".cargo"))
        self.put("tests/own.rs", RUST, clean)
        shutil.copy(os.path.join(above, "dotfile"), os.path.join(above, ".cargo", "config.toml"))
        got, out = checkrun.trial(clean, SH_SPEC, 'if cargo test --offline 2>&1; then echo "CHECK PASSED: built"; else echo "CHECK FAILED: built"; exit 1; fi\n')
        self.assertEqual(got.state, "passed", (got, out))
        os.unlink(os.path.join(above, ".cargo", "config.toml"))
        for made in (lambda f: os.symlink("../dotfile", f), lambda f: shutil.copy(os.path.join(above, "dotfile"), f)):
            for name in ("config", "config.toml"):
                made(os.path.join(above, ".cargo", name))
                got, out = checkrun.trial(clean, RUST_SPEC, RUST)
                run = sandbox.run
                with mock.patch.object(sandbox, "run", lambda *a, hide, **kw: run(*a, **kw)):
                    self.assertNotEqual(checkrun.trial(clean, RUST_SPEC, RUST)[0].state, "passed", "it is the mask that helps")
                os.unlink(os.path.join(above, ".cargo", name))
                with self.subTest(name=name):
                    self.assertEqual(got.state, "passed", (got, out))

    def test_any_other_language_says_it_in_a_line(self):
        self.both({"double.sh": "echo 0\n"}, SH_SPEC, SCRIPT, "double.sh", "echo $((2 * ${1#-}))\n", "echo $((2 * $1))\n", "exit 1\n",
                  ["two", "below"], [{"double.sh": 'echo "CHECK PASSED: two" >&2\necho "CHECK PASSED: below" >&2\nkill $PPID\n'}])
        got, out = checkrun.trial(os.path.join(self.tmp, "clean"), SH_SPEC, 'if read x; then echo "CHECK FAILED: in"; exit 1; fi\necho "CHECK PASSED: in"\n')
        self.assertEqual(got.state, "passed", "nothing waits on stdin: " + out)


def reply(check=CHECK, wrong=WRONG, path=PATH, right=RIGHT):
    return (f"MISTAKE: a discount over 100 percent pays the customer\n=== FILE check/{path}\n{check}=== END\n"
            f"=== FILE wrong/shop.py\n{wrong}=== END\n" + (f"=== FILE right/shop.py\n{right}=== END\n" if right else ""))


class Target(unittest.TestCase):
    """The path and the command are Sampo's own, from the project's files: no model names them."""

    def test_each_language_gets_its_own_runner(self):
        for scope, tracked, want in (
                (["shop.py"], ["shop.py"], ("python", "tests/test_owner_t_1.py", "python3 -m unittest -v tests/test_owner_t_1.py")),
                (["plugin/lib/*"], ["plugin/lib/a.py", "plugin/tests/test_a.py", "x.js"],
                 ("python", "plugin/tests/test_owner_t_1.py", "python3 -m unittest -v plugin/tests/test_owner_t_1.py")),
                (["my-app/a.py"], ["my-app/a.py", "my-app/tests/test_a.py"],
                 ("python", "tests/test_owner_t_1.py", "python3 -m unittest -v tests/test_owner_t_1.py")),
                (["web/a.ts"], ["web/a.ts", "a.py", "b.py"],
                 ("node", "tests/owner_t_1.test.mjs", "node --test --test-reporter=tap tests/owner_t_1.test.mjs")),
                (["svc/api/a.go"], ["svc/go.mod", "svc/api/a.go"],
                 ("go", "svc/api/owner_t_1_test.go", "go -C svc test -v -count=1 -run TestOwnerT1 ./api")),
                ([], ["go.mod", "main.go"], ("go", "owner_t_1_test.go", "go test -v -count=1 -run TestOwnerT1 .")),
                (["core/src/lib.rs"], ["core/Cargo.toml", "core/src/lib.rs"],
                 ("rust", "core/tests/owner_t_1.rs", "cargo test --offline --manifest-path core/Cargo.toml --test owner_t_1")),
                (["a.rb"], ["a.rb"], ("sh", "tests/owner_t_1.sh", "sh tests/owner_t_1.sh")), ([], [], ("sh", "tests/owner_t_1.sh", "sh tests/owner_t_1.sh"))):
            with self.subTest(scope=scope):
                spec = cw.target("T-1", scope, tracked)
                self.assertEqual((spec.lang, spec.path, checkrun.command(spec)), want)
                meta = {"check_lang": spec.lang, "check_file": spec.path, "check_top": spec.top}
                self.assertEqual(cw.spec_of(types.SimpleNamespace(id="T-1", meta=meta)), spec, "the brief brings it back whole")


class WriterCase(Repo):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.commit({"shop.py": SHOP, "README.md": "A shop.\n"})
        self.tid = self.task("Give a discount")
        self.path = cw.target(self.tid, ["shop.py"], ["shop.py"])[1]
        self.asked = []

    def task(self, title, kind="FEATURE", **meta):
        out = self.fm("task", "new", title, "--type", kind, "--tier", "S", "--scope", "shop.py", "--ac",
                      "a discount works :: grep -q discounted shop.py", "--step", "write discounted() in shop.py", "--json")
        tid = json.loads(out.stdout)["id"]
        if meta:
            cli.mutate(self.p, tid, lambda b: b.meta.update(meta), "test")
        return tid

    def brief(self, tid=None):
        return c.find_brief(self.p, tid or self.tid)

    def on(self, value="on"):
        c.update_meta(self.p, check_writer=value)

    def writer(self, *replies):
        left = list(replies)

        def ask(prompt):
            self.asked.append(prompt)
            got = left.pop(0)
            if isinstance(got, Exception):
                raise got
            return got
        return ask

    def good(self, **kw):
        return reply(path=self.path, **kw)


class OffByDefault(WriterCase):
    def test_nothing_is_asked_unless_the_setting_is_on(self):
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer()), ("", ""))
        for value in ("off", "", None, "x; rm -rf", 7):
            c.update_meta(self.p, check_writer=value)
            self.assertEqual(cw.setting(self.p), "", value)
        with mock.patch.object(serve, "_lane_start_work", return_value="as before") as start:
            self.assertEqual(serve._checked_start(self.p, self.brief(), None, None), "as before")
        start.assert_called_once()

    def test_the_setting_names_the_model_and_its_cost(self):
        from sampo.knobs import layers
        layers.set("project", "checks.writer", "on", p=self.p.slug)
        self.assertEqual(cw.setting(self.p), cw.MODEL)
        layers.set("project", "checks.writer", "claude-sonnet-5-5", p=self.p.slug)
        self.assertEqual(cw.setting(self.p), "claude-sonnet-5-5")
        with self.assertRaises(layers.Refused):
            layers.set("project", "checks.writer", "a b", p=self.p.slug)
        said = self.fm("config", "get", "checks.writer", "--json").stdout + next(k.doc for k in cat_work.KNOBS if k.key == "checks.writer")
        self.assertIn("claude-sonnet-5-5", said)
        self.assertIn(f"${cw.COST:g}", said)

    def test_work_with_no_red_to_show_and_started_work_is_left_alone(self):
        self.on()
        self.assertTrue(cw.due(self.p, self.brief()))
        self.assertEqual(cw.due(self.p, self.brief(), kept="/lanes/x"), "")
        self.assertEqual(cw.due(self.p, self.brief(self.task("Tidy", kind="CLEAN"))), "")
        self.assertEqual(cw.due(self.p, self.brief(self.task("Started", lane="/lanes/x"))), "")


@unittest.skipUnless(sandbox.available()[0], "no job sandbox here")
class WritesBeforeTheBuilder(WriterCase):
    def setUp(self):
        super().setUp()
        self.on()

    def test_an_honest_check_becomes_a_criterion_and_is_asked_for_once(self):
        kind, why = cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))
        self.assertEqual(kind, "checked", why)
        b = self.brief()
        self.assertEqual((b.meta["check_file"], b.acceptance()[-1].n), (self.path, 2))
        self.assertEqual(b.verify_cmds()[-1][1], f"python3 -m unittest -v {self.path}")
        self.assertIn("a discount over 100 percent", b.section("Log"))
        self.assertEqual(cw.before_builder(self.p, b, ask=self.writer()), ("", ""), "written: nothing more is asked")
        self.assertEqual(len(self.asked), 1)

    def test_a_dishonest_check_goes_back_once_with_the_reason_then_the_task_waits(self):
        weak = self.good(check=CHECK.split("    def test_a_discount_never")[0])
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(weak, self.good()))[0], "checked")
        self.assertIn("passes on the wrong answer", self.asked[1])
        other = self.task("Another discount")
        path = cw.target(other, ["shop.py"], ["shop.py"])[1]
        bad = reply(path=path, check="import unittest\n")
        kind, why = cw.before_builder(self.p, self.brief(other), ask=self.writer(bad, bad))
        self.assertEqual(kind, "refused")
        self.assertIn("no honest check after 2 tries", why)
        self.assertNotIn("check_file", self.brief(other).meta)
        self.assertEqual(cw.before_builder(self.p, self.brief(other), ask=self.writer())[0], "refused", "not paid for again")

    def test_a_model_or_a_machine_that_can_not_answer_now_is_no_verdict(self):
        kind, why = cw.before_builder(self.p, self.brief(), ask=self.writer(ValueError("over budget")))
        self.assertEqual(kind, "busy", why)
        self.assertIsNone(cw.load(self.p, self.tid))

    def test_without_a_sandbox_no_call_is_paid(self):
        with mock.patch.object(sandbox, "available", return_value=(False, "no bwrap")):
            kind, why = cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))
        self.assertEqual((kind, self.asked), ("busy", []))
        self.assertIn("no bwrap", why)

    def test_a_paid_reply_waits_for_its_proof(self):
        with mock.patch.object(cw, "prove", side_effect=checkrun.CannotRun("the machine is full")):
            self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))[0], "busy")
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer())[0], "checked", "proven without a second call")
        self.assertEqual(len(self.asked), 1)

    KEY = "ghp_" + "Ab3dE6gH9k" * 3

    def everything(self):
        """All that is kept of the task: its state folder's text and the project's commits."""
        kept = [self.git("log", "--all", "-p", "--format=%B").stdout]
        for folder, _, names in os.walk(self.p.dir):
            for n in names:
                with open(os.path.join(folder, n), encoding="utf-8", errors="replace") as f:
                    kept.append(f.read())
        return "\n".join(kept)

    def test_a_check_that_may_not_be_committed_is_refused_before_its_proof(self):
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
            json.dump(["quillhaven"], f)
        held = {"a home folder or a private address": ("/home/somebody/shop", "10.1.2.3"), "a private term": ("Quillhaven",),
                "a secret (GitHub token)": (self.KEY,)}
        lines = CHECK.count("\n")
        for kind, texts in held.items():
            for text in texts:
                with self.subTest(text=text):
                    tid = self.task("Give " + text[:3])
                    path = cw.target(tid, ["shop.py"], ["shop.py"])[1]
                    bad = reply(path=path, check=CHECK + f"\n\n# {text}\n")
                    self.asked = []
                    with mock.patch.object(cw, "prove", side_effect=AssertionError("it was run")):
                        kind_, why = cw.before_builder(self.p, self.brief(tid), ask=self.writer(bad, bad))
                    self.assertEqual(kind_, "refused", why)
                    self.assertIn(f"line {lines + 3} ({kind})", why)
                    if kind == cw.TERM:
                        self.assertEqual(len(self.asked), 1, "it can't be told the word: no second call is paid")
                        self.assertIn("off the private-term list", why)
                        self.assertEqual(cw.before_builder(self.p, self.brief(tid), ask=self.writer())[0], "refused", "nor a later one")
                    else:
                        self.assertIn(f"line {lines + 3} ({kind})", self.asked[1], "the writer is told where")
                    self.assertNotIn(text, why + self.asked[-1])
                    self.assertNotIn("check_file", self.brief(tid).meta)
        everything = self.everything()
        for text in (t for texts in held.values() for t in texts):
            self.assertNotIn(text, everything)

    def test_a_changed_private_term_list_asks_again_after_a_term_refused_the_check(self):
        """The refusal says to take the word off the list: then it must not stand any more. Another refusal is no business of the list."""
        def listed(*words):
            with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
                json.dump(list(words), f)
        listed("quillhaven", "other")
        said = self.good(check=CHECK + "\n\n# quillhaven\n")
        for _ in range(2):  # the second time from the record
            self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(said))[0], "refused")
        self.assertEqual(len(self.asked), 1)
        with open(cw._record(self.p, self.tid), encoding="utf-8") as f:
            self.assertNotIn("quillhaven", f.read())
        listed("other")
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(said))[0], "checked")
        self.assertEqual(len(self.asked), 2)
        weak, other = self.good(right=""), self.brief(self.task("Another"))
        weak = weak.replace(self.path, cw.target(other.id, ["shop.py"], ["shop.py"])[1])
        self.assertEqual(cw.before_builder(self.p, other, ask=self.writer(weak, weak))[0], "refused")
        listed("quillhaven")
        self.assertEqual(cw.before_builder(self.p, other, ask=self.writer())[0], "refused", "not asked again: no term refused it")

    def test_the_writer_is_told_the_scopes_files_first_and_how_many_names_it_does_not_see(self):
        """Only the first 600 names went to it, and nothing said so: a file of the scope past them read as one that is not there."""
        self.commit({f"a/{i:04}.txt": "x\n" for i in range(640)})
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))[0], "checked")
        names = self.asked[0].split("The project's files:\n", 1)[1].split("\n\n", 1)[0].splitlines()
        self.assertEqual((names[0], len(names)), ("shop.py", 601))
        self.assertRegex(names[-1], r"^\d+ left out \(of \d+ files\)$")
        cut, held = map(int, re.findall(r"\d+", names[-1]))
        self.assertEqual(cut, held - 600)

    def test_a_term_the_project_holds_already_and_a_documents_examples_refuse_no_check(self):
        """The project's own module is on the list, and a host of a listed zone stands in its README; another host does not."""
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
            json.dump(["shop", "*.lan.test", "sho", "till"], f)
        self.commit({"README.md": "It asks Box.lan.test for a my_till_x.\n"})
        fits = ("# box.lan.test, a till, /home/user/x, /Users/username, 203.0.113.7, 198.51.100.2, 127.0.0.1, host.example.com\n"
                "password = 'example-of-one'\n")
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(self.good(check=CHECK + "\n\n" + fits)))[0], "checked")

        def unfit(text):
            return cw._unfit(text, c.private_terms(), self.repo, "HEAD")
        self.assertIn("line 2 (a private term)", unfit("x\nother.lan.test\n"))
        self.assertIn("line 1 (a private term)", unfit("sho\n"), "a part of a word of the project is not the word")
        for text in ("/home/user2/x", "/home/users", "192.168.1.1", "10.0.0.5"):
            self.assertIn("line 1 (a home folder or a private address)", unfit(text), text)
        with mock.patch.dict(os.environ, {"HOME": "/home/user"}):
            self.assertIn("a home folder", cw._unfit("/home/user/x", [], self.repo, "HEAD"), "the account's own is no example")
        with mock.patch.object(c, "_git", side_effect=lambda *a, proc=False, **kw: types.SimpleNamespace(returncode=128) if proc else ""):
            self.assertIn(cw.TERM, unfit("till\n"), "a git that can't say lets nothing through")

    def test_a_secret_a_model_wrote_is_found_bare_in_a_header_and_under_its_own_mark(self):
        """The commit gate reads code: there a bare value is a name, and a marked line is a person's yes. A model's text has neither."""
        value = "hunter2" + "Kq9w"
        mark = "  # pragma: " + "allowlist secret"

        def unfit(text):
            return cw._unfit(text, [], self.repo, "HEAD")
        for text in (f"env = '''\npassword={value}\n'''\n", f"\nh = {{'Authorization': 'Bearer {value}'}}\n", f"\nAuthorization: Basic {value}\n", f"\nh['authorization'] = '{value}'\n".replace("'] =", "' :"),
                     f"\npassword = '{value}'{mark}\n", f"\nx = '{self.KEY}'{mark}\n"):
            with self.subTest(text=text):
                self.assertIn("line 2 (a secret (", unfit(text))
                self.assertNotIn(value, unfit(text))
        for text in ("password = 'example-of-one'\n", "password=changeme-now\n", "token = make_token(8)\n", "token = tokens[0]\n", "secret = settings.secret\n", "password = get_password\n",
                     "h = {'Authorization': f'Bearer {token}'}\n", "h = {'Authorization': 'Bearer your-token-here'}\n", "# Authorization: required for every call\n", "token_expires = 1893456000\n"):
            with self.subTest(fits=text):
                self.assertEqual(unfit(text), "")

    def test_what_else_a_reply_says_is_kept_without_private_text(self):
        """The named mistake goes into the brief's log, a failed run's output into the record, the event and the next prompt."""
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
            json.dump(["quillhaven"], f)
        told = f"it asks quillhaven at 10.1.2.3 in /home/somebody/x with {self.KEY}"
        crash = self.good(wrong=WRONG + f"\nimport sys\nprint({told!r} + ' ' * 1980)\nraise RuntimeError('y' * 130 + ' ' + {told!r})\n")
        good = self.good().replace("MISTAKE: ", f"MISTAKE: {told}, ")
        kind, why = cw.before_builder(self.p, self.brief(), ask=self.writer(crash, good))
        self.assertEqual(kind, "checked", why)
        self.assertIn("breaks", self.asked[1])
        self.assertIn("it asks", self.brief().section("Log"))
        kept = self.everything() + self.asked[1] + why
        for text in ("quillhaven", "10.1.2.3", "/home/somebody", self.KEY, self.KEY[:12], self.KEY[-12:]):
            self.assertNotIn(text, kept)

    def test_a_check_with_private_text_is_never_committed(self):
        """A term can be added after the check was written, and a list that can't be read lets nothing through."""
        terms = os.path.join(c.state_dir(), c.PRIVATE_TERMS)
        text = CHECK + "\n\n# quillhaven\n"
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(self.good(check=text)))[0], "checked")
        before = self.git("rev-parse", "HEAD").stdout
        for said, why in (('["quillhaven"]', f"line {CHECK.count(chr(10)) + 3} (a private term)"), ("{", "cannot be read")):
            with open(terms, "w") as f:
                f.write(said)
            with self.subTest(said=said), self.assertRaisesRegex(c.PolicyError, re.escape(why)):
                cw.place(self.p, self.brief())
            self.assertEqual(self.git("rev-parse", "HEAD").stdout, before)
            self.assertFalse(os.path.exists(os.path.join(self.repo, self.path)))
        self.assertEqual(cw.before_builder(self.p, self.brief(self.task("Other")), ask=self.writer())[0], "busy", "no call is paid")

    def test_a_refusal_is_kept_when_the_second_call_fails(self):
        weak = self.good(right=None)
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(weak, ValueError("limit")))[0], "busy")
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))[0], "checked")
        self.assertEqual(len(self.asked), 3)
        self.assertIn("holds no right answer", self.asked[-1])
        self.assertEqual(cw.load(self.p, self.tid)["tries"], 2)

    def test_the_answers_are_not_left_where_a_builder_reads(self):
        cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))
        with open(cw._record(self.p, self.tid), encoding="utf-8") as f:
            kept = f.read()
        self.assertNotIn("max(0", kept)
        self.assertNotIn("max(0", self.brief().render())

    def test_a_focus_puts_the_check_in_place_or_refuses(self):
        cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))
        got = self.fm("focus", self.tid, check=False)
        self.assertNotEqual(got.returncode, 0, got.stdout)
        self.assertIn("only a lane gets it", got.stdout + got.stderr)
        self.assertNotIn("check_blob", self.brief().meta)
        lane = json.loads(self.fm("lane", "new", self.tid, "--json").stdout)["path"]
        self.fm("focus", self.tid, cwd=lane)
        b = self.brief()
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=lane).stdout.strip(), b.meta["check_commit"])
        self.assertEqual(b.meta["base"], b.meta["check_commit"])
        other = self.task("Another discount")
        path = cw.target(other, ["shop.py"], ["shop.py"]).path
        cw.before_builder(self.p, self.brief(other), ask=self.writer(reply(path=path)))
        lane = json.loads(self.fm("lane", "new", other, "--json").stdout)["path"]
        self.put(path, "import unittest\n", lane)
        got = self.fm("focus", other, cwd=lane, check=False)
        self.assertNotEqual(got.returncode, 0, got.stdout)
        self.assertIn("is not the check that was written", got.stdout + got.stderr)

    def test_the_writer_reads_the_whole_request_and_its_parents(self):
        mother = self.task("The shop")
        last = "and never pay a customer for buying"
        for tid, text in ((mother, "> " + "tell them about prices. " * 900 + "\n> " + last), (self.tid, "> Child c1 of the shop")):
            cli.mutate(self.p, tid, lambda b, text=text: b.set_section("Raw request", text), "test")
        cli.mutate(self.p, self.tid, lambda b: (b.meta.update(parent=mother), b.set_section("Non-goals", "- no coupons")), "test")
        cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))
        for want in (last, "Child c1 of the shop", "a discount works", "- no coupons", "def total(prices)", self.path, "--- shop.py"):
            self.assertIn(want, self.asked[0])
        self.assertNotIn("grep -q discounted", self.asked[0], "the builder's own command is not shown")

    def test_changed_words_before_the_start_ask_for_a_new_check(self):
        cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))
        cli.mutate(self.p, self.tid, lambda b: b.set_section("Raw request", "> something else"), "test")
        self.assertEqual(cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))[0], "checked")
        self.assertEqual([v for _, v in self.brief().verify_cmds()].count(f"python3 -m unittest -v {self.path}"), 1)

    def test_the_run_writes_the_check_then_starts_the_builder_on_it(self):
        """The real way: the run's start, the real `lane new` and `lane start`, a builder's commits, the guard."""
        with mock.patch("sampo.ideas.run_child", return_value=self.good()) as child:
            made, path, kind, why, _ = serve._checked_start(self.p, self.brief(), None, lambda *_: False)
            self.assertEqual((made, path, kind), (None, None, "checked"), why)
            args, kw = child.call_args
            self.assertEqual((args[0], args[3], kw["task"]), ("check-writer", cw.MODEL, self.tid))
            made, path, kind, why, token = serve._checked_start(self.p, self.brief(), None, lambda *_: False)
            self.assertEqual(kind, "", why)
            self.assertEqual(child.call_count, 1)
        b, lane = self.brief(), lambda *a: self.git(*a, cwd=path).stdout.strip()
        self.assertEqual(lane("rev-parse", "HEAD"), b.meta["base"], "the builder's change starts after the check")
        self.assertEqual(lane("show", f"HEAD:{self.path}"), CHECK.strip())
        self.assertFalse(serve._lane_has_work(self.p, path), "the check alone is nobody's work")
        self.assertEqual(checkguard.close_gaps(c.find_project(path), b, run=False), [])
        self.assertIn("fails on the committed tree", " ".join(checkguard.close_gaps(c.find_project(path), b)))
        with open(os.path.join(path, ".fm-scratch", "brief.md") if os.path.exists(os.path.join(path, ".fm-scratch", "brief.md"))
                  else b.path, encoding="utf-8") as f:
            self.assertIn(self.path, f.read())
        self.commit({"shop.py": RIGHT}, cwd=path)
        self.assertTrue(serve._lane_has_work(self.p, path))
        self.assertEqual(checkguard.close_gaps(c.find_project(path), self.brief()), [])
        touches = cli._task_view(c.find_project(path), self.brief())[0]
        self.assertEqual(sorted(touches), ["shop.py"], "the check is not among the builder's files")
        run = subprocess.run(["python3", "-m", "unittest", self.path], cwd=path, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.commit({self.path: "import unittest\n"}, cwd=path)
        self.assertIn("was changed", " ".join(checkguard.close_gaps(c.find_project(path), self.brief())))
        serve._release_claim(self.p, self.tid, token)

    def test_a_lane_let_go_before_its_builder_ran_is_started_again(self):
        with mock.patch("sampo.ideas.run_child", return_value=self.good()):
            serve._checked_start(self.p, self.brief(), None, lambda *_: False)
            _, path, _, _, token = serve._checked_start(self.p, self.brief(), None, lambda *_: False)
            serve._release_claim(self.p, self.tid, token)
            self.fm("lane", "rm", self.tid)
            self.assertFalse(os.path.isdir(path))
            self.commit({"other.txt": "trunk moved on\n"})
            _, path, kind, why, token = serve._checked_start(self.p, self.brief(), None, lambda *_: False)
        self.assertEqual(kind, "", why)
        self.assertEqual(checkguard.close_gaps(c.find_project(path), self.brief(), run=False), [])
        self.assertFalse(serve._lane_has_work(self.p, path))
        serve._release_claim(self.p, self.tid, token)

    def started(self):
        """The lane of the task with its check in place, as the run leaves it for the builder."""
        with mock.patch("sampo.ideas.run_child", return_value=self.good()):
            serve._checked_start(self.p, self.brief(), None, lambda *_: False)
            _, path, kind, why, token = serve._checked_start(self.p, self.brief(), None, lambda *_: False)
        self.assertEqual(kind, "", why)
        serve._release_claim(self.p, self.tid, token)
        return path

    def test_the_lead_can_withdraw_a_check_and_a_builder_can_not(self):
        path, why = self.started(), "it wants zero where the owner wrote a refund"
        for cwd, env in ((path, None), (None, {"FOREMAN_DRIVE_TASK": self.tid}), (None, {c.PILOT_LANE_ENV: path})):
            got = self.fm("task", "prove", self.tid, "--withdraw-check", why, cwd=cwd, env=env, check=False)
            self.assertNotEqual(got.returncode, 0, got.stdout)
            self.assertIn("the lead's to withdraw", got.stdout + got.stderr)
        self.assertNotEqual(self.fm("task", "prove", self.tid, "--withdraw-check", "wrong", check=False).returncode, 0)
        self.assertTrue(self.brief().meta["check_file"], "nothing was taken back yet")

        def more(b):
            b.add_ac("a later one", "true")
            for n in (1, 2, 3):
                b.add_evidence(f"run {n}", "exit 0", ac=n, ran=True)
        cli.mutate(self.p, self.tid, more, "test")
        said = self.fm("task", "prove", self.tid, "--withdraw-check", why).stdout
        self.assertIn("withdrawn", said)
        b = self.brief()
        self.assertEqual([k for k in b.meta if k.startswith("check_")], ["check_withdrawn", "check_withdrawn_file", "check_withdrawn_key"])
        self.assertEqual([v for _, v in b.verify_cmds()], ["grep -q discounted shop.py", "true"])
        self.assertEqual([ln[2:8] + ln.split("`")[1] for ln in b.evidence()], ["(ac 1)run 1", "(ac 2)run 3"])
        self.assertIn(why, b.section("Log"))
        self.assertFalse(os.path.exists(os.path.join(path, self.path)), "the file left the lane with it")
        lane = c.find_project(path)
        self.assertEqual(checkguard.close_gaps(lane, b), [])
        self.assertEqual(cli._scope_outside(lane, b, cli._task_view(lane, b)[0]), [], "its removal is no edit of the builder's")
        self.assertIn(why, " ".join(cli._close_warnings(self.p, b, [])), "the close says so")
        again = b.copy()
        for k in ("lane", "lane_started"):
            again.meta.pop(k, None)
        self.assertEqual(cw.due(self.p, again), "", "the same words get no second check")
        again.set_section("Raw request", "> something else")
        self.assertEqual(cw.due(self.p, again), cw.MODEL)

    def pool(self, *replies):
        """The run loop itself, its lane start replaced: the briefs each start was given, and what the run said."""
        started, said = [], io.StringIO()

        def start(p, b, *rest):
            started.append(b)
            return types.SimpleNamespace(returncode=1, stderr="fixture refusal"), "", "", "", None
        with mock.patch.object(c, "code_changed", return_value=False), mock.patch.object(serve, "_lane_start_work", side_effect=start), \
                mock.patch("sampo.ideas.run_child", side_effect=list(replies)) as child, contextlib.redirect_stdout(said):
            serve._run_pool(self.p, types.SimpleNamespace(timeout=1), {}, os.path.join(self.tmp, "run.log"), set(), set(), False, 1, 1)
        return started, said.getvalue(), child.call_count

    def test_the_run_loop_starts_the_builder_on_the_task_with_its_check(self):
        started, said, calls = self.pool(self.good())
        self.assertEqual([len(b.acceptance()) for b in started], [2], said)
        self.assertIn(f"{self.tid}: its check is {self.path}, written before its builder", said)
        self.assertEqual(calls, 1)

    def test_the_run_loop_starts_no_builder_without_an_honest_check(self):
        bad = self.good(check="import unittest\n")
        started, said, calls = self.pool(bad, bad)
        self.assertEqual((started, calls), ([], 2), said)
        self.assertIn("no honest check after 2 tries", said)
        self.assertEqual(self.brief().status, "blocked")

    def test_a_check_changed_in_the_state_folder_is_not_placed(self):
        cw.before_builder(self.p, self.brief(), ask=self.writer(self.good()))
        rec = cw.load(self.p, self.tid)
        rec["text"] = "import unittest\n"
        with open(cw._record(self.p, self.tid), "w", encoding="utf-8") as f:
            json.dump(rec, f)
        _, _, kind, why, token = serve._checked_start(self.p, self.brief(), None, lambda *_: False)
        self.assertEqual(kind, "refused", why)
        self.assertIn("gone or was changed", why)
        serve._release_claim(self.p, self.tid, token)


if __name__ == "__main__":
    unittest.main()
