"""fm doctor: each check passes on good fixtures and fails on bad ones; the command runs end to end."""
import contextlib
import datetime
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
import unittest.mock
from unittest import mock

from helpers import PLUGIN, ForemanTestCase, git_repo, recorded_exam

from sampo import core as c
from sampo import doctor as d
from sampo import setup


class _TmpDir(unittest.TestCase):
    """A temporary folder and write(); no tests of its own, so a class built on it runs only its own (T-3814)."""
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.t = os.path.realpath(self._tmp.name)
        # T-13534: its own FOREMAN_HOME, as the other tests have: with none, state_dir() read the real home, and in a
        # sandbox (unwritable there) copied all of it into the class's /tmp
        self._home = unittest.mock.patch.dict(os.environ, {"FOREMAN_HOME": os.path.join(self.t, "fhome")})
        self._home.start()
        os.makedirs(os.path.join(self.t, "fhome"))

    def tearDown(self):
        self._home.stop()
        self._tmp.cleanup()

    def write(self, rel, text):
        path = os.path.join(self.t, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        return path


class AdoptedRunner(_TmpDir):
    def test_only_adopted_sampo_runs_are_named_and_counted_without_printing_argv(self):
        from sampo import cli, lanes
        root = os.path.join(self.t, "sampo")
        lane = root + ".lanes/T-9"
        for pid, cmd in [(42, "python3\0-I\0plugin/tests/run.py\0private\0"),
                         (43, "python3\0-c\0plugin/tests/run.py\0"),
                         (44, "python3\0plugin/tests/run.py\0")]:
            self.write(f"{pid}/cmdline", cmd)
        self.write("1/comm", "systemd\n")
        self.write("2/comm", "bash\n")
        os.mkdir(os.path.join(self.t, f"sampo-slots-{os.getuid()}"), 0o700)
        table = [(42, lane), (43, root), (44, root), (45, "/elsewhere")]
        patch = unittest.mock.patch
        with patch.object(d, "PLUGIN", root + "/plugin"), patch.dict(os.environ, XDG_RUNTIME_DIR=self.t), \
                patch.object(lanes, "proc_table", return_value=table), \
                patch.object(c, "_proc_info", side_effect=lambda pid: (2 if pid == 44 else 1, 1, "4")), \
                patch.object(cli, "_run_timing") as timing:
            pool = os.path.join(self.t, f"sampo-slots-{os.getuid()}")
            timing.return_value.slot_path.return_value = pool
            timing.return_value.slot_count.return_value = 3
            timing.return_value.slot_holders.return_value = {0: 42, 1: 42, 2: 43}
            result = d.check_adopted_runners(self.t)
            self.assertEqual(result.status, "WARN")
            self.assertIn("pid 42 (2 slots)", result.detail)
            timing.return_value.slot_holders.assert_called_once_with(pool, 3)
            timing.return_value._slot_folder.assert_not_called()
            for text in ("private", "43", "44", "45", lane):
                self.assertNotIn(text, result.detail)
            table.pop(0)
            self.assertEqual(d.check_adopted_runners(self.t).status, "PASS")
            timing.assert_called_once()


class Checks(_TmpDir):
    def test_state_is_this_folders_own_never_the_real_home(self):  # T-13534: with no FOREMAN_HOME, state_dir() read the real home
        self.assertTrue(c.foreman_home().startswith(self.t), c.foreman_home())
        self.assertTrue(c.state_dir().startswith(self.t), c.state_dir())

    def test_every_child_keeps_its_state_read_only_when_the_caller_has_no_value(self):
        # T-13534: a clean launcher must not enable a fallback copy of the real state.
        import run
        with unittest.mock.patch.dict(os.environ):
            os.environ.pop("FOREMAN_STATE_FALLBACK", None)
            child = run.child_env(self.t)
        self.assertEqual(child.get("FOREMAN_STATE_FALLBACK"), "0")
        self.assertEqual(child.get("FOREMAN_HOME"), os.path.join(self.t, "fhome"))

    def test_claude_code_features(self):
        # T-0785: a feature the installed Claude Code is too old for silently does nothing; only used features count
        self.write("pl/agents/a.md", "---\nname: a\nomitClaudeMd: true\n---\n")
        self.write("pl/hooks/hooks.json", '{"hooks": {"Stop": [{"hooks": [{"onFailure": "block"}]}]}}')
        pl = os.path.join(self.t, "pl")
        import warnings
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always", ResourceWarning)
            r = d.check_cc_features((2, 1, 100), pl)
        self.assertFalse([str(w.message) for w in seen if issubclass(w.category, ResourceWarning)])
        self.assertEqual(r.status, "WARN")
        self.assertIn("omitClaudeMd", r.detail)
        self.assertIn("onFailure", r.detail)
        self.assertNotIn("monitors", r.detail)
        self.assertNotIn("sessionTitle", r.detail)
        self.assertEqual(d.check_cc_features((2, 1, 299), pl).status, "PASS")
        self.assertEqual(d.check_cc_features((), pl).status, "PASS")  # unknown version: nothing to compare

    def test_the_manifest_declares_a_claude_code_floor_the_doctor_reads(self):
        # T-10929: engines["claude-code"] in plugin.json: Claude Code 2.1.323 does not load a plugin outside its range
        floor = d.cc_floor()
        self.assertIsNotNone(floor, "plugin/.claude-plugin/plugin.json names no engines.claude-code")
        self.assertGreaterEqual(floor, (2, 1, 292))  # the hook events and payload fields Sampo relies on arrive by then
        self.write("pl/.claude-plugin/plugin.json", '{"engines": {"claude-code": ">=2.1.292"}}')
        pl = os.path.join(self.t, "pl")
        self.assertEqual(d.cc_floor(pl), (2, 1, 292))
        r = d.check_cc_features((2, 1, 291), pl)
        self.assertEqual((r.status, "engines" in r.detail), ("WARN", True))
        self.assertEqual(d.check_cc_features((2, 1, 292), pl).status, "PASS")
        self.write("pl/.claude-plugin/plugin.json", '{"engines": {"claude-code": "^2"}}')
        self.assertIsNone(d.cc_floor(pl))  # a range it cannot read is no floor, not a crash

    def test_subagent_stop_once_per_subagent(self):
        # T-3341: before 2.1.311 SubagentStop fired more than once per subagent, so budget rows overcount
        self.write("pl/hooks/hooks.json", '{"hooks": {"SubagentStop": [{"hooks": []}]}}')
        pl = os.path.join(self.t, "pl")
        r = d.check_cc_features((2, 1, 310), pl)
        self.assertEqual(r.status, "WARN")
        self.assertIn("SubagentStop", r.detail)
        self.assertEqual(d.check_cc_features((2, 1, 318), pl).status, "PASS")

    def test_every_agent_names_effort(self):
        import glob
        for f in glob.glob(os.path.join(d.PLUGIN, "agents", "*.md")):
            self.assertIn("effort", d._frontmatter(f) or {}, f)  # frontmatter only, not the prompt body

    def test_upstream_issues(self):
        # T-1076: a recurring error that is a known Claude Code bug is named with the version that fixes it
        url = "https://github.com/anthropics/claude-code/issues/25990"
        issues = [{"id": "zsh-heredoc", "pattern": r"can't create temp file for here document", "issue_url": url,
                   "fixed_in": "2.1.47", "note": "sandboxed zsh heredocs"}]
        text = "(eval):1: can't create temp file for here document: read-only file system"
        before, after = "2026-10-01T00:00:00Z", "2026-10-03T00:00:00Z"
        update = c.parse_ts("2026-10-02T00:00:00Z").timestamp()  # the installed Claude Code arrived
        err = (after, text)
        r = d.check_upstream([err, (after, "other"), err], (2, 1, 40), issues, update)
        self.assertEqual(r.status, "WARN")
        self.assertIn(url, r.detail)
        self.assertIn("seen 2×", r.detail)
        self.assertIn("fixed in 2.1.47", r.detail)
        self.assertIn("claude update", r.detail)
        r = d.check_upstream([err, err], (2, 1, 50), issues, update)
        self.assertEqual(r.status, "WARN")
        self.assertIn("recurs", r.detail)
        self.assertNotIn("claude update", r.detail)
        # review: errors from before the update that fixed them don't recur; when the update time is unknown, say so
        self.assertEqual(d.check_upstream([(before, text)] * 3 + [err], (2, 1, 50), issues, update).status, "PASS")
        r = d.check_upstream([(before, text)] * 2, (2, 1, 50), issues, 0)
        self.assertEqual(r.status, "WARN")
        self.assertIn("seen 2× in 7 days (possibly before an update)", r.detail)
        r = d.check_upstream([err, err], (), issues, update)
        self.assertIn("installed version unknown", r.detail)
        self.assertNotIn("claude update", r.detail)
        self.assertEqual(d.check_upstream([err], (2, 1, 40), issues, update).status, "PASS")  # once is not a pattern
        self.assertEqual(d.check_upstream([], (2, 1, 40), issues, update).status, "PASS")
        self.assertEqual(d.check_upstream([err, err], (2, 1, 40), [], update).status, "PASS")
        r = d.check_upstream([(after, text.upper()), err], (2, 1, 40), [dict(issues[0], fixed_in=None)], update)
        self.assertEqual(r.status, "WARN")  # case doesn't hide it; an open issue has no fix to name
        self.assertIn("no fix released", r.detail)
        # review: a bad entry is a finding, never a crashed doctor run
        r = d.check_upstream([err, err], (2, 1, 40), [{"id": "broken", "pattern": "("}, "junk"] + issues, update)
        self.assertEqual(r.status, "WARN")
        self.assertIn("broken", r.detail)
        self.assertIn(url, r.detail)

    def test_the_installed_claude_code_arrived_when_its_binary_did(self):
        binary = self.write("versions/2.1.301", "#!/bin/sh\n")
        os.chmod(binary, 0o755)
        os.makedirs(os.path.join(self.t, "bin"))
        os.symlink(binary, os.path.join(self.t, "bin", "claude"))
        self.assertEqual(d._cc_installed_at(os.path.join(self.t, "bin")), os.stat(binary).st_ctime)
        self.assertEqual(d._cc_installed_at(os.path.join(self.t, "none")), 0)  # not found: unknown

    def test_the_shipped_upstream_list_is_well_formed(self):
        with open(os.path.join(PLUGIN, "lib", "upstream-issues.json"), encoding="utf-8") as f:
            issues = json.load(f)
        self.assertIsInstance(issues, list)
        ids = [i["id"] for i in issues]
        self.assertEqual(len(ids), len(set(ids)))
        for i in issues:
            self.assertEqual(set(i), {"id", "pattern", "issue_url", "fixed_in", "note"}, i)
            re.compile(i["pattern"])
            self.assertRegex(i["issue_url"], r"^https://github\.com/anthropics/claude-code/issues/\d+$")
            self.assertTrue(i["fixed_in"] is None or re.fullmatch(r"\d+\.\d+\.\d+", i["fixed_in"]), i)

    def test_mod_release(self):
        # T-0191: every other session draws the installed foreman-ui; it lagged this repo (0.4.0 vs 0.5.0) unnoticed
        repo = os.path.join(self.t, "fhome")
        self.write("fhome/mods/sampo-ui/.claude-plugin/plugin.json", json.dumps({"name": "sampo-ui", "version": "0.5.0"}))
        self.write("fhome/mods/sampo-ui/hooks/register.tsx", "new panels\n")  # T-5059: test_mod_rename covers mods/foreman-ui
        inst = os.path.join(self.t, "cache", "foreman-ui", "0.4.0")
        self.write("cache/foreman-ui/0.4.0/hooks/register.tsx", "old rows\n")
        listing = self.write("home/.claude/plugins/installed_plugins.json", json.dumps(
            {"plugins": {"foreman-ui@foreman": [{"installPath": inst, "version": "0.4.0"}]}}))
        r = d.check_mod_release(repo, listing)
        self.assertEqual(r.status, "WARN")
        self.assertIn("0.4.0", r.detail)
        self.assertIn("0.5.0", r.detail)
        self.write("cache/foreman-ui/0.4.0/hooks/register.tsx", "new panels\n")  # released: the same code
        self.assertEqual(d.check_mod_release(repo, listing).status, "PASS")
        self.assertEqual(d.check_mod_release(repo, os.path.join(self.t, "none.json")).status, "PASS")  # not installed
        # T-1451: a directory marketplace is read in place (claude plugin list: "Read from" the checkout), so the
        # stale cache record isn't what any session draws
        self.write("cache/foreman-ui/0.4.0/hooks/register.tsx", "old rows\n")
        self.write("home/.claude/plugins/known_marketplaces.json", json.dumps(
            {"foreman": {"source": {"source": "directory", "path": repo + "/"}}}))
        r = d.check_mod_release(repo, listing)
        self.assertEqual(r.status, "PASS", r.detail)
        self.assertIn("in place", r.detail)
        self.write("home/.claude/plugins/known_marketplaces.json", json.dumps(
            {"foreman": {"source": {"source": "github", "repo": "x/foreman"}}}))
        self.assertEqual(d.check_mod_release(repo, listing).status, "WARN")

    def test_low_disk_warns(self):
        # T-1450: the disk filled on 2026-10-22 and hooks failed writing state (ENOSPC) with no warning first
        import collections
        from sampo import core
        Usage = collections.namedtuple("Usage", "total used free")
        for n in range(3):
            self.write(f"volt/.claude/worktrees/agent-{n}/f", "x")
        self.write("gitter/.claude/worktrees/agent-0/f", "x")
        os.makedirs(os.path.join(self.t, "quiet"))
        # T-4605: each project has a real state folder: with "" a load of its briefs wrote briefs-closed.json into the
        # working directory (plugin/tests), and one was committed by accident
        projects = [(core.Project(name, os.path.join(self.t, name), os.path.join(self.t, "state", name)), {})
                    for name in ("volt", "gitter", "quiet")]
        for p, _ in projects:
            os.makedirs(p.dir)
        here = set(os.listdir(os.path.dirname(os.path.abspath(__file__))))
        low = d.check_disk(self.t, lambda _: Usage(900e9, 893e9, 7e9), projects)
        self.assertEqual(set(os.listdir(os.path.dirname(os.path.abspath(__file__)))), here,
                         "the disk check left a file in the tests folder")
        self.assertEqual(low.status, "WARN")
        self.assertIn("7 GB free", low.detail)
        self.assertIn("volt 3", low.detail)
        self.assertIn("gitter 1", low.detail)
        self.assertNotIn("quiet", low.detail)
        self.assertEqual(d.check_disk(self.t, lambda _: Usage(900e9, 600e9, 300e9), projects).status, "PASS")
        # T-4543: the bar rose to 10% or 40 GB free, and under 5 GB is a failure (test_disk_pressure has the edges)
        self.assertEqual(d.check_disk(self.t, lambda _: Usage(100e9, 88e9, 12e9), projects).status, "WARN")
        self.assertEqual(d.check_disk(self.t, lambda _: Usage(2000e9, 1985e9, 15e9), projects).status, "WARN",
                         "under 10% free is low even with 15 GB left")
        self.assertEqual(d.check_disk(self.t, lambda _: Usage(900e9, 898e9, 2e9), projects).status, "FAIL")

    def test_a_busy_machine_skips_hook_timing(self):
        # T-0367: at load 35 JARVIS spent 21 s on 136 timed hook runs, and slow numbers there say nothing of the hooks
        bench = {"Stop": {"p95": 900, "budget": 150, "ok": False, "exit_codes": [0]}}
        r = d.check_hook_latency(bench, busy="load 35.1 on 16 cores")
        self.assertEqual((r.status, "not measured" in r.detail), ("WARN", True))
        self.assertEqual(d.check_hook_latency(bench).status, "FAIL")
        self.assertEqual(d.bench_runs("load 35.1 on 16 cores"), 1)
        self.assertEqual(d.bench_runs(None), 5)

    def test_cpu_pressure_counts_as_busy_before_the_load_average_catches_up(self):
        # T-1219: 16 CPU burners left the 1-minute load at 13.8 on 16 cores while the bench ran slow and doctor failed
        from unittest import mock
        psi = os.path.join(self.t, "cpu")
        with open(psi, "w") as f:
            f.write("some avg10=28.72 avg60=14.95 avg300=16.51 total=17932752381\n")
        with mock.patch.object(d, "PSI_CPU", psi), mock.patch.object(d.os, "getloadavg", lambda: (3.0, 3.0, 3.0)), \
                mock.patch.object(d.os, "cpu_count", lambda: 16):
            self.assertIn("cpu pressure", d.busy() or "")
            with open(psi, "w") as f:
                f.write("some avg10=1.20 avg60=0.90 avg300=0.50 total=1\n")
            self.assertIsNone(d.busy())
        with mock.patch.object(d, "PSI_CPU", os.path.join(self.t, "absent")), \
                mock.patch.object(d.os, "getloadavg", lambda: (40.0, 40.0, 40.0)), \
                mock.patch.object(d.os, "cpu_count", lambda: 16):
            self.assertIn("load", d.busy() or "")  # no PSI (macOS): the load average still decides
        # T-3814: the SLO row's bar (0.5 per CPU): at 0.5-1.5 a hook's p95 runs 174-269 ms against 103-121 under it,
        # and a train's doctor gate failed on SessionStart p95 189 and 156 ms (budget 150) at that load, 2026-11-08
        for load, want in ((10.0, True), (7.0, False)):
            with mock.patch.object(d, "PSI_CPU", os.path.join(self.t, "absent")), \
                    mock.patch.object(d.os, "getloadavg", lambda load=load: (load, load, load)), \
                    mock.patch.object(d.os, "cpu_count", lambda: 16):
                self.assertEqual(bool(d.busy()), want, load)
        # T-3982: the 1-minute load had dipped to 2 while the 5-minute load held at 40: a train's doctor gate judged calm
        with mock.patch.object(d, "PSI_CPU", os.path.join(self.t, "absent")), \
                mock.patch.object(d.os, "getloadavg", lambda: (2.0, 40.0, 40.0)), \
                mock.patch.object(d.os, "cpu_count", lambda: 16):
            self.assertIn("load 40.0", d.busy() or "")

    def test_python_below_the_floor_fails(self):
        for v, want in [((3, 12, 3), "FAIL"), ((3, 13, 0), "FAIL"), ((3, 12, 7), "PASS"), ((3, 14, 7), "PASS")]:
            self.assertEqual(d.check_python(v).status, want, v)
        self.assertIn("3.12.7", d.check_python((3, 10, 12)).detail)
        # T-0368: below the floor, Foreman runs under a supported interpreter it found, and says which
        r = d.check_python((3, 11, 2), refresh=lambda: "/u/.local/bin/python3.12")
        self.assertEqual((r.status, "/u/.local/bin/python3.12" in r.detail), ("WARN", True))
        r = d.check_python((3, 12, 14), child=True)
        self.assertEqual((r.status, "runs under" in r.detail), ("WARN", True))

    def test_fm_link_says_whether_fm_works_in_any_shell(self):
        # T-1324: an install from before T-0853 had no ~/.local/bin/fm, so fm worked only inside Claude Code
        bin_, target = os.path.join(self.t, "bin"), os.path.join(self.t, "plugin-bin-fm")
        os.makedirs(bin_)
        with open(target, "w") as f:
            f.write("#!/bin/sh\n")
        link = os.path.join(bin_, "fm")
        r = d.check_fm_link(link, target, bin_, shell=False)
        self.assertEqual(r.status, "WARN")
        self.assertIn("fm install-user", r.detail)
        os.symlink(target, link)
        self.assertEqual(d.check_fm_link(link, target, bin_, shell=False).status, "PASS")
        r = d.check_fm_link(link, target, "/usr/bin", shell=False)
        self.assertEqual(r.status, "WARN")
        self.assertIn("PATH", r.detail)
        os.unlink(link)
        os.symlink("/elsewhere/fm", link)
        r = d.check_fm_link(link, target, bin_, shell=False)
        self.assertEqual(r.status, "WARN")
        self.assertIn("/elsewhere/fm", r.detail)

    def test_a_login_shell_that_cant_find_fm_fails_with_the_profile_line(self):  # T-1333
        target = os.path.join(self.t, "plugin-bin-fm")
        with open(target, "w") as f:
            f.write("#!/bin/sh\n")
        link = os.path.join(self.t, "bin", "fm")
        os.makedirs(os.path.dirname(link))
        os.symlink(target, link)

        def shell(name, prints):
            path = os.path.join(self.t, name)
            with open(path, "w") as f:
                f.write(f"#!/bin/sh\n[ \"$PATH\" = /usr/bin:/bin ] || exit 9\n{'echo ' + prints if prints else 'exit 1'}\n")
            os.chmod(path, 0o755)
            return path
        r = d.check_fm_link(link, target, shell=shell("bash", None))
        self.assertEqual(r.status, "FAIL", r)
        self.assertIn('export PATH="$HOME/.local/bin:$PATH"', r.detail)
        self.assertIn("~/.bash_profile", r.detail)
        self.assertIn("~/.zprofile", d.check_fm_link(link, target, shell=shell("zsh", None)).detail)
        self.assertEqual(d.check_fm_link(link, target, shell=shell("sh", link)).status, "PASS")
        r = d.check_fm_link(link, target, shell=shell("dash", "/usr/local/bin/fm"))
        self.assertEqual(r.status, "FAIL", "another fm comes first")
        self.assertIn("/usr/local/bin/fm", r.detail)

    def test_sampo_link_is_checked_like_fm_and_only_warns(self):  # T-4841 review
        bin_ = os.path.join(self.t, "bin")
        target = os.path.join(self.t, "plugin-bin-sampo")
        os.makedirs(bin_)
        with open(target, "w") as f:
            f.write("#!/bin/sh\n")
        link = os.path.join(bin_, "sampo")

        def shell(name, prints):
            path = os.path.join(self.t, name)
            with open(path, "w") as f:
                f.write(f"#!/bin/sh\n[ \"$PATH\" = /usr/bin:/bin ] || exit 9\n"
                        f"case \"$*\" in *'command -v sampo'*) ;; *) exit 8;; esac\n{'echo ' + prints if prints else 'exit 1'}\n")
            os.chmod(path, 0o755)
            return path
        r = d.check_sampo_link(link, target, bin_, shell=False)
        self.assertEqual((r.name, r.status), ("sampo link", "WARN"), "no link yet")
        self.assertIn("install", r.detail)
        os.symlink(target, link)
        self.assertEqual(d.check_sampo_link(link, target, bin_, shell=False).status, "PASS")
        self.assertEqual(d.check_sampo_link(link, target, "/usr/bin", shell=False).status, "WARN", "dir not on PATH")
        self.assertEqual(d.check_sampo_link(link, target, shell=shell("sh", link)).status, "PASS")
        r = d.check_sampo_link(link, target, shell=shell("dash", "/usr/local/bin/sampo"))
        self.assertEqual(r.status, "WARN", "a different sampo wins in a login shell: a warning, fm's check does the failing")
        self.assertIn("/usr/local/bin/sampo", r.detail)
        self.assertEqual(d.check_sampo_link(link, target, shell=shell("bash", None)).status, "WARN", "none found")
        os.unlink(link)
        os.symlink("/elsewhere/sampo", link)
        r = d.check_sampo_link(link, target, bin_, shell=False)
        self.assertEqual(r.status, "WARN")
        self.assertIn("/elsewhere/sampo", r.detail)
        os.unlink(target)
        self.assertEqual(d.check_sampo_link(link, target, bin_, shell=False).status, "PASS", "no sampo file: nothing to link")

    def test_settings_json(self):
        good = self.write("good.json", '{"a": 1}')
        bad = self.write("bad.json", "{nope")
        self.assertEqual(d.check_settings_json([good]).status, "PASS")
        r = d.check_settings_json([good, bad, os.path.join(self.t, "missing.json")])
        self.assertEqual(r.status, "FAIL")
        self.assertIn("bad.json", r.detail)

    def test_footprint(self):
        rules = self.write("rules.md", "# r\n" + "x\n" * 60)
        md = self.write("CLAUDE.md", "# me\n<!-- foreman:begin -->\n# Foreman\nline\n<!-- foreman:end -->\n")
        self.assertEqual(d.check_footprint(rules, md).status, "PASS")
        long_rules = self.write("long.md", "# r\n" + "x\n" * 90)
        self.assertEqual(d.check_footprint(long_rules, md).status, "FAIL")

    def test_frontmatter(self):
        self.assertEqual(d.check_frontmatter(PLUGIN).status, "PASS")
        root = os.path.join(self.t, "plug")
        self.write("plug/skills/x/SKILL.md", "---\nname: x\ndescription: does things well enough\n---\nbody\n")
        self.write("plug/agents/a.md", "---\nname: a\ndescription: agent\ntools: Read, Write\n---\n1500 characters\n")
        r = d.check_frontmatter(root)
        self.assertEqual(r.status, "FAIL")
        self.assertIn("Write", r.detail)
        self.write("plug/skills/y/SKILL.md", "no frontmatter here\n")
        self.assertIn("y", d.check_frontmatter(root).detail)
        # T-0768: Claude Code ignores a mistyped effort, maxTurns or omitClaudeMd, so the saving silently never happens
        for field in ("effort: lo", "maxTurns: 0", "omitClaudeMd: yes", "autoCompactWindow: 150k",
                      "autoCompactWindow: ²"):  # isdigit() but int() raises
            self.write("plug/agents/a.md", f"---\nname: a\ndescription: agent\ntools: Read\n{field}\n---\nbody\n")
            self.assertIn(field.split(":")[0], d.check_frontmatter(root).detail, field)
        self.write("plug/agents/a.md", "---\nname: a\ndescription: agent\ntools: Read\neffort: low\nmaxTurns: 20\n"
                                       "omitClaudeMd: true\nautoCompactWindow: 150000\n---\nbody\n")
        self.assertNotIn("a.md", d.check_frontmatter(root).detail)

    def test_every_agent_pins_its_compact_window_at_150k(self):
        # T-1797: from CC 2.1.312 a subagent's autoCompactWindow lowers CLAUDE_CODE_AUTO_COMPACT_WINDOW (the lead's
        # window, T-10931); an agent with no pin re-reads up to the lead's window a reply. scout is pinned too.
        folder = os.path.join(d.PLUGIN, "agents")
        agents = sorted(f for f in os.listdir(folder) if f.endswith(".md"))
        self.assertTrue(agents)
        for f in agents:
            with open(os.path.join(folder, f), encoding="utf-8") as fh:
                head = fh.read().split("\n---", 1)[0]
            self.assertRegex(head, r"(?m)^autoCompactWindow: 150000$", f)
        self.assertIn("agent autoCompactWindow", [x[0] for x in d.CC_FEATURES if x[1] == (2, 1, 312)])
        self.assertIn("Monitor under the Bash guard", [x[0] for x in d.CC_FEATURES if x[1] == (2, 1, 314)])  # T-3360

    def test_a_skill_that_breaks_the_agent_skills_spec_fails(self):
        # T-1396: name 1-64 lowercase letters, digits and single hyphens, equal to its folder; description 1-1024
        root = os.path.join(self.t, "plug")
        self.write("plug/skills/good/SKILL.md", "---\nname: good\ndescription: does one thing well\n---\nbody\n")
        self.assertEqual(d.check_frontmatter(root).status, "PASS")
        for folder, name, desc, why in (("Bad_Name", "Bad_Name", "fine", "breaks the spec"),
                                        ("x", "y", "fine", "doesn't match its folder"),
                                        ("a" * 65, "a" * 65, "fine", "over 64 characters"),
                                        ("long", "long", "d" * 1025, "description over 1,024"),
                                        ("greedy", "greedy", "Use for every task.", "over-broad description")):
            with self.subTest(why):
                self.write(f"plug/skills/{folder}/SKILL.md", f"---\nname: {name}\ndescription: {desc}\n---\nbody\n")
                r = d.check_frontmatter(root)
                self.assertEqual(r.status, "FAIL")
                self.assertIn(why, r.detail)
                shutil.rmtree(os.path.join(root, "skills", folder))

    def test_skill_descriptions_are_in_task_terms_and_distinct(self):
        # T-1698: the model sees only name and description, so Foreman jargon or two near-copies leave a skill unused
        root = os.path.join(self.t, "plug")
        pre = "---\nname: %s\ndescription: %s\n%s---\nbody\n"
        self.write("plug/skills/a/SKILL.md", pre % ("a", "Use whenever you are about to report where work stands", ""))
        self.assertEqual(d.check_frontmatter(root).status, "PASS")
        self.write("plug/skills/b/SKILL.md", pre % ("b", "Use when STATE says tidy is overdue", ""))
        r = d.check_frontmatter(root)
        self.assertEqual(r.status, "FAIL")
        self.assertIn("jargon", r.detail)
        self.write("plug/skills/b/SKILL.md", pre % ("b", "Use whenever you are about to report where all work stands", ""))
        self.assertIn("overlap", d.check_frontmatter(root).detail)
        # T-3876: a user-only skill is not in the model's listing, but its description gets the same lint
        self.write("plug/skills/b/SKILL.md", pre % ("b", "Use when STATUS is asked", "disable-model-invocation: true\n"))
        r = d.check_frontmatter(root)
        self.assertEqual(r.status, "FAIL")
        self.assertIn("skill b: Sampo jargon", r.detail)
        self.write("plug/skills/b/SKILL.md", pre % ("b", "Use when you ask for the tidy report", "disable-model-invocation: true\n"))
        self.assertEqual(d.check_frontmatter(root).status, "PASS")

    def test_named_but_never_loaded_skill_warns(self):
        # T-1703: a model-invocable skill named in many sessions and loaded in none is mis-described; a report only
        pre = "---\nname: %s\ndescription: Use whenever you %s\n%s---\nbody\n"
        for n, extra in (("a", ""), ("b", ""), ("next", ""), ("u", "disable-model-invocation: true\n")):
            self.write(f"pl/skills/{n}/SKILL.md", pre % (n, "do thing " + n, extra))
        pl = os.path.join(self.t, "pl")

        def ev(kind, sid, skills):
            return {"kind": kind, "session_id": sid, "skills": skills}
        named = [ev("skill_named", f"s{i}", [n]) for i in range(8) for n in ("a", "b", "next", "u")]
        named += [ev("skill_named", "s0", ["a"])] * 20  # one chatty session is one session, not twenty
        loaded = [ev("slash", "s1", ["b"])]
        r = d.check_unloaded_skills(named + loaded, plugin=pl, n=5)
        self.assertEqual(r.status, "WARN")
        self.assertIn("a ×8", r.detail)
        for quiet in ("b", "next", "u"):  # loaded once / the idle Next line names it every turn / user-only
            self.assertNotIn(quiet + " ×", r.detail)
        self.assertEqual(d.check_unloaded_skills(named[:5 * 4], plugin=pl, n=5).status, "PASS")  # 5 sessions: not more
        self.assertTrue(os.path.isfile(os.path.join(pl, "skills", "a", "SKILL.md")))

    def test_subagent_effort(self):
        # T-3384: each lane class's effort is shown; CLAUDE_CODE_SUBAGENT_EFFORT (2.1.316) would flatten them
        for n, e in (("builder", "high"), ("reviewer", "high"), ("scout", "low")):
            self.write(f"pl/agents/{n}.md", f"---\nname: {n}\neffort: {e}\n---\n")
        pl = os.path.join(self.t, "pl")
        v = (2, 1, 316)
        r = d.check_subagent_effort({}, plugin=pl, environ={}, version=v)
        self.assertEqual(r.status, "PASS")
        self.assertIn("builder=high", r.detail)
        self.assertIn("scout=low", r.detail)
        # a deliberate override is a PASS that says so, only where Claude Code reads it
        r = d.check_subagent_effort({"env": {"CLAUDE_CODE_SUBAGENT_EFFORT": "max"}}, plugin=pl, environ={}, version=v)
        self.assertEqual(r.status, "PASS")
        self.assertIn("overridden to max by CLAUDE_CODE_SUBAGENT_EFFORT; per-class efforts ignored", r.detail)
        self.assertNotIn("unset it", r.detail)
        r = d.check_subagent_effort({}, plugin=pl, environ={"CLAUDE_CODE_SUBAGENT_EFFORT": "low"}, version=v)
        self.assertIn("overridden to low", r.detail)
        old = d.check_subagent_effort({"env": {"CLAUDE_CODE_SUBAGENT_EFFORT": "max"}}, plugin=pl, environ={}, version=(2, 1, 315))
        self.assertNotIn("overridden", old.detail)
        # no effort line (inherits the session's), a quoted value, and an effort: line in the body only
        self.write("pl/agents/builder.md", "---\nname: builder\n---\neffort: high\n")
        self.write("pl/agents/reviewer.md", '---\nname: reviewer\neffort: "medium"\n---\n')
        r = d.check_subagent_effort({}, plugin=pl, environ={}, version=v)
        self.assertIn("builder=inherit", r.detail)
        self.assertIn("reviewer=medium", r.detail)

    def test_worktree_lifetime_gate(self):
        # T-3384: lanes rely on a subagent's worktree surviving its return (2.1.311)
        self.write("pl/agents/builder.md", '---\ndescription: launched with isolation "worktree"\n---\n')
        pl = os.path.join(self.t, "pl")
        r = d.check_cc_features((2, 1, 310), pl)
        self.assertEqual(r.status, "WARN")
        self.assertIn("worktree lifetime", r.detail)
        self.assertEqual(d.check_cc_features((2, 1, 311), pl).status, "PASS")

    def test_model_limit_wait_cap_gate(self):
        # T-13031: night.py sets the model-limit wait cap, which needs Claude Code 2.1.336 (doctor's CC_FEATURES row)
        self.write("pl/lib/sampo/night.py", "CLAUDE_CODE_RETRY_WATCHDOG_MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS = '1000'\n")
        pl = os.path.join(self.t, "pl")
        r = d.check_cc_features((2, 1, 335), pl)
        self.assertEqual(r.status, "WARN")
        self.assertIn("model-limit wait cap", r.detail)
        self.assertEqual(d.check_cc_features((2, 1, 336), pl).status, "PASS")

    def test_worktree_base(self):
        # T-0803: builder lanes need worktree.baseRef head; the default makes them start from the remote's branch
        self.assertEqual(d.check_worktree_base({"worktree": {"baseRef": "head"}}).status, "PASS")
        for s in ({}, {"worktree": {"baseRef": "fresh"}}):
            r = d.check_worktree_base(s)
            self.assertEqual(r.status, "WARN")
            self.assertIn("baseRef", r.detail)

    def test_self_docs_match_the_code(self):
        self.assertEqual(d.check_self_docs().status, "PASS", d.check_self_docs().detail)

    def test_self_docs_hold_fm_help_to_every_command_once(self):
        # T-1011: T-0974 added fm approve-reads with no help tier; only the full suite's test_help noticed, after commit
        from sampo import cli
        from unittest import mock
        cli.build_parser()
        tiers = [(t, " ".join(w for w in n.split() if w != "approve-reads") + (" status teleport" if i == 0 else ""))
                 for i, (t, n) in enumerate(cli.HELP_TIERS)]
        real, saved = cli.build_parser, list(cli.HELP_TIERS)  # T-1378: the parser is built once, so put them back

        def broken():
            parser = real()
            cli.HELP_TIERS[:] = tiers
            return parser
        try:
            with mock.patch.object(cli, "build_parser", broken):
                r = d.check_self_docs()
        finally:
            cli.HELP_TIERS[:] = saved
        self.assertEqual(r.status, "FAIL")
        for needle in ("fm help's tiers lack approve-reads", "list status twice", "teleport isn't an fm command"):
            self.assertIn(needle, r.detail)

    def test_full_scripts_check_never_builds_the_native_binary(self):
        # T-3608: doctor --full's install.sh run keeps the caller's environment, so it must not reach the build
        home = os.path.join(self.t, "fh")
        self.write("fh/install.sh", "#!/bin/bash\n")
        calls = []

        def run(cmd, timeout=120, **kw):
            calls.append((cmd, kw.get("env")))
            return subprocess.CompletedProcess(cmd, 0, "", "")

        with unittest.mock.patch.object(d, "_run", run):
            self.assertEqual(d.check_scripts(home, full=True).status, "PASS")
        runs = [cmd for cmd, env in calls if os.path.basename(cmd[0]) == "install.sh"]
        self.assertEqual(len(runs), 1)
        self.assertIn("--no-native", runs[0])
        self.assertIn("--no-plugins", runs[0])
        self.assertIn("--no-migrate", runs[0])  # T-14957: a doctor run never moves the user's plugin id

    def test_full_scripts_check_runs_install_in_a_scrubbed_environment(self):
        # T-3608 round 6: the caller's variables (a RUSTC, a LD_PRELOAD, a BASH_ENV, a name of its own) never reach it
        home = os.path.join(self.t, "fh")
        self.write("fh/install.sh", "#!/bin/bash\n")
        envs = []

        def run(cmd, timeout=120, **kw):
            if os.path.basename(cmd[0]) == "install.sh":
                envs.append(kw.get("env"))
            return subprocess.CompletedProcess(cmd, 0, "", "")

        caller = {"PATH": "/usr/bin", "HOME": "/home/x", "LANG": "C.UTF-8", "FOO": "1", "RUSTC": "/tmp/r", "BASH_ENV": "/tmp/b",
                  "LD_PRELOAD": "/tmp/l.so", "CARGO_HOME": "/tmp/c", "PYTHONPATH": "/tmp/p", "FOREMAN_HOME": "/elsewhere"}
        with unittest.mock.patch.dict(os.environ, caller, clear=True), unittest.mock.patch.object(d, "_run", run):
            d.check_scripts(home, full=True)
        self.assertEqual(len(envs), 1)
        env = envs[0]
        self.assertEqual((env.get("HOME"), env.get("PATH"), env.get("LANG")), ("/home/x", "/usr/bin", "C.UTF-8"))
        self.assertEqual(env.get("FOREMAN_HOME"), home)
        for name in ("FOO", "RUSTC", "BASH_ENV", "LD_PRELOAD", "CARGO_HOME", "PYTHONPATH"):
            self.assertNotIn(name, env)

    def test_self_docs_flags_drift(self):
        home = os.path.join(self.t, "fh")
        self.write("fh/MASTER.md", "CLI: `fm state|queue`\nSkills: intake. Prose that says doctor and docs doesn't count.\n")
        self.write("fh/README.md", "Flags: `--no-plugins`, `--frobnicate`.\n")
        self.write("fh/install.sh", "#!/bin/bash\n#   --no-plugins     skip\n#   --no-wiring      skip wiring\nset -e\n")
        self.write("fh/plugin/rules/sampo.md", "Run `fm teleport now` then `fm task set T-1 x=y`.\n")
        self.write("fh/plugin/skills/intake/SKILL.md", "---\nname: intake\ndescription: x\n---\n")
        self.write("fh/plugin/skills/extra/SKILL.md", "---\nname: extra\ndescription: x\n---\n")
        r = d.check_self_docs(home, os.path.join(home, "plugin"))
        self.assertEqual(r.status, "FAIL")
        for needle in ("fm teleport", "MASTER.md lacks fm ", "doctor", "extra", "--frobnicate", "--no-wiring"):
            self.assertIn(needle, r.detail)
        # T-4662: the verbs MASTER.md lacks sort alphabetically, so a new verb (ahead) landed inside a pinned
        # prefix and broke this test; assert the verbs it names as a set, not as one exact leading string
        lacking = r.detail.split("MASTER.md lacks fm ", 1)[1].split("\n", 1)[0].split(";", 1)[0]
        self.assertLessEqual({"adopt", "agents", "approve-reads", "ask"}, {w.strip() for w in lacking.split(",")})

    def test_self_docs_judges_only_the_tasks_own_files_when_it_is_given_them(self):
        """T-8611: a close judges its own diff's docs. A stale `fm imaginaryverb` in MASTER.md and in a map shard the task never
        touched is trunk's, so it does not refuse the close; a bad mention in a file the task changed still does."""
        home = os.path.join(self.t, "sh")
        self.write("sh/MASTER.md", "CLI: `fm state|queue`\nStale line: `fm imaginaryverb`.\n")
        self.write("sh/README.md", "Flags: none.\n")
        self.write("sh/install.sh", "#!/bin/bash\nset -e\n")
        self.write("sh/plugin/rules/sampo.md", "Run `fm teleport now`.\n")
        self.write("sh/docs/map/files-lib-8.md", "Stale map: `fm imaginaryverb`.\n")
        # The real work command is now valid. Use a distinct invalid verb in the untouched files.
        whole = d.check_self_docs(home, os.path.join(home, "plugin"))
        self.assertIn("MASTER.md: `fm imaginaryverb`", whole.detail)
        self.assertIn("docs/map/files-lib-8.md: `fm imaginaryverb`", whole.detail)
        own = d.check_self_docs(home, os.path.join(home, "plugin"), changed=["plugin/rules/sampo.md"])
        self.assertIn("fm teleport", own.detail)
        self.assertNotIn("fm imaginaryverb", own.detail, "the task's own diff does not touch MASTER.md or the map shard")
        clean = d.check_self_docs(home, os.path.join(home, "plugin"), changed=["CHANGELOG.md"])
        self.assertNotEqual(clean.status, "FAIL", clean.detail)

    def test_a_stale_lane_is_not_refused_for_names_trunk_already_documents(self):
        """T-11972: accept judged a stale-base lane by the lane's own MASTER.md, so a skill trunk documents was refused.
        A name either tree's docs list counts as listed; a skill that neither lists is still refused."""
        self.write("trunk/MASTER.md", "CLI: `fm state|queue`\nSkills: intake, extra.\n")
        self.write("trunk/README.md", "Flags: none.\n")
        self.write("trunk/install.sh", "#!/bin/bash\nset -e\n")
        self.write("trunk/plugin/rules/sampo.md", "Run `fm state`.\n")
        self.write("trunk/plugin/skills/intake/SKILL.md", "---\nname: intake\ndescription: x\n---\n")
        self.write("trunk/plugin/skills/extra/SKILL.md", "---\nname: extra\ndescription: x\n---\n")
        self.write("lane/MASTER.md", "CLI: `fm state|queue`\nSkills: intake.\n")
        self.write("lane/README.md", "Flags: none.\n")
        self.write("lane/install.sh", "#!/bin/bash\nset -e\n")
        self.write("lane/plugin/rules/sampo.md", "Run `fm state`.\n")
        self.write("lane/plugin/skills/intake/SKILL.md", "---\nname: intake\ndescription: x\n---\n")
        self.write("lane/plugin/skills/extra/SKILL.md", "---\nname: extra\ndescription: x\n---\n")
        self.write("lane/plugin/skills/fresh/SKILL.md", "---\nname: fresh\ndescription: x\n---\n")
        lane, trunk = os.path.join(self.t, "lane"), os.path.join(self.t, "trunk")
        stale = d.check_self_docs(lane, os.path.join(lane, "plugin"), changed=["plugin/skills/extra/SKILL.md"])
        self.assertIn("skill extra", stale.detail, "the lane's own MASTER.md alone refuses it")
        judged = d.check_self_docs(lane, os.path.join(lane, "plugin"), changed=["plugin/skills/extra/SKILL.md"],
                                   trunk=trunk)
        self.assertNotIn("skill extra", judged.detail)
        fresh = d.check_self_docs(lane, os.path.join(lane, "plugin"), changed=["plugin/skills/fresh/SKILL.md"],
                                  trunk=trunk)
        self.assertIn("MASTER.md doesn't mention the skill fresh", fresh.detail, "neither tree documents it")

    def test_card_jail_self_test(self):
        """T-5674: the doctor runs a card's confined child: it must not read ~/.ssh, open a socket or write outside its
        scratch. A child that gets through is red; a probe that never runs is red too, never a silent pass."""
        from unittest import mock
        from sampo import landlock
        if not landlock.available()[0]:
            self.skipTest("no Landlock here")
        r = d.check_card_jail()
        self.assertEqual(r.status, "PASS", r.detail)
        self.assertIn("read", r.detail)
        self.assertIn("write outside its scratch", r.detail)
        breach = {"rc": 0, "out": '{"ran": true, "hit": ["read /x/.ssh"], "blocked": []}\n', "err": "", "jail": None}
        with mock.patch("sampo.callcards._spawn", return_value=breach):
            self.assertEqual(d.check_card_jail().status, "FAIL")
        dead = {"rc": 1, "out": "", "err": "Traceback: boom", "jail": None}
        with mock.patch("sampo.callcards._spawn", return_value=dead):
            r = d.check_card_jail()
        self.assertEqual(r.status, "FAIL")
        self.assertIn("did not finish", r.detail)

    def test_json_report_with_a_lone_surrogate_in_a_path_prints(self):
        """T-14908: the shared JSON print replaces a lone surrogate, so doctor's --json can't raise on a path name."""
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            c.print_json({"ok": True, "findings": ["bad\udc80name"]}, indent=2)
        self.assertNotIn("\udc80", buf.getvalue())
        self.assertEqual(json.loads(buf.getvalue())["findings"], ["bad?name"])  # encode's replace marks it '?'

    def test_a_lanes_docs_are_judged_by_the_lanes_own_parser(self):
        """2026-12-04: accept judged a lane's MASTER.md with the running trunk's parser, so five lanes that add a verb and
        document it were refused ("`fm bigmodel` isn't an fm command"). The verbs another tree's cli.py registers join
        the map, read with ast: the lane's code is never imported or run (its import would raise here)."""
        self.write("lane/plugin/lib/sampo/cli.py", "raise SystemExit('imported: lane code ran')\n"
                   "def _build_parser(only=None):\n    add('newverb', None, tier=('x', 1), help='h')\n"
                   "    add('task', None, tier=('x', 2))\n    other('notaverb')\n")
        got = d._fm_commands(os.path.join(self.t, "lane", "plugin"))
        self.assertEqual(got["newverb"], set(), "a new verb, with no subcommand list to judge against")
        self.assertEqual(got["task"], d._fm_commands()["task"], "a verb trunk has keeps trunk's subcommands")
        self.assertNotIn("notaverb", got)
        self.assertNotIn("newverb", d._fm_commands(PLUGIN), "the running tree's own folder reads this process's parser")
        self.assertLessEqual(d._fm_verbs_of(PLUGIN), set(d._fm_commands()), "every add(...) of the real cli.py is a verb")
        self.assertTrue({"marks", "extras", "works"} <= d._fm_verbs_of(PLUGIN), "the _reg_ registrations are read too (T-5756)")
        self.assertGreater(len(d._fm_verbs_of(PLUGIN)), 50)

    def test_a_lane_subcommand_is_judged_by_the_lanes_parser(self):
        """T-10777: a lane that adds a subcommand of a verb trunk has (tadd('expand') under task) was refused, "`fm task
        expand` isn't an fm command": only a new top-level verb joined the map. The task subcommands the lane's cli.py
        registers join trunk's (read with ast, never run); a subcommand it does not register is still refused."""
        trunk = d._fm_commands()["task"]
        self.write("lane/plugin/lib/sampo/cli.py", "raise SystemExit('imported: lane code ran')\n"
                   "def _build_parser(only=None):\n    def tadd(name):\n        return tsp.add_parser(name)\n"
                   "    add('task', None, tier=('x', 2))\n    t = tadd('newsub')\n    other('notasub')\n"
                   "    add('newverb', None, tier=('x', 1))\n    tadd(name)\n")
        got = d._fm_commands(os.path.join(self.t, "lane", "plugin"))
        self.assertEqual(got["task"], trunk | {"newsub"}, "trunk's subcommands stay, the lane's tadd joins")
        self.assertEqual(got["newverb"], set())
        self.assertEqual(d._fm_commands(PLUGIN)["task"], trunk, "the running tree's own folder adds nothing")
        self.assertEqual(d._fm_commands()["task"], trunk)
        # the docs of that lane: the registered subcommand passes, one the lane's cli.py never registers is refused
        home = os.path.join(self.t, "lh")
        self.write("lh/MASTER.md", "CLI: `fm state|queue`\n")
        self.write("lh/plugin/rules/sampo.md", "Run `sampo task newsub T-1` then `sampo task nosuchsub T-1`.\n")
        self.write("lh/plugin/lib/sampo/cli.py", "def _build_parser(only=None):\n    tadd('newsub')\n")
        with unittest.mock.patch.object(d, "map_shape", return_value=[]):
            r = d.check_self_docs(home, os.path.join(home, "plugin"))
        self.assertIn("`fm task nosuchsub` isn't an fm command", r.detail)
        self.assertNotIn("task newsub", r.detail)
        # a cli.py that is missing or does not parse adds no subcommand and raises nothing
        self.write("broken/plugin/lib/sampo/cli.py", "def _build_parser(:\n")
        self.assertEqual(d._fm_commands(os.path.join(self.t, "broken", "plugin"))["task"], trunk)
        self.assertEqual(d._fm_commands(os.path.join(self.t, "nowhere", "plugin"))["task"], trunk)
        # every tadd name of the real cli.py is already one of trunk's task subcommands
        real = d._fm_calls_of(PLUGIN, "tadd")
        self.assertLessEqual(real, trunk)
        self.assertGreater(len(real), 20)

    def test_a_lane_subcommand_of_a_verb_is_judged_by_the_lanes_parser(self):  # T-13059
        """A lane that adds `sampo bench newsub` through s = add('bench') and bsp = s.add_subparsers() joins trunk's bench
        subcommands; a name the lane binds to nothing, or a helper it never calls, adds none. A new verb keeps no
        subcommand set, so its docs are not checked against one (as before)."""
        trunk = d._fm_commands()["bench"]
        self.write("lane/plugin/lib/sampo/cli.py", "raise SystemExit('imported: lane code ran')\n"
                   "def _build_parser(only=None):\n"
                   "    s = add('bench', None, tier=('x', 2))\n    bsp = s.add_subparsers(dest='bench_cmd')\n"
                   "    bsp.add_parser('newsub')\n    thing.add_parser('notsub')\n"
                   "    s = add('other', None, tier=('x', 2))\n    osp = s.add_subparsers(dest='o')\n"
                   "    osp.add_parser('onesub')\n    def dormant():\n        bsp.add_parser('dormantsub')\n")
        got = d._fm_commands(os.path.join(self.t, "lane", "plugin"))
        self.assertEqual(got["bench"], trunk | {"newsub"})
        self.assertEqual(got["other"], set())
        self.assertEqual(d._fm_commands()["bench"], trunk)
        real = d._fm_registrations(PLUGIN)["nested"]
        self.assertIn("swe", real["bench"])
        self.assertIn("layout", real["board"])

    def test_a_verb_a_lane_registers_with_a_root_add_parser_is_read_too(self):  # T-12858
        """sp.add_parser('zed') on the root's subparsers registers a verb like add('zed') does; a parser made from it
        registers a subcommand, not a verb, and a call on an unbound name is ignored."""
        self.write("lane/plugin/lib/sampo/cli.py", "raise SystemExit('imported: lane code ran')\n"
                   "def _build_parser(only=None):\n"
                   "    ap = _Parser(prog='sampo')\n    sp = ap.add_subparsers(dest='cmd')\n"
                   "    sp.add_parser('zed')\n    nested = sp.add_parser('yy')\n"
                   "    ns = nested.add_subparsers(dest='x')\n    ns.add_parser('deep')\n"
                   "    other.add_parser('sneaky')\n")
        got = d._fm_commands(os.path.join(self.t, "lane", "plugin"))
        self.assertIn("zed", got)
        self.assertIn("yy", got)
        self.assertNotIn("deep", got)
        self.assertNotIn("sneaky", got)
        self.assertEqual(got["zed"], set())

    def test_an_oversize_or_unparsable_lane_cli_adds_no_names_and_raises_nothing(self):  # T-13851
        trunk = d._fm_commands()["task"]
        self.write("big/plugin/lib/sampo/cli.py", "x = 1\n" * (d.FM_CLI_MAX // 6 + 1) + "def _build_parser():\n    tadd('huge')\n")
        self.assertEqual(d._fm_commands(os.path.join(self.t, "big", "plugin"))["task"], trunk)
        self.write("mem/plugin/lib/sampo/cli.py", "def _build_parser():\n    tadd('mem')\n")
        with unittest.mock.patch("ast.parse", side_effect=MemoryError):
            self.assertEqual(d._fm_commands(os.path.join(self.t, "mem", "plugin"))["task"], trunk)
        # Real files nested past the parser: a unary chain ends in MemoryError, an attribute chain in RecursionError.
        for name, text in (("unary", "x = " + "-" * 200_000 + "1\n"), ("chain", "x = a" + ".b" * 200_000 + "\n")):
            self.write(f"{name}/plugin/lib/sampo/cli.py", text + "def _build_parser():\n    tadd('deep')\n")
            self.assertEqual(d._fm_commands(os.path.join(self.t, name, "plugin"))["task"], trunk, name)
        with unittest.mock.patch("ast.parse", side_effect=RecursionError):  # whichever error this Python raises for them
            self.assertEqual(d._fm_commands(os.path.join(self.t, "mem", "plugin"))["task"], trunk)
        self.assertGreater(len(d._fm_calls_of(PLUGIN, "tadd")), 20)  # the real cli.py still yields its names

    @unittest.skipIf(os.geteuid() == 0, "root reads any file")
    def test_lock_permission_restored(self):  # T-6378: a mode-000 lock is listed, given its owner's read/write and kept
        state = os.path.join(self.t, "state")
        os.makedirs(state)
        lock = os.path.join(state, "x.lock")
        open(lock, "w").close()
        os.chmod(lock, 0)
        link = os.path.join(state, "y.lock")
        os.symlink(os.path.join(state, "nowhere"), link)
        with unittest.mock.patch.object(d, "_pid_ns_doubt", return_value=""):
            found = d.fsck(state=state, lanes=False)
            self.assertEqual([(os.path.basename(f["path"]), f["kind"]) for f in found], [("x.lock", "unreadable")])
            fixed, left = d.fsck_fix(found)
        self.assertEqual((fixed, left), ([lock], []))
        self.assertEqual(os.stat(lock).st_mode & 0o777, 0o600)
        self.assertTrue(os.path.islink(link), "a symlink is left alone")

    @unittest.skipIf(os.geteuid() == 0, "root opens any file")
    def test_a_read_only_lock_and_a_live_unreadable_pid_are_restored_and_told(self):  # T-6378: core.lock opens read-write
        state = os.path.join(self.t, "state")
        os.makedirs(state)
        lock, pid = os.path.join(state, ".lock"), os.path.join(state, "run.pid")
        open(lock, "w").close()
        with open(pid, "w") as f:
            f.write(f"{os.getpid()}\n")
        os.chmod(lock, 0o400)
        os.chmod(pid, 0)
        with self.assertRaises(PermissionError), c.lock(state, timeout=1):
            pass
        real, args = d.fsck, types.SimpleNamespace(json=False, fix=False, record=True)
        with unittest.mock.patch.object(d, "_pid_ns_doubt", return_value=""), \
                unittest.mock.patch.object(d, "fsck", side_effect=lambda **kw: real(state=state, lanes=False)):
            for fix, want in ((False, "sampo fsck --fix gives a lock its owner's read and write back"), (True, "fm fsck: OK")):
                args.fix, out = fix, io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(d.cmd_fsck(args), 0 if fix else 1, out.getvalue())
                self.assertIn(want, out.getvalue())
                self.assertNotIn("left for a person", out.getvalue())
                for path in (lock, pid):
                    self.assertIn(path, out.getvalue())
        with c.lock(state, timeout=1):
            pass
        self.assertTrue(os.path.exists(pid), "its holder lives")

    def test_login_expiry_warns_under_ten_days_and_is_silent_without_the_field_or_command(self):  # T-13940
        now, utc = 1_800_000_000, datetime.timezone.utc

        def status(days):
            when = datetime.datetime.fromtimestamp(now + days * 86400, utc)
            return json.dumps({"loginExpiresAt": when.strftime("%Y-%m-%dT%H:%M:%S.000Z")})
        self.assertEqual(d.check_login_expiry(status(5), now).status, "WARN")
        self.assertEqual(d.check_login_expiry(status(60), now).status, "PASS")
        self.assertIsNone(d.check_login_expiry("{}", now))
        with unittest.mock.patch.object(subprocess, "run", side_effect=FileNotFoundError("claude")):
            self.assertIsNone(d.check_login_expiry(now=now))

    def test_flaky_classes_line_names_the_week_and_is_silent_when_empty(self):  # T-13940
        now = time.time()
        folder = os.path.join(self.t, "runs")
        ledger = os.path.splitext(folder)[0] + ".events.jsonl"
        p = type("P", (), {"root": self.t})()
        with unittest.mock.patch("sampo.measure.runs_folder", return_value=folder):
            self.assertIsNone(d.check_flaky_classes(p, now=now))
            with open(ledger, "w") as f:
                f.write(json.dumps({"kind": "flake", "class": "tests.test_x.Cls", "at": now - 100, "load": 0.5}) + "\n")
            r = d.check_flaky_classes(p, now=now)
        self.assertIn("tests.test_x.Cls 1 flake, load 0.5", r.detail)

    def test_lane_subcommand_and_tiers_use_one_fresh_parser_read_and_ignore_dormant_helpers(self):
        home = os.path.join(self.t, "lane")
        plugin = os.path.join(home, "plugin")
        rel = "lane/plugin/lib/sampo/cli.py"
        source = ("def _build_parser():\n"
                  "    add('laneverb', None, tier=('x', 1))\n"
                  "    tadd('liveword')\n"
                  "    def install():\n        tadd('helperword')\n    install()\n"
                  "    def dormant():\n"
                  "        tadd('deadword')\n"
                  "    later = lambda: tadd('delayedword')\n")
        self.write(rel, source)
        self.write("lane/plugin/rules/sampo.md", "Run `sampo task deadword` or `sampo task liveword`.\n")
        import ast
        with (unittest.mock.patch.object(d, "map_shape", return_value=[]),
              unittest.mock.patch.object(ast, "parse", wraps=ast.parse) as reads):
            result = d.check_self_docs(home, plugin, changed=["plugin/rules/sampo.md"])
        self.assertEqual(sum(call.args[:1] == (source,) for call in reads.call_args_list), 1)
        self.assertIn("`fm task deadword` isn't an fm command", result.detail)
        self.assertNotIn("task liveword", result.detail)
        self.assertNotIn("tiers lack laneverb", result.detail)
        self.write(rel, source.replace("liveword", "nextword"))
        commands = d._fm_commands(plugin)["task"]
        self.assertIn("nextword", commands)
        self.assertIn("helperword", commands)
        self.assertFalse({"liveword", "deadword", "delayedword"} & commands)

    def test_a_verb_registered_in_a_registration_function_is_read_too(self):
        """T-5756: _build_parser runs its registrations from _REGISTRATIONS; a verb a lane adds in one of those _reg_
        functions is a verb, so a doc that names it is not "isn't an fm command" at accept."""
        self.write("lane/plugin/lib/sampo/cli.py", "def _reg_zed(add):\n    add('zed', None, tier=('x', 1))\n"
                   "def _build_parser(only=None):\n    add('newverb', None, tier=('x', 2))\n"
                   "_REGISTRATIONS = (\n    _reg_zed,\n)\n")
        self.assertIn("zed", d._fm_verbs_of(os.path.join(self.t, "lane", "plugin")))
        self.write("lane2/plugin/lib/sampo/cli.py", "def _reg_zed(add):\n    add('zed', None, tier=('x', 1))\n"
                   "_REGISTRATIONS = ()\n_REGISTRATIONS += (_reg_zed,)\n")
        self.assertIn("zed", d._fm_verbs_of(os.path.join(self.t, "lane2", "plugin")), "`+=` registers too")
        self.write("lane3/plugin/lib/sampo/cli.py", "def _reg_zed(add):\n    add('zed', None, tier=('x', 1))\n"
                   "_REGISTRATIONS: tuple = (_reg_zed,)\n")
        self.assertIn("zed", d._fm_verbs_of(os.path.join(self.t, "lane3", "plugin")), "an annotated assignment too")

    def test_a_lanes_new_verb_passes_the_help_tier_check_with_the_tier_its_add_gives_it(self):
        """2026-12-04: T-8991 (adds select) was refused at accept by "fm help's tiers lack select": the tiers came from
        trunk's cli. A verb a lane registers with add(..., tier=...) carries its tier."""
        home = os.path.join(self.t, "lt")
        self.write("lt/plugin/lib/sampo/cli.py", "def _build_parser(only=None):\n    add('newverb', None, tier=('x', 1))\n")
        with unittest.mock.patch.object(d, "map_shape", return_value=[]):
            r = d.check_self_docs(home, os.path.join(home, "plugin"))
        self.assertNotIn("tiers lack newverb", r.detail)

    def test_a_tree_whose_cli_cannot_be_read_adds_no_verb(self):
        self.write("broken/plugin/lib/sampo/cli.py", "def _build_parser(:\n")
        self.assertEqual(d._fm_commands(os.path.join(self.t, "broken", "plugin")), d._fm_commands())
        self.assertEqual(d._fm_commands(os.path.join(self.t, "nowhere", "plugin")), d._fm_commands())

    def test_state_location(self):
        import unittest.mock as mock
        home = os.path.join(self.t, "fh")
        with mock.patch.object(d, "_fs_type", return_value="ext4"):  # T-2639: the test's /tmp may be tmpfs, which warns
            self.assertEqual(d.check_state_dir(home, os.path.join(home, "state")).status, "PASS")
        r = d.check_state_dir(home, os.path.join(self.t, "xdg", "foreman"))
        self.assertEqual(r.status, "WARN")
        self.assertIn("fallback", r.detail)
        self.assertIn("fm doctor --restore-state", r.detail)

    def test_hooks_json_registers_every_handler(self):
        self.assertEqual(d.check_hook_events().status, "PASS")
        self.assertEqual(d.check_hook_events(registered={"PreToolUse", "Stop"}).status, "FAIL")
        self.assertIn("PermissionRequest", d.check_hook_events(registered={"PreToolUse", "Stop"}).detail)

    def test_serve_units(self):
        self.assertEqual(d.check_serve({}).status, "PASS")
        self.assertEqual(d.check_serve({"app-1": "active"}).status, "PASS")
        r = d.check_serve({"app-1": "active", "api-2": "failed"})
        self.assertEqual(r.status, "WARN")
        self.assertIn("api-2 failed", r.detail)
        self.assertIn("fm serve status", r.detail)

    def test_env(self):
        both = dict(setup.ENV)
        self.assertEqual(d.check_env({"env": both}, {}).status, "PASS")
        self.assertEqual(d.check_env({"env": dict(both, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="50")}, {}).status, "PASS",
                         "the user's own value counts")
        self.assertEqual(d.check_env({}, None).status, "PASS", "not wired (--no-wiring): nothing expected")
        self.assertEqual(d.check_env({}, {"fm_links": {"/h/.local/bin/fm": "/c/fm"}}).status, "PASS",
                         "the links SessionStart recorded are not an install-user: still not wired (T-4867)")
        r = d.check_env({"env": {"CLAUDE_CODE_STOP_HOOK_BLOCK_CAP": "60"}}, {})
        self.assertEqual(r.status, "WARN")
        self.assertIn("CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", r.detail)
        self.assertIn("fm install-user", r.detail)

    def test_empty_tool_list_is_not_read_only(self):
        # Claude Code treats an empty or omitted tools list as "every tool" (sub-agents docs).
        for tools in ("[]", ""):
            with self.subTest(tools=tools):
                self.write("empty/agents/a.md", f"---\nname: a\ndescription: agent\ntools: {tools}\n---\n1500 characters\n")
                r = d.check_frontmatter(os.path.join(self.t, "empty"))
                self.assertEqual(r.status, "FAIL")
                self.assertIn("every tool", r.detail)

    def test_file_map(self):
        home = os.path.join(self.t, "fh")
        for rel in ("plugin/bin/fm", "plugin/lib/x.py", "README.md"):
            self.write(os.path.join("fh", rel), "x")
        master = self.write("fh/MASTER.md", "# M\n## 3. File map\n| Path | Purpose |\n|---|---|\n"
                                             "| `plugin/bin/` | cli |\n| `plugin/lib/` | code |\n| `README.md` | readme |\n"
                                             "| `state/logs/hooks.log` | hook errors (runtime) |\n## 4. Next\n")
        self.assertEqual(d.check_file_map(home, master).status, "PASS")
        self.write("fh/plugin/newdir/thing", "x")
        r = d.check_file_map(home, master)
        self.assertEqual(r.status, "FAIL")
        self.assertIn("plugin/newdir", r.detail)
        master2 = self.write("fh/MASTER2.md", "## 3. File map\n| `plugin/` | all |\n| `gone.md` | x |\n")
        self.assertIn("gone.md", d.check_file_map(home, master2).detail)
        self.assertEqual(d.check_file_map(home, os.path.join(home, "nope.md")).status, "FAIL")

    def test_running_code(self):
        # T-0391: a JARVIS session ran 1.2.3 from its Folder marketplace clone while 1.2.4 was synced into cache
        # folders it never loads; the root and version each session ran must be visible, and a mismatch flagged
        for root, ver in (("old", "1.2.3"), ("new", "1.2.4")):
            self.write(f"{root}/.claude-plugin/plugin.json", json.dumps({"name": "foreman", "version": ver}))
        installed = self.write("installed_plugins.json", json.dumps({"version": 2, "plugins": {"foreman@foreman": [
            {"installPath": os.path.join(self.t, "new"), "version": "1.2.4"}]}}))
        ledger = os.path.join(self.t, "ledger.jsonl")
        with open(ledger, "w") as f:
            for root in ("new", "old"):  # the newest session_start counts
                f.write(json.dumps({"event": "session_start", "data": {"root": os.path.join(self.t, root)}}) + "\n")
        r = d.check_running_code(ledger, installed, plugin=os.path.join(self.t, "new"))  # not this repo's own version
        self.assertEqual(r.status, "WARN")
        self.assertIn("1.2.3", r.detail)
        self.assertIn(os.path.join(self.t, "old"), r.detail)
        with open(ledger, "a") as f:
            f.write(json.dumps({"event": "session_start", "data": {"root": os.path.join(self.t, "new")}}) + "\n")
        self.assertEqual(d.check_running_code(ledger, installed, plugin=os.path.join(self.t, "new")).status, "PASS")
        self.assertEqual(d.check_running_code(os.path.join(self.t, "none.jsonl"), installed, plugin=os.path.join(self.t, "new")).status, "PASS")
        stale = self.write("stale.json", json.dumps({"plugins": {"foreman@foreman": [
            {"installPath": os.path.join(self.t, "old")}]}}))  # a dev checkout newer than the install record
        self.assertEqual(d.check_running_code(ledger, stale, plugin=os.path.join(self.t, "old")).status, "PASS")

    def test_sampo_mirror_warns_only_when_a_tracked_mirror_has_sync_off(self):  # T-3322
        repo = git_repo(self.t, "mirror")
        self.write("mirror/" + c.MIRROR + "/tasks/T-1.json", "{}")
        subprocess.run(["git", "-C", repo, "add", c.MIRROR], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "mirror"], check=True)
        p = types.SimpleNamespace(root=repo, slug="mirror")
        with unittest.mock.patch.object(c, "read_meta", return_value={"sync": False}):
            r = d.check_sampo_mirror(p)
            self.assertEqual(r.status, "WARN")
            self.assertIn("sampo sync on", r.detail)
            self.assertEqual(d.check_sampo_mirror(None).status, "PASS", "no project: nothing to keep in step")
        with unittest.mock.patch.object(c, "read_meta", return_value={"sync": True}):
            self.assertEqual(d.check_sampo_mirror(p).status, "PASS", "sync on is the expected state")

    def test_git_hygiene(self):
        repo = git_repo(self.t, "r")
        self.write("r/.gitignore", "state/\n")
        subprocess.run(["git", "-C", repo, "add", ".gitignore"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "ignore"], check=True)
        self.assertEqual(d.check_git_hygiene(repo).status, "PASS")
        self.write("r/state/x.json", "{}")
        subprocess.run(["git", "-C", repo, "add", "-f", "state/x.json"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "oops"], check=True)
        self.assertIn("state/x.json", d.check_git_hygiene(repo).detail)
        subprocess.run(["git", "-C", repo, "rm", "-q", "--cached", "state/x.json"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "fix"], check=True)
        self.write("r/config.py", "API_KEY = 'sk-ant-api03-abcdefghijklmnopqrstu'\n")  # pragma: allowlist secret
        subprocess.run(["git", "-C", repo, "add", "config.py"], check=True)
        r = d.check_git_hygiene(repo)
        self.assertEqual(r.status, "FAIL")
        self.assertIn("config.py", r.detail)
        subprocess.run(["git", "-C", repo, "rm", "-q", "--cached", "config.py"], check=True)
        self.write("r/notes.txt", "".join(f"line {i}\n" for i in range(40)))
        subprocess.run(["git", "-C", repo, "add", "notes.txt"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "notes"], check=True)
        subprocess.run(["git", "-C", repo, "mv", "notes.txt", "moved.txt"], check=True)
        with open(os.path.join(repo, "moved.txt"), "a") as f:  # T-0382: a rename that also adds a secret
            f.write("API_KEY = 'sk-ant-api03-abcdefghijklmnopqrstu'\n")  # pragma: allowlist secret
        subprocess.run(["git", "-C", repo, "add", "moved.txt"], check=True)
        self.assertIn("moved.txt", d.check_git_hygiene(repo).detail)
        with open(os.path.join(repo, "clip.mp4"), "wb") as f:  # T-3989: a staged video crashed the doctor (utf-8 decode)
            f.write(b"\x00\x00\x00\x18ftypmp42\xb0\xff\xfe")
        subprocess.run(["git", "-C", repo, "add", "clip.mp4"], check=True)
        self.assertIn("moved.txt", d.check_git_hygiene(repo).detail)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "already there"], check=True)
        with open(os.path.join(repo, "moved.txt"), "a") as f:  # T-3892: only what the change adds is scanned
            f.write("one more line\n")
        subprocess.run(["git", "-C", repo, "add", "moved.txt"], check=True)
        self.assertEqual(d.check_git_hygiene(repo).status, "PASS", "a secret already committed isn't this change's")

    def test_backup(self):
        home = os.path.join(self.t, "fh")
        self.assertEqual(d.check_backup(home).status, "WARN", "T-0844: a fresh install has none yet; not a failure")
        self.write("fh/backups/claude-20260101-000000.tgz", "x")
        self.assertEqual(d.check_backup(home).status, "FAIL")  # T-0574: an archive that doesn't open isn't a backup
        import tarfile
        with tarfile.open(os.path.join(home, "backups", "claude-20260102-000000.tgz"), "w:gz") as t:
            t.add(os.path.join(home, "backups", "claude-20260101-000000.tgz"), "x")
        self.assertEqual(d.check_backup(home).status, "PASS")

    def test_worktree_of_installed_repo_warns_not_fails(self):
        """T-3406: install wiring that points at the installed checkout, judged from its git worktree, is a WARN."""
        with tempfile.TemporaryDirectory() as t:
            main, wt = os.path.join(t, "main"), os.path.join(t, "wt")
            for cmd in (["git", "init", "-q", main], ["git", "-C", main, "-c", "user.name=x", "-c", "user.email=x@x",
                                                    "commit", "-q", "--allow-empty", "-m", "i"],
                        ["git", "-C", main, "worktree", "add", "-q", wt]):
                subprocess.run(cmd, check=True, capture_output=True)
            for r in (main, wt):
                os.makedirs(os.path.join(r, "plugin", "hooks"))
            inst, mine = os.path.join(main, "plugin", "hooks", "statusline"), os.path.join(wt, "plugin", "hooks", "statusline")
            for f in (inst, mine):
                open(f, "w").close()
            manifest = {"statusLine_original": {}}
            st =lambda cmd, wrapper: d.check_statusline({"statusLine": {"command": cmd}}, manifest, wrapper).status
            self.assertEqual(st(inst, mine), "WARN")
            self.assertEqual(st(inst + " --flag 'a b'", mine), "WARN")  # args after the path
            self.assertEqual(st(mine, inst), "FAIL")  # stale wiring into a worktree, judged from main
            self.assertEqual(st("/elsewhere/statusline", mine), "FAIL")
            self.assertTrue(d._sibling_worktree(os.path.join(main, "plugin"), os.path.join(wt, "plugin")))
            self.assertFalse(d._sibling_worktree(os.path.join(wt, "plugin"), os.path.join(main, "plugin")))
            self.assertFalse(d._sibling_worktree(os.path.join(t, "plugin"), os.path.join(wt, "plugin")))
            # the rules symlink, same pair both ways (temp HOME)
            home = os.path.join(t, "home")
            os.makedirs(os.path.join(home, ".claude", "rules"))
            for r in (main, wt):
                os.makedirs(os.path.join(r, "plugin", "rules"))
                open(os.path.join(r, "plugin", "rules", "sampo.md"), "w").close()  # T-5048
                os.symlink("sampo.md", os.path.join(r, "plugin", "rules", "foreman.md"))
            link = os.path.join(home, ".claude", "rules", "foreman.md")
            with unittest.mock.patch.dict(os.environ, {"HOME": home}):
                for wired, running, want in ((main, wt, "WARN"), (wt, main, "FAIL")):
                    if os.path.lexists(link):
                        os.remove(link)
                    os.symlink(os.path.join(wired, "plugin", "rules", "foreman.md"), link)  # as installs made it
                    self.assertEqual(d.check_rules_symlink(os.path.join(running, "plugin")).status, want)
            # a missing wired target, a bare command, an unbalanced quote, two unrelated repos: all FAIL
            self.assertEqual(st(os.path.join(main, "plugin", "hooks", "gone"), mine), "FAIL")
            self.assertEqual(st("claude-hud", mine), "FAIL")
            self.assertEqual(st("python3 " + inst, mine), "FAIL")
            self.assertEqual(d._cmd_path("a 'b"), "a 'b")  # shlex ValueError: the whole command
            other = os.path.join(t, "other")
            subprocess.run(["git", "init", "-q", other], check=True, capture_output=True)
            os.makedirs(os.path.join(other, "plugin"))
            self.assertFalse(d._sibling_worktree(os.path.join(other, "plugin"), os.path.join(wt, "plugin")))
            self.assertFalse(d._sibling_worktree("", os.path.join(wt, "plugin")))
            with unittest.mock.patch.dict(os.environ, {"HOME": home}):
                os.remove(link)
                os.symlink(os.path.join(main, "plugin", "rules", "gone.md"), link)  # dangling, dir still there
                self.assertEqual(d.check_rules_symlink(os.path.join(wt, "plugin")).status, "FAIL")
            with unittest.mock.patch.object(d, "_run", return_value=subprocess.CompletedProcess([], 127, "", "timeout")):
                self.assertFalse(d._sibling_worktree(main, wt))  # a git failure or timeout is never a WARN

    def test_deny_check_passes_after_the_rm_rules_are_pruned(self):
        # T-3704: the manifest no longer lists the retired rm rules once install-user prunes them
        from sampo import setup
        self.assertFalse([r for r in setup.DENY_RULES if "rm " in r])
        manifest = {"deny_added": list(setup.DENY_RULES)}
        settings = {"permissions": {"deny": list(setup.DENY_RULES) + ["Bash(rm -rf /data)"]}}
        self.assertEqual(d.check_deny_rules(settings, manifest).status, "PASS")

    def test_statusline_and_deny(self):
        wrapper = "/x/plugin/hooks/statusline"
        manifest = {"statusLine_original": {"command": "orig"}, "deny_added": ["Bash(mkfs *)"]}
        settings = {"statusLine": {"command": wrapper}, "permissions": {"deny": ["Bash(mkfs *)"]}}
        self.assertEqual(d.check_statusline(settings, manifest, wrapper).status, "PASS")
        self.assertEqual(d.check_statusline({"statusLine": {"command": "other"}}, manifest, wrapper).status, "FAIL")
        self.assertEqual(d.check_statusline({}, None, wrapper).status, "WARN")
        self.assertEqual(d.check_deny_rules(settings, manifest).status, "PASS")
        self.assertEqual(d.check_deny_rules({"permissions": {"deny": []}}, manifest).status, "FAIL")


class HookLogWarn(ForemanTestCase):  # T-6562: a hook log that can't be read, or lost lines to a rotation, is a WARN
    def log_path(self):
        path = os.path.join(self.home, "state", "logs", "hooks.log")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        return path

    def unreadable(self, *names):
        # chmod 000 is no barrier to root, so the read failure is simulated where doctor reads the file
        real = d._read
        def fake(p):
            return None if os.path.basename(p) in names else real(p)
        patch = unittest.mock.patch.object(d, "_read", fake)
        patch.start()
        self.addCleanup(patch.stop)

    def test_an_unreadable_hook_log_warns_naming_it_not_pass(self):
        path = self.log_path()
        with open(path, "w") as f:
            f.write(f"{c.now()} Stop Traceback (most recent call last):\n  File \"x\", line 1\nKeyError: 'drive'\n")
        self.unreadable("hooks.log")
        r = d.check_hook_errors()
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("state/logs/hooks.log can't be read", r.detail)

    def test_an_unreadable_rotated_half_warns_naming_it(self):
        path = self.log_path()
        with open(path + ".1", "w") as f:
            f.write(f"{c.now()} Stop Traceback (most recent call last):\nKeyError: 'drive'\n")
        self.unreadable("hooks.log.1")
        r = d.check_hook_errors()
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("hooks.log.1 can't be read", r.detail)

    def test_a_locked_logs_folder_warns_even_though_the_log_is_not_seen(self):
        # T-6693: without the folder's x bit the log looks absent (exists() is False), but it may hold errors
        logs = os.path.dirname(self.log_path())
        self.unreadable("hooks.log")
        real = os.access

        def access(p, mode, *a, **k):
            return False if os.path.realpath(p) == os.path.realpath(logs) else real(p, mode, *a, **k)
        patch = unittest.mock.patch("os.access", side_effect=access)
        patch.start()
        self.addCleanup(patch.stop)
        r = d.check_hook_errors()
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("state/logs/hooks.log can't be read", r.detail)

    def test_an_unreadable_drop_record_warns_that_lines_may_be_lost(self):
        import time
        path = self.log_path()
        with open(path + ".dropped", "w") as f:
            f.write(f"{int(time.time())}\n")
        self.unreadable("hooks.log.dropped")
        r = d.check_hook_errors()
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("hooks.log.dropped can't be read", r.detail)

    def test_two_rotations_in_a_day_warn_that_lines_were_dropped(self):
        from sampo import hooks
        path = self.log_path()
        with unittest.mock.patch.object(hooks, "HOOKS_LOG_MAX", 200):
            for n in (1, 2):  # the second rotation overwrites hooks.log.1 while it is still inside 24 h
                with open(path, "a") as f:
                    f.write(f"{c.now()} Stop {'x' * 300}\n")
                hooks.log_error("Stop", f"rotation {n}")
        self.assertIn("dropped", d._hook_log_gap())
        r = d.check_hook_errors()
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("rotation(s) in 24h dropped hooks.log lines", r.detail)

    def test_one_rotation_drops_nothing_and_a_readable_log_passes(self):
        from sampo import hooks
        path = self.log_path()
        with unittest.mock.patch.object(hooks, "HOOKS_LOG_MAX", 200):
            with open(path, "a") as f:
                f.write(f"{c.now()} Stop {'x' * 300}\n")
            hooks.log_error("Stop", "rotation 1")
        self.assertEqual(d._hook_log_gap(), "")
        os.remove(path)
        os.remove(path + ".1")
        self.assertEqual(d.check_hook_errors().status, "PASS")

    def test_a_locked_state_folder_warns_though_stat_is_denied(self):
        # T-6693: a state folder with no x bit denies stat() of its logs, so the log is not seen at all: still a WARN
        logs = os.path.dirname(self.log_path())
        self.unreadable("hooks.log")
        real_stat, real_lstat, real_access = os.stat, os.lstat, os.access

        def inside(p):
            p = os.path.abspath(p)
            return p == logs or p.startswith(logs + os.sep)

        def stat(p, *a, **k):
            if inside(p):
                raise PermissionError(13, "Permission denied", p)
            return real_stat(p, *a, **k)

        def lstat(p, *a, **k):
            if inside(p):
                raise PermissionError(13, "Permission denied", p)
            return real_lstat(p, *a, **k)

        def access(p, mode, *a, **k):
            return False if os.path.abspath(p) == logs else real_access(p, mode, *a, **k)
        for name, fake in (("os.stat", stat), ("os.lstat", lstat), ("os.access", access)):
            patch = unittest.mock.patch(name, side_effect=fake)
            patch.start()
            self.addCleanup(patch.stop)
        r = d.check_hook_errors()
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("state/logs/hooks.log can't be read", r.detail)

    def test_a_drop_record_older_than_a_day_is_not_counted(self):
        import time
        path = self.log_path()
        with open(path + ".dropped", "w") as f:
            f.write(f"{int(time.time()) - 2 * 86400}\n")
        self.assertEqual(d._hook_log_gap(), "")
        self.assertEqual(d.check_hook_errors().status, "PASS")

    def test_a_drop_record_from_the_future_is_not_counted_and_a_recent_one_is(self):  # T-14141: a clock stepped back
        import time
        path = self.log_path()
        with open(path + ".dropped", "w") as f:
            f.write(f"{int(time.time()) + 3600}\n")
        self.assertEqual(d._hook_log_gap(), "")
        with open(path + ".dropped", "a") as f:
            f.write(f"{int(time.time()) - 60}\n")
        self.assertIn("1 rotation(s) in 24h dropped", d._hook_log_gap())

    def test_a_rotated_half_older_than_a_day_is_history_not_an_error(self):
        import time
        path = self.log_path()
        with open(path + ".1", "w") as f:
            f.write(f"{c.iso(time.time() - 2 * 86400)} Stop Traceback (most recent call last):\nKeyError: 'drive'\n")
        self.assertEqual(d.check_hook_errors().status, "PASS")


class DirtyFreeSpace(_TmpDir):  # T-4003 (T-6708): low free space is flagged before a hook write fails; -k Dirty matches this
    def test_low_free_space_is_flagged_before_a_hook_write_fails(self):
        # T-4003: nothing watched the box's free space. A disk with 7 GB left WARNs in doctor's own line, and 3 GB FAILs,
        # before a hook's write hits ENOSPC. No projects, so the check reads nothing but the disk it is given.
        import collections
        Usage = collections.namedtuple("Usage", "total used free")
        low = d.check_disk(self.t, lambda _: Usage(900e9, 893e9, 7e9), [])
        self.assertEqual(low.status, "WARN")
        self.assertIn("7 GB free", low.detail)
        self.assertIn("hooks and builders fail when it fills", low.detail)
        self.assertEqual(d.check_disk(self.t, lambda _: Usage(900e9, 897e9, 3e9), []).status, "FAIL")
        self.assertEqual(d.check_disk(self.t, lambda _: Usage(900e9, 600e9, 300e9), []).status, "PASS")


class Briefs(ForemanTestCase):
    def test_briefs_and_state(self):
        self.fm("task", "new", "a", "--type", "FIX", "--tier", "S")
        p = c.find_project(self.repo)
        self.assertEqual(d.check_briefs(p).status, "PASS")
        with open(os.path.join(p.dir, "STATE.md"), "a") as f:
            f.write("tampered\n")
        self.assertEqual(d.check_briefs(p).status, "WARN")
        with open(os.path.join(p.dir, "tasks", "T-0009-broken.md"), "w") as f:
            f.write("no frontmatter")
        r = d.check_briefs(p)
        self.assertEqual(r.status, "FAIL")
        self.assertIn("T-0009", r.detail)


class RestoreState(ForemanTestCase):
    def setUp(self):
        super().setUp()
        # T-3222: run.py --sandbox turns the state fallback off for every class; this one is about the fallback
        was = os.environ.pop("FOREMAN_STATE_FALLBACK", None)
        if was is not None:
            self.addCleanup(os.environ.__setitem__, "FOREMAN_STATE_FALLBACK", was)

    def test_restore_state_moves_a_fallback_back_once_the_default_is_writable(self):
        self.fm("init")
        default = os.path.join(self.home, "state")
        os.chmod(self.home, 0o500)
        os.chmod(default, 0o500)
        try:
            self.assertNotEqual(c.state_dir(), default)
            p = self.fm("doctor", "--restore-state", check=False)
            self.assertEqual(p.returncode, 1)
            self.assertIn("still isn't writable", p.stderr)
        finally:
            os.chmod(self.home, 0o700)
            os.chmod(default, 0o700)
        self.assertIn(default, self.fm("doctor", "--restore-state").stdout)
        self.assertEqual(c.state_dir(), default)


class InjectionCeiling(unittest.TestCase):
    """T-14596: self-state shares the ordinary prompt's existing budget."""

    def test_prompt_at_the_original_ceiling_passes_and_one_more_char_fails(self):
        from sampo import doctor
        ceiling = 400
        self.assertEqual(doctor.check_injection_budgets({"SessionStart": 0, "UserPromptSubmit": ceiling}).status, "PASS")
        bad = doctor.check_injection_budgets({"SessionStart": 0, "UserPromptSubmit": ceiling + 1})
        self.assertEqual(bad.status, "FAIL")
        self.assertIn(f"> {ceiling} chars", bad.detail)

    def test_the_note_and_the_think_line_each_have_their_own_limit(self):  # T-4169: the line is not inside the note's 400
        from sampo import doctor, hooks, thoughts
        self.assertEqual((doctor.PROMPT_BUDGET, hooks.PROMPT_BUDGET, thoughts.MAX_LINE, doctor.LINE_BUDGET), (400, 400, 300, 300))
        today = {"SessionStart": 581, "UserPromptSubmit": 569, "UserPromptSubmit note": 380, "UserPromptSubmit line": 189}
        self.assertEqual(doctor.check_injection_budgets(today).status, "PASS")
        over_note = doctor.check_injection_budgets({"SessionStart": 0, "UserPromptSubmit note": 401, "UserPromptSubmit line": 189})
        self.assertEqual(over_note.status, "FAIL")
        self.assertIn("note 401 > 400", over_note.detail)
        over_line = doctor.check_injection_budgets({"SessionStart": 0, "UserPromptSubmit note": 380, "UserPromptSubmit line": 301})
        self.assertEqual(over_line.status, "FAIL")
        self.assertIn("THINK line 301 > 300", over_line.detail)

    def test_the_bench_starts_as_the_gate_does_and_reports_both_prompt_parts(self):  # T-4169 review: no sampo import in the bench
        # selfgate and doctor start bench_hooks.py as `python -I` with no PYTHONPATH: the file must import sampo for nothing there
        bench = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bench_hooks.py")
        r = subprocess.run([sys.executable, "-I", bench, "--runs", "1", "--json", "--inject"], capture_output=True, text=True, timeout=900)
        self.assertIn(r.returncode, (0, 1), r.stderr[-1500:])  # 1: a hook was over its time budget on a busy machine; the report is whole
        injected = json.loads(r.stdout.strip().splitlines()[-1])["injected"]
        self.assertIn("UserPromptSubmit note", injected)
        self.assertIn("UserPromptSubmit line", injected)
        import bench_hooks
        from sampo import thoughts
        self.assertEqual(bench_hooks.THINK_LEAD, thoughts.LEAD)

    def test_the_doctor_and_the_hook_share_one_number(self):
        from sampo import doctor, hooks
        self.assertEqual(doctor.PROMPT_BUDGET, hooks.PROMPT_BUDGET)
        self.assertEqual(hooks.PROMPT_BUDGET, 400)


class Command(ForemanTestCase):
    def test_doctor_json_runs_and_names_every_check(self):
        self.fm("init")
        p = self.fm("doctor", "--json", check=False, env={"HOME": self.tmp})
        self.assertIn(p.returncode, (0, 1))
        names = {r["name"] for r in json.loads(p.stdout)["results"]}
        for n in ("settings json", "hook scripts", "hook latency", "hook exit codes", "injection budgets", "footprint",
                  "frontmatter", "briefs", "file map", "backup", "plugin validate", "git hygiene", "statusline",
                  "deny rules", "rules symlink", "scripts", "name collisions", "hook state writers", "upstream issues"):
            self.assertIn(n, names)

    def test_plain_output_lists_only_problems_unless_verbose(self):
        # T-0844: a newcomer's first doctor run printed 40 lines of passes around the one line that mattered
        self.fm("init")
        quiet = self.fm("doctor", check=False, env={"HOME": self.tmp}).stdout
        loud = self.fm("doctor", "-v", check=False, env={"HOME": self.tmp}).stdout
        self.assertNotIn("PASS ", quiet)
        self.assertIn("PASS ", loud)
        self.assertIn("fm doctor:", quiet)
        self.assertIn("pass", quiet.splitlines()[-1], "the summary still counts them")
        rows = [x[:4] for x in quiet.splitlines() if x[:4] in ("WARN", "FAIL")]
        self.assertIn("FAIL", rows, "a fresh HOME has a failing check, so the order below is tested")
        self.assertEqual(rows, sorted(rows, key=lambda s: s == "FAIL"), "T-2567: failures print last, by the verdict")

    def test_the_tests_skip_the_hook_bench_and_doctor_says_so(self):
        # T-1379: the bench is ~100 hook runs (13 of doctor's 18 s at load 44, past 30 s at 60), and the tests that run
        # fm doctor for its other checks waited on it inside a 30 s limit; FOREMAN_DOCTOR_BENCH=0 (set for every test)
        self.fm("init")
        rs = {r["name"]: r for r in json.loads(self.fm("doctor", "--json", check=False, env={"HOME": self.tmp}).stdout)
              ["results"]}
        for n in ("hook latency", "hook exit codes", "injection budgets"):
            self.assertEqual(rs[n]["status"], "WARN", rs[n])
            self.assertIn("FOREMAN_DOCTOR_BENCH=0", rs[n]["detail"])


class CodeTreeDocs(ForemanTestCase):
    def test_self_docs_and_the_file_map_read_the_running_codes_tree_not_the_home(self):
        # T-3529: a lane (or a train's scratch tree) adding a verb with its docs failed `MASTER.md lacks fm <verb>`:
        # doctor read FOREMAN_HOME's (the main checkout's) docs; here the home is a test's empty folder
        fast = {k: (lambda *a, **kw: d.Result("fast", "PASS")) for k in dir(d)
                if k.startswith("check_") and k not in ("check_self_docs", "check_file_map")}
        with unittest.mock.patch.multiple(d, **fast), unittest.mock.patch.dict(os.environ, {"FOREMAN_DOCTOR_BENCH": "0"}):
            rs = {r.name: r for r in d.run_all()}
        self.assertFalse(os.path.exists(os.path.join(self.home, "MASTER.md")))
        for name in ("self docs", "file map"):
            self.assertEqual(rs[name].status, "PASS", rs[name].detail)


class Timing(ForemanTestCase):
    def test_a_slow_check_tops_the_slowest_list(self):  # T-2279
        import unittest.mock as mock

        def slow():
            time.sleep(0.3)
            return d.Result("disk", "PASS", "stub")
        # every other check is stubbed fast: the real ones read this machine's state and take seconds
        fast = {k: (lambda *a, **kw: d.Result("fast", "PASS")) for k in dir(d) if k.startswith("check_")}
        fast["check_disk"] = slow
        with mock.patch.multiple(d, **fast), mock.patch.dict(os.environ, {"FOREMAN_DOCTOR_BENCH": "0"}):
            rs = d.run_all()
        top = d.slowest(rs)
        self.assertEqual(len(top), 3)
        self.assertEqual(top[0]["name"], "disk")
        self.assertGreaterEqual(top[0]["ms"], 300)
        self.assertEqual(next(r for r in rs if r.name == "disk").ms, top[0]["ms"])
        self.assertEqual([t["ms"] for t in top], sorted((t["ms"] for t in top), reverse=True))

    def _run_stubbed(self, env, **extra):
        import unittest.mock as mock
        fast = {k: (lambda *a, **kw: d.Result("fast", "PASS")) for k in dir(d) if k.startswith("check_")}
        for k, name in (("check_hook_latency", "hook latency"), ("check_hook_exit_codes", "hook exit codes"),
                        ("check_injection_budgets", "injection budgets")):
            fast[k] = lambda *a, _n=name, **kw: d.Result(_n, "PASS")
        fast.update(extra)
        with mock.patch.multiple(d, **fast), mock.patch.dict(os.environ, env):
            return d.run_all()

    def test_the_login_status_is_read_once_and_never_in_a_background_free_run(self):  # T-10930, T-13940
        import unittest.mock as mock
        login = mock.Mock(return_value=d.Result("claude login", "WARN", "expires in 3 days"))
        with mock.patch.dict(os.environ):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            rs = self._run_stubbed({"FOREMAN_DOCTOR_BENCH": "0"}, check_login_expiry=login)
            self.assertEqual(login.call_count, 1, "one login read per doctor run, not two")
            self.assertIn("claude login", [r.name for r in rs])
        login.reset_mock()
        rs = self._run_stubbed({"FOREMAN_NO_BACKGROUND": "1", "FOREMAN_DOCTOR_BENCH": "0"}, check_login_expiry=login)
        login.assert_not_called()  # a test's doctor run never starts the real claude binary
        self.assertNotIn("claude login", [r.name for r in rs])

    def test_a_doctor_run_shows_the_login_and_the_flaky_classes_lines_together(self):  # T-13940
        import unittest.mock as mock
        flaky = mock.Mock(return_value=d.Result("flaky classes", "PASS", "last 7 days: test_a.K (3 flakes)"))
        with mock.patch.dict(os.environ):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            rs = self._run_stubbed({"FOREMAN_DOCTOR_BENCH": "0"}, check_flaky_classes=flaky, check_login_expiry=mock.Mock(
                return_value=d.Result("claude login", "WARN", "expires in 3 days")))
        shown = {r.name: r.detail for r in rs}
        self.assertEqual((shown["claude login"], shown["flaky classes"]),
                         ("expires in 3 days", "last 7 days: test_a.K (3 flakes)"))
        rs = self._run_stubbed({"FOREMAN_DOCTOR_BENCH": "0"}, check_flaky_classes=mock.Mock(return_value=None))
        self.assertNotIn("flaky classes", [r.name for r in rs], "nothing flaked: no line")

    def test_a_slow_bench_is_charged_to_hook_latency(self):  # T-2279
        def slow_bench(load):
            time.sleep(0.3)
            return {}
        rs = self._run_stubbed({"FOREMAN_DOCTOR_BENCH": "1"}, bench_runs=slow_bench, busy=lambda: False,
                               _bench_and_injection=lambda b: ({}, {}))
        by = {r.name: r for r in rs}
        self.assertEqual(d.slowest(rs)[0]["name"], "hook latency")
        self.assertGreaterEqual(by["hook latency"].ms, 300)
        self.assertIsNone(by["hook exit codes"].ms)
        self.assertIsNone(by["injection budgets"].ms)

    def test_an_over_budget_bench_is_measured_again_before_it_fails(self):  # T-4098
        over = {"SessionStart": {"p95": 190, "budget": 150, "ok": False}}
        fine = {"SessionStart": {"p95": 70, "budget": 150, "ok": True}}
        for second, want in ((fine, "PASS"), (over, "FAIL")):
            seen = []

            def bench(runs, _second=second):
                seen.append(runs)
                return (over if len(seen) == 1 else _second), {}
            rs = self._run_stubbed({"FOREMAN_DOCTOR_BENCH": "1"}, busy=lambda: False, _bench_and_injection=bench,
                                   check_hook_latency=d.check_hook_latency)
            self.assertEqual({r.name: r for r in rs}["hook latency"].status, want, "a burst passes, a slowdown fails")
            self.assertEqual(len(seen), 2, "measured again")
            self.assertGreater(seen[1], seen[0], "with more runs")

    def test_unmeasured_rows_are_none_and_briefs_and_views_are_timed(self):  # T-2279
        rs = {r.name: r for r in self._run_stubbed({"FOREMAN_DOCTOR_BENCH": "0"})}
        self.assertIsNone(rs["hook latency"].ms)
        self.assertIsNotNone(rs["briefs"].ms)
        self.assertIsNotNone(rs["views"].ms)
        self.assertNotIn("hook latency", [s["name"] for s in d.slowest(list(rs.values()))])

    def test_json_and_verbose_carry_the_timings(self):
        self.fm("init")
        out = json.loads(self.fm("doctor", "--json", check=False, env={"HOME": self.tmp}).stdout)
        self.assertEqual(len(out["slowest"]), 3)
        self.assertTrue(all("ms" in r for r in out["results"]))
        self.assertRegex(self.fm("doctor", "-v", check=False, env={"HOME": self.tmp}).stdout,
                         r"slowest: .+ \d+ ms, .+ \d+ ms, .+ \d+ ms")
        self.assertNotIn("slowest:", self.fm("doctor", check=False, env={"HOME": self.tmp}).stdout)

    def test_model_alias(self):  # T-3742
        ok = {"model": "best", "switchModelsOnFlag": True}
        self.assertEqual(d.check_model_alias(ok).status, "PASS")
        for bad in ({}, {"model": "opus", "switchModelsOnFlag": True}, {"model": "claude-opus-4-8", "switchModelsOnFlag": True},
                    {"model": "best"}, {"model": "best", "switchModelsOnFlag": False}):
            r = d.check_model_alias(bad)
            self.assertEqual((r.name, r.status), ("model", "WARN"), bad)
            self.assertIn("best", r.detail)
        self.assertIn("model", d.FIXERS)

    def test_repair_writes_the_alias_and_leaves_a_pin_and_off_alone(self):  # T-3742
        claude = os.path.join(self.tmp, ".claude")
        os.makedirs(claude)
        path = os.path.join(claude, "settings.json")

        def write(s):
            with open(path, "w") as f:
                json.dump(s, f)

        def run_repair():
            p = self.fm("doctor", "--repair", check=False, env={"HOME": self.tmp})
            with open(path) as f:
                return json.load(f), p
        write({"model": "claude-opus-4-8", "theme": "dark"})
        s, p = run_repair()
        self.assertEqual(s, {"model": "best", "theme": "dark", "switchModelsOnFlag": True}, p.stdout)
        with open(os.path.join(self.home, "models.json"), "w") as f:
            json.dump({"pin": "claude-opus-4-1"}, f)
        s, _ = run_repair()
        self.assertEqual(s["model"], "claude-opus-4-1")
        with open(os.path.join(self.home, "models.json"), "w") as f:
            json.dump({"newest": False}, f)
        write({"model": "opus"})
        self.assertEqual(run_repair()[0], {"model": "opus"})


class CardLine(ForemanTestCase):  # T-5613: one "calling cards:" line: real calls in 14 days, cards never called, lowest rate
    NOW = "2026-11-20T12:00:00Z"
    CARDS = ({"shout": {}, "upper": {}, "old-card": {}, "bench-only": {}, "idle": {}}, {})

    def row(self, card, cls, at="2026-11-19T00:00:00Z", via="cli"):
        return {"at": at, "card": card, "class": cls, "seconds": 1.0, "cached": False, "via": via}

    def ledger(self, rows, rotated=()):
        from sampo import callcards
        p = callcards.calls_path()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows) + "{torn line\n")
        with open(p + ".1", "w") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rotated))

    def line(self):
        from unittest import mock
        from sampo import callcards
        self.fm("init")
        p = c.find_project(self.repo, create=False)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": self.NOW}), mock.patch.object(
                callcards, "cards", return_value=self.CARDS), mock.patch.object(
                callcards, "call", side_effect=AssertionError("the line never calls a card")), mock.patch.object(
                callcards.Session, "call", side_effect=AssertionError("the line never calls a model")):
            return d.check_card_calls()

    def test_card_line_counts_real_calls_in_the_window_and_names_the_lowest_rate(self):
        self.ledger([self.row("shout", "pass"), self.row("shout", "pass"), self.row("shout", "pass"),
                     self.row("upper", "check_failed", via="smith"),
                     self.row("bench-only", "pass", via="bench"),  # a bench arm's call: not real
                     self.row("old-card", "pass", at="2026-10-01T00:00:00Z")],  # outside the window
                    rotated=[self.row("shout", "pass", at="2026-11-18T00:00:00Z")])
        r = self.line()
        self.assertEqual((r.name, r.status), ("calling cards", "PASS"))
        for words in ("5 real calls in 14 days", "3 cards never called", "lowest pass rate: upper 0.33"):
            self.assertIn(words, r.detail)

    def test_card_line_window_is_fourteen_days_inclusive_of_the_edge(self):
        self.ledger([self.row("shout", "pass", at="2026-11-06T12:00:00Z"),
                     self.row("shout", "pass", at="2026-11-06T11:59:59Z")])
        self.assertIn("1 real call in 14 days", self.line().detail)

    def test_card_line_with_no_ledger_says_no_calls_and_counts_every_card_idle(self):
        r = self.line()
        self.assertEqual(r.status, "PASS")
        self.assertIn("0 real calls in 14 days", r.detail)
        self.assertIn("5 cards never called", r.detail)
        self.assertNotIn("lowest pass rate", r.detail)

    def test_retire_flag_names_a_card_with_ten_fresh_calls_under_the_rate_and_removes_nothing(self):  # T-5617
        from sampo import callcards
        self.ledger([self.row("upper", "check_failed") for _ in range(10)] +
                    [self.row("idle", "check_failed") for _ in range(9)] +  # nine: too few to judge
                    [self.row("shout", "pass") for _ in range(12)])
        r = self.line()
        self.assertEqual(r.status, "WARN")
        self.assertRegex(r.detail, r"retire\? upper \(0\.\d\d over 10 fresh calls\) \(sampo card prune")
        self.assertFalse(os.path.exists(callcards.retired_path()), "flagged, never removed")

    def test_a_card_whose_patterns_keep_it_out_is_named(self):  # T-13894: conflict-hunks shipped unloadable, unsaid
        self.ledger([])
        with unittest.mock.patch.object(self, "CARDS", ({"shout": {}}, {"nested": "hand '(a+)+$' nests a repeat"})):
            r = self.line()
        self.assertEqual(r.status, "WARN")
        self.assertIn("1 card can't load: nested (hand '(a+)+$' nests a repeat)", r.detail)


class StagedHunkHygiene(_TmpDir):  # T-3892: the staged-secret scan reads the lines a change adds, and only those
    def test_only_added_lines_are_scanned(self):
        repo = git_repo(self.t, "r")
        key = "API_KEY = 'sk-ant-api03-abcdefghijklmnopqrstu'"  # pragma: allowlist secret
        self.write("r/hooks.py", f'"""Docstring: the {key} note lives in the secret store."""\nX = 1\n')
        subprocess.run(["git", "-C", repo, "add", "hooks.py"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "docstring"], check=True)
        self.write("r/hooks.py", f'"""Docstring: the {key} note lives in the secret store."""\nX = 2\n')
        subprocess.run(["git", "-C", repo, "add", "hooks.py"], check=True)
        self.assertEqual(d.check_git_hygiene(repo).status, "PASS", "a line already in HEAD isn't this change's")

    def test_an_added_line_that_starts_with_plus_signs_is_still_scanned(self):
        repo = git_repo(self.t, "r")
        self.write("r/core.py", "X = 1\n")
        subprocess.run(["git", "-C", repo, "add", "core.py"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "base"], check=True)
        self.write("r/core.py", "X = 1\n++ API_KEY = 'sk-ant-api03-abcdefghijklmnopqrstu'\n")  # pragma: allowlist secret
        subprocess.run(["git", "-C", repo, "add", "core.py"], check=True)
        r = d.check_git_hygiene(repo)
        self.assertEqual(r.status, "FAIL", r.detail)
        self.assertIn("core.py", r.detail)


class ProofsGoStale(_TmpDir):  # T-2920: a done task's `sampo shot PAGE` proof is stale after a commit to its page or css/js
    def commit(self, when):
        env = dict(os.environ, GIT_AUTHOR_DATE=f"{when} +0000", GIT_COMMITTER_DATE=f"{when} +0000",
                   GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
                   GIT_COMMITTER_EMAIL="t@example.invalid")
        subprocess.run(["git", "-C", self.t, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.t, "commit", "-qm", "c"], check=True, env=env)

    def test_a_commit_to_its_css_makes_the_proof_stale_and_an_unrelated_one_does_not(self):
        subprocess.run(["git", "-C", self.t, "init", "-q"], check=True)
        self.write("page.html", '<link rel="stylesheet" href="style.css">\n<h1>x</h1>\n')
        self.write("style.css", "h1{}\n")
        self.write("other.txt", "x\n")
        self.commit("2000-01-01T00:00:00")
        line = "- (step 1) `sampo shot page.html` [ran] exit 0 (2000-01-02T00:00:00Z)"  # the proof's time
        brief = types.SimpleNamespace(id="T-1", status="done", meta={}, evidence=lambda: [line])
        p = types.SimpleNamespace(root=self.t, slug="t", dir=self.t)
        with unittest.mock.patch.object(c, "load_briefs", return_value=[brief]):
            self.write("other.txt", "y\n")
            self.commit("2000-01-03T00:00:00")
            self.assertEqual(d.check_proofs(p).status, "PASS", "an unrelated commit is no staleness")
            self.write("style.css", "h1{color:red}\n")
            self.commit("2000-01-04T00:00:00")
            r = d.check_proofs(p)
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("T-1's proof of page.html is stale", r.detail)


class StaleSiteStats(ForemanTestCase):
    """T-4868: the daily stats refresh stalled for two weeks and nothing said so: doctor and the self-check name
    site/data/stats.json once its generated day is more than 2 days old."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def stats(self, generated, script=True):
        os.makedirs(os.path.join(self.repo, "site", "data"), exist_ok=True)
        if script:
            with open(os.path.join(self.repo, "site", "stats.py"), "w") as f:
                f.write("# the stats script\n")
        with open(os.path.join(self.repo, "site", "data", "stats.json"), "w") as f:
            json.dump({"generated": generated}, f)

    def test_a_file_older_than_two_days_warns_naming_it_and_two_days_is_quiet(self):
        from sampo import selfcheck
        self.stats("2026-11-02")
        r = d.check_stats_fresh([self.p], today="2026-11-17")
        self.assertEqual(r.status, "WARN")
        self.assertIn("site/data/stats.json", r.detail)
        self.assertIn("2026-11-02", r.detail)
        self.assertIn("15 days", r.detail)
        hit = selfcheck.stale_stats(self.p, [], time.mktime((2026, 11, 17, 12, 0, 0, 0, 0, -1)))
        self.assertIn("site/data/stats.json", hit)
        self.assertIn("15 days", hit)
        self.assertEqual(d.check_stats_fresh([self.p], today="2026-11-04").status, "PASS")  # 2 days: within the window
        self.assertEqual(d.check_stats_fresh([self.p], today="2026-11-05").status, "WARN")  # 3 days: named
        self.assertIsNone(selfcheck.stale_stats(self.p, [], time.mktime((2026, 11, 4, 12, 0, 0, 0, 0, -1))))

    def test_a_tree_with_no_stats_script_or_an_unreadable_file_says_what_it_can(self):
        from sampo import selfcheck
        self.assertEqual(d.check_stats_fresh([self.p], today="2026-11-17").status, "PASS")  # no site/stats.py: not its job
        self.assertIsNone(selfcheck.stale_stats(self.p, [], time.time()))
        self.stats("not a day")
        self.assertEqual(d.check_stats_fresh([self.p], today="2026-11-17").status, "WARN")
        os.remove(os.path.join(self.repo, "site", "data", "stats.json"))
        self.assertIn("readable", d.check_stats_fresh([self.p], today="2026-11-17").detail)

    def test_T7885_live_publishing_main_refresh_goes_stale_two_weeks_after_its_day(self):
        # the tree's own file only changes when a data commit is merged back, so judging it would warn forever
        # T-7885: the late day is derived from the refresh day, so no future literal date sits in the test to go stale
        from sampo import prove
        late = (datetime.date(2026, 11, 16) + datetime.timedelta(days=14)).isoformat()
        self.stats("2026-11-02")
        prove.remember(self.repo)  # a trusted tree: live publishing can run its stats script
        c.update_meta(self.p, genesis_live={"remote": "origin", "since": "2026-11-01T00:00:00Z", "stats_day": "2026-11-16",
                                            "last": {"at": "2026-11-17T01:00:00Z", "result": "waiting: fm ship is testing"}})
        self.assertEqual(d.check_stats_fresh([self.p], today="2026-11-17").status, "PASS")
        r = d.check_stats_fresh([self.p], today=late)
        self.assertEqual(r.status, "WARN")
        self.assertIn("on main was last refreshed 2026-11-16", r.detail)
        self.assertIn("waiting: fm ship is testing", r.detail)  # the live loop's own record says why
        self.assertNotIn("python3 site/stats.py", r.detail, "live publishing doesn't run it by hand")

    def test_T7886_never_refreshed_live_stats_go_stale_ten_days_after_since(self):
        # T-7886: a live tree never refreshed is dated by its since day, not by a stats day
        from sampo import prove
        since = datetime.date(2026, 11, 20)
        self.stats("2026-11-02")
        prove.remember(self.repo)
        c.update_meta(self.p, genesis_live={"remote": "origin", "since": f"{since.isoformat()}T00:00:00Z"})
        self.assertEqual(d.check_stats_fresh([self.p], today=(since + datetime.timedelta(days=1)).isoformat()).status, "PASS")
        late = (since + datetime.timedelta(days=10)).isoformat()
        self.assertEqual(d.check_stats_fresh([self.p], today=late).status, "WARN")


    def test_live_publishing_with_an_untrusted_stats_script_names_the_trust_step_not_a_stale_alarm(self):
        # T-4868: publish never runs a script the user hasn't said yes to, so no refresh is coming: say what unblocks it
        from sampo import selfcheck
        self.stats("2026-11-02")
        c.update_meta(self.p, genesis_live={"remote": "origin", "since": "2026-11-01T00:00:00Z", "stats_day": "2026-11-05"})
        r = d.check_stats_fresh([self.p], today="2026-11-17")
        self.assertEqual(r.status, "WARN")
        self.assertIn("isn't trusted", r.detail)
        self.assertIn("sampo prove --yes-run", r.detail)
        self.assertNotIn("sampo genesis shows why", r.detail)
        hit = selfcheck.stale_stats(self.p, [], time.mktime((2026, 11, 17, 12, 0, 0, 0, 0, -1)))
        self.assertIn("sampo prove --yes-run", hit)


class HookErrors(ForemanTestCase):
    def test_the_latest_error_is_named(self):
        # round 5 (brainstorm, reliability): "2 hook errors" alone sends the user digging through the log
        log = os.path.join(self.home, "state", "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "w") as f:
            f.write(f"{c.now()} Stop Traceback (most recent call last):\n  File \"x\", line 1\nKeyError: 'drive'\n"
                    f"{c.now()} PreToolUse Traceback (most recent call last):\n  File \"y\", line 2\n"
                    "NameError: name '_new_context_file' is not defined\n")
        r = d.check_hook_errors()
        self.assertEqual(r.status, "WARN")
        self.assertIn("2 hook error(s)", r.detail)
        self.assertIn("PreToolUse NameError: name '_new_context_file' is not defined", r.detail)
        with open(log, "a") as f:
            f.write(f"{c.now()} Stop\x1b]0;x\x07 ValueError: bad \x1b[2Jtitle\n")
        self.assertNotIn("\x1b", d.check_hook_errors().detail)

    def test_a_hot_or_wedged_busy_lock_warns_naming_its_holder(self):  # T-3535
        path = os.path.join(self.home, "state", "logs", "lock-busy.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        holder = "lock busy: ~/p (last known holder: pid 4242, took it 75.0 s ago: sampo focus T-1)"
        for by, held, warn in (({"Stop": 2}, 1.5, False), ({"Stop": 2}, 75.0, True),
                               ({"builder mark": 51}, None, True)):
            with open(path, "w") as f:
                json.dump({"since": c.now(), "last": c.now(), "by": by, "holder": holder, "held": held}, f)
            r = d.check_hook_errors()
            self.assertEqual(r.status, "WARN" if warn else "PASS", (by, held, r.detail))
            if warn:
                self.assertIn("pid 4242", r.detail)
                self.assertIn(f"{sum(by.values())} hook write(s) skipped", r.detail)

    def test_doctor_feeds_its_fails_and_hook_tracebacks_to_the_signal_to_fix_loop(self):  # T-2349
        self.fm("init")
        p = c.find_project(self.repo)
        log = os.path.join(self.home, "state", "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "w") as f:  # three hook runs in three hours hit one traceback; a paused-line is not a traceback
            for i in range(3):
                f.write(f"{c.iso(time.time() - 7200 * (i + 1))} Stop Traceback (most recent call last):\n  File \"x\", line 1\n"
                        "KeyError: 'drive'\n")
            f.write(f"{c.now()} Stop paused for 10 min after 3 failures in a row (it runs again at 10:00)\n")
        results = [d.Result("hook latency", "FAIL", "PreToolUse p95 41ms > 25ms"),
                   d.Result("footprint", "WARN", "big"), d.Result("disk", "PASS", "fine")]
        for sid in ("s1", "s2", "s3"):
            made = d.feed_self_failures(p, results, sid)
        titles = [b.title for b in c.load_briefs(p)]
        self.assertEqual(len([t for t in titles if "hook latency" in t]), 1, titles)
        self.assertEqual(len([t for t in titles if "keyerror" in t]), 1, titles)
        self.assertFalse([t for t in titles if "footprint" in t or "paused" in t], "a WARN or a pause is not a failure")
        self.assertEqual(len(made), 1, "the third session filed the latency one (the tracebacks were filed at the first)")
        self.assertEqual(d.feed_self_failures(p, results, "s4"), [], "a fourth session files nothing more")

    def test_one_hours_tracebacks_of_one_bug_are_one_run_and_a_failing_feed_does_not_stop_the_rest(self):  # T-2349 review
        from unittest import mock
        from sampo import recall
        self.fm("init")
        p = c.find_project(self.repo)
        log = os.path.join(self.home, "state", "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "w") as f:  # a storm: five tracebacks of one bug inside one hour is one run, not five
            for i in range(5):
                f.write(f"2099-01-01T00:0{i}:00Z Stop Traceback (most recent call last):\n  File \"x\", line 1\n"
                        "KeyError: 'drive'\n")
        d.feed_self_failures(p, [], "s1")
        self.assertEqual([b for b in c.load_briefs(p) if "keyerror" in b.title], [])
        open(log, "w").close()
        seen, real = [], recall.note_own

        def flaky(pp, text, who, *a, **k):
            seen.append(text)
            if len(seen) == 1:
                raise RuntimeError("lock gone")
            return real(pp, text, who, *a, **k)
        results = [d.Result("one", "FAIL", "a"), d.Result("two", "FAIL", "b")]
        with mock.patch.object(recall, "note_own", flaky):
            d.feed_self_failures(p, results, "s1")
        self.assertEqual(len(seen), 2, "the second feed ran after the first raised")

    def test_an_error_from_code_changed_since_is_stale(self):
        # T-1139: NameError BATCH_AT came from a half-written edit; the line it names no longer reads that way
        log = os.path.join(self.home, "state", "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        src = os.path.join(d.PLUGIN, "lib", "sampo", "doctor.py")
        with open(src) as f:
            first = f.readline().rstrip("\n")
        frame = f"  File \"{src}\", line 1, in <module>\n"
        with open(log, "w") as f:
            f.write(f"{c.now()} PostToolUse Traceback (most recent call last):\n{frame}    if n == BATCH_AT and x:\n"
                    "NameError: name 'BATCH_AT' is not defined\n")
        r = d.check_hook_errors()
        self.assertEqual(r.status, "PASS", r.detail)
        self.assertIn("changed since", r.detail)
        with open(log, "a") as f:  # the same line as the file has now: a live error
            f.write(f"{c.now()} PostToolUse Traceback (most recent call last):\n{frame}    {first.strip()}\n"
                    "ValueError: still broken\n")
        self.assertEqual(d.check_hook_errors().status, "WARN")

    def test_upstream_reads_a_week_of_hook_errors_and_failures(self):
        # T-1076: hooks.log entries and every project's failure signatures of the last 7 days, matched case-blind
        self.fm("init")
        p = c.find_project(self.repo)
        ago = lambda days: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - days * 86400))
        log = os.path.join(self.home, "state", "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "w") as f:
            f.write(f"{ago(10)} SubagentStop failed: classifyHandoffIfNeeded is not defined\n"  # too old
                    f"{ago(3)} SubagentStop Traceback (most recent call last):\n"
                    "ReferenceError: classifyHandoffIfNeeded is not defined\n")
        with open(os.path.join(p.dir, "failures.jsonl"), "a") as f:
            rec = {"sig": "agent failed: classifyhandoffifneeded is not defined", "task": None, "at": c.now()}
            f.write(json.dumps(rec) + "\n" + json.dumps(dict(rec, hinted=True)) + "\n[1]\n")  # neither is a new error
        r = d.check_upstream(version=(2, 1, 40))
        self.assertEqual(r.status, "WARN")
        self.assertIn("issues/22087 (seen 2×)", r.detail)
        self.assertEqual(d.check_upstream(errors=[], version=(2, 1, 40)).status, "PASS")


class CoreIntegrity(unittest.TestCase):
    """Round 7: protected core that differs from the last commit is named (a tamper and half-edit check)."""

    def test_uncommitted_core_changes_are_named(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(d.check_core_integrity(t).status, "PASS", "not a git checkout: nothing to compare")
            repo = git_repo(t, "fh")
            os.makedirs(os.path.join(repo, "plugin", "lib"))
            path = os.path.join(repo, "plugin", "lib", "fmx.py")
            with open(path, "w") as f:
                f.write("x = 1\n")
            subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
            subprocess.run(["git", "-C", repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"],
                           check=True)
            self.assertEqual(d.check_core_integrity(repo).status, "PASS")
            with open(path, "w") as f:
                f.write("x = 2\n")
            r = d.check_core_integrity(repo)
            self.assertEqual(r.status, "WARN")
            self.assertIn("plugin/lib/fmx.py", r.detail)
            wt = os.path.join(t, "wt")  # a worktree's .git is a file, and it is still a checkout
            subprocess.run(["git", "-C", repo, "worktree", "add", "-q", "--detach", wt], check=True)
            with open(os.path.join(wt, "plugin", "lib", "fmx.py"), "w") as f:
                f.write("x = 3\n")
            self.assertEqual(d.check_core_integrity(wt).status, "WARN")

    def test_core_the_active_task_changes_in_scope_passes_and_names_it(self):
        # T-1998: every fm check of a core task warned "git checkout it back" about the task's own edits
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as t:
            repo = git_repo(t, "fh")
            os.makedirs(os.path.join(repo, "plugin", "lib"))
            for n in ("fmx.py", "fmy.py"):
                with open(os.path.join(repo, "plugin", "lib", n), "w") as f:
                    f.write("x = 1\n")
            subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
            subprocess.run(["git", "-C", repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"],
                           check=True)
            with open(os.path.join(repo, "plugin", "lib", "fmx.py"), "w") as f:
                f.write("x = 2\n")
            task = SimpleNamespace(id="T-1", meta={"scope": ["plugin/lib/fmx.py"]})
            r = d.check_core_integrity(repo, task)
            self.assertEqual((r.status, "T-1" in r.detail), ("PASS", True), r.detail)
            self.assertEqual(d.check_core_integrity(repo, SimpleNamespace(id="T-1", meta={})).status, "WARN")
            with open(os.path.join(repo, "plugin", "lib", "fmy.py"), "w") as f:
                f.write("y = 2\n")
            r = d.check_core_integrity(repo, task)
            self.assertEqual(r.status, "WARN")
            self.assertIn("plugin/lib/fmy.py", r.detail)
            self.assertNotIn("fmx.py", r.detail)

    def test_description_budget(self):
        with tempfile.TemporaryDirectory() as t:
            os.makedirs(os.path.join(t, "skills", "big"))
            with open(os.path.join(t, "skills", "big", "SKILL.md"), "w") as f:
                f.write("---\nname: big\ndescription: " + "x" * 7000 + "\n---\n")
            r = d.check_footprint(os.path.join(t, "none.md"), os.path.join(t, "none.md"), plugin=t)
            self.assertEqual(r.status, "FAIL")
            self.assertIn("descriptions", r.detail)
            dense = os.path.join(t, "dense.md")  # few lines, many tokens: the line budget alone misses it
            with open(dense, "w") as f:
                f.write(("x" * 300 + "\n") * 40)
            r = d.check_footprint(dense, os.path.join(t, "none.md"), plugin=os.path.join(t, "none"))
            self.assertEqual(r.status, "FAIL")
            self.assertIn("chars", r.detail)
        self.assertEqual(d.check_footprint(os.path.join(PLUGIN, "rules", "sampo.md"),
                                           os.path.join(PLUGIN, "none.md")).status, "PASS")


class FootprintRatchet(unittest.TestCase):  # T-2281
    def setUp(self):
        self.t = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.t)
        self.p = type("P", (), {"dir": self.t})()
        self.md = os.path.join(self.t, "none.md")
        self.plugin = os.path.join(self.t, "plugin")
        os.makedirs(self.plugin)

    def rules(self, n):
        path = os.path.join(self.t, "rules.md")
        with open(path, "w") as f:
            f.write("x" * (n - 1) + "\n")
        return path

    def decide(self, date, text):
        with open(os.path.join(self.t, "decisions.md"), "a") as f:
            f.write(f"| {date} | {text} | why |\n")

    def check(self, n):
        return d.check_footprint(self.rules(n), self.md, plugin=self.plugin, project=self.p)

    def test_no_record_passes_and_a_record_within_two_percent_passes(self):
        self.assertEqual(self.check(1000).status, "PASS")
        d.record_footprint(self.p, self.rules(1000), self.plugin)
        self.assertEqual(self.check(1020).status, "PASS")

    def transcripts(self, folder, notes):
        """One session file per entry of notes: a SessionStart note, then a PreToolUse and a PostToolUse note of n chars."""
        os.makedirs(folder, exist_ok=True)
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())
        for i, n in enumerate(notes):
            with open(os.path.join(folder, f"s{i}.jsonl"), "w") as f:
                for hook, size in (("SessionStart:startup", 900), ("PreToolUse:Bash", n), ("PostToolUse:Read", n)):
                    f.write(json.dumps({"type": "attachment", "timestamp": stamp, "attachment": {
                        "type": "hook_additional_context", "hookName": hook, "content": ["Sampo" + "x" * (size - 5)]}}) + "\n")

    def test_the_notes_real_sessions_get_are_recorded_and_judged(self):  # T-2533: the bench sees a note's size, not how often it fires
        from sampo import cost
        folder = os.path.join(self.t, "sessions")
        self.transcripts(folder, [50, 100, 100, 100, 5000])
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_DOCTOR_BENCH": "1"}), \
                unittest.mock.patch.object(cost, "project_folders", return_value=[folder]):
            d.record_footprint(self.p, self.rules(1000), self.plugin, extra={})
            with open(os.path.join(self.t, "footprint.json")) as f:
                self.assertEqual(json.load(f)["metrics"][d.NOTES_KEY], 200, "the median session, PreToolUse and PostToolUse only")
            self.transcripts(folder, [140] * 5)
            self.assertEqual(self.check(1000).status, "PASS", "sessions differ in length: 40% is no step")
            self.transcripts(folder, [160] * 5)
            r = self.check(1000)
            self.assertEqual(r.status, "WARN")
            self.assertIn(f"{d.NOTES_KEY} 200 -> 320", r.detail)
            for i in range(4):
                os.remove(os.path.join(folder, f"s{i}.jsonl"))
            self.assertEqual(self.check(1000).status, "PASS", "too few sessions: not judged")

    def test_a_zero_or_empty_record_is_ignored(self):
        for rec in ({"at": "2000-01-01", "metrics": {"rules chars": 0, "descriptions chars": 0}}, {"at": "x"}, {"metrics": {}}):
            with open(os.path.join(self.t, "footprint.json"), "w") as f:
                json.dump(rec, f)
            self.assertEqual(self.check(1000).status, "PASS")

    def test_growth_over_two_percent_warns_naming_the_metric(self):
        d.record_footprint(self.p, self.rules(1000), self.plugin)
        r = self.check(1021)
        self.assertEqual(r.status, "WARN")
        self.assertIn("rules chars", r.detail)
        self.assertIn("cut", r.detail)
        self.assertNotIn("fm decide", r.detail)

    def test_a_decision_naming_the_metric_no_longer_clears_it(self):  # T-2358: a session can't waive its own gate
        d.record_footprint(self.p, self.rules(1000), self.plugin)
        self.decide("2999-01-01", "footprint: rules chars +5% for the reply format")
        self.assertEqual(self.check(1050).status, "WARN")

    def git_tree(self):  # T-2535: the shipped tree is a real repo, so growth is walked commit by commit with git
        repo = os.path.join(self.t, "wt")
        os.makedirs(os.path.join(repo, "plugin", "rules"))
        subprocess.run(["git", "-C", repo, "init", "-q"], check=True)
        return repo

    def commit(self, repo, msg, files):
        for rel, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(repo, rel)), exist_ok=True)
            with open(os.path.join(repo, rel), "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                        "commit", "-qm", msg], check=True)
        return subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def ship(self, repo, msg, files):
        sha = self.commit(repo, msg, files)
        lines = d.record_footprint(self.p, os.path.join(repo, "plugin", "rules", "sampo.md"),
                                   os.path.join(repo, "plugin"), sha=sha, repo=repo)
        return sha, lines

    def saved(self):
        with open(os.path.join(self.t, "footprint.json")) as f:
            return json.load(f)

    def test_names_the_shipped_commit(self):  # T-2535: the record says which commit set each value
        repo = self.git_tree()
        self.ship(repo, "base", {"plugin/rules/sampo.md": "x" * 999 + "\n"})
        moved, lines = self.ship(repo, "a 1% change", {"plugin/rules/sampo.md": "x" * 1009 + "\n"})
        self.assertEqual(lines, [], "1% is inside the band: nothing grew past it")
        self.assertEqual(self.saved()["sha"], moved)
        self.assertEqual(self.saved()["shas"]["rules chars"], f"{moved[:9]} a 1% change")
        self.assertEqual(d._ratchet(self.p, {"rules chars": 1100, "descriptions chars": 0, "largest SKILL chars": 0}),
                         [f"rules chars 1010 -> 1100 (+8%) since {moved[:9]} a 1% change"],
                         "growth no ship has walked yet is dated by its baseline, not blamed on it")

    def test_skill_growth_is_attributed(self):  # T-2535: the first commit past the band is named
        repo = self.git_tree()
        self.ship(repo, "base", {"plugin/rules/sampo.md": "x" * 99 + "\n", "plugin/skills/a/SKILL.md": "s" * 500})
        self.commit(repo, "unrelated", {"README": "hi"})
        grow = self.commit(repo, "grow the skill", {"plugin/skills/a/SKILL.md": "s" * 1000})
        self.commit(repo, "not the growth", {"README": "bye"})
        tip = self.commit(repo, "the ship", {"README": "ship"})
        lines = d.record_footprint(self.p, os.path.join(repo, "plugin", "rules", "sampo.md"),
                                   os.path.join(repo, "plugin"), sha=tip, repo=repo)
        self.assertEqual(lines, [f"largest SKILL chars 500 -> 1000 (+100%) from {grow[:9]} grow the skill"])

    def test_ship_prints(self):  # T-2535: a held growth prints its line and keeps the old value and its commit
        repo = self.git_tree()
        base, _ = self.ship(repo, "base", {"plugin/rules/sampo.md": "x" * 999 + "\n"})
        grow, lines = self.ship(repo, "more rules", {"plugin/rules/sampo.md": "x" * 1049 + "\n"})
        self.assertEqual(lines, [f"rules chars 1000 -> 1050 (+5%) from {grow[:9]} more rules"])
        self.assertEqual(self.saved()["metrics"]["rules chars"], 1000)
        self.assertEqual(self.saved()["shas"]["rules chars"], f"{base[:9]} base")

    def test_a_held_growth_keeps_the_commit_that_grew_it(self):  # T-2535: a later ship and doctor name the same commit
        repo = self.git_tree()
        base, _ = self.ship(repo, "base", {"plugin/rules/sampo.md": "x" * 999 + "\n"})
        grow, _ = self.ship(repo, "more rules", {"plugin/rules/sampo.md": "x" * 1049 + "\n"})
        want = [f"rules chars 1000 -> 1050 (+5%) from {grow[:9]} more rules"]
        now = {"rules chars": 1050, "descriptions chars": 0, "largest SKILL chars": 0}
        self.assertEqual(d._ratchet(self.p, now), want)
        self.assertEqual(self.ship(repo, "unrelated", {"README": "hi"})[1], want)
        rec = self.saved()  # a record from before the growing commit was kept: walked from the metric's own baseline
        rec.pop("grew")
        c.write_atomic(os.path.join(self.t, "footprint.json"), json.dumps(rec))
        self.assertEqual(self.ship(repo, "unrelated too", {"README": "ho"})[1], want)
        self.assertEqual(d._ratchet(self.p, now), want)
        self.ship(repo, "cut it", {"plugin/rules/sampo.md": "x" * 999 + "\n"})
        self.assertNotIn("grew", self.saved(), "no longer held: no commit to name")

    def test_growth_older_than_the_walk_names_no_culprit(self):  # T-2535: the first commit walked may not be the one
        repo = self.git_tree()
        self.ship(repo, "base", {"plugin/rules/sampo.md": "x" * 999 + "\n"})
        self.commit(repo, "more rules", {"plugin/rules/sampo.md": "x" * 1049 + "\n"})
        first = self.commit(repo, "unrelated", {"README": "hi"})
        with unittest.mock.patch.object(d, "FOOT_COMMITS", 1):
            _, lines = self.ship(repo, "the ship", {"README": "ho"})
        self.assertEqual(lines, [f"rules chars 1000 -> 1050 (+5%) at or before {first[:9]} unrelated"])

    BENCH = {"PreToolUse:Bash": {"p95": 40.0, "cpu_p95": 30.0, "load": 0.2},
             "Stop": {"p95": 90.0, "cpu_p95": 60.0, "load": 2.5}}

    def test_measured_metrics_are_injected_chars_and_each_hooks_p95(self):  # T-2358: what gen-0 section 6 names
        got = d.measured(self.BENCH, {"SessionStart": 1200, "UserPromptSubmit": 0})
        self.assertEqual(got, {"SessionStart chars": 1200, "PreToolUse:Bash p95 ms": 40.0})
        # T-2358 review: a loaded run's timing is another basis and a 0 size is a hook that failed: neither is measured
        self.assertEqual(d.measured(None, None), {})

    def record(self, rules=1000, **m):
        d.record_footprint(self.p, self.rules(rules), self.plugin, extra=m)

    def checkm(self, rules=1000, **m):
        return d.check_footprint(self.rules(rules), self.md, plugin=self.plugin, project=self.p, extra=m)

    def test_a_hooks_p95_has_a_fifteen_percent_band_and_counts_only_when_measured(self):
        self.record(**{"Stop p95 ms": 40.0})
        self.assertEqual(self.checkm(**{"Stop p95 ms": 45.0}).status, "PASS")  # +12.5%: jitter
        r = self.checkm(**{"Stop p95 ms": 47.0})
        self.assertEqual(r.status, "WARN")
        self.assertIn("Stop p95 ms", r.detail)
        self.assertEqual(self.checkm().status, "PASS")  # not measured this time: not judged

    def test_injected_chars_ride_the_two_percent_band(self):
        self.record(**{"SessionStart chars": 2000})
        self.assertEqual(self.checkm(**{"SessionStart chars": 2040}).status, "PASS")
        self.assertIn("SessionStart chars", self.checkm(**{"SessionStart chars": 2041}).detail)

    def test_per_call_notes_ride_the_two_percent_band(self):  # T-2533: a per-call note is judged as injected chars are
        self.record(**{"PreToolUse:Bash chars": 1000, "PostToolUse:Read chars": 500})
        self.assertEqual(self.checkm(**{"PreToolUse:Bash chars": 1010, "PostToolUse:Read chars": 500}).status, "PASS")
        r = self.checkm(**{"PreToolUse:Bash chars": 1030, "PostToolUse:Read chars": 500})
        self.assertEqual(r.status, "WARN")
        self.assertIn("PreToolUse:Bash chars", r.detail)

    def test_unmeasured_per_call_notes_are_not_judged(self):  # T-2533
        self.record(**{"PostToolUse:Bash chars": 800})
        self.assertEqual(self.checkm().status, "PASS")  # not measured this time: not judged

    def test_only_a_cut_of_at_least_the_growth_in_the_same_unit_clears_it(self):  # T-2358
        self.record(**{"SessionStart chars": 2000, "Stop p95 ms": 100.0})
        self.assertEqual(self.checkm(1050, **{"SessionStart chars": 1960}).status, "WARN")  # cut 40 < grew 50
        self.assertEqual(self.checkm(1050, **{"SessionStart chars": 1950}).status, "PASS")  # cut 50 pays for 50
        self.assertEqual(self.checkm(1050, **{"SessionStart chars": 2000, "Stop p95 ms": 10.0}).status,
                         "WARN")  # ms saved don't pay for chars added

    def test_a_hook_slower_is_never_paid_by_another_hook_or_a_skill_trim(self):  # T-2358 review
        self.record(**{"Stop p95 ms": 100.0, "PreToolUse:Bash p95 ms": 200.0})
        self.assertEqual(self.checkm(**{"Stop p95 ms": 150.0, "PreToolUse:Bash p95 ms": 100.0}).status, "WARN")
        rec = os.path.join(self.t, "footprint.json")
        with open(rec, "w") as f:
            json.dump({"at": "2000-01-01", "metrics": {"rules chars": 1000, "largest SKILL chars": 5000}}, f)
        # no SKILL in this plugin: largest SKILL reads 0, as a trimmed lazily loaded body would
        self.assertEqual(self.check(1050).status, "WARN")  # a SKILL body isn't always-on: its trim pays for nothing

    def test_the_record_is_a_ratchet_growth_with_no_cut_keeps_the_old_value(self):  # T-2358 review
        rec = os.path.join(self.t, "footprint.json")
        self.record(1000)
        self.record(1050)
        with open(rec) as f:
            self.assertEqual(json.load(f)["metrics"]["rules chars"], 1000)  # the next ship can't absorb it
        self.assertEqual(self.checkm(1050).status, "WARN")
        self.record(990)
        with open(rec) as f:
            self.assertEqual(json.load(f)["metrics"]["rules chars"], 990)

    def test_shrinking_passes_and_the_fixed_cap_still_fails(self):
        d.record_footprint(self.p, self.rules(1000), self.plugin)
        self.assertEqual(self.check(500).status, "PASS")
        self.assertEqual(self.check(d.RULES_CHARS_MAX + 1).status, "FAIL")
        self.assertEqual(d.RULES_CHARS_MAX, 6400)


class DoctorStateSize(ForemanTestCase):
    # T-0920: state grows quietly (ledger, research, outputs); past a budget doctor says so and names the fix
    def test_a_project_past_the_budget_warns_with_its_biggest_part_and_fm_tidy(self):
        self.fm("init")
        p = c.find_project(self.repo)
        os.makedirs(os.path.join(p.dir, "research"), exist_ok=True)
        with open(os.path.join(p.dir, "research", "big.md"), "w") as f:
            f.write("x" * 50_000)
        self.assertEqual(d.check_state_size([p], budget=1_000_000).status, "PASS")
        os.makedirs(os.path.join(p.dir, "backups"), exist_ok=True)  # round-7 review: tidy's own backups don't count
        with open(os.path.join(p.dir, "backups", "20260101T000000Z.tar.gz"), "w") as f:
            f.write("x" * 2_000_000)
        self.assertEqual(d.check_state_size([p], budget=1_000_000).status, "PASS")
        r = d.check_state_size([p], budget=20_000)
        self.assertEqual(r.status, "WARN")
        self.assertIn(p.slug, r.detail)
        self.assertIn("research", r.detail)
        self.assertIn("fm tidy", r.detail)

    def test_an_exam_heavy_project_is_told_tidy_doesnt_prune_exam_runs(self):  # T-2538
        self.fm("init")
        p = c.find_project(self.repo)
        os.makedirs(os.path.join(p.dir, "exam", "long", "l001"), exist_ok=True)
        with open(os.path.join(p.dir, "exam", "long", "l001", "work.tar"), "w") as f:
            f.write("x" * 60_000)
        r = d.check_state_size([p], budget=20_000)
        self.assertEqual(r.status, "WARN")
        self.assertIn("exam", r.detail)
        self.assertIn("fm tidy --apply prunes graded exam runs' old work copies", r.detail)
        self.assertNotIn("fm tidy --apply prunes and rolls it", r.detail)


class ScanCache(ForemanTestCase):
    # T-2298: usage burn and unloaded skills reuse their result while the files they read are unchanged
    def setUp(self):
        super().setUp()
        from sampo import cost
        self.fmcost = cost
        self.calls = {"burn": 0, "events": 0}
        self.cfg = self.safe_config_dir()
        os.makedirs(os.path.join(self.cfg, "projects", "-p"))
        self.transcript = os.path.join(self.cfg, "projects", "-p", "s.jsonl")
        with open(self.transcript, "w") as f:
            f.write("{}\n")
        self._saved = (cost.burn_findings, c.global_events)
        config = unittest.mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR=self.cfg)
        config.start()
        self.addCleanup(config.stop)

        def burn(*a, **k):
            self.calls["burn"] += 1
            return [("slow", "fix")]

        def events(since, kinds=None):
            self.calls["events"] += 1
            return []
        cost.burn_findings, c.global_events = burn, events
        self.addCleanup(self.restore)

    def restore(self):
        self.fmcost.burn_findings, c.global_events = self._saved

    def mid_hour(self, *paths):
        t = time.time() // 3600 * 3600 + 1800
        for p in paths:
            os.utime(p, (t, t))
        return t

    def grow(self, path, seconds=2 * 3600):  # default: the mtime crosses an hour boundary
        t = os.stat(path).st_mtime + seconds  # T-2429: from the mtime before the append, which resets it to now (in
        with open(path, "a") as f:  # an hour's last minute, now + 60 s was the next hour: a cache miss)
            f.write("{}\n")
        os.utime(path, (t, t))

    def test_an_append_within_the_hour_still_hits(self):
        events = os.path.join(c.state_dir(), "events.jsonl")
        os.makedirs(c.state_dir(), exist_ok=True)
        with open(events, "w") as f:
            f.write("{}\n")
        self.mid_hour(events, self.transcript)
        d.check_usage_burn()
        d.check_unloaded_skills()
        self.grow(events, 60)
        self.grow(self.transcript, 60)
        d.check_usage_burn()
        d.check_unloaded_skills()
        self.assertEqual(self.calls, {"burn": 1, "events": 1})

    def test_the_forecast_is_keyed_on_the_hours_it_shows(self):
        from sampo import budget as sbudget
        saved, n = sbudget.forecast, [0]

        def fc(now=None):
            n[0] += 1  # full_at moves with the clock; the hours before the reset shown don't
            return {"seven_day": {"resets_at": 1_000_000.0, "full_at": 1_000_000.0 - 7200 + n[0]}}
        sbudget.forecast = fc
        self.addCleanup(setattr, sbudget, "forecast", saved)
        d.check_usage_burn()
        d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 1)

    def test_an_edited_check_recomputes_the_same_day(self):  # T-2314
        d.check_usage_burn()
        saved = d._code_stamp
        d._code_stamp = lambda: saved() + "-edited"
        self.addCleanup(setattr, d, "_code_stamp", saved)
        d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 2)

    def test_an_entry_written_while_another_computes_is_kept(self):
        # T-3521: the model probe takes 20-70 s; a doctor in another lane writing meanwhile lost its entries to it
        def slow():
            d.check_unloaded_skills()  # another doctor's write, mid-compute
            return d.Result("probe", "PASS", "ok")
        d._cached("probe", [], slow)
        d.check_unloaded_skills()
        d._cached("probe", [], slow)
        self.assertEqual(self.calls["events"], 1, "unloaded skills' entry survived the probe's write")

    def test_the_code_stamp_follows_content_not_mtime(self):  # T-3521: a lane's checkout of main's doctor.py shares
        src = os.path.join(self.tmp, "doctor_copy.py")
        with open(src, "w") as f:
            f.write("x = 1\n")
        with unittest.mock.patch.object(d, "__file__", src):
            first = d._code_stamp()
            os.utime(src, (1, 1))
            self.assertEqual(d._code_stamp(), first, "the same code checked out again")
            with open(src, "a") as f:
                f.write("y = 2\n")
            self.assertNotEqual(d._code_stamp(), first, "an edited check")

    def test_another_checkout_of_the_same_code_reuses_the_cache(self):
        # T-3565: the key held doctor.py's mtime and the plugin's path, both different in a lane's checkout: a lane's
        # doctor and main's recomputed and rewrote doctor-cache.json for each other
        path = os.path.join(c.state_dir(), "doctor-cache.json")
        d.check_usage_burn()
        d.check_unloaded_skills()
        lane = os.path.join(self.tmp, "lane")  # the same files, a checkout's fresh mtimes
        shutil.copytree(os.path.join(d.PLUGIN, "skills"), os.path.join(lane, "skills"), copy_function=shutil.copyfile)
        code = os.path.join(lane, "doctor.py")
        shutil.copyfile(d.__file__, code)
        os.utime(code, ns=(1, 1))
        st = os.stat(path)
        with unittest.mock.patch.object(d, "__file__", code):
            d.check_usage_burn()
            d.check_unloaded_skills(plugin=lane)
        self.assertEqual(self.calls, {"burn": 1, "events": 1})
        self.assertEqual((os.stat(path).st_ino, os.stat(path).st_mtime_ns), (st.st_ino, st.st_mtime_ns))

    def test_an_odd_cache_file_recomputes(self):
        path = os.path.join(c.state_dir(), "doctor-cache.json")
        d.check_usage_burn()
        with open(path, "w") as f:
            f.write("[" * 100_000)  # T-1605 class: RecursionError, not ValueError
        d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 2)
        with open(path, "w") as f:
            f.write("[]")
        d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 3)
        with open(path) as f:
            good = json.load(f)["usage burn"]
        for result in (["usage burn", "BOGUS", "x"], ["usage burn", "PASS", 5], "text"):
            with open(path, "w") as f:
                json.dump({"usage burn": {"key": good["key"], "result": result}}, f)
            d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 6)

    def test_load_json_survives_a_deep_nested_file(self):  # T-1605 class
        path = os.path.join(self.tmp, "deep.json")
        with open(path, "w") as f:
            f.write("[" * 100_000)
        self.assertIsNone(d._load_json(path))

    def test_a_cached_detail_is_plain_and_short(self):
        d.check_usage_burn()
        path = os.path.join(c.state_dir(), "doctor-cache.json")
        with open(path) as f:
            cache = json.load(f)
        cache["usage burn"]["result"] = ["usage burn", "WARN", "a\x1b[31mb" + "x" * 5000]
        with open(path, "w") as f:
            json.dump(cache, f)
        r = d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 1)
        self.assertNotIn("\x1b", r.detail)
        self.assertLessEqual(len(r.detail), 2000)

    def test_usage_burn_reuses_its_result_until_a_transcript_changes(self):
        first = d.check_usage_burn()
        self.assertEqual(d.check_usage_burn(), first)
        self.assertEqual(self.calls["burn"], 1)
        self.grow(self.transcript)
        d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 2)

    def test_a_key_over_the_read_cap_still_hits_and_keeps_the_other_entries(self):
        # T-3521: usage burn's key named every transcript of 2 days (785 of them): the file passed the 64 KB read cap,
        # so it never parsed and every doctor run re-probed the model pins (20 s) and rescanned the transcripts
        for i in range(600):
            with open(os.path.join(self.cfg, "projects", "-p", f"{i:04d}-" + "x" * 120 + ".jsonl"), "w") as f:
                f.write("{}\n")
        d.check_unloaded_skills()
        d.check_usage_burn()
        self.assertLess(os.path.getsize(os.path.join(c.state_dir(), "doctor-cache.json")), 65536)
        d.check_usage_burn()
        d.check_unloaded_skills()
        self.assertEqual(self.calls, {"burn": 1, "events": 1})
        self.grow(self.transcript)
        d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 2, "a changed transcript still recomputes")

    def test_unloaded_skills_reuses_its_result_until_events_change(self):
        events = os.path.join(c.state_dir(), "events.jsonl")
        os.makedirs(c.state_dir(), exist_ok=True)
        with open(events, "w") as f:
            f.write("{}\n")
        first = d.check_unloaded_skills()
        self.assertEqual(d.check_unloaded_skills(), first)
        self.assertEqual(self.calls["events"], 1)
        self.grow(events)
        d.check_unloaded_skills()
        self.assertEqual(self.calls["events"], 2)

    def test_the_cache_is_json_and_a_corrupt_one_recomputes(self):
        d.check_usage_burn()
        path = os.path.join(c.state_dir(), "doctor-cache.json")
        with open(path, encoding="utf-8") as f:
            self.assertIn("usage burn", json.load(f))
        with open(path, "w") as f:
            f.write("{not json")
        d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 2)
        os.remove(path)
        d.check_usage_burn()
        self.assertEqual(self.calls["burn"], 3)


class DoctorDualInstall(ForemanTestCase):
    # T-0923: Foreman from a GitHub marketplace beside install.sh's copy in its home: sessions run either, and drift
    def setUp(self):
        super().setUp()
        self.t = tempfile.mkdtemp(dir=self.tmp)
        self.fmhome = os.path.join(self.t, "foreman")
        for root, v in ((os.path.join(self.fmhome, "plugin"), "1.2.28"), (os.path.join(self.t, "cache", "1.2.20"), "1.2.20")):
            os.makedirs(os.path.join(root, ".claude-plugin"))
            with open(os.path.join(root, ".claude-plugin", "plugin.json"), "w") as f:
                json.dump({"name": "foreman", "version": v}, f)
        self.installed = os.path.join(self.t, "installed.json")
        with open(self.installed, "w") as f:
            json.dump({"plugins": {"foreman@foreman": [{"version": "1.2.20", "installPath": os.path.join(self.t, "cache", "1.2.20")}]}}, f)
        self.known = os.path.join(self.t, "known.json")

    def known_as(self, source):
        with open(self.known, "w") as f:
            json.dump({"foreman": {"source": source}}, f)

    def test_a_github_install_beside_this_home_at_another_version_warns(self):
        self.known_as({"source": "github", "repo": "ChaseSunstrom/sampo"})
        r = d.check_dual_install(self.fmhome, self.known, self.installed)
        self.assertEqual(r.status, "WARN")
        self.assertIn("1.2.20", r.detail)
        self.assertIn("1.2.28", r.detail)

    def test_a_half_moved_install_warns_with_the_fix(self):  # T-2879 review: both ids enabled loads Sampo twice
        both = {"enabledPlugins": {"foreman@foreman": True, "sampo@sampo": True, "sampo-ui@sampo": True}}
        r = d.check_half_moved(both)
        self.assertEqual(r.status, "WARN")
        self.assertIn("twice", r.detail)
        self.assertIn("foreman@foreman", r.detail)
        self.assertNotIn("foreman-ui@foreman", r.detail)
        self.assertIn("sampo migrate plugins", r.detail)  # T-3707: the move drops the old id in the same write
        for one in ({"enabledPlugins": {"sampo@sampo": True}}, {"enabledPlugins": {"foreman@foreman": False, "sampo@sampo": True}},
                    {}):
            self.assertEqual(d.check_half_moved(one).status, "PASS", one)

    def test_a_machine_still_on_an_old_id_is_told_the_migrate_command(self):  # T-3707
        for old in ({"foreman@foreman": True, "foreman-ui@foreman": True}, {"sampo@foreman": True}):
            r = d.check_half_moved({"enabledPlugins": old})
            self.assertEqual(r.status, "WARN", old)
            self.assertIn("sampo migrate plugins", r.detail)
            self.assertIn("sampo@sampo", r.detail)
            self.assertIn(next(iter(old)), r.detail)
            self.assertNotIn("twice", r.detail)

    def test_an_install_recorded_under_either_id_counts(self):  # T-2879: sampo@foreman once moved, foreman@foreman before
        self.known_as({"source": "github", "repo": "ChaseSunstrom/sampo"})
        with open(self.installed) as f:
            data = json.load(f)
        data["plugins"] = {"sampo@foreman": data["plugins"].pop("foreman@foreman")}
        with open(self.installed, "w") as f:
            json.dump(data, f)
        r = d.check_dual_install(self.fmhome, self.known, self.installed)
        self.assertEqual(r.status, "WARN")
        self.assertIn("claude plugin update sampo@foreman", r.detail)

    def test_the_marketplace_being_this_home_is_one_install(self):
        self.known_as({"source": "directory", "path": self.fmhome})
        self.assertEqual(d.check_dual_install(self.fmhome, self.known, self.installed).status, "PASS")
        os.remove(self.installed)
        self.assertEqual(d.check_dual_install(self.fmhome, self.known, self.installed).status, "PASS")


class BoardDoctor(unittest.TestCase):  # T-0954
    def test_invisible_text_in_instruction_files_warns_with_file_and_line(self):
        with tempfile.TemporaryDirectory() as t:
            bad, clean = os.path.join(t, "CLAUDE.md"), os.path.join(t, "rules.md")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("# Rules\nbe nice​\nok ‮evil‬\nhidden \U000E0041 tag\n")
            with open(clean, "w", encoding="utf-8") as f:
                f.write("# Rules\nnothing hidden — even em dashes and émojis 🎉\n")
            r = d.check_invisible_text([bad, clean, os.path.join(t, "missing.md")])
            self.assertEqual(r.status, "WARN")
            for line in (2, 3, 4):
                self.assertIn(f"CLAUDE.md:{line}", r.detail)
            self.assertNotIn("rules.md", r.detail)
            self.assertEqual(d.check_invisible_text([clean]).status, "PASS")
            for hidden in ("joined⁠", "﻿mid-file", "soft­hyphen", "vs︁", "é‍‍é",
                           "a️", "sup\U000e0101"):
                with open(bad, "w", encoding="utf-8") as f:
                    f.write("ok\n" + hidden + "\n")
                self.assertEqual(d.check_invisible_text([bad]).status, "WARN", repr(hidden))
            with open(clean, "w", encoding="utf-8") as f:
                f.write("﻿# BOM first\nfamily 👨‍👩‍👧 and ❤\n")
            self.assertEqual(d.check_invisible_text([clean]).status, "PASS")
            from sampo import core  # T-1687: VS15/16 are invisible wherever they sit; fmcore.plain drops them, doctor flags them
            for hidden in ("❤️", "é︎", "☺︎ plain"):
                self.assertNotEqual(core.plain(hidden), hidden)
                with open(bad, "w", encoding="utf-8") as f:
                    f.write("ok\n" + hidden + "\n")
                self.assertEqual(d.check_invisible_text([bad]).status, "WARN", repr(hidden))

    def test_the_shipped_instruction_files_are_clean(self):
        files = [f for f in d.instruction_files() if f.startswith(PLUGIN)]
        self.assertTrue(any(f.endswith(os.path.join("output-styles", "sampo.md")) for f in files))
        self.assertTrue(any(os.sep + "references" + os.sep in f for f in files))
        self.assertEqual(d.check_invisible_text(files).status, "PASS")

    def test_readme_naming_an_fm_verb_the_parser_lacks_fails(self):
        with tempfile.TemporaryDirectory() as t:
            with open(os.path.join(t, "README.md"), "w") as f:
                f.write("Run `fm nosuchverb` to see.\n\n```bash\n$ fm fencedverb --x\nfm task new \"t\"\n```\n")
            r = d.check_self_docs(t)
            self.assertEqual(r.status, "FAIL")
            self.assertIn("`fm nosuchverb` isn't an fm command", r.detail)
            self.assertIn("`fm fencedverb` isn't an fm command", r.detail)  # usage examples sit in fences
            self.assertNotIn("`fm task", r.detail)


class Headless(unittest.TestCase):
    """T-1638: fm doctor says whether headless rendering is available, or why not; never a failure."""

    def probe(self, path, **env):
        from sampo import shot
        from unittest import mock
        with mock.patch.object(shot, "chrome", return_value=path), mock.patch.dict(os.environ, env):
            return d.check_headless()

    def fake(self, body):
        dr = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, dr, True)
        p = os.path.join(dr, "chromium")
        with open(p, "w") as f:
            f.write("#!/bin/sh\n" + body + "\n")
        os.chmod(p, 0o755)
        return p

    def test_available_names_path_and_version(self):
        p = self.fake('echo "Chromium 130.0.1 "')
        r = self.probe(p)
        self.assertEqual(r.status, "PASS")
        self.assertIn(p, r.detail)
        self.assertIn("Chromium 130.0.1", r.detail)
        self.assertTrue(r.detail.startswith("available ("))

    def test_none_found_is_a_note(self):
        r = self.probe(None, FOREMAN_CHROME="")
        self.assertEqual(r.status, "PASS")
        self.assertIn("no Chromium", r.detail)

    def test_unusable_foreman_chrome_is_named(self):
        r = self.probe(None, FOREMAN_CHROME="/nope/chrome")
        self.assertEqual(r.status, "PASS")
        self.assertIn("FOREMAN_CHROME", r.detail)

    def test_failed_start_gives_the_last_stderr_line(self):
        r = self.probe(self.fake('echo first >&2; echo "cannot load libnss3" >&2; exit 127'))
        self.assertEqual(r.status, "PASS")
        self.assertIn("cannot load libnss3", r.detail)
        self.assertNotIn("first", r.detail)


class RuleConflicts(ForemanTestCase):  # T-1267
    def test_a_line_that_contradicts_foreman_is_named_with_its_rule_and_a_fix(self):
        with open(os.path.join(self.repo, "CLAUDE.md"), "w") as f:
            f.write("# app\n\nUse tabs.\nNever run the tests.\nDon't commit secrets.\nDon't run tests in parallel.\n"
                    "<!-- foreman:begin -->\nnever run the tests.\n<!-- foreman:end -->\n```\nnever run the tests.\n```\n")
        mem = os.path.join(self.tmp, ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", self.repo), "memory")
        os.makedirs(mem)
        with open(os.path.join(mem, "feedback.md"), "w") as f:
            f.write("---\nname: tests\n---\nDon't write tests.\n")
        self.fm("init")
        rs = {r["name"]: r for r in json.loads(self.fm("doctor", "--json", check=False, env={"HOME": self.tmp}).stdout)
              ["results"]}
        r = rs["rule conflicts"]
        self.assertEqual(r["status"], "WARN", r)
        self.assertIn("CLAUDE.md:4", r["detail"])
        self.assertIn("fresh passing run", r["detail"])
        self.assertIn("feedback.md:4", r["detail"])
        self.assertIn("failing test", r["detail"])
        self.assertEqual(r["detail"].count("contradicts"), 2, "secrets, parallel runs, Foreman's block and fences pass")
        os.remove(os.path.join(self.repo, "CLAUDE.md"))
        shutil.rmtree(mem)
        rs = {r["name"]: r for r in json.loads(self.fm("doctor", "--json", check=False, env={"HOME": self.tmp}).stdout)
              ["results"]}
        self.assertEqual(rs["rule conflicts"]["status"], "PASS")


class NightTimers(ForemanTestCase):  # T-2357
    def test_night_timers_row_passes_with_nothing_staged_and_warns_while_a_yes_is_waiting(self):
        self.fm("init")
        env = {"HOME": self.tmp, "XDG_CONFIG_HOME": os.path.join(self.tmp, "cfg")}
        row = lambda: {r["name"]: r for r in json.loads(self.fm("doctor", "--json", check=False, env=env).stdout)  # noqa: E731
                       ["results"]}["night timers"]
        self.assertEqual(row()["status"], "PASS")
        staged = os.path.join(c.find_project(self.repo).dir, "night", "staged")
        os.makedirs(staged)
        with open(os.path.join(staged, "plan.json"), "w") as f:
            json.dump({"units": []}, f)
        self.assertEqual(row()["status"], "WARN")
        self.assertIn("waiting for your yes", row()["detail"])


class ModelBackends(ForemanTestCase):  # T-2489: the model layer's backends on one line that never fails the doctor
    def test_backends_line_names_each_backend_local_or_cloud_and_the_live_uses(self):
        from unittest import mock
        from sampo import models
        self.fm("init")
        p = c.find_project(self.repo, create=False)
        reg = [{"name": "ollama", "local": True, "profile": {"model": "qwen4:35b"}},
               {"name": "home", "local": False, "own": True, "profile": {"model": "home"}},
               {"name": "anthropic", "local": False, "profile": {}}]
        with mock.patch.object(models, "registry", return_value=reg):
            r = d.check_model_backends(p)
        self.assertEqual(r.status, "PASS")
        for word in ("local: ollama (qwen4:35b);", "own: home;", "cloud: anthropic;", "live: none"):  # T-2494: own server; T-12414
            self.assertIn(word, r.detail)
        recorded_exam(p, "s21-013")  # T-13961: a live row counts only when its cited run is a recorded one
        models._set_state(p, "live", "intake-tier", "exam s21-013")
        with mock.patch.object(models, "registry", return_value=reg):
            self.assertIn("live: intake-tier (s21-013)", d.check_model_backends(p).detail)
        with mock.patch.object(models, "registry", return_value=[]):
            r = d.check_model_backends(p)
        self.assertEqual((r.status, "no backend" in r.detail), ("PASS", True))
        with mock.patch.object(models, "registry", side_effect=OSError("boom")):
            self.assertEqual(d.check_model_backends(p).status, "PASS")
        c.write_meta(p, dict(c.read_meta(p), sensitive=True))
        with mock.patch.object(models, "registry", return_value=reg):
            self.assertIn("sensitive: local only", d.check_model_backends(p).detail)


class LocalEmbedders(ForemanTestCase):  # T-2880: the backends line names local embedders and the pinned ones missing
    def test_line_names_embedders_and_each_missing_pin_with_its_pull_command(self):
        from unittest import mock
        from sampo import models
        reg = [{"name": "ollama", "local": True, "profile": {}}]
        with mock.patch.object(models, "registry", return_value=reg), mock.patch.object(
                models, "embedding_profiles", return_value=[{"name": "bge-m3:567m"}]):
            r = d.check_model_backends(None)
        self.assertEqual(r.status, "PASS")
        self.assertIn("embedders: bge-m3:567m", r.detail)
        self.assertIn("missing pin: nomic-embed-text:v1.5 (ollama pull nomic-embed-text:v1.5)", r.detail)
        self.assertNotIn("ollama pull bge-m3", r.detail)
        with mock.patch.object(models, "registry", return_value=reg), mock.patch.object(
                models, "embedding_profiles", side_effect=OSError("boom")):
            self.assertEqual(d.check_model_backends(None).status, "PASS")


class ProfileSeedCheck(unittest.TestCase):  # T-3909: a machine with no seed.md is told to write one with sampo profile edit
    def test_warns_without_a_seed_and_passes_with_one(self):
        import tempfile
        from unittest import mock
        from sampo import profile
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(profile, "folder", return_value=folder):
            r = d.check_profile_seed()
            self.assertEqual(r.status, "WARN")
            self.assertIn("sampo profile edit", r.detail)
            with open(os.path.join(folder, "seed.md"), "w") as f:
                f.write("- x\n")
            for level, asks in ((None, True), ("standard", True), ("full", False)):  # T-6697: a machine that still asks is named
                with mock.patch.object(profile, "standing_autonomy", return_value=level):
                    r = d.check_profile_seed()
                self.assertEqual((r.status, "starts by asking (sampo autonomy full --standing" in r.detail), ("PASS", asks), level)


class ServedContextCheck(unittest.TestCase):  # T-3164: a local profile's declared context against what Ollama loads
    def test_warns_when_ollama_serves_less_than_models_json_declares(self):
        from unittest import mock
        from sampo import models
        from test_served_context import Ollama
        o = Ollama(show={"parameters": "num_ctx 4096"})
        self.addCleanup(o.close)
        prof = o.profile(name="gpu-mimo9", model="mimo-v2.6:9b", context=32768)
        remote = dict(prof, name="far", base_url="http://example.com/v1")
        with mock.patch.object(models, "configured", return_value=(None, {"gpu-mimo9": prof, "far": remote})):
            r = d.check_served_context()
            self.assertEqual(r.status, "WARN")
            for word in ("gpu-mimo9", "4096", "32768"):
                self.assertIn(word, r.detail)
            self.assertNotIn("far", r.detail)  # a remote profile is never asked
        o.show = {"parameters": "num_ctx 32768"}  # matching: quiet
        with mock.patch.object(models, "configured", return_value=(None, {"gpu-mimo9": prof})):
            self.assertEqual(d.check_served_context().status, "PASS")
        o.close()  # unreachable: quiet
        with mock.patch.object(models, "configured", return_value=(None, {"gpu-mimo9": prof})):
            self.assertEqual(d.check_served_context().status, "PASS")
        with mock.patch.object(models, "configured", side_effect=models.ModelError("bad")):
            self.assertEqual(d.check_served_context().status, "PASS")


class SelfFixWeek(ForemanTestCase):  # T-2365: the week's self-fix trials on one doctor line, held against not held
    def test_the_week_s_self_fix_trials_held_against_not_held_and_none_when_none(self):
        import datetime
        from sampo import trials
        self.fm("init")
        p = c.find_project(self.repo, create=False)
        r = d.check_self_fixes(p)
        self.assertEqual((r.status, r.detail), ("PASS", "none settled in the last 7 days"))
        now = datetime.datetime(2026, 11, 1, 12, tzinfo=datetime.timezone.utc)
        fix = lambda task, at, by, verdict=None: dict(kind="self-fix", task=task, at=at, by=by,  # noqa: E731
                                                      **({"verdict": verdict} if verdict else {}))
        rows = [fix("T-1", "2026-10-25T00:00:00Z", 3, "held"),  # its window closed 10-28: this week
                fix("T-2", "2026-10-27T00:00:00Z", 2, "didn't hold"),
                fix("T-5", "2026-10-26T00:00:00Z", 2, "unmeasured"),
                fix("T-3", "2026-10-01T00:00:00Z", 3, "held"),  # closed weeks ago
                fix("T-4", "2026-10-31T00:00:00Z", 7),  # still pending
                fix("T-6", "garbage", 2, "held"),  # a malformed record is skipped, never a crash
                {"what": "x", "moves": "corrections", "by": 3, "at": "2026-10-26T00:00:00Z", "verdict": "held"}]
        with open(trials._path(p), "w", encoding="utf-8") as f:
            json.dump(rows, f)
        r = d.check_self_fixes(p, now=now)
        self.assertEqual((r.status, r.detail), ("WARN", "last 7 days: 1 held, 1 didn't hold, 1 unmeasured"))
        with open(trials._path(p), "w", encoding="utf-8") as f:
            json.dump(rows[:1], f)
        r = d.check_self_fixes(p, now=now)
        self.assertEqual((r.status, r.detail), ("PASS", "last 7 days: 1 held, 0 didn't hold"))
        self.assertEqual(d.check_self_fixes(None).status, "PASS")


class ProofWorlds(ForemanTestCase):  # T-2398: a proof run records the world it leaned on; doctor names moved ones
    def test_a_done_task_proved_before_a_lockfile_changed_is_named(self):
        self.fm("init")
        p = c.find_project(self.repo, create=False)
        with open(os.path.join(self.repo, "uv.lock"), "w") as f:
            f.write("a==1\n")
        tid = json.loads(self.fm("task", "new", "W", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step",
                                 "s", "--json").stdout)["id"]
        self.fm("focus", tid)
        self.fm("task", "evidence", tid, "--step", "1", "--run", "true")
        line = next(x for x in c.find_brief(p, tid).evidence() if "`true`" in x)
        self.assertRegex(line, r"\[world [0-9a-f]{10}\]")
        self.fm("task", "finish", tid, "--audit", "self check", check=False)
        if c.find_brief(p, tid).status != "done":
            b = c.find_brief(p, tid)
            b.meta["status"] = "done"
            c.save_brief(p, b)
        self.assertEqual(d.check_worlds(p).status, "PASS")
        with open(os.path.join(self.repo, "uv.lock"), "w") as f:
            f.write("a==2\n")
        r = d.check_worlds(p)
        self.assertEqual(r.status, "WARN")
        self.assertIn(f"{tid} (uv.lock changed)", r.detail)
        self.assertEqual(d.check_worlds(None).status, "PASS")


class ReleaseAge(unittest.TestCase):  # T-2597: twelve days and 746 bullets went unreleased with no word from doctor
    def write(self, text):
        import tempfile
        d = tempfile.mkdtemp()
        self.addCleanup(__import__("shutil").rmtree, d)
        with open(os.path.join(d, "CHANGELOG.md"), "w") as f:
            f.write(text)
        return d

    def test_an_old_or_long_unreleased_section_warns_and_a_fresh_one_passes(self):
        import datetime
        old = (datetime.date.today() - datetime.timedelta(days=20)).isoformat()
        fresh = datetime.date.today().isoformat()
        r = d.check_release_age(self.write(f"# Changelog\n\n## Unreleased\n\n- a\n- b\n\n## 1.2.3 — {old}\n- c\n"))
        self.assertEqual(r.status, "WARN")
        self.assertIn("20 days", r.detail)
        self.assertIn("fm release", r.detail)
        many = "".join(f"- item {i}\n" for i in range(160))
        self.assertEqual(d.check_release_age(self.write(f"## Unreleased\n\n{many}\n## 1.2.3 — {fresh}\n")).status, "WARN")
        self.assertEqual(d.check_release_age(self.write(f"## Unreleased\n\n- a\n\n## 1.2.3 — {fresh}\n")).status, "PASS")
        self.assertEqual(d.check_release_age(self.write("no changelog here")).status, "PASS")
        import tempfile
        self.assertEqual(d.check_release_age(tempfile.gettempdir() + "/no-such-dir-T2597").status, "PASS")


class AliasRemoval(unittest.TestCase):  # T-3095: the fm*.py shims name the release they may go; doctor warns once it's reached
    def test_warns_naming_the_aliases_from_the_removal_version_and_not_before(self):
        self.assertEqual(c.ALIAS_UNTIL, "1.4.0")
        r = d.check_aliases(version="1.3.99")
        self.assertEqual(r.status, "PASS")
        for v in ("1.4.0", "2.0.1"):
            r = d.check_aliases(version=v)
            self.assertEqual(r.status, "WARN")
            self.assertIn("1.4.0", r.detail)
            self.assertIn("fmagents", r.detail)
        self.assertEqual(d.check_aliases(version="?").status, "PASS")
        self.assertNotIn("before", d.check_aliases(version="?").detail)
        self.assertEqual(d.check_aliases(version="1.4").status, "WARN")  # 1.4 is 1.4.0

    def test_only_real_unused_shims_in_a_checkout(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root)
        lib = os.path.join(root, "plugin", "lib")
        os.makedirs(lib)
        shim = '"""Old import path, kept for two releases (T-2742): the module is sampo.%s."""\n'
        for n in ("fmone", "fmtwo"):
            open(os.path.join(lib, n + ".py"), "w").write(shim % n[2:])
        open(os.path.join(lib, "fmguard.py"), "w").write('"""the real guard"""\n')
        open(os.path.join(lib, "user.py"), "w").write("import fmtwo\n")
        self.assertEqual(d.check_aliases(version="1.4.0", lib=lib, checkout=root).status, "PASS")  # no .git: an install
        os.mkdir(os.path.join(root, ".git"))
        r = d.check_aliases(version="1.4.0", lib=lib, checkout=root)
        self.assertEqual(r.status, "WARN")
        self.assertIn("fmone", r.detail)
        self.assertNotIn("fmguard", r.detail)
        self.assertNotIn("fmtwo", r.detail)  # still imported
        self.assertNotIn("fmguard", d.check_aliases(version="1.4.0").detail)  # the real tree


class McpTransport(unittest.TestCase):  # T-3346
    def test_only_sse_servers_warn_once_each_with_the_changelog_url(self):
        with tempfile.TemporaryDirectory() as t:
            os.makedirs(os.path.join(t, ".claude"))
            with open(os.path.join(t, ".claude.json"), "w") as f:
                json.dump({"mcpServers": {"oldsse": {"type": "sse", "url": "http://x/sse"},
                                          "newhttp": {"type": "http", "url": "http://x/mcp"},
                                          "bareurl": {"url": "http://x"}}}, f)
            proj = os.path.join(t, "proj")
            os.makedirs(proj)
            with open(os.path.join(proj, ".mcp.json"), "w") as f:
                json.dump({"mcpServers": {"projsse": {"type": "sse", "url": "http://y/sse"}}}, f)
            r = d.check_mcp_transport(os.path.join(t, ".claude"), proj)
            self.assertEqual(r.status, "WARN")
            self.assertEqual(r.detail.count("https://modelcontextprotocol.io/specification/2026-07-28/changelog"), 1)
            self.assertIn("oldsse", r.detail)
            self.assertIn("projsse", r.detail)
            self.assertNotIn("newhttp", r.detail)
            self.assertNotIn("bareurl", r.detail)
            ok = d.check_mcp_transport(os.path.join(t, ".claude"), os.path.join(t, "nowhere"))
            self.assertEqual(ok.status, "WARN")
            self.assertIn("oldsse", ok.detail)
            self.assertNotIn("projsse", ok.detail)

    def run_with(self, conf, mcp=None, raw=False):
        t = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, t)
        os.makedirs(os.path.join(t, ".claude"))
        proj = os.path.join(t, "proj")
        os.makedirs(proj)
        dump = (lambda o, f: f.write(o)) if raw else json.dump
        for path, obj in ((os.path.join(t, ".claude.json"), conf), (os.path.join(proj, ".mcp.json"), mcp)):
            if obj is not None:
                with open(path, "w") as f:
                    dump(obj, f)
        return d.check_mcp_transport(os.path.join(t, ".claude"), proj)

    def test_each_configured_server_is_started_and_a_dead_one_is_named(self):  # T-13960 (T-8124)
        t = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, t)
        proj, marks = os.path.join(t, "proj"), os.path.join(t, "marks")
        for folder in (os.path.join(t, ".claude"), proj, marks):
            os.makedirs(folder)
        fake = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "fake_mcp_server.py")

        def starts(name, command):  # a server that leaves a mark when it is started
            return {"command": "/bin/sh", "args": ["-c", f"touch \"$MARKS/{name}\"; exec {command}"], "env": {"MARKS": "${T8124_MARKS}"}}
        good = f"'{sys.executable}' '{fake}'"
        conf = {"mcpServers": {"good": starts("good", good), "dead": starts("dead", "false"), "far": {"type": "http", "url": "https://x"},
                               "gone": {"command": "/nonexistent/nope-mcp"}, "off": starts("off", "false")},
                "projects": {proj: {"enabledMcpjsonServers": ["agreed"], "disabledMcpServers": ["off"]},
                             "/other": {"mcpServers": {"elsewhere": starts("elsewhere", "false")}}}}
        with open(os.path.join(t, ".claude.json"), "w") as f:
            json.dump(conf, f)
        with open(os.path.join(proj, ".mcp.json"), "w") as f:
            json.dump({"mcpServers": {"agreed": starts("agreed", good), "unasked": starts("unasked", good)}}, f)
        with mock.patch.dict(os.environ, {"T8124_MARKS": marks}):
            r = d.check_mcp_servers(os.path.join(t, ".claude"), proj)
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertRegex(r.detail, r"dead: .*gone: .*can't start")
        for name in ("good", "agreed", "far", "off"):
            self.assertNotIn(name + ":", r.detail)
        self.assertEqual(sorted(os.listdir(marks)), ["agreed", "dead", "good"],
                         "a server the repo's .mcp.json alone names, or another project's, is never started")
        with open(os.path.join(t, ".claude.json"), "w") as f:
            json.dump({"mcpServers": {"good": starts("good", good)}}, f)
        with mock.patch.dict(os.environ, {"T8124_MARKS": marks}):
            self.assertEqual(d.check_mcp_servers(os.path.join(t, ".claude"), proj).status, "PASS")
        self.assertEqual(d.check_mcp_servers(os.path.join(t, "none", ".claude"), None).status, "PASS")

    def test_per_project_servers_are_read(self):
        r = self.run_with({"projects": {"/p": {"mcpServers": {"deep": {"type": "sse"}}}}})
        self.assertEqual(r.status, "WARN")
        self.assertIn("deep", r.detail)

    def test_odd_shapes_pass_without_raising(self):
        for conf in ({"mcpServers": []}, {"projects": []}, {"mcpServers": {"a": "str", "b": None}}):
            self.assertEqual(self.run_with(conf).status, "PASS", conf)

    def test_unreadable_files_warn_not_pass(self):
        for raw in ('{"mcpServers": {"a": ', '{"mcpServers": {"a": 1,}}', '[]'):
            r = self.run_with(raw, raw=True)
            self.assertEqual(r.status, "WARN", raw)
            self.assertIn("could not read", r.detail)
            self.assertIn(".claude.json", r.detail)
        r = self.run_with({}, mcp='{"x":')
        self.assertEqual(r.status, "WARN")  # a JSON string at the top, not a dict
        self.assertIn(".mcp.json", r.detail)
        self.assertIn("could not read", r.detail)

    def test_url_secrets_never_appear_and_the_list_is_capped(self):
        servers = {f"s{i}": {"type": "sse", "url": "https://u:tok@h/sse?token=SECRET"} for i in range(9)}
        r = self.run_with({"mcpServers": servers})
        self.assertNotIn("SECRET", r.detail)
        self.assertNotIn("tok", r.detail.replace("token", ""))
        self.assertIn("and 4 more", r.detail)
        self.assertNotIn("s8", r.detail)
        long = self.run_with({"mcpServers": {"x" * 200 + "\x1b[31m": {"type": "sse"}}})
        self.assertNotIn("\x1b", long.detail)
        self.assertNotIn("x" * 61, long.detail)


class PermissionMode(_TmpDir):  # T-3814: Checks' helpers, not its 36 tests again
    """T-3704: doctor names the mode Claude Code runs in; information only."""

    def test_the_mode_in_settings_is_named_and_rm_asks_are_explained(self):
        user = self.write("u/settings.json", '{"permissions": {"defaultMode": "acceptEdits"}}')
        r = d.check_permission_mode([user])
        self.assertEqual(r.status, "PASS")
        self.assertIn("acceptEdits", r.detail)
        self.assertIn("rm", r.detail)
        self.assertIn("bypassPermissions", r.detail)

    def test_the_project_file_wins_and_bypass_says_rm_is_waived(self):
        user = self.write("u/settings.json", '{"permissions": {"defaultMode": "acceptEdits"}}')
        proj = self.write("p/settings.json", '{"permissions": {"defaultMode": "bypassPermissions"}}')
        r = d.check_permission_mode([user, proj])
        self.assertIn("bypassPermissions", r.detail)
        self.assertIn("waives", r.detail)

    def test_no_mode_set_reads_as_default_and_a_bad_file_is_quiet(self):
        bad = self.write("b/settings.json", "{not json")
        r = d.check_permission_mode([bad, os.path.join(self.t, "none.json")])
        self.assertEqual(r.status, "PASS")
        self.assertIn("default", r.detail)


class CrashHeal(unittest.TestCase):
    """T-3727: a reboot right after a checkout leaves files empty on disk while git's commits are intact; Sampo
    restores each from HEAD, unasked, and only those with nothing to lose."""
    def setUp(self):
        from sampo import py
        self.py = py
        self._tmp = tempfile.TemporaryDirectory()
        self.root = git_repo(os.path.realpath(self._tmp.name))
        for name, text in (("a.py", "A = 1\n"), ("sub/b.py", "B = 2\n"), ("keep.txt", "keep\n"), ("empty.txt", "")):
            self.write(name, text)
        self.write("run.sh", "#!/bin/sh\n")
        os.chmod(os.path.join(self.root, "run.sh"), 0o755)
        self.git("add", "-A")
        self.git("commit", "-qm", "files")

    def tearDown(self):
        self._tmp.cleanup()

    def git(self, *a):
        return subprocess.run(["git", "-C", self.root, *a], capture_output=True, text=True, check=True).stdout

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def read(self, rel):
        with open(os.path.join(self.root, rel)) as f:
            return f.read()

    def test_empty_tracked_files_come_back_from_head_and_only_those(self):
        for rel in ("a.py", "sub/b.py", "run.sh"):
            open(os.path.join(self.root, rel), "w").close()
        self.write("keep.txt", "my edit\n")  # an edit is not damage
        healed, failed = self.py.heal(self.root)
        self.assertEqual((sorted(healed), failed), (["a.py", "run.sh", "sub/b.py"], []))
        self.assertEqual((self.read("a.py"), self.read("sub/b.py")), ("A = 1\n", "B = 2\n"))
        self.assertTrue(os.access(os.path.join(self.root, "run.sh"), os.X_OK), "the mode comes back too")
        self.assertEqual(self.read("keep.txt"), "my edit\n")
        self.assertEqual(self.py.heal(self.root), ([], []), "a second run finds nothing")
        self.assertEqual(self.git("status", "--porcelain").strip(), "M keep.txt")

    def test_a_file_emptied_on_purpose_is_left_alone(self):
        open(os.path.join(self.root, "keep.txt"), "w").close()
        self.git("add", "keep.txt")  # staged empty: the user's act
        open(os.path.join(self.root, "empty.txt"), "w").close()  # empty in HEAD too
        self.assertEqual(self.py.heal(self.root), ([], []))
        self.assertEqual(self.read("keep.txt"), "")

    def test_a_missing_file_a_non_repo_and_another_repos_root_are_left_alone(self):
        os.remove(os.path.join(self.root, "a.py"))
        self.assertEqual(self.py.heal(self.root), ([], []))
        self.assertEqual(self.py.heal(os.path.join(self.t(), "nowhere")), ([], []))
        self.assertEqual(self.py.heal(os.path.join(self.root, "sub")), ([], []), "only a repo's top")

    def test_heal_waits_while_git_holds_its_index_lock(self):  # T-3830: an empty-in-transit file during a checkout
        open(os.path.join(self.root, "a.py"), "w").close()
        lock = os.path.join(self.root, ".git", "index.lock")
        open(lock, "w").close()
        self.assertEqual(self.py.heal(self.root), ([], []), "a git write in progress is not crash damage")
        self.assertEqual(self.read("a.py"), "")
        os.remove(lock)
        self.assertEqual(self.py.heal(self.root), (["a.py"], []), "the lock gone, the file comes back from HEAD")

    def t(self):
        return os.path.realpath(self._tmp.name)

    def test_clean_worktree_never_reads_head_or_staged_empty_blobs(self):
        self.write("a.py", "")
        self.git("add", "a.py")
        with unittest.mock.patch.object(self.py, "_git", wraps=self.py._git) as calls:
            self.assertEqual(self.py.heal(self.root), ([], []))
        self.assertFalse(any(x in call.args for call in calls.call_args_list for x in ("ls-tree", "cat-file")))

    def test_clean_checkout_avoids_python_stat_walk(self):
        before = self.git("ls-files", "-s")
        # any filter in the config rightly needs the walk, and a machine with git-lfs installed has one
        with unittest.mock.patch.object(self.py, "config_list", return_value=b"core.bare\0"), \
                unittest.mock.patch.object(self.py, "_git", wraps=self.py._git) as calls:
            self.assertEqual(self.py.heal(self.root), ([], []))
        self.assertFalse(any("-s" in call.args or "ls-tree" in call.args for call in calls.call_args_list))
        self.assertEqual(self.git("ls-files", "-s"), before)

    def test_an_index_path_that_leaves_the_repo_is_never_read_or_replaced(self):  # T-14165: git's index never holds one, a damaged one may
        outside = os.path.join(self.t(), "outside", "o.py")  # beside the repo, in the same scratch folder
        os.makedirs(os.path.dirname(outside))
        open(outside, "w").close()
        inside = os.path.join(self.root, outside.lstrip("/"))  # a hard link in the repo to that empty file: the same inode
        os.makedirs(os.path.dirname(inside), exist_ok=True)
        os.link(outside, inside)
        self.write("keep.txt", "my edit\n")  # a dirty worktree, so heal reads the index at all
        blob = self.git("rev-parse", "HEAD:a.py").strip().encode()
        path = os.fsencode(outside)
        real = self.py._git

        def fake(root, *args):
            if args == ("ls-files", "-s", "-z"):
                return b"100644 " + blob + b" 0\t" + path + b"\0"
            if "ls-tree" in args:  # HEAD agrees with the entry, so only the containment check can stop the write
                return b"100644 blob " + blob + b"\t" + path + b"\0"
            if args[:1] == ("cat-file",):
                return b"A = 1\n"
            return real(root, *args)

        with unittest.mock.patch.object(self.py, "_git", side_effect=fake):
            self.assertEqual(self.py.heal(self.root), ([], []))
        with open(outside) as f:
            self.assertEqual(f.read(), "", "the file outside the repo is not replaced")

    def test_heal_uses_one_root_query_and_never_trusts_incomplete_index_flags(self):
        with unittest.mock.patch.object(self.py, "_git", wraps=self.py._git) as calls:
            self.assertEqual(self.py.heal(self.root), ([], []))
        self.assertEqual(sum("rev-parse" in call.args for call in calls.call_args_list), 1)
        for flags in (b"H a.py", b"H a.py\0h b.py\0", b"H a.py\0S c.py\0", b"H a.py\0\0", b"H a.py\0X"):
            with self.subTest(flags=flags), unittest.mock.patch.object(self.py, "_git", side_effect=[b"", flags, b""]):
                self.assertFalse(self.py._worktree_clean(self.root))

    def test_a_linked_worktree_heal_honors_its_private_index(self):
        lane = os.path.join(self.t(), "test-linked")
        self.git("worktree", "add", "-q", "--detach", lane)
        try:
            path = os.path.join(lane, "a.py")
            with open(path, "wb"):
                pass
            self.assertEqual(self.py.heal(lane), (["a.py"], []))
            with open(path, encoding="utf-8") as src:
                self.assertEqual(src.read(), "A = 1\n")
        finally:
            self.git("worktree", "remove", "--force", lane)

    def test_filters_or_unreadable_flags_use_the_stat_walk(self):
        git = self.py._git

        def unreadable(root, *args):
            if "-v" in args:
                return None
            return git(root, *args)

        for filtered in (False, True):
            if filtered:
                self.git("config", "filter.local.clean", "false")
            with self.subTest(filtered=filtered), unittest.mock.patch.object(
                    self.py, "_git", side_effect=git if filtered else unreadable) as calls:
                self.assertEqual(self.py.heal(self.root), ([], []))
                self.assertTrue(any("ls-files" in c.args and "-s" in c.args for c in calls.call_args_list))
                if filtered:
                    self.assertFalse(any("diff-files" in c.args for c in calls.call_args_list))

    def test_missing_sparse_directory_is_checked_once_and_a_present_skipped_peer_is_healed(self):
        names = [f"absent/sub/{i}.py" for i in range(60)]
        peer = "absent-peer/recover.py"
        for name in names + [peer]:
            self.write(name, "tracked")
        self.git("add", "-A")
        self.git("commit", "-qm", "sparse fixture")
        self.git("update-index", "--skip-worktree", *names, peer)
        shutil.rmtree(os.path.join(self.root, "absent"))
        self.write(peer, "")
        prefix = os.fsencode(os.path.join(self.root, "absent", ""))
        with unittest.mock.patch.object(os, "lstat", wraps=os.lstat) as probe:
            self.assertEqual(self.py.heal(self.root), ([peer], []))
        attempts = [x for x in probe.call_args_list if os.fsencode(x.args[0]).startswith(prefix)]
        self.assertLessEqual(len(attempts), 1)
        self.assertEqual(self.read(peer), "tracked")
        self.assertFalse(os.path.exists(os.path.join(self.root, "absent")))
        # Never remember an absent directory across calls, even when its first entry is still missing.
        self.write(names[-1], "")
        self.assertEqual(self.py.heal(self.root), ([names[-1]], []))
        self.assertEqual(self.read(names[-1]), "tracked")

    def test_sparse_holes_below_a_present_parent_skip_only_the_missing_subtree(self):
        holes = [f"metadata/archive/2026/{i}/task.md" for i in range(48)]
        neighbor = "metadata/archive-current/one.md"
        for name in holes + [neighbor]:
            self.write(name, "retained")
        self.git("add", "-A")
        self.git("commit", "-qm", "nested sparse fixture")
        self.git("update-index", "--skip-worktree", *holes, neighbor)
        shutil.rmtree(os.path.join(self.root, "metadata/archive"))
        self.write(neighbor, "")
        prefix = os.fsencode(os.path.join(self.root, "metadata/archive/"))
        with unittest.mock.patch.object(os, "lstat", wraps=os.lstat) as probe:
            self.assertEqual(self.py.heal(self.root), ([neighbor], []))
        calls = [c for c in probe.call_args_list if os.fsencode(c.args[0]).startswith(prefix)]
        self.assertLessEqual(len(calls), 1)
        self.assertEqual(self.read(neighbor), "retained")
        self.write(holes[-1], "")
        self.assertEqual(self.py.heal(self.root), ([holes[-1]], []))

    def test_cached_clean_and_staged_changes_do_not_hide_damage_or_authorize_a_write(self):
        self.git("update-index", "--assume-unchanged", "a.py")
        self.git("update-index", "--skip-worktree", "sub/b.py")
        self.write("keep.txt", "staged content")
        self.git("add", "keep.txt")
        for rel in ("a.py", "sub/b.py", "keep.txt"):
            self.write(rel, "")
        self.assertEqual(self.py.heal(self.root, dry=True), (["a.py", "sub/b.py"], []))
        self.assertEqual(self.read("a.py"), "")
        self.assertEqual(self.py.heal(self.root), (["a.py", "sub/b.py"], []))
        self.assertEqual(self.read("keep.txt"), "")
        self.assertEqual(self.git("show", ":keep.txt"), "staged content")

    def test_an_edit_or_checkout_during_the_blob_read_wins(self):
        git = self.py._git

        def during(root, *args):
            result = git(root, *args)
            if "cat-file" in args and "blob" in args:
                change()
            return result

        def lock():
            self.write(".git/index.lock", "writer")

        def stage():
            self.git("add", "a.py")

        def edit():
            self.write("a.py", "saved edit")

        for change in (edit, stage, lock):
            with self.subTest(change=change.__name__):
                self.git("restore", "--staged", "--", "a.py")
                self.write("a.py", "")
                with unittest.mock.patch.object(self.py, "_git", side_effect=during):
                    self.assertEqual(self.py.heal(self.root), ([], []))
                self.assertEqual(self.read("a.py"), "saved edit" if change == edit else "")

    def test_a_linked_parent_and_a_preexisting_temporary_file_stay_untouched(self):
        self.write("a.py", "")
        self.write("a.py.heal.tmp", "unrelated")
        moved = os.path.join(self.t(), "other")
        os.rename(os.path.join(self.root, "sub"), moved)
        os.symlink(moved, os.path.join(self.root, "sub"))
        self.write("sub/b.py", "")
        self.assertEqual(self.py.heal(self.root), (["a.py"], []))
        self.assertEqual(self.read("a.py.heal.tmp"), "unrelated")
        self.assertEqual(self.read("sub/b.py"), "")

    def test_a_blob_git_cannot_read_is_named_not_invented(self):
        open(os.path.join(self.root, "a.py"), "w").close()
        blob = self.git("rev-parse", "HEAD:a.py").strip()
        os.remove(os.path.join(self.root, ".git", "objects", blob[:2], blob[2:]))
        open(os.path.join(self.root, ".git", "objects", blob[:2], blob[2:]), "w").close()  # a crash's empty object
        healed, failed = self.py.heal(self.root)
        self.assertEqual((healed, failed), ([], ["a.py"]))
        self.assertEqual(self.read("a.py"), "")

    def test_doctor_reports_then_repair_restores(self):
        open(os.path.join(self.root, "a.py"), "w").close()
        r = d.check_integrity([self.root], [], current=None)
        self.assertEqual(r.status, "FAIL")
        self.assertIn("a.py", r.detail)
        self.assertIn("doctor --repair", r.detail)
        moved = d.repair([self.root])
        self.assertIn((os.path.join(self.root, "a.py"), "restored from HEAD"), moved)
        self.assertEqual(self.read("a.py"), "A = 1\n")
        self.assertEqual(d.check_integrity([self.root], [], current=None).status, "PASS")

    def test_fsync_is_set_and_doctor_checks_it(self):
        patch = unittest.mock.patch.object(c, "foreman_home", return_value=self.root)  # Sampo's own repo, not a fixture
        patch.start()
        self.addCleanup(patch.stop)
        self.assertFalse(self.py.fsync_ok(self.root))
        r = d.check_integrity([self.root], [], current=None)
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("core.fsync", r.detail)
        self.assertTrue(self.py.ensure_fsync(self.root))
        self.assertFalse(self.py.ensure_fsync(self.root), "already set: no rewrite")
        self.assertTrue(self.py.fsync_ok(self.root))
        self.assertEqual(d.check_integrity([self.root], [], current=None).status, "PASS")
        self.git("config", "core.fsync", "none")
        self.assertFalse(self.py.fsync_ok(self.root))
        d.repair([self.root])
        self.assertTrue(self.py.fsync_ok(self.root), "doctor --repair sets it")


class FastPathMissing(_TmpDir):
    """T-4791: sampo-fast was never built or installed here and nothing said why. The binary is a build output (plugin/native
    keeps no copy in git), so a fresh clone or a lane's worktree has none; the doctor line names that cause, what each call
    costs, and the one verb that fixes it, and the check itself never builds."""

    def setUp(self):
        super().setUp()
        self.plug = os.path.join(self.t, "plug")
        os.makedirs(os.path.join(self.plug, "native"))

    def test_a_missing_binary_names_its_cause_its_cost_and_the_fix(self):
        r = d.check_fast_path(self.plug, cargo="/somewhere/cargo")
        self.assertEqual(r.status, "WARN", r.detail)
        for word in ("sampo-fast is not built in this checkout", "never committed", "Python hook", "32 ms",
                     "sampo doctor --repair"):
            self.assertIn(word, r.detail)

    def test_a_missing_binary_without_cargo_says_how_to_get_one(self):
        r = d.check_fast_path(self.plug, cargo="")
        self.assertEqual(r.status, "PASS", r.detail)
        self.assertIn("sampo-fast is not built in this checkout", r.detail)
        self.assertIn("rustup", r.detail)

    def test_the_line_is_one_line_and_the_check_builds_nothing(self):
        with unittest.mock.patch("sampo.fastbuild.build_fast", side_effect=AssertionError("built")):
            r = d.check_fast_path(self.plug, cargo="/somewhere/cargo")
        self.assertNotIn("\n", r.detail)
        self.assertFalse(os.path.lexists(os.path.join(self.plug, "native", "sampo-fast")))


class FastPathCheck(_TmpDir):  # T-3608: the native sampo-fast binary on one doctor line; only --repair/--fix build it
    def setUp(self):
        super().setUp()
        self.plug = os.path.join(self.t, "plug")
        os.makedirs(os.path.join(self.plug, "native"))

    def test_isolated_installer_loads_its_own_helpers(self):
        # install.sh runs this exact file with -I, without the package or the script directory on sys.path.
        src = os.path.join(PLUGIN, "lib", "sampo")
        dest = os.path.join(self.plug, "lib", "sampo")
        os.makedirs(os.path.join(dest, "base"))
        for name in ("__init__.py", "fastbuild.py", "killsafe.py", "base/__init__.py", "base/infra.py"):  # T-16034: and TEMP_VARS' file
            shutil.copyfile(os.path.join(src, name), os.path.join(dest, name))
        r = subprocess.run([sys.executable, "-I", os.path.join(dest, "fastbuild.py"), "--status"],
                           cwd=self.t, capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 1, r)
        self.assertTrue(r.stdout.startswith("native fast path: missing:"), r)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(os.listdir(os.path.join(self.plug, "native")), [])

    def test_missing_without_cargo_is_a_pass_and_with_cargo_a_warn(self):
        r = d.check_fast_path(self.plug, cargo="")
        self.assertEqual((r.name, r.status), ("native fast path", "PASS"), r.detail)
        self.assertIn("Python hook stays", r.detail)
        r = d.check_fast_path(self.plug, cargo="/somewhere/cargo")
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("doctor --repair", r.detail)

    def test_a_binary_without_its_sum_is_stale(self):
        self.write("plug/native/sampo-fast", "not a binary\n")
        r = d.check_fast_path(self.plug, cargo="")
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("stale", r.detail)

    def test_the_check_never_builds(self):
        with unittest.mock.patch("sampo.fastbuild.build_fast", side_effect=AssertionError("built")) as b, \
                unittest.mock.patch("sampo.fastbuild.repair", side_effect=AssertionError("repaired")):
            d.check_fast_path(self.plug, cargo="/somewhere/cargo")
            self.write("plug/native/sampo-fast", "x")
            d.check_fast_path(self.plug, cargo="/somewhere/cargo")
        b.assert_not_called()

    def test_a_check_that_cannot_read_warns_and_does_not_crash(self):
        with unittest.mock.patch("sampo.fastbuild.status", side_effect=RuntimeError("boom")):
            r = d.check_fast_path(self.plug, cargo="")
        self.assertEqual(r.status, "WARN")
        self.assertIn("Python hook stays", r.detail)

    def test_nothing_the_fast_path_check_reads_can_break_doctor(self):
        """T-3608 review: the import and the cargo search sat outside the try; a raise there crashed `sampo doctor`."""
        for target in ("sampo.fastbuild.find_cargo", "sampo.fastbuild.marker_in_effect"):
            with self.subTest(target), unittest.mock.patch(target, side_effect=RuntimeError("boom")), \
                    unittest.mock.patch("sampo.fastbuild.status", return_value=("ok", "built")):
                r = d.check_fast_path(self.plug)
            self.assertEqual((r.name, r.status), ("native fast path", "WARN"), r.detail)
            self.assertIn("Python hook stays", r.detail)

    def test_an_installed_binary_behind_a_state_marker_is_a_warn_that_names_it(self):
        """T-3608 review: the binary defers every call while a state-fallback marker exists; an ok line hid that."""
        marker = "/x/foreman/.foreman-state.json"
        with unittest.mock.patch("sampo.fastbuild.status", return_value=("ok", "built from the current sources")), \
                unittest.mock.patch("sampo.fastbuild.marker_in_effect", return_value=marker):
            r = d.check_fast_path(self.plug, cargo="")
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("installed but deferring every call", r.detail)
        self.assertIn(marker, r.detail)
        with unittest.mock.patch("sampo.fastbuild.status", return_value=("ok", "built from the current sources")), \
                unittest.mock.patch("sampo.fastbuild.marker_in_effect", return_value=""):
            self.assertEqual(d.check_fast_path(self.plug, cargo="").status, "PASS")

    def reads(self, n, fast=0, ts="2026-12-23T08:00:00Z"):
        rows = [dict({"ts": ts, "kind": "hook_ms", "event": "PreToolUse", "tool": "Read"}, **({"fast": True} if i < fast else {}))
                for i in range(n)]
        other = {"ts": ts, "kind": "hook_ms", "event": "PreToolUse", "tool": "Bash"}
        self.write("fhome/state/events.jsonl", "".join(json.dumps(r) + "\n" for r in [*rows, other]))

    def test_the_line_says_what_the_binary_really_decided(self):
        """2026-12-23: it had decided no call for 23 days while every other check of it was in order."""
        self.write("plug/native/sampo-fast.src", json.dumps({"built": "2026-12-23T07:00:00Z"}))
        with unittest.mock.patch("sampo.fastbuild.marker_in_effect", return_value=""), \
                unittest.mock.patch("sampo.fastbuild.status", return_value=("ok", "built from the current sources")) as status:
            for n, fast, ts, want, said in (
                    (60, 54, "2026-12-23T08:00:00Z", "PASS", "decided 54 of the last 60 Reads"),
                    (60, 0, "2026-12-23T08:00:00Z", "WARN", "decided none of the last 60 Reads"),
                    (10, 0, "2026-12-23T08:00:00Z", "PASS", "decided 0 of the last 10 Reads"),  # too few to say
                    (60, 0, "2026-12-23T06:00:00Z", "PASS", "built from the current sources")):  # all from before this build
                with self.subTest(n=n, fast=fast, ts=ts):
                    self.reads(n, fast, ts)
                    r = d.check_fast_path(self.plug, cargo="")
                    self.assertEqual(r.status, want, r.detail)
                    self.assertIn(said, r.detail)
                    self.assertNotIn("\n", r.detail)
            status.return_value = ("stale", "a Python source it mirrors changed since the build")
            self.reads(60)
            r = d.check_fast_path(self.plug, cargo="")
            self.assertEqual(r.status, "WARN")
            self.assertIn("changed since the build", r.detail)
            self.assertIn("decided 0 of the last 60 Reads", r.detail)

    def test_fix_repairs_through_fastbuild_and_leaves_a_failed_build_for_a_person(self):
        self.assertIn("native fast path", d.FIXERS)
        warn = d.Result("native fast path", "WARN", "missing")
        with unittest.mock.patch("sampo.fastbuild.repair", return_value=(False, "native fast path not installed: x")) as rep, \
                unittest.mock.patch.object(d, "check_fast_path", return_value=d.Result("native fast path", "WARN", "missing")):
            fixed, left = d.fix([warn])
        rep.assert_called_once_with()
        self.assertEqual(fixed, [])
        self.assertEqual(len(left), 1)
        self.assertIn("native fast path not installed", left[0])
        with unittest.mock.patch("sampo.fastbuild.repair", return_value=(True, "Native fast path: built.")), \
                unittest.mock.patch.object(d, "check_fast_path", return_value=d.Result("native fast path", "PASS", "ok")):
            fixed, left = d.fix([warn])
        self.assertEqual((len(fixed), left), (1, []))

    def test_doctor_repair_runs_the_fast_path_repair(self):
        args = unittest.mock.Mock(wrong=None, restore_state=False, repair=True)
        with unittest.mock.patch("sampo.fastbuild.repair", return_value=(True, "Native fast path: ok (x).")) as rep, \
                unittest.mock.patch.object(d, "repair", return_value=[]), \
                unittest.mock.patch.object(c, "all_projects", return_value=[]), \
                unittest.mock.patch.object(setup, "fix_model", return_value=None):
            d.cmd_doctor(args)
        rep.assert_called_once()


class LaneHeartbeatCheck(ForemanTestCase):
    """T-8999: a lane pilot's beat silent for N minutes (FM_LANE_BEAT_MIN, default 30) is named by doctor; a fresh beat, a
    finished pilot and a closed lane are not. -k lane_heartbeat matches these."""

    def setUp(self):
        super().setUp()
        from sampo import recover
        self.recover = recover
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid = json.loads(self.fm("task", "new", "a lane", "--type", "FEAT", "--tier", "M", "--json").stdout)["id"]
        self.now = 1_800_000_000.0

    def put(self, tid, phase, age_min, pid=None):
        """A beat file `age_min` minutes old; the pilot is this test's own process unless `pid` says another."""
        os.makedirs(os.path.join(self.p.dir, self.recover.BEAT_DIR), exist_ok=True)
        me = os.getpid()
        with open(self.recover._beat_path(self.p, tid), "w") as f:
            json.dump({"phase": phase, "at": self.now - age_min * 60, "pid": pid or me,
                       "ticks": c.proc_ticks(pid or me)}, f)

    def run_check(self, **kw):
        return d.check_lane_heartbeats([self.p], now=self.now, **kw)

    def test_lane_heartbeat_stale_beat_is_named_with_its_phase_and_age(self):
        self.put(self.tid, "review", 45)
        r = self.run_check()
        self.assertEqual(r.status, "WARN", r.detail)
        for want in (self.tid, "review", "45 min", "still running"):
            self.assertIn(want, r.detail)

    def test_lane_heartbeat_a_live_pilot_silent_for_hours_is_never_dead(self):
        """Review (adversary, edge): a live pilot (pid and start ticks match) in a long review or after a laptop sleep is named
        as still running and is not classed dead, however old its beat is: recover must not drop it."""
        self.put(self.tid, "review", 200)
        late = self.recover.stale_beats(self.p, now=self.now)
        self.assertEqual([(t, dead) for t, _rec, dead in late], [(self.tid, False)])
        r = self.run_check()
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("still running", r.detail)
        self.assertNotIn("is gone", r.detail)

    def test_lane_heartbeat_a_gone_pilot_is_named_as_gone_for_recover(self):
        self.put(self.tid, "gate", 45, pid=2 ** 22 + 12345)  # no such process
        r = self.run_check()
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("is gone", r.detail)
        self.assertIn("sampo recover", r.detail)

    def test_lane_heartbeat_fresh_and_finished_lanes_are_not_named(self):
        self.put(self.tid, "review", 5)
        self.assertEqual(self.run_check().status, "PASS")
        self.put(self.tid, "done", 600)
        self.assertEqual(self.run_check().status, "PASS")

    def test_lane_heartbeat_a_closed_lane_is_not_named(self):
        self.put("T-9999", "accept", 600, pid=2 ** 22 + 12345)  # no such task
        self.assertEqual(self.run_check().status, "PASS")

    def test_lane_heartbeat_invalid_clock_or_identity_is_never_a_dead_pilot(self):
        self.put(self.tid, "review", 45)
        base = self.recover.beats(self.p)[self.tid]
        for bad in ({"at": float("nan")}, {"at": float("-inf")}, {"at": 10 ** 500},
                    {"at": -1}, {"pid": True}, {"pid": 0}, {"pid": None}, {"phase": "unknown"}):
            with self.subTest(bad=bad):
                with open(self.recover._beat_path(self.p, self.tid), "w") as f:
                    json.dump({**base, **bad}, f)
                self.assertEqual(self.run_check().status, "PASS")
                self.assertEqual(self.recover.stale_beats(self.p, now=self.now), [])

    def test_lane_heartbeat_minutes_follow_the_env_and_a_malformed_beat_is_ignored(self):
        self.put(self.tid, "fix", 10)
        self.assertEqual(self.run_check().status, "PASS")
        with unittest.mock.patch.dict(os.environ, {"FM_LANE_BEAT_MIN": "5"}):
            self.assertEqual(d.check_lane_heartbeats([self.p], now=self.now).status, "WARN")
        with open(self.recover._beat_path(self.p, self.tid), "w") as f:
            f.write("{not json")
        self.assertEqual(self.run_check().status, "PASS")
        with open(self.recover._beat_path(self.p, self.tid), "w") as f:
            json.dump({"phase": "gate", "at": "never", "pid": -1}, f)
        self.assertEqual(self.run_check().status, "PASS")


class PluginValidate(_TmpDir):  # T-11506: a strict-only failure whose warnings are all the publish-only bin/ one is a WARN
    BIN = ("Validating plugin: {p}/bin\n\n⚠ Found 1 warning:\n\n  ❯ bin: claude.ai refuses a plugin with files in its "
           "bin/ folder, though Claude Code loads it. To publish there, move the files to another folder and run them by path.\n\n"
           "Provides:\n\n  ❯ hooks: SessionStart command $CLAUDE_PLUGIN_ROOT/hooks/hook\n")

    def _validate(self, strict, plain=None):
        """strict/plain map a target's folder name ("" = home, "plugin") to (rc, output) of the validate command."""
        def run(cmd, **kw):
            name = os.path.basename(cmd[-1]) if cmd[-1] != self.t else ""
            table = strict if "--strict" in cmd else (plain or {})
            rc, out = table.get(name, (0, ""))
            return subprocess.CompletedProcess(cmd, rc, out, "")
        with unittest.mock.patch.object(d.shutil, "which", return_value="/usr/bin/claude"), \
                unittest.mock.patch.object(d, "_run", side_effect=run):
            return d.check_validate(self.t)

    def test_validate_bin_only_strict_warning_is_a_warn_that_names_the_bin_folder(self):
        r = self._validate({"plugin": (1, self.BIN.format(p=self.t))}, {"plugin": (0, "Validation passed with warnings")})
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("bin/", r.detail)
        self.assertIn("publish", r.detail)

    def test_validate_another_warning_beside_the_bin_one_stays_a_fail(self):
        out = self.BIN.format(p=self.t).replace("Provides:", "  ❯ hooks: a second warning that is real\n\nProvides:")
        r = self._validate({"plugin": (1, out)}, {"plugin": (0, "")})
        self.assertEqual(r.status, "FAIL", r.detail)

    def test_validate_a_warning_row_the_parser_cannot_read_stays_a_fail(self):
        # the header says two warnings; one row is cut off, so the rest of the report is unread: never a WARN on a partial list
        out = self.BIN.format(p=self.t).replace("Found 1 warning:", "Found 2 warnings:")
        r = self._validate({"plugin": (1, out)}, {"plugin": (0, "")})
        self.assertEqual(r.status, "FAIL", r.detail)

    def test_validate_a_non_strict_failure_stays_a_fail(self):
        r = self._validate({"plugin": (1, self.BIN.format(p=self.t))}, {"plugin": (1, "✘ Validation failed\n")})
        self.assertEqual(r.status, "FAIL", r.detail)

    def test_validate_a_strict_failure_with_no_warning_line_stays_a_fail(self):
        r = self._validate({"plugin": (1, "✘ Validation failed: manifest is invalid\n")}, {"plugin": (0, "")})
        self.assertEqual(r.status, "FAIL", r.detail)
        self.assertIn("manifest is invalid", r.detail)

    def test_validate_clean_strict_pass_is_a_pass(self):
        r = self._validate({}, {})
        self.assertEqual(r.status, "PASS", r.detail)


class PredictionsCheck(unittest.TestCase):
    def test_a_muted_kind_with_no_baseline_rate_warns_and_never_crashes(self):
        # T-14111: base_hit None raised TypeError in the f-string, so `fm doctor` exited 1 on every full check
        muted = [{"kind": "type", "muted": True, "hit": 0.4, "base_hit": None, "n": 12},
                 {"kind": "tier", "muted": True, "hit": None, "base_hit": 0.5, "n": 3}]
        from sampo import foresight
        with unittest.mock.patch.object(foresight, "muted_kinds", return_value=muted):
            r = d.check_predictions(object())
        self.assertEqual(r.status, "WARN")
        self.assertIn("type is muted: hit 40% vs the baseline's n/a over 12 rows", r.detail)
        self.assertIn("tier is muted: hit n/a vs the baseline's 50% over 3 rows", r.detail)


class ZeroRuns(_TmpDir):
    def test_pretooluse_slo_zero_runs(self):
        import bench_hooks
        for budget in (0, 150):
            with unittest.mock.patch.dict(bench_hooks.BUDGET_MS, {"default": budget}):
                row = d.check_hook_slo()
                self.assertEqual(row.status, "PASS", row.detail)
                self.assertIn("not enough calm samples: 0", row.detail)

    def test_sessionstart_latency_zero_runs(self):
        import bench_hooks
        empty = {"SessionStart": {"p95": 0.0, "budget": 0, "ok": False, "exit_codes": []}}
        row = d.check_hook_latency(empty)
        self.assertEqual(row.status, "WARN")
        self.assertIn("no data for SessionStart", row.detail)
        self.assertEqual(d.check_hook_exit_codes(empty).status, "FAIL")
        with unittest.mock.patch.object(bench_hooks, "_scratch_project", side_effect=AssertionError):
            self.assertEqual(bench_hooks.run_bench(0), {})
            with unittest.mock.patch("sys.argv", ["bench_hooks.py", "--runs", "0"]):
                self.assertEqual(bench_hooks.main(), 2)
        for budget in (0, 150):
            measured = {"Stop": {"p95": 900, "budget": budget, "ok": False, "exit_codes": [0]}}
            row = d.check_hook_latency({**empty, **measured})
            self.assertEqual(row.status, "FAIL")
            self.assertIn("Stop p95 900", row.detail)
            self.assertNotIn("SessionStart p95", row.detail)
            self.assertIn("no data for SessionStart", row.detail)


class OrphanAudit(_TmpDir):
    """T-13762: the orphan audit sorts each lane branch trunk lacks WIP (its task is open), LOST (its work is not on trunk
    and no open task holds it), SUPERSEDED (trunk redid its paths after it), or none (every patch is on trunk), and the
    doctor row WARNs on the LOST ones only."""

    def _git(self, *args, date=None):
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        if date:
            env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True, text=True, env=env).stdout

    def _commit(self, rel, text, date):
        self.write(os.path.join("repo", rel), text)
        self._git("add", rel)
        self._git("commit", "-qm", f"change {rel}", date=date)

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.t, "repo")
        os.makedirs(self.repo)
        self._git("init", "-q", "-b", "main")
        self._commit("a.txt", "base\n", "2026-01-01T00:00:00Z")
        self._git("checkout", "-q", "-b", "foreman/T-1")  # an open task's lane: work trunk lacks
        self._commit("f1.txt", "wip\n", "2026-01-02T00:00:00Z")
        self._git("checkout", "-q", "main")
        self._git("checkout", "-q", "-b", "worktree-agent-aaa")  # no task holds it: LOST
        self._commit("g.txt", "lost\n", "2026-01-02T00:00:00Z")
        self._git("checkout", "-q", "main")
        self._git("checkout", "-q", "-b", "worktree-agent-bbb")  # a done task whose path trunk later redid: SUPERSEDED
        self._commit("a.txt", "bbb\n", "2026-01-03T00:00:00Z")
        self._git("checkout", "-q", "main")
        self._git("checkout", "-q", "-b", "worktree-agent-ddd")  # a done task whose work trunk lacks: LOST
        self._commit("d.txt", "ddd\n", "2026-01-03T00:00:00Z")
        self._git("checkout", "-q", "main")
        self._git("checkout", "-q", "-b", "worktree-agent-ccc")  # the same patch is on trunk: none
        self._commit("h.txt", "same\n", "2026-01-03T00:00:00Z")
        self._git("checkout", "-q", "main")
        self._commit("h.txt", "same\n", "2026-01-03T01:00:00Z")
        self._git("checkout", "-q", "-b", "worktree-agent-eee")  # no commit of its own: merged, not listed
        self._git("checkout", "-q", "main")
        self._commit("a.txt", "trunk\n", "2026-01-04T00:00:00Z")  # trunk redoes a.txt after bbb's commit

        self.briefs = [
            types.SimpleNamespace(id="T-1", status="planned", meta={"lane_branch": "foreman/T-1"}),
            types.SimpleNamespace(id="T-3", status="done", meta={"lane_branch": "worktree-agent-bbb"}),
            types.SimpleNamespace(id="T-4", status="done", meta={"lane_branch": "worktree-agent-ddd"}),
        ]
        self.project = types.SimpleNamespace(root=self.repo, slug="app")

    def _rows(self):
        from sampo import lanes
        return {r["branch"]: r for r in lanes.orphan_audit(self.project, briefs=self.briefs)}

    def test_each_lane_branch_gets_its_verdict(self):
        rows = self._rows()
        self.assertEqual(rows["foreman/T-1"]["verdict"], "WIP", rows)
        self.assertEqual(rows["worktree-agent-aaa"]["verdict"], "LOST", rows)
        self.assertEqual(rows["worktree-agent-bbb"]["verdict"], "SUPERSEDED", rows)
        self.assertEqual(rows["worktree-agent-ddd"]["verdict"], "LOST", rows)
        self.assertEqual(rows["worktree-agent-ddd"]["task"], "T-4", rows)
        self.assertEqual(rows["worktree-agent-ccc"]["verdict"], "none", rows)
        self.assertEqual(rows["worktree-agent-ccc"]["unlanded"], 0, rows)

    def test_a_branch_trunk_holds_by_ancestry_is_not_listed(self):
        self.assertNotIn("worktree-agent-eee", self._rows())

    def test_missing_patch_summary_reports_every_omission_and_keeps_full_ids(self):
        self._git("checkout", "-q", "worktree-agent-aaa")
        for day in range(3, 7):
            self._commit("g.txt", f"change {day}\n", f"2026-01-0{day}T00:00:00Z")
        self._git("checkout", "-q", "main")
        row = self._rows()["worktree-agent-aaa"]
        self.assertEqual(len(row["patches"]), 5)
        self.assertEqual(row["unlanded"], 5)
        self.assertTrue(row["why"].endswith("2 left out"), row)
        for i, sha in enumerate(row["patches"]):
            self.assertEqual(sha[:10] in row["why"], i < 3)

    def test_a_lost_branch_is_a_warning_and_its_id_is_named(self):
        from sampo import doctor
        self._rows()  # the audit's reading is what the doctor reads
        r = doctor.check_orphan_lanes([self.project])
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("T-4", r.detail)
        self.assertIn("worktree-agent-aaa", r.detail)
        self.assertNotIn("T-1", r.detail.split("LOST")[1])  # WIP is not a finding

    def test_no_lost_branch_passes(self):
        from sampo import doctor, lanes
        lanes._write_orphan_state(self.project, [r for r in self._rows().values() if r["verdict"] != "LOST"])
        r = doctor.check_orphan_lanes([self.project])
        self.assertEqual(r.status, "PASS", r.detail)

    def test_no_reading_yet_is_said_not_passed(self):  # silence is not success
        from sampo import doctor
        r = doctor.check_orphan_lanes([self.project])
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("no orphan reading yet", r.detail)

    def test_shared_owner_is_never_assigned_to_the_first_task_or_offered_for_recovery(self):
        self.briefs.append(types.SimpleNamespace(id="T-5", status="active", meta={"kept_branch": "worktree-agent-ddd"}))
        row = self._rows()["worktree-agent-ddd"]
        self.assertEqual(row["verdict"], "unknown")
        self.assertIn("ambiguous", row["why"])

    def test_doctor_never_passes_unknown_or_malformed_or_stale_readings(self):
        from sampo import lanes
        lanes._write_orphan_state(self.project, [{"branch": "worktree-agent-x", "task": "", "verdict": "unknown"}])
        r = d.check_orphan_lanes([self.project])
        self.assertEqual(r.status, "WARN", r.detail)
        self.assertIn("unknown", r.detail)
        with open(lanes._orphan_state_path(self.project), "w") as f:
            json.dump({"at": {}, "counts": {"WIP": []}, "lost": "malformed"}, f)
        self.assertEqual(d.check_orphan_lanes([self.project]).status, "WARN")
        lanes._write_orphan_state(self.project, [])
        with unittest.mock.patch.object(time, "time", return_value=time.time() + 4 * 3600):
            r = d.check_orphan_lanes([self.project])
            self.assertEqual(r.status, "WARN", r.detail)
            self.assertIn("old", r.detail)

    def test_budget_expiry_keeps_the_previous_reading_and_never_claims_success(self):
        from sampo import lanes
        self._rows()
        saved = lanes.orphan_state(self.project)
        with self.assertRaises(OSError):
            lanes.orphan_audit(self.project, briefs=self.briefs, seconds=0)
        self.assertEqual(lanes.orphan_state(self.project), saved)

    def test_verbatim_patch_match_and_exact_missing_commits(self):
        self._git("checkout", "-q", "-b", "foreman/T-8")
        self._commit("code.py", "if ok:\n    run()\n", "2026-01-05T00:00:00Z")
        tip = self._git("rev-parse", "HEAD").strip()
        self._git("checkout", "-q", "main")
        self._commit("code.py", "if ok:\n  run()\n", "2026-01-04T01:00:00Z")
        row = self._rows()["foreman/T-8"]
        self.assertEqual(row["verdict"], "LOST")
        self.assertEqual(row["patches"], [tip])

    def test_a_missing_patch_id_is_not_an_empty_commit(self):
        from sampo import lanes
        real = subprocess.run

        def broken(argv, *args, **kwargs):
            if "patch-id" in argv:
                return subprocess.CompletedProcess(argv, 0, "", "")
            return real(argv, *args, **kwargs)

        with unittest.mock.patch.object(lanes, "_verbatim_ok", return_value=True), \
                unittest.mock.patch.object(subprocess, "run", side_effect=broken):
            row = self._rows()["worktree-agent-ccc"]
        self.assertEqual(row["verdict"], "unknown")

    def test_branch_comparison_is_batched_instead_of_a_walk_for_every_ref(self):
        from sampo import lanes
        for i in range(40):
            self._git("branch", f"worktree-agent-{i}", "worktree-agent-ddd")
        with unittest.mock.patch.object(lanes, "_git", wraps=lanes._git) as reads:
            rows = self._rows()
        self.assertEqual(rows["worktree-agent-23"]["verdict"], "LOST")
        self.assertLess(reads.call_count, 16)

    def test_same_second_path_overlap_is_not_evidence_of_later_work(self):
        self._git("checkout", "-q", "-b", "worktree-agent-peer")
        self._commit("same.py", "other\n", "2026-01-07T00:00:00Z")
        self._git("checkout", "-q", "main")
        self._commit("same.py", "mine\n", "2026-01-07T00:00:00Z")
        self.assertEqual(self._rows()["worktree-agent-peer"]["verdict"], "LOST")

    def test_archived_and_live_owners_do_not_rewrite_task_indexes(self):
        from sampo import lanes
        self.project.dir = self.t
        self.write("archive/2025-09/T-8-retained.md", "---\nid: T-8\nstatus: done\n"
                   "kept_branch: worktree-agent-aaa\n---\n## History\nlane_branch: worktree-agent-ddd\n")
        self.write("tasks/T-1-new.md", "---\nid: T-1\nstatus: active\n---\n")
        rows = {r["branch"]: r for r in lanes.orphan_audit(self.project)}
        self.assertEqual(rows["worktree-agent-aaa"]["task"], "T-8")
        self.assertEqual(rows["worktree-agent-aaa"]["status"], "done")
        self.assertEqual(rows["worktree-agent-ddd"]["task"], "")
        self.assertEqual(rows["foreman/T-1"]["verdict"], "WIP")
        self.assertFalse({c.BRIEF_INDEX, c.BRIEF_ACTIVE, c.BRIEF_OPEN, c.BRIEF_CLOSED}.intersection(os.listdir(self.t)))

    def test_shared_archived_owner_and_missing_base_are_unknown_only_for_their_branches(self):
        from sampo import lanes
        self.project.dir = self.t
        self.write("tasks/T-2-other.md", "---\nid: T-2\nstatus: done\nlane_branch: worktree-agent-aaa\n---\n")
        self.write("archive/T-7-kept.md", "---\nid: T-7\nstatus: done\nkept_branch: worktree-agent-aaa\n---\n")
        self.write("archive/T-8-kept.md", "---\nid: T-8\nstatus: done\nlane_branch: worktree-agent-ddd\n"
                   f"base: {'a' * 40}\n---\n")
        rows = {r["branch"]: r for r in lanes.orphan_audit(self.project)}
        for name, why in (("aaa", "ambiguous"), ("ddd", "base")):
            row = rows["worktree-agent-" + name]
            self.assertEqual(row["verdict"], "unknown")
            self.assertIn(why, row["why"])
        self.assertEqual(rows["worktree-agent-ccc"]["verdict"], "none")
        self.assertEqual(rows["worktree-agent-bbb"]["verdict"], "SUPERSEDED")

    def test_unreadable_archive_cannot_publish_a_false_clear_or_follow_a_link(self):
        from sampo import lanes
        self.project.dir = self.t
        self._rows()
        previous = lanes.orphan_state(self.project)
        os.mkdir(os.path.join(self.t, "archive"))
        os.symlink(self.write("empty", ""), os.path.join(self.t, "archive", "T-7-kept.md"))
        with self.assertRaises(OSError):
            lanes.orphan_audit(self.project)
        self.assertEqual(lanes.orphan_state(self.project), previous)

    def _runner(self):
        from sampo import lanes
        self.project.dir = self.t
        c.write_meta(self.project, {})
        self.enterContext(unittest.mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="", SAMPO_NO_BACKGROUND=""))
        self.enterContext(unittest.mock.patch.object(c, "panicked", return_value=False))
        with unittest.mock.patch.object(time, "time", return_value=time.time() - 4 * 3600):
            lanes._write_orphan_state(self.project, [{"task": "T-4", "verdict": "LOST"}])

    def test_runner_reuses_a_fresh_reading_and_reports_a_failed_refresh_without_erasing_it(self):
        from sampo import lanes, serve
        self._runner()
        self._rows()
        previous = lanes.orphan_state(self.project)
        workers = []
        with unittest.mock.patch.object(lanes, "orphan_audit", side_effect=OSError("budget exhausted")) as read, \
                unittest.mock.patch.object(threading.Thread, "start", autospec=True, side_effect=workers.append):
            line = serve._orphan_notice(self.project)
            self.assertIn("T-4", line)
            self.assertFalse(workers)
            read.assert_not_called()
            with unittest.mock.patch.object(time, "time", return_value=time.time() + 4 * 3600):
                msg = serve._orphan_notice(self.project)
                read.assert_not_called()  # dispatch does not walk any Git history
                self.assertEqual(len(workers), 1)
                with unittest.mock.patch.object(serve, "_orphan_nice"):
                    workers.pop().run()
                self.assertIn("incomplete", serve._orphan_notice(self.project))
                self.assertFalse(workers)  # a restart cannot immediately retry the same failure
            self.assertIn("old", msg)
            self.assertIn("T-4", msg)
            read.assert_called_once()
        self.assertEqual(lanes.orphan_state(self.project), previous)

    def test_async_audit_uses_one_non_inherited_lock_and_publishes_without_a_second_tick(self):
        from sampo import lanes, serve
        self._runner()
        started, release = threading.Event(), threading.Event()
        workers = []
        real = lanes.orphan_audit

        def slow(p, **kwargs):
            workers.append(threading.current_thread())
            started.set()
            if not release.wait(5):
                raise AssertionError("caller blocked waiting for the scan")
            return real(p, briefs=self.briefs, **kwargs)

        def lease(path, blocking=True):
            self.assertFalse(blocking)
            stream = original(path, blocking=blocking)
            if stream:
                self.assertFalse(os.get_inheritable(stream.fileno()))
            return stream

        original = c.lock_hold
        with unittest.mock.patch.object(lanes, "orphan_audit", side_effect=slow) as scan, \
                unittest.mock.patch.object(c, "lock_hold", side_effect=lease), \
                unittest.mock.patch.object(serve, "_orphan_nice") as low:
            try:
                self.assertIn("T-4", serve._orphan_notice(self.project))
                self.assertTrue(started.wait(3))
                self.assertTrue(workers[0].daemon)
                self.assertIsNot(workers[0], threading.current_thread())
                self.assertGreaterEqual(scan.call_args.kwargs["seconds"], 45)
                self.assertLessEqual(scan.call_args.kwargs["seconds"], 90)
                self.assertIn("T-4", serve._orphan_notice(self.project))
                self.assertEqual(scan.call_count, 1)
            finally:
                release.set()
                for worker in workers:
                    worker.join(5)
            self.assertFalse(workers[0].is_alive())
            low.assert_called_once()
            self.assertIn("worktree-agent-aaa", serve._orphan_notice(self.project))
            self.assertEqual(scan.call_count, 1)

    def test_runner_obeys_holds_before_scheduling_and_after_thread_start(self):
        from sampo import lanes, serve
        self._runner()
        workers = []
        with unittest.mock.patch.object(threading.Thread, "start", autospec=True, side_effect=workers.append), \
                unittest.mock.patch.object(lanes, "orphan_audit") as scan:
            for switch in ("FOREMAN_NO_BACKGROUND", "SAMPO_NO_BACKGROUND"):
                with unittest.mock.patch.dict(os.environ, {switch: "1"}):
                    serve._orphan_notice(self.project)
            c.write_meta(self.project, {"paused": True})
            serve._orphan_notice(self.project)
            c.write_meta(self.project, {})
            with unittest.mock.patch.object(c, "panicked", return_value=True):
                serve._orphan_notice(self.project)
            with unittest.mock.patch.object(lanes, "_pm_strict_landing", return_value=True), \
                    unittest.mock.patch.object(lanes, "_pm_runner_live", return_value=True):
                serve._orphan_notice(self.project)
            self.assertFalse(workers)
            serve._orphan_notice(self.project)
            self.assertEqual(len(workers), 1)
            c.write_meta(self.project, {"paused": True})
            workers.pop().run()
            scan.assert_not_called()

    def test_worker_exit_and_late_pause_preserve_the_last_reading(self):
        from sampo import lanes
        self._runner()
        old = lanes.orphan_state(self.project)
        stopped = threading.Event()
        original = lanes._orphan_patch_ids

        def exiting(*args):
            ids = original(*args)
            stopped.set()
            return ids

        for hold in (True, False):
            stopped.clear()
            interrupted = lambda: stopped.is_set() if not hold else c.launch_paused(self.project)

            def finish(*args):
                result = exiting(*args)
                if hold:
                    c.write_meta(self.project, {"paused": True})
                return result

            c.write_meta(self.project, {})
            with self.subTest(hold=hold), unittest.mock.patch.object(lanes, "_orphan_patch_ids", side_effect=finish), \
                    self.assertRaises(OSError):
                lanes.orphan_audit(self.project, briefs=self.briefs, cancelled=interrupted)
            self.assertTrue(stopped.is_set())
            self.assertEqual(lanes.orphan_state(self.project), old)

    def test_refresh_lock_released_on_thread_start_failure_and_pool_ticks_are_throttled(self):
        from sampo import lanes, serve
        self._runner()
        with unittest.mock.patch.object(threading.Thread, "start", side_effect=RuntimeError("no thread")):
            with self.assertRaises(RuntimeError):
                serve._orphan_notice(self.project)
        self.assertFalse(c.lock_held(lanes._orphan_state_path(self.project) + ".refresh"))
        args = types.SimpleNamespace()
        with unittest.mock.patch.object(serve, "_orphan_notice", return_value="one reading") as notice, \
                unittest.mock.patch.object(time, "monotonic", side_effect=[1, 2, 60, 61]), \
                unittest.mock.patch("builtins.print") as emit:
            for _ in range(4):
                serve._orphan_tick(self.project, args)
            self.assertEqual(notice.call_count, 2)
            emit.assert_called_once()


class OrphanLand(ForemanTestCase):
    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True, check=True).stdout.strip()

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid = self.fm_json("task", "new", "Recover note", "--type", "FEATURE", "--tier", "S",
                                "--ac", "readable :: true", "--step", "add note")["id"]
        self.base = self.git("rev-parse", "HEAD")
        self.ref = "worktree-agent-unheld"
        self.git("switch", "-qc", self.ref)
        with open(os.path.join(self.repo, "note"), "w") as f:
            f.write("recovered\n")
        self.git("add", "note")
        self.git("commit", "-qm", "a real change")
        self.tip = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "main")
        b = c.find_brief(self.p, self.tid)
        b.meta.update(status="done", kept_branch=self.ref, base=self.base, base_tree=self.git("rev-parse", "HEAD^{tree}"))
        c.save_brief(self.p, b)
        self.cmd = ["lane", "land", self.tid, "--take-lost", self.tip]
        self.target = os.path.join(self.repo + ".lanes", self.tid)

    def test_explicit_lost_tip_is_attached_for_review_without_reopening_or_landing(self):
        from sampo import lanes
        rows = self.fm_json("lane", "orphans")["rows"]
        self.assertEqual([(r["task"], r["verdict"], r["tip"]) for r in rows], [(self.tid, "LOST", self.tip)])
        old = c.find_brief(self.p, self.tid)
        report = self.fm_json(*self.cmd)
        self.assertEqual(report["attached"], self.tid)
        self.assertEqual(report["tip"], self.tip)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertEqual(self.git("rev-parse", self.ref), self.tip)
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(b.status, "done")
        self.assertEqual(b.meta["lane"], self.target)
        self.assertEqual(lanes._leftover_tip(self.repo, self.target, self.ref), self.tip)
        for key in ("base", "base_tree", "verified", "reviewed_tip", "accepted_tip", "builder_returned"):
            self.assertEqual(b.meta.get(key), old.meta.get(key))
        self.assertTrue(lanes.review_hold(b, self.tip))
        self.assertNotEqual(self.fm(*self.cmd, check=False).returncode, 0)

    def test_stale_malformed_and_ambiguous_requests_cannot_create_a_lane(self):
        for cmd in (self.cmd + ["--bg"], self.cmd + ["--merged"], self.cmd + ["--dry"],
                    self.cmd[:-1] + [self.base], self.cmd[:-1] + [self.tip[:12]],
                    ["lane", "new", self.tid, "--take-lost", self.tip]):
            with self.subTest(cmd=cmd):
                self.assertNotEqual(self.fm(*cmd, check=False).returncode, 0)
                self.assertFalse(os.path.exists(self.target))
        for change in ({"status": "active"}, {"status": "dropped"}, {"lane_spike": True},
                       {"lane": "/already/assigned"}, {"accepted_tip": self.base}, {"lane_stop": "refused"},
                       {"base": self.tip}, {"base_tree": "1" * 40}, {"changes_asked": "lane-pilot"}):
            with self.subTest(change=change):
                b = c.find_brief(self.p, self.tid)
                saved = b.copy()
                b.meta.update(change)
                c.save_brief(self.p, b)
                self.assertNotEqual(self.fm(*self.cmd, check=False).returncode, 0)
                self.assertFalse(os.path.exists(self.target))
                c.save_brief(self.p, saved)

    def test_archived_claim_blocks_recovery_even_if_only_one_live_brief_claims_it(self):
        path = os.path.join(self.p.dir, "archive", "T-9999-old.md")
        c.write_atomic(path, f"---\nid: T-9999\nstatus: done\nkept_branch: {self.ref}\n---\n")
        self.assertNotEqual(self.fm(*self.cmd, check=False).returncode, 0)
        self.assertFalse(os.path.exists(self.target))

    def test_stale_worktree_and_sibling_symlinks_never_receive_a_checkout(self):
        os.makedirs(self.target)
        self.assertNotEqual(self.fm(*self.cmd, check=False).returncode, 0)
        self.assertEqual(os.listdir(self.target), [])
        os.rmdir(self.target)
        os.rmdir(self.repo + ".lanes")
        os.symlink(self.tmp, self.repo + ".lanes")
        self.assertNotEqual(self.fm(*self.cmd, check=False).returncode, 0)
        self.assertFalse(os.path.exists(self.target))

    def test_a_project_hold_and_land_stage_hold_both_stop_before_checkout(self):
        meta = c.read_meta(self.p)
        c.write_meta(self.p, dict(meta, paused=True))
        self.assertNotEqual(self.fm(*self.cmd, check=False).returncode, 0)
        self.assertFalse(os.path.exists(self.target))
        c.write_meta(self.p, dict(meta, stages={"land": "ask"}))
        self.assertNotEqual(self.fm(*self.cmd, check=False).returncode, 0)
        self.assertFalse(os.path.exists(self.target))

    def test_digest_includes_stale_reading_and_keeps_other_fields(self):
        from sampo import lanes
        with unittest.mock.patch.object(time, "time", return_value=time.time() - 4 * 3600):
            lanes._write_orphan_state(self.p, [{"task": self.tid, "verdict": "LOST"}])
        report = self.fm_json("digest")
        self.assertIn("done", report)
        self.assertIn("old", report["orphan_lanes"])
        self.assertIn(self.tid, report["orphan_lanes"])

    def test_recovery_requires_the_exact_land_scope_even_when_called_directly(self):
        from sampo import train
        with self.assertRaises(c.PolicyError):
            train._take_lost(self.p, self.repo, self.tid, self.tip)
        self.assertFalse(os.path.exists(self.target))

    def test_the_active_integration_is_compared_and_never_offered_as_a_lost_lane(self):
        self.git("switch", "-qc", "foreman/build")
        self.git("merge", "--ff-only", self.ref)
        c.write_atomic(os.path.join(self.p.dir, "run.integration-branch"), "foreman/build\n")
        self.assertEqual(self.fm_json("lane", "orphans")["rows"], [])
        self.assertNotEqual(self.fm(*self.cmd, check=False).returncode, 0)
        self.assertFalse(os.path.exists(self.target))

    def test_an_ancestry_timeout_is_not_reported_as_a_branch_behind_trunk(self):
        from sampo import lanes
        self.git("switch", "-qc", "foreman/build")
        c.write_atomic(os.path.join(self.p.dir, "run.integration-branch"), "foreman/build\n")
        real = lanes._git

        def read(root, *args, **kwargs):
            if "--is-ancestor" in args:
                return subprocess.CompletedProcess(args, code)
            return real(root, *args, **kwargs)

        with unittest.mock.patch.object(lanes, "_git", side_effect=read):
            for code in (1, 124, 127, 128):
                reason = "behind trunk" if code == 1 else "cannot verify.*ancestry"
                with self.subTest(code=code), self.assertRaisesRegex(OSError, reason):
                    lanes._orphan_base(self.p, self.repo)
        self.assertFalse(os.path.exists(self.target))

    def test_reopened_during_checkout_preserves_the_unbound_worktree_and_the_new_brief(self):
        from sampo import cli, lanes
        args = cli._build_parser("lane").parse_args(self.cmd)
        original = lanes._lane_git

        def changed(*words):
            result = original(*words)
            if words[1:3] == ("worktree", "add"):
                fresh = c.find_brief(self.p, self.tid)
                fresh.meta["status"] = "planned"
                c.save_brief(self.p, fresh)
            return result

        with unittest.mock.patch.object(lanes, "_lane_git", side_effect=changed), \
                unittest.mock.patch.object(cli, "resolve", return_value=self.p), \
                self.assertRaises(c.PolicyError):
            lanes.cmd_lane(args)
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(b.status, "planned")
        self.assertFalse(b.meta.get("lane"))
        self.assertEqual(lanes._leftover_tip(self.repo, self.target, self.ref), self.tip)

    def test_missing_lane_path_still_owned_by_another_task_is_not_reused(self):
        other = self.fm_json("task", "new", "Other owner", "--type", "FEATURE", "--tier", "S")["id"]
        b = c.find_brief(self.p, other)
        b.meta.update(lane=self.target, lane_branch="foreman/" + other)
        c.save_brief(self.p, b)
        self.assertNotEqual(self.fm(*self.cmd, check=False).returncode, 0)
        self.assertFalse(os.path.exists(self.target))


class MapTableCounts(unittest.TestCase):  # T-13471: a group's count in MASTER.md's map table is its section's bullets
    MASTER = (
        "| Group | What's in it | Count |\n|---|---|---|\n"
        "| [Alpha group](#alpha-group) | first | 2 |\n"
        "| [Beta group](#beta-group) | second | 3 |\n"
        "| [No count](#alpha-group) | none |  |\n\n"
        "## Alpha group\n\n- one\n- two\n\n### Sub\n\nprose\n\n"
        "## Beta group\n\n- one\n- two\n\n## Other\n\n- not a group\n\n## File map\n\nnothing here\n")

    def test_a_count_that_matches_its_bullets_is_no_drift(self):
        self.assertEqual(d.map_count_drift(self.MASTER.replace("| 3 |", "| 2 |")), [])

    def test_a_count_that_drifts_from_its_bullets_is_named(self):
        self.assertEqual(d.map_count_drift(self.MASTER), [("Beta group", 3, 2)])

    def test_a_row_with_no_count_or_no_section_makes_no_claim(self):
        text = "| [Ghost](#no-such-section) | x | 9 |\n| [Bare](#beta-group) | y |  |\n\n## Beta group\n\n- a\n"
        self.assertEqual(d.map_count_drift(text), [])

    def test_check_file_map_fails_on_drift_and_passes_when_counts_match(self):
        with tempfile.TemporaryDirectory() as home:
            os.makedirs(os.path.join(home, "plugin"))
            master = os.path.join(home, "MASTER.md")
            with open(master, "w") as f:
                f.write(self.MASTER)
            r = d.check_file_map(home, master)
            self.assertEqual(r.status, "FAIL")
            self.assertIn("Beta group says 3, has 2", r.detail)
            with open(master, "w") as f:
                f.write(self.MASTER.replace("| 3 |", "| 2 |"))
            self.assertNotIn("counts drift", d.check_file_map(home, master).detail)


if __name__ == "__main__":
    unittest.main()
