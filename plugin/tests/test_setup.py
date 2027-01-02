"""fm install-user / uninstall-user on a fake HOME: merge, idempotence, exact reversal, dry run."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import FM, ForemanTestCase, read_text, read_json, unfenced_path
from sampo import core as c

from sampo import setup

ORIGINAL = {
    "permissions": {"defaultMode": "bypassPermissions", "deny": ["Bash(sudo *)"]},
    "statusLine": {"type": "command", "command": "$HOME/.claude/hooks/statusline-ratelimits.sh", "padding": 1},
    "env": {"KEEP": "1"},
    "theme": "dark",
}


class CompactOutputModes(unittest.TestCase):  # T-14961: a path with a space stays one word; status reads the hook's state
    def test_quoted_and_legacy_unquoted_on_entries_both_count_as_on(self):
        with mock.patch.object(setup, "_compact_cmd", return_value="/opt/my sampo/hooks/compact"):
            self.assertEqual(setup._compact_mode({"command": "'/opt/my sampo/hooks/compact'"}), "on")
            self.assertEqual(setup._compact_mode({"command": "/opt/my sampo/hooks/compact"}), "on")
            self.assertEqual(setup._compact_mode({"command": "'/opt/my sampo/hooks/compact' --shadow"}), "shadow")

    def test_status_total_reads_the_state_the_hook_writes_to(self):
        import json as _json
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            os.makedirs(os.path.join(t, "outputs"))
            with open(os.path.join(t, "outputs", "shadow.jsonl"), "w") as f:
                f.write(_json.dumps({"cmd_family": "pytest", "saved_chars": 1234}) + "\n")
            with mock.patch.dict(os.environ, {"SAMPO_STATE": t}):
                self.assertIn("would have cut 1,234 characters", setup._shadow_total())


class DebuggerReconSearchFallback(unittest.TestCase):
    def test_read_only_agents_use_supplied_paths_if_search_is_missing(self):
        from helpers import PLUGIN
        for name in ("debugger", "recon", "reviewer", "scout"):
            with self.subTest(agent=name):
                agent = read_text(os.path.join(PLUGIN, "agents", name + ".md"))
                _, header, body = agent.split("---", 2)
                tools = next(line for line in header.splitlines() if line.startswith("tools: "))[7:].split(", ")
                # T-15049: card_call runs read cards only, each in a jail with no network and no write (callcards)
                self.assertEqual(set(tools) - {"WebFetch", "WebSearch"}, {"Read", "Grep", "Glob", "mcp__plugin_sampo_sampo__card_call"})
                self.assertIn("If Grep or Glob is unavailable", body)
                self.assertIn("use Read on the named paths", body)
                self.assertIn("search incomplete", body)


class FmLink(unittest.TestCase):  # T-1333
    def test_the_link_is_made_or_repaired_only_when_it_is_foremans(self):
        import shutil
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        link = os.path.join(d, "bin", "fm")

        def plugin(name):
            path = os.path.join(d, name, "plugin", "bin", "fm")
            os.makedirs(os.path.dirname(path))
            with open(path, "w") as f:
                f.write("#!/bin/sh\n")
            return path
        target, other = plugin("foreman"), plugin("foreman-dev")
        self.assertEqual(setup.ensure_fm_link(link, target), link, "absent: made, its folder too")
        self.assertEqual(os.readlink(link), target)
        self.assertIsNone(setup.ensure_fm_link(link, target), "already right")
        os.remove(link)
        os.symlink(other, link)
        self.assertIsNone(setup.ensure_fm_link(link, target), "a working Foreman link to another checkout stays")
        os.remove(link)
        os.symlink(os.path.join(d, "cache", "foreman", "0.9.1", "plugin", "bin", "fm"), link)
        self.assertEqual(setup.ensure_fm_link(link, target), link, "a Foreman link whose version is gone: re-pointed")
        self.assertEqual(os.readlink(link), target)
        os.remove(link)
        os.symlink("/nonexistent/other-tool/bin/fm", link)
        self.assertIsNone(setup.ensure_fm_link(link, target), "someone else's broken link stays")
        os.remove(link)
        with open(link, "w") as f:
            f.write("#!/bin/sh\n")
        self.assertIsNone(setup.ensure_fm_link(link, target), "a file stays")


class SessionLink(ForemanTestCase):  # T-1333
    def test_session_start_makes_the_link_unless_told_not_to(self):
        link = os.path.join(self.tmp, ".local", "bin", "fm")
        self.hook("SessionStart", {"source": "startup"}, env={"HOME": self.tmp})
        self.assertFalse(os.path.lexists(link), "FOREMAN_NO_LINK (every test) keeps it from the home")
        self.hook("SessionStart", {"source": "startup"}, env={"HOME": self.tmp, "FOREMAN_NO_LINK": ""})
        self.assertTrue(os.path.islink(link))
        self.assertTrue(os.readlink(link).endswith(os.path.join("plugin", "bin", "fm")))
        self.assertTrue(os.readlink(os.path.join(os.path.dirname(link), "sampo")).endswith(  # T-4841
            os.path.join("plugin", "bin", "sampo")), "sampo is on PATH beside it")

    def test_fm_link_event_names_each_link_with_its_own_target(self):  # T-4841 review
        self.fm("init")
        self.hook("SessionStart", {"source": "startup"}, env={"HOME": self.tmp, "FOREMAN_NO_LINK": ""})
        with mock.patch.dict(os.environ, {"FOREMAN_HOME": self.home}):
            p = c.find_project(self.repo)
            made = {e["data"]["link"]: e["data"]["target"] for e in c.ledger_events(p, ("fm_link",))}
        link = os.path.join(self.tmp, ".local", "bin")
        self.assertEqual(sorted(made), [os.path.join(link, "fm"), os.path.join(link, "sampo")])
        for name in ("fm", "sampo"):
            self.assertEqual(os.path.basename(made[os.path.join(link, name)]), name, "its own target, not fm's")

    def test_path_session_start_records_each_link_it_made_in_the_manifest(self):  # T-4867
        self.hook("SessionStart", {"source": "startup"}, env={"HOME": self.tmp, "FOREMAN_NO_LINK": ""})
        link = os.path.join(self.tmp, ".local", "bin")
        with mock.patch.dict(os.environ, {"FOREMAN_HOME": self.home}):
            recorded = read_json(os.path.join(c.state_dir(), "install-manifest.json")).get("fm_links")
        self.assertEqual(recorded, {os.path.join(link, name): os.readlink(os.path.join(link, name))
                                    for name in ("fm", "sampo")}, "exactly the links it made, each with its target")


def _isolate_installer(case):
    # An explicit state path wins over a temporary HOME, even for an uninstall.
    # Keep the reset local so tests can still select a state directory deliberately.
    # run.py removes operator switches. Each throwaway home would otherwise start a new
    # writer index rebuild on install-user, outliving the temporary directory.
    env = case.enterContext(mock.patch.dict(os.environ, FOREMAN_STATE_FALLBACK="0", FOREMAN_NO_BACKGROUND="1"))
    for key in ("FOREMAN_STATE", "SAMPO_STATE", "FOREMAN_HOME", "SAMPO_HOME", "CLAUDE_CONFIG_DIR"):
        env.pop(key, None)


class SetupCase(unittest.TestCase):
    # The installer runs inside this fixture's default checkout. setup.BLOCK
    # was computed at import for the runner's own (possibly custom) checkout.
    current_block = ("<!-- foreman:begin -->\n# Sampo\nSampo is installed. Operating rules: ~/.claude/rules/sampo.md. "
                     "System map: ~/.claude/foreman/MASTER.md.\n<!-- foreman:end -->\n")

    def setUp(self):
        _isolate_installer(self)
        self._tmp = tempfile.TemporaryDirectory()
        self.home = os.path.realpath(self._tmp.name)
        self.fhome = os.path.join(self.home, ".claude", "foreman")
        os.makedirs(os.path.join(self.fhome, "plugin", "rules"))
        with open(os.path.join(self.fhome, "plugin", "rules", "sampo.md"), "w") as f:  # T-5048
            f.write("# Foreman operating rules\n")
        os.symlink("sampo.md", os.path.join(self.fhome, "plugin", "rules", "foreman.md"))
        self.settings = os.path.join(self.home, ".claude", "settings.json")
        with open(self.settings, "w") as f:
            json.dump(ORIGINAL, f, indent=2)
        self.claude_md = os.path.join(self.home, ".claude", "CLAUDE.md")
        with open(self.claude_md, "w") as f:
            f.write("# graphify\n- keep me\n")

    def tearDown(self):
        self._tmp.cleanup()

    def run_fm(self, *args):
        env = dict(os.environ, HOME=self.home, FOREMAN_HOME=self.fhome)
        return subprocess.run([sys.executable, FM, *args], capture_output=True, text=True, env=env, timeout=30)

    def load(self):
        with open(self.settings) as f:
            return json.load(f)

    def manifest_path(self):
        return os.path.join(self.fhome, "state", "install-manifest.json")


class Install(SetupCase):
    OLD_RM = ["Bash(rm -rf /)", "Bash(rm -rf /*)", "Bash(rm -rf ~)", "Bash(rm -rf ~/)", "Bash(rm -rf ~/*)",
              "Bash(rm -rf $HOME)", "Bash(rm -rf $HOME/*)", "Bash(rm -fr /)", "Bash(rm -fr ~)"]

    def test_an_earlier_installs_200k_env_and_120k_window_are_raised_to_the_lead_window(self):
        # T-10931: the 120k (T-6125) and 200k (T-1796) an earlier install wrote are Sampo's own, so an update raises them
        with open(self.settings, "w") as f:
            json.dump({"autoCompactWindow": 120000, "env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "200k"}}, f)
        p = self.run_fm("install-user")
        self.assertEqual(p.returncode, 0, p.stderr)
        s = self.load()
        self.assertEqual(s["autoCompactWindow"], setup.LEAD_WINDOW_SET)  # T-12650: 1M, x 75% = the 750K point
        self.assertEqual(s["env"]["CLAUDE_CODE_AUTO_COMPACT_WINDOW"], "1M")

    def test_no_rm_rule_is_installed_and_an_old_install_is_pruned(self):
        # T-3704: CC reads "*" in a rule as a wildcard and asks (bypass-immune) when a deny rule's text sits in a command
        # it can't parse simply, so "Bash(rm -rf /*)" made every `rm -rf /abs/path` prompt
        self.assertFalse([r for r in setup.DENY_RULES if "rm " in r])
        p = self.run_fm("install-user")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse([r for r in self.load()["permissions"]["deny"] if "rm " in r])
        # an old install: our rm rules in deny_added, plus the user's own rm rule
        s = self.load()
        s["permissions"]["deny"] += self.OLD_RM + ["Bash(rm -rf /data)"]
        with open(self.settings, "w") as f:
            json.dump(s, f)
        m = read_json(self.manifest_path())
        m["deny_added"] += self.OLD_RM
        with open(self.manifest_path(), "w") as f:
            json.dump(m, f)
        self.assertEqual(self.run_fm("install-user").returncode, 0)
        deny = self.load()["permissions"]["deny"]
        self.assertIn("Bash(rm -rf /data)", deny)
        self.assertIn("Bash(sudo *)", deny)
        self.assertEqual([r for r in deny if "rm " in r], ["Bash(rm -rf /data)"])
        self.assertFalse(set(self.OLD_RM) & set(read_json(self.manifest_path())["deny_added"]))
        from sampo import doctor
        self.assertEqual(doctor.check_deny_rules(self.load(), read_json(self.manifest_path())).status, "PASS")

    def test_install_wires_everything_and_records_originals(self):
        p = self.run_fm("install-user")
        self.assertEqual(p.returncode, 0, p.stderr)
        s = self.load()
        self.assertEqual(s["statusLine"]["command"], os.path.join(self.fhome, "plugin", "hooks", "statusline"))
        self.assertEqual(s["statusLine"]["padding"], 1)
        for rule in setup.DENY_RULES:
            self.assertIn(rule, s["permissions"]["deny"])
        self.assertIn("Bash(sudo *)", s["permissions"]["deny"])
        self.assertEqual(s["env"]["KEEP"], "1")
        self.assertEqual(s["env"]["CLAUDE_CODE_STOP_HOOK_BLOCK_CAP"], setup.STOP_CAP)
        self.assertEqual(s["env"]["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"], "75", "compact earlier: Foreman state makes it cheap")
        self.assertEqual(s["env"]["CLAUDE_CODE_AUTO_COMPACT_WINDOW"], "1M", "T-12650: 1M x 75% = the lead's 750K point")
        self.assertEqual(s["env"]["CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR"], "1",
                         "T-15700: a lead that steps into a nested worktree is back in its checkout at the next command")
        self.assertNotIn("CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES", s["env"], "T-10925: the user's own sessions keep their summaries; only Sampo's workers turn them off")
        self.assertEqual((s["theme"], s["permissions"]["defaultMode"]), ("dark", "bypassPermissions"))
        md = read_text(self.claude_md)
        self.assertTrue(md.startswith("# graphify\n- keep me\n"))
        self.assertIn("<!-- foreman:begin -->", md)
        self.assertIn("~/.claude/rules/sampo.md", md)
        self.assertIn("~/.claude/foreman/MASTER.md", md)
        link = os.path.join(self.home, ".claude", "rules", "sampo.md")
        self.assertEqual(os.path.realpath(link), os.path.join(self.fhome, "plugin", "rules", "sampo.md"))
        m = read_json(self.manifest_path())
        self.assertEqual(m["statusLine_original"], ORIGINAL["statusLine"])
        self.assertTrue(m["statusline_hud"])
        self.assertTrue(any(b.startswith("settings.json.") for b in os.listdir(os.path.join(self.fhome, "backups"))))

    def test_install_sets_core_fsync_on_sampos_repo_but_not_on_a_dry_run(self):
        # T-3727: a crash must not leave empty git objects; temp repo only
        subprocess.run(["git", "init", "-q", self.fhome], check=True)
        get = lambda: subprocess.run(["git", "-C", self.fhome, "config", "--local", "--get", "core.fsync"],  # noqa: E731
                                     capture_output=True, text=True).stdout.strip()
        self.assertEqual(self.run_fm("install-user", "--dry-run").returncode, 0)
        self.assertEqual(get(), "")
        p = self.run_fm("install-user")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(get(), "objects,reference,index")
        self.assertEqual(self.run_fm("install-user").returncode, 0, "a second run changes nothing")
        self.assertEqual(get(), "objects,reference,index")

    def test_install_no_longer_sets_the_output_style_and_takes_back_its_own(self):
        # T-1279: the rules carry the reply format; the style's per-turn reminder cost 2.7% of the context
        self.run_fm("install-user")
        self.assertNotIn("outputStyle", self.load())
        self.assertNotIn("outputStyle_set", read_json(self.manifest_path()))
        # an older install set it and recorded that
        s = self.load()
        s["outputStyle"] = setup.OUTPUT_STYLE
        with open(self.settings, "w") as f:
            json.dump(s, f)
        m = read_json(self.manifest_path())
        m["outputStyle_set"] = True
        with open(self.manifest_path(), "w") as f:
            json.dump(m, f)
        out = self.run_fm("install-user").stdout
        self.assertNotIn("outputStyle", self.load())
        self.assertIn("rules", out)
        self.assertNotIn("outputStyle_set", read_json(self.manifest_path()))
        # T-2946: the style's older id, stored by an install before the rename, is taken back the same way
        with open(self.settings, "w") as f:
            json.dump(dict(ORIGINAL, outputStyle="foreman:Foreman"), f)
        m["outputStyle_set"] = True
        with open(self.manifest_path(), "w") as f:
            json.dump(m, f)
        self.run_fm("install-user")
        self.assertNotIn("outputStyle", self.load())
        # a style the user chose is never touched, even Foreman's when Foreman did not set it
        for style in ("Concise", setup.OUTPUT_STYLE):
            with open(self.settings, "w") as f:
                json.dump(dict(ORIGINAL, outputStyle=style), f)
            self.run_fm("install-user")
            self.assertEqual(self.load()["outputStyle"], style)
            self.run_fm("uninstall-user")
            self.assertEqual(self.load()["outputStyle"], style)

    def test_an_outdated_block_is_rewritten_and_nothing_around_it_moves(self):  # T-3506
        old = "<!-- foreman:begin -->\n# Foreman\nForeman is installed. Operating rules: x.\n<!-- foreman:end -->"
        for tail in ("\n# after\n", "\r\n# after", "\n", ""):  # the bytes after the end marker stay as they were
            with self.subTest(tail=tail):
                with open(self.claude_md, "w", newline="") as f:
                    f.write("# before\r\n\n" + old + tail)
                self.run_fm("install-user")
                with open(self.claude_md, newline="") as f:
                    self.assertEqual(f.read(), "# before\r\n\n" + self.current_block.rstrip("\n") + tail)
                self.run_fm("uninstall-user")

    def test_a_current_block_is_left_byte_for_byte_and_an_unclosed_one_is_not_touched(self):  # T-3506
        for body in ("# a\n" + self.current_block + "# b\n", "# a\n<!-- foreman:begin -->\nmine, never closed\n"):
            with self.subTest(body=body):
                with open(self.claude_md, "w", newline="") as f:
                    f.write(body)
                self.run_fm("install-user")
                with open(self.claude_md, newline="") as f:
                    self.assertEqual(f.read(), body)
                self.run_fm("uninstall-user")

    def test_uninstall_on_a_bare_home_leaves_no_shell_behind(self):
        # T-0851 (newcomer walkthrough): settings.json was left as {}, an empty rules/ dir stayed, and the report read
        # "permissions.defaultMode = None"
        os.remove(self.settings)
        os.remove(self.claude_md)
        with open(self.settings, "w") as f:
            f.write("{}\n")  # what `claude plugin install` leaves before Foreman's wiring runs
        self.run_fm("install-user")
        out = self.run_fm("uninstall-user").stdout
        self.assertNotIn("None", out)
        self.assertFalse(os.path.exists(self.settings), "an empty settings.json goes")
        self.assertFalse(os.path.isdir(os.path.join(self.home, ".claude", "rules")), "an empty rules/ goes")

    def test_fm_works_from_a_plain_shell(self):
        # T-0853 (newcomer walkthrough): every doc says "run fm …", but fm was on PATH only inside Claude Code
        link = os.path.join(self.home, ".local", "bin", "fm")
        self.run_fm("install-user")
        self.assertEqual(os.path.realpath(link), os.path.realpath(os.path.join(self.fhome, "plugin", "bin", "fm")))
        self.run_fm("uninstall-user")
        self.assertFalse(os.path.lexists(link))
        with open(link, "w") as f:
            f.write("#!/bin/sh\necho mine\n")  # someone else's fm
        self.run_fm("install-user")
        with open(link) as f:
            self.assertIn("mine", f.read(), "a command of the same name that isn't Foreman's stays")

    def test_builder_worktrees_start_from_head(self):
        # T-0803: worktree.baseRef 'fresh' (the default) made both builder lanes start from origin/main, days behind
        self.run_fm("install-user")
        self.assertEqual(self.load()["worktree"], {"baseRef": "head"})
        self.run_fm("uninstall-user")
        self.assertNotIn("worktree", self.load())
        with open(self.settings, "w") as f:
            json.dump(dict(ORIGINAL, worktree={"baseRef": "fresh", "symlinkDirectories": ["node_modules"]}), f)
        self.run_fm("install-user")
        self.assertEqual(self.load()["worktree"]["baseRef"], "fresh", "the user's own choice stays")
        self.run_fm("uninstall-user")
        self.assertEqual(self.load()["worktree"], {"baseRef": "fresh", "symlinkDirectories": ["node_modules"]})

    def test_compact_output_is_a_user_hook_only_while_on(self):
        # T-0783: off costs nothing (no hook at all); on adds one PostToolUse Bash hook; uninstall takes it away
        hooks = lambda: [h for g in (self.load().get("hooks") or {}).get("PostToolUse", []) for h in g["hooks"]
                         if h.get("command", "").endswith("/hooks/compact")]
        self.run_fm("install-user")
        self.assertEqual(hooks(), [])
        self.assertEqual(self.run_fm("compact-output", "on").returncode, 0)
        self.assertEqual(len(hooks()), 1)
        self.run_fm("compact-output", "on")
        self.assertEqual(len(hooks()), 1, "on twice adds it once")
        self.assertIn("on", self.run_fm("compact-output").stdout)
        s = self.load()  # T-6945: one turned on when it was a hook for Bash only takes the other tools at the next `on`
        group, = [g for g in s["hooks"]["PostToolUse"] if any(h in hooks() for h in g["hooks"])]
        tools, group["matcher"] = group["matcher"], "Bash"
        with open(self.settings, "w") as f:
            json.dump(s, f)
        self.assertIn("adds Grep and MCP", self.run_fm("compact-output").stdout)
        self.run_fm("compact-output", "on")
        self.assertEqual([g["matcher"] for g in self.load()["hooks"]["PostToolUse"] if any(h in hooks() for h in g["hooks"])],
                         [tools])
        self.assertRegex("Grep", f"^(?:{tools})$")
        self.run_fm("compact-output", "off")
        self.assertEqual(hooks(), [])
        self.assertNotIn("hooks", self.load(), "an emptied hooks object goes too")
        self.run_fm("compact-output", "on")
        self.run_fm("uninstall-user")
        self.assertEqual(hooks(), [])

    def test_second_install_is_a_noop(self):
        self.run_fm("install-user")
        s1, md1, m1 = self.load(), read_text(self.claude_md), read_text(self.manifest_path())
        p = self.run_fm("install-user")
        self.assertEqual(p.returncode, 0)
        self.assertEqual((self.load(), read_text(self.claude_md)), (s1, md1))
        self.assertEqual(read_text(self.manifest_path()), m1)
        self.assertIn("already", p.stdout)

    def with_sampo(self):
        """A plugin/bin with both commands in the fake Sampo home; the two links' paths."""
        folder = os.path.join(self.fhome, "plugin", "bin")
        os.makedirs(folder, exist_ok=True)
        for name in ("fm", "sampo"):
            with open(os.path.join(folder, name), "w") as f:
                f.write("#!/bin/sh\n")
        return [os.path.join(self.home, ".local", "bin", name) for name in ("fm", "sampo")], folder

    def test_path_install_links_sampo_and_uninstall_takes_it_away_again(self):  # T-4841 review: every change undone
        (fm, sampo), folder = self.with_sampo()
        self.assertIn(sampo, self.run_fm("install-user", "--dry-run").stdout, "the plan names the sampo link")
        self.assertFalse(os.path.lexists(sampo), "a dry run makes nothing")
        self.run_fm("install-user")
        self.assertEqual(os.path.realpath(sampo), os.path.realpath(os.path.join(folder, "sampo")))
        out = self.run_fm("uninstall-user", "--dry-run").stdout
        self.assertIn(f"{sampo} removed", out, "the uninstall plan names it")
        self.assertTrue(os.path.islink(sampo), "a dry run removes nothing")
        self.run_fm("uninstall-user")
        self.assertFalse(os.path.lexists(sampo), "ours goes")
        self.assertFalse(os.path.lexists(fm))

    def test_install_records_the_fm_link_in_the_manifest_with_its_target(self):  # T-4964: uninstall reads that record
        (fm, sampo), folder = self.with_sampo()
        self.run_fm("install-user")
        recorded = read_json(self.manifest_path()).get("fm_links") or {}
        self.assertEqual(recorded.get(fm), os.path.join(folder, "fm"), "the fm link and the target it was made to")
        self.assertEqual(recorded.get(sampo), os.path.join(folder, "sampo"))

    def test_path_uninstall_keeps_a_sampo_that_is_not_ours(self):
        (fm, sampo), folder = self.with_sampo()
        os.makedirs(os.path.dirname(sampo))
        with open(sampo, "w") as f:
            f.write("#!/bin/sh\necho mine\n")
        self.run_fm("install-user")
        self.run_fm("uninstall-user")
        self.assertIn("mine", read_text(sampo), "a file called sampo stays")
        os.remove(sampo)
        other = os.path.join(self.home, "other", "bin", "sampo")
        os.makedirs(os.path.dirname(other))
        with open(other, "w") as f:
            f.write("#!/bin/sh\n")
        os.symlink(other, sampo)
        self.run_fm("install-user")
        self.run_fm("uninstall-user")
        self.assertEqual(os.readlink(sampo), other, "a link to another sampo stays")

    def test_dry_run_changes_nothing(self):
        before = read_text(self.settings)
        p = self.run_fm("install-user", "--dry-run")
        self.assertEqual(p.returncode, 0)
        self.assertIn("statusLine", p.stdout)
        self.assertEqual(read_text(self.settings), before)
        for name in c.RULES_NAMES:
            self.assertFalse(os.path.lexists(os.path.join(self.home, ".claude", "rules", name)))

    def test_refuses_to_replace_a_foreign_rules_file(self):
        rules_dir = os.path.join(self.home, ".claude", "rules")
        os.makedirs(rules_dir)
        with open(os.path.join(rules_dir, "foreman.md"), "w") as f:
            f.write("my own file")
        p = self.run_fm("install-user")
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(read_text(os.path.join(rules_dir, "foreman.md")), "my own file")

    def _stub_link(self):
        """A checkout without symlink support: plugin/rules/foreman.md is a text file, and the user's link reads it."""
        old = os.path.join(self.fhome, "plugin", "rules", "foreman.md")
        os.remove(old)
        with open(old, "w") as f:
            f.write("sampo.md")
        rules_dir = os.path.join(self.home, ".claude", "rules")
        os.makedirs(rules_dir)
        link = os.path.join(rules_dir, "foreman.md")
        os.symlink(old, link)
        return link

    def test_setup_repoints_a_link_that_reads_the_text_stub(self):  # T-5048: doctor sends the user here
        link = self._stub_link()
        p = self.run_fm("install-user")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse(os.path.lexists(link))
        link = os.path.join(self.home, ".claude", "rules", "sampo.md")
        self.assertTrue(os.path.islink(link))
        self.assertEqual(os.path.realpath(link), os.path.join(self.fhome, "plugin", "rules", "sampo.md"))
        self.assertIn("# Foreman operating rules", read_text(link))
        self.assertEqual(self.run_fm("install-user").returncode, 0, "a second run is a no-op on the repaired link")
        self.assertEqual(os.path.realpath(link), os.path.join(self.fhome, "plugin", "rules", "sampo.md"))

    def test_the_stub_repair_is_in_the_dry_run_and_changes_nothing_there(self):
        link = self._stub_link()
        p = self.run_fm("install-user", "--dry-run")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("sampo.md", p.stdout)
        self.assertEqual(os.path.realpath(link), os.path.join(self.fhome, "plugin", "rules", "foreman.md"))

    def test_a_link_to_someone_elses_file_is_still_refused(self):
        rules_dir = os.path.join(self.home, ".claude", "rules")
        os.makedirs(rules_dir)
        mine = os.path.join(self.home, "mine.md")
        with open(mine, "w") as f:
            f.write("sampo.md")  # same text as the stub, but not the plugin's file
        link = os.path.join(rules_dir, "foreman.md")
        os.symlink(mine, link)
        p = self.run_fm("install-user")
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(os.readlink(link), mine)
        os.remove(link)  # a regular file there, and a plugin foreman.md that is a symlink: both foreign
        with open(link, "w") as f:
            f.write("sampo.md")
        self.assertNotEqual(self.run_fm("install-user").returncode, 0)
        self.assertFalse(os.path.islink(link))

    def test_missing_settings_file_is_created(self):
        os.remove(self.settings)
        self.assertEqual(self.run_fm("install-user").returncode, 0)
        self.assertIn("statusLine", self.load())

    def test_record_links_and_record_disabled_at_once_keep_each_others_keys(self):  # T-14171: no lost update
        import argparse
        import threading
        self.run_fm("install-user")
        made = []
        for i in range(30):
            lk = os.path.join(self.home, f"lk{i}")
            os.symlink(f"/tgt/{i}", lk)
            made.append(lk)
        errors = []

        def record():
            try:
                for lk in made:
                    setup.record_links([lk])
            except Exception as e:  # a thread's error must fail the test, not vanish
                errors.append(e)

        def disable():
            try:
                for i in range(30):
                    setup.cmd_install(argparse.Namespace(record_disabled=[f"p{i}@x"], dry_run=False))
            except Exception as e:
                errors.append(e)
        with mock.patch.dict(os.environ, {"HOME": self.home, "FOREMAN_HOME": self.fhome}), mock.patch("builtins.print"):
            ts = [threading.Thread(target=record), threading.Thread(target=disable)]
            for t in ts:
                t.start()
            for t in ts:
                t.join(60)
        self.assertEqual(errors, [])
        m = read_json(self.manifest_path())
        self.assertTrue(set(made) <= set(m["fm_links"]), "the install's own fm link stays recorded too")
        self.assertEqual(len(m["fm_links"]), len(made) + 1)
        self.assertEqual(set(m["plugins_disabled"]), {f"p{i}@x" for i in range(30)})

    def test_an_owned_link_no_record_has_is_backfilled_once(self):  # T-14171: an older install left it unrecorded
        self.run_fm("install-user")
        with mock.patch.dict(os.environ, {"HOME": self.home, "FOREMAN_HOME": self.fhome}):
            P = setup.paths()
            m = read_json(self.manifest_path())
            m.pop("fm_links", None)
            with open(self.manifest_path(), "w") as f:
                json.dump(m, f)
            setup.backfill_links()
            want = {P["fm_link"]: os.readlink(P["fm_link"])}
            self.assertEqual(read_json(self.manifest_path()).get("fm_links"), want)
            before = read_text(self.manifest_path())
            setup.backfill_links()  # the second SessionStart writes nothing
            self.assertEqual(read_text(self.manifest_path()), before)

    def test_record_disabled_plugins_is_additive_and_only_touches_the_manifest(self):
        self.run_fm("install-user")
        before = self.load()
        self.assertEqual(self.run_fm("install-user", "--record-disabled", "ecc@ecc", "--record-disabled", "x@y").returncode, 0)
        self.run_fm("install-user", "--record-disabled", "ecc@ecc")
        self.assertEqual(read_json(self.manifest_path())["plugins_disabled"], ["ecc@ecc", "x@y"])
        self.assertEqual(self.load(), before)


class Uninstall(SetupCase):
    def test_round_trip_restores_originals(self):
        self.run_fm("install-user")
        p = self.run_fm("uninstall-user")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.load(), ORIGINAL)
        self.assertEqual(read_text(self.claude_md), "# graphify\n- keep me\n")
        for name in c.RULES_NAMES:
            self.assertFalse(os.path.lexists(os.path.join(self.home, ".claude", "rules", name)))
        self.assertFalse(os.path.exists(self.manifest_path()))

    def test_user_changes_after_install_are_kept(self):
        self.run_fm("install-user")
        s = self.load()
        s["permissions"]["deny"].append("Bash(curl *)")
        s["env"]["CLAUDE_CODE_STOP_HOOK_BLOCK_CAP"] = "99"
        with open(self.settings, "w") as f:
            json.dump(s, f)
        self.run_fm("uninstall-user")
        s = self.load()
        self.assertIn("Bash(curl *)", s["permissions"]["deny"])
        self.assertEqual(s["env"]["CLAUDE_CODE_STOP_HOOK_BLOCK_CAP"], "99", "a value the user changed is not ours to remove")

    def test_empty_plugin_maps_left_by_claude_plugin_uninstall_are_dropped(self):
        # uninstall.sh removes the plugin and marketplace first; Claude Code leaves the emptied maps behind.
        self.run_fm("install-user")
        s = self.load()
        s.update(enabledPlugins={}, extraKnownMarketplaces={})
        with open(self.settings, "w") as f:
            json.dump(s, f)
        self.run_fm("uninstall-user")
        self.assertEqual(self.load(), ORIGINAL)

    def test_plugin_maps_with_entries_are_kept(self):
        self.run_fm("install-user")
        s = self.load()
        s["enabledPlugins"] = {"other@x": True}
        with open(self.settings, "w") as f:
            json.dump(s, f)
        self.run_fm("uninstall-user")
        self.assertEqual(self.load()["enabledPlugins"], {"other@x": True})

    def test_users_own_compaction_threshold_is_kept(self):
        s = dict(ORIGINAL, env={"KEEP": "1", "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "50"})
        with open(self.settings, "w") as f:
            json.dump(s, f)
        self.run_fm("install-user")
        self.assertEqual(self.load()["env"]["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"], "50")
        self.run_fm("uninstall-user")
        self.assertEqual(self.load()["env"]["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"], "50")

    def test_restores_recorded_default_mode(self):
        self.run_fm("install-user")
        m = read_json(self.manifest_path())
        m["defaultMode_original"] = "auto"
        with open(self.manifest_path(), "w") as f:
            json.dump(m, f)
        self.run_fm("uninstall-user")
        self.assertEqual(self.load()["permissions"]["defaultMode"], "auto")

    def test_without_manifest_is_harmless(self):
        p = self.run_fm("uninstall-user")
        self.assertEqual(p.returncode, 0)
        self.assertEqual(self.load(), ORIGINAL)


class CacheLinks(SetupCase):  # T-4867: the links into the plugin cache, and the ones SessionStart recorded
    def setUp(self):
        super().setUp()
        self.fm_link = os.path.join(self.home, ".local", "bin", "fm")
        self.sampo_link = os.path.join(self.home, ".local", "bin", "sampo")
        os.makedirs(os.path.dirname(self.fm_link))

    def cache(self, mkt, plugin, version):
        return os.path.join(self.home, ".claude", "plugins", "cache", mkt, plugin, version, "bin")

    def link_both(self, folder):
        os.symlink(os.path.join(folder, "fm"), self.fm_link)
        os.symlink(os.path.join(folder, "sampo"), self.sampo_link)

    def test_without_a_manifest_uninstall_takes_this_plugins_cache_links(self):
        self.link_both(self.cache("sampo", "sampo", "0.1.0"))  # the version is gone: a plugin update removed it
        p = self.run_fm("uninstall-user")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse(os.path.lexists(self.fm_link))
        self.assertFalse(os.path.lexists(self.sampo_link))

    def test_the_old_foreman_names_of_the_cache_count_too(self):
        self.link_both(self.cache("foreman", "foreman", "0.9.1"))
        self.run_fm("uninstall-user")
        self.assertFalse(os.path.lexists(self.fm_link))
        self.assertFalse(os.path.lexists(self.sampo_link))

    def test_a_marketplace_link_is_taken_even_when_the_home_is_another_root(self):  # T-5544: install and uninstall agree
        # a marketplace install links into the plugin cache; uninstall must take that link though its root is not the
        # checkout's foreman_home()/plugin/bin, and no matter whether the manifest recorded it
        folder = self.cache("sampo", "sampo", "1.0.0")
        self.link_both(folder)
        os.makedirs(os.path.join(self.home, ".claude", "foreman", "plugin", "bin"), exist_ok=True)
        p = self.run_fm("uninstall-user")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse(os.path.lexists(self.fm_link), "the cache link is ours at install and at uninstall")
        self.assertFalse(os.path.lexists(self.sampo_link))

    def test_dry_run_names_the_links_and_removes_nothing(self):
        self.link_both(self.cache("sampo", "sampo", "0.1.0"))
        p = self.run_fm("uninstall-user", "--dry-run")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn(f"{self.fm_link} removed", p.stdout)
        self.assertTrue(os.path.islink(self.fm_link), "a dry run removes nothing")

    def test_other_marketplaces_and_plugins_cache_links_stay(self):
        other_mkt = os.path.join(self.cache("acme", "foreman", "0.1.0"), "fm")
        other_plugin = os.path.join(self.cache("foreman", "sampo-ui", "0.1.0"), "sampo")
        os.symlink(other_mkt, self.fm_link)
        os.symlink(other_plugin, self.sampo_link)
        self.run_fm("uninstall-user")
        self.assertEqual(os.readlink(self.fm_link), other_mkt, "another marketplace's plugin of the same name")
        self.assertEqual(os.readlink(self.sampo_link), other_plugin, "another plugin of this marketplace")

    def test_a_recorded_link_is_taken_away_with_the_links_only_manifest(self):  # the fork: not the cache shape
        fork = os.path.join(self.home, "src", "sampo-fork", "plugin", "bin")
        os.symlink(os.path.join(fork, "fm"), self.fm_link)
        os.symlink(os.path.join(fork, "sampo"), self.sampo_link)
        with mock.patch.dict(os.environ, {"HOME": self.home, "FOREMAN_HOME": self.fhome}):
            setup.record_links([self.fm_link, self.sampo_link])
        self.assertEqual(sorted(read_json(self.manifest_path())), ["fm_links"], "only the links: not an install-user")
        p = self.run_fm("uninstall-user")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse(os.path.lexists(self.fm_link))
        self.assertFalse(os.path.lexists(self.sampo_link))
        self.assertEqual(self.load(), ORIGINAL, "a links-only manifest wired no settings, so none are touched")
        self.assertFalse(os.path.exists(self.manifest_path()))

    def test_a_recorded_link_the_user_repointed_is_kept(self):
        fork = os.path.join(self.home, "src", "sampo-fork", "plugin", "bin")
        os.symlink(os.path.join(fork, "fm"), self.fm_link)
        with mock.patch.dict(os.environ, {"HOME": self.home, "FOREMAN_HOME": self.fhome}):
            setup.record_links([self.fm_link])
        os.remove(self.fm_link)
        os.symlink("/nonexistent/user/fm", self.fm_link)
        self.run_fm("uninstall-user")
        self.assertEqual(os.readlink(self.fm_link), "/nonexistent/user/fm", "not ours any more")


class UninstallScript(SetupCase):
    def test_purge_uses_the_state_dir_in_use(self):
        alt = os.path.join(self.home, "alt-state")
        os.makedirs(os.path.join(alt, "projects"))
        uninstall = os.path.join(os.path.dirname(os.path.dirname(FM)), "uninstall.sh")
        env = dict(os.environ, HOME=self.home, FOREMAN_HOME=self.fhome, FOREMAN_STATE=alt)
        p = subprocess.run(["bash", uninstall, "--dry-run", "--purge-state", "--yes"], capture_output=True, text=True,
                           env=env, timeout=60)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn(alt, p.stdout)
        self.assertTrue(os.path.isdir(alt), "dry run removes nothing")


AGENT_CLIS = ("codex", "gemini", "opencode", "aider")  # T-2176 review: a machine's real agents never leak into these PATHs


class InstallScript(unittest.TestCase):
    """install.sh with stub claude and setup-plugins.sh: plugin-dev (--build-tools) only when building."""

    def setUp(self):
        _isolate_installer(self)
        self._tmp = tempfile.TemporaryDirectory()
        tmp = os.path.realpath(self._tmp.name)
        self.fhome = os.path.join(tmp, "foreman")
        os.makedirs(self.fhome)
        subprocess.run(["git", "init", "-q", "-b", "scratch", self.fhome], check=True)
        subprocess.run(["git", "-C", self.fhome, "-c", "user.email=t@example.com", "-c", "user.name=t",
                        "commit", "-q", "--allow-empty", "-m", "init"], check=True)
        repo = os.path.dirname(os.path.dirname(os.path.dirname(FM)))
        with open(os.path.join(repo, "install.sh")) as src, open(os.path.join(self.fhome, "install.sh"), "w") as dst:
            dst.write(src.read())
        self.args_file = os.path.join(tmp, "setup-args")
        stubs = {os.path.join(self.fhome, "setup-plugins.sh"): f'echo "$@" > {self.args_file}\n',
                 os.path.join(tmp, "bin", "claude"): "exit 0\n"}
        for path, body in stubs.items():
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("#!/usr/bin/env bash\n" + body)
            os.chmod(path, 0o755)
        # T-4935: a test that links the real plugin into fhome ran install.sh's step 10, a cargo build of the tree
        # under test (60 s timeouts under load); the build's own test stubs fastbuild.py, which reads no switch
        self.env = dict(os.environ, HOME=tmp, FOREMAN_HOME=self.fhome, FOREMAN_DOCTOR_BUILD="0",
                        PATH=os.path.join(tmp, "bin") + os.pathsep + unfenced_path())  # else install.sh runs in a second fence, HOME's state read-only

    def tearDown(self):
        self._tmp.cleanup()

    def setup_args(self, *flags):
        p = subprocess.run(["bash", os.path.join(self.fhome, "install.sh"), "--no-bypass", "--no-wiring", *flags],
                           capture_output=True, text=True, env=self.env, stdin=subprocess.DEVNULL, timeout=60)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return read_text(self.args_file).split()

    def mode_after(self, *flags):
        p = subprocess.run(["bash", os.path.join(self.fhome, "install.sh"), "--no-plugins", "--no-wiring", "--no-mod",
                            *flags], capture_output=True, text=True, env=self.env, stdin=subprocess.DEVNULL,
                           timeout=60, start_new_session=True)  # no controlling terminal, as under curl | bash in CI
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        settings = os.path.join(self.env["HOME"], ".claude", "settings.json")
        mode = (read_json(settings).get("permissions") or {}).get("defaultMode") if os.path.exists(settings) else None
        return mode, p.stdout + p.stderr

    def test_bypass_is_asked_for_not_assumed(self):
        # T-0871 (newcomer walkthrough): the install set bypassPermissions silently
        mode, out = self.mode_after()
        self.assertIsNone(mode, "no terminal to ask on: the permission mode stays as it was")
        self.assertIn("--bypass", out, "and the output says how to turn it on")
        self.assertEqual(self.mode_after("--bypass")[0], "bypassPermissions")

    def native_builds(self, *flags):
        """Whether install.sh starts the native build (T-3608): a cargo on PATH and a stub for the build entry point."""
        marker = os.path.join(self.fhome, "build-ran")
        stub = os.path.join(self.fhome, "plugin", "lib", "sampo", "fastbuild.py")
        os.makedirs(os.path.dirname(stub), exist_ok=True)
        with open(stub, "w") as f:
            f.write(f"open({marker!r}, 'w').close()\n")
        cargo = os.path.join(self.env["HOME"], "bin", "cargo")
        with open(cargo, "w") as f:
            f.write("#!/usr/bin/env bash\nexit 0\n")
        os.chmod(cargo, 0o755)
        if os.path.exists(marker):
            os.unlink(marker)
        p = subprocess.run(["bash", os.path.join(self.fhome, "install.sh"), "--no-plugins", "--no-wiring", "--no-mod",
                            "--no-bypass", "--no-local-models", *flags], capture_output=True, text=True, env=self.env,
                           stdin=subprocess.DEVNULL, timeout=60, start_new_session=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return os.path.exists(marker)

    def test_no_native_keeps_install_from_building_the_binary(self):
        # T-3608: `sampo doctor --full` runs install.sh --no-plugins with the caller's environment; its health check
        # must not build and install the guard's binary, so it passes --no-native, which skips step 10
        self.assertTrue(self.native_builds(), "a plain install with cargo present builds it")
        self.assertFalse(self.native_builds("--no-native"))

    def test_plain_install_skips_build_tools(self):
        self.assertEqual(self.setup_args("--security"), ["--security"])

    def test_build_install_adds_build_tools(self):
        self.assertIn("--build-tools", self.setup_args("--build"))

    def test_an_install_from_before_the_rename_is_moved_not_installed_beside(self):
        # T-2879 review: a second install beside the old id loads every hook twice; T-3707: install.sh moves it with
        # sampo migrate plugins (one write per file) and installs sampo@sampo only on a machine that has no old id
        calls = os.path.join(self.env["HOME"], "claude-calls")
        with open(os.path.join(self.env["HOME"], "bin", "claude"), "w") as f:
            f.write(f'#!/usr/bin/env bash\necho "$*" >> {calls}\nexit 0\n')
        os.makedirs(os.path.join(self.fhome, "plugin", "bin"))
        with open(os.path.join(self.fhome, "plugin", "bin", "sampo"), "w") as f:
            f.write(f'import sys\nopen({calls!r}, "a").write("sampo " + " ".join(sys.argv[1:]) + "\\n")\n')

        def installs(record):
            if os.path.exists(calls):
                os.remove(calls)
            plugins = os.path.join(self.env["HOME"], ".claude", "plugins")
            os.makedirs(plugins, exist_ok=True)
            with open(os.path.join(plugins, "installed_plugins.json"), "w") as f:
                json.dump({"version": 2, "plugins": record}, f)
            p = subprocess.run(["bash", os.path.join(self.fhome, "install.sh"), "--no-plugins", "--no-bypass", "--no-wiring"],
                               capture_output=True, text=True, env=self.env, stdin=subprocess.DEVNULL, timeout=60)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            return [ln for ln in read_text(calls).splitlines() if ln.startswith(("plugin install", "sampo "))], p.stdout
        for old in ({"foreman@foreman": [{}], "foreman-ui@foreman": [{}]}, {"sampo@foreman": [{}], "sampo-ui@foreman": [{}]}):
            done, out = installs(old)
            self.assertEqual(done, ["sampo migrate plugins"], old)  # plugin migration is independent of the home move
            self.assertIn("moved the plugin to sampo@sampo", out)
        done, _ = installs({})
        self.assertEqual(done, ["plugin install sampo@sampo --scope user", "plugin install sampo-ui@sampo --scope user"])

    def local_models(self, *flags, ollama=True):
        """T-2880: install.sh with a stub `ollama` that logs its calls (never a real pull), or with none on PATH."""
        calls = os.path.join(self.env["HOME"], "ollama-calls")
        env = self.no_claude(skip=("ollama",))
        if ollama:
            with open(os.path.join(self.env["HOME"], "noclaude", "ollama"), "w") as f:
                f.write(f'#!/usr/bin/env bash\necho "ollama $*" >> {calls}\nexit 0\n')
            os.chmod(os.path.join(self.env["HOME"], "noclaude", "ollama"), 0o755)
        p = subprocess.run(["bash", os.path.join(self.fhome, "install.sh"), "--no-plugins", "--no-bypass", "--no-wiring",
                            "--no-mod", *flags], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL,
                           timeout=60, start_new_session=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return (read_text(calls) if os.path.exists(calls) else ""), p.stdout + p.stderr

    def test_local_models_pulls_each_pinned_embedder(self):
        calls, _ = self.local_models("--local-models")
        self.assertIn("ollama pull bge-m3:567m\n", calls)
        self.assertIn("ollama pull nomic-embed-text:v1.5\n", calls)

    def test_local_models_without_ollama_prints_the_download_url_and_installs_on(self):
        calls, out = self.local_models("--local-models", ollama=False)
        self.assertEqual(calls, "")
        self.assertIn("https://ollama.com/download", out)
        self.assertIn("Sampo is installed", out)

    def test_local_models_does_nothing_without_a_terminal_and_no_flag(self):
        self.assertEqual(self.local_models()[0], "")

    def test_no_local_models_pulls_nothing(self):
        self.assertEqual(self.local_models("--no-local-models")[0], "")

    def test_the_pins_match_the_doctor_s(self):
        from sampo import doctor
        src = read_text(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(FM))), "install.sh"))
        self.assertIn('EMBED_PINS="' + " ".join(doctor.EMBED_PINS) + '"', src)

    def no_claude(self, *agents, skip=()):
        """T-2174: this machine's tools with no claude anywhere on PATH, the running python3 first, and a stub for
        each named agent CLI."""
        farm = os.path.join(self.env["HOME"], "noclaude")
        os.makedirs(farm)
        os.symlink(sys.executable, os.path.join(farm, "python3"))
        for a in agents:
            with open(os.path.join(farm, a), "w") as f:
                f.write("#!/usr/bin/env bash\nexit 0\n")
            os.chmod(os.path.join(farm, a), 0o755)
        for d in os.environ["PATH"].split(os.pathsep):
            for n in (os.listdir(d) if os.path.isdir(d) else []):
                if n != "claude" and n not in AGENT_CLIS and n not in skip and not os.path.lexists(os.path.join(farm, n)):
                    os.symlink(os.path.join(d, n), os.path.join(farm, n))
        repo =os.path.dirname(os.path.dirname(os.path.dirname(FM)))
        os.symlink(os.path.join(repo, "plugin"), os.path.join(self.fhome, "plugin"))
        return dict(self.env, PATH=farm)

    def install_without_claude(self, *agents, flags=()):
        env = self.no_claude(*agents)
        p = subprocess.run(["bash", os.path.join(self.fhome, "install.sh"), *flags], capture_output=True, text=True,
                           env=env, stdin=subprocess.DEVNULL, timeout=120, start_new_session=True)
        return p, p.stdout + p.stderr

    def test_without_claude_code_it_installs_fm_and_wires_the_agents_it_finds(self):
        p, out = self.install_without_claude("codex")
        self.assertEqual(p.returncode, 0, out)
        home = self.env["HOME"]
        link = os.path.join(home, ".local", "bin", "fm")
        self.assertEqual(os.path.realpath(link), os.path.realpath(os.path.join(self.fhome, "plugin", "bin", "fm")))
        self.assertIn("Sampo wired into codex", out)
        self.assertFalse(os.path.exists(os.path.join(home, ".claude", "settings.json")), out)  # no CC wiring
        self.assertFalse(os.path.exists(self.args_file), "the Claude Code plugins aren't set up")

    def test_a_dangling_fm_link_of_foremans_is_repaired_not_fatal(self):
        # T-2176 review: [ -e ] is false for a dangling link, ln -s then failed and set -e ended the install
        link = os.path.join(self.env["HOME"], ".local", "bin", "fm")
        os.makedirs(os.path.dirname(link))
        os.symlink("/gone/foreman/plugin/bin/fm", link)
        p, out = self.install_without_claude("codex")
        self.assertEqual(p.returncode, 0, out)
        self.assertEqual(os.path.realpath(link), os.path.realpath(os.path.join(self.fhome, "plugin", "bin", "fm")))
        self.assertIn("Sampo wired into codex", out)

    def test_without_any_agent_it_points_at_fm_code(self):
        p, out = self.install_without_claude()
        self.assertEqual(p.returncode, 0, out)
        self.assertIn("fm code", out)
        self.assertIn("fm agents install", out)

    def test_build_without_claude_code_says_why_it_cant(self):
        p, out = self.install_without_claude(flags=("--build",))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("--build", out)
        self.assertIn("Claude Code", out)

    def install_python(self, system):
        """install.sh where python3 is 3.12.3 (Ubuntu 24.04's, too old) until brew or uv installs one; uname says
        `system`. Returns the run and the installer calls made."""
        home = self.env["HOME"]
        mark, calls = os.path.join(home, "installed"), os.path.join(home, "calls")
        stubs = {"python3": f'[ -e {mark} ] && exec {sys.executable} "$@"\necho "Python 3.12.3"; exit 1\n',
                 "uname": f"echo {system}\n",
                 "brew": f'echo "brew $*" >> {calls}; touch {mark}\n',
                 "uv": f'[ "$2" = dir ] && {{ echo {home}/bin; exit; }}\necho "uv $*" >> {calls}; touch {mark}\n'}
        for name, body in stubs.items():
            path = os.path.join(home, "bin", name)
            with open(path, "w") as f:
                f.write("#!/usr/bin/env bash\n" + body)
            os.chmod(path, 0o755)
        p = subprocess.run(["bash", os.path.join(self.fhome, "install.sh"), "--no-plugins", "--no-bypass", "--no-wiring"],
                           capture_output=True, text=True, env=self.env, stdin=subprocess.DEVNULL, timeout=60)
        return p, read_text(calls) if os.path.exists(calls) else ""

    def test_too_old_python_is_replaced_by_uv_on_linux(self):
        p, calls = self.install_python("Linux")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        # update-shell: later shells (and the hooks) find this python3 too, not only the rest of install.sh
        self.assertEqual(calls, "uv python install 3.13 --default\nuv python update-shell\n")

    def test_too_old_python_is_replaced_by_homebrew_on_macos(self):
        p, calls = self.install_python("Darwin")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(calls, "brew install python\n")

    def test_native_windows_is_pointed_at_wsl(self):
        p, calls = self.install_python("MINGW64_NT-10.0-26100")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("WSL", p.stderr)
        self.assertEqual(calls, "")

    def install_desktop(self, system, machine="x86_64"):
        """install.sh --desktop (T-0326) with the GitHub API, the download and hdiutil stubbed; uname says `system`."""
        home = self.env["HOME"]
        release = {"assets": [{"name": n, "browser_download_url": f"https://dl.example/{n}"} for n in
                              ("Foreman_0.1.0_amd64.AppImage", "Foreman_0.1.0_amd64.deb", "Foreman_0.1.0_universal.dmg")]}
        with open(os.path.join(home, "release.json"), "w") as f:
            json.dump(release, f)
        stubs = {"uname": f'[ "$1" = -m ] && {{ echo {machine}; exit; }}\necho {system}\n',
                 # the API answers the release; any other URL is a download, written where -o says
                 "curl": f'out=""; url=""\nwhile [ $# -gt 0 ]; do case "$1" in -o) out="$2"; shift;; -*) ;; *) url="$1";; esac; shift; done\n'
                         f'echo "$url" >> {home}/urls\ncase "$url" in *api.github.com*) cat {home}/release.json;; '
                         f'*) echo "binary of $url" > "${{out:-/dev/stdout}}";; esac\n',
                 "hdiutil": f'echo "hdiutil $*" >> {home}/calls\n[ "$1" = attach ] && mkdir -p "$5/Foreman.app/Contents" '
                            f'&& echo app > "$5/Foreman.app/Contents/x"\nexit 0\n'}
        for name, body in stubs.items():
            path = os.path.join(home, "bin", name)
            with open(path, "w") as f:
                f.write("#!/usr/bin/env bash\n" + body)
            os.chmod(path, 0o755)
        p = subprocess.run(["bash", os.path.join(self.fhome, "install.sh"), "--no-plugins", "--no-bypass", "--no-wiring",
                            "--desktop"], capture_output=True, text=True, env=self.env, stdin=subprocess.DEVNULL, timeout=60)
        return p, home

    def test_desktop_installs_the_appimage_and_a_menu_entry_on_linux(self):
        p, home = self.install_desktop("Linux")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        app = os.path.join(home, ".local", "bin", "foreman-desktop")
        self.assertIn("Foreman_0.1.0_amd64.AppImage", read_text(app))
        self.assertTrue(os.access(app, os.X_OK))
        entry = read_text(os.path.join(home, ".local", "share", "applications", "foreman-desktop.desktop"))
        self.assertIn(f"Exec={app}", entry)
        self.assertIn("ChaseSunstrom/foreman-desktop", read_text(os.path.join(home, "urls")))

    def test_desktop_copies_the_app_from_the_dmg_on_macos(self):
        p, home = self.install_desktop("Darwin", "arm64")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(os.path.isfile(os.path.join(home, "Applications", "Foreman.app", "Contents", "x")))
        self.assertIn("hdiutil detach", read_text(os.path.join(home, "calls")))

    def test_desktop_says_which_systems_have_builds(self):
        p, _ = self.install_desktop("Linux", "aarch64")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("x86_64", p.stderr)

    def test_fresh_machine_round_trip_leaves_no_settings_file(self):
        repo = os.path.dirname(os.path.dirname(os.path.dirname(FM)))
        os.symlink(os.path.join(repo, "plugin"), os.path.join(self.fhome, "plugin"))
        settings = os.path.join(self.env["HOME"], ".claude", "settings.json")
        self.assertFalse(os.path.exists(settings))
        p = subprocess.run(["bash", os.path.join(self.fhome, "install.sh"), "--no-plugins", "--bypass"],
                           capture_output=True, text=True, env=self.env, stdin=subprocess.DEVNULL, timeout=60)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(read_json(settings)["permissions"]["defaultMode"], "bypassPermissions")  # T-0871: opted in
        p = subprocess.run([sys.executable, FM, "uninstall-user"], capture_output=True, text=True, env=self.env,
                           timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse(os.path.exists(settings), read_text(settings) if os.path.exists(settings) else "")


class Newest(SetupCase):  # T-3742: models stay newest and best, by default
    def put(self, **extra):
        with open(self.settings, "w") as f:
            json.dump(dict(ORIGINAL, **extra), f)

    def models_json(self, data):
        with open(os.path.join(self.fhome, "models.json"), "w") as f:
            json.dump(data, f)

    def test_install_sets_the_alias_and_the_flag_and_uninstall_restores(self):
        self.assertEqual(self.run_fm("install-user").returncode, 0)
        s = self.load()
        self.assertEqual((s["model"], s["switchModelsOnFlag"]), ("best", True))
        self.assertEqual(self.run_fm("uninstall-user").returncode, 0)
        self.assertEqual(self.load(), ORIGINAL)

    def test_a_full_id_becomes_its_alias_and_comes_back_on_uninstall(self):
        self.put(model="claude-opus-4-8")
        self.run_fm("install-user")
        self.assertEqual(self.load()["model"], "best")
        self.run_fm("uninstall-user")
        self.assertEqual(self.load()["model"], "claude-opus-4-8")
        self.assertNotIn("switchModelsOnFlag", self.load())

    def test_the_machines_opus_alias_moves_to_best(self):
        self.put(model="opus")
        self.run_fm("install-user")
        self.assertEqual(self.load()["model"], "best")

    def test_a_deliberate_alias_stays_and_a_pin_is_kept(self):
        self.put(model="sonnet")
        self.run_fm("install-user")
        self.assertEqual(self.load()["model"], "sonnet")
        self.models_json({"pin": "claude-opus-4-1"})
        self.run_fm("install-user")
        self.assertEqual(self.load()["model"], "claude-opus-4-1")

    def test_a_second_install_changes_nothing(self):
        self.run_fm("install-user")
        first = read_text(self.settings)
        self.assertEqual(self.run_fm("install-user").returncode, 0)
        self.assertEqual(read_text(self.settings), first)

    def test_off_leaves_settings_alone(self):
        self.models_json({"newest": False})
        self.put(model="claude-opus-4-8")
        self.run_fm("install-user")
        s = self.load()
        self.assertEqual(s["model"], "claude-opus-4-8")
        self.assertNotIn("switchModelsOnFlag", s)

    def test_the_verb_sets_pin_and_newest(self):
        self.assertEqual(self.run_fm("models", "pin", "sonnet").returncode, 0)
        self.assertIn("sonnet", self.run_fm("models").stdout)
        self.assertEqual(self.run_fm("models", "newest", "off").returncode, 0)
        with open(os.path.join(self.fhome, "models.json")) as f:
            self.assertEqual(json.load(f), {"pin": "sonnet", "newest": False})


class SetupPluginsInSession(unittest.TestCase):
    """T-0039: inside a Claude Code session the guard can't see the installs in the script's body, so a real run
    refuses there and points at the pinned path (fm ask ID plugin --pin, then fm plugins install)."""

    def setUp(self):
        _isolate_installer(self)
        self._tmp = tempfile.TemporaryDirectory()
        tmp = os.path.realpath(self._tmp.name)
        self.calls = os.path.join(tmp, "calls")
        os.makedirs(os.path.join(tmp, "bin"))
        with open(os.path.join(tmp, "bin", "claude"), "w") as f:
            f.write(f'#!/usr/bin/env bash\necho "claude $*" >> {self.calls}\n'
                    f'if [ "$2" = list ]; then echo "[]"; fi\nexit 0\n')
        os.chmod(os.path.join(tmp, "bin", "claude"), 0o755)
        self.script = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(FM))), "setup-plugins.sh")
        self.env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
        self.env.update(HOME=tmp, PATH=os.path.join(tmp, "bin") + os.pathsep + os.environ["PATH"])

    def tearDown(self):
        self._tmp.cleanup()

    def run_script(self, *args, **env):
        return subprocess.run(["bash", self.script, *args], capture_output=True, text=True, timeout=120,
                              env=dict(self.env, **env), stdin=subprocess.DEVNULL)

    def installs(self):
        return [l for l in (read_text(self.calls) if os.path.exists(self.calls) else "").splitlines()
                if " install " in l or " enable " in l]

    def test_a_real_run_inside_a_session_refuses_and_changes_nothing(self):
        p = self.run_script(CLAUDECODE="1")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("fm plugins install", p.stderr)
        self.assertEqual(self.installs(), [])
        self.assertEqual(self.run_script("--dry-run", CLAUDECODE="1").returncode, 0)

    def test_outside_a_session_it_runs_as_before(self):
        p = self.run_script()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(self.installs(), "the curated plugins are installed")


class NoClaude(ForemanTestCase):
    """T-2174: Foreman with no claude anywhere on PATH (not even the tests' lockout): a task goes from brief to done
    on fm alone, and fm code says how to give it a model instead of reaching for a CLI that isn't there."""

    def setUp(self):
        super().setUp()
        farm = os.path.join(self.tmp, "noclaude")
        os.makedirs(farm)
        os.symlink(sys.executable, os.path.join(farm, "python3"))
        for d in os.environ["PATH"].split(os.pathsep):
            for n in (os.listdir(d) if os.path.isdir(d) else []):
                if n != "claude" and n not in AGENT_CLIS and not os.path.lexists(os.path.join(farm, n)):
                    os.symlink(os.path.join(d, n), os.path.join(farm, n))
        self.env = {"PATH": farm, "HOME": self.tmp}

    def test_a_task_closes_on_evidence_fm_ran(self):
        self.fm("init", env=self.env)
        tid = json.loads(self.fm("task", "new", "add a greeting", "--type", "FIX", "--tier", "S", "--ac",
                                 "greets :: python3 -c pass", "--step", "write it", "--json", env=self.env).stdout)["id"]
        self.fm("task", "set", tid, "--section", "Raw request", "--text", "> add a greeting", env=self.env)
        self.fm("focus", tid, env=self.env)
        self.fm("task", "evidence", tid, "--step", "1", "--run", "python3 -c pass", env=self.env)
        self.fm("task", "evidence", tid, "--ac", "1", "--run", "python3 -c pass", env=self.env)
        self.fm("task", "ac", tid, "check", "1", env=self.env)
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture", env=self.env)
        self.fm("task", "finish", tid, "--audit", "self: ok", "--lens", "intent: it greets", env=self.env, timeout=120)
        self.assertEqual(json.loads(self.fm("task", "show", tid, "--json", env=self.env).stdout)["status"], "done")

    def test_doctor_has_no_claude_code_failures_or_wiring_nags(self):
        # T-2174: plugin validate shelled out to a missing claude (FAIL); the ~/.claude wiring checks told you to wire it
        self.fm("init", env=self.env)
        r = self.fm("doctor", "--json", check=False, env=dict(self.env, FOREMAN_DOCTOR_BENCH="0"), timeout=120)
        got = {x["name"]: x for x in json.loads(r.stdout)["results"]}
        for name in ("plugin validate", "statusline", "deny rules", "rules symlink"):
            self.assertEqual(got[name]["status"], "PASS", got[name])
            self.assertIn("no Claude Code here", got[name]["detail"])
        self.assertNotIn("only inside Claude Code", got["fm link"]["detail"])

    def test_fm_code_with_no_model_and_no_cli_says_how_to_add_one(self):
        import socket
        import urllib.parse
        from sampo import models
        for _, url in models.LOCAL:  # a model server running on this machine is a model: fm code would use it
            u = urllib.parse.urlparse(url)
            with socket.socket() as sock:
                sock.settimeout(0.3)
                if sock.connect_ex((u.hostname, u.port)) == 0:
                    self.skipTest(f"a local model server answers at {url}")
        self.fm("init", env=self.env)
        r = self.fm("code", "make it greet", "--stale-ok", "fresh test home", check=False,
                    env=dict(self.env, FOREMAN_MODEL="", **{cl[4]: "" for cl in models.CLOUD}))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no model", (r.stdout + r.stderr).lower())


class LeadWindow(unittest.TestCase):  # T-10931: the lead's chosen 750K compaction window
    def test_the_lead_window_is_750k_and_the_doctor_accepts_it(self):
        from sampo import doctor
        self.assertEqual(setup.LEAD_WINDOW, 750000)
        self.assertEqual(doctor.LEAD_WINDOW_CEIL, setup.LEAD_WINDOW, "one value: doctor never WARNs on the lead's own window")
        self.assertLess(doctor.LEAD_WINDOW_CEIL, 1000000, "a 1M window still WARNs (T-5962)")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "settings.json")
            for value, status in ((setup.LEAD_WINDOW, "PASS"), (1000000, "WARN")):
                with open(path, "w") as f:
                    json.dump({"autoCompactWindow": value}, f)
                self.assertEqual(doctor.check_lead_window([path]).status, status, value)

    def test_lead_window_writes_1M_only_for_a_known_key_with_no_window_set(self):
        self.assertEqual(setup.lead_window({}, knows=True), {"autoCompactWindow": setup.LEAD_WINDOW_SET})
        self.assertEqual(setup.lead_window({}, knows=False), {}, "an unknown key is never written")
        self.assertEqual(setup.lead_window({"autoCompactWindow": 1000000}, knows=True), {}, "the user's own value stays")

    def test_an_earlier_sampo_120k_window_is_raised_even_when_the_key_is_unknown(self):
        # T-6125 wrote 120000; that is Sampo's own value, so an update raises it (any other value stays the user's)
        self.assertEqual(setup.lead_window({"autoCompactWindow": 120000}, knows=True), {"autoCompactWindow": setup.LEAD_WINDOW_SET})
        self.assertEqual(setup.lead_window({"autoCompactWindow": 120000}, knows=False), {"autoCompactWindow": setup.LEAD_WINDOW_SET})
        self.assertEqual(setup.lead_window({"autoCompactWindow": 120001}, knows=True), {}, "a value of the user's stays")

    def test_the_env_window_is_the_lead_window_and_an_old_200k_one_is_raised(self):
        from sampo import cost
        self.assertEqual(cost.parse_tokens(setup.COMPACT_WINDOW), setup.LEAD_WINDOW_SET,
                         "T-12650: the window Claude Code reads, 1M, before the percent")
        self.assertEqual(cost.SESSION_OVER, setup.LEAD_WINDOW, "sampo cost flags a session past the lead window")
        self.assertIn("200k", setup.LEGACY_WINDOWS["CLAUDE_CODE_AUTO_COMPACT_WINDOW"], "the value earlier installs wrote")

    def test_the_compact_point_is_the_written_window_times_the_percent(self):
        # T-12650: Claude Code compacts at CLAUDE_AUTOCOMPACT_PCT_OVERRIDE percent of the window (docs: env-vars). The old
        # 750k window at 70% compacted at 525k, not the lead's 750k; now 1M x 75% is the point, and doctor names a low one
        from sampo import cost, doctor
        self.assertEqual(cost.parse_tokens(setup.COMPACT_WINDOW) * int(setup.COMPACT_PCT) // 100, setup.LEAD_WINDOW)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "settings.json")
            with open(path, "w") as f:
                json.dump({"autoCompactWindow": 750000, "env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "750k",
                                                                "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "70"}}, f)
            r = doctor.check_lead_window([path])
        self.assertEqual(r.status, "PASS", "a window under the ceiling is not late")
        self.assertIn("compacts at 525000", r.detail, "the 70% point is named as below the lead's 750k")

    def test_the_window_sampo_sets_without_its_percent_names_the_percent(self):  # T-12650: never 'lower it by hand' a value Sampo writes
        from sampo import doctor
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "settings.json")
            with open(path, "w") as f:
                json.dump({"autoCompactWindow": setup.LEAD_WINDOW_SET}, f)
            r = doctor.check_lead_window([path])
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertNotIn("lower it by hand", r.detail)
        self.assertIn(f"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE {setup.COMPACT_PCT}", r.detail, "the missing setting is named")


class InstallerIsolation(unittest.TestCase):
    def test_a_moved_launcher_state_cannot_override_an_installers_fake_home(self):
        with tempfile.TemporaryDirectory() as outside:
            overrides = dict.fromkeys(("FOREMAN_STATE", "SAMPO_STATE", "SAMPO_HOME", "CLAUDE_CONFIG_DIR"), outside)
            self.enterContext(mock.patch.dict(os.environ, FOREMAN_HOME=outside, FOREMAN_NO_BACKGROUND=""))
            for fixture in (SetupCase, InstallScript, SetupPluginsInSession):
                with self.subTest(fixture=fixture.__name__), mock.patch.dict(os.environ, overrides):
                    case = fixture()
                    try:
                        case.setUp()
                        case.addCleanup(case.tearDown)
                        env = getattr(case, "env", os.environ)
                        self.assertFalse(overrides.keys() & env.keys())
                        self.assertNotEqual(env.get("FOREMAN_HOME"), outside)
                        self.assertEqual(env.get("FOREMAN_NO_BACKGROUND"), "1",
                                         "a temporary install must not launch a detached writer index build")
                    finally:
                        case.doCleanups()
                    for key in overrides:
                        self.assertEqual(os.environ[key], outside)
                    self.assertEqual(os.environ["FOREMAN_NO_BACKGROUND"], "")


class UninstallManifestLock(unittest.TestCase):  # T-14171: uninstall's final manifest write takes the install lock
    def test_the_final_manifest_write_is_under_the_manifest_lock(self):
        import inspect
        from sampo import setup
        src = inspect.getsource(setup.cmd_uninstall)
        self.assertIn("with _manifest_lock(P):", src)
        self.assertLess(src.index("with _manifest_lock(P):"), src.index('os.remove(P["manifest"])'))


if __name__ == "__main__":
    unittest.main()
