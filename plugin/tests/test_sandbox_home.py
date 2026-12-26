"""T-5291. The shared fixture confines the setup and model writers before they run."""
import json
import os

from helpers import ForemanTestCase, read_text
from sampo import modelup, setup


class SandboxHome(ForemanTestCase):
    def setUp(self):
        super().setUp()
        paths = setup.paths()
        for key in ("settings", "claude_md", "rules_link", "rules_old", "fm_link", "sampo_link"):
            self.assertEqual(os.path.commonpath([self.tmp, os.path.realpath(paths[key])]), self.tmp, key)
        self.settings = paths["settings"]
        self.codex = os.path.join(os.path.expanduser("~"), ".codex")
        self.assertEqual(os.path.commonpath([self.tmp, os.path.realpath(self.codex)]), self.tmp)
        self.assertEqual(os.path.commonpath([self.tmp, os.path.realpath(modelup._cfg_path())]), self.tmp)
        self.config = os.path.join(self.codex, "config.toml")
        os.makedirs(os.path.dirname(self.settings), exist_ok=True)
        os.makedirs(self.codex, exist_ok=True)
        with open(self.settings, "w") as stream:
            json.dump({"model": "default", "keep": True}, stream)
        with open(self.config, "w") as stream:
            stream.write('model = "old"\n[other]\nmodel = "keep"\n')
        with open(os.path.join(self.codex, "models_cache.json"), "w") as stream:
            json.dump({"models": [{"slug": "fixture-model", "priority": 1}]}, stream)

    def assert_updated(self):
        self.assertEqual(json.loads(read_text(self.settings))["model"], "best")
        self.assertTrue(json.loads(read_text(self.settings))["keep"])
        self.assertEqual(read_text(self.config), 'model = "fixture-model"\n[other]\nmodel = "keep"\n')

    def test_cli_writes_the_fixtures_settings_and_cache_selection(self):
        self.fm("models", "newest", "on")
        self.assert_updated()

    def test_in_process_model_update_is_confined_and_idempotent(self):
        self.assertEqual(modelup.codex_newest(), "old -> fixture-model")
        self.assertTrue(setup.fix_model())
        self.assert_updated()
        self.assertFalse(setup.fix_model())

    def test_disabled_updates_leave_both_configurations_alone(self):
        modelup.set_newest(False)
        self.assertFalse(setup.fix_model())
        self.assertIn('"default"', read_text(self.settings))
        self.assertIn('"old"', read_text(self.config))

    def test_a_pinned_model_is_preserved_in_the_fixture_on_newest(self):
        modelup.set_pin("old", codex=True)
        self.fm("models", "newest", "on")
        self.assertEqual(json.loads(read_text(self.settings))["model"], "best")
        self.assertIn('"old"', read_text(self.config))
