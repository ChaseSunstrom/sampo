"""T-4841: a clean install puts both `fm` and `sampo` on PATH (~/.local/bin), as the README says (T-3300 finding 2).
T-3369: install.sh reads SAMPO_REPO / SAMPO_HOME / SAMPO_DESKTOP_REPO first; the FOREMAN_* names still work."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from helpers import PLUGIN

from sampo import setup

ROOT = os.path.dirname(PLUGIN)
INSTALL = os.path.join(ROOT, "install.sh")
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]


class _InstallCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.src = os.path.join(self.tmp, "src")
        os.makedirs(self.src)
        open(os.path.join(self.src, "setup-plugins.sh"), "w").close()  # install.sh chmods the clone's *.sh
        for c in (["init", "-q"], ["add", "."], ["commit", "-q", "-m", "x"]):
            subprocess.run(GIT + ["-C", self.src] + c, check=True, capture_output=True)

    def run_install(self, **env):
        # PATH is one folder: a stub `claude` (the real one never installs a plugin), this python as python3 (no uv
        # download) and the few tools install.sh calls
        stub = os.path.join(self.tmp, "bin")
        os.makedirs(stub, exist_ok=True)
        with open(os.path.join(stub, "claude"), "w") as f:
            f.write("#!/bin/sh\nexit 0\n")
        os.chmod(os.path.join(stub, "claude"), 0o755)
        links = {"python3": sys.executable}
        links.update({t: shutil.which(t) for t in ("git", "uname", "dirname", "mkdir", "chmod", "date", "sed")})
        for name, target in links.items():
            if not os.path.lexists(os.path.join(stub, name)):
                os.symlink(target, os.path.join(stub, name))
        e = {"PATH": stub, "HOME": os.path.join(self.tmp, "home")}
        e.update(env)
        return subprocess.run([shutil.which("bash"), INSTALL, "--no-plugins", "--no-wiring", "--no-bypass", "--no-local-models"],
                              env=e, capture_output=True, text=True, timeout=120)

    def home(self, name):
        return os.path.join(self.tmp, name)

    def check(self, r, home):
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.isdir(os.path.join(home, ".git")), r.stdout + r.stderr)
        self.assertIn("Sampo is installed at " + home, r.stdout)


class InstallEnv(_InstallCase):
    def test_sampo_names(self):
        h = self.home("a")
        self.check(self.run_install(SAMPO_REPO=self.src, SAMPO_HOME=h), h)

    def test_foreman_names_still_work(self):
        h = self.home("b")
        self.check(self.run_install(FOREMAN_REPO=self.src, FOREMAN_HOME=h), h)

    def test_sampo_wins_when_both_set(self):
        h, other = self.home("c"), self.home("d")
        self.check(self.run_install(SAMPO_REPO=self.src, SAMPO_HOME=h, FOREMAN_REPO="/nonexistent", FOREMAN_HOME=other), h)
        self.assertFalse(os.path.exists(other))

    def test_existing_clone_found_by_foreman_home_is_updated(self):
        h = self.home("e")
        self.check(self.run_install(FOREMAN_REPO=self.src, FOREMAN_HOME=h), h)
        r = self.run_install(FOREMAN_HOME=h)  # no repo URL: only the update branch can succeed
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Updating " + h, r.stdout)

    def test_a_new_state_folder_is_private_even_under_a_group_writable_umask(self):
        """T-2282: prove's trust reads the state folder only when it is the user's own; a umask 002 (the private-group
        default on Fedora and RHEL) must not leave it 0o775."""
        h = self.home("f")
        old = os.umask(0o002)
        try:
            r = self.run_install(SAMPO_REPO=self.src, SAMPO_HOME=h)
        finally:
            os.umask(old)
        self.check(r, h)
        self.assertEqual(os.stat(os.path.join(h, "state")).st_mode & 0o777, 0o700)

    def test_desktop_repo_names(self):
        # only the one assignment line is run: the rest of install.sh would install things
        for env, want in (({"SAMPO_DESKTOP_REPO": "x/new"}, "x/new"), ({"FOREMAN_DESKTOP_REPO": "x/old"}, "x/old"),
                          ({"SAMPO_DESKTOP_REPO": "x/new", "FOREMAN_DESKTOP_REPO": "x/old"}, "x/new")):
            with self.subTest(env):
                r = subprocess.run(["bash", "-c", 'eval "$(grep "^SAMPO_DESKTOP_REPO=" "$0")"; echo "$SAMPO_DESKTOP_REPO"', INSTALL],
                                   env=dict(env, PATH="/usr/bin:/bin"), capture_output=True, text=True)
                self.assertEqual(r.stdout.strip(), want, r.stderr)


def _bin(d, name):
    """A plugin/bin folder under a Foreman-named checkout with both commands in it."""
    folder = os.path.join(d, name, "plugin", "bin")
    os.makedirs(folder)
    for cmd in ("fm", "sampo"):
        with open(os.path.join(folder, cmd), "w") as f:
            f.write("#!/bin/sh\n")
    return folder


def _cache(d, mkt, plugin, version):
    """A plugin version as Claude Code's cache holds it, <cache>/<marketplace>/<plugin>/<version>/: the plugin's files sit
    at the version level, so its commands are bin/fm and bin/sampo, with no plugin/ folder (T-4867)."""
    folder = os.path.join(d, "plugins", "cache", mkt, plugin, version, "bin")
    os.makedirs(folder)
    for cmd in ("fm", "sampo"):
        with open(os.path.join(folder, cmd), "w") as f:
            f.write("#!/bin/sh\n")
    return folder


class Links(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, True)
        self.bin = _bin(self.d, "foreman")
        self.fm = os.path.join(self.d, "home", ".local", "bin", "fm")
        self.sampo = os.path.join(os.path.dirname(self.fm), "sampo")

    def test_path_gets_both_commands_on_a_clean_install(self):
        made = setup.ensure_fm_link(self.fm, os.path.join(self.bin, "fm"))
        self.assertEqual(made, self.fm, "the fm link is still what the caller gets back")
        self.assertEqual(os.readlink(self.fm), os.path.join(self.bin, "fm"))
        self.assertEqual(os.readlink(self.sampo), os.path.join(self.bin, "sampo"), "sampo is on PATH too")
        self.assertIsNone(setup.ensure_fm_link(self.fm, os.path.join(self.bin, "fm")), "a second run changes nothing")

    def test_path_sampo_alone_is_made_when_fm_was_there_already(self):
        os.makedirs(os.path.dirname(self.fm))
        os.symlink(os.path.join(self.bin, "fm"), self.fm)  # an install from before sampo was linked
        self.assertEqual(setup.ensure_fm_link(self.fm, os.path.join(self.bin, "fm")), self.sampo)
        self.assertTrue(os.path.islink(self.sampo))

    def test_path_leaves_anyone_elses_sampo_alone(self):
        os.makedirs(os.path.dirname(self.fm))
        with open(self.sampo, "w") as f:  # a file: another tool called sampo
            f.write("#!/bin/sh\n")
        setup.ensure_fm_link(self.fm, os.path.join(self.bin, "fm"))
        self.assertFalse(os.path.islink(self.sampo), "a file stays")
        os.remove(self.sampo)
        os.symlink("/nonexistent/other-tool/bin/sampo", self.sampo)
        setup.ensure_fm_link(self.fm, os.path.join(self.bin, "fm"))
        self.assertEqual(os.readlink(self.sampo), "/nonexistent/other-tool/bin/sampo", "someone else's broken link stays")
        os.remove(self.sampo)
        other = _bin(self.d, "other")
        os.symlink(os.path.join(other, "sampo"), self.sampo)
        setup.ensure_fm_link(self.fm, os.path.join(self.bin, "fm"))
        self.assertEqual(os.readlink(self.sampo), os.path.join(other, "sampo"), "a working link elsewhere stays")

    def test_path_sampo_link_of_a_removed_version_is_repointed(self):
        os.makedirs(os.path.dirname(self.fm))
        os.symlink(os.path.join(self.d, "cache", "foreman", "0.9.1", "plugin", "bin", "sampo"), self.sampo)
        setup.ensure_fm_link(self.fm, os.path.join(self.bin, "fm"))
        self.assertEqual(os.readlink(self.sampo), os.path.join(self.bin, "sampo"))

    def test_path_only_a_whole_path_component_makes_a_dangling_link_ours(self):  # T-4841 review
        """A user or folder merely containing "sampo" is not a Sampo checkout: `/home/sampo/x/plugin/bin/fm` is
        someone else's dangling link and stays. Ours: a folder named foreman or sampo, with at most one
        version folder (the plugin cache) under it, then plugin/bin/fm or sampo."""
        os.makedirs(os.path.dirname(self.fm))
        for theirs in ("/nonexistent/home/sampo/x/plugin/bin/fm", "/nonexistent/u/sampo-other/plugin/bin/fm",
                       "/nonexistent/u/mysampo/plugin/bin/fm", "/nonexistent/u/foreman-dev/plugin/bin/fm",
                       "/nonexistent/u/foreman/plugin/bin/fm.old"):
            os.symlink(theirs, self.fm)
            self.assertIsNone(setup._link_one(self.fm, os.path.join(self.bin, "fm")), theirs)
            self.assertEqual(os.readlink(self.fm), theirs, f"{theirs} stays")
            os.remove(self.fm)
        for ours in ("/nonexistent/u/foreman/plugin/bin/fm", "/nonexistent/u/sampo/plugin/bin/fm",
                     "/nonexistent/cache/foreman/0.9.1/plugin/bin/fm", "foreman/plugin/bin/fm"):
            os.symlink(ours, self.fm)
            self.assertEqual(setup._link_one(self.fm, os.path.join(self.bin, "fm")), self.fm, ours)
            self.assertEqual(os.readlink(self.fm), os.path.join(self.bin, "fm"), f"{ours} is repointed")
            os.remove(self.fm)

    def test_path_cache_links_are_repointed_after_a_version_bump(self):  # T-4867
        for name in ("sampo", "foreman"):  # the plugin's name now, then the one it had before the rename
            with self.subTest(name=name):
                for lk in (self.fm, self.sampo):
                    if os.path.lexists(lk):
                        os.remove(lk)
                old, new = _cache(self.d, name, name, "0.1.0"), _cache(self.d, name, name, "0.2.0")
                os.makedirs(os.path.dirname(self.fm), exist_ok=True)
                os.symlink(os.path.join(old, "fm"), self.fm)
                os.symlink(os.path.join(old, "sampo"), self.sampo)
                shutil.rmtree(os.path.dirname(old))  # the plugin update removed 0.1.0: both links dangle now
                self.assertEqual(setup.ensure_fm_links(self.fm, os.path.join(new, "fm")), [self.fm, self.sampo])
                self.assertEqual(os.readlink(self.fm), os.path.join(new, "fm"))
                self.assertEqual(os.readlink(self.sampo), os.path.join(new, "sampo"))

    def test_path_cache_link_of_another_marketplace_or_plugin_stays(self):  # T-4867
        _cache(self.d, "foreman", "foreman", "0.2.0")
        os.makedirs(os.path.dirname(self.fm))
        for theirs in (os.path.join(self.d, "plugins", "cache", "acme", "foreman", "0.1.0", "bin", "fm"),
                       os.path.join(self.d, "plugins", "cache", "foreman", "sampo-ui", "0.1.0", "bin", "fm")):
            os.symlink(theirs, self.fm)  # dangling: another marketplace's foreman, and this one's sampo-ui
            self.assertIsNone(setup._link_one(self.fm, os.path.join(self.d, "plugins", "cache", "foreman", "foreman", "0.2.0", "bin", "fm")), theirs)
            self.assertEqual(os.readlink(self.fm), theirs)
            os.remove(self.fm)

    def test_path_no_sampo_beside_fm_means_only_fm(self):
        os.remove(os.path.join(self.bin, "sampo"))
        self.assertEqual(setup.ensure_fm_link(self.fm, os.path.join(self.bin, "fm")), self.fm)
        self.assertFalse(os.path.lexists(self.sampo), "nothing to link to")


class InstallScript(unittest.TestCase):
    def test_path_both_install_branches_run_the_link(self):
        with open(os.path.join(ROOT, "install.sh"), encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(text.count("setup.ensure_fm_link()"), 1, "one call, after the wiring branches, for both")
        wiring = text.index('if [ "$WIRING" = 1 ] && [ "$CLAUDE" = 1 ]')
        link = text.index("setup.ensure_fm_link()")
        self.assertGreater(link, wiring)
        self.assertIn("so any shell finds sampo", text)


# The step order and labels every install.sh test below relies on. A step is a function step_<name>() whose line
# above reads "# N. Title"; the README's "What install.sh does" list must give the same N and Title in the same order.
STEPS = [(1, "Python", "python"), (2, "Clone or update the repo", "repo"), (3, "Home migration", "migrate"),
         (4, "Curated plugins", "plugins"), (5, "Sampo plugin", "sampo_plugin"), (6, "Permission mode", "permission"),
         (7, "Wiring into ~/.claude", "wiring"), (8, "Foreman Desktop", "desktop"),
         (9, "Local embedding models", "local_models"), (10, "Native guard binary", "native")]


class InstallSteps(unittest.TestCase):
    def setUp(self):
        with open(INSTALL, encoding="utf-8") as f:
            self.text = f.read()
        self.lines = self.text.splitlines()

    def body(self, name):
        start = self.text.index(f"step_{name}() {{")
        return self.text[start:self.text.index("\n}\n", start)]

    def test_one_function_per_step_each_numbered_once(self):
        found = []
        for i, line in enumerate(self.lines):
            m = re.match(r"^step_(\w+)\(\) \{$", line)
            if m:
                label = re.match(r"^# (\d+)\. (.+)$", self.lines[i - 1])
                self.assertIsNotNone(label, f"step_{m.group(1)} has no '# N. Title' line above it")
                found.append((int(label.group(1)), label.group(2), m.group(1)))
        self.assertEqual(found, STEPS)

    def test_each_step_is_called_once_in_order(self):
        called = [m.group(1) for line in self.lines for m in [re.match(r"^step_(\w+)$", line)] if m]
        self.assertEqual(called, [name for _, _, name in STEPS])

    def test_chmod_runs_after_the_repo_checks(self):
        self.assertEqual(self.text.count('chmod +x "$SAMPO_HOME"/*.sh'), 1)
        body = self.body("repo")
        chmod = body.index('chmod +x "$SAMPO_HOME"/*.sh')
        self.assertGreater(chmod, body.index("set SAMPO_REPO="), "the placeholder check runs first")
        self.assertGreater(chmod, body.index("isn't a git repo"), "the not-a-git-repo check runs first")

    def test_an_unreadable_clone_returns_before_the_chmod(self):  # T-3883: chmod on a clone we do not own fails under set -e
        home = os.path.join(tempfile.mkdtemp(), "sampo")
        self.addCleanup(shutil.rmtree, os.path.dirname(home), True)
        os.makedirs(os.path.join(home, ".git"))  # a .git that git cannot read
        script = os.path.join(home, "setup-plugins.sh")
        open(script, "w").close()
        os.chmod(script, 0o644)
        sh = ("set -euo pipefail\nsay() { :; }\nok() { :; }\ndie() { echo died; exit 9; }\n"
              "skip() { echo \"skip: $*\"; }\n"
              f"SAMPO_HOME={home!r}\nSAMPO_REPO=x\n" + self.body("repo") + "\n}\nstep_repo\necho finished\n")
        r = subprocess.run(["bash", "-c", sh], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("finished", r.stdout)
        self.assertEqual(os.stat(script).st_mode & 0o111, 0, "chmod ran on a clone git could not read")
        self.assertFalse(os.path.exists(os.path.join(home, "local")), "the mkdir ran on a clone git could not read")


class InstallOutput(_InstallCase):
    def test_done_skipped_and_summary_lines(self):
        h = self.home("g")
        r = self.run_install(SAMPO_REPO=self.src, SAMPO_HOME=h)
        self.check(r, h)
        out = r.stdout
        self.assertRegex(out, r"(?m)^  ✓ cloned ")
        self.assertRegex(out, r"(?m)^  • .*--no-plugins")
        self.assertRegex(out, r"(?m)^  • .*--no-wiring")
        self.assertRegex(out, r"(?m)^Summary: \d+ done, \d+ skipped, \d+ need you")
        self.assertRegex(out, r"(?m)^Done: .*cloned ")
        self.assertRegex(out, r"(?m)^Skipped: .*--no-plugins.*--no-wiring")
        self.assertRegex(out, r"(?m)^Next: ")

    def test_an_explicit_home_is_not_moved_by_the_installer(self):
        log = os.path.join(self.tmp, "migrate.log")
        bin_dir = os.path.join(self.src, "plugin", "bin")
        os.makedirs(bin_dir)
        with open(os.path.join(bin_dir, "sampo"), "w", encoding="utf-8") as f:
            f.write('import os, sys\n'
                    'with open(os.environ["SAMPO_TEST_LOG"], "a") as f:\n'
                    '    f.write(" ".join(sys.argv[1:]) + "\\n")\n'
                    'print("already migrated; nothing changed")\n')
        subprocess.run(GIT + ["-C", self.src, "add", "."], check=True, capture_output=True)
        subprocess.run(GIT + ["-C", self.src, "commit", "-q", "-m", "fake sampo"], check=True, capture_output=True)
        h = self.home("mig")
        r = self.run_install(SAMPO_REPO=self.src, SAMPO_HOME=h, SAMPO_TEST_LOG=log)
        self.check(r, h)
        self.assertFalse(os.path.exists(log), "a move belongs to sampo migrate home, never an install")

    def test_update_pulls_only_on_main(self):
        h = self.home("h")
        self.check(self.run_install(SAMPO_REPO=self.src, SAMPO_HOME=h), h)
        subprocess.run(GIT + ["-C", h, "checkout", "-q", "-b", "feature"], check=True, capture_output=True)
        r = self.run_install(SAMPO_HOME=h)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"(?m)^  • not pulled: .*feature, not main")

    def test_unreadable_git_repo_skips_the_pull_and_still_finishes(self):  # review T-3883: set -e exited at git status
        h = self.home("u")
        self.check(self.run_install(SAMPO_REPO=self.src, SAMPO_HOME=h), h)
        r = self.run_install(SAMPO_HOME=h, GIT_DIR=os.path.join(self.tmp, "no-such-git-dir"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"(?m)^  • not pulled: ")
        self.assertRegex(r.stdout, r"(?m)^Summary: ")


class InstallDocsAgree(unittest.TestCase):
    SENTENCE = ("To pick up an install or update, run `/reload-plugins` in Claude Code; after a plugin move "
                "(`sampo migrate plugins`), restart Claude Code instead.")

    def read(self, name):
        with open(os.path.join(ROOT, name), encoding="utf-8") as f:
            return f.read()

    def test_readme_and_install_md_give_the_same_reload_instruction(self):
        for name in ("README.md", "INSTALL.md"):
            self.assertIn(self.SENTENCE, self.read(name), name)

    def test_T_3880_install_step_labels_and_no_native_references_agree(self):
        labels = re.findall(r"^# (\d+)\. ", self.read("install.sh"), re.M)
        self.assertEqual([int(n) for n in labels], list(range(1, len(STEPS) + 1)))
        native = next(n for n, _, step in STEPS if step == "native")
        for name in ("install.sh", "README.md"):
            self.assertRegex(self.read(name), rf"--no-native.*\bstep {native}\b", name)

    def test_readme_install_list_matches_the_step_order(self):
        readme = self.read("README.md")
        start = readme.index("**What `install.sh` does:**")
        section = readme[start:readme.index("\n## ", start)]
        listed = [(int(n), title) for n, title in re.findall(r"^(\d+)\. \*\*([^*]+)\*\*", section, re.M)]
        self.assertEqual(listed, [(n, title) for n, title, _ in STEPS])


if __name__ == "__main__":
    unittest.main()
