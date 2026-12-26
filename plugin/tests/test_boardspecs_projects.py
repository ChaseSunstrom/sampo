"""T-5168. Project visibility and event ordering through the Board adapter."""
import json
from helpers import SampoTestCase
from sampo import boardkit, panels
from sampo.boardspecs import projects


class Projects(SampoTestCase):
    def test_all_forty_projects_draw_sensitive_by_name_only(self):
        rows = [dict(name=f"repo{i}", slug=f"slug{i}", task=f"T-{i}", stage="building", queue=i) for i in range(40)]
        rows[-1].update(sensitive=True, stage="PRIVATE")
        ctx = {"machine": {"projects": rows}}
        data = projects.projects({}, ctx)["data"]
        self.assertEqual([], panels.kit().check_data("cluster", data))
        self.assertEqual(40, len(data["clusters"]))
        self.assertEqual({"label": "repo39"}, data["clusters"][-1])
        e = next(e for e in boardkit.panels({}, ctx) if e["key"] == "projects")
        for scheme in ("light", "dark"):
            svg = boardkit.svg("projects", scheme, e["hash"])
            for s in ("repo0", "repo39", "T-34 building · 34 queued"):
                self.assertIn(s, svg)
            for s in ("PRIVATE", "T-39", "slug39"):
                self.assertNotIn(s, svg)

    def test_events_are_bounded_chronological_and_text_free(self):
        snap = {"events": [dict(kind=f"event{i}", text="do not show") for i in range(40)]}
        item = projects.events(snap, {})
        self.assertEqual([], panels.kit().check_data("river", item["data"]))
        self.assertEqual([x["label"] for x in item["data"]["events"]], [f"event{i}" for i in reversed(range(8))])
        self.assertEqual("32 more", item["foot"])
        self.assertNotIn("do not show", json.dumps(item))

    def test_empty_and_single_use_the_kit(self):
        for spec in projects.PANELS:
            for value in (spec["build"]({}, {}), spec["build"]({"events": [{"kind": "done"}]},
                            {"machine": {"projects": [{"name": "single", "slug": "single"}]}})):
                p = dict(value, kind=spec["kind"], title=spec["title"])
                self.assertEqual([], panels.kit().check_spec({"panels": [p]}))
                self.assertIn("<svg", panels.kit().panel_svg(p, panels.kit().theme(), 1))
