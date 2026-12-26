"""T-5165. Exercise panel authorization and the HTTP handler on in-memory requests only."""
import io
import json
from types import SimpleNamespace
import xml.etree.ElementTree as ET
from unittest import mock
from urllib.parse import urlencode

from helpers import SampoTestCase
from sampo import boardkit, core as c, live, panelfeed, settingsserve


class PanelRequest(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.p, self.other = [SimpleNamespace(slug=name, root="/fixture/"+name, dir="/fixture/"+name)
                              for name in ("local", "another")]
        self.projects = [(self.p, {}), (self.other, {})]
        self.data = {"local": "first", "another": "second"}
        self.machine = {"projects": [{"slug": "another", "task": "T-9999", "stage": "active", "queue": 2}]}
        live._CACHE.clear()
        self.addCleanup(live._CACHE.clear)
        boardkit._draw.cache_clear()
        for patch in (mock.patch.object(c, "all_projects", return_value=self.projects),
                      mock.patch.object(live, "machine", return_value=self.machine),
                      mock.patch.dict(live.COLLECTORS, {"project": lambda p: {"slug": p.slug},
                          "board": lambda p: {"tests": {"modules": [{"name": self.data[p.slug]}]}}}, clear=True)):
            patch.start()
            self.addCleanup(patch.stop)

    @staticmethod
    def query(p, key):
        rows = live.snapshot(p)["board"]["kit"]
        return dict(project=p.slug, key=key, scheme="dark", h=next(row["hash"] for row in rows if row["key"] == key))

    def request(self, query, authorized=True):
        handler = object.__new__(live.Handler)
        handler.server = SimpleNamespace(project=self.p, server_address=("127.0.0.1", 12345), session="fixture")
        handler.client_address = ("127.0.0.1", 1234)
        handler.path = "/api/panel?" + urlencode(query)
        handler.command = "GET"
        handler.headers = {"Host": "localhost:12345"}
        if authorized:
            handler.headers["Cookie"] = settingsserve.cookie_name(12345) + "=fixture"
        handler.wfile = io.BytesIO()
        handler.send_response, handler.send_header, handler.end_headers = mock.Mock(), mock.Mock(), mock.Mock()
        with mock.patch.object(live, "peer_uid", return_value=None):
            handler.do_GET()
        return (handler.send_response.call_args.args[0], dict(c.args for c in handler.send_header.call_args_list),
                handler.wfile.getvalue().decode())

    def test_current_project_only_and_server_reuse(self):
        q = self.query(self.p, "tests")
        self.assertEqual(403, self.request(q, False)[0])
        self.assertEqual(0, boardkit._draw.cache_info().misses)
        status, headers, svg = self.request(q)
        self.assertEqual(200, status)
        self.assertIn("first", svg)
        self.assertTrue(headers["Content-Type"].startswith("image/svg+xml"))
        self.assertIn("sandbox", headers["Content-Security-Policy"])
        self.assertEqual("no-store", headers["Cache-Control"])
        self.assertEqual(svg, self.request(q)[2])
        self.assertEqual(1, boardkit._draw.cache_info().hits)
        self.assertNotEqual(svg, self.request(dict(q, scheme="light"))[2])
        for change in ({"project": "another"}, {"key": "missing"}, {"h": "0"*64}, {"scheme": "bad"}, {"hide": "local"}):
            self.assertEqual(404, self.request(dict(q, **change))[0])
        self.data["local"] = "changed"
        live.snapshot(self.p, fresh=True)
        self.assertEqual(404, self.request(q)[0])
        self.assertIsNotNone(boardkit.svg(q["key"], q["scheme"], q["h"]))  # the old bytes still exist

    def test_a_picture_comes_in_the_shape_of_the_card_that_asks(self):  # T-5174
        q = self.query(self.p, "tests")
        def box(body):
            status, _, svg = self.request(dict(q, body=body))
            self.assertEqual(200, status, body)
            return [float(x) for x in ET.fromstring(svg).get("viewBox").split()[2:]]
        self.assertEqual([528, 256], box("528x256"))  # drawn at the card's own size: 11 px text is 11 px
        self.assertEqual([308, 235], box("336x256"))  # a phone's card: 11 px text is shown at 12
        for body in ("336x256", "48x32", "4080x384"):  # past the sizes the kit is checked at: scaled
            w, h = box(body)
            asked = [int(x) for x in body.split("x")]
            self.assertAlmostEqual(asked[0] / asked[1], w / h, delta=.02 * w / h)
        self.assertEqual([284, 1542], box("96x2048"))  # a shape no card has still gets no body under the least width
        for bad in ("529x256", "528x255", "0x32", "00x32", "9999x32", "4128x32", "528x4096", "528", "528x256x1", "-48x32", ""):
            self.assertEqual(404, self.request(dict(q, body=bad))[0], bad)

    def test_visibility_rechecked_while_collector_results_are_cached(self):
        q = self.query(self.other, "tests")
        projects = self.query(self.p, "projects")
        self.assertEqual(200, self.request(q)[0])
        self.assertIn("T-9999", self.request(projects)[2])
        self.assertIn("animateTransform", self.request(projects)[2])
        still = self.request(dict(projects, still="1"))
        self.assertEqual(200, still[0])
        self.assertNotIn("animateTransform", still[2])
        self.projects[1][1]["sensitive"] = True
        self.assertEqual(404, self.request(q)[0])
        self.assertEqual(404, self.request(projects)[0])
        live.snapshot(self.p, fresh=True)
        current = self.request(self.query(self.p, "projects"))[2]
        self.assertNotIn("T-9999", current)
        self.assertIn("another", current)

    def test_secondary_view_must_remain_authorized_during_collection(self):
        q = self.query(self.other, "tests")
        previous = live.snapshot(self.other)
        def collect(p):
            self.assertEqual(self.other, p)
            self.projects[1][1]["sensitive"] = True
            return previous
        with mock.patch.object(live, "snapshot", side_effect=collect) as build:
            self.assertEqual(404, self.request(q)[0])
            build.assert_called_once()
        self.assertEqual(0, boardkit._draw.cache_info().misses)

    def test_bad_panel_degrades_locally(self):
        with mock.patch.object(panelfeed._Feed, "loop", side_effect=ValueError("private error")), self.assertLogs("sampo.boardkit"):
            snapshot = live.snapshot(self.p)
            self.assertNotIn("private error", json.dumps(snapshot))
            self.assertIn("data-empty", self.request(self.query(self.p, "loop"))[2])
            self.assertIn("first", self.request(self.query(self.p, "tests"))[2])

    def test_all_route_hash_is_bound_to_hidden_chips(self):
        from sampo import board
        extra = {"queue": [], "lanes": [], "train": None, "loop": None, "bigs": [{"id": "T-789"}]}
        with mock.patch.object(live, "_slice", return_value=extra), mock.patch.object(c, "read_meta", return_value={}), \
                mock.patch.object(live, "_project_jobs", return_value=[]), mock.patch.object(board, "guard_all", return_value={}), \
                mock.patch.object(board, "layout_view", return_value={}):
            entries = live.snapshot_all(self.p)["board"]["kit"]
            q = dict(project="all", key="bigs", scheme="light", h=next(e["hash"] for e in entries if e["key"] == "bigs"))
            self.assertIn("T-789", self.request(q)[2])
            self.assertEqual(404, self.request(dict(q, hide="another"))[0])
            former = live.snapshot_all(self.p)
            self.projects[1][1]["sensitive"] = True
            self.assertEqual(404, self.request(q)[0])
            with mock.patch.object(live, "snapshot_all", return_value=former):
                self.assertEqual(404, self.request(q)[0])


class LayoutMerge(SampoTestCase):
    def test_stale_page_preserves_cli_changes_in_both_scopes(self):
        from sampo import board
        project = c.find_project(self.repo, create=True)
        for scope in ("project", "global"):
            p = project if scope == "project" else None
            page = board.layout_builtin()
            page["panels"]["lanes"]["height"] = 2
            body = dict(action="board_layout", scope=scope, project=project.slug, layout=page,
                        before=board.layout_builtin(), base=board.layout_view())
            self.assertLess(len(json.dumps(body, separators=(",", ":")).encode()), live.ACT_MAX)
            board.layout_set(scope, p, {"style": "flat", "panels": {"cpu": {"hidden": True}, "lanes": {"span": 3}}})
            status, reply = live.act(project, body)
            self.assertEqual(status, 200, reply)
            view = board.layout_view(p)
            self.assertEqual(view["panels"]["lanes"], {"height": 2, "hidden": False, "span": 3})
            self.assertTrue(view["panels"]["cpu"]["hidden"])
            self.assertEqual(view["style"], "flat")

    def test_page_unpin_and_invalid_baseline(self):
        from sampo import board
        p = c.find_project(self.repo, create=True)
        board.layout_set("project", p, {"style": "flat"})
        body = dict(action="board_layout", scope="project", project=p.slug, layout=board.layout_builtin(),
                    before={"motion": "unknown"}, base=board.layout_view())
        self.assertEqual(400, live.act(p, body)[0])
        self.assertEqual(board.layout_view(p)["style"], "flat")
        body.update(before=dict(board.layout_builtin(), style="flat"))
        self.assertEqual(200, live.act(p, body)[0])
        board.layout_set("global", None, {"style": "flat"})
        self.assertEqual(board.layout_view(p)["style"], "flat")


class ModelsListing(SampoTestCase):
    def test_the_model_list_asks_only_ollama_not_the_stopped_jeff_port(self):  # T-10597
        asked = []
        live._CACHE.clear()
        self.addCleanup(live._CACHE.clear)
        with mock.patch.object(live, "_get_json", side_effect=lambda url: asked.append(url) or {}), \
                mock.patch.object(c, "ledger_tail", return_value=[]):
            self.assertEqual(live.models(SimpleNamespace(slug="x", dir="/fixture/x", root="/fixture/x")), [])
        self.assertEqual(asked, [live.OLLAMA])
        self.assertFalse(any("8766" in url for url in asked))
