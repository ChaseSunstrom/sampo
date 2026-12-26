"""T-5154. Exercise the board payload at the public kit boundary."""
import json
from unittest import mock

from helpers import SampoTestCase
from sampo import board, core as c, panelfeed, panels


def snapshot(n):
    def series(**kw):
        return [dict(kw, at=f"2026-{i:04}", project=f"pr{i}", task=f"T-{i}", name=f"name{i}") for i in range(n)]

    return {"project": {"slug": "root"}, "models": series(where="local"), "board": {
        "bigs": [dict(r, id=r["task"]) for r in series(done=3, total=4)[::-1]],
        "asks": {"rows": [dict(r, id=r["task"]) for r in series(stage="blocked")]},
        "sessions": {"rows": [dict(r, age_s=i) for i, r in enumerate(series(model="writer"))]},
        "ship": {"sha": "a1b2c3d", "ci": {"jobs": series(status="completed", conclusion="failure")}},
        "usage": {"windows": {f"period{i}": {"used": 27} for i in range(n)}},
        "guard": {"allowed": n, "refused": n, "recent": series(rule="limit", cmd="unexportable")},
        "lanes": series(files=[{"path": "a.py"}]), "train": {"landed": series()},
        "cpu": {"cores": 8, "goal_pct": 90, "kinds": ["tests"], "minutes": [[i, 2] for i in range(n)]},
        "loop": {"words": "check", "criteria": series(text="green"), "steps": series(text="run"), "choice": 80},
        "library": {"hourly": list(range(n)), "calling": 2}, "commands": series(cmd="sampo show"),
        "state": {"tree": series()}, "tests": {"modules": series(state="running")}}}


class PanelFeed(SampoTestCase):
    def checked(self, snap):
        spec = panelfeed.spec(snap)
        kit = panels.kit()
        self.assertEqual([], kit.check_spec(spec))
        for n, p in enumerate(spec["panels"]):
            self.assertEqual([], kit.check_svg(kit.panel_svg(p, kit.theme(), n, f"pane{n}")), p["title"])
        return dict(zip(panelfeed.PARTS, spec["panels"]))

    def test_overflow_counts_both_hidden_children_and_omitted_rows(self):
        snap = snapshot(1)
        snap["board"]["bigs"][0].update(children=[{"status": "done"}] * 49, more=6)
        lane = self.checked(snap)["bigs"]["data"]["lanes"][0]
        self.assertEqual("d" * 40, lane["marks"])
        self.assertIn("+15", lane["caption"])

    def test_waits_for_missing_parts(self):
        for part, panel in self.checked({}).items():
            self.assertIn({"sessions": "agents"}.get(part, part), panel["empty"].lower())  # T-12917: the Agents panel
            self.assertNotIn("data", panel)

    def test_real_data_and_singletons_draw(self):
        for n in (1, 3):
            ps = self.checked(snapshot(n))
            self.assertEqual([p["kind"] for p in ps.values()][:9],
                             "cluster funnel load brief globe arch terminal filetree tiles".split())
            for p in ps.values():
                self.assertIn("data", p)
            self.assertEqual("busy", ps["tests"]["data"]["tiles"][0]["state"])
            self.assertEqual(2, ps["cpu"]["data"]["bars"][-1]["parts"][0]["value"])

    def test_large_board_keeps_newest_with_provenance_and_counts(self):
        snap = snapshot(120)
        snap["board"]["train"]["landed"].reverse()
        ps = self.checked(snap)
        for part, key in (("lanes", "clusters"), ("train", "sources"), ("models", "nodes"), ("tests", "tiles"),
                          ("loop", "steps")):
            self.assertEqual("pr119", ps[part]["data"][key][-1]["project"])
        self.assertEqual("112 more", ps["train"]["foot"])
        self.assertEqual("name119", ps["state"]["data"]["focus"])
        self.assertEqual("pr119", ps["sampo"]["data"]["rows"][-1][0])
        for p in ps.values():
            self.assertIn("more", p["foot"])

    def test_redact_before_fit(self):
        snap = snapshot(2)
        snap["board"]["loop"]["words"] = "/home/alice/tmp VioletSecret"
        snap["board"]["lanes"][0]["project"] = "violetsecret"
        snap["models"][0]["name"] = "/Users/alice/dir"
        with mock.patch.object(c, "private_terms", return_value=["violetsecret"]):
            raw = json.dumps(self.checked(snap)).lower()
        self.assertNotIn("alice", raw)
        self.assertNotIn("violetsecret", raw)
        self.assertIn("<private>", raw)

    def test_secondary_board_parts(self):
        p = self.checked(snapshot(20))
        self.assertEqual(tuple(p), board.PANEL_KEYS)
        self.assertEqual([p[k]["kind"] for k in board.PANEL_KEYS[9:]], "lanes river arch lanes tanks gate".split())
        self.assertEqual({"at": 3, "label": "T-19 3/4", "project": "pr19"}, p["bigs"]["data"]["lanes"][0])
        self.assertEqual(2, p["asks"]["data"]["events"][-1]["lane"])
        self.assertEqual("pr0", p["sessions"]["data"]["nodes"][1]["project"])  # node 0 is the root of the arch tree
        self.assertEqual(3, p["ship"]["data"]["lanes"][0]["at"])
        self.assertEqual(27, p["usage"]["data"]["tanks"][0]["value"])
        self.assertNotIn("unexportable", json.dumps(p))
        self.assertEqual("16 more", p["guard"]["foot"])

    def test_every_agent_kind_is_in_one_graph(self):  # T-12917
        agents = [{"id": "session:abcd1234", "kind": "session", "label": "T-1", "parent": None, "state": "running"},
                  {"id": "subagent:a1", "kind": "subagent", "label": "Explore", "parent": "session:abcd1234", "state": "running"},
                  {"id": "lane:T-2", "kind": "lane", "label": "T-2", "parent": None, "state": "waiting"},
                  {"id": "worker:T-3", "kind": "worker", "label": "T-3", "parent": None, "state": "running"}]
        p = self.checked({"project": {"slug": "root"}, "board": {"sessions": {"agents": agents}}})["sessions"]
        self.assertEqual(("arch", "Agents", "4 agents"), (p["kind"], p["title"], p["stat"]))
        nodes = p["data"]["nodes"]
        self.assertEqual([0, 1, 1, 1, 2], sorted(n["column"] for n in nodes))
        session = next(n for n in nodes if n.get("label") == "T-1")
        sub = next(n for n in nodes if n["column"] == 2)
        self.assertIn({"from": session["id"], "to": sub["id"]}, [{"from": e["from"], "to": e["to"]} for e in p["data"]["edges"]])
        lane_only = {"project": {"slug": "root"}, "board": {"sessions": {"agents": agents[2:3]}}}
        self.assertEqual(2, len(self.checked(lane_only)["sessions"]["data"]["nodes"]), "a lane with no session still draws")
        self.assertIn("empty", self.checked({"project": {"slug": "root"}, "board": {}})["sessions"], "no agent waits")
        many = [{"id": f"session:s{i}", "kind": "session", "label": f"T-{i}", "parent": None, "state": "running"}
                for i in range(12)]
        busy = self.checked({"project": {"slug": "root"}, "board": {"sessions": {"agents": many}}})["sessions"]
        self.assertEqual(10, len(busy["data"]["nodes"]), "the root and nine agents")
        self.assertEqual("3 more", busy["foot"])

    def test_the_pane_snapshot_keeps_the_agent_roster(self):  # T-12917
        from types import SimpleNamespace
        from unittest import mock
        from sampo import board, modkit
        from sampo import core as c
        p = SimpleNamespace(slug="root", root="/nonexistent")
        sessions = {"rows": [{"project": "root", "mine": True, "id": "abcd1234"},
                             {"project": "other", "mine": False, "id": "zz000000"}],
                    "agents": [{"id": "lane:T-2", "kind": "lane", "label": "T-2", "parent": None, "state": "running"}]}
        parts = {k: (lambda _p: None) for k in board.PARTS}
        parts["sessions"] = lambda _p: sessions
        with mock.patch.object(board, "PARTS", parts), mock.patch.object(board, "_git", return_value=""), \
                mock.patch.object(c, "ledger_tail", return_value=[]):
            snap = modkit._snapshot(p, {})
        self.assertEqual(["abcd1234"], [r["id"] for r in snap["board"]["sessions"]["rows"]])
        self.assertEqual(["lane:T-2"], [a["id"] for a in snap["board"]["sessions"]["agents"]])

    def test_upstream_counts_unknown_windows_and_all_projects(self):
        snap = {"board": {"sessions": {"rows": [{"id": "one"}], "more": 10}, "bigs": None, "guard": {},
                          "usage": {"windows": {"day": {"used": None}}, "spend": {"today": 4, "cap": 5}},
                          "ships": [{"project": "other", "sha": "1234abc", "ci": {"state": "offline"}}]}}
        p = self.checked(snap)
        self.assertEqual("10 more", p["sessions"]["foot"])
        self.assertEqual("arch", p["sessions"]["kind"])
        self.assertEqual([80, 20], [x["value"] for x in p["usage"]["data"]["tanks"]])
        self.assertEqual([{"project": "other", "label": "1234abc", "at": 4}], p["ship"]["data"]["lanes"])
        self.assertIn("empty", p["guard"])
