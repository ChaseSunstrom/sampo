"""T-10527 (part 4 of T-6956): the autofix ladder. A SARIF rule fix patch and an OSV fixed-version bump are applied to a
throwaway copy of the tree; the engine rescans the copy and the repo's tests run on it; only a fix that holds is kept, and
only `--apply` writes it into the real tree. A finding no deterministic fix covers is filed as one SECURITY task. Fake
engines that really scan the tree they run in stand in for the real ones: a rescan of a copy tells the truth."""
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import secscan as s

SCANNER = r'''#!%(py)s
import json, os, re, sys
if sys.argv[1:] in (["--version"], ["version"]):
    print("%(version)s"); sys.exit(0)
root, results = os.getcwd(), []
def loc(rel, line):
    return [{"physicalLocation": {"artifactLocation": {"uri": rel}, "region": {"startLine": line}}}]
for dp, dirs, files in os.walk(root):
    dirs[:] = sorted(d for d in dirs if d != ".git")
    for fn in sorted(files):
        rel = os.path.relpath(os.path.join(dp, fn), root)
        text = open(os.path.join(root, rel), encoding="utf-8").read().splitlines()
        for i, line in enumerate(text, 1):
            if "%(engine)s" == "opengrep" and rel.endswith(".py"):
                m = re.search(r"\beval\(", line)
                if m:
                    fix = open(%(fixfile)r).read()
                    results.append({"ruleId": "py.eval", "level": "error", "message": {"text": "eval of input"},
                        "locations": loc(rel, i), "fixes": [{"artifactChanges": [{"artifactLocation": {"uri": rel},
                        "replacements": [{"deletedRegion": {"startLine": i, "startColumn": m.start() + 1, "endLine": i,
                        "endColumn": m.start() + 5}, "insertedContent": {"text": fix}}]}]}]})
                if re.search(r"\bos\.system\(", line):
                    results.append({"ruleId": "py.shell", "level": "error", "message": {"text": "shell command from input"},
                        "locations": loc(rel, i)})
            if "%(engine)s" == "osv-scanner" and fn == "requirements.txt":
                m = re.match(r"(\S+)==(\S+)$", line)
                if m and m.group(2) == "2.0.0":
                    results.append({"ruleId": "GHSA-xxxx", "level": "error", "message": {"text": m.group(1) + " 2.0.0 is vulnerable"},
                        "locations": loc(rel, i), "properties": {"package": m.group(1), "version": m.group(2),
                        "fixedVersion": "2.31.0"}})
rules = [{"id": "py.eval", "properties": {"tags": ["CWE-95"]}}, {"id": "py.shell", "properties": {"tags": ["CWE-78"]}},
         {"id": "GHSA-xxxx", "properties": {"security-severity": "9.1"}}]
print(json.dumps({"version": "2.1.0", "runs": [{"tool": {"driver": {"name": "%(engine)s", "rules": rules}}, "results": results}]}))
'''

VIEWS = "import os\n\n\ndef run(x):\n    return eval(x)\n"
SHELL = "import os\n\n\ndef go(cmd):\n    os.system(cmd)\n"


class FixProvenance(unittest.TestCase):
    """T-13769. All engine answers and test launches are in-memory fixtures."""

    def setUp(self):
        import tempfile
        from types import SimpleNamespace
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = SimpleNamespace(dir=os.path.join(tmp.name, "state"), root=tmp.name)
        self.path = s.ledger_path(self.p.dir)
        self.engine = {"name": "opengrep"}
        self.answer = dict(engine="opengrep", found=[], notes=[], ran=True, ok=False, exit=1)
        self.scan = self.enterContext(mock.patch.object(s, "run_engine", return_value=self.answer))
        self.enterContext(mock.patch.object(s, "ENGINES", (self.engine,)))
        self.enterContext(mock.patch("sampo.prove.trusted", return_value=True))
        self.enterContext(mock.patch.object(s, "_file_task", return_value=("T-1001", False)))
        self.copy = self.enterContext(mock.patch("sampo.prove._copy", side_effect=AssertionError("no working copy")))
        self.tests = self.enterContext(mock.patch.object(s.find, "_run_tool", return_value=("", "", 0, None)))
        self.write = self.enterContext(mock.patch.object(s, "_apply_to_tree", side_effect=AssertionError("no edit")))

    def assert_no_attempt(self):
        with mock.patch.object(s, "_apply_patch", side_effect=AssertionError("no replacement")), \
                mock.patch.object(s, "_apply_bump", side_effect=AssertionError("no bump")):
            rep = s.autofix(self.p, self.p.root, tests="fixture", apply=True)
        self.assertEqual((rep["applied"], rep["fixes"]), (0, []))
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, "secscan", "fixes")))
        self.copy.assert_not_called()
        self.tests.assert_not_called()
        self.write.assert_not_called()

    def test_ingested_fixes_block_writes_and_runs_nothing(self):
        from test_secscan_report import suggested_edit
        path = os.path.join(self.p.root, "input.sarif")
        with open(path, "w", encoding="utf-8") as f:
            f.write(suggested_edit())
        s.ingest_file(self.p.dir, self.p.root, path)
        self.assert_no_attempt()

    def test_autofix_refuses_a_row_whose_origin_is_not_an_engine(self):
        led = s._empty()
        s.merge(led, [s.Finding("opengrep", "sample", [], "high", "note.txt", 1, "wording", "a" * 16)], c.now())
        row = next(iter(led["findings"].values()))
        for origin in (None, "ingest", "engine"):  # even a saved origin needs this run's answer
            row.update(origin=origin, reviewed=True, fix={"kind": "patch", "changes": []})
            s.save(self.path, led)
            with self.subTest(origin=origin):
                self.assert_no_attempt()

    def test_a_fix_holds_only_if_the_rescan_reports_the_same_rules_minus_one(self):
        import dataclasses
        import tempfile
        target = s.Finding("opengrep", "first", [], "high", "note.txt", 1, "a", "a" * 16, {"kind": "patch"})
        other = s.Finding("opengrep", "second", [], "low", "note.txt", 2, "b", "b" * 16)
        target.origin = other.origin = "engine"
        initial = dict(self.answer, ok=True, found=[target, other])
        for engine, after, outcome in (("other", [other], "discarded"), ("opengrep", [], "discarded"),
                                       ("opengrep", [other, other], "discarded"),
                                       ("opengrep", [dataclasses.replace(other, message="c")], "discarded"),
                                       ("opengrep", [dataclasses.replace(other, line=3)], "verified")):
            with self.subTest(engine=engine, after=after):
                self.scan.side_effect = [initial, dict(self.answer, ok=True, engine=engine, found=after)]
                tmp = tempfile.mkdtemp(dir=self.p.root)
                self.copy.side_effect = None
                self.copy.return_value = (tmp, tmp)
                self.tests.reset_mock()
                rep = s.autofix(self.p, self.p.root, tests="fixture")
                self.assertEqual([f["outcome"] for f in rep["fixes"]], [outcome])
                self.assertEqual(self.tests.call_count, int(outcome == "verified"))


class Autofix(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.root = os.path.realpath(self.repo)
        self.bin = os.path.join(self.tmp, "bin")
        os.makedirs(self.bin)
        self.fixfile = os.path.join(self.tmp, "fixtext")
        self.set_fix("safe_eval")
        for engine, version in (("opengrep", "1.0.0"), ("osv-scanner", "2.0.0")):
            path = os.path.join(self.bin, engine)
            with open(path, "w", encoding="utf-8") as f:
                f.write(SCANNER % {"py": sys.executable, "engine": engine, "fixfile": self.fixfile, "version": version})
            os.chmod(path, 0o755)
        for rel, text in (("app/views.py", VIEWS), ("app/shell.py", SHELL), ("requirements.txt", "requests==2.0.0\nflask==3.0.0\n")):
            self.write(rel, text)
        subprocess.run(["git", "-C", self.root, "add", "."], check=True)
        subprocess.run(["git", "-C", self.root, "commit", "-qm", "code"], check=True)
        patch = mock.patch.dict(os.environ, {"PATH": self.bin + os.pathsep + os.environ.get("PATH", "")})
        patch.start()
        self.addCleanup(patch.stop)
        trusted = mock.patch("sampo.prove.trusted", return_value=True)
        trusted.start()
        self.addCleanup(trusted.stop)

    def set_fix(self, text):
        with open(self.fixfile, "w", encoding="utf-8") as f:
            f.write(text)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()

    def fixes(self, rep):
        return {f["rule"]: f for f in rep["fixes"]}

    def security_tasks(self):
        return [b for b in c.load_briefs(self.p) if b.type == "SECURITY"]

    def test_deterministic_fixes_are_proven_on_a_copy_and_left_as_patches(self):
        before = {rel: self.read(rel) for rel in ("app/views.py", "requirements.txt")}
        rep = s.autofix(self.p, self.root, tests="exit 0")
        got = self.fixes(rep)
        self.assertEqual({k: v["outcome"] for k, v in got.items()}, {"py.eval": "verified", "GHSA-xxxx": "verified"}, rep)
        self.assertEqual(got["py.eval"]["kind"], "patch")
        self.assertEqual(got["GHSA-xxxx"]["kind"], "bump")
        self.assertEqual({rel: self.read(rel) for rel in before}, before, "the real tree is not touched without --apply")
        with open(got["py.eval"]["patch"], encoding="utf-8") as f:
            self.assertIn("+    return safe_eval(x)", f.read())
        with open(got["GHSA-xxxx"]["patch"], encoding="utf-8") as f:
            patch = f.read()
        self.assertIn("-requests==2.0.0", patch)
        self.assertIn("+requests==2.31.0", patch)
        self.assertEqual(rep["applied"], 0)

    def test_deterministic_apply_writes_the_fix_and_the_rescan_proves_the_finding_gone(self):
        rep = s.autofix(self.p, self.root, tests="exit 0", apply=True)
        self.assertEqual({f["outcome"] for f in self.fixes(rep).values() if f["rule"] != "py.shell"}, {"applied"})
        self.assertEqual(self.read("app/views.py"), VIEWS.replace("eval(", "safe_eval("))
        self.assertEqual(self.read("requirements.txt"), "requests==2.31.0\nflask==3.0.0\n")
        self.assertEqual(rep["fixed"], 2, "the next full scan no longer reports either")
        led = s.load(s.ledger_path(self.p.dir))
        self.assertEqual({r["rule"] for r in led["findings"].values() if r.get("fixed_at")}, {"py.eval", "GHSA-xxxx"})
        self.assertEqual({r["rule"] for _, r in s.open_rows(led)}, {"py.shell"})

    def test_deterministic_a_bump_needs_a_manifest_it_knows_and_the_version_it_names(self):
        self.assertEqual(s._bump("a==1.0\nb==2.0\n", "requirements.txt", "b", "2.0", "2.5"), "a==1.0\nb==2.5\n")
        self.assertEqual(s._bump('{"dependencies": {"left-pad": "^1.1.0"}}', "package.json", "left-pad", "1.1.0", "1.3.0"),
                         '{"dependencies": {"left-pad": "^1.3.0"}}')
        self.assertEqual(s._bump("require (\n\tgolang.org/x/text v0.3.0\n)\n", "go.mod", "golang.org/x/text", "0.3.0", "0.3.8"),
                         "require (\n\tgolang.org/x/text v0.3.8\n)\n")
        self.assertIsNone(s._bump("b==2.0\n", "requirements.txt", "b", "9.9", "10"), "not pinned at that version: no bump")
        self.assertIsNone(s._bump("bb==2.0\n", "requirements.txt", "b", "2.0", "3"), "another package with the same start")

    def test_deterministic_a_patch_outside_the_file_is_no_fix(self):
        fix = {"kind": "patch", "changes": [{"file": "app/views.py", "line": 99, "col": 1, "end_line": 99, "end_col": 3, "text": "x"}]}
        self.assertIsInstance(s._apply_patch(self.root, fix), str)
        gone = {"kind": "patch", "changes": [{"file": "app/missing.py", "line": 1, "col": 1, "end_line": 1, "end_col": 2, "text": "x"}]}
        self.assertIsInstance(s._apply_patch(self.root, gone), str)

    def test_security_task_is_filed_once_for_a_finding_no_fix_covers(self):
        rep = s.autofix(self.p, self.root, tests="exit 0")
        self.assertEqual([x["new"] for x in rep["filed"]], [True])
        (task,) = self.security_tasks()
        raw = task.section("Raw request")
        self.assertIn("CWE-78", raw)
        self.assertIn("app/shell.py:5", raw)
        fp = rep["filed"][0]["fingerprint"]
        crit = task.section("Acceptance criteria")
        self.assertIn(f"sampo scan --gone {fp}", crit)
        self.assertIn("py.shell", crit)
        again = s.autofix(self.p, self.root, tests="exit 0")
        self.assertEqual(again["filed"], [], "the finding already has its task: no duplicate on a rerun")
        self.assertEqual(len(self.security_tasks()), 1)

    def test_security_task_criterion_passes_only_once_a_rescan_no_longer_reports_it(self):
        rep = s.autofix(self.p, self.root, tests="exit 0")
        fp = rep["filed"][0]["fingerprint"]
        ok, why = s.gone(self.p, self.root, fp)
        self.assertFalse(ok)
        self.assertIn("still reported", why)
        self.write("app/shell.py", "import os\n\n\ndef go(cmd):\n    return cmd\n")
        ok, why = s.gone(self.p, self.root, fp)
        self.assertTrue(ok, why)

    def test_security_task_criterion_is_not_met_by_a_fingerprint_no_scan_reported(self):
        s.autofix(self.p, self.root, tests="exit 0")
        ok, why = s.gone(self.p, self.root, "0123456789abcdef")
        self.assertFalse(ok, "a mistyped fingerprint must not pass")
        self.assertIn("not one a scan reported", why)

    def test_discard_a_fix_that_leaves_the_finding_in_place_never_reaches_the_tree(self):
        self.set_fix("eval")  # the "fix" writes the same text back: a rescan still reports it
        before = self.read("app/views.py")
        rep = s.autofix(self.p, self.root, tests="exit 0", apply=True)
        got = self.fixes(rep)["py.eval"]
        self.assertEqual(got["outcome"], "discarded")
        self.assertIn("still reports", got["why"])
        self.assertNotIn("patch", got)
        self.assertEqual(self.read("app/views.py"), before)
        self.assertTrue(any("py.eval" in t.section("Raw request") for t in self.security_tasks()),
                        "a discarded fix leaves the finding to a person: it is filed")

    def test_discard_a_fix_that_breaks_the_repos_tests_never_reaches_the_tree(self):
        self.set_fix("safe_eval  # BROKEN")  # rescans clean, but the tests below see the damage
        before = self.read("app/views.py")
        rep = s.autofix(self.p, self.root, tests="! grep -q BROKEN app/views.py", apply=True)
        got = self.fixes(rep)["py.eval"]
        self.assertEqual(got["outcome"], "discarded")
        self.assertIn("tests fail", got["why"])
        self.assertEqual(self.read("app/views.py"), before)
        self.assertEqual(rep["applied"], 1, "only the requirements bump, whose copy passed the same tests")
        self.assertEqual(self.read("requirements.txt"), "requests==2.31.0\nflask==3.0.0\n")

    def test_discard_an_untrusted_tree_runs_nothing_and_files_nothing(self):
        with mock.patch("sampo.prove.trusted", return_value=False):
            rep = s.autofix(self.p, self.root, tests="exit 0", apply=True)
        self.assertEqual((rep["fixes"], rep["filed"], rep["applied"]), ([], [], 0))
        self.assertEqual(self.security_tasks(), [])
        self.assertEqual(self.read("app/views.py"), VIEWS)


if __name__ == "__main__":
    unittest.main()
