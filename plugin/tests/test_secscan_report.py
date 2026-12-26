"""T-10528 (part 5 of T-6956): `sampo scan --report` writes one self-contained page: open findings by severity, a trend of the
open count over past scans, the fix rate; dark and light by the reader's setting; finding text is escaped (it is outside text);
an empty ledger is a clear empty state, not a broken chart."""
import json
import os
import re
import unittest

from helpers import ForemanTestCase

from sampo import secscan as s


def finding(rule, severity, file, line, message="m", cwes=("CWE-79",), engine="opengrep"):
    return s.Finding(engine, rule, list(cwes), severity, file, line, message, f"{abs(hash((rule, file, line))):016x}"[:16])


def ledger(findings, fixed=(), scans=()):
    led = s._empty()
    s.merge(led, findings, "2026-12-01T10:00:00Z")
    for f in fixed:
        led["findings"][f.fingerprint]["fixed_at"] = "2026-12-02T10:00:00Z"
    led["scans"] = list(scans)
    return led


def scan(day, open_, fixed=0):
    return {"at": f"2026-12-{day:02d}T10:00:00Z", "mode": "full", "engines": ["opengrep"], "found": open_, "new": 0,
            "fixed": fixed, "open": open_, "by_severity": {}}


def suggested_edit():
    where = {"uri": "note.txt"}
    edit = {"deletedRegion": {"startLine": 1, "startColumn": 1, "endColumn": 4}, "insertedContent": {"text": "new"}}
    issue = {"ruleId": "sample", "message": {"text": "wording"}, "origin": "engine", "reviewed": True,
             "locations": [{"physicalLocation": {"artifactLocation": where, "region": {"startLine": 1}}}],
             "fixes": [{"artifactChanges": [{"artifactLocation": where, "replacements": [edit]}]}]}
    bump = dict(issue, ruleId="pin", fixes=[], properties={"package": "sample", "version": "1", "fixedVersion": "2"})
    return json.dumps({"runs": [{"tool": {"driver": {"name": "opengrep"}}, "results": [issue, bump]}]})


class ImportedReport(unittest.TestCase):
    def test_ingested_sarif_keeps_no_fix(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "input.sarif")
            with open(path, "w", encoding="utf-8") as f:
                f.write(suggested_edit())
            s.ingest_file(root, root, path, engine="opengrep")
            saved = s.load(s.ledger_path(root))["findings"]
            self.assertEqual(len(saved), 2)
            self.assertFalse(any("fix" in row for row in saved.values()))
            self.assertEqual({row["origin"] for row in saved.values()}, {"ingest"})
            found, _ = s.parse_sarif(suggested_edit(), root, "opengrep", force=True)
            self.assertTrue(all(not f.fix for f in found), "a name override conveys no trust")

    def test_a_fresh_registry_result_replaces_legacy_text_and_a_later_import_removes_it(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as root:
            incoming, _ = s.parse_sarif(suggested_edit(), root)
            led = ledger(incoming)
            for row in led["findings"].values():
                row["fix"] = {"kind": "old"}
            answer = (suggested_edit(), "", 0, None)
            engine = next(row for row in s.ENGINES if row["name"] == "opengrep")
            with (mock.patch("shutil.which", return_value="/fixture/registry-tool"),
                  mock.patch.object(s, "_version_note", return_value=None),
                  mock.patch.object(s.find, "_run_tool", return_value=answer)):
                current = s.run_engine(engine, root, {"PATH": ""})
            self.assertTrue(current["ok"])
            s.merge(led, current["found"], "2026-12-02T00:00:00Z")
            rows = list(led["findings"].values())
            self.assertEqual({row["origin"] for row in rows}, {"engine"})
            self.assertEqual({row["fix"]["kind"] for row in rows}, {"patch", "bump"})
            s.merge(led, incoming, "2026-12-03T00:00:00Z")
            self.assertFalse(any("fix" in row for row in rows))


class Report(ForemanTestCase):
    def test_report_page_shows_severity_trend_and_fix_rate_in_dark_and_light(self):
        fs = [finding("a", "critical", "a.py", 1), finding("b", "high", "b.py", 2), finding("c", "high", "c.py", 3),
              finding("d", "low", "d.py", 4)]
        led = ledger(fs, fixed=[fs[3]], scans=[scan(1, 4), scan(2, 3, 1), scan(3, 3)])
        page = s.render_report(led, now="2026-12-03T12:00:00Z")
        for sev, n in (("critical", 1), ("high", 2), ("medium", 0), ("low", 0), ("info", 0)):
            self.assertRegex(page, rf'class="sev"[^>]*>{sev}</span>.*?<em>{n}</em>', sev)
        self.assertIn("<b>3</b><span>open findings", page)
        self.assertIn("<b>25%</b><span>fix rate", page, "one fixed of the four seen")
        self.assertIn("<svg", page)
        self.assertEqual(page.count("<circle"), 3, "one dot per scan")
        self.assertRegex(page, r"<polyline[^>]*points=")
        self.assertIn("prefers-color-scheme: dark", page)
        self.assertIn("prefers-color-scheme: light", page)
        self.assertIn("color-scheme:light dark", page)
        self.assertIn('name="viewport"', page, "readable at phone width")
        self.assertNotIn("<script", page.lower(), "no script: nothing to run")
        self.assertNotRegex(page, r"(?i)(src|href)=[\"']https?:", "no external file")
        self.assertIn("a.py:1", page)
        self.assertNotIn("d.py:4", page, "a fixed finding is not listed as open")

    def test_report_page_is_written_by_the_verb_to_one_file(self):
        self.fm("init")
        sarif = os.path.join(self.tmp, "r.sarif")
        with open(sarif, "w", encoding="utf-8") as f:
            json.dump({"version": "2.1.0", "runs": [{"tool": {"driver": {"name": "semgrep"}}, "results": [
                {"ruleId": "r1", "level": "error", "message": {"text": "bad thing"},
                 "locations": [{"physicalLocation": {"artifactLocation": {"uri": "README.md"}, "region": {"startLine": 1}}}]}]}]}, f)
        self.fm("scan", "--ingest", sarif)
        out = os.path.join(self.tmp, "out", "report.html")
        p = self.fm("scan", "--report", out, "--json")
        self.assertEqual(json.loads(p.stdout)["report"], out)
        with open(out, encoding="utf-8") as f:
            page = f.read()
        self.assertIn("bad thing", page)
        self.assertIn("README.md:1", page)
        self.assertEqual(page.count("<!doctype html>"), 1)
        default = self.fm("scan", "--report", "--json")
        self.assertTrue(json.loads(default.stdout)["report"].endswith(os.path.join("secscan", "report.html")))

    def test_report_trend_scales_to_the_largest_open_count_and_never_divides_by_zero(self):
        flat = s._trend_svg([scan(1, 0), scan(2, 0)])
        self.assertIn("<polyline", flat)
        self.assertNotRegex(flat, r"(?i)nan|inf")
        rising = s._trend_svg([scan(d, d * 10) for d in range(1, 8)])
        ys = [float(y) for y in re.findall(r'<circle class="dot" cx="[\d.]+" cy="([\d.]+)"', rising)]
        self.assertEqual(ys, sorted(ys, reverse=True), "more open findings plot higher")
        self.assertEqual(s._trend_svg([scan(1, 5)]), "", "a trend needs two scans")

    def test_report_escape_empty_a_hostile_message_is_shown_as_text(self):
        evil = "<script>alert(1)</script> \"onmouseover=x\" <img src=x onerror=y>"
        led = ledger([finding("<b>rule</b>", "high", "a&b.py", 7, message=evil, cwes=("CWE-<1>",), engine="<eng>")],
                     scans=[{**scan(1, 1), "engines": ["<i>x</i>"], "mode": "<m>"}])
        page = s.render_report(led)
        self.assertNotIn("<script", page.lower())
        self.assertNotIn("<img", page.lower())
        self.assertNotIn("<b>rule", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
        self.assertIn("&quot;onmouseover=x&quot;", page)
        self.assertIn("a&amp;b.py:7", page)
        self.assertIn("&lt;i&gt;x&lt;/i&gt;", page)

    def test_report_escape_empty_an_empty_ledger_says_so(self):
        page = s.render_report(s._empty(), now="2026-12-13T00:00:00Z")
        self.assertIn("No findings yet", page)
        self.assertIn("sampo scan --full", page)
        self.assertNotIn("<svg", page)
        self.assertNotRegex(page, r"(?i)\bnan\b|division|traceback")
        self.assertIn("prefers-color-scheme: dark", page, "even the empty page reads in both schemes")

    def test_report_escape_empty_findings_without_two_scans_say_a_trend_needs_two(self):
        page = s.render_report(ledger([finding("a", "low", "a.py", 1)], scans=[scan(1, 1)]))
        self.assertIn("A trend needs two scans", page)
        self.assertIn("<b>0%</b><span>fix rate", page)

    def test_report_suppressed_findings_are_counted_not_listed(self):
        f = finding("a", "high", "secret.py", 1)
        led = ledger([f, finding("b", "high", "b.py", 2)])
        s.suppress(led, f.fingerprint, "reviewed: test fixture", "2026-12-02T00:00:00Z")
        page = s.render_report(led)
        self.assertNotIn("secret.py", page)
        self.assertIn("<b>1</b><span>suppressed", page)


if __name__ == "__main__":
    unittest.main()
