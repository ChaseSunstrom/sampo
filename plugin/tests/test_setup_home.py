"""T-5297. The only links SessionStart moves are Sampo's own. No installed home or service is needed."""
import json
import os
from pathlib import Path
from unittest import mock

import test_setup as T
from helpers import ForemanTestCase
from sampo import core as c
from sampo import doctor, setup


class Moved(T.SetupCase):
    def setUp(self):
        super().setUp()
        old = self.old = Path(self.fhome)
        self.new = old.with_name("sampo")
        old.rename(self.new)
        old.symlink_to("sampo")
        self.fhome = str(self.new)
        self.plugin = self.new / "plugin"
        self.bin = Path(self.home) / ".local/bin"
        self.bin.mkdir(parents=True)
        (self.plugin / "bin").mkdir()
        for name in ("fm", "sampo"):
            (self.plugin / "bin" / name).touch()
            (self.bin / name).symlink_to(old / "plugin/bin" / name)
        self.rules = old.parent / "rules"
        self.rules.mkdir()
        self.legacy, self.current = self.rules / "foreman.md", self.rules / "sampo.md"
        self.target = self.plugin / "rules/sampo.md"
        self.legacy.symlink_to(old / "plugin/rules/foreman.md")
        patch = mock.patch.dict(os.environ, HOME=self.home, FOREMAN_HOME="", FOREMAN_STATE="")
        patch.start()
        self.addCleanup(patch.stop)

    def test_old_home_in_live_links_replaced_once_including_when_plugin_runs_from_cache(self):
        self.assertEqual(c.foreman_home(), self.fhome)
        self.assertEqual(doctor.check_rules_symlink(str(self.plugin)).status, "PASS")
        made = setup.ensure_fm_links()
        setup.record_links(made)
        self.assertEqual(set(made), {str(self.bin / name) for name in ("fm", "sampo")})
        for name in ("fm", "sampo"):
            self.assertEqual((self.bin / name).readlink(), self.plugin / "bin" / name)
        self.assertEqual(self.current.readlink(), self.target)
        self.assertFalse(os.path.lexists(self.legacy))
        self.assertEqual(doctor.check_rules_symlink(str(self.plugin)).status, "PASS")
        self.assertEqual(setup.ensure_fm_links(), [])
        self.assertEqual(json.loads(Path(self.manifest_path()).read_text())["fm_links"],
                         {lk: os.readlink(lk) for lk in made})

    def test_a_failed_replacement_does_not_break_the_previous_working_link(self):
        command = self.bin / "fm"
        before = command.readlink()
        with mock.patch.object(os, "replace", side_effect=OSError("read only")):
            self.assertIsNone(setup._link_one(str(command), str(self.plugin / "bin" / "fm")))
        self.assertEqual(command.readlink(), before)
        self.assertTrue(command.exists())

    def test_old_target_in_a_new_name_and_duplicate_links(self):
        self.current.symlink_to(self.old / "plugin/rules/sampo.md")
        setup.ensure_fm_links()
        self.assertFalse(os.path.lexists(self.legacy))
        self.assertEqual(self.current.readlink(), self.target)

    def test_other_working_checkout_and_foreign_file_stay(self):
        other = Path(self.home) / "dev/sampo/plugin/bin/fm"
        other.parent.mkdir(parents=True)
        other.write_text("other")
        (self.bin / "fm").unlink()
        (self.bin / "fm").symlink_to(other)
        self.current.write_text("mine")
        setup.ensure_fm_links()
        self.assertEqual(self.current.read_text(), "mine")
        self.assertTrue(self.legacy.is_symlink())
        self.assertEqual((self.bin / "fm").readlink(), other)
        self.assertNotEqual(self.run_fm("install-user").returncode, 0)
        self.assertEqual(self.current.read_text(), "mine")
        self.assertTrue(self.legacy.is_symlink())

    def test_a_bare_plugin_install_never_adds_rules_and_an_unrelated_old_link_stays(self):
        self.legacy.unlink()
        setup.ensure_fm_links()
        self.assertFalse(os.path.lexists(self.current))
        other = Path(self.home) / "other.md"
        other.write_text("unrelated")
        self.legacy.symlink_to(other)
        setup.ensure_fm_links()
        self.assertEqual(self.legacy.readlink(), other)
        self.assertFalse(os.path.lexists(self.current))

    def test_dry_run_setup_and_uninstall_with_both_names(self):
        self.assertEqual(self.run_fm("install-user", "--dry-run").returncode, 0)
        self.assertTrue(self.legacy.is_symlink())
        self.assertFalse(os.path.lexists(self.current))
        self.assertEqual(self.run_fm("install-user").returncode, 0)
        self.assertFalse(os.path.lexists(self.legacy))
        self.assertEqual(self.current.readlink(), self.target)
        md = Path(self.claude_md).read_text()
        self.assertIn("~/.claude/sampo/MASTER.md", md)
        self.assertIn("~/.claude/rules/sampo.md", md)
        self.assertEqual(json.loads(Path(self.manifest_path()).read_text())["rules_symlink"], str(self.current))
        self.legacy.symlink_to(self.target)
        self.assertEqual(self.run_fm("uninstall-user").returncode, 0)
        self.assertFalse(any(os.path.lexists(link) for link in (self.legacy, self.current)))

    def test_uninstall_respects_replaced_links(self):
        self.assertEqual(self.run_fm("install-user").returncode, 0)
        self.current.unlink()
        self.current.write_text("keep")
        self.legacy.symlink_to(self.target)
        self.assertEqual(self.run_fm("uninstall-user").returncode, 0)
        self.assertFalse(os.path.lexists(self.legacy))
        self.assertEqual(self.current.read_text(), "keep")

    def test_pinned_home_in_the_block_is_read_at_install_time(self):
        custom = Path(self.home) / "custom location"
        custom.mkdir()
        with mock.patch.dict(os.environ, FOREMAN_HOME=str(custom)):
            self.legacy.unlink()
            plan = setup.plan_install(setup.paths())
            self.assertIn("~/custom location/MASTER.md", plan[5])
            self.assertIn("~/.claude/rules/sampo.md", plan[5])


class Notice(ForemanTestCase):
    def test_a_session_accepts_either_rule_name(self):
        self.fm("init")
        for name in ("foreman.md", "sampo.md"):
            home = Path(self.tmp) / ("fixture-" + name)
            rules = home / ".claude/rules"
            rules.mkdir(parents=True)
            (rules / name).touch()
            r = self.hook("SessionStart", {"source": "startup"}, env={"HOME": str(home), "FOREMAN_NO_LINK": "1"})
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("additionalContext", r.stdout)
            self.assertNotIn("sampo install-user", r.stdout)
