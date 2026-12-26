"""T-10524 (part 1 of T-6956): SARIF from any engine becomes one Finding record, the ledger dedupes by fingerprint, a
baseline marks findings new or existing, a suppression needs a reason, and `sampo scan --ingest FILE.sarif` reads a
hostile file as a note, never a crash."""
import json
import os
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import secscan as s


def sarif(name, rules, results):
    return json.dumps({"version": "2.1.0", "runs": [{"tool": {"driver": {"name": name, "rules": rules}},
                                                     "results": results}]})


def result(rule, uri, line, text, level=None, **more):
    loc = {"physicalLocation": {"artifactLocation": {"uri": uri}, **({"region": {"startLine": line}} if line else {})}}
    return {"ruleId": rule, "message": {"text": text}, "locations": [loc], **({"level": level} if level else {}), **more}


def semgrep(root=None):
    rule = {"id": "python.lang.security.audit.eval-detected", "shortDescription": {"text": "Detected eval"},
            "defaultConfiguration": {"level": "error"},
            "properties": {"tags": ["CWE-95: Improper Neutralization of Directives in Dynamically Evaluated Code",
                                    "OWASP-A03:2021 - Injection", "security"]}}
    return sarif("Semgrep OSS", [rule], [result(rule["id"], "app/views.py", 12, "eval() on user input", "error")])


def osv():
    rule = {"id": "GHSA-xxxx-yyyy-zzzz", "shortDescription": {"text": "Vulnerable requests"},
            "properties": {"security-severity": "9.8"}}
    return sarif("osv-scanner", [rule], [result(rule["id"], "requirements.txt", 0, "requests 2.0 is vulnerable", "none")])


def gitleaks():
    rule = {"id": "aws-access-token", "name": "aws-access-token"}
    return sarif("gitleaks", [rule], [result("aws-access-token", "config/.env", 3, "AWS access key found", "error")])


def gosec(root):
    rule = {"id": "G201", "name": "SQL string formatting",
            "relationships": [{"target": {"id": "89", "toolComponent": {"name": "CWE"}}, "kinds": ["superset"]}]}
    return sarif("gosec", [rule], [result("G201", f"file://{root}/main.go", 40, "SQL string formatting", "warning")])


class Parse(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = os.path.realpath(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def one(self, text):
        found, notes = s.parse_sarif(text, self.root)
        self.assertEqual(len(found), 1, (found, notes))
        return found[0]

    def test_ledger_semgrep_record(self):
        f = self.one(semgrep())
        self.assertEqual((f.engine, f.rule, f.cwes, f.severity, f.file, f.line),
                         ("Semgrep OSS", "python.lang.security.audit.eval-detected", ["CWE-95"], "high", "app/views.py", 12))
        self.assertEqual(f.message, "eval() on user input")
        self.assertRegex(f.fingerprint, r"^[0-9a-f]{16}$")

    def test_ledger_osv_severity_comes_from_the_cvss_score_not_the_level(self):
        f = self.one(osv())  # level "none" would say info; security-severity 9.8 says critical
        self.assertEqual((f.engine, f.severity, f.file, f.line, f.cwes), ("osv-scanner", "critical", "requirements.txt", 1, []))

    def test_ledger_gitleaks_and_gosec_records(self):
        g = self.one(gitleaks())
        self.assertEqual((g.engine, g.rule, g.severity, g.file, g.line, g.cwes), ("gitleaks", "aws-access-token", "high",
                                                                               "config/.env", 3, []))
        h = self.one(gosec(self.root))  # an absolute path inside the tree is made relative; CWE from the relationships
        self.assertEqual((h.engine, h.cwes, h.severity, h.file, h.line), ("gosec", ["CWE-89"], "medium", "main.go", 40))

    def test_ledger_severity_scale(self):
        for score, want in (("9.0", "critical"), ("7.0", "high"), ("4.0", "medium"), ("3.9", "low"), ("0", "info"),
                            ("nan", "medium"), ("11", "medium"), ("-1", "medium"), ("high", "medium")):
            with self.subTest(score=score):
                rule = {"id": "r", "properties": {"security-severity": score}}
                self.assertEqual(self.one(sarif("e", [rule], [result("r", "a.py", 1, "m", "warning")])).severity, want)
        for level, want in (("error", "high"), ("warning", "medium"), ("note", "low"), ("none", "info"), (None, "medium")):
            with self.subTest(level=level):
                self.assertEqual(self.one(sarif("e", [], [result("r", "a.py", 1, "m", level)])).severity, want)

    def test_ledger_cwe_from_result_taxa_and_property(self):
        f = self.one(sarif("e", [{"id": "r", "properties": {"cwe": ["CWE-79", "cwe-0022"]}}],
                           [result("r", "a.py", 1, "m", "error", taxa=[{"id": "89", "toolComponent": {"name": "CWE"}},
                                                                       {"id": "5", "toolComponent": {"name": "OWASP"}}])]))
        self.assertEqual(f.cwes, ["CWE-22", "CWE-79", "CWE-89"])

    def test_ledger_fingerprint_ignores_the_line_but_keeps_two_findings_apart(self):
        at = lambda *lines: s.parse_sarif(sarif("e", [], [result("r", "a.py", n, "same text") for n in lines]), self.root)[0]
        (one,), (moved,) = at(10), at(25)
        self.assertEqual(one.fingerprint, moved.fingerprint)  # an edit above it moved the line: still the same finding
        a, b = at(10, 30)
        self.assertNotEqual(a.fingerprint, b.fingerprint)  # two hits of one rule in one file are two findings
        self.assertEqual([x.fingerprint for x in at(10, 30)], [a.fingerprint, b.fingerprint])
        self.assertEqual(len(at(10, 10)), 1)  # the same result listed twice is one
        other = s.parse_sarif(sarif("e2", [], [result("r", "a.py", 10, "same text")]), self.root)[0][0]
        self.assertNotEqual(one.fingerprint, other.fingerprint)  # another engine's finding is its own

    def test_ledger_message_is_one_clean_bounded_line(self):
        f = self.one(sarif("e\x1b[31m", [], [result("r\n", "a.py", 1, "bad\x1b]0;title\x07\ntext‮" + "x" * 5000)]))
        for text in (f.message, f.engine, f.rule):
            self.assertTrue(text.isprintable(), repr(text))
        self.assertLessEqual(len(f.message), s.MSG_MAX)

    def test_ledger_reingest_dedupes_by_fingerprint(self):
        path = os.path.join(self.root, "led", "ledger.json")
        for text in (semgrep(), semgrep(), osv()):
            found, _ = s.parse_sarif(text, self.root)
            led = s.load(path)
            s.merge(led, found, "2026-12-03T10:00:00Z" if text != osv() else "2026-12-04T10:00:00Z")
            s.save(path, led)
        led = s.load(path)
        self.assertEqual(len(led["findings"]), 2)
        first = s.parse_sarif(semgrep(), self.root)[0][0]
        self.assertEqual(led["findings"][first.fingerprint]["first_seen"], "2026-12-03T10:00:00Z")

    def test_ledger_corrupt_file_is_refused_and_kept(self):
        path = os.path.join(self.root, "ledger.json")
        with open(path, "w") as f:
            f.write("{not json")
        with self.assertRaises(s.ScanError):
            s.load(path)
        with open(path) as f:
            self.assertEqual(f.read(), "{not json")  # a suppression list is not thrown away to start a clean one

    def test_ledger_hostile_input_is_a_note(self):
        cases = {"bad json": "{nope", "not an object": "[1, 2]", "deep": "[" * 200000, "empty": "",
                 "runs not a list": json.dumps({"runs": {"a": 1}}),
                 "junk results": json.dumps({"runs": [None, {"results": [1, "x", None, {"locations": 5}]}]})}
        for name, text in cases.items():
            with self.subTest(name):
                found, notes = s.parse_sarif(text, self.root)
                self.assertEqual(found, [])
                self.assertTrue(notes or name == "junk results", name)

    def test_ledger_unsafe_paths_are_dropped_with_a_note(self):
        rs = [result("r", u, 1, "m", "error") for u in ("../../etc/passwd", "/etc/passwd", "file:///etc/shadow",
                                                         "http://example.com/a.py", "%2e%2e/x.py", "a/../../b.py", "")]
        rs.append(result("r", "ok/a.py", 2, "m", "error"))
        found, notes = s.parse_sarif(sarif("e", [], rs), self.root)
        self.assertEqual([f.file for f in found], ["ok/a.py"])
        self.assertTrue(any("7" in n and "outside" in n for n in notes), notes)

    def test_ledger_control_characters_in_a_path_drop_the_result(self):
        # a SARIF uri is percent-decoded, so %1b, %0a and %e2%80%ae reach the path: none may reach a terminal or the ledger
        bad = ("a%1b[31m.py", "a%0ab.py", "a\x1b]0;t\x07.py", "a%e2%80%aeb.py", "a%c2%85b.py", "a%00b.py", "a/" + "d/" * 3000 + "x.py")
        rs = [result("r", u, 1, "m", "error") for u in bad] + [result("r", "ok/a b.py", 2, "m", "error")]
        found, notes = s.parse_sarif(sarif("e", [], rs), self.root)
        self.assertEqual([f.file for f in found], ["ok/a b.py"])
        self.assertTrue(any(str(len(bad)) in n and "outside" in n for n in notes), notes)

    def test_ledger_result_count_is_capped(self):
        rs = [result("r", f"f{i}.py", 1, "m", "error") for i in range(6)]
        with mock.patch.object(s, "MAX_RESULTS", 4):
            found, notes = s.parse_sarif(sarif("e", [], rs), self.root)
        self.assertEqual(len(found), 4)
        self.assertTrue(any("cap" in n for n in notes), notes)

    def test_ledger_lone_surrogate_in_a_message_is_not_a_crash(self):
        # json.dumps writes this lone surrogate as a \ud800 escape; json.loads reads it back as one, and no utf-8 encode takes it
        found, notes = s.parse_sarif(sarif("e", [], [result("r", "a.py", 1, "bad \ud800 text", "error")]), self.root)
        self.assertEqual(len(found), 1, notes)

    def test_ledger_scheme_is_checked_after_percent_decoding(self):
        rs = [result("r", u, 1, "m", "error") for u in ("%68ttp://host/x.py", "%68ttps://host/x.py")]
        found, notes = s.parse_sarif(sarif("e", [], rs), self.root)
        self.assertEqual(found, [], notes)

    def test_ledger_non_ascii_space_in_a_file_name_is_kept(self):
        found, notes = s.parse_sarif(sarif("e", [], [result("r", "a%c2%a0b.py", 1, "m", "error")]), self.root)
        self.assertEqual([f.file for f in found], ["a b.py"], notes)

    def test_ledger_a_new_twin_above_does_not_take_a_suppressed_twins_fingerprint(self):
        def at(*lines):
            found = s.parse_sarif(sarif("e", [], [result("r", "a.py", n, "same text") for n in lines]), self.root)[0]
            return {f.line: f.fingerprint for f in found}
        before = at(10, 30)
        after = at(5, 10, 30)  # an identical hit appears above the two reviewed ones
        self.assertNotEqual(after[5], before[10])  # the new hit is not hidden by the old suppression
        self.assertNotEqual(after[10], before[10])  # the group changed, so its names change too: shown again, never hidden

    def test_ledger_an_edit_above_twins_never_hands_a_suppression_to_another_hit(self):
        def at(*lines):
            found = s.parse_sarif(sarif("e", [], [result("r", "a.py", n, "same text") for n in lines]), self.root)[0]
            return {f.line: f.fingerprint for f in found}
        before = at(8, 10)  # the reviewed hit is at 10
        after = at(10, 12)  # two lines inserted above: the reviewed hit is at 12, an unreviewed one now sits at 10
        self.assertNotEqual(after[10], before[10])
        self.assertNotEqual(after[12], before[10])

    def test_ledger_variation_selector_in_a_file_name_is_refused(self):
        # U+FE00 (%ef%b8%80) is invisible: "config/%ef%b8%80.env" would print as ".env" and must not be kept
        found, notes = s.parse_sarif(sarif("e", [], [result("r", "config/%ef%b8%80.env", 1, "m", "error")]), self.root)
        self.assertEqual(found, [], notes)

    def test_ledger_hostile_numbers_and_nesting_are_not_a_crash(self):
        # raw text: json.dumps cannot write a number or a nest this extreme from small Python values
        plain = json.dumps(result("r", "a.py", 7, "m", "error"))[:-1]
        huge, deep = "9" * 400, "[" * 5000 + "]" * 5000
        cases = {"score past a float": plain + ',"properties":{"security-severity":%s}}' % huge,
                 "line past any file": plain.replace('"startLine": 7', '"startLine": ' + huge) + "}",
                 "line infinite": plain.replace('"startLine": 7', '"startLine": 1e999') + "}",
                 "deeply nested taxon id": plain + ',"taxa":[{"id":%s,"toolComponent":{"name":"CWE"}}]}' % deep}
        for name, res in cases.items():
            with self.subTest(name):
                found, notes = s.parse_sarif('{"runs":[{"results":[%s]}]}' % res, self.root)
                for f in found:
                    self.assertEqual((f.severity, f.cwes), ("high", []))
                    self.assertLess(f.line, 2 ** 31)
                self.assertTrue(found or notes)

    def test_ledger_full_by_bytes_stays_readable(self):
        # a rule's description is copied into every record, so a small SARIF file can make a big ledger
        path = os.path.join(self.root, "ledger.json")
        found = s.parse_sarif(sarif("e", [], [result("r", f"f{i}.py", 1, "m" * 300) for i in range(40)]), self.root)[0]
        with mock.patch.object(s, "LEDGER_BYTES", 8000):
            led = s.load(path)
            full = s.merge(led, found, "t1")
            s.save(path, led)
            self.assertEqual(len(s.load(path)["findings"]), 40 - full)
        self.assertTrue(0 < full < 40, full)

    def test_ledger_a_save_past_the_read_cap_is_refused_and_the_old_ledger_kept(self):
        path = os.path.join(self.root, "ledger.json")
        led = s.load(path)
        s.save(path, led)
        led["suppressed"] = {f"{i:016x}": {"reason": "r" * 300} for i in range(40)}
        with mock.patch.object(s, "LEDGER_BYTES", 8000):
            with self.assertRaises(s.ScanError):
                s.save(path, led)
            self.assertEqual(s.load(path)["suppressed"], {})


class BaselineSuppress(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = os.path.realpath(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self.root, "ledger.json")
        self.a = s.parse_sarif(semgrep(), self.root)[0]
        self.b = s.parse_sarif(gitleaks(), self.root)[0]

    def test_baseline_suppress_marks_new_then_existing(self):
        led = s.load(self.path)
        s.merge(led, self.a, "t1")
        self.assertEqual(s.status(led, self.a[0].fingerprint), "new")  # no baseline yet: everything is new
        self.assertEqual(s.set_baseline(led, "t2"), 1)
        s.merge(led, self.a + self.b, "t3")
        self.assertEqual(s.status(led, self.a[0].fingerprint), "existing")
        self.assertEqual(s.status(led, self.b[0].fingerprint), "new")
        s.save(self.path, led)
        again = s.load(self.path)
        self.assertEqual(s.status(again, self.a[0].fingerprint), "existing")  # the baseline is kept in the ledger

    def test_baseline_suppress_with_a_reason_hides_one_finding(self):
        led = s.load(self.path)
        s.merge(led, self.a + self.b, "t1")
        fp = self.a[0].fingerprint
        s.suppress(led, fp, "test fixture evals a constant, never user input", "t2")
        rep = s.report(led, self.a + self.b)
        self.assertEqual([f["fingerprint"] for f in rep["findings"]], [self.b[0].fingerprint])
        self.assertEqual(rep["counts"], {"new": 1, "existing": 0, "suppressed": 1})
        s.save(self.path, led)
        again = s.load(self.path)  # kept, with its reason, and a later ingest still hides it
        self.assertEqual(again["suppressed"][fp]["reason"], "test fixture evals a constant, never user input")
        s.merge(again, self.a, "t3")
        self.assertEqual(s.status(again, fp), "suppressed")

    def test_baseline_suppress_without_a_reason_is_refused(self):
        led = s.load(self.path)
        s.merge(led, self.a, "t1")
        fp = self.a[0].fingerprint
        for reason in (None, "", "   ", "\n\t", "!!!", "\x1b[0m", 5):
            with self.subTest(reason=reason), self.assertRaises(s.ScanError):
                s.suppress(led, fp, reason, "t2")
        self.assertEqual(led["suppressed"], {})
        self.assertEqual(s.status(led, fp), "new")

    def test_baseline_suppress_unknown_fingerprint_is_refused(self):
        led = s.load(self.path)
        with self.assertRaises(s.ScanError):
            s.suppress(led, "0123456789abcdef", "no such finding in the ledger", "t1")
        with self.assertRaises(s.ScanError):
            s.suppress(led, "../../x", "a reason that is long enough", "t1")

    def test_baseline_suppress_long_reason_is_cut(self):
        led = s.load(self.path)
        s.merge(led, self.a, "t1")
        s.suppress(led, self.a[0].fingerprint, "because " * 500, "t2")
        self.assertLessEqual(len(led["suppressed"][self.a[0].fingerprint]["reason"]), s.REASON_MAX)


class IngestCli(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def sarif_file(self, text, name="scan.sarif"):
        path = os.path.join(self.tmp, name)
        with open(path, "w") as f:
            f.write(text)
        return path

    def test_ingest_cli_prints_findings_and_exits_0(self):
        both = json.loads(semgrep())
        both["runs"] += json.loads(gitleaks())["runs"]
        out = self.fm("scan", "--ingest", self.sarif_file(json.dumps(both))).stdout
        self.assertIn("2 findings: 2 new, 0 existing, 0 suppressed", out)
        self.assertIn("app/views.py:12", out)
        self.assertIn("CWE-95", out)
        self.assertIn("config/.env:3", out)
        data = json.loads(self.fm("scan", "--ingest", self.sarif_file(json.dumps(both)), "--json").stdout)
        self.assertEqual(data["counts"], {"new": 2, "existing": 0, "suppressed": 0})  # the same file again: no duplicate rows
        self.assertEqual(len(data["findings"]), 2)

    def test_ingest_cli_baseline_then_suppress(self):
        path = self.sarif_file(semgrep())
        fp = json.loads(self.fm("scan", "--ingest", path, "--json").stdout)["findings"][0]["fingerprint"]
        self.assertIn("1 findings marked as the baseline", self.fm("scan", "--baseline").stdout)
        self.assertIn("1 existing", self.fm("scan", "--ingest", path).stdout)
        refused = self.fm("scan", "--suppress", fp, check=False)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("reason", refused.stderr)
        self.assertIn("suppressed", self.fm("scan", "--suppress", fp, "--reason", "constant input in a test").stdout)
        out = self.fm("scan", "--ingest", path).stdout
        self.assertIn("0 new, 0 existing, 1 suppressed", out)
        self.assertNotIn("app/views.py", out)  # hidden, counted

    def test_ingest_cli_hostile_files_are_a_note_not_a_crash(self):
        hostile = {"bad.sarif": "{not json", "deep.sarif": "[" * 300000,
                   "paths.sarif": sarif("e", [], [result("r", "../../etc/passwd", 1, "m", "error"),
                                                  result("r", "/etc/passwd", 1, "m", "error")])}
        for name, text in hostile.items():
            with self.subTest(name):
                p = self.fm("scan", "--ingest", self.sarif_file(text, name))
                self.assertEqual(p.returncode, 0)
                self.assertIn("note:", p.stdout)
                self.assertIn("0 findings", p.stdout)
                self.assertNotIn("Traceback", p.stdout + p.stderr)
        big = self.sarif_file(" " * (s.MAX_BYTES + 1), "big.sarif")
        p = self.fm("scan", "--ingest", big)
        self.assertEqual(p.returncode, 0)
        self.assertIn("over the", p.stdout)
        self.assertIn("0 findings", p.stdout)

    def test_ingest_cli_hostile_text_never_reaches_the_terminal_or_ledger(self):
        rule = {"id": "r\x1b[2J", "properties": {"tags": ["CWE-79"]}}
        text = sarif("eng\x1b]0;x\x07", [rule], [result("r\x1b[2J", "a%1b[31mred.py", 1, "m\x1b[31m", "error"),
                                                  result("r\x1b[2J", "ok.py", 2, "msg\x1b[31m\nfake: row\x07", "error")])
        p = self.fm("scan", "--ingest", self.sarif_file(text))
        self.assertNotIn("\x1b", p.stdout + p.stderr)
        self.assertNotIn("\x07", p.stdout)
        self.assertIn("ok.py:2", p.stdout)
        self.assertNotIn("red.py", p.stdout)
        self.assertIn("1 findings: 1 new", p.stdout)
        led = os.path.join(c.find_project(self.repo).dir, "secscan", "ledger.json")
        with open(led) as f:
            self.assertNotIn("\\u001b", f.read())

    def test_ingest_cli_missing_file_and_fifo_are_refused(self):
        p = self.fm("scan", "--ingest", os.path.join(self.tmp, "nope.sarif"), check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("nope.sarif", p.stderr)
        fifo = os.path.join(self.tmp, "pipe.sarif")
        os.mkfifo(fifo)
        p = self.fm("scan", "--ingest", fifo, check=False, timeout=20)  # must not block on a pipe nobody writes
        self.assertEqual(p.returncode, 1)
        self.assertIn("regular file", p.stderr)

    def test_ingest_cli_one_action_per_call(self):
        for argv in (["scan"], ["scan", "--reason", "x y z w"], ["scan", "--ingest", "a", "--baseline"],
                     ["scan", "--ingest", "a", "--suppress", "0123456789abcdef", "--reason", "long enough"]):
            with self.subTest(argv=argv):
                p = self.fm(*argv, check=False)
                self.assertEqual(p.returncode, 1)
                self.assertIn("sampo scan", p.stderr)

    def test_ingest_cli_ledger_lands_in_project_state(self):
        self.fm("scan", "--ingest", self.sarif_file(semgrep()))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "secscan")))  # never in the checkout
        led = os.path.join(c.find_project(self.repo).dir, "secscan", "ledger.json")
        with open(led) as f:
            self.assertEqual(len(json.load(f)["findings"]), 1)
        self.assertEqual(os.stat(led).st_mode & 0o077, 0)  # a list of the project's open holes is the owner's alone


if __name__ == "__main__":
    unittest.main()
