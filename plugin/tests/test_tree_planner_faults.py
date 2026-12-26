"""TREE, part 1.1: the faults the planner trials found in the big-task gate and its guide, one class each."""
# map-links: plugin/lib/sampo/big.py plugin/lib/sampo/map.py plugin/lib/sampo/serve.py
import os
import subprocess
import unittest
from unittest import mock

from big_plan_support import SECTIONS, BigPlanCase

from sampo import big, serve
from sampo import core as c
from sampo import map as smap


class HashLines(BigPlanCase):  # fault 1
    def problems(self, **sections):
        b = self.brief(self.parent())
        for name, text in {**SECTIONS, **sections}.items():
            b.set_section(name, text)
        return [x["problem"] for x in big.analyse(b, self.repo)["problems"]]

    def test_a_section_of_only_hash_lines_says_so(self):
        for name in big.SECTIONS:
            with self.subTest(name=name):
                text = "".join(f"# {ln}\n" for ln in SECTIONS[name].splitlines())
                got = " ".join(self.problems(**{name: text}))
                self.assertIn(f"every {name} line starts with #, and those are ignored", got)
                self.assertNotIn(f"the {name} section is empty", got)

    def test_an_empty_section_and_the_untouched_guide_are_still_called_empty(self):
        self.assertIn("the Design section is empty", self.problems(Design=""))
        self.assertIn("the Design section is empty", self.problems(Design=big.GUIDE_DESIGN))

    def test_the_planner_is_told_before_it_writes(self):
        self.assertIn("starts with # is ignored", serve.BIG_PLAN_SYSTEM)


class GuideNamesEveryType(BigPlanCase):  # fault 2
    def test_every_type_and_the_word_for_a_bug_are_in_the_guide(self):
        line = next(ln for ln in big.GUIDE_BREAKDOWN.splitlines() if ln.startswith("# type:"))
        for t in c.TYPES:
            self.assertRegex(line, rf"\b{t}\b")
        self.assertIn("a repaired bug is FIX", line)

    def test_a_brief_that_still_holds_the_older_guide_counts_as_unwritten(self):
        line = next(ln for ln in big.GUIDE_BREAKDOWN.splitlines() if ln.startswith("# type:"))
        old = big.GUIDE_BREAKDOWN.replace(line, "# type: FEATURE                    (the parent's type when left out)")
        self.assertTrue(big._unwritten("Breakdown", old))
        self.assertTrue(big._unwritten("Breakdown", big.GUIDE_BREAKDOWN))
        self.assertFalse(big._unwritten("Breakdown", old + "# my own note\n"))


class ChecksThatTellNothing(BigPlanCase):  # fault 3
    def weak(self, cmd):
        return [x["problem"] for x in big._weak("c1", "it works", cmd, self.repo)]

    def test_a_check_that_only_compiles_is_refused(self):
        for cmd in ("python3 -m py_compile tally/reader.py", "python3 -m compileall -q src", "cd src && python3 -m py_compile a.py",
                    "python3 -m py_compile a.py && python3 -m py_compile b.py", "bash -n run.sh", "PYTHONPATH=. python3 -m py_compile a.py"):
            with self.subTest(cmd=cmd):
                self.assertIn("only compiles", " ".join(self.weak(cmd)))

    def test_a_path_outside_the_project_that_nothing_makes_is_refused(self):
        far = os.path.join(self.tmp, "elsewhere")
        for cmd in (f"diff -u {far}/contacts-original-T-1 contacts.py", f"cmp -s diary.csv {far}/before.csv && python3 -m unittest",
                    f"cd {far} && python3 -m tally report x.csv", f"cd /tmp && PYTHONPATH={far} python3 -m tally report",
                    f"python3 {far}/check.py", f"grep -q total {far}/out.txt", f"wc -l < {far}/out.txt"):
            with self.subTest(cmd=cmd):
                self.assertIn("reads outside the project", " ".join(self.weak(cmd)))

    def test_the_main_checkout_is_inside_for_a_lane(self):
        lane, far = os.path.join(self.tmp, "lane"), os.path.join(self.tmp, "elsewhere")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "x", lane], check=True, capture_output=True)
        self.assertEqual(c.outside_paths(f"cd {self.repo} && grep -q a {self.repo}/README.md", lane), [])
        self.assertEqual(c.outside_paths(f"cd {self.repo} && grep -q a {far}/x", lane), [f"{far}/x"])

    def test_honest_checks_still_pass_the_gate(self):
        far = os.path.join(self.tmp, "made.csv")
        for cmd in ("python3 -m unittest tests.test_x", "python3 -m py_compile a.py && python3 -m unittest tests.test_x",
                    f"python3 -m tally export {far} && grep -q total {far}", f"python3 -m tally > {far} && diff {far} want.csv",
                    f"mkdir -p {far} && test -d {far}", f"test -f {self.repo}/README.md", "test -x /usr/bin/env", "grep -q /api/users app.py",
                    f"grep -q {self.tmp}/x README.md", "python3 -m runlog add --file $(mktemp -d)/tmp/t.csv | grep -F 5:00"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.weak(cmd), [])


class ACheckOfItsOwn(BigPlanCase):  # also seen in round two
    def problems(self, *checks):
        b = self.brief(self.parent())
        text = "\n".join(f"[c{i}] Part {i}\ntier: S\nfiles: f{i}.py\ncovers: {i}\n" + "".join(f"criterion: done :: {v}\n" for v in own)
                         for i, own in enumerate(checks, 1))
        for name, value in {**SECTIONS, "Breakdown": text, "Integration": "criterion: whole :: grep -q whole f1.py\n"}.items():
            b.set_section(name, value)
        return [(x["block"], x["problem"]) for x in big.analyse(b, self.repo)["problems"]]

    def test_pieces_that_share_their_only_check_are_refused_by_name(self):
        every = "python3 -m unittest discover -s tests"
        got = self.problems([every], [every.replace(" -s", "  -s")], ["grep -q three f3.py"])
        self.assertEqual([k for k, _ in got], ["c1", "c2"])
        self.assertIn("no check of its own", got[0][1])
        self.assertIn("c2's too", got[0][1])

    def test_a_shared_check_beside_one_of_its_own_stands(self):
        every = "python3 -m unittest discover -s tests"
        self.assertEqual(self.problems([every, "grep -q one f1.py"], [every, "grep -q two f2.py"], ["grep -q three f3.py"]), [])


class RealNamesReachThePlanner(BigPlanCase):  # fault 4
    README = "# Notes\n\nRun it:\n\n```\npython3 -m notes add 'milk'\n```\n\nor\n\n    $ notes list\n"

    def sources(self, more=0):
        files = {"README.md": self.README, "notes.py": (
            "import os\n\nLIMIT = 3\n\n\nclass Store(dict):\n    def save(self, path, *, force=False) -> bool:\n        return True\n\n"
            "    def _hidden(self):\n        pass\n\n\ndef add(text, when=None):\n    return text\n\n\ndef _inner():\n    pass\n"),
            "web/app.js": "export function render(state, root) {\n  return 1\n}\n", "tests/test_notes.py": "def test_x(): pass\n"}
        files.update({f"mod{i:04d}.py": f"def f{i}(a, b):\n    return a\n" for i in range(more)})
        for rel, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)) or self.repo, exist_ok=True)
            with open(os.path.join(self.repo, rel), "w", encoding="utf-8") as f:
                f.write(text)
        return list(files)

    def test_names_arguments_and_commands_are_shown_and_inner_ones_are_not(self):
        got = smap.offers(self.repo, self.sources())
        for want in ("python3 -m notes add 'milk'", "$ notes list", "class Store(dict)", "def save(self, path, *, force=False) -> bool",
                     "def add(text, when=None)", "export function render(state, root)"):
            self.assertIn(want, got)
        for no in ("_inner", "_hidden", "test_x", "LIMIT"):
            self.assertNotIn(no, got)

    def test_a_thousand_files_stay_under_the_limit(self):
        files = self.sources(more=1000)
        with mock.patch("sampo.map._signatures", wraps=smap._signatures) as read:
            got = smap.offers(self.repo, files, limit=3000)
        self.assertLessEqual(len(got), 3000)
        self.assertIn("def add(text, when=None)", got)
        self.assertLess(read.call_count, 200, "reading stops with the room")

    def test_the_planning_call_carries_them(self):
        self.sources()
        self.fm("task", "new", "Everything", "--type", "FEATURE", "--tier", "L", "--ac", "it works :: true", "--step", "plan it")
        tid = self.newid()
        b = self.brief(tid)
        b.meta["tier"] = "XL"
        c.save_brief(self.p, b)
        seen = []
        with mock.patch.object(serve, "_tracked", return_value=["README.md", "notes.py"]):
            serve.plan_big(self.p, self.brief(tid), ask=lambda prompt: seen.append(prompt) or "{}")
        self.assertIn("def add(text, when=None)", seen[0])
        self.assertIn("python3 -m notes add 'milk'", seen[0])


if __name__ == "__main__":
    unittest.main()
