"""T-5167. Check visible labels in actual Board SVG, not the accessibility summary."""
import xml.etree.ElementTree as ET
from unittest import mock

from helpers import SampoTestCase
from sampo import boardkit, core as c, live


def pictures(s, key, kind):
    entry = next(e for e in boardkit.panels(s) if e["key"] == key)
    assert entry["kind"] == kind
    for scheme in ("dark", "light"):
        root = ET.fromstring(boardkit.svg(key, scheme, entry["hash"]))
        yield entry, " ".join(t.text or "" for t in root.findall("./{*}text")), root


class Jobs(SampoTestCase):
    def test_conveyors(self):
        rows = [dict(kind="build", last="compiling", progress=dict(done=3, total=8)),
                dict(kind="train", name="argv-secret", line="argv-secret", elapsed=12, typical=80, last="step 12"),
                dict(kind="manual", id="a", name="report", why="audit coverage", last="checking"),
                dict(kind="test", result="passed", ended=True)]
        for entry, text, root in pictures(dict(jobs=rows), "jobs", "conveyor"):
            self.assertEqual(entry["stat"], "3 running · 1 ended")
            for label in ("build", "3/8", "compiling", "train", "12s / 80s", "step 12", "manual", "report",
                          "audit coverage", "checking", "test", "passed"):
                self.assertIn(label, text)
            self.assertNotIn("argv-secret", ET.tostring(root, encoding="unicode"))

    def test_capped_and_empty(self):
        for entry, text, _ in pictures(dict(jobs=[dict(kind=f"run{i}") for i in range(60)]), "jobs", "conveyor"):
            self.assertIn("run4", text)
            self.assertNotIn("run5", text)
            self.assertEqual(entry["foot"], "55 more")
        for _, text, _ in pictures({}, "jobs", "conveyor"):
            self.assertIn("No running", text)

    def test_authority(self):
        rows = [dict(kind="owned", project="alpha"), dict(kind="foreign", project="beta"), dict(kind="machine")]
        for all_projects in (True, False):
            s = dict(project=dict(slug="alpha"), all=all_projects, jobs=rows,
                     projects=[dict(slug="alpha"), dict(slug="beta", sensitive=True)])
            for _, text, _ in pictures(s, "jobs", "conveyor"):
                self.assertIn("owned", text)
                self.assertNotIn("foreign", text)
                self.assertEqual("machine" in text, not all_projects)

    def test_snapshot_projection(self):
        rows = [dict(kind="run")] + [dict(kind="manual", ended=True, result="built ok", last="/home/alice/x",
                                          line="raw", name="raw", pid=12, log="raw") for _ in range(11)]
        with mock.patch.dict(live.COLLECTORS, {"jobs": lambda p: rows, "board": lambda p: {}}, clear=True), \
                mock.patch.object(live, "_one_kit", return_value=[]):
            s = live._build_one(None)
        self.assertEqual(s["jobs"], rows[:1])
        self.assertEqual(len(s["board"]["recent_jobs"]), 5)
        self.assertNotRegex(str(s["board"]), "raw|alice|pid")
        for entry, text, _ in pictures(s, "jobs", "conveyor"):
            self.assertIn("built ok", text)
            self.assertEqual(entry["foot"], "7 more")
        with mock.patch.object(c, "private_terms", side_effect=c.PrivateTermsUnreadable()):
            self.assertEqual(live._recent_jobs(rows), [])
