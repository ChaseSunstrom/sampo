"""T-1188: fm release VERSION: the release ritual as named steps with a checkpoint after each. (release.py, the thin
wrapper over it, is tested in test_release_py.py.)"""
import json
import os
import re
import subprocess
import sys
import time
from unittest import mock

from helpers import KEY_SHIM, ForemanTestCase, read_json, read_text, stub_corpus_replay

from sampo import core as c
from sampo.cli import UsageError

STUB = '''import json, os, sys, time
verb = sys.argv[1]
once = os.path.join(os.environ.get("STUB_FAIL_ONCE", "/nonexistent"), verb)
if os.path.exists(once):  # this gate fails once, then passes
    os.remove(once)
    sys.exit(1)
if verb == "projects":
    n = int(os.environ.get("STUB_N", "1"))
    print(json.dumps({"projects": [{"project": "app" + (str(i) if n > 1 else ""), "root": os.environ["STUB_ROOT"],
                                    "exists": True} for i in range(n)]}))
elif verb == "sentinel":
    log = os.environ.get("STUB_LOG")
    if log:
        with open(log, "a") as f:
            f.write("start\\n")
        time.sleep(0.5)
        with open(log, "a") as f:
            f.write("end\\n")
    time.sleep(float(os.environ.get("STUB_SLEEP", "0")))
    print("1 proof fails now")
    sys.exit(1 if os.environ.get("STUB_FAIL") else 0)
'''


def put(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def sh(root, *a):
    return subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, check=True).stdout


def stub_env(tmp, root):
    """A stub fm for the gates (check, release-check) and the canary (projects, sentinel): every gate passes."""
    path = os.path.join(tmp, "fmstub.py")
    put(tmp, "fmstub.py", STUB)
    return {"FOREMAN_RELEASE_FM": path, "STUB_ROOT": root}


class ReleaseCase(ForemanTestCase):
    replayed = True  # T-1401: a fresh green guard corpus replay on record, so --push isn't refused
    UI = "mods/sampo-ui"  # T-5059: the mod's folder; a checkout from before the move holds mods/foreman-ui (ReleaseOldLayout)

    def setUp(self):
        super().setUp()
        put(self.repo, "plugin/.claude-plugin/plugin.json", '{\n  "name": "foreman",\n  "version": "1.0.0"\n}\n')
        put(self.repo, "CHANGELOG.md", "# Changelog\n\n## Unreleased\n- a thing\n\n## 1.0.0 — 2026-01-01\n- first\n")
        put(self.repo, self.UI + "/.claude-plugin/plugin.json", '{\n  "name": "sampo-ui",\n  "version": "0.1.0"\n}\n')
        put(self.repo, self.UI + "/hooks/a.tsx", "a\n")
        put(self.repo, "plugins/sampo-design/.claude-plugin/plugin.json",
            '{\n  "name": "foreman-design",\n  "version": "1.0.0"\n}\n')
        self.market = {"name": "foreman", "metadata": {"version": "1.0.0"}, "plugins": [
            {"name": "foreman", "version": "1.0.0"}, {"name": "foreman-ui", "version": "0.1.0"},
            {"name": "foreman-design", "version": "1.0.0"}]}
        put(self.repo, ".claude-plugin/marketplace.json", json.dumps(self.market))
        self.fm("init")
        if self.replayed:
            stub_corpus_replay(self.repo)
        sh(self.repo, "add", ".")
        sh(self.repo, "commit", "-qm", "Foreman 1.0.0")
        self.env = stub_env(self.tmp, self.repo)

    def rel(self, *a, check=True, env=True):
        return self.fm("release", *a, check=check, env=self.env if env else None)

    def tid(self, grant=False):
        t = json.loads(self.fm("task", "new", "ship", "--type", "FEATURE", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", t, "add", "ship it")
        self.fm("task", "ac", t, "add", "shipped", "--verify", "true")
        self.fm("focus", t)
        if grant:
            self.grant(t)
        return t

    def grant(self, t):
        p = c.find_project(self.repo)
        b = c.find_brief(p, t)
        b.meta["allow"] = ["publish"]
        c.save_brief(p, b)

    def origin(self):
        origin = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", origin], check=True)
        sh(self.repo, "remote", "add", "origin", origin)
        sh(self.repo, "push", "-q", "origin", "main")
        sh(self.repo, "checkout", "-q", "-b", "work")
        return origin

    def subject(self):
        return sh(self.repo, "log", "-1", "--format=%s").strip()


class ReleaseOldLayout(ReleaseCase):
    """T-5059: a checkout from before the move still holds mods/foreman-ui as the real folder: the UI change is seen
    and the bump and the commit write through that name."""
    UI = "mods/foreman-ui"

    def test_a_ui_change_in_the_old_folder_needs_a_ui_version_and_is_bumped_there(self):
        put(self.repo, self.UI + "/hooks/a.tsx", "b\n")
        sh(self.repo, "commit", "-qam", "ui change")
        r = self.rel("9.9.9", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--ui", r.stderr + r.stdout)
        self.rel("9.9.9", "--resume", "--ui", "0.2.0")
        self.assertEqual(read_json(os.path.join(self.repo, self.UI, ".claude-plugin/plugin.json"))["version"], "0.2.0")
        self.assertEqual(self.subject(), "Foreman 9.9.9")
        self.assertEqual(sh(self.repo, "status", "--porcelain"), "")


class Release(ReleaseCase):
    def test_a_release_refuses_while_the_factorys_review_is_older_than_the_code(self):  # T-15897
        from sampo import release
        self.assertEqual(release.stale_review(self.repo), "", "a repo with no Factory record is not asked")
        for rel in ("plugin/bin/sampo", "plugin/cards/_lib/panelkit.py", "plugin/lib/fmguard.py", "plugin/lib/sampo/pr.py",
                    "plugin/lib/sampo/factory/api.py", "plugin/web/factory/index.html"):
            put(self.repo, rel, "one\n")

        def commit(rel, text):
            put(self.repo, rel, text)
            sh(self.repo, "add", "-A")
            sh(self.repo, "commit", "-qm", rel)
            return release.stale_review(self.repo)

        def named(said):
            return re.search(r"the code is ([0-9a-f]{64})", said).group(1)

        record = "# Review\n\nCode id: %s\n\n## Re-stamps\n"
        said = commit("docs/factory-security.md", "# Review\n\nHub code id: %s\n" % ("a" * 64))
        self.assertIn("names no code id", said)
        self.assertEqual(commit("docs/factory-security.md", record % named(said)), "")
        put(self.repo, "plugin/lib/sampo/__pycache__/pr.pyc", "bytecode in the checkout is no part of HEAD\n")
        self.assertEqual(release.stale_review(self.repo), "")
        os.remove(os.path.join(self.repo, "plugin/lib/sampo/__pycache__/pr.pyc"))
        self.assertEqual(commit("docs/other.md", "x\n"), "", "a file outside the id")
        old, said = named(said), commit("plugin/lib/sampo/pr.py", "two\n")
        self.assertIn(f"it names {old[:12]}", said)
        # an id worked out before another merge and committed after it is as wrong as an old one
        self.assertIn("is not of this code", commit("docs/factory-security.md", record % ("b" * 64)))
        r = self.rel("1.1.0", "--no-check", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("is not of this code", r.stdout + r.stderr)
        self.assertEqual(read_json(os.path.join(self.repo, "plugin/.claude-plugin/plugin.json"))["version"], "1.0.0")
        self.assertEqual(commit("docs/factory-security.md", record % named(said)), "")
        # a release stopped after its first steps, then resumed on a later commit, is asked again
        commit(".claude-plugin/marketplace.json", "{broken")  # step 3 can't bump it
        self.assertIn("bump", self.rel("1.1.0", "--no-check", check=False).stdout)
        commit(".claude-plugin/marketplace.json", json.dumps(self.market))
        commit("plugin/lib/sampo/pr.py", "three\n")
        self.assertIn("is not of this code", self.rel("1.1.0", "--resume", check=False).stderr)
        # a merge that lands during the steps before the commit: asked again under the trunk lock
        head = self.subject()
        ctx = {"root": self.repo, "version": "1.1.0", "ui": None, "p": c.find_project(self.repo), "state": {}}
        with self.assertRaisesRegex(UsageError, "is not of this code"):
            release._commit(ctx)
        self.assertEqual(self.subject(), head)
        # a link out of the tree is a refusal, not a traceback
        os.symlink("/nonexistent/x.py", os.path.join(self.repo, "plugin/lib/sampo/away.py"))
        self.assertIn("can't be compared", commit("docs/other.md", "y\n"))

    def test_dry_run_lists_every_step_and_changes_nothing(self):
        out = self.rel("9.9.9", "--dry-run").stdout
        for name in ("tree", "check", "bump", "changelog", "commit", "release-check", "canary", "push", "round"):
            self.assertIn(name, out)
        # T-1199: the canary is never fatal, so it never holds the push: it runs last
        self.assertLess(out.index("push:"), out.index("canary:"))
        self.assertLess(out.index("round:"), out.index("canary:"))
        self.assertEqual(sh(self.repo, "status", "--porcelain"), "")
        self.assertEqual(read_json(os.path.join(self.repo, "plugin/.claude-plugin/plugin.json"))["version"], "1.0.0")

    def test_a_run_stopped_after_step_two_resumes_at_step_three(self):
        mk = os.path.join(self.repo, ".claude-plugin/marketplace.json")
        put(self.repo, ".claude-plugin/marketplace.json", "{broken")  # step 3 can't bump it
        sh(self.repo, "commit", "-qam", "break it")
        r = self.rel("9.9.9", "--no-check", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("bump", r.stderr + r.stdout)
        self.assertEqual(self.subject(), "break it")
        put(self.repo, ".claude-plugin/marketplace.json", json.dumps(self.market))
        sh(self.repo, "commit", "-qam", "fix it")
        self.assertNotEqual(self.rel("8.0.0", "--resume", check=False).returncode, 0, "another version")
        out = self.rel("9.9.9", "--resume").stdout
        self.assertIn("resuming at step 3", out)
        self.assertEqual(self.subject(), "Foreman 9.9.9")
        self.assertEqual(read_json(mk)["plugins"][0]["version"], "9.9.9")
        self.assertEqual(read_json(mk)["plugins"][1]["version"], "0.1.0", "the UI didn't change")
        design = os.path.join(self.repo, "plugins/sampo-design/.claude-plugin/plugin.json")  # T-1652: its skills
        self.assertEqual((read_json(mk)["plugins"][2]["version"], read_json(design)["version"]), ("9.9.9", "9.9.9"))
        self.assertEqual(sh(self.repo, "status", "--porcelain", "--", "plugins"), "", "committed with the release")
        self.assertIn("## 9.9.9 — ", read_text(os.path.join(self.repo, "CHANGELOG.md")))
        self.assertIn("round-1", sh(self.repo, "tag", "--list"))
        self.assertIn("already released", self.rel("9.9.9", "--resume").stdout)

    def test_a_resume_keeps_the_first_runs_flags(self):
        put(self.repo, self.UI + "/hooks/a.tsx", "b\n")
        sh(self.repo, "commit", "-qam", "ui change")
        r = self.rel("9.9.9", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--ui", r.stderr + r.stdout)
        self.rel("9.9.9", "--resume", "--ui", "0.2.0")
        mk = read_json(os.path.join(self.repo, ".claude-plugin/marketplace.json"))
        self.assertEqual(mk["plugins"][1]["version"], "0.2.0")
        self.assertEqual(read_json(os.path.join(self.repo, self.UI, ".claude-plugin/plugin.json"))["version"], "0.2.0")

    def test_a_ui_version_that_isnt_semver_is_refused(self):
        r = self.rel("9.9.9", "--ui", "0.2", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(sh(self.repo, "status", "--porcelain"), "")

    def test_the_first_runs_ui_is_reused_on_resume(self):
        self.rel("9.9.9", "--ui", "0.2.0", "--no-check")
        state = read_json(os.path.join(c.find_project(self.repo).dir, "release.json"))
        self.assertEqual((state["ui"], state["no_check"]), ("0.2.0", True))
        self.assertEqual(sorted(state["skipped"]), ["canary", "check", "release-check"])
        self.assertNotIn("check", state["done"])

    def test_push_without_the_publish_grant_refuses_before_any_change(self):
        r = self.rel("9.9.9", "--push", check=False)
        self.assertNotEqual(r.returncode, 0)
        out = r.stderr + r.stdout
        self.assertIn("fm ask ID publish", out)  # T-1322: both ways, the ask first
        self.assertIn("fm task set ID --allow publish", out)
        self.assertLess(out.index("fm ask ID publish"), out.index("--allow publish"))
        self.assertEqual(sh(self.repo, "status", "--porcelain"), "")
        self.assertEqual(self.subject(), "Foreman 1.0.0")

    def test_skipped_gates_cannot_push(self):
        self.origin()
        self.tid(grant=True)
        r = self.rel("9.9.9", "--push", "--no-check", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("skipped", r.stderr + r.stdout)
        self.assertEqual(self.subject(), "Foreman 1.0.0")

    def test_push_with_the_grant_merges_into_origin_main_and_spends_it(self):
        origin = self.origin()
        tid = self.tid(grant=True)
        self.rel("9.9.9", "--push")
        self.assertEqual(sh(origin, "log", "-1", "--format=%s", "main").strip(), "Foreman 9.9.9")
        self.assertEqual(sh(origin, "log", "-1", "--format=%p", "main").count(" "), 1, "a --no-ff merge")
        p = c.find_project(self.repo)
        self.assertNotIn("publish", c.find_brief(p, tid).meta.get("allow") or [])
        self.assertIn("grant_spent", read_text(os.path.join(p.dir, "ledger.jsonl")))
        self.assertEqual(sh(self.repo, "branch", "--show-current").strip(), "work")

    def fail_once(self, verb):
        d = os.path.join(self.tmp, "failonce")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, verb), "w").close()
        self.env["STUB_FAIL_ONCE"] = d

    def test_a_later_push_merges_the_release_commit_not_later_work(self):
        origin = self.origin()
        self.rel("9.9.9")
        put(self.repo, "later.txt", "x\n")
        sh(self.repo, "add", "later.txt")
        sh(self.repo, "commit", "-qm", "later, never gated")
        self.tid(grant=True)
        self.rel("9.9.9", "--push")
        self.assertNotIn("later, never gated", sh(origin, "log", "--format=%s", "main"))
        self.assertEqual(sh(origin, "log", "-1", "--format=%s", "main").strip(), "Foreman 9.9.9")

    def test_a_failed_gate_resumes_at_that_gate_and_a_plain_rerun_resumes_too(self):
        self.fail_once("check")
        self.assertNotEqual(self.rel("9.9.9", check=False).returncode, 0)
        self.assertEqual(self.subject(), "Foreman 1.0.0")
        self.assertIn("resuming at step 2", self.rel("9.9.9", "--resume").stdout)
        self.assertEqual(self.subject(), "Foreman 9.9.9")
        self.rel("--abandon")
        self.fail_once("release-check")  # stopped after the bump and commit
        self.assertNotEqual(self.rel("9.9.10", check=False).returncode, 0)
        self.assertIn("resuming at step 6", self.rel("9.9.10").stdout)  # not "9.9.10 isn't newer than 9.9.10"

    def test_stubbed_gates_never_push_to_a_real_remote(self):
        self.origin()
        sh(self.repo, "remote", "set-url", "origin", "https://example.invalid/foreman.git")
        self.tid(grant=True)
        r = self.rel("9.9.9", "--push", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("FOREMAN_RELEASE_FM", r.stderr + r.stdout)
        self.assertEqual(self.subject(), "Foreman 1.0.0")

    def test_a_remote_that_looks_like_an_option_is_refused(self):
        self.tid(grant=True)
        r = self.rel("9.9.9", "--push", "--remote=--upload-pack=touch x", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.subject(), "Foreman 1.0.0")

    def test_abandon_with_dry_run_keeps_the_state_and_a_corrupt_state_can_be_abandoned(self):
        self.fail_once("check")
        self.rel("9.9.9", check=False)
        state = os.path.join(c.find_project(self.repo).dir, "release.json")
        self.rel("--abandon", "--dry-run")
        self.assertTrue(os.path.isfile(state))
        put(os.path.dirname(state), "release.json", "{torn")
        self.assertIn("abandon", self.rel("9.9.9", check=False).stderr)  # a clear error, not a traceback
        self.rel("--abandon")
        self.assertFalse(os.path.isfile(state))

    def test_json_null_is_a_corrupt_checkpoint_and_only_explicit_abandon_forgets_it(self):
        folder = c.find_project(self.repo).dir
        state = os.path.join(folder, "release.json")
        put(folder, "release.json", "null\n")
        blocked = self.rel("9.9.9", "--dry-run", check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("--abandon", blocked.stderr)
        self.assertIn("(unreadable)", self.rel("--abandon", "--dry-run").stdout)
        self.assertEqual(read_text(state), "null\n")
        self.assertIn("abandoned", self.rel("--abandon").stdout)
        self.assertFalse(os.path.lexists(state))
        self.assertIn("no release", self.rel("--abandon").stdout)

    def test_abandon_refuses_an_io_failure_or_an_unexpected_checkpoint_type(self):
        from types import SimpleNamespace
        from sampo import cli, release
        project = c.find_project(self.repo)
        path = os.path.join(project.dir, "release.json")
        args = SimpleNamespace(abandon=True, dry_run=False)
        os.mkdir(path)
        with self.assertRaisesRegex(cli.UsageError, "release.json"):
            release.run(project, args)
        self.assertTrue(os.path.isdir(path))
        os.rmdir(path)
        put(project.dir, "release.json", '{"version": "1.2.3"}')
        with mock.patch.object(release, "_json", side_effect=PermissionError("busy")), \
                self.assertRaisesRegex(cli.UsageError, "release.json"):
            release.run(project, args)
        self.assertEqual(read_json(path), {"version": "1.2.3"})

    def test_abandon_keeps_a_checkpoint_that_replaced_the_one_read(self):
        from types import SimpleNamespace
        from sampo import cli, release
        project = c.find_project(self.repo)
        path = os.path.join(project.dir, "release.json")
        put(project.dir, "release.json", '{"version": "1.2.3"}')

        def replace(file):
            original = read_json(file)
            put(project.dir, "next.json", '{"version": "1.2.4"}')
            os.replace(os.path.join(project.dir, "next.json"), file)
            return original

        with mock.patch.object(release, "_json", replace), self.assertRaisesRegex(cli.UsageError, "changed"):
            release.run(project, SimpleNamespace(abandon=True, dry_run=False))
        self.assertEqual(read_json(path), {"version": "1.2.4"})

    def test_the_commit_takes_only_the_release_files(self):
        self.fail_once("check")
        self.rel("9.9.9", check=False)  # stopped at step 2: the tree step, done, isn't rerun on resume
        put(self.repo, "staged.txt", "x\n")
        sh(self.repo, "add", "staged.txt")
        self.rel("9.9.9", "--resume")
        self.assertEqual(self.subject(), "Foreman 9.9.9")
        self.assertNotIn("staged.txt", sh(self.repo, "show", "--name-only", "--format=", "HEAD"))

    def test_a_release_without_push_can_be_pushed_later_and_only_pushes(self):
        origin = self.origin()
        self.rel("9.9.9")
        self.assertNotIn("Foreman 9.9.9", sh(origin, "log", "-3", "--format=%s", "main"))
        self.assertIn("already released", self.rel("9.9.9", "--resume").stdout, "no push asked, none left to do")
        self.tid(grant=True)
        out = self.rel("9.9.9", "--push").stdout
        self.assertNotIn("step 3/", out)
        self.assertIn("step 7/9 push", out)
        self.assertEqual(sh(origin, "log", "-1", "--format=%s", "main").strip(), "Foreman 9.9.9")
        self.assertEqual(sh(self.repo, "tag", "--list").split().count("round-1"), 1, "no second round")

    def canary_report(self, v):
        """The detached canary's report once it has finished."""
        path = os.path.join(c.find_project(self.repo).dir, "logs", f"canary-{v}.txt")
        for _ in range(100):
            if os.path.isfile(path) and "canary done" in read_text(path):
                return read_text(path)
            time.sleep(0.2)
        self.fail("the canary never finished")

    def test_the_canary_runs_detached_and_its_failure_lands_in_the_inbox_and_the_notify_hook(self):
        note = os.path.join(self.tmp, "note.txt")
        self.fm("notify", f'echo "$1" > {note}')
        self.env.update(STUB_SLEEP="3", STUB_FAIL="1", FOREMAN_NO_BACKGROUND="")  # detached for real; waited on below
        out = self.rel("9.9.9").stdout  # returns before the 3 s sentinel ends: the status below finds it unfinished
        self.assertIn("canary-9.9.9.txt", out)
        self.assertIn("--canary-status", out)
        self.assertNotIn("canary done", self.rel("--canary-status").stdout)
        report = self.canary_report("9.9.9")
        self.assertIn("app: 1 proof fails now", report)
        titles = [b.title for b in c.load_briefs(c.find_project(self.repo))]
        self.assertTrue(any("canary" in t.lower() and "app" in t for t in titles), titles)
        for _ in range(50):
            if os.path.isfile(note):
                break
            time.sleep(0.2)
        self.assertIn("app", read_text(note))
        self.assertIn("app: 1 proof fails now", self.rel("--canary-status").stdout)

    def test_canary_status_without_a_run_says_so(self):
        self.assertIn("no canary", self.rel("--canary-status").stdout)

    def test_the_canary_runs_for_real_and_is_never_fatal(self):
        self.rel("9.9.9")
        report = self.canary_report("9.9.9")
        self.assertIn("canary: fm sentinel in 1 project", report)
        self.assertIn("app: 1 proof fails now", report)
        put(self.tmp, "gone", "")
        self.env["STUB_ROOT"] = os.path.join(self.tmp, "no-such-dir")  # sentinel can't start there: OSError
        sh(self.repo, "checkout", "-q", "-b", "second")
        put(self.repo, "CHANGELOG.md", read_text(os.path.join(self.repo, "CHANGELOG.md")).replace("## Unreleased", "## Unreleased\n- more", 1))
        sh(self.repo, "commit", "-qam", "more")
        self.rel("9.9.10")
        self.assertIn("couldn't run", self.canary_report("9.9.10"))

    def test_the_canary_runs_sentinels_side_by_side_and_reports_in_project_order(self):
        log = os.path.join(self.tmp, "sentinels.log")
        self.env.update(STUB_N="4", STUB_LOG=log)
        self.rel("9.9.9")
        out = self.canary_report("9.9.9")
        self.assertGreaterEqual(read_text(log).split("end")[0].count("start"), 2, "two sentinels ran at once")
        lines = [ln.strip() for ln in out.splitlines() if ": 1 proof fails now" in ln]
        self.assertEqual([ln.split(":")[0][2:] for ln in lines], ["app0", "app1", "app2", "app3"])

    def test_an_unfinished_release_of_another_version_blocks_a_new_one_until_abandoned(self):
        put(self.repo, "CHANGELOG.md", "# Changelog\n")  # step 4 fails with the bump already written
        sh(self.repo, "commit", "-qam", "break it")
        self.assertNotEqual(self.rel("9.9.9", check=False).returncode, 0)
        r = self.rel("9.9.10", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("9.9.9", r.stderr)
        self.assertIn("--abandon", r.stderr)
        self.rel("--abandon")
        sh(self.repo, "checkout", "--", ".")
        put(self.repo, "CHANGELOG.md", "# Changelog\n\n## Unreleased\n- a thing\n")
        sh(self.repo, "commit", "-qam", "fix it")
        self.rel("9.9.10")
        self.assertEqual(self.subject(), "Foreman 9.9.10")

    def test_a_plugin_json_version_that_isnt_numeric_is_a_clear_error(self):
        put(self.repo, "plugin/.claude-plugin/plugin.json", '{"name": "foreman", "version": "1.x"}\n')
        sh(self.repo, "commit", "-qam", "odd")
        r = self.rel("9.9.9", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("MAJOR.MINOR.PATCH", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_outside_foremans_own_repo_it_takes_the_any_repo_ritual(self):  # T-2390: no longer a refusal
        os.remove(os.path.join(self.repo, "plugin/.claude-plugin/plugin.json"))
        r = self.rel("9.9.9", "--dry-run", check=False)
        self.assertNotIn("Foreman's own repo", r.stderr)
        self.assertIn("no manifest carries a version", r.stderr)  # this stub repo has none of the generic manifests


class AnyRepo(ForemanTestCase):
    """T-2390 (Mission 7, #10): fm release VERSION in a repo that isn't Foreman's: tree, check, bump the one manifest,
    changelog, fm prove --release, commit, local tag, and --push only behind that repo's task's publish grant."""
    replayed = True

    def setUp(self):
        super().setUp()
        self.env = stub_env(self.tmp, self.repo)

    def repo_with(self, files):
        for rel, text in files.items():
            put(self.repo, rel, text)
        put(self.repo, "CHANGELOG.md", "# Changelog\n\n## Unreleased\n- a thing\n")
        self.fm("init")
        stub_corpus_replay(self.repo)
        sh(self.repo, "add", ".")
        sh(self.repo, "commit", "-qm", "start")

    def rel(self, *a, check=True, env=None):
        return self.fm("release", *a, check=check, env=dict(self.env, **(env or {})))

    def task(self, grant=False):
        out = self.fm("task", "new", "ship", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                      "--focus", "--json").stdout
        t = json.JSONDecoder().raw_decode(out)[0]["id"]  # --focus prints a second object
        if grant:
            p = c.find_project(self.repo)
            b = c.find_brief(p, t)
            b.meta["allow"] = ["publish"]
            c.save_brief(p, b)
        return t

    def test_any_repo_python_release_bumps_tags_and_a_red_proof_stops_before_the_commit(self):
        self.repo_with({"pyproject.toml": '[project]\nname = "x"\nversion = "0.1.0"\n'})
        dry = self.rel("0.2.0", "--dry-run")
        for step in ("bump", "changelog", "prove", "commit", "tag"):
            self.assertIn(step, dry.stdout)
        self.assertIn('version = "0.1.0"', read_text(os.path.join(self.repo, "pyproject.toml")))  # dry: nothing changed
        fail = os.path.join(self.tmp, "failonce")
        os.makedirs(fail)
        open(os.path.join(fail, "prove"), "w").close()
        r = self.rel("0.2.0", check=False, env={"STUB_FAIL_ONCE": fail})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("prove", r.stderr + r.stdout)
        self.assertEqual(sh(self.repo, "log", "-1", "--format=%s").strip(), "start")  # stopped before the commit
        self.rel("0.2.0", "--resume")
        self.assertEqual(sh(self.repo, "log", "-1", "--format=%s").strip(), "Release 0.2.0")
        self.assertIn('version = "0.2.0"', read_text(os.path.join(self.repo, "pyproject.toml")))
        self.assertRegex(read_text(os.path.join(self.repo, "CHANGELOG.md")), r"## Unreleased\n\n## 0\.2\.0 — ")
        self.assertEqual(sh(self.repo, "cat-file", "-t", "v0.2.0").strip(), "tag")  # annotated
        self.assertEqual(sh(self.repo, "status", "--porcelain").strip(), "")

    def test_any_repo_npm_release_and_no_manifest_names_what_it_looked_at(self):
        self.repo_with({"package.json": '{\n  "name": "y",\n  "version": "1.4.0"\n}\n'})
        self.rel("1.5.0")
        self.assertIn('"version": "1.5.0"', read_text(os.path.join(self.repo, "package.json")))
        os.remove(os.path.join(self.repo, "package.json"))
        sh(self.repo, "commit", "-qam", "drop the manifest")
        r = self.rel("1.6.0", check=False)
        self.assertNotEqual(r.returncode, 0)
        for name in ("pyproject.toml", "package.json", "Cargo.toml", "gemspec", "VERSION"):
            self.assertIn(name, r.stderr + r.stdout)

    def test_any_repo_push_needs_this_repos_publish_grant_and_spends_it(self):
        self.repo_with({"pyproject.toml": '[project]\nname = "x"\nversion = "0.1.0"\n'})
        origin = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", origin], check=True)
        sh(self.repo, "remote", "add", "origin", origin)
        self.task()
        r = self.rel("0.2.0", "--push")
        self.assertIn("publish grant", r.stdout)  # named for the final report
        self.assertEqual(sh(self.repo, "cat-file", "-t", "v0.2.0").strip(), "tag")  # the local steps ran
        self.assertEqual(subprocess.run(["git", "-C", origin, "tag"], capture_output=True, text=True).stdout, "")
        t = self.task(grant=True)
        self.rel("0.2.0", "--push")
        self.assertIn("v0.2.0", subprocess.run(["git", "-C", origin, "tag"], capture_output=True, text=True).stdout)
        p = c.find_project(self.repo)
        self.assertNotIn("publish", c.find_brief(p, t).meta.get("allow") or [])  # spent

    def test_any_repo_push_is_held_while_ship_is_paused_and_resumes(self):
        """T-11038: another repo's release --push is a push too: nothing leaves and the grant is kept until pause off."""
        self.repo_with({"pyproject.toml": '[project]\nname = "x"\nversion = "0.1.0"\n'})
        origin = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", origin], check=True)
        sh(self.repo, "remote", "add", "origin", origin)
        t = self.task(grant=True)
        self.fm("ship", "pause", "on", "--why", "the user: pause the pushes to github")
        r = self.rel("0.2.0", "--push", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("paused", r.stderr + r.stdout)
        self.assertEqual(subprocess.run(["git", "-C", origin, "tag"], capture_output=True, text=True).stdout, "")
        p = c.find_project(self.repo)
        self.assertIn("publish", c.find_brief(p, t).meta.get("allow") or [])  # not spent
        self.fm("ship", "pause", "off")
        self.rel("0.2.0", "--resume", "--push")
        self.assertIn("v0.2.0", subprocess.run(["git", "-C", origin, "tag"], capture_output=True, text=True).stdout)

    def test_any_repo_skill_runs_fm_release_for_any_repo(self):
        text = read_text(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "release",
                                      "SKILL.md"))
        any_part = text.split("## Foreman's own repo")[0]
        self.assertIn("sampo release VERSION", any_part)
        self.assertIn("--push", any_part)


class LandAfterShips(ReleaseCase):
    """T-2598: fm ship lands each commit on main as a cherry-pick, so by release time the branch and main share content
    but not history, and the --no-ff merge conflicts; 1.2.51 had to be landed by hand."""

    def shipped(self, origin, files, msg):  # what fm ship does: the same change as a new commit on origin's main
        clone = os.path.join(self.tmp, "clone")
        if not os.path.isdir(clone):
            subprocess.run(["git", "clone", "-q", origin, clone], check=True)
        sh(clone, "pull", "-q", "origin", "main")
        for path, text in files.items():
            put(clone, path, text)
        sh(clone, "add", "-A")
        sh(clone, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg)
        sh(clone, "push", "-q", "origin", "HEAD:main")

    def setup_ci(self):
        put(self.repo, ".github/workflows/test.yml", "on:\n  push:\n    paths-ignore:\n      - site/genesis/**\n")
        sh(self.repo, "add", ".")
        sh(self.repo, "commit", "-qm", "ci")
        origin = self.origin()
        put(self.repo, "a.txt", "one\n")
        sh(self.repo, "add", "a.txt")
        sh(self.repo, "commit", "-qm", "T-1: one")
        return origin

    def test_a_main_fed_by_cherry_picks_still_takes_the_release_and_the_branch_follows(self):
        origin = self.setup_ci()
        self.shipped(origin, {"a.txt": "one\n", "site/genesis/genesis.json": '{"tower": 2}\n'}, "T-1: one (shipped)")
        put(self.repo, "a.txt", "two\n")
        sh(self.repo, "add", "a.txt")
        sh(self.repo, "commit", "-qm", "T-2: two")
        self.tid(grant=True)
        r = self.rel("9.9.9", "--push", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(origin, "show", "main:a.txt"), "two\n")
        self.assertEqual(sh(origin, "show", "main:site/genesis/genesis.json"), '{"tower": 2}\n', "main's data kept")
        self.assertEqual(sh(origin, "log", "-1", "--format=%s", "main").strip(), "Foreman 9.9.9")
        self.assertEqual(sh(self.repo, "rev-parse", "HEAD").strip(), sh(origin, "rev-parse", "main").strip(),
                         "the branch fast-forwards to the landed release")

    def test_a_change_main_has_and_the_branch_never_had_still_refuses(self):
        origin = self.setup_ci()
        self.shipped(origin, {"a.txt": "three\n"}, "someone else's change")
        before = sh(origin, "rev-parse", "main").strip()
        self.tid(grant=True)
        r = self.rel("9.9.9", "--push", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a.txt", r.stdout + r.stderr)
        self.assertEqual(sh(origin, "rev-parse", "main").strip(), before)

    def test_an_abandoned_release_already_committed_continues(self):
        origin = self.origin()
        self.rel("9.9.9")
        self.rel("--abandon")
        self.tid(grant=True)
        r = self.rel("9.9.9", "--push", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(origin, "log", "-1", "--format=%s", "main").strip(), "Foreman 9.9.9")


class PushHoldBase(ForemanTestCase):
    """T-4805: the repo, origin and task a push hold is judged in; no tests of its own (PushHold and PushHoldTiming)."""
    CASES = "plugin/tests/fixtures/guard_cases.jsonl"
    ALLOW = "plugin/tests/fixtures/guard_allow.jsonl"

    def setUp(self):
        super().setUp()
        self.fm("init")
        put(self.repo, "plugin/lib/fmguard.py", "x = 1\n")
        put(self.repo, self.CASES, '{"id": "c1", "cmd": "rm -rf ~", "cwd": ".", "should": "block"}\n')
        put(self.repo, self.ALLOW, '{"id": "a1", "cmd": "ls", "cwd": ".", "should": "allow"}\n')
        put(self.repo, "CHANGELOG.md", "# Changelog\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", "base")
        self.origin = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.origin], check=True)
        sh(self.repo, "remote", "add", "origin", self.origin)
        sh(self.repo, "push", "-q", "origin", "HEAD:main")
        sh(self.repo, "checkout", "-q", "-b", "work")
        self.p = c.find_project(self.repo)
        self.tid = json.loads(self.fm("task", "new", "ship", "--type", "FEATURE", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", self.tid, "add", "ship it")
        self.fm("task", "ac", self.tid, "add", "shipped", "--verify", "true")
        self.fm("focus", self.tid)
        b = c.find_brief(self.p, self.tid)
        b.meta["allow"] = ["publish"]
        c.save_brief(self.p, b)

    def commit(self, files, msg):
        for rel, text in files.items():
            put(self.repo, rel, text)
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", msg)
        return sh(self.repo, "rev-parse", "HEAD").strip()

    def hold(self, shas, gate=None):
        """release._push_hold over these commits with the guard judge faked to agree (a plain pass); (the commits the
        gate was called for, once each in call order, the refusal text or '')."""
        from unittest import mock

        from sampo import cli, release, selfgate
        seen = []
        real = gate or selfgate.gate

        def counted(p, b, main, ref, files, *a, **kw):
            seen.append(ref)
            return real(p, b, main, ref, files, *a, **kw)
        b = c.find_brief(self.p, self.tid)
        with mock.patch.object(selfgate, "_verdicts", lambda tree, cmds, limit=600: ["allow" if cmd == "ls" else "destructive" for cmd, _ in cmds]), \
                mock.patch.object(selfgate, "_bench", lambda t: ({"Stop": {"p95": 100.0, "budget": 500}}, {"SessionStart": 2000})), \
                mock.patch.object(selfgate, "_corpus", lambda: []), mock.patch.object(selfgate, "gate", counted):
            try:
                release._push_hold(self.p, b, self.repo, shas, "fm ship")
                return list(dict.fromkeys(seen)), ""  # T-6048: the range's timing gate calls the last commit again
            except cli.UsageError as e:
                return list(dict.fromkeys(seen)), str(e)


class PushHoldTiming(PushHoldBase):
    """T-6048: the push hold judges each direct commit without the hook timing bench and times their range once on the last
    commit's tree; a range that holds is timed commit by commit to name the one that slowed a hook."""
    SLOW = "hook Stop p95 100 -> 900 ms (+800%)"

    def timed(self, shas, slow_marker="SLOW", due=True):
        """(the benches run, why, the self_change_passed shas in the ledger at the range's bench): release._push_hold over
        shas with _paired counted; a tree holding slow_marker the base lacks is the slow one; due False makes the saved
        hook map say no changed file is one a hook loads."""
        from unittest import mock

        from sampo import selfgate
        runs = []

        def paired(base, new, cache=None, excused=None):
            def has(tree):
                with open(os.path.join(tree, "lib", "fmguard.py"), encoding="utf-8") as f:
                    return slow_marker in f.read()
            runs.append(len([e for e in c.ledger_events(self.p, ("self_change_passed",))]))
            return ({"Stop": self.SLOW} if has(new) and not has(base) else {}), {}, {}
        patches = [mock.patch.object(selfgate, "_paired", paired)]
        if not due:
            patches.append(mock.patch.object(selfgate, "cached_hook_map", lambda p, main, base: {"Stop": ["plugin/lib/sampo/core.py"]}))
        for pt in patches:
            pt.start()
        try:
            seen, why = self.hold(shas)
        finally:
            for pt in patches:
                pt.stop()
        return runs, why

    def passed(self):
        return sorted(e["data"]["sha"] for e in c.ledger_events(self.p, ("self_change_passed",)))

    def test_n_direct_commits_run_one_timing_bench_not_n(self):
        shas = [self.commit({"plugin/lib/fmguard.py": f"x = {i + 2}\n"}, f"commit {i}") for i in range(4)]
        runs, why = self.timed(shas)
        self.assertEqual((len(runs), why), (1, ""), "one bench for the four commits")
        self.assertEqual(runs, [0], "no commit's pass was recorded before the range's timing passed")
        self.assertEqual(self.passed(), sorted(shas), "each is recorded after it")

    def test_a_slower_hook_in_one_commit_holds_the_push_and_the_fallback_names_it(self):
        a = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "fast one")
        slow = self.commit({"plugin/lib/fmguard.py": "x = 3  # SLOW\n"}, "slows a hook")
        z = self.commit({"plugin/lib/other.py": "y = 1\n"}, "fast two")
        runs, why = self.timed([a, slow, z])
        self.assertEqual(len(runs), 1 + 3, "the range's bench, then each commit's own")
        self.assertEqual(runs[0], 0, "nothing recorded before the range's timing")
        self.assertIn(slow[:8], why)
        self.assertNotIn(a[:8], why)
        self.assertNotIn(z[:8], why)
        self.assertIn("hook Stop", why)
        self.assertEqual(self.passed(), sorted([a, z]), "the slow one is never recorded as passed")

    def test_a_slower_hook_in_the_first_of_several_is_still_held(self):
        slow = self.commit({"plugin/lib/fmguard.py": "x = 3  # SLOW\n"}, "slows a hook")
        later = [self.commit({"plugin/lib/other.py": f"y = {i}\n"}, f"later {i}") for i in range(3)]
        runs, why = self.timed([slow] + later)
        self.assertIn(slow[:8], why)
        self.assertEqual(self.passed(), sorted(later))

    def test_a_range_no_hook_loads_runs_no_bench_and_records_the_passes(self):
        shas = [self.commit({"plugin/lib/sampo/unused.py": f"y = {i}\n"}, f"commit {i}") for i in range(3)]
        runs, why = self.timed(shas, due=False)
        self.assertEqual((runs, why), ([], ""))
        self.assertEqual(self.passed(), sorted(shas))

    def test_a_range_of_docs_and_tests_only_changes_runs_no_bench(self):
        """Only a judged file is a direct commit's concern; nothing here is benched or judged."""
        shas = [self.commit({"docs/note.md": f"{i}\n", "plugin/tests/t.py": f"{i}\n"}, f"commit {i}") for i in range(3)]
        runs, why = self.timed(shas)
        self.assertEqual((runs, why, self.passed()), ([], "", []))

    def test_a_standing_yes_that_passes_the_timing_rows_is_recorded_as_standing(self):
        """The range timing passed only through the standing yes: each commit's record is revocable, not a plain pass."""
        from sampo import selfgate
        c.update_meta(self.p, standing={"core": {"at": c.now(), "task": self.tid, "why": "test"}})
        shas = [self.commit({"plugin/lib/fmguard.py": "x = 3  # SLOW\n"}, "slows a hook"),
                self.commit({"plugin/lib/other.py": "y = 1\n"}, "fast")]
        runs, why = self.timed(shas)
        self.assertEqual(why, "")
        keys = {e["data"]["sha"]: e["data"]["key"] for e in c.ledger_events(self.p, ("self_change_passed",))}
        self.assertEqual(set(keys), set(shas))
        self.assertTrue(all(k == selfgate.gate_key() + ":standing" for k in keys.values()), keys)

    def test_a_pass_on_its_own_yes_and_the_standing_yes_needs_both(self):
        """T-15175: the user's yes passed this commit and the standing yes the range's timing: either one ended, it is judged again."""
        from sampo import selfgate
        standing = {"core": {"at": c.now(), "task": self.tid, "why": "test"}}
        c.update_meta(self.p, standing=standing)
        both = self.commit({"plugin/lib/fmguard.py": "x = 3  # SLOW\n"}, "slows a hook")
        plain = self.commit({"plugin/lib/other.py": "y = 1\n"}, "fast")
        with mock.patch.object(selfgate, "approved", lambda p, b, sha, **kw: sha == both):
            self.assertEqual(self.timed([both, plain])[1], "")
        self.assertEqual(selfgate.passed(self.p, [both, plain]), {both, plain})
        c.update_meta(self.p, standing={})
        self.assertEqual(selfgate.passed(self.p, [both, plain]), set(), "the standing yes ended")
        c.update_meta(self.p, standing=standing)
        self.assertEqual(selfgate.passed(self.p, [both, plain]), {both, plain})
        c.log_event(self.p, "grant_withdrawn", task=self.tid, data={"allow": ["core"]})
        self.assertEqual(selfgate.passed(self.p, [both, plain]), {plain}, "its own yes was taken back")

    def test_commits_that_are_not_one_chain_are_timed_each(self):
        """The range needs a last commit that holds every other; two branches are timed commit by commit, as before."""
        base = sh(self.repo, "rev-parse", "HEAD").strip()
        left = self.commit({"plugin/lib/other.py": "y = 1\n"}, "left")
        sh(self.repo, "checkout", "-q", "-b", "side", base)
        right = self.commit({"plugin/lib/third.py": "z = 1\n"}, "right")
        sh(self.repo, "checkout", "-q", "work")
        runs, why = self.timed([left, right])
        self.assertEqual((len(runs), why), (2, ""))
        self.assertEqual(self.passed(), sorted([left, right]))

    def test_one_direct_commit_is_judged_and_timed_once_as_before(self):
        sha = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "one")
        runs, why = self.timed([sha])
        self.assertEqual((len(runs), why, self.passed()), (1, "", [sha]))


class PushHold(PushHoldBase):
    """T-4805: fm release --push merges the release onto origin main; a commit made straight on the trunk in what it
    merges is judged by the self-change gate against its parent first, as fm ship's is."""

    def push(self):
        """(refusal text or '', guard replays): release._push in this process, the judge faked as test_lanes does."""
        from unittest import mock

        from sampo import cli, release, selfgate
        seen = []

        def verdicts(tree, cmds, limit=600):
            seen.append(tree)
            return ["allow" if cmd == "ls" or (len(seen) % 2 == 0 and cmd.startswith("rm")) else "destructive"
                    for cmd, _ in cmds]
        for name in ("selfgate-base.json", "selfgate-base-push.json"):
            if os.path.exists(os.path.join(self.p.dir, name)):
                os.remove(os.path.join(self.p.dir, name))
        ctx = {"root": self.repo, "version": "9.9.9", "p": self.p, "remote": "origin",
               "state": {"sha": sh(self.repo, "rev-parse", "HEAD").strip()}}
        with mock.patch.object(selfgate, "_verdicts", verdicts), \
                mock.patch.object(selfgate, "_bench", lambda t: ({"Stop": {"p95": 100.0, "budget": 500}}, {"SessionStart": 2000})), \
                mock.patch.object(selfgate, "_corpus", lambda: []):
            try:
                release._push(ctx)
                return "", len(seen)
            except cli.UsageError as e:
                return str(e), len(seen)

    def test_direct_guard_weakening_in_what_release_merges_is_held_before_the_push(self):
        sha = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard")
        self.commit({"CHANGELOG.md": "# Changelog\n\n## 9.9.9\n"}, "Foreman 9.9.9")
        before = sh(self.origin, "rev-parse", "main").strip()
        why, _ = self.push()
        self.assertIn(sha[:8], why)
        self.assertIn("rm -rf ~", why)
        self.assertIn("nothing was pushed", why)
        self.assertEqual(sh(self.origin, "rev-parse", "main").strip(), before, "origin main did not move")
        self.assertIn("publish", c.find_brief(self.p, self.tid).meta.get("allow") or [], "the grant is kept")

    def test_a_release_whose_commits_a_lane_landed_or_touch_no_judged_file_runs_no_gate(self):
        base = sh(self.repo, "rev-parse", "HEAD").strip()
        lane = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "lane work")
        c.log_event(self.p, "lane_landed", task=self.tid, data={"base": base, "tip": lane, "tasks": [self.tid]})
        self.commit({"CHANGELOG.md": "# Changelog\n\n## 9.9.9\n"}, "Foreman 9.9.9")
        why, judged = self.push()
        self.assertEqual((why, judged), ("", 0))
        self.assertEqual(sh(self.origin, "log", "-1", "--format=%s", "main").strip(), "Foreman 9.9.9")

    def test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held(self):
        """T-4805 review: a rename lists only the new path unless git is told --no-renames, so a moved guard judged nothing."""
        before = sh(self.origin, "rev-parse", "main").strip()
        for src, dst in (("plugin/lib/fmguard.py", "docs/old_guard.py"), (self.CASES, "docs/old_cases.jsonl")):
            os.makedirs(os.path.join(self.repo, "docs"), exist_ok=True)
            sh(self.repo, "mv", src, dst)
            sh(self.repo, "commit", "-qm", f"move {src} away")
            sha = sh(self.repo, "rev-parse", "HEAD").strip()
            self.commit({"CHANGELOG.md": f"# Changelog\n\n## {src}\n"}, "Foreman 9.9.9")
            why, _ = self.push()
            self.assertIn(sha[:8], why, src)
            self.assertEqual(sh(self.origin, "rev-parse", "main").strip(), before, "origin main did not move")
            sh(self.repo, "reset", "-q", "--hard", "HEAD~2")

    def test_a_listing_that_fails_or_a_commit_with_no_parent_is_a_hold_never_a_pass(self):
        """T-4805 review: git's failure read as an empty file list (skipped), and a root commit had no parent (skipped)."""
        from unittest import mock

        from sampo import cli, release
        b = c.find_brief(self.p, self.tid)
        root_sha = sh(self.repo, "rev-list", "--max-parents=0", "HEAD").strip()
        with self.assertRaises(cli.UsageError) as got:
            release._push_hold(self.p, b, self.repo, [root_sha], "fm ship")
        self.assertIn(root_sha[:8], str(got.exception))
        sha = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard")
        real = c._git

        def failing(root, *args, **kw):
            if "diff" in args:
                return subprocess.CompletedProcess(args, 128, "", "fatal: bad object")
            return real(root, *args, **kw)
        with mock.patch.object(c, "_git", failing), self.assertRaises(cli.UsageError) as got:
            release._push_hold(self.p, b, self.repo, [sha], "fm ship")
        self.assertIn(sha[:8], str(got.exception))
        self.assertIn("list", str(got.exception))

    def test_a_commit_a_later_ship_left_out_is_still_judged_but_a_picked_one_is_not(self):
        """T-4805 review: --not SHIPPED skipped the commits `fm ship <later commit>` left out, which the release's merge then
        pushes; only a commit whose patch origin main already has is skipped."""
        left = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard")
        later = self.commit({"README.md": "later\n"}, "a later commit")
        sh(self.repo, "update-ref", "refs/foreman/shipped", later)
        self.commit({"CHANGELOG.md": "# Changelog\n\n## 9.9.9\n"}, "Foreman 9.9.9")
        why, _ = self.push()
        self.assertIn(left[:8], why)

    def test_a_commit_whose_patch_origin_main_already_has_under_another_sha_is_not_judged(self):
        sh(self.repo, "checkout", "-q", "-b", "alt", "origin/main")
        self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "picked")
        sh(self.repo, "push", "-q", "origin", "alt:main")
        sh(self.repo, "checkout", "-q", "work")
        self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "the same patch, another sha")
        self.commit({"CHANGELOG.md": "# Changelog\n\n## 9.9.9\n"}, "Foreman 9.9.9")
        why, judged = self.push()
        self.assertEqual((why, judged), ("", 0))

    def test_a_commit_the_gate_passed_is_not_judged_again_until_the_gate_changes(self):
        """T-6031: every ship judged the same direct commits again (66 minutes of hook bench): a pass is a self_change_passed
        record keyed by the sha and the gate's inputs, and a later hold skips it."""
        from unittest import mock

        from sampo import selfgate
        a = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "one")
        z = self.commit({"plugin/lib/fmguard.py": "x = 3\n"}, "two")
        seen, why = self.hold([a, z])
        self.assertEqual((sorted(seen), why), (sorted([a, z]), ""))
        done = [e["data"] for e in c.ledger_events(self.p, ("self_change_passed",))]
        self.assertEqual(sorted(d["sha"] for d in done), sorted([a, z]))
        self.assertEqual({d["key"] for d in done}, {selfgate.gate_key()})
        seen, why = self.hold([a, z])
        self.assertEqual((seen, why), ([], ""), "the second hold judged nothing")
        ran = [e["data"] for e in c.ledger_events(self.p, ("push_hold_judged",))]
        self.assertEqual([(d["judged"], d["skipped"]) for d in ran], [(2, 0), (0, 2)])
        self.assertTrue(all(isinstance(d["seconds"], (int, float)) for d in ran))
        with mock.patch.object(selfgate, "gate_key", lambda: "another gate"):
            seen, why = self.hold([a, z])
        self.assertEqual((sorted(seen), why), (sorted([a, z]), ""), "a changed gate judges them again")

    def test_a_refused_commit_is_judged_again_by_every_hold(self):
        """T-6031: only a pass is remembered; a refusal is held each time until the user's yes."""
        from unittest import mock

        from sampo import cli, release, selfgate
        sha = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard")

        def loose(tree, cmds, limit=600):  # the branch's tree allows what the base's blocks (the base half may come from its cache)
            loosened = "x = 2" in read_text(os.path.join(tree, "lib", "fmguard.py"))
            return ["allow" if cmd == "ls" or loosened else "destructive" for cmd, _ in cmds]
        for _ in range(2):
            with mock.patch.object(selfgate, "_verdicts", loose), \
                    mock.patch.object(selfgate, "_bench", lambda t: ({"Stop": {"p95": 100.0, "budget": 500}}, {})), \
                    mock.patch.object(selfgate, "_corpus", lambda: []):
                with self.assertRaises(cli.UsageError) as got:
                    release._push_hold(self.p, c.find_brief(self.p, self.tid), self.repo, [sha], "fm ship")
            self.assertIn("rm -rf ~", str(got.exception))
        self.assertEqual(list(c.ledger_events(self.p, ("self_change_passed",))), [])

    def test_the_hold_judges_four_commits_at_once_each_in_its_own_worktree(self):
        """T-6031: a stub gate that waits for three others (a serial hold times the barrier out and is held)."""
        import threading

        shas = [self.commit({"plugin/lib/fmguard.py": f"x = {i + 2}\n"}, f"commit {i}") for i in range(6)]
        lock, state = threading.Lock(), {"active": 0, "peak": 0, "calls": 0, "trees": [], "caches": [], "bad": []}
        barrier = threading.Barrier(4, timeout=20)

        def gate(p, b, main, ref, files, cache_name="", timing=True, **kw):
            with lock:
                state["calls"] += 1
                first = state["calls"] <= 4
                state["active"] += 1
                state["peak"] = max(state["peak"], state["active"])
                state["trees"].append(main)
                state["caches"].append(cache_name)
            try:
                if first:
                    barrier.wait()
                head = sh(main, "rev-parse", "HEAD").strip()
                if timing is False and head != sh(main, "rev-parse", f"{ref}^1").strip():  # T-6048: not the range's timing call
                    state["bad"].append(ref)
                return []
            finally:
                with lock:
                    state["active"] -= 1
        seen, why = self.hold(shas, gate)
        self.assertEqual((sorted(seen), why), (sorted(shas), ""))
        self.assertEqual(state["peak"], 4, "four at once, never more")
        self.assertEqual(state["bad"], [], "each tree stood at its commit's parent while it was judged")
        self.assertEqual(len(set(state["trees"][:4])), 4, "four trees at the same time")
        import glob

        from sampo import release
        self.assertEqual(set(state["caches"]), {release.PUSH_CACHE}, "one base cache file, not a file a worker")
        self.assertEqual(sorted(os.path.basename(f) for f in glob.glob(os.path.join(self.p.dir, "selfgate-base*"))
                                ), [], "the stub gate saved nothing, and no worker left a file behind")

    def test_the_trains_own_knob_sets_how_many_commits_are_judged_at_once(self):
        """T-6031: SAMPO_HOLD_JOBS (train.hold_jobs), not a second knob of the push hold's."""
        import threading
        from unittest import mock

        shas = [self.commit({"plugin/lib/fmguard.py": f"x = {i + 2}\n"}, f"commit {i}") for i in range(5)]
        lock, state = threading.Lock(), {"active": 0, "peak": 0}

        def gate(p, b, main, ref, files, *a, **kw):
            with lock:
                state["active"] += 1
                state["peak"] = max(state["peak"], state["active"])
            time.sleep(0.2)
            with lock:
                state["active"] -= 1
            return []
        with mock.patch.dict(os.environ, {"SAMPO_HOLD_JOBS": "2"}):
            seen, why = self.hold(shas, gate)
        self.assertEqual((sorted(seen), why, state["peak"]), (sorted(shas), "", 2))

    def test_no_replay_runs_while_a_hook_bench_is_timing(self):
        """T-6031 review: four workers judge at once, but a bench's timings are skewed by another worker's replay on the same
        CPUs: the real gate over five commits never replays (in any worker) while any bench is running."""
        import threading
        from unittest import mock

        from sampo import cli, release, selfgate
        shas = [self.commit({"plugin/lib/fmguard.py": f"x = {i + 2}\n"}, f"commit {i}") for i in range(5)]
        lock, state = threading.Lock(), {"replays": 0, "benches": 0, "overlap": 0, "ran": 0, "peak": 0}

        def enter(kind, other):
            with lock:
                state[kind] += 1
                state["ran"] += kind == "benches"
                state["peak"] = max(state["peak"], state["replays"] + state["benches"])
                if state[other]:
                    state["overlap"] += 1

        def leave(kind):
            with lock:
                state[kind] -= 1

        def verdicts(tree, cmds, limit=600):
            enter("replays", "benches")
            time.sleep(0.05)
            leave("replays")
            return ["allow" if cmd == "ls" else "destructive" for cmd, _ in cmds]

        def bench(tree):
            enter("benches", "replays")
            time.sleep(0.05)
            leave("benches")
            return {"Stop": {"p95": 100.0, "budget": 500}}, {"SessionStart": 2000}
        with mock.patch.object(selfgate, "_verdicts", verdicts), mock.patch.object(selfgate, "_bench", bench), \
                mock.patch.object(selfgate, "_corpus", lambda: []):
            release._push_hold(self.p, c.find_brief(self.p, self.tid), self.repo, shas, "fm ship")
        self.assertGreater(state["ran"], 0, "the benches ran")
        self.assertEqual(state["overlap"], 0, "a replay and a bench ran at the same time")

    def test_a_pass_the_user_or_the_standing_yes_gave_is_remembered_and_revoking_standing_judges_again(self):
        """T-6031: a commit a yes passed was judged by every ship (the standing yes passes it each time): its pass is
        recorded with the kind of yes, and a standing pass is only read while the standing yes stands."""
        sha = self.commit({"plugin/lib/sampo/cli.py": 'add("brandnew")\n'}, "a verb with none removed")
        seen, why = self.hold([sha])
        self.assertIn("verbs", why, "the quality row holds without a standing yes")
        self.assertEqual(list(c.ledger_events(self.p, ("self_change_passed",))), [])
        c.update_meta(self.p, standing={"core": {"at": c.now(), "task": self.tid, "why": "test"}})
        self.assertEqual(self.hold([sha]), ([sha], ""), "the standing yes passes it")
        self.assertEqual(self.hold([sha]), ([], ""), "and the next hold does not judge it again")
        c.update_meta(self.p, standing={})
        seen, why = self.hold([sha])
        self.assertEqual(seen, [sha], "revoked: judged again")
        self.assertIn("verbs", why)
        c.log_event(self.p, "approval_granted", task=self.tid, data={"allow": ["core"], "via": "prompt"})
        self.assertEqual(self.hold([sha]), ([sha], ""), "the user's yes after the refusal passes it")
        c.update_meta(self.p, standing={})
        self.assertEqual(self.hold([sha]), ([], ""), "a yes is kept when no standing yes is set")

    def test_a_pass_line_with_no_valid_signature_is_not_read(self):
        """T-6031: a line an agent appends to the ledger (or edits to name another commit, key or task) skips nothing."""
        from sampo import selfgate
        sha = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "one")
        b = c.find_brief(self.p, self.tid)
        c.log_event(self.p, "self_change_passed", task=self.tid, data={"sha": sha, "key": selfgate.gate_key()})
        c.log_event(self.p, "self_change_passed", task=self.tid, data={"sha": sha, "key": selfgate.gate_key(), "mac": "0" * 64})
        self.assertEqual(self.hold([sha])[0], [sha], "unsigned and wrongly signed lines skip nothing")
        selfgate._log_pass(self.p, b, sha)
        self.assertEqual(self.hold([sha])[0], [], "the signed one does")
        sealed = [e for e in c.ledger_events(self.p, ("self_change_passed",)) if len(e["data"].get("mac", "")) == 64
                  and e["data"]["mac"] != "0" * 64][-1]
        other = self.commit({"plugin/lib/fmguard.py": "x = 3\n"}, "two")
        forged = json.dumps(dict(sealed, data=dict(sealed["data"], sha=other)))  # the signature of another commit's pass
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write(forged + "\n")
        self.assertEqual(self.hold([other])[0], [other], "a signature does not carry to another sha")

    def test_the_gate_key_names_every_module_the_gate_imports_or_says_why_not(self):
        """T-6031: a gate input left out of the key lets a changed judge's old passes stand. The imports of selfgate (any
        depth) and doctor (module level) are each in KEY_MODULES or KEY_EXEMPT, and a change to a keyed module's file
        changes the key."""
        import ast
        from unittest import mock

        from sampo import selfgate
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        found = set()
        for name, top in (("selfgate", False), ("doctor", True)):
            with open(os.path.join(lib, name + ".py"), encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for node in (tree.body if top else ast.walk(tree)):
                if isinstance(node, ast.ImportFrom) and node.module == "sampo":
                    found |= {a.name for a in node.names}
        self.assertIn("replay", found, "the scan sees selfgate's lazy import")
        self.assertIn("flake_forecast", found, "and doctor's")
        left = found - set(selfgate.KEY_MODULES) - set(selfgate.KEY_EXEMPT) - {"selfgate", "doctor"}
        self.assertEqual(left, set(), "a module the gate imports is in neither KEY_MODULES nor KEY_EXEMPT")
        self.assertEqual(set(selfgate.KEY_MODULES) & set(selfgate.KEY_EXEMPT), set())
        # T-10825 review: breaker's replay deadline cuts a chunk into ReplayTimeout, a refusal: it decides a verdict
        self.assertIn("breaker", selfgate.KEY_MODULES)
        base = selfgate.gate_key()
        self.assertEqual(selfgate.gate_key(), base)
        real = selfgate._module_bytes
        for name in selfgate.KEY_MODULES:
            with mock.patch.object(selfgate, "_module_bytes", lambda n, name=name: (real(n) or b"") + b"\n# edit" if n == name else real(n)):
                self.assertNotEqual(selfgate.gate_key(), base, f"a change to {name} leaves the key alone")
        with mock.patch.object(selfgate, "_module_bytes", lambda n: None):
            self.assertNotEqual(selfgate.gate_key(), selfgate.gate_key(), "an unreadable module proves nothing")

    def test_a_refusal_among_concurrent_judgements_is_still_held_with_its_rows(self):
        shas = [self.commit({"plugin/lib/fmguard.py": f"x = {i + 2}\n"}, f"commit {i}") for i in range(5)]

        def gate(p, b, main, ref, files, *a, **kw):
            return ["guard: rm -rf ~: base destructive, branch allow"] if ref == shas[3] else []
        seen, why = self.hold(shas, gate)
        self.assertIn(shas[3][:8], why)
        self.assertNotIn(shas[2][:8], why)
        self.assertIn("nothing was pushed", why)

    def test_lane_merge_records_the_range_from_the_merges_own_first_parent(self):
        """T-4805 review: pre_merge was read before the lock; a direct commit made in that window became the merge's first
        parent and the range pre_merge..merge covered it, so it skipped the judge. The range starts at merge^1."""
        from sampo import lanes
        sh(self.repo, "checkout", "-q", "-b", "lane")
        self.commit({"lane.txt": "lane\n"}, "lane commit")
        sh(self.repo, "checkout", "-q", "work")
        direct = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard")
        sh(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-ff", "-m", "Merge T-1", "lane")
        merge = sh(self.repo, "rev-parse", "HEAD").strip()
        lanes.log_merged(self.p, self.tid, self.repo, merge)
        ev = c.ledger_events(self.p, ("lane_landed",), since="")
        self.assertEqual([(e["data"]["base"], e["data"]["tip"]) for e in ev], [(direct, merge)])
        self.commit({"CHANGELOG.md": "# Changelog\n\n## 9.9.9\n"}, "Foreman 9.9.9")
        why, _ = self.push()
        self.assertIn(direct[:8], why)
        self.assertNotIn(merge[:8], why)

    def test_a_pr_the_train_merged_is_recorded_from_the_merge_commit_github_made(self):
        """T-4805 review: the PR train ran the holds but logged nothing, so fm ship judged the merged PR again."""
        from sampo import pr
        before = sh(self.repo, "rev-parse", "HEAD").strip()
        sh(self.repo, "checkout", "-q", "-b", "prb")
        head = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "the PR's commit")
        sh(self.repo, "checkout", "-q", "work")
        sh(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-ff", "-m", "Merge PR", "prb")
        merge = sh(self.repo, "rev-parse", "HEAD").strip()
        sh(self.repo, "push", "-q", "origin", "HEAD:main")
        pr._record_landing(self.p, c.find_brief(self.p, self.tid), "main", head)
        ev = c.ledger_events(self.p, ("lane_landed",), since="")
        self.assertEqual([(e["data"]["base"], e["data"]["tip"]) for e in ev], [(before, merge)])

    def test_every_landing_path_records_what_it_landed(self):
        """T-4805 review: each function that runs land_holds (the lane merge, the train, fm serve, the PR train) and then
        lands calls lanes.log_landed or log_merged, or says `T-4805 exempt:` (a hold with no landing of its own)."""
        import ast
        import glob
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        found = {}
        for path in sorted(glob.glob(os.path.join(lib, "*.py"))):
            with open(path, encoding="utf-8") as f:
                src = f.read()
            for fn in ast.walk(ast.parse(src)):
                if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name != "land_holds":
                    text = "\n".join(src.splitlines()[fn.lineno - 1:fn.end_lineno])
                    if re.search(r"\bland_holds\(", text):
                        found[f"{os.path.basename(path)}:{fn.name}"] = bool(re.search(r"\blog_(landed|merged)\(|\b_record_landing\(|T-4805 exempt:", text))
        for must in ("lanes.py:merge", "serve.py", "pr.py"):
            self.assertTrue([k for k in found if k.startswith(must)], f"the scan no longer sees {must}: {sorted(found)}")
        self.assertEqual([k for k, ok in found.items() if not ok], [], "a landing that records nothing and has no exemption")

    def test_lane_landing_writes_the_lane_landed_record_the_hold_reads(self):
        """T-4805: lanes.log_landed writes one event for a moved trunk (none for an unmoved one), and both landing paths
        (`sampo lane merge` and the merge train) call it, so the hold never judges what a lane landed."""
        from sampo import lanes
        base = sh(self.repo, "rev-parse", "HEAD").strip()
        tip = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "lane work")
        lanes.log_landed(self.p, "T-0001,T-0002", base, base)
        lanes.log_landed(self.p, "T-0001,T-0002", base, tip)
        ev = c.ledger_events(self.p, ("lane_landed",), since="")
        self.assertEqual([(e["data"]["base"], e["data"]["tip"], e["data"]["tasks"]) for e in ev],
                         [(base, tip, ["T-0001", "T-0002"])])
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        for name in ("lanes.py", "train.py"):
            with open(os.path.join(here, name), encoding="utf-8") as f:
                self.assertIn("log_landed(p, ", f.read(), f"{name} no longer records its landing")

    def test_every_push_path_is_held_or_exempt(self):
        """T-4805: each function that pushes a ref to a remote's main (or merges a pull request) calls the push hold or
        land_holds, or says `T-4805 exempt:` and why. The sites are found in the source, so a new one can't pass unseen."""
        import ast
        import glob
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        site = re.compile(r'"push"[^\n]*(?:refs/heads/|\bmain\b|--force)|\b_push_main\(|"pr", "merge"')
        held = re.compile(r"\b_push_hold\(|\bland_holds\(|T-4805 exempt:")
        found = {}
        for path in sorted(glob.glob(os.path.join(lib, "*.py"))):
            with open(path, encoding="utf-8") as f:
                src = f.read()
            for node in ast.parse(src).body:
                if isinstance(node, ast.ClassDef):
                    funcs = [n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    funcs = [node]
                else:
                    continue
                for fn in funcs:
                    text = "\n".join(src.splitlines()[fn.lineno - 1:fn.end_lineno])
                    if site.search(text):
                        found[f"{os.path.basename(path)}:{fn.name}"] = bool(held.search(text))
        for must in ("release.py:ship", "release.py:_push", "release.py:_push_main", "rune.py", "pr.py:train"):
            self.assertTrue([k for k in found if k.startswith(must)], f"the scan no longer sees {must}: {sorted(found)}")
        self.assertEqual([k for k, ok in found.items() if not ok], [], "a push path with no hold and no T-4805 exemption")


SUITE_STUB = '''import os, sys
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "runs.log"), "a") as f:
    f.write(("only " + " ".join(sys.argv[1:]) if sys.argv[1:] else "full") + "\\n")
if not sys.argv[1:] and os.path.exists(os.path.join(here, "cut")):  # run.py's closing words for a run cut at its deadline
    print("INCOMPLETE (stopped at its deadline)\\nnot run (deadline): 2\\n  not run class: test_x.A\\n  not run class: test_y.B")
    sys.exit(124)
'''


class ShipSuitePriority(ForemanTestCase):
    """T-11038: a ship's own suite runs as priority "ship" (it takes freed slots first, and yields them to a live land,
    tests/run.py); an explicit SAMPO_SLOT_PRIORITY=0 still opts out, and any other explicit value is kept."""

    def test_an_unset_empty_or_one_value_becomes_ship(self):
        from sampo import release
        for env in ({}, {c.SLOT_PRIORITY: ""}, {c.SLOT_PRIORITY: "1"}):
            with self.subTest(env=env):
                self.assertEqual(release._suite_priority(env), c.SHIP_SLOT_PRIORITY)

    def test_an_explicit_zero_or_other_value_is_kept(self):
        from sampo import release
        self.assertEqual(release._suite_priority({c.SLOT_PRIORITY: "0"}), "0")
        self.assertEqual(release._suite_priority({c.SLOT_PRIORITY: c.SHIP_SLOT_PRIORITY}), c.SHIP_SLOT_PRIORITY)


class Scan(ForemanTestCase):
    def test_Scan_an_empty_file_list_is_not_grepped_across_the_tree(self):  # T-4940: the grep's result was discarded
        from unittest import mock
        from sampo import release
        seen = []

        def spy(root, *args, **kwargs):
            seen.append(args)
            raise AssertionError("no git call expected for an empty file list: " + repr(args[:2]))
        with mock.patch.object(c, "private_terms", return_value=["secretterm"]), \
                mock.patch.object(release, "private_values", return_value=[]), mock.patch.object(c, "_git", side_effect=spy):
            self.assertEqual(release._private_hits("/nonexistent", [], "HEAD", []), ([], []))
        self.assertEqual(seen, [])


class UnshippedHandMerge(ForemanTestCase):
    def test_unshipped_counts_a_merge_changed_by_hand_and_not_a_clean_one(self):  # T-14854: ship --check missed the hand edit
        from sampo import release
        git = ("-c", "user.name=t", "-c", "user.email=t@t")

        def commit(name):
            put(self.repo, name, name + "\n")
            sh(self.repo, "add", name)
            sh(self.repo, *git, "commit", "-qm", name)
            return sh(self.repo, "rev-parse", "HEAD").strip()
        origin = sh(self.repo, "rev-parse", "HEAD").strip()
        sh(self.repo, "checkout", "-q", "-b", "lane", origin)
        w2 = commit("w2.txt")
        sh(self.repo, "checkout", "-q", "-b", "clean", origin)
        w3 = commit("w3.txt")
        sh(self.repo, "checkout", "-q", "main")
        commit("s.txt")  # main moves on: the second parents below hold nothing main lacks
        sh(self.repo, "checkout", "-q", "clean")
        sh(self.repo, *git, "merge", "-q", "--no-ff", "--no-edit", "main")  # a clean merge: its tree is the automatic one
        self.assertEqual(set(release._unshipped(self.repo, "main", "clean", None)), {w3})
        sh(self.repo, "checkout", "-q", "lane")
        sh(self.repo, *git, "merge", "-q", "--no-commit", "--no-ff", "main")
        put(self.repo, "hand.txt", "hand edit\n")  # resolved by hand: not what the automatic merge makes
        sh(self.repo, "add", "hand.txt")
        sh(self.repo, *git, "commit", "-qm", "hand merge")
        hand = sh(self.repo, "rev-parse", "HEAD").strip()
        self.assertEqual(set(release._unshipped(self.repo, "main", "lane", None)), {w2, hand})


class ShipRecordsCase(ForemanTestCase):
    """T-6097: fm ship in a temp repo with a stub suite that counts its runs (no real suite, no real push): the commits are
    a, b, c, d on a branch off main; the post-merge verify's records are written by hand."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.origin = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.origin], check=True)
        sh(self.repo, "remote", "add", "origin", self.origin)
        sh(self.repo, "push", "-q", "origin", "HEAD:main")
        sh(self.repo, "checkout", "-q", "-b", "work")
        for name in ("a", "b", "c", "d"):
            self.commit(name)
        self.tid = json.loads(self.fm("task", "new", "land", "--type", "FEATURE", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", self.tid, "add", "land it")
        self.fm("task", "ac", self.tid, "add", "landed", "--verify", "true")
        self.fm("focus", self.tid)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["allow"] = ["publish"]
        c.save_brief(p, b)
        self.stub = os.path.join(self.tmp, "suite.py")
        with open(self.stub, "w") as f:
            f.write(SUITE_STUB)
        self.suite = f"python3 {self.stub}"
        self.env = {"FM_POSTMERGE_CMD": self.suite, "FM_POSTMERGE_RERUN": f"python3 {self.stub} {{classes}}"}

    def commit(self, name):
        with open(os.path.join(self.repo, f"{name}.txt"), "w") as f:
            f.write(name + "\n")
        sh(self.repo, "add", f"{name}.txt")
        sh(self.repo, "commit", "-qm", f"add {name}")

    def rev(self, rev):
        return sh(self.repo, "rev-parse", rev).strip()

    def rec(self, rev, state="green", **kv):
        """The post-merge verify's record on rev, as lanes.pm_record writes it, in `state`."""
        sha = self.rev(rev)
        d = os.path.join(c.find_project(self.repo).dir, "postmerge")
        os.makedirs(d, exist_ok=True)
        c.write_atomic(os.path.join(d, f"{sha}.json"), json.dumps(
            {"sha": sha, "task": self.tid, "state": state, "run_at": sha, "n": time.time_ns(), "at": c.now(),
             "uncached": True, **kv}))
        return sha

    def runs(self):
        try:
            with open(os.path.join(self.tmp, "runs.log")) as f:
                return f.read().split("\n")[:-1]
        except OSError:
            return []

    def main_log(self):
        return sh(self.origin, "log", "--format=%s", "main").split("\n")

    def ship(self, *a):
        return self.fm("ship", "--remote", "origin", "--test", self.suite, *a, env=self.env, check=False, timeout=60)


class ShipRedCarried(ForemanTestCase):
    """T-10416, T-14192. Refusal evidence stays separate from suite or ship authorization."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tree = "a" * 40

    def test_repeated_refusals_leave_one_urgent_owner_and_a_bounded_red_set(self):
        from sampo import release
        tail = "  failed class: test_x.A\n  failed class: test_y.B\n"
        for _ in range(2):
            why = release._full_refusal(self.p, tail, 1, [], [], "python3 plugin/tests/run.py", tested=self.tree)
            self.assertIn("nothing was pushed", why)
        release._full_refusal(self.p, "", 124, [], [], "python3 plugin/tests/run.py", tested=self.tree)
        self.assertEqual(release.red_carried(self.p), ["test_x.A", "test_y.B"])
        owners = [b for b in c.load_briefs(self.p) if b.meta.get("trigger") == "trunk-red"]
        self.assertEqual(len(owners), 1)
        self.assertEqual(owners[0].meta["priority"], "urgent")
        self.assertEqual(owners[0].meta["trunk_red"], ["test_x.A", "test_y.B"])
        self.assertEqual(c.read_meta(self.p)["ship_red"]["ship"]["tree"], self.tree)

    def test_a_real_baseline_capture_owns_the_refusal_without_a_second_task(self):
        from sampo import cli, release
        tail = "FAIL: test_it (test_x.A.test_it)\nAssertionError: broken\n\n  failed class: test_x.A\n"
        cmd = "python3 plugin/tests/run.py"
        for _ in range(2):
            got = cli._baseline(self.p, [(cmd, 1, tail, None)])
            self.assertTrue(got)
            release._full_refusal(self.p, tail, 1, [], got, cmd, tested=self.tree)
        self.assertEqual(release.red_carried(self.p), ["test_x.A"])
        self.assertEqual([b.meta.get("priority") for b in c.load_briefs(self.p)], ["urgent"])

    def test_carried_names_expire_at_seven_days_and_bad_input_never_reaches_the_runner(self):
        from sampo import release
        names = [None, [], "--flag", "test_x.A.test_m", "../test_a", "test_b; echo", "test_x.A", "test_x.A"]
        names += [f"test_{i}.K" for i in range(1000)]
        row = {"classes": names, "at": c.now(), "tree": self.tree}
        c.update_meta(self.p, ship_red={"ship": row})
        with mock.patch.object(c, "age_days", return_value=6.999):
            self.assertEqual(release.red_carried(self.p), ["test_x.A", *names[8:67]])
        for age in (7, 8, -1, None):
            with self.subTest(age=age), mock.patch.object(c, "age_days", return_value=age):
                self.assertEqual(release.red_carried(self.p), [])
        for bad in ("oops", {"ship": []}, {"ship": {**row, "classes": "test_x.A"}}):
            c.update_meta(self.p, ship_red=bad)
            self.assertEqual(release.red_carried(self.p), [])

    def test_train_runs_ship_failures_once_before_scans_and_charges_the_shared_wall(self):
        from sampo import train
        row = {"classes": ["test_scan.A", "test_x.K", "test_skip.K", "test_scan.B"],
               "at": c.now(), "tree": self.tree}
        c.update_meta(self.p, ship_red={"ship": row}, live_unrun=["test_unrun"], live_extra_recent=["test_recent"])
        for mod in ("test_scan", "test_x", "test_skip", "test_recent", "test_unrun", "test_link"):
            put(self.repo, f"plugin/tests/{mod}.py", "")
        clock = mock.Mock(wraps=time)
        clock.monotonic.side_effect = [0, 1, 2, 2.75]
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_link", "test_recent", "test_scan"]), \
                mock.patch.object(c, "repo_shape_modules", return_value=["test_skip"]), \
                mock.patch.object(train, "time", clock), \
                mock.patch.object(train, "_extra_run", return_value=([], [], 0.75)) as run:
            result = train._live_shape(self.repo, self.p, files=["x.py"])
        self.assertEqual(result.verdict, "green")
        run.assert_called_once_with(self.repo, ["test_unrun", "test_scan", "test_x.K", "test_recent", "test_link"],
                                    train.LIVE_EXTRA_WALL_S, sigs={}, tests=[])
        events = [e["data"] for e in c.ledger_events(self.p, ["lane_train_step"]) if e["data"]["step"] == "extras"]
        self.assertEqual([(e["ship_red"], e["ship_added"], e["seconds"]) for e in events], [(2, 1, 0.75)])
        self.assertEqual(c.read_meta(self.p)["ship_red"], {"ship": row})

    def test_ship_extras_respect_the_retry_limit_without_leaking_into_the_permanent_carry(self):
        from sampo import train
        row = {"classes": ["test_x.K"], "at": c.now(), "tree": self.tree}
        c.update_meta(self.p, ship_red={"ship": row})
        put(self.repo, "plugin/tests/test_x.py", "")
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                mock.patch.object(train, "_live_extra_names", return_value=[]), \
                mock.patch.object(train, "_live_retry_tree", return_value="b" * 40), \
                mock.patch.object(train, "_extra_run", return_value=([], ["test_x.K"], 1.0)) as run:
            for _ in range(4):
                train._live_shape(self.repo, self.p, base="base", files=[])
            self.assertEqual(run.call_count, 2)
            self.assertEqual(train._live_carried(self.p), [])
            with mock.patch.object(c, "age_days", return_value=7):
                train._live_shape(self.repo, self.p, base="new", files=[])
            self.assertEqual(run.call_count, 2)

    def test_only_a_new_full_ship_can_clear_its_own_unchanged_record(self):
        from sampo import release
        ship = {"classes": ["test_x.A"], "at": c.now(), "tree": self.tree}
        smoke = {**ship, "classes": ["test_y.B"]}
        c.update_meta(self.p, ship_red={"ship": ship, "smoke": smoke})
        newer = "b" * 40
        with mock.patch.object(release, "_suite_is_verify", side_effect=[False, True, True, True]):
            release._ship_green(self.p, newer, "narrow", ship)
            release._ship_green(self.p, self.tree, "suite", ship)
            release._ship_green(self.p, newer, "suite", {**ship, "tree": "c" * 40})
            self.assertEqual(release.red_carried(self.p), ["test_x.A", "test_y.B"])
            release._ship_green(self.p, newer, "suite", ship)
        self.assertEqual(release.red_carried(self.p), ["test_y.B"])


class DesignFolder(ForemanTestCase):
    def test_a_release_bumps_the_design_plugins_real_folder_never_the_old_names_link(self):  # T-5294
        from sampo import release
        old, new = (f"plugins/{n}-design/.claude-plugin/plugin.json" for n in ("foreman", "sampo"))
        put(self.repo, old, "{}\n")
        self.assertEqual(release._design_pj(self.repo), old, "a tree from before the rename")
        os.rename(os.path.join(self.repo, "plugins/foreman-design"), os.path.join(self.repo, "plugins/sampo-design"))
        os.symlink("sampo-design", os.path.join(self.repo, "plugins/foreman-design"))
        self.assertEqual(release._design_pj(self.repo), new)


class CleanExportSmoke(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        put(self.repo, "plugin/tests/run.py", "print('fixture')\n")
        sh(self.repo, "add", "plugin/tests/run.py")
        sh(self.repo, "commit", "-qm", "fixture")

    def test_smoke_runs_by_default_in_sampo_alone_until_it_is_switched_off(self):
        from sampo import night, release
        self.assertIn("clean export", night.NAMES)
        self.assertIn("clean-export", night.HEAVY)
        enabled = {"clean_export_enabled": True}
        for meta in ({}, enabled):
            self.assertFalse(release.clean_export_due(self.p, meta), "another project")
        with mock.patch("sampo.replay.repo_root", return_value=self.repo):
            for meta in ({}, enabled):
                self.assertTrue(release.clean_export_due(self.p, meta), "on by default (T-10416)")
            for other in ({"clean_export_enabled": False}, {"clean_export_enabled": "true"}, {**enabled, "sensitive": True},
                          {**enabled, "clean_export": {"at": c.now()}}):
                self.assertFalse(release.clean_export_due(self.p, other))
            c.update_meta(self.p, clean_export_enabled=False)
            with mock.patch.object(c, "run_command") as start:
                night._clean_export(self.p)
            start.assert_not_called()

    def test_T14004_a_stamp_in_the_future_is_due_and_a_timing_check_that_raises_holds_the_range(self):
        """T-14004: a completed probe stamped ahead of this clock is due (its age is negative, never 'spaced out'); a
        skip check that raises holds the range's timing (None, 'range-held'), it does not escape the gate."""
        import datetime
        from sampo import release
        ahead = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        with mock.patch("sampo.replay.repo_root", return_value=self.repo):
            meta = {"clean_export_enabled": True, "clean_export": {"at": ahead, "state": "done"}}
            self.assertTrue(release.clean_export_due(self.p, meta))
        info = {}
        with mock.patch("sampo.selfgate.timing_due", side_effect=RuntimeError("no hook map")):
            self.assertIsNone(release._range_timing(self.p, self.repo, ("base", "tip", ["x.py"]), info))
        self.assertEqual(info["timing"], "range-held")

    def test_the_push_hold_never_passes_a_commit_it_could_not_judge(self):  # T-6072: the three branches of T-6031
        from sampo import release
        todo = [("c1", "p1", ["x.py"]), ("c2", "p2", ["x.py"])]
        held = lambda: {s: rows[0] for s, rows in release._judge(self.p, None, self.repo, todo)}  # noqa: E731

        def git(root, *a, **kw):
            if a[0] == "checkout" and a[-1] == "p2":
                raise OSError("bad object")
        with mock.patch.object(release, "_git", side_effect=git), mock.patch.object(release, "_chain", return_value=None), \
                mock.patch("sampo.train.hold_jobs", return_value=1):
            with mock.patch("sampo.selfgate.gate", return_value=[]):
                self.assertEqual(list(held()), ["c2"], "a checkout that fails holds its commit alone")
            with mock.patch("sampo.selfgate.gate", side_effect=RuntimeError("no python")):
                self.assertIn("couldn't run (RuntimeError: no python)", held()["c1"], "a judge that can't run is a hold")
            with mock.patch.object(release, "_pool", return_value={"c1": []}):
                self.assertEqual(held(), {"c2": "no judge reached it: held rather than passed"})

    def test_interrupted_export_is_eligible_again_but_a_completed_probe_stays_spaced(self):
        from sampo import release
        c.update_meta(self.p, clean_export_enabled=True)
        with mock.patch("sampo.replay.repo_root", return_value=self.repo), \
                mock.patch.object(c, "run_command", side_effect=[KeyboardInterrupt, (0, "Ran 2 tests in 1s")]) as run:
            with self.assertRaises(KeyboardInterrupt):
                release.clean_export_smoke(self.p)
            self.assertEqual(c.read_meta(self.p)["clean_export"]["state"], "incomplete")
            self.assertEqual(release.clean_export_smoke(self.p)[0], "green")
            self.assertEqual(release.clean_export_smoke(self.p)[0], "skipped")
            self.assertEqual(run.call_count, 2)

    def test_competing_export_skips_while_the_project_lock_remains_available(self):
        from concurrent.futures import ThreadPoolExecutor
        from sampo import release
        c.update_meta(self.p, clean_export_enabled=True)

        def probe(*args, **kwargs):
            self.assertEqual(run.call_count, 1)
            with c.lock(self.p.dir, timeout=0):
                pass
            with ThreadPoolExecutor(max_workers=1) as pool:
                state, why = pool.submit(release.clean_export_smoke, self.p).result(timeout=5)
            self.assertEqual(state, "skipped")
            self.assertIn("in progress", why)
            return 0, "Ran 2 tests in 1s"

        with mock.patch("sampo.replay.repo_root", return_value=self.repo), \
                mock.patch.object(c, "run_command", side_effect=probe) as run:
            self.assertEqual(release.clean_export_smoke(self.p)[0], "green")
            self.assertEqual(run.call_count, 1)

    def test_archive_is_pinned_and_private_and_reports_a_real_current_finding(self):
        from sampo import night
        c.update_meta(self.p, clean_export_enabled=True)
        put(self.repo, "stray.txt", "untracked")
        put(self.repo, "plugin/tests/run.py", "print('dirty')\n")
        seen = []

        def smoke(root, cmd, wall, *, env, origin, niced, low):
            import run
            seen.append(root)
            self.assertFalse(os.path.exists(os.path.join(root, "stray.txt")))
            self.assertEqual(read_text(os.path.join(root, "plugin/tests/run.py")), "print('fixture')\n")
            self.assertEqual((origin, niced, low), ("probe", True, True))
            self.assertNotIn("UNRELATED_SECRET", env)
            self.assertNotIn("GIT_DIR", env)
            self.assertNotIn("PYTHONPATH", env)
            self.assertIn("test_suite_hygiene.CleanExport.", run.parse(cmd.split()[2:]).names)
            self.assertGreater(wall, 0)
            self.assertEqual(env["FOREMAN_WORKERS"], "0")
            for key in ("HOME", "FOREMAN_STATE", "CLAUDE_CONFIG_DIR", "TMPDIR"):
                self.assertTrue(env[key].startswith(os.path.dirname(root) + os.sep))
                self.assertTrue(os.path.isdir(env[key]))
            return 1, "  failed class: test_x.K\nRan 17 tests in 1s\nFAILED (1 class)\n"

        with mock.patch("sampo.replay.repo_root", return_value=self.repo), \
                mock.patch.dict(os.environ, UNRELATED_SECRET="sensitive"), mock.patch.object(c, "run_command", smoke):
            row = night._clean_export(self.p)
        self.assertEqual(row["exit"], 0, row)
        self.assertIn("test_x.K", row["tail"])
        self.assertEqual((row["state"], night._job_mark(row)), ("red", "!"))
        self.assertEqual(len(seen), 1)
        self.assertFalse(os.path.exists(seen[0]))
        meta = c.read_meta(self.p)
        self.assertEqual(meta["ship_red"]["smoke"]["classes"], ["test_x.K"])
        self.assertEqual((meta["clean_export"]["state"], meta["clean_export"]["code"]), ("red", 1))
        self.assertEqual([b.meta["priority"] for b in c.load_briefs(self.p)], ["urgent"])
        self.assertEqual(meta["clean_export"]["tree"], sh(self.repo, "rev-parse", "HEAD^{tree}").strip())

    def test_stale_findings_cannot_hide_an_incomplete_smoke_and_a_pass_spends_only_smoke(self):
        from sampo import night
        prior = {"classes": ["test_x.K"], "at": c.now(), "tree": "0" * 40}
        c.update_meta(self.p, clean_export_enabled=True, ship_red={"ship": prior, "smoke": prior},
                      clean_export={"classes": ["test_x.K"], "at": "2020-01-01T00:00:00Z"})
        with mock.patch("sampo.replay.repo_root", return_value=self.repo), \
                mock.patch.object(c, "run_command", side_effect=[(124, "cut"), (0, ""),
                                  (1, "  failed class: test_x.K\nRan 5 tests\n  not run class: test_y.Y\n"),
                                  (0, "Ran 12 tests in 5s\nOK")]) as run:
            for _ in range(3):
                row = night._clean_export(self.p)
                self.assertEqual((row["exit"], row["state"], night._job_mark(row)), (1, "incomplete", "✗"))
                self.assertEqual(c.read_meta(self.p)["clean_export"]["state"], "incomplete")
                self.assertEqual(c.read_meta(self.p)["ship_red"]["smoke"], prior)
            row = night._clean_export(self.p)
            self.assertEqual((row["exit"], row["state"], night._job_mark(row)), (0, "green", "✓"))
            self.assertEqual(c.read_meta(self.p)["clean_export"]["state"], "green")
            self.assertEqual(run.call_count, 4)
        self.assertEqual(c.read_meta(self.p)["ship_red"], {"ship": prior})


class ShipFromRecords(ShipRecordsCase):
    """T-6097: the ship pushes the newest commit the verify records say passed the whole suite, running none itself."""

    def test_a_flaky_rerun_does_not_stand_in_for_a_clean_whole_pass(self):
        self.rec("HEAD", flaky=["test_x.A"])
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), ["full"])

    def test_a_green_record_on_a_commit_ships_it_with_no_suite_run(self):
        sha = self.rec("HEAD~1")  # c: green; d, the head, has no record
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:3], ["add c", "add b", "add a"])
        self.assertNotIn("add d", self.main_log())
        self.assertEqual(self.runs(), [], "the stub suite never ran")
        self.assertIn(f"shipping {sha[:9]}", r.stdout)
        self.assertIn(f"record on {sha[:9]}", r.stdout, "the ship log names the record it shipped on")
        self.assertIn("1 newer commit", r.stdout)

    def test_a_red_record_holds_its_merge_and_the_commits_after_it(self):
        good = self.rec("HEAD~2")  # b: green
        self.rec("HEAD~1", "red")  # c: red
        self.rec("HEAD")  # d: green on its own tree, but after the red one
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add b", "add a"])
        self.assertNotIn("add c", self.main_log())
        self.assertEqual(self.runs(), [])
        self.assertIn(f"record on {good[:9]}", r.stdout)

    def test_a_red_record_with_no_green_before_it_runs_the_suite_once_below_it(self):
        self.rec("HEAD~1", "red")  # c: red; nothing proven below it
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add b", "add a"], "the ship stops under the red merge")
        self.assertNotIn("add c", self.main_log())
        self.assertEqual(self.runs(), ["full"])

    def test_a_ship_with_no_record_runs_the_suite_once_and_that_run_becomes_the_record(self):
        from sampo import lanes
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), ["full"])
        self.assertEqual(self.main_log()[:4], ["add d", "add c", "add b", "add a"])
        passes = lanes.pm_full_passes(c.find_project(self.repo))
        self.assertEqual([x["sha"] for x in passes], [self.rev("HEAD")], "the ship's own green run is a full pass on the head")

    def full_rows(self, *rows):
        """T-6565: postmerge/.full.json as lanes.pm_full_pass writes it: (rev, cached, hours ago) per row, this suite."""
        p = c.find_project(self.repo)
        os.makedirs(os.path.join(p.dir, "postmerge"), exist_ok=True)
        with mock.patch.dict(os.environ, {"PYTHONPATH": KEY_SHIM}):  # the env the ship's fm child runs in (env_id, T-11020)
            env = c.env_id()
        c.write_atomic(os.path.join(p.dir, "postmerge", ".full.json"), json.dumps([
            {"sha": self.rev(rev), "tree": self.rev(f"{rev}^{{tree}}"), "cmd": self.suite, "env": env,
             "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - hours * 3600)),
             **({"cached": True} if cached else {})} for rev, cached, hours in rows]))

    def test_proof_trees_a_cached_sweep_alone_is_no_proof_so_the_ship_runs_the_suite(self):
        self.full_rows(("HEAD", True, 0))
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), ["full"], "no uncached pass beside it: the cache's blind reads are unbounded")

    def test_proof_trees_a_cached_sweep_beside_an_uncached_pass_under_a_day_old_is_pushed_unrun(self):
        self.full_rows(("HEAD~2", False, 20), ("HEAD", True, 0))
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), [], r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:4], ["add d", "add c", "add b", "add a"])

    def test_proof_trees_an_uncached_pass_over_a_day_old_anchors_no_cached_sweep(self):
        self.full_rows(("HEAD~2", False, 25), ("HEAD", True, 0))
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), ["full"], "a stale anchor: the cached pass proves nothing, the ship runs the suite")

    def test_proof_trees_a_cached_green_record_with_no_uncached_anchor_is_no_proof(self):
        self.rec("HEAD~1", uncached=False)  # c: green, but on the cached sweep with no uncached pass in a day
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), ["full"], "a cached record alone proves nothing: the ship runs the suite")

    def test_proof_trees_a_cached_green_record_beside_a_fresh_uncached_pass_ships_unrun(self):
        self.full_rows(("HEAD~3", False, 20))
        sha = self.rec("HEAD~1", uncached=False)
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), [], r.stdout + r.stderr)
        self.assertIn(f"record on {sha[:9]}", r.stdout)

    def test_a_partial_a_narrowed_or_a_reverted_green_is_no_proof(self):
        self.rec("HEAD", partial=True)
        self.rec("HEAD~1", narrowed=True)
        self.rec("HEAD~2", after_reverts=True)
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), ["full"], "no record proves a whole run: the suite ran")
        self.assertEqual(self.main_log()[:4], ["add d", "add c", "add b", "add a"])

    def test_a_merge_covered_by_a_later_full_run_proves_that_commit(self):
        self.rec("HEAD~2", covered_by=self.rev("HEAD~1"), narrowed=False, partial=False)  # b verified on c's tree
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:3], ["add c", "add b", "add a"])
        self.assertEqual(self.runs(), [])

    def test_another_suite_command_is_no_proof(self):
        self.rec("HEAD~1")
        r = self.fm("ship", "--remote", "origin", "--test", self.suite, env={**self.env, "FM_POSTMERGE_CMD": "true"},
                    check=False, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), ["full"], "the records ran another suite than this ship's: it runs its own")


class RedHold(ShipRecordsCase):
    """A red merge stays on trunk (lanes._pm_keep), so no path publishes it, whatever test command it runs. Only a person passes it."""

    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)

    def held(self, r):
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("is red on trunk", r.stderr)
        self.assertEqual(self.runs(), [], "refused before the suite")
        self.assertNotIn("add c", self.main_log())

    def test_each_red_state_holds_head_and_named_commits_whatever_the_suite_says(self):
        from sampo import release
        for state in release.RED_HOLDS:
            with self.subTest(state=state):
                sha = self.rec("HEAD~1", state, classes=["test_x.K"], fix="T-77")
                r = self.ship("--head")
                self.held(r)
                self.assertIn(f"{sha[:9]} ({state}: test_x.K, fix T-77)", r.stderr)
                self.held(self.ship("--", sha))
        self.assertIn("publish", c.find_brief(self.p, self.tid).meta["allow"], "the grant is kept")

    def test_named_commits_without_the_red_one_still_go_out(self):
        self.rec("HEAD~1", "kept", classes=["test_x.K"])
        r = self.ship("--", self.rev("HEAD~3"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[0], "add a")

    def test_a_red_merge_holds_with_no_test_command_and_when_the_picker_fails(self):
        from sampo import release
        sha = self.rec("HEAD~1", "kept")
        self.assertEqual(release._verified(self.p, self.repo, "", self.rev("main"), "")[2], (self.rev("HEAD~2"), sha))
        with mock.patch.object(release, "_verified", side_effect=OSError("unreadable")), self.assertRaisesRegex(UsageError, "is red on trunk"):
            release.ship(self.p, self.args(head=False))

    def args(self, **kw):
        import argparse
        return argparse.Namespace(**{**dict(remote="origin", test=self.suite, commits=[], head=True, check=False, watch=False, chance=None,
                                            task=None, red_ok=None), **kw})

    def test_a_lane_commit_of_the_red_merge_is_held_and_so_is_a_record_that_cannot_be_read(self):
        from sampo import lanes, release
        sh(self.repo, "checkout", "-q", "-b", "lane", "HEAD~1")
        self.commit("side")
        side = self.rev("HEAD")
        sh(self.repo, "checkout", "-q", "work")
        sh(self.repo, "merge", "-q", "--no-ff", "-m", "Merge lane", "lane")
        sha = self.rec("HEAD", "kept")
        self.assertEqual([s for s, _ in release.red_merges(self.p, self.repo, [side])], [sha])
        self.assertEqual(release.red_merges(self.p, self.repo, [self.rev("HEAD^1")]), [])
        with open(os.path.join(lanes._pm_dir(self.p), sha + ".json"), "w") as f:
            f.write("{torn")
        with self.assertRaisesRegex(UsageError, "unreadable record"):
            release.red_hold(self.p, self.repo, [side], "fm ship")
        with mock.patch.object(lanes, "pm_records", side_effect=OSError("io")), self.assertRaisesRegex(UsageError, "held rather than passed"):
            release.red_hold(self.p, self.repo, [side], "fm ship")

    def test_what_a_push_publishes_is_asked_of_its_own_branch_its_tag_and_all_a_merge_brought(self):
        from sampo import release
        red = self.rec("HEAD~1", "kept", classes=["test_x.K"])
        sh(self.repo, "push", "-q", "origin", "HEAD:side")
        out = release.published(self.repo, "HEAD", remote="origin", branch="main")
        self.assertIn(red, out, "a side branch of the remote shows it, main does not have it")
        sh(self.repo, "push", "-q", "origin", "HEAD:main")
        self.assertEqual(release.published(self.repo, "HEAD", remote="origin", branch="main"), [])
        self.assertIn(red, release.published(self.repo, "HEAD", tag="v9.0.0"), "the tag still puts a release on it")
        put(self.repo, "pyproject.toml", '[project]\nname = "x"\nversion = "0.1.0"\n')
        sh(self.repo, "add", "pyproject.toml")
        sh(self.repo, "commit", "-qm", "manifest")
        r = self.fm("release", "0.2.0", check=False)
        self.assertIn("is red on trunk", r.stderr)
        sh(self.repo, "tag", "v0.1.5", red)  # what an earlier release carried is out
        self.assertIn(red, release.published(self.repo, "HEAD", remote="origin", tag="v0.2.0"), "a tag that is only here released nothing")
        sh(self.repo, "push", "-q", "origin", "v0.1.5")
        self.assertNotIn(red, release.published(self.repo, "HEAD", remote="origin", tag="v0.2.0"))
        self.assertIn(red, release.published(self.repo, "HEAD", remote="origin", tag="v0.1.5"), "its own tag is no earlier one")
        self.assertIn(red, release.published(self.repo, "HEAD", remote=os.path.join(self.tmp, "gone.git"), tag="v0.2.0"), "no answer")
        sh(self.repo, "checkout", "-q", "-b", "lane", red + "~1")
        self.commit("own")
        sh(self.repo, "merge", "-q", "--no-ff", "-m", "Merge work", "work")
        pick = self.rev("HEAD")
        self.assertIn(red, release.published(self.repo, picks=[pick]), "a pick with -m 1 carries what the merge brought in")
        with self.assertRaisesRegex(UsageError, red[:9]):
            release.red_hold(self.p, self.repo, release.published(self.repo, picks=[pick]), "fm ship")

    def test_a_merge_inherited_from_a_kept_red_holds_until_that_one_settles_and_names_both(self):
        from sampo import lanes, release
        old = self.rec("HEAD~1", "kept", classes=["suite exit 2"], fix="T-7")
        new = self.rec("HEAD", "inherited", classes=["suite exit 2"], culprit=old, fix="T-7")
        self.addCleanup(release.RED_WAIVED.clear)
        with self.assertRaisesRegex(UsageError, f"{new[:9]} .*behind the red merge {old[:9]}"):
            release.red_hold(self.p, self.repo, [new], "fm ship")
        with mock.patch.object(release.sys, "stdin", mock.Mock(isatty=lambda: True)), mock.patch("sampo.hitl.agent_session", return_value=""):
            release.waive_red(self.p, self.repo, [old], "known", "fm ship")
            with self.assertRaisesRegex(UsageError, new[:9]):
                release.red_hold(self.p, self.repo, [old, new], "fm ship")
            release.waive_red(self.p, self.repo, [new], "known too", "fm ship")
        self.assertEqual(c.ledger_events(self.p, ["release_red_waived"])[-1]["data"]["merges"][0]["culprit"], old)
        lanes.pm_set(self.p, old, state="settled")
        release.RED_WAIVED.clear()
        release.red_hold(self.p, self.repo, [new], "fm ship")
        self.assertEqual(set(release.RED_HOLDS), {"red", "conflict", *lanes.PM_KEPT}, "the two lists say the same")

    def test_an_agents_own_push_of_main_or_a_tag_is_refused_only_while_it_carries_a_red_merge(self):
        from sampo import lanes
        sh(self.repo, "tag", "v1.0.0")
        sh(self.repo, "tag", "v0.9.0", "HEAD~2")

        def said(cmd):
            r = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}})
            return "red on trunk" in r.stdout + r.stderr and "sampo ship" in r.stdout + r.stderr
        carry = ("git push origin HEAD:main", "git push origin work:refs/heads/main", "git push origin v1.0.0", "git push origin tag v1.0.0",
                 "git push origin HEAD:refs/tags/v2", "git push --tags", "gh release create v1.0.0")
        clean = ("git push origin work", "git push origin HEAD~2:main", "git push origin v0.9.0", "git push origin :old", "git push -n origin HEAD:main")
        for cmd in carry:
            self.assertFalse(said(cmd), f"nothing is red: {cmd}")
        self.rec("HEAD~1", "kept", classes=["test_x.K"], fix="T-77")
        for cmd in carry:
            self.assertTrue(said(cmd), cmd)
        for cmd in clean:
            self.assertFalse(said(cmd), cmd)
        lanes.pm_set(self.p, self.rev("HEAD~1"), state="settled")
        self.assertFalse(said(carry[0]), "its fix is on trunk")

    def red_said(self):
        """A function: the guard's refusal of a command line for a red merge, "" for none; a red one is on record below HEAD."""
        from sampo import hooks
        import fmguard as g
        self.rec("HEAD~1", "kept", classes=["test_x.K"], fix="T-77")
        ctx = g.Ctx(self.repo, self.repo, self.tmp, os.path.join(self.tmp, "none"))
        ctx.red_push = hooks._red_push

        def said(cmd):
            words = cmd.split()
            rows = g._check_git(words[0], words[1:], self.repo, ctx) + [("confirm", g._red_gh(words[1:], self.repo, ctx) if words[0] == "gh" else "")]
            return next((d for _, d in rows if d.endswith(g.RED_PUSH)), "")
        return said

    def test_each_spelling_of_the_same_push_is_asked_about(self):
        said = self.red_said()
        sh(self.repo, "branch", "-f", "main", "HEAD")
        sh(self.repo, "tag", "v1.0.0")
        for cmd in ("main", "main:heads/main", "HEAD:refs/heads/main", "heads/main", "refs/heads/main", "work:main", "@:main", "+main",
                    "tags/v1.0.0", "refs/tags/v1.0.0", "HEAD:tags/v2", "v1.0.0:v2", "refs/heads/*:refs/heads/*", "refs/tags/*", ":"):
            self.assertTrue(said("git push origin " + cmd), cmd)
        for cmd in ("git push -o -n origin main", "git push -on origin main", "git push --push-option -n origin main", "git push --repo origin --all",
                    "git push --dry-run --no-dry-run origin main", "git push --tag origin", "git push origin work --follow-tags",
                    "git send-pack origin main", "git send-pack origin", "git send-pack --stdin origin", "git push origin $X"):
            self.assertTrue(said(cmd), cmd)
        for cmd in ("git push -n origin main", "git push -qn origin main", "git push --dry origin main", "git push origin work", "git push origin work:heads/x",
                    "git push -d origin main", "git push origin :heads/main", "git send-pack --dry-run origin main", "git push origin HEAD~2:heads/main"):
            self.assertEqual(said(cmd), "", cmd)

    def test_a_bare_push_is_asked_about_what_the_configuration_sends(self):
        said = self.red_said()
        self.assertEqual(said("git push"), "", "the current branch is no default one")
        self.assertTrue(said("git -c remote.origin.push=HEAD:heads/main push"), "the line's own setting")
        sh(self.repo, "branch", "-f", "main", "HEAD")
        for key, value in (("remote.origin.push", "HEAD:main"), ("remote.origin.push", "refs/heads/*:refs/heads/*"), ("remote.origin.mirror", "true"),
                           ("push.default", "matching"), ("push.followTags", "true")):
            with self.subTest(key=key, value=value):
                if key == "push.followTags":
                    self.assertEqual(said("git push"), "", "no tag here yet")
                    sh(self.repo, "tag", "v1.0.0")
                sh(self.repo, "config", key, value)
                self.assertTrue(said("git push"))
                sh(self.repo, "config", "--unset", key)
        sh(self.repo, "config", "push.default", "upstream")
        sh(self.repo, "push", "-q", "origin", "HEAD~2:refs/heads/main")
        sh(self.repo, "branch", "-q", "--set-upstream-to", "origin/main", "work")
        self.assertTrue(said("git push"), "its upstream is main")

    def test_a_pull_request_merged_by_hand_is_asked_about_and_pr_train_is_named(self):
        import fmguard as g
        merges = ("gh pr merge 5 --merge", "gh pr -R o/r merge 5", "gh api -X PUT repos/o/r/pulls/5/merge", "gh api --method=POST repos/o/r/merges",
                  "gh api -XPATCH repos/o/r/git/refs/heads/main -f sha=1", "gh api graphql -f query=mutation{mergePullRequest(input:{})}")
        reads = ("gh pr view 5", "gh pr merge --help", "gh api repos/o/r/pulls/5/merge", "gh api repos/o/r/pulls", "gh pr list")
        said = self.red_said()
        for cmd in merges:
            self.assertTrue(said(cmd), cmd)
        for cmd in reads:
            self.assertEqual(said(cmd), "", cmd)
        block = g.Block("confirm", said(merges[0]))
        ctx = g.Ctx(self.repo, self.repo, self.tmp, os.path.join(self.tmp, "none"))
        self.assertIn("sampo pr train", g._message(block, ctx))
        self.assertIn("sampo ship", g._message(g.Block("confirm", said("git push origin HEAD:main")), ctx))
        self.assertTrue(g.unliftable("confirm", block.detail))
        self.rec("HEAD~1", "settled")
        for cmd in merges:
            self.assertEqual(said(cmd), "", "nothing is red")

    def test_the_force_and_delete_checks_read_the_full_name_too(self):
        import fmguard as g
        ctx = g.Ctx(self.repo, self.repo, self.tmp, os.path.join(self.tmp, "none"))
        for cmd in ("push -f origin work:heads/main", "push origin +work:heads/main", "push --force-w origin main", "push -qf origin main", "push origin :heads/main",
                    "push --del origin heads/main", "push -o x -f origin main"):
            got = g._check_git("git", cmd.split(), self.repo, ctx)
            self.assertEqual([k for k, _ in got], ["git-destructive"], cmd)
        for cmd in ("push -o -f origin main", "push origin :heads/x", "push -f origin tags/main"):
            self.assertEqual(g._check_git("git", cmd.split(), self.repo, ctx), [], cmd)

    def test_the_guard_reads_one_small_file_while_nothing_is_red(self):
        from sampo import hooks, lanes, release
        self.rec("HEAD~1", "green")
        for i in range(300):  # a busy project's records: the usual answer reads none of them
            c.write_atomic(os.path.join(lanes._pm_dir(self.p), f"{i:040x}.json"), json.dumps({"sha": f"{i:040x}", "state": "green", "n": i}),
                           durable=False)
        lanes.pm_stuck_line(self.p)  # as each sampo next does: it leaves the index
        cpu = []
        for _ in range(50):
            t0 = time.process_time()
            hooks._red_push(self.repo)
            cpu.append(1000 * (time.process_time() - t0))
        self.assertLess(sorted(cpu)[25], 5, "ms of CPU, the median push (0.07 when written)")
        with mock.patch.object(release, "red_push", side_effect=AssertionError("asked")), \
                mock.patch.object(c.subprocess, "run", side_effect=AssertionError("a process")), \
                mock.patch.object(c.subprocess, "Popen", side_effect=AssertionError("a process")):
            self.assertIsNone(hooks._red_push(self.repo))
        self.rec("HEAD", "kept")
        self.assertIsNotNone(hooks._red_push(self.repo), "the index is older than the records")
        lanes.pm_stuck_line(self.p)
        self.assertIsNotNone(hooks._red_push(self.repo))

    def test_only_a_person_with_a_reason_passes_it_and_the_record_says_so(self):
        from sampo import release
        sha = self.rec("HEAD~1", "kept", classes=["test_x.K"], fix="T-77")
        self.addCleanup(release.RED_WAIVED.clear)
        tty = mock.patch.object(release.sys, "stdin", mock.Mock(isatty=lambda: True))
        for agent, reason, said in (("an agent", "why not", "is a person's"), ("", "  ", "needs a reason")):
            with tty, mock.patch("sampo.hitl.agent_session", return_value=agent), self.assertRaisesRegex(UsageError, said):
                release.waive_red(self.p, self.repo, [sha], reason, "fm ship")
        with mock.patch("sampo.hitl.agent_session", return_value=""), mock.patch.object(release.sys, "stdin", mock.Mock(isatty=lambda: False)), \
                self.assertRaisesRegex(UsageError, "no person at a terminal"):
            release.waive_red(self.p, self.repo, [sha], "why not", "fm ship")
        r = self.ship("--head", "--red-ok", "why not")
        self.assertIn("is a person's, in their own terminal", r.stderr)
        self.assertNotIn("add c", self.main_log())
        with tty, mock.patch("sampo.hitl.agent_session", return_value=""):
            release.waive_red(self.p, self.repo, [sha], "the class is broken, not the code", "fm ship")
        release.red_hold(self.p, self.repo, [sha], "fm ship")
        (row,) = c.ledger_events(self.p, ["release_red_waived"])
        self.assertEqual((row["data"]["why"], [m["sha"] for m in row["data"]["merges"]]), ("the class is broken, not the code", [sha]))
        other = self.rec("HEAD", "kept")
        with self.assertRaisesRegex(UsageError, other[:9]):
            release.red_hold(self.p, self.repo, [sha, other], "fm ship")  # the word covers what it named

    def test_a_release_in_any_repo_asks_before_its_first_step_and_before_its_push(self):
        put(self.repo, "pyproject.toml", '[project]\nname = "x"\nversion = "0.1.0"\n')
        sh(self.repo, "add", "pyproject.toml")
        sh(self.repo, "commit", "-qm", "manifest")
        self.rec("HEAD~1", "kept", classes=["test_x.K"])
        r = self.fm("release", "0.2.0", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("is red on trunk", r.stderr)
        self.assertIn('version = "0.1.0"', read_text(os.path.join(self.repo, "pyproject.toml")))
        self.assertNotIn("step 1", r.stdout)

    def test_every_push_in_the_module_asks_the_hold_first(self):
        import ast
        from sampo import release
        tree = ast.parse(read_text(release.__file__))
        for fn in (n for n in tree.body if isinstance(n, ast.FunctionDef)):
            for inner in ast.walk(fn):
                if not isinstance(inner, ast.FunctionDef) or inner.name == "_push_main":
                    continue
                calls = [(n.lineno, n.func.id, n) for n in ast.walk(inner) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
                pushes = [ln for ln, name, n in calls if name == "_push_main" or (name == "_git" and any(
                    isinstance(a, ast.Constant) and a.value == "push" for a in n.args))]
                if pushes:
                    self.assertTrue([ln for ln, name, _ in calls if name == "red_hold" and ln < min(pushes)], inner.name)


class ShipResume(ShipRecordsCase):
    """T-6097: a ship cut at its deadline keeps the classes it never ran, and the next ship on the same tree runs only
    those; a verify running on the tree the ship is about to test is waited for and reused."""

    def cut(self):
        open(os.path.join(self.tmp, "cut"), "w").close()

    def test_a_deadline_cut_ship_records_what_it_left_and_the_next_ship_runs_only_that(self):
        self.cut()
        r = self.ship()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("add a", self.main_log(), "a cut run pushes nothing")
        keep = c.read_meta(c.find_project(self.repo)).get("ship_resume") or {}
        self.assertEqual(keep.get("not_run"), ["test_x.A", "test_y.B"])
        self.assertEqual(keep.get("target"), self.rev("HEAD"))
        os.remove(os.path.join(self.tmp, "cut"))
        self.commit("e")  # the head moved on: the next ship stays on the pinned commit
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), ["full", "only test_x.A test_y.B"], "the second ship ran only the classes not run")
        self.assertEqual(self.main_log()[:4], ["add d", "add c", "add b", "add a"])
        self.assertNotIn("add e", self.main_log())
        self.assertIn("resuming", r.stdout)
        self.assertFalse(c.read_meta(c.find_project(self.repo)).get("ship_resume"), "spent with the push")

        from sampo import lanes
        self.assertEqual(lanes.pm_full_passes(c.find_project(self.repo)), [],
                         "a resume ran a subset and cannot issue an uncached whole-suite receipt")

    def test_a_resume_on_another_tree_runs_the_whole_suite(self):
        self.cut()
        self.assertNotEqual(self.ship().returncode, 0)
        os.remove(os.path.join(self.tmp, "cut"))
        p = c.find_project(self.repo)
        keep = c.read_meta(p)["ship_resume"]
        c.update_meta(p, ship_resume={**keep, "tree": "0" * 40})  # what was left belongs to another tree
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.runs(), ["full", "full"])

    def test_a_concurrent_verify_on_the_tree_is_waited_for_and_reused(self):
        import threading
        sleeper = subprocess.Popen(["sleep", "60"])  # a real process: the record's pid answers while it runs
        self.addCleanup(sleeper.wait)
        self.addCleanup(sleeper.kill)
        sha = self.rec("HEAD", "running", pid=sleeper.pid, ticks=c.proc_ticks(sleeper.pid))

        def finish():
            from sampo import lanes
            p = c.find_project(self.repo)
            end = time.time() + 40
            while not c.read_meta(p).get("ship_testing") and time.time() < end:  # the ship reached its suite phase
                time.sleep(0.1)
            time.sleep(1.5)  # long enough for its wait to start
            lanes.pm_set(p, sha, state="green")
            sleeper.terminate()
        t = threading.Thread(target=finish, daemon=True)
        t.start()
        r = self.ship()
        t.join()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("waiting for", r.stdout + r.stderr)
        self.assertEqual(self.runs(), [], "the verify's result is reused: the ship ran nothing")
        self.assertEqual(self.main_log()[:4], ["add d", "add c", "add b", "add a"])


class RunnerNoMatchLine(ForemanTestCase):
    """T-12459, T-10769: the red-first refusal reads only run.py's own no-match line, and a missing runner is not clean."""

    def test_a_test_printing_the_no_match_words_is_not_the_runners_line(self):
        from sampo import release
        out = "run.py: no test matches test_a.A\nFAILED (failures=1)\n"
        self.assertIsNone(release._runner_no_match(out), "a run that ran is no no-match line")
        self.assertEqual(release._runner_no_match("run.py: no test matches test_a.A, test_b.B; did you mean -k x?\n"),
                         "test_a.A, test_b.B")

    def test_a_missing_runner_is_not_a_clean_changelog(self):
        from sampo import cli
        with mock.patch.object(cli.c, "run_command", return_value=(0, "")) as run:
            p = mock.Mock(root=self.tmp)
            self.assertFalse(cli._changelog_reads_clean(p), "no run.py: nothing read the CHANGELOG (fails closed)")
        run.assert_not_called()

    def test_the_ship_runs_tests_run_py_sandboxed_and_keeps_its_proof_key(self):  # T-14120
        from sampo import release
        cmd = "python3 plugin/tests/run.py test_release"
        self.assertEqual(release._sandboxed(cmd), cmd + " --sandbox")
        self.assertEqual(release._sandboxed(release._sandboxed(cmd)), cmd + " --sandbox", "already sandboxed: once")
        self.assertEqual(release._sandboxed("make test"), "make test", "a command that is not run.py is unchanged")
