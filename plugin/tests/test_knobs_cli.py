"""Exercise the registered config verb against the test project's own stores."""
import contextlib
import copy
import io
import json
import os
from unittest import mock

from helpers import SampoTestCase, read_text
from sampo import core as c
from sampo.knobs import layers as L


class Config(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def config(self, *args):
        return self.fm_json("config", *args)

    def refused(self, *args):
        proc = self.fm("config", *args, check=False)
        self.assertNotEqual(proc.returncode, 0)
        self.assertNotIn("Traceback", proc.stderr)
        return proc.stderr

    def test_layers_explain_and_diff(self):
        self.assertEqual(self.config("diff"), [])
        self.assertTrue(all("default" in x and "layer" in x for x in self.config("list", "budget")))
        self.config("set", "budget.stop_percent", "60", "--layer", "project", "-p", self.p.slug)
        scope = ("--task", "T-42")
        self.config("set", "budget.stop_percent", "50", "--layer", "task", *scope)
        item = self.config("explain", "budget.stop_percent", *scope)
        self.assertEqual((item["value"], item["layer"], item["stored_only"]), (50, "task", True))
        self.assertEqual(item["layers"]["project"], 60)
        self.assertEqual([x["key"] for x in self.config("diff", *scope)], ["budget.stop_percent"])
        self.assertIn("stored only", self.fm("config", "get", "budget.stop_percent", *scope).stdout)
        self.config("unset", "budget.stop_percent", "--layer", "task", *scope)
        self.assertEqual(self.config("get", "budget.stop_percent", *scope)["value"], 60)

    def test_dry_run_and_scoped_batch_undo(self):
        scope = ("--layer", "task", "--task", "T-42")
        self.assertIn("frugal", self.config("presets"))
        preview = self.config("preset", "frugal", *scope, "--dry-run")
        self.assertTrue(preview["dry_run"])
        self.assertFalse(os.path.exists(L._config("task", "T-42.json")))
        self.assertEqual(self.config("history"), [])
        applied = self.config("preset", "frugal", *scope)
        self.assertEqual(applied["applied"], 4)
        rows = self.config("history", "--limit", "2")
        self.assertGreater(rows[0]["n"], rows[1]["n"])
        self.assertEqual(rows[0]["batch"], rows[1]["batch"])
        self.refused("undo", "--layer", "task", "--task", "T-41")
        self.refused("undo", *scope, "--dry-run")
        self.assertEqual(len(self.config("undo", *scope)), 4)
        self.assertEqual(self.config("diff", "--task", "T-42"), [])

    def test_a_looser_pin_typed_by_an_agent_is_refused(self):  # guard3-permissions
        self.config("pin", "budget.stop_percent", "40", "--layer", "machine", "--tighten", "lower", "--why", "a ceiling")
        proc = self.fm("config", "pin", "budget.stop_percent", "90", "--layer", "machine", "--tighten", "none", "--why", "faster",
                       check=False, env={"CLAUDECODE": "1"})
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("sampo config unpin budget.stop_percent", proc.stderr)
        self.assertEqual(self.config("get", "budget.stop_percent")["value"], 40)

    def test_a_looser_pin_from_a_confined_process_is_refused(self):  # one whose agent markers and claude parent are gone
        from sampo import automations, cli
        self.config("pin", "budget.stop_percent", "40", "--layer", "machine", "--tighten", "lower", "--why", "a ceiling")
        clean = {k: v for k, v in os.environ.items() if k not in automations.AGENT_ENV and not k.startswith("CLAUDE")}
        for lane, refused, value in (("T-0001", True, 40), (None, False, 90)):
            here = copy.copy(self.p)
            here.lane = lane
            with self.subTest(lane=lane), mock.patch.dict(os.environ, clean, clear=True), \
                    mock.patch.object(automations, "_claude_above", return_value=False), \
                    mock.patch.object(c, "find_project", return_value=here), \
                    mock.patch.object(c, "caller_is_lane", return_value=False), contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()) as err:
                got = cli.main(["config", "pin", "budget.stop_percent", "90", "--layer", "machine", "--tighten", "none", "--why", "w"])
                self.assertEqual(bool(got), refused, err.getvalue())
                self.assertEqual("sampo config unpin budget.stop_percent" in err.getvalue(), refused)
            self.assertEqual(self.config("get", "budget.stop_percent")["value"], value)

    def test_pin_refuses_a_narrower_layer_that_loosens_it_until_unpinned(self):  # T-10570
        self.config("pin", "budget.stop_percent", "40", "--layer", "machine", "--tighten", "higher", "--why", "a floor")
        self.refused("set", "budget.stop_percent", "30", "--layer", "project", "-p", self.p.slug)  # below the floor: refused
        self.config("set", "budget.stop_percent", "50", "--layer", "project", "-p", self.p.slug)  # above it: allowed
        self.refused("unpin", "budget.stop_percent", "--layer", "org")  # the pin sits on machine, not org
        self.assertEqual(self.config("unpin", "budget.stop_percent", "--layer", "machine")["unpinned"], True)
        self.config("set", "budget.stop_percent", "30", "--layer", "project", "-p", self.p.slug)  # no pin now: allowed
        self.refused("unpin", "budget.stop_percent", "--layer", "machine")  # nothing left to unpin

    def test_export_and_import_round_trip_through_the_cli(self):  # T-10571
        slug = self.p.slug
        self.config("set", "budget.stop_percent", "30", "--layer", "machine")  # lowering from the default: no grant
        code = self.fm("config", "export", "budget.stop_percent", "--layer", "machine").stdout.strip()
        self.assertTrue(code)
        before = self.config("get", "budget.stop_percent", "-p", slug)["value"]
        preview = self.config("import", code, "--layer", "project", "-p", slug, "--dry-run")
        self.assertTrue(preview["dry_run"])
        self.assertEqual(self.config("get", "budget.stop_percent", "-p", slug)["value"], before, "a dry run writes nothing")
        applied = self.config("import", code, "--layer", "project", "-p", slug)
        self.assertEqual(applied["applied"], 1, applied["rows"])
        self.assertEqual(self.config("get", "budget.stop_percent", "-p", slug)["value"], 30)
        self.refused("import", "not-a-share-code", "--layer", "project", "-p", slug)
        self.refused("export", "budget.run", "--layer", "project", "-p", slug)  # a key the layer does not set: nothing to share

    def test_refuse_implicit_layer_and_invalid_scope(self):
        self.refused("set", "budget.day", "1")
        self.refused("set", "budget.run", "2", "--layer", "machine", "--task", "T-42")
        self.refused("set", "budget.run", "2", "--layer", "project", "-p", "missing-fixture")
        self.refused("set", "risk.cap", "999", "--layer", "project")
        self.refused("preset", "full-auto", "--layer", "project")
        self.refused("set", "autonomy.level", "full", "--layer", "machine")
        self.refused("undo")
        self.assertEqual(self.config("history"), [])
        err = self.refused("set", "autonomy.level", "bad", "--layer", "task", "--task", "T-42")
        self.assertIn("standard", err)

    def test_autonomy_level_is_refused_at_the_org_and_task_layers_too(self):  # T-12773: `sampo autonomy` is its one writer
        for scope in (["--layer", "org", "--org", "acme"], ["--layer", "task", "--task", "T-42"]):
            with self.subTest(scope=scope):
                err = self.refused("set", "autonomy.level", "standard", *scope)
                self.assertIn("its own command", err)
                self.assertIn("autonomy", err)
                self.refused("unset", "autonomy.level", *scope)
        self.assertEqual(self.config("history"), [])

    def test_a_pin_of_autonomy_or_a_native_key_is_refused_like_a_set(self):  # F8 (T-10570): a pin is no way round `config set`
        from sampo.knobs import pins
        err = self.refused("pin", "autonomy.level", "full", "--layer", "machine", "--why", "faster")
        self.assertIn("its own command", err)
        self.assertEqual(pins._read(), {}, "the pin is not written")
        self.assertEqual(self.config("history"), [])

    def test_a_bad_project_argument_is_never_copied_into_a_settings_error(self):
        pasted = "private-fixture-name"
        err = self.refused("set", "budget.stop_percent", "50", "--layer", "project", "-p", pasted)
        self.assertIn("project", err)
        self.assertNotIn(pasted, err)
        self.assertEqual(self.config("history"), [])

    def test_check_rejects_unknown_keys_and_invalid_native_caps(self):
        from sampo import budget
        with open(budget._path("budget.json"), "w") as f:
            f.write('{"run": "broken-native-cap"}')
        err = self.refused("check")
        self.assertIn("budget.run", err)
        self.assertNotIn("broken-native-cap", err)
        with open(budget._path("budget.json"), "w") as f:
            f.write('{}')
        os.makedirs(L._config("task"), exist_ok=True)
        with open(L._config("task", "T-4.json"), "w") as f:
            f.write('{"unknown-private-key": 1}')
        self.assertNotIn("unknown-private-key", self.refused("check", "--task", "T-4"))

    def test_preview_reports_protected_controls_and_refuses_the_same_apply(self):
        args = ("preset", "full-auto", "--layer", "project")
        result = self.config(*args, "--dry-run")
        self.assertEqual(result["requires_native"], ["autonomy.level", "drive.on"])
        self.refused(*args)
        self.assertEqual(self.config("history"), [])

    def test_check_refuses_invalid_stored_values_and_hides_them(self):
        path = L._config("task", "T-43.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump({"budget.run": "invalid-private-text"}, f)
        for argv in (("get", "budget.run"), ("list",), ("explain", "budget.run"), ("check",)):
            err = self.refused(*argv, "--task", "T-43", "--json")
            self.assertNotIn("invalid-private-text", err)
        self.assertIn("invalid-private-text", read_text(path))

    def test_the_cli_shows_a_valid_reference_name_but_never_looks_it_up_or_exports_it(self):
        from argparse import Namespace
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest import mock
        from sampo import cli
        from sampo.knobs import cli as config, registry

        key, symbol = "fixture.ref", "SAMPO_FIXTURE_NAME"
        catalog = registry.Registry()
        catalog.register(registry.Knob(key, "secret_ref", "", "A fixture name"))
        self.enterContext(mock.patch.object(L, "REG", catalog))
        self.enterContext(mock.patch.dict(os.environ, {"FOREMAN_PROJECT": "", symbol: "private-fixture-data"}))
        self.enterContext(mock.patch.object(c, "find_project", return_value=None))

        def inspect(op):
            words = [key] if op in ("get", "explain") else []
            ns = Namespace(action=op, words=words, dry_run=False, layer=None, task=None, org=None,
                           why=None, project=None, limit=None, json=True)
            buf = StringIO()
            with redirect_stdout(buf):
                config.cmd(ns)
            self.assertNotIn("private-fixture-data", buf.getvalue())
            return json.loads(buf.getvalue())

        self.assertEqual(inspect("diff"), [])
        L.set("machine", key, symbol)
        self.assertEqual(inspect("get")["value"], symbol)
        self.assertEqual(inspect("list")[0]["value"], symbol)
        self.assertEqual(inspect("explain")["layers"], {"machine": symbol})
        self.assertEqual(inspect("diff")[0]["key"], key)
        self.assertNotIn(symbol, json.dumps(inspect("history")))
        with self.assertRaises(L.Refused):
            config._allow("machine", key)
        pasted = "whsec_" + "x" * 20
        with open(L._config("machine.json"), "w", encoding="utf-8") as f:
            json.dump({key: pasted}, f)
        for op in ("list", "get", "diff", "explain", "check"):
            with self.subTest(op=op), self.assertRaises(cli.UsageError) as err:
                inspect(op)
            self.assertNotIn(pasted, str(err.exception))

    def test_history_respects_filters_and_protects_undo(self):
        scope = ("--layer", "task", "--task", "T-8")
        self.config("set", "budget.day", "1", *scope, "--why", "small fixture")
        rows = self.config("history", "budget.day", *scope)
        self.assertEqual((rows[0]["value"], rows[0]["why"]), (1, "small fixture"))
        self.assertEqual(self.config("history", "--task", "T-9"), [])
        self.assertEqual(self.config("check", "--task", "T-8")["ok"], True)
        self.refused("undo", "--layer", "machine")
        self.assertEqual(self.config("undo", "budget.day", *scope)[0]["n"], rows[0]["n"])
