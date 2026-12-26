"""T-10569 (k8 of T-10493): sampo config serve, the settings page over the registry. It is settingsserve's loopback server (bound
to 127.0.0.1, a one-time URL token swapped for a cookie, Host and Origin checks, no script) with the registry as its schema: every
registered key with its default, what it changes, the winning layer and the value on each layer. A posted edit goes through
layers.set (so a pin or a bad value refuses it, and the page shows the reason), and no secret value is ever in the HTML."""
import http.client
import json
import os
import threading
import urllib.parse
from unittest import mock

import test_knobs_layers as TL
from helpers import ForemanTestCase
from sampo.knobs import layers as L
from sampo.knobs import page
from sampo.knobs import pins as P
from sampo.knobs import registry as r


class Http:
    """The request helpers of test_settings_serve, for a server made by page.make."""

    def start(self, project=None):
        self.server, self.token = page.make(project)
        self.port = self.server.server_address[1]
        self.stop = threading.Event()
        self.thread = threading.Thread(target=page.serve, args=(self.server, 30, self.stop), daemon=True)
        self.thread.start()
        self.cookie = None
        self.addCleanup(self.shutdown)

    def shutdown(self):
        self.stop.set()
        self.thread.join(5)

    def req(self, method="GET", path="/", body=None, headers=None, cookie=True):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        h = {"Host": "127.0.0.1:%d" % self.port, **(headers or {})}
        if cookie and self.cookie:
            h["Cookie"] = self.cookie
        c.request(method, path, body=body, headers=h)
        resp = c.getresponse()
        out = resp.status, resp.read().decode(), dict(resp.getheaders())
        c.close()
        return out

    def login(self):
        status, _, h = self.req(path="/?t=%s" % self.token, cookie=False)
        self.assertEqual(status, 303)
        self.cookie = h["Set-Cookie"].split(";")[0]
        return h

    def post(self, fields, origin=None):
        self.cookie or self.login()
        h = {"Content-Type": "application/x-www-form-urlencoded",
             "Origin": origin or "http://127.0.0.1:%d" % self.port}
        return self.req("POST", "/set", urllib.parse.urlencode(fields), h)

    def get(self, path="/"):
        self.cookie or self.login()
        return self.req(path=path)


class Page(Http, TL.Layers):
    def setUp(self):
        super().setUp()
        self.reg.register(r.Knob(key="vault.key", type="secret_ref", default="", doc="names the secret to read"))
        self.reg.register(r.Knob(key="zz.sibling", type="int", default=3, doc="a key a sibling module registers", lo=0))
        self.start("fm")

    def test_binds_loopback_with_a_long_one_time_token(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        self.assertGreaterEqual(len(self.token), 43)
        self.assertEqual(self.req()[0], 403, "no cookie")
        h = self.login()
        for want in ("HttpOnly", "SameSite=Strict"):
            self.assertIn(want, h["Set-Cookie"])
        self.assertNotIn(self.token, h["Set-Cookie"])
        self.assertEqual(self.req(path="/?t=%s" % self.token, cookie=False)[0], 403, "the token is spent")

    def test_the_page_carries_no_script_and_the_server_headers_hold(self):
        status, body, h = self.get()
        self.assertEqual(status, 200)
        self.assertNotIn("<script", body)
        self.assertIn("default-src 'none'", h["Content-Security-Policy"])
        self.assertEqual(h["X-Frame-Options"], "DENY")
        self.assertFalse([k for k in h if k.lower().startswith("access-control")])
        self.assertNotIn(self.token, body)

    def test_a_foreign_host_and_a_foreign_origin_are_refused(self):
        self.login()
        self.assertEqual(self.req(headers={"Host": "evil.example:%d" % self.port})[0], 403)
        for origin in ("http://evil.example", "null"):
            self.assertEqual(self.post({"key": "spend.cap", "value": "9"}, origin=origin)[0], 403, origin)
        self.assertFalse(os.path.exists(self.state("machine.json")))

    def test_an_oversize_body_is_refused_unread(self):
        self.login()
        big = "key=spend.cap&value=" + "9" * 20_000
        h = {"Origin": "http://127.0.0.1:%d" % self.port}
        self.assertEqual(self.req("POST", "/set", big, h)[0], 413)

    def test_every_registered_key_is_listed_with_default_doc_winner_and_layer_values(self):
        L.set("machine", "spend.cap", 10)
        L.set("project", "spend.cap", 30, p="fm")
        body = self.get()[1]
        for knob in self.reg.all():
            self.assertIn(knob.key, body)
            self.assertIn(knob.doc, body)
        self.assertIn("zz.sibling", body, "a key from a sibling module is listed")
        cap = body.split('id="k-spend.cap"', 1)[1].split("</section>", 1)[0]
        self.assertIn("default 5", cap)
        self.assertIn("Selected value <b>30</b> from <b>project</b>", cap)
        self.assertRegex(cap, r"machine[^<]*<[^>]*>10<")
        self.assertRegex(cap, r"project[^<]*<[^>]*>30<")

    def test_keys_are_grouped_by_area(self):
        body = self.get()[1]
        for area in ("spend", "autonomy", "drive", "vault", "zz"):
            self.assertIn("<h2>%s</h2>" % area, body)

    def test_the_search_box_filters_by_key_or_text(self):
        body = self.get("/?q=keeps+working")[1]
        self.assertIn("drive.on", body)
        self.assertNotIn("spend.cap", body)
        self.assertIn('name="q"', self.get()[1])
        self.assertIn("no setting matches", self.get("/?q=zzzzqqq")[1])

    def test_a_posted_edit_goes_through_layers_set(self):
        with mock.patch.object(L, "set", wraps=L.set) as setter:
            status, body, _ = self.post({"key": "spend.cap", "value": "12", "layer": "machine"})
        self.assertEqual(status, 200, body)
        setter.assert_called_once()
        self.assertEqual(setter.call_args[0][:3], ("machine", "spend.cap", "12"))
        self.assertEqual(self.read_json("machine.json"), {"spend.cap": 12})
        self.assertIn("spend.cap", body)

    def test_partial_edit_keeps_the_warning_and_confirms_the_store_changed(self):
        with mock.patch.object(L, "_log", side_effect=OSError("private-detail")):
            status, body, _ = self.post({"key": "spend.cap", "value": "12", "layer": "machine"})
        self.assertEqual(status, 200, "the value was saved, so the edit is not a failure")
        self.assertIn('<p class="msg">Saved with an audit warning', body)
        self.assertNotIn("private-detail", body)
        self.assertEqual(self.read_json("machine.json"), {"spend.cap": 12})

    def test_a_reset_whose_log_fails_is_saved_with_the_warning(self):
        L.set("machine", "spend.cap", 10)
        with mock.patch.object(L, "_log", side_effect=OSError("private-detail")):
            status, body, _ = self.post({"key": "spend.cap", "layer": "machine", "unset": "1"})
        self.assertEqual(status, 200, body)
        self.assertIn('<p class="msg">Saved with an audit warning', body)
        self.assertNotIn("private-detail", body)
        stored = self.read_json("machine.json") if os.path.exists(self.state("machine.json")) else {}
        self.assertNotIn("spend.cap", stored)

    def test_an_edit_on_the_project_layer_uses_the_servers_project(self):
        status, _, _ = self.post({"key": "spend.cap", "value": "40", "layer": "project"})
        self.assertEqual(status, 200)
        self.assertEqual(self.read_json("project", "fm.json"), {"spend.cap": 40})

    def test_a_refused_edit_shows_the_reason_and_writes_nothing(self):
        status, body, _ = self.post({"key": "spend.cap", "value": "lots", "layer": "machine"})
        self.assertEqual(status, 422)
        self.assertIn("spend.cap", body)
        self.assertIn("bad", body)
        self.assertFalse(os.path.exists(self.state("machine.json")))

    def test_a_pinned_key_edit_is_refused_with_who_and_why(self):
        P.pin("spend.cap", 20, "org", org="acme", tighten="lower", who="boss", why="the cap holds")
        status, body, _ = self.post({"key": "spend.cap", "value": "50", "layer": "project"})
        self.assertEqual(status, 422)
        self.assertIn("boss", body)
        self.assertIn("the cap holds", body)
        self.assertFalse(os.path.exists(self.state("project", "fm.json")))

    def test_an_unknown_key_a_bad_layer_and_a_doubled_field_are_refused(self):
        self.assertEqual(self.post({"key": "no.such", "value": "1", "layer": "machine"})[0], 422)
        self.assertEqual(self.post({"key": "spend.cap", "value": "1", "layer": "galaxy"})[0], 422)
        self.assertEqual(self.post({"key": "spend.cap", "value": "1"})[0], 422, "a layer is named")
        self.assertFalse(os.path.exists(self.state("machine.json")))

    def test_the_reset_button_unsets_the_key_on_that_layer(self):
        L.set("machine", "spend.cap", 10)
        status, _, _ = self.post({"key": "spend.cap", "layer": "machine", "unset": "1"})
        self.assertEqual(status, 200)
        self.assertEqual(L.resolve("spend.cap").layer, "default")

    def test_the_project_layer_is_refused_when_the_server_has_no_project(self):
        self.shutdown()
        self.start(None)
        self.assertEqual(self.post({"key": "spend.cap", "value": "40", "layer": "project"})[0], 422)

    def test_the_edit_is_logged_as_the_page(self):
        self.post({"key": "spend.cap", "value": "12", "layer": "machine"})
        with open(self.state("log.jsonl"), encoding="utf-8") as fh:
            row = json.loads(fh.readline())
        self.assertEqual(row["who"], "settings page")

    def test_a_secret_value_is_never_in_the_html(self):
        token = "sk-" + "a" * 40
        os.makedirs(self.state(), exist_ok=True)
        with open(self.state("machine.json"), "w", encoding="utf-8") as fh:
            json.dump({"vault.key": token}, fh)  # planted by hand: the registry would have refused it
        body = self.get()[1]
        self.assertNotIn(token, body)
        self.assertIn("hidden", body)
        status, body, _ = self.post({"key": "vault.key", "value": token, "layer": "machine"})
        self.assertEqual(status, 422)
        self.assertNotIn(token, body, "a refusal never echoes the secret back")

    def test_private_reference_names_and_edit_controls_are_omitted(self):
        L.set("machine", "vault.key", "MY_VAULT_ENTRY")
        html = self.get()[1]
        self.assertNotIn("MY_VAULT_ENTRY", html)
        self.assertNotIn('<form ', html.split('id="k-vault.key"', 1)[1].split('</section>', 1)[0])

    def test_text_from_the_registry_is_escaped(self):
        self.reg.register(r.Knob(key="evil.one", type="int", default=1, doc="<script>alert(1)</script>", lo=0))
        body = self.get()[1]
        self.assertNotIn("<script>", body)
        self.assertIn("&lt;script&gt;", body)

    def test_an_unreadable_layer_file_is_said_on_its_key_not_a_crash(self):
        os.makedirs(self.state(), exist_ok=True)
        with open(self.state("machine.json"), "w", encoding="utf-8") as fh:
            fh.write("{broken")
        status, body, _ = self.get()
        self.assertEqual(status, 200)
        self.assertIn("cannot be read", body)
        self.assertIn("drive.on", body)


class RealCatalogue(Http, ForemanTestCase):
    def setUp(self):
        super().setUp()
        # loading the catalogue fills the module-wide adapter tables: restore them so no later test sees a real store
        for patcher in (mock.patch.dict(L.ADAPTERS), mock.patch.dict(L.PROJECT_ADAPTERS),
                        mock.patch.object(L, "_CATALOGUE_LOADED", [False])):
            patcher.start()
            self.addCleanup(patcher.stop)
        L._load_catalogue()

    def test_serve_passes_only_the_resolved_project_to_the_page(self):
        from sampo import core as c, cli
        from sampo.knobs import cli as config
        self.fm("init")
        project = c.find_project(self.repo).slug
        parser = cli.build_parser()
        with mock.patch.object(page, "run") as run:
            config.cmd(parser.parse_args(["config", "serve", "-p", project]))
            run.assert_called_once_with(project)
            with self.assertRaises(cli.UsageError):
                config.cmd(parser.parse_args(["config", "serve", "-p", project, "--json"]))
            run.assert_called_once_with(project)

    def test_page_requires_the_original_command_for_autonomy(self):
        from sampo import profile
        with mock.patch.object(profile, "set_standing_autonomy") as save:
            for layer in page.SHOWN_LAYERS:  # T-12773: neither a set nor a reset, at either layer the page has
                for change in ({"value": "full"}, {"unset": "1"}):
                    with self.subTest(layer=layer, change=change), mock.patch.object(page.L, "_change_locked") as write:
                        ok, _ = page.edit({"key": "autonomy.level", "layer": layer, **change}, None)
                        self.assertFalse(ok)
                        write.assert_not_called()
            save.assert_not_called()
        body = page.draw_page("fixture", "", False, None)
        card = body.split('id="k-autonomy.level"', 1)[1].split("</section>", 1)[0]
        self.assertNotIn("<form ", card)

    def test_machine_limit_has_only_its_native_store_as_an_edit_destination(self):
        self.fm("init")
        from sampo import core as c
        project = c.find_project(self.repo).slug
        body = page.draw_page("fixture", "", False, project)
        card = body.split('id="k-budget.day"', 1)[1].split("</section>", 1)[0]
        self.assertNotIn("<option>project</option>", card)
        self.assertFalse(page.edit({"key": "budget.day", "layer": "project", "value": "1"}, project)[0])
        self.assertTrue(page.edit({"key": "budget.day", "layer": "machine", "value": "1"}, project)[0])
        self.assertEqual(L.resolve("budget.day").value, 1)

    def test_every_key_the_catalogue_registers_is_on_the_page(self):
        self.assertTrue(r.all())
        self.start(None)
        body = self.get()[1]
        for knob in r.all():
            self.assertIn(knob.key, body)
