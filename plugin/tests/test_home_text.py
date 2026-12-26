"""T-5296. Exercise the installer and shell fallbacks under a fresh, private HOME with no services."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import PLUGIN
from sampo import bus


def script(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n" + body + "\n")
    path.chmod(0o700)


class Scratch(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "test home"
        self.home.mkdir()
        self.old, self.new = [self.home / ".claude" / name for name in ("foreman", "sampo")]
        self.env = dict(HOME=str(self.home), PATH="/usr/bin:/bin")


class Installer(Scratch):
    def setUp(self):
        super().setUp()
        stub = self.home / "bin"
        script(stub / "claude", "exit 0")
        script(stub / "git", r'''
            case "$1:$3" in
                clone:*) mkdir -p "$4/.git" && : > "$4/install.sh";;
                -C:status) exit 0;;
                -C:rev-parse) echo main;;
                -C:pull) echo "$2" > "$HOME/pulled";;
                *) exit 8;;
            esac''')
        for tool in ("mkdir", "dirname", "uname", "chmod", "date", "sed", "grep"):
            (stub / tool).symlink_to(shutil.which(tool))
        (stub / "python3").symlink_to(sys.executable)
        self.env.update(PATH=str(stub), SAMPO_REPO="local-fixture")

    def checkout(self, path):
        (path / ".git").mkdir(parents=True)
        (path / "install.sh").touch()
        (path / "plugin/bin").mkdir(parents=True)
        (path / "plugin/bin/sampo").write_text(
            "import os, pathlib\n(pathlib.Path(os.environ['HOME']) / 'unexpected-move').touch()\n")

    def install(self, expected, update=False, **env):
        p = subprocess.run([shutil.which("bash"), Path(PLUGIN).parent / "install.sh", "--no-wiring", "--no-native",
                            "--no-plugins", "--no-local-models", "--no-mod", "--no-bypass"],
                           stdin=subprocess.DEVNULL, env=dict(self.env, **env), capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn(f"Sampo is installed at {expected}", p.stdout)
        self.assertTrue((expected / ".git").is_dir())
        self.assertFalse((self.home / "unexpected-move").exists(), "install must leave an established checkout in place")
        if update:
            self.assertEqual((self.home / "pulled").read_text().strip(), str(expected))
        return p.stdout

    def test_fresh_home(self):
        self.install(self.new)
        self.assertFalse(os.path.lexists(self.old))

    def test_old_checkout_wins_even_beside_a_stray_new_directory(self):
        self.checkout(self.old)
        self.assertIn("sampo migrate home", self.install(self.old, update=True))
        self.new.mkdir()
        self.install(self.old, update=True)
        self.assertEqual(list(self.new.iterdir()), [])

    def test_moved_checkout_follows_the_new_name(self):
        self.checkout(self.new)
        self.old.symlink_to("sampo")
        self.install(self.new, update=True)
        self.assertEqual(os.readlink(self.old), "sampo")

    def test_explicit_locations_win_even_beside_an_unmoved_home(self):
        self.checkout(self.old)
        explicit = self.home / "another checkout"
        self.install(explicit, SAMPO_HOME=str(explicit), FOREMAN_HOME=str(self.old))
        self.install(explicit, update=True, FOREMAN_HOME=str(explicit))
        self.assertFalse(self.new.exists())


class Fallbacks(Scratch):
    def add(self, home):
        for name in ("hooks/subagent-statusline", "bin/fm"):
            script(home / "plugin" / name, 'printf "%s\\n" "$0" "$@"')

    def statusline(self, **env):
        line = json.loads((Path(PLUGIN) / "settings.json").read_text())["subagentStatusLine"]["command"]
        return self.command(line, **env)[0]

    def command(self, line, **env):
        p = subprocess.run(["/bin/sh", "-c", line], env=dict(self.env, **env), stdin=subprocess.DEVNULL,
                           text=True, capture_output=True, timeout=5)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout.splitlines()

    def remote(self, fm=bus.REMOTE_FM):
        with mock.patch.object(bus, "_dir", return_value=str(self.home)), \
                mock.patch.object(bus, "remotes", return_value={"test": {"target": "fixture", "fm": fm}}), \
                mock.patch.object(bus, "_ssh", return_value=subprocess.CompletedProcess([], 0, "{}", "")) as ssh:
            bus.refresh("test")
            return ssh.call_args.args[1]

    def check_home(self, path):
        self.assertEqual(self.statusline(), str(path / "plugin/hooks/subagent-statusline"))
        self.assertEqual(self.command(self.remote()), [str(path / "plugin/bin/fm"), "conductor", "--json"])

    def test_old_alone_then_both(self):
        self.add(self.old)
        self.check_home(self.old)
        self.add(self.new)
        self.check_home(self.new)

    def test_new_alone_and_pinned_locations(self):
        self.add(self.new)
        self.check_home(self.new)
        custom = self.home / "a different checkout"
        self.add(custom)
        self.assertEqual(self.statusline(FOREMAN_HOME=str(custom)), str(custom / "plugin/hooks/subagent-statusline"))
        self.assertEqual(self.statusline(SAMPO_HOME=str(custom), FOREMAN_HOME=str(self.new)),
                         str(custom / "plugin/hooks/subagent-statusline"))
        self.assertEqual(self.statusline(CLAUDE_PLUGIN_ROOT=str(custom / "plugin"), SAMPO_HOME=str(self.new)),
                         str(custom / "plugin/hooks/subagent-statusline"))
        self.assertEqual(self.remote("/opt/private/fm"), "/opt/private/fm conductor --json")

    def test_a_failing_new_command_does_not_retry_on_the_old_home(self):
        self.add(self.old)
        self.add(self.new)
        script(self.new / "plugin/bin/fm", "exit 19")
        p = subprocess.run(["/bin/sh", "-c", self.remote()], env=self.env, capture_output=True, timeout=5)
        self.assertEqual(p.returncode, 19)


class Docs(unittest.TestCase):
    def test_only_install_mentions_the_legacy_path_and_how_to_move_it(self):
        root = Path(PLUGIN).parent
        hits = [(name, line) for name in ("README.md", "INSTALL.md", "plugin/README.md", "MASTER.md", "docs/map/ops-3.md")
                for line in (root / name).read_text().splitlines() if ".claude/foreman" in line]
        self.assertEqual([name for name, _ in hits], ["INSTALL.md"])
        self.assertEqual(hits[0][1].count(".claude/foreman"), 1)
        self.assertIn("sampo migrate home", hits[0][1])

    def test_prompts_templates_and_embedded_rules_use_the_new_home(self):
        from sampo import doctor

        root = Path(PLUGIN).parent
        files = [root / "BUILD_PROMPT.md", root / "plugin/lib/ui-demo.json"]
        for group in ("rules", "skills", "commands", "templates", "evals"):
            folder = root / "plugin" / group
            self.assertTrue(folder.is_dir(), group)
            # evals/results is git-ignored: what a person's own eval runs wrote there ships with nothing (T-14694)
            files.extend(path for path in folder.rglob("*") if path.is_file() and not path.is_symlink()
                         and "__pycache__" not in path.parts and path.relative_to(folder).parts[0] != "results")
        retired = (b".claude/foreman", b".claude/rules/foreman.md")
        hits = []
        for path in files:
            data = path.read_bytes()
            if any(old in data for old in retired):
                hits.append(str(path.relative_to(root)))
        self.assertEqual(hits, [])
        rules = (root / "plugin/rules/sampo.md").read_text().splitlines()
        self.assertLessEqual(sum(len(line) + 1 for line in rules), doctor.RULES_CHARS_MAX)
        self.assertLessEqual(len(rules), doctor.RULES_MAX)
