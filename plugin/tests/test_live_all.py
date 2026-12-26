"""T-5171. Merged Board projections use only visible, project-owned work."""
import json
from types import SimpleNamespace
from unittest import mock

from helpers import SampoTestCase
from sampo import board, boardkit, core as c, live


class All(SampoTestCase):
    def setUp(self):
        super().setUp()
        live._CACHE.clear()
        self.addCleanup(live._CACHE.clear)
        self.a, self.b, self.secret = [SimpleNamespace(slug=s, root=f"/fake/{s}", dir=f"/fake/{s}") for s in ("alpha-1", "beta-2", "hush")]
        self.registry = [(self.a, {}), (self.b, {}), (self.secret, {"sensitive": True})]
        self.base = {"project": {"slug": "alpha-1"}, "queue": [], "jobs": [{"name": "foreign"}],
                     "board": {"bigs": [{"id": "T-1", "done": 0, "total": 4}],
                               "sessions": {"rows": [{"id": "leak", "project": "hush"}]}}}
        def registered(p):
            self.assertNotEqual("hush", p.slug)
            return [{"id": p.slug+"1", "name": "build", "kind": "manual", "state": "running", "why": "check "+p.slug,
                     "log": "/private/log", "cwd": "/private/work"}]
        patches = [mock.patch.object(c, "read_meta", return_value={}), mock.patch.object(c, "all_projects", return_value=self.registry),
                   mock.patch.object(live, "queue", return_value=[]), mock.patch.object(live.jobsreg, "rows", side_effect=registered),
                   mock.patch.object(board, "guard_all", return_value={}), mock.patch.object(board, "layout_view", return_value={})]
        for k in ("lanes", "loop", "train", "asks", "ship", "bigs_more"):
            patches.append(mock.patch.object(board, "part_" + k, return_value=None))
        patches.append(mock.patch.object(live, "machine", return_value={"projects": [
            {"slug": "hush", "name": "hush", "task": "sensitive-old"}, {"slug": "beta-2", "task": "visible-b"}]}))
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def test_unreadable_terms_suppress_jobs_before_the_registry_is_read(self):
        with mock.patch.object(c, "private_terms", side_effect=c.PrivateTermsUnreadable()), \
                mock.patch.object(live.jobsreg, "rows") as rows:
            self.assertEqual(live._project_jobs(self.b), [])
            rows.assert_not_called()

    def test_merge_cached_slices_and_jobs_without_raw_process_rows(self):
        self.base["board"].update(recent_jobs=[{"result": "private-job"}], recent_more=7)
        with mock.patch.object(board, "part_bigs", return_value=[{"id": "T-2", "total": 4, "done": 1}]) as bigs:
            one = live.snapshot_all(self.a, self.base)
            self.assertNotIn("recent_jobs", one["board"])
            self.assertNotIn("recent_more", one["board"])
            two = live.snapshot_all(self.a, self.base)
            masked = live.snapshot_all(self.a, self.base, hidden=["beta-2"])
        bigs.assert_called_once_with(self.b)
        self.assertEqual(one, two)
        self.assertEqual(["alpha-1", "beta-2"], [r["project"] for r in one["board"]["bigs"]])
        self.assertEqual([("alpha-1", "check alpha-1"), ("beta-2", "check beta-2")], [(r["project"], r["why"]) for r in one["jobs"]])
        self.assertEqual(["alpha-1"], [r["project"] for r in masked["jobs"]])
        self.assertEqual([], one["board"]["sessions"]["rows"])
        for value in ("/private", "foreign", "sensitive-old"):
            self.assertNotIn(value, json.dumps(one))

        def hashes(s):
            return {e["key"]: e["hash"] for e in s["board"]["kit"]}
        for key in ("projects", "bigs"):
            self.assertNotEqual(hashes(one)[key], hashes(masked)[key])
        svg = boardkit.svg("projects", "dark", hashes(one)["projects"])
        self.assertIn("visible-b", svg)
        self.assertIn("hush", svg)
        self.assertNotIn("sensitive-old", svg)

    def test_sensitivity_change_ignores_cached_other_slice_and_old_kit(self):
        with mock.patch.object(board, "part_bigs", return_value=[{"id": "T-2"}]):
            old = live.snapshot_all(self.a, self.base)
        self.registry[1][1]["sensitive"] = True
        new = live.snapshot_all(self.a, self.base)
        cleaned = live._strip_hidden(old)
        for row in (new, cleaned):
            self.assertEqual(["alpha-1"], [r["project"] for r in row["jobs"]])
            self.assertEqual(["alpha-1"], [r["project"] for r in row["board"]["bigs"]])
        self.assertNotIn("kit", cleaned["board"])
