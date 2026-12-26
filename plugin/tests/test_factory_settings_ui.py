"""Organization settings over the real Factory API and in Chromium."""
from test_factory_config import ConfigCase, KEY
from test_factory_web import HubCase
from sampo.factory import config
from sampo.knobs import cat_project, layers

RUN_READS = ["plugin/web/factory/"]


class SettingsSchema(ConfigCase):
    def schema(self, token):
        return self.call("GET", f"/api/v1/orgs/{self.acme}/config/schema", token)

    def entry(self):
        status, data = self.schema(self.acme_token)
        self.assertEqual(status, 200, data)
        return next(k for k in data["entries"] if k["key"] == KEY)

    def test_catalogue_and_roles(self):
        status, data = self.schema(self.viewer_token)
        self.assertEqual(status, 200, data)
        self.assertEqual([k["key"] for k in data["entries"]], [k.key for k in layers.REG.all()])
        self.assertEqual(self.entry()["type"], "float")
        self.assertEqual(self.schema(self.beta_token)[0], 403)
        self.assertEqual(self.put(self.viewer_token, {"key": KEY, "value": 8,
                                                      "expected": self.entry()["revision"]})[0], 403)

    def test_review_save_undo_and_stale_retry(self):
        change = {"key": KEY, "expected": self.entry()["revision"], "value": 7.5}
        self.assertEqual(self.put(self.acme_token, change)[0], 200)
        saved = self.entry()
        self.assertEqual((saved["value"], saved["history"][0]["actor"]), (7.5, self.sam))
        self.assertEqual(saved["undo"], {"unset": True})
        undo = {"key": KEY, "expected": saved["revision"], **saved["undo"]}
        self.assertEqual(self.put(self.acme_token, undo)[0], 200)
        self.assertFalse(self.entry()["is_set"])
        self.assertEqual(self.entry()["undo"], {"value": 7.5})
        for stale in (change, undo):
            self.assertEqual(self.put(self.acme_token, stale)[0], 409)
        self.assertEqual(self.audit_actions(), ["config.set", "config.unset"])
        self.assertEqual(self.event_types(), ["config.changed"] * 2)

    def test_what_loosens_a_gate_is_an_owners_to_set(self):  # T-11205
        admin = self.token_for("Ad", "admin")
        by_key = {k["key"]: k for k in self.schema(admin)[1]["entries"]}
        owned = sorted(k for k, v in by_key.items() if v["owner"])
        self.assertEqual(owned, sorted(["autonomy.level", "budget.day", "budget.horizon", "budget.run", "budget.stop_percent",
                                        "drive.pace", "lanes.landing_gate", "risk.cap"] + [k.key for k in cat_project.KNOBS]))
        self.assertEqual([self.schema(t)[1]["owner"] for t in (admin, self.acme_token, self.viewer_token)], [False, True, False])
        for change in ({"key": "budget.day", "value": 900}, {"key": "risk.cap", "value": 90},
                       {"key": "project.sandbox", "value": False}):
            with self.subTest(key=change["key"]):
                status, got = self.put(admin, change)
                self.assertEqual((status, got.get("error", {}).get("code")), (403, "owner_only"))
                self.assertEqual(self.put(self.acme_token, change)[0], 200)
        self.assertEqual(self.put(admin, {"key": "cpu.goal", "value": 60})[0], 200, "any other setting is an admin's too")

    def test_demoted_admin_cannot_use_a_still_live_token_or_previous_review(self):
        token = self.token_for("Former admin", "admin")
        review = self.entry()["revision"]
        with self.store.tx() as db:
            db.execute("UPDATE members SET role='viewer' WHERE org_id=? AND name='Former admin'", (self.acme,))
        status, data = self.schema(token)
        self.assertEqual(status, 200)
        self.assertFalse(data["writable"])
        for extra in ({}, {"expected": review}):
            self.assertEqual(self.put(token, {"key": KEY, "value": 4, **extra})[0], 403)
        self.assertFalse(self.entry()["is_set"])
        self.assertFalse(self.event_types())

    def test_external_change_pin_and_history_limit(self):
        for i in range(12):
            self.put(self.acme_token, {"key": KEY, "value": i})
        reviewed = self.entry()
        self.assertEqual(len(reviewed["history"]), 10)
        config.StoreOrgProvider(self.store).write(self.acme, KEY, 17)
        self.assertIsNone(self.entry()["undo"])
        edit = {"key": KEY, "value": 2, "expected": reviewed["revision"]}
        self.assertEqual(self.put(self.acme_token, edit)[0], 409)
        self.put(self.acme_token, {"key": KEY, "pin": True, "why": "limit"})
        edit["expected"] = self.entry()["revision"]
        self.assertEqual(self.put(self.acme_token, edit)[0], 409)
        self.assertEqual(self.entry()["value"], 17)


class SettingsBrowser(HubCase):
    def open_settings(self, token):
        import json
        import os
        import time
        from helpers import headless_chrome
        from sampo import shot
        if os.environ.get("FOREMAN_CHROME") == "none":
            self.skipTest("browser checks disabled")
        b = shot.shared(headless_chrome(), (1280, 900), reduced=True)
        self.addCleanup(b.close)
        errors = []
        b.on["Runtime.exceptionThrown"] = lambda p: errors.append(p["exceptionDetails"]["text"])
        b.call("Runtime.enable", b.sid)
        shot.load(b, f"http://127.0.0.1:{self.port}/#/orgs/{self.acme}/settings")

        def ev(js):
            res = b.call("Runtime.evaluate", b.sid, expression=js, returnByValue=True)
            self.assertNotIn("exceptionDetails", res)
            return res["result"].get("value")

        def until(js):
            end = time.monotonic() + 10
            while not ev(js):
                if errors or time.monotonic() > end:
                    self.fail((js, errors, ev("document.body.innerText.slice(-400)")))
                b.wait("settings.check", 0.1)
            self.assertFalse(errors)

        ev("window.findEl = s => document.querySelector(s); void 0")
        until("!findEl('#signin').hidden")
        ev("findEl('#token').value=" + json.dumps(token) + ";findEl('#signin-go').click()")
        until("!!findEl('[data-setting]')")
        return b, ev, until


class SettingsPage(SettingsBrowser):
    def test_real_edit_preview_cancel_save_history_undo(self):
        b, ev, until = self.open_settings(self.acme_token)
        self.assertEqual(sorted(ev("Array.from(document.querySelectorAll('[data-setting]'), e=>e.dataset.setting)")),
                         [k.key for k in layers.REG.all()])
        for size in ((390, 844), (1280, 900)):
            for scheme in ("dark", "light"):
                b.emulate(size, 1, scheme=scheme, reduced=True)
                until(f"document.documentElement.dataset.scheme === '{scheme}'")
                self.assertTrue(ev("document.documentElement.scrollWidth <= innerWidth"))
        ev("""const search = findEl('.settings-search');
              search.value='budget.day'; search.dispatchEvent(new Event('input'));
              window.day = () => findEl('[data-setting="budget.day"]'); void 0""")
        self.assertEqual(ev("document.querySelectorAll('[data-setting]:not([hidden])').length"), 1)
        ev("day().querySelector('input').value='7.5'; day().querySelector('.review').click()")
        self.assertIn("7.5", ev("findEl('dialog[open]').innerText"))
        ev("findEl('dialog[open] .cancel').click()")
        provider = config.StoreOrgProvider(self.store)
        self.assertEqual(provider.read(self.acme), {})
        ev("day().querySelector('.review').click(); findEl('dialog[open] .confirm').click()")
        until("!!day()?.querySelector('.undo')")
        self.assertEqual(provider.read(self.acme), {KEY: 7.5})
        self.assertIn("7.5", ev("day().querySelector('details').textContent"))
        ev("day().querySelector('.undo').click(); findEl('dialog[open] .confirm').click()")
        until("day()?.querySelector('input').value !== '7.5' && !findEl('dialog[open]')")
        self.assertEqual(provider.read(self.acme), {})

    def test_a_text_setting_takes_text(self):  # T-10565: each builder tier's model was a number field
        _, ev, until = self.open_settings(self.acme_token)
        ev("window.row = () => findEl('[data-setting=\"route.run_s\"]'); row().querySelector('input').value='haiku'; row().querySelector('.review').click()")
        self.assertIn('"haiku"', ev("findEl('dialog[open]').innerText"))
        ev("findEl('dialog[open] .confirm').click()")
        until("!!row()?.querySelector('.undo')")
        self.assertEqual(config.StoreOrgProvider(self.store).read(self.acme), {"route.run_s": "haiku"})

    def test_viewer_has_no_edit_controls(self):
        from sampo.factory import authn, authz
        owner = authz.authenticate(self.store, "Bearer " + self.acme_token)
        token = authz.issue(self.store, owner, self.acme_member, ["orgs:read", "config:read"], 3600,
                            self.acme, members=authn.Members(self.store))
        _, ev, _ = self.open_settings(token)
        self.assertFalse(ev("!!findEl('[data-setting] button')"))
