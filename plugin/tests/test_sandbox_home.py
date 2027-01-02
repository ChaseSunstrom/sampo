"""T-5291. The shared fixture confines the setup and model writers before they run."""
import json
import os

from helpers import ForemanTestCase, read_text
from sampo import core as c
from sampo import modelup, serve, setup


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


class SessionTierGrants(ForemanTestCase):  # T-14216: a worker's own sandbox takes the cache folders, less what a job's do
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.home_dir = os.path.realpath(os.path.expanduser("~"))
        self.assertEqual(os.path.commonpath([self.tmp, self.home_dir]), self.tmp)

    def at(self, name):
        return os.path.join(self.home_dir, name)

    def put(self, *names):
        for x in names:
            os.makedirs(os.path.dirname(self.at(x)), exist_ok=True)
            with open(self.at(x), "w") as f:
                f.write("x")

    def test_the_places_a_job_does_not_write_are_denied_to_a_worker(self):
        self.put(".cache/zsh/zcompdump", ".cache/uv.toml", ".cache/claude-ops/night/run.sh", ".cache/huggingface/hub",
                 ".cache/pip/x", ".gradle/gradle.properties", ".m2/settings.xml", ".claude.json")
        fs = serve._sandbox(self.p)["filesystem"]
        for x in (".cache/zsh", ".cache/uv.toml", ".cache/claude-ops", ".cache/huggingface"):
            self.assertIn(self.at(x), fs["denyWrite"], x)
        self.assertNotIn(self.at(".cache/pip"), fs["denyWrite"])  # a plain cache stays writable
        self.assertNotIn(self.at(".cache/CLAUDE.md"), fs["denyWrite"])  # not there: no stand-in is made in the user's home
        for x in (".gradle", ".m2", ".claude.json"):
            self.assertNotIn(self.at(x), fs["allowWrite"], x)
        self.assertNotIn(self.home_dir, fs["allowWrite"])

    def test_a_tree_inside_such_a_place_stays_writable_and_the_rest_of_it_is_denied(self):
        self.put(".cache/claude-ops/night/run.sh", ".cache/claude-ops/w/other.sh", ".cache/claude-ops/w/lane/made.txt")
        tree = self.at(".cache/claude-ops/w/lane")
        deny = serve._sandbox_denied(self.p, "", tree)
        for x in (".cache/claude-ops/night", ".cache/claude-ops/w/other.sh"):
            self.assertIn(self.at(x), deny, x)
        self.assertEqual([d for d in deny if tree == d or tree.startswith(d + os.sep)], [])

    def test_a_linked_cache_folder_keeps_its_denies(self):  # ~/.cache on another disk, a token folder in it a link out
        self.put("disk/cache/uv.toml", "disk/token/hub")
        os.symlink(self.at("disk/cache"), self.at(".cache"))
        os.symlink(self.at("disk/token"), self.at("disk/cache/huggingface"))
        deny = serve._sandbox_denied(self.p, "")
        for x in ("disk/cache/uv.toml", "disk/cache/huggingface", "disk/token"):
            self.assertIn(self.at(x), deny, x)

    def test_a_link_is_denied_by_its_name_and_where_it_leads(self):  # a deny that leaves a link out leaves it writable
        self.put(".cache/dots/zsh/rc", ".cache/kept/run.sh", ".cache/claude-ops/w/lane/made.txt")
        os.symlink(self.at(".cache/dots/zsh"), self.at(".cache/zsh"))
        os.symlink(self.at(".cache/kept"), self.at(".cache/claude-ops/night"))  # beside the tree: opened entry by entry
        os.symlink(self.home_dir, self.at(".cache/claude-ops/w/up"))  # leads above the tree: not walked, not denied
        deny = serve._sandbox_denied(self.p, "", self.at(".cache/claude-ops/w/lane"))
        for x in (".cache/zsh", ".cache/dots/zsh", ".cache/claude-ops/night", ".cache/kept"):
            self.assertIn(self.at(x), deny, x)
        for x in (".cache/claude-ops/w/up", ".cache/pip"):
            self.assertNotIn(self.at(x), deny, x)
        self.assertNotIn(self.home_dir, deny)
