"""T-1943: fm ship lands the unpushed commits on the remote's main from a scratch worktree, behind the publish grant."""
import json
import os
import re
import shlex
import subprocess
from unittest import mock

from helpers import KEY_SHIM, ForemanTestCase

from sampo import core as c


def sh(root, *a):
    return subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, check=True).stdout


class Ship(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.origin = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.origin], check=True)
        sh(self.repo, "remote", "add", "origin", self.origin)
        sh(self.repo, "push", "-q", "origin", "HEAD:main")
        sh(self.repo, "checkout", "-q", "-b", "work")
        for name in ("a", "b"):
            with open(os.path.join(self.repo, f"{name}.txt"), "w") as f:
                f.write(name + "\n")
            sh(self.repo, "add", f"{name}.txt")
            sh(self.repo, "commit", "-qm", f"add {name}")
        self.tid = json.loads(self.fm("task", "new", "land", "--type", "FEATURE", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", self.tid, "add", "land it")
        self.fm("task", "ac", self.tid, "add", "landed", "--verify", "true")
        self.fm("focus", self.tid)

    def grant(self):
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["allow"] = ["publish"]
        c.save_brief(p, b)

    def granted(self):
        return "publish" in (c.find_brief(c.find_project(self.repo), self.tid).meta.get("allow") or [])

    def main_log(self):
        return sh(self.origin, "log", "--format=%s", "main").split("\n")

    def ship(self, *a):
        return self.fm("ship", "--remote", "origin", *a, check=False)

    def forge_stubs(self, *names):
        """T-8907: fake forge CLIs first on PATH: each appends its argv as a JSON line to a log and prints a URL."""
        d = os.path.join(self.tmp, "forge-bin")
        os.makedirs(d, exist_ok=True)
        log = os.path.join(self.tmp, "forge-calls.jsonl")
        for name in names:
            path = os.path.join(d, name)
            with open(path, "w") as f:
                f.write("#!/usr/bin/env python3\nimport json, sys\n"
                        f"open({log!r}, 'a').write(json.dumps([{name!r}, sys.argv[1:]]) + '\\n')\n"
                        "print('https://forge.example/pr/1')\n")
            os.chmod(path, 0o755)
        return {"PATH": d + os.pathsep + os.environ["PATH"]}, log

    def forge_calls(self, log):
        if not os.path.exists(log):
            return []
        with open(log) as f:
            return [json.loads(line) for line in f if line.strip()]

    def origin_head(self):
        """origin/HEAD as a clone of a repo whose default is main has it: open_pr reads it, it guesses nothing."""
        sh(self.repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")

    def pushed(self):
        """The branch as a push leaves it: origin's tracking ref for foreman/ID, which open's branch check reads."""
        sh(self.repo, "update-ref", f"refs/remotes/origin/foreman/{self.tid}", "HEAD")

    def test_forge_default_branch_without_origin_head_asks_the_remote(self):  # T-8907
        """No origin/HEAD: the default branch comes from the remote's own answer (ls-remote --symref), not a guess."""
        from sampo import pr
        subprocess.run(["git", "-C", self.repo, "update-ref", "-d", "refs/remotes/origin/HEAD"], capture_output=True)
        self.assertEqual(pr.default_branch(c.find_project(self.repo)), "main")

    def test_forge_branch_never_pushed_refuses_before_the_grant_is_spent(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "https://gitlab.com/o/r.git")
        self.grant()
        self.origin_head()
        env, log = self.forge_stubs("gh", "glab")
        r = self.fm("pr", self.tid, "--open", env=env, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.forge_calls(log), [], "no request for a branch that was never pushed")
        self.assertTrue(self.granted(), "a refused open spends nothing")

    def test_forge_scp_remote_host_is_the_part_before_its_first_colon(self):  # T-8907
        from sampo import forge
        self.assertEqual(forge.host_of("evil:x@bitbucket.org:o/r.git"), "evil")
        self.assertIsNone(forge.kind("evil:x@bitbucket.org:o/r.git"))
        self.assertEqual(forge.kind("git@bitbucket.org:o/r.git"), "bitbucket")
        self.assertEqual(forge.kind("https://bob:pw@bitbucket.org:443/o/r.git"), "bitbucket")
        self.assertEqual(forge.repo_path("https://bob:pw@bitbucket.org:443/o/r.git"), "o/r")
        self.assertEqual(forge.repo_path("git@github.com:o/r.git"), "o/r")

    def test_forge_gitlab_host_env_takes_a_host_a_port_or_a_url(self):  # T-8907
        from sampo import forge
        for value in ("gitlab.corp.example", "gitlab.corp.example:8443", "https://gitlab.corp.example", "https://GitLab.Corp.Example/"):
            with mock.patch.dict(os.environ, {"GITLAB_HOST": value}):
                self.assertEqual(forge.kind("https://gitlab.corp.example/o/r.git"), "gitlab", value)
                self.assertIsNone(forge.kind("https://evil.example/o/r.git"), value)

    def test_forge_failure_after_the_spend_says_the_grant_was_spent(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "https://gitlab.com/o/r.git")
        self.grant()
        self.origin_head()
        self.pushed()
        from sampo import pr, cli
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        with mock.patch("sampo.forge._run", side_effect=cli.UsageError("glab mr create failed: not logged in")), \
                mock.patch("shutil.which", return_value="/usr/bin/glab"):
            with self.assertRaises(cli.UsageError) as cm:
                pr.open_pr(p, b, "## body")
        self.assertIn("spent", str(cm.exception))
        self.assertFalse(self.granted(), "the yes was spent before the failed call")

    def test_forge_bitbucket_reply_that_is_not_an_object_is_a_usage_error(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "https://bitbucket.org/o/r.git")
        self.grant()
        self.origin_head()
        self.pushed()
        from sampo import pr, cli
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        with mock.patch.dict(os.environ, {"BITBUCKET_TOKEN": "tok-123"}), \
                mock.patch("urllib.request.build_opener") as bo:
            bo.return_value.open.return_value.__enter__.return_value.read.return_value = b'["not", "a", "request"]'
            with self.assertRaises(cli.UsageError) as cm:
                pr.open_pr(p, b, "## body")
        self.assertIn("pull request object", str(cm.exception))

    def test_forge_no_origin_head_refuses_before_the_grant_is_spent(self):  # T-8907
        """A clone with no origin/HEAD doesn't know the default branch: fm refuses rather than open the request on a
        guessed 'main', and spends nothing."""
        sh(self.repo, "remote", "set-url", "origin", "https://gitlab.com/o/r.git")
        self.grant()
        env, log = self.forge_stubs("gh", "glab")
        r = self.fm("pr", self.tid, "--open", env=env, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.forge_calls(log), [], "no request is opened on a guessed branch")
        self.assertTrue(self.granted(), "a refused open spends nothing")

    def test_forge_unknown_gitlab_prefixed_host_refuses(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "https://gitlab.attacker.example/o/r.git")
        self.grant()
        self.origin_head()
        env, log = self.forge_stubs("gh", "glab")
        r = self.fm("pr", self.tid, "--open", env=env, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.forge_calls(log), [], "the title and body never reach a host that isn't GitLab")
        self.assertTrue(self.granted(), "a refused open spends nothing")

    def test_forge_bitbucket_path_with_dot_segments_refuses_before_the_grant_is_spent(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "https://bitbucket.org/o/../../../repositories/victim/secret.git")
        self.grant()
        self.origin_head()
        from sampo import pr
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        with mock.patch.dict(os.environ, {"BITBUCKET_TOKEN": "tok-123"}), \
                mock.patch("urllib.request.build_opener") as bo:
            with self.assertRaises(Exception):
                pr.open_pr(p, b, "## body")
        self.assertFalse(bo.called, "no request leaves with the token")
        self.assertTrue(self.granted(), "a refused open spends nothing")

    def test_forge_gitlab_origin_refuses_the_gh_only_pr_verbs(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "https://gitlab.com/o/r.git")
        self.grant()
        env, log = self.forge_stubs("gh", "glab")
        r = self.fm("pr", self.tid, "--post", env=env, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.forge_calls(log), [], "gh isn't called on a GitLab origin")
        self.assertTrue(self.granted(), "a refused verb spends nothing")

    def test_forge_glab_opens_a_merge_request_with_glab_and_spends_the_grant(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "https://gitlab.com/o/r.git")
        self.grant()
        self.origin_head()
        self.pushed()
        env, log = self.forge_stubs("gh", "glab")
        r = self.fm("pr", self.tid, "--open", env=env, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        calls = self.forge_calls(log)
        self.assertEqual([name for name, _ in calls], ["glab"], "a GitLab remote never calls gh")
        argv = calls[0][1]
        self.assertEqual(argv[:2], ["mr", "create"])
        self.assertEqual(argv[argv.index("--source-branch") + 1], f"foreman/{self.tid}")
        self.assertEqual(argv[argv.index("--target-branch") + 1], "main")
        self.assertEqual(argv[argv.index("--title") + 1], "land")
        self.assertIn(f"Sampo task {self.tid}", argv[argv.index("--description") + 1])
        self.assertFalse(self.granted(), "the yes covers one open")
        r = self.fm("pr", self.tid, "--open", env=env, check=False)
        self.assertNotEqual(r.returncode, 0, "a second open without a new yes is refused")
        self.assertEqual(len(self.forge_calls(log)), 1)

    def test_forge_glab_github_remote_still_uses_gh_pr_create(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "git@github.com:o/r.git")
        self.grant()
        self.origin_head()
        self.pushed()
        env, log = self.forge_stubs("gh", "glab")
        r = self.fm("pr", self.tid, "--open", env=env, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        calls = self.forge_calls(log)
        self.assertEqual([name for name, _ in calls], ["gh"], "a GitHub remote never calls glab")
        argv = calls[0][1]
        self.assertEqual(argv[:2], ["pr", "create"])
        self.assertEqual(argv[argv.index("--head") + 1], f"foreman/{self.tid}")
        self.assertEqual(argv[argv.index("--base") + 1], "main")

    def test_forge_bitbucket_opens_a_pull_request_over_the_rest_api_with_the_env_token(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "https://bitbucket.org/o/r.git")
        self.grant()
        self.origin_head()
        self.pushed()
        from sampo import pr
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        reply = {"links": {"html": {"href": "https://bitbucket.org/o/r/pull-requests/1"}}}
        with mock.patch.dict(os.environ, {"BITBUCKET_TOKEN": "tok-123"}), \
                mock.patch("urllib.request.build_opener") as bo:
            up = bo.return_value.open
            up.return_value.__enter__.return_value.read.return_value = json.dumps(reply).encode()
            url = pr.open_pr(p, b, "## body")
        self.assertEqual(url, "https://bitbucket.org/o/r/pull-requests/1")
        self.assertEqual(up.call_count, 1)
        from sampo import forge
        self.assertIs(bo.call_args[0][0], forge._NoRedirect, "the POST and its token never follow a redirect")
        req = up.call_args[0][0]
        self.assertEqual(req.full_url, "https://api.bitbucket.org/2.0/repositories/o/r/pullrequests")
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.get_header("Authorization"), "Bearer tok-123")
        sent = json.loads(req.data.decode())
        self.assertEqual(sent["source"]["branch"]["name"], f"foreman/{self.tid}")
        self.assertEqual(sent["destination"]["branch"]["name"], "main")
        self.assertFalse(self.granted(), "the yes covers one open")

    def test_forge_unknown_host_refuses_naming_the_supported_forges(self):  # T-8907
        sh(self.repo, "remote", "set-url", "origin", "https://example.org/o/r.git")
        self.grant()
        env, log = self.forge_stubs("gh", "glab")
        r = self.fm("pr", self.tid, "--open", env=env, check=False)
        self.assertNotEqual(r.returncode, 0)
        for name in ("github.com", "gitlab", "bitbucket"):
            self.assertIn(name, r.stdout + r.stderr)
        self.assertEqual(self.forge_calls(log), [])
        self.assertTrue(self.granted(), "a refused open spends nothing")

    def test_forge_oversized_argv_body_refuses_before_the_grant_is_spent(self):  # T-8907
        """A body past one argv string (128 KiB on Linux) can't reach gh or glab: refused before the grant is spent."""
        sh(self.repo, "remote", "set-url", "origin", "https://gitlab.com/o/r.git")
        self.grant()
        from sampo import pr, forge
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        with mock.patch("sampo.forge._run") as run, mock.patch("shutil.which", return_value="/usr/bin/glab"):
            with self.assertRaises(Exception) as cm:
                pr.open_pr(p, b, "x" * forge.ARG_MAX)  # exactly one byte too long for the NUL-terminated argv string
        self.assertIn("argv", str(cm.exception))
        self.assertFalse(run.called, "no forge call for an oversized body")
        self.assertTrue(self.granted(), "a refused open spends nothing")

    def test_a_ship_refused_by_known_trunk_reds_names_blocking_capture_in_next(self):
        """T-10254: a push refused by trunk's red classes waited six days with nothing in `sampo next` saying the open
        trunk-red capture was the one thing blocking it. Next names it with its age."""
        from sampo import eco
        p = c.find_project(self.repo)
        cap, new = eco.trunk_red_file(p, "Trunk red: test_docs.Agents\n\nthe class fails on trunk.",
                                      "Trunk red: test_docs.Agents", ["test_docs.Agents"])
        self.assertTrue(new)
        c.log_event(p, "ship_done", data={"outcome": "ok", "exit": 1, "red": ["test_docs.Agents"],
                                          "classes": ["test_docs.Agents"], "seconds": 3.0,
                                          "why": "refused: still red on unchanged inputs"})
        _, _, action = c.next_for(p)
        self.assertIn(cap.id, action, "the push's blocker is named")
        self.assertIn("waits on", action)
        self.assertRegex(action, r"open \d+ (h|d)\b", "with its age")

    def test_names_blocking_capture_is_the_one_for_the_refused_class(self):
        """T-10254: with two open trunk-red captures, Next names the one on the class the newest ship refused, not the
        oldest capture. T-7772: one standing FIX joins a second red set, so the older capture is closed first."""
        from sampo import cli, eco
        p = c.find_project(self.repo)
        old, _ = eco.trunk_red_file(p, "Trunk red: test_docs.Agents\n\nold.", "Trunk red: test_docs.Agents", ["test_docs.Agents"])
        cli.mutate(p, old.id, lambda x: x.meta.update(status="dropped"), "t", {})
        mine, _ = eco.trunk_red_file(p, "Trunk red: test_map.Tree\n\nnew.", "Trunk red: test_map.Tree", ["test_map.Tree"])
        c.log_event(p, "ship_done", data={"outcome": "ok", "exit": 1, "red": ["test_map.Tree"],
                                          "classes": ["test_map.Tree"], "seconds": 3.0, "why": "refused"})
        _, _, action = c.next_for(p)
        self.assertIn(mine.id, action)

    def test_a_legacy_capture_filed_before_the_classes_were_kept_is_named_by_its_title(self):
        """T-10254 review: the captures that blocked the push (T-10204, T-10217, T-10249) were filed before
        trunk_red_classes existed, so only their title names the class; Next must still name them."""
        from sampo import eco
        p = c.find_project(self.repo)
        cap, _ = eco.capture_once(p, "Trunk red: test_docs.Agents\n\nold capture.", "FIX", "trunk-red",
                                  key="Trunk red: test_docs.Agents")
        c.log_event(p, "ship_done", data={"outcome": "ok", "exit": 1, "red": ["test_docs.Agents"],
                                          "classes": ["test_docs.Agents"], "seconds": 3.0, "why": "refused"})
        _, _, action = c.next_for(p)
        self.assertIn(cap.id, action, "a legacy capture is named by its title")

    def test_the_test_run_is_marked_while_it_runs_and_waits_for_a_live_check(self):
        # T-1978: the ship's suite had no marker (a full fm check ran beside it) and ran beside a live check here
        import threading
        self.grant()
        p = c.find_project(self.repo)
        seen = os.path.join(self.tmp, "seen.json")
        busy = subprocess.Popen(["sleep", "2"])
        threading.Thread(target=busy.wait, daemon=True).start()
        c.update_meta(p, gates_running={"task": None, "pid": busy.pid, "at": c.now(), "root": p.root})
        r = self.ship("--test", f"cp {os.path.join(p.dir, 'meta.json')} {seen}")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("waiting for a running fm check", r.stdout + r.stderr)
        with open(seen) as f:
            self.assertEqual(json.load(f)["ship_testing"]["pid"] > 0, True)
        self.assertFalse(c.read_meta(p).get("ship_testing"), "cleared after the run")

    def test_the_default_fm_check_in_the_scratch_tree_never_waits_for_its_own_ship(self):
        # T-1978: the ship's marker names its scratch tree; the fm check it runs there must not wait 10 minutes on it
        self.grant()
        self.fm("check", "add", "true")
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("waiting for fm ship", r.stdout + r.stderr)
        self.assertIn("add b", self.main_log())

    def test_without_the_grant_nothing_is_pushed(self):
        r = self.ship("--test", "true")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("publish", r.stdout + r.stderr)
        self.assertNotIn("add a", self.main_log())

    def test_a_blank_test_command_is_refused_not_run_as_an_empty_pass(self):  # T-7212: shlex.split gave [], nice ran, exit 0
        self.grant()
        r = self.ship("--test", "   ")
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("no command", r.stdout + r.stderr)
        self.assertNotIn("add a", self.main_log(), "nothing was pushed")

    def test_ships_the_unpushed_commits_after_the_test_and_spends_the_grant(self):
        self.grant()
        status = sh(self.repo, "status", "--porcelain")
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add b", "add a"])
        tip = sh(self.origin, "rev-parse", "main").strip()
        self.assertIn(tip, r.stdout, "the pushed sha, for fm ci-watch --commit")
        self.assertEqual(sh(self.repo, "rev-parse", "refs/foreman/shipped-tip").strip(), tip,
                         "T-2527: fm ci-watch --last-ship reads the pushed main tip")
        self.assertIn("ci-watch", r.stdout)
        self.assertFalse(self.granted(), "the yes covers one push")
        self.assertEqual(sh(self.repo, "worktree", "list").count("\n"), 1, "the scratch worktree is gone")
        self.assertEqual(sh(self.repo, "status", "--porcelain"), status, "the working tree is untouched")
        r = self.ship("--test", "true")  # main has these changes now (by patch, not sha)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("nothing to ship", r.stdout)

    def test_chance_books_one_ship_bet_on_the_pushed_commit(self):  # T-2496
        self.grant()
        self.assertNotEqual(self.ship("--test", "true", "--chance", "150").returncode, 0)  # refused before any push
        self.assertTrue(self.granted())
        r = self.ship("--test", "true", "--chance", "85")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        tip = sh(self.origin, "rev-parse", "main").strip()
        rows = [json.loads(x) for x in open(os.path.join(c.find_project(self.repo).dir, "calibration.jsonl"))]
        self.assertEqual([(x["kind"], x["stated"], x["key"], x["task"]) for x in rows], [("ship", 85, tip[:12], self.tid)])
        self.assertIn("85%", r.stdout)

    def test_chance_far_from_the_ship_record_names_it_after_the_bet(self):  # T-2611
        with open(os.path.join(c.find_project(self.repo).dir, "calibration.jsonl"), "w") as f:
            for i in range(20):  # 20 earlier ship bets, all settled green by CI
                f.write(json.dumps({"ts": c.now(), "id": f"s{i}", "kind": "ship", "stated": 85, "base": None,
                                    "task": self.tid, "key": f"{i:012x}"}) + "\n")
                f.write(json.dumps({"ts": c.now(), "of": f"s{i}", "outcome": "held", "by": "seeded", "src": "ci"}) + "\n")
        self.grant()
        r = self.ship("--test", "true", "--chance", "80")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"Ship bet: 80%.*\nShip record: 20 of 20 ship bets held \(100%\); 80% sits 20 points under")

    def mover(self, rel):  # T-2511: a script the ship's test runs: someone else pushes a commit to main meanwhile
        script, other = os.path.join(self.tmp, f"move-{rel.replace('/', '-')}.sh"), os.path.join(self.tmp, "other")
        with open(script, "w") as f:
            f.write(f"set -e\nrm -rf {other}\ngit clone -q {self.origin} {other}\ncd {other}\n"
                    f"mkdir -p $(dirname {rel})\necho moved > {rel}\ngit add -A\n"
                    "git -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -qm 'tower update'\n"
                    "git push -q origin HEAD:main\n")
        return script

    def ci_ignores(self, *globs):  # T-2572: main's workflow names what CI never tests
        other = os.path.join(self.tmp, "ci")
        subprocess.run(["git", "clone", "-q", self.origin, other], check=True)
        os.makedirs(os.path.join(other, ".github", "workflows"))
        with open(os.path.join(other, ".github", "workflows", "test.yml"), "w") as f:
            f.write("on:\n  push:\n    paths-ignore:  # data\n" + "".join(f"      - {g}\n" for g in globs) + "jobs: {}\n")
        sh(other, "add", "-A")
        sh(other, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "ci")
        sh(other, "push", "-q", "origin", "HEAD:main")

    def test_a_main_that_moved_only_in_other_files_is_re_picked_and_pushed(self):  # T-2511
        self.ci_ignores("site/genesis/genesis.json", "site/genesis/gen-*/**")
        self.grant()
        r = self.ship("--test", f"sh {self.mover('site/genesis/genesis.json')}")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:3], ["add b", "add a", "tower update"])
        self.assertFalse(self.granted())

    def test_a_main_that_moved_only_in_the_daily_stats_and_cards_is_re_picked_and_pushed(self):  # T-4868
        # fm genesis live pushes the stats and the cards while a ship tests (a starved day), and test.yml's paths-ignore
        # lacks both: the move is data only, so the ship re-picks over it rather than losing the whole test run
        self.ci_ignores("site/genesis/genesis.json")
        self.grant()
        both = f"sh {self.mover('site/data/stats.json')} && sh {self.mover('site/cards/index.html')}"
        r = self.ship("--test", f"sh -c {shlex.quote(both)}")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("re-picked onto it", r.stdout)
        self.assertEqual(self.main_log()[:4], ["add b", "add a", "tower update", "tower update"])
        self.assertEqual(sh(self.origin, "show", "main:site/data/stats.json"), "moved\n")
        self.assertEqual(sh(self.origin, "show", "main:site/cards/index.html"), "moved\n")
        self.assertFalse(self.granted())

    def test_a_move_in_a_file_ci_tests_refuses_though_no_shipped_file_moved(self):  # T-2572
        self.ci_ignores("site/genesis/genesis.json")
        self.grant()
        r = self.ship("--test", f"sh {self.mover('lib/other.py')}")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("files CI tests", r.stdout + r.stderr)
        self.assertTrue(self.granted())

    def test_without_a_workflow_every_file_move_refuses(self):  # T-2572
        self.grant()
        r = self.ship("--test", f"sh {self.mover('site/genesis/genesis.json')}")
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue(self.granted())

    def test_ci_globs_follow_github_rules(self):  # T-2572
        from sampo import release
        g = release._glob_re
        self.assertTrue(g("site/genesis/gen-*/**").match("site/genesis/gen-2/a/b.md"))
        self.assertFalse(g("site/genesis/gen-*/**").match("site/x.md"))
        self.assertFalse(g("site/genesis/*.md").match("site/genesis/gen-2/x.md"))
        self.assertTrue(g("'site/genesis/*.md'").match("site/genesis/frame.md"))

    def test_the_repos_ci_skips_every_tower_data_file_but_tests_the_page_code(self):
        # T-3439: the tower began publishing moons-catalogue shards that test.yml still tested, so every ship's 20-40
        # min window met a tower push "in files CI tests" and nothing reached GitHub for a night
        import shutil
        from helpers import PLUGIN
        from sampo import release
        root = os.path.dirname(PLUGIN)
        os.makedirs(os.path.join(self.repo, ".github", "workflows"))
        shutil.copy(os.path.join(root, ".github", "workflows", "test.yml"), os.path.join(self.repo, ".github", "workflows"))
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", "the real workflow")
        ignored = release._ci_ignored(self.repo, "HEAD")
        files = sh(root, "ls-files", "site/genesis").split() + ["site/genesis/moons-catalogue-999.json"]
        data = [f for f in files if f.endswith((".json", ".md"))]
        self.assertTrue(data and len(data) < len(files), files)
        for f in files:
            self.assertEqual(any(g.match(f) for g in ignored), f in data, f)

    def test_a_tower_move_ships_when_the_pushed_trees_ci_skips_it(self):
        # T-3439: GitHub runs the pushed commit's workflow, so its globs decide, not the moved main's (which had none)
        os.makedirs(os.path.join(self.repo, ".github", "workflows"))
        with open(os.path.join(self.repo, ".github", "workflows", "test.yml"), "w") as f:
            f.write("on:\n  push:\n    paths-ignore:\n      - site/genesis/moons-catalogue*.json\njobs: {}\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", "ci")
        self.grant()
        r = self.ship("--test", f"sh {self.mover('site/genesis/moons-catalogue-001.json')}")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:4], ["ci", "add b", "add a", "tower update"])

    FAILS = "sh -c 'exit 1'"  # T-3468: the gate on record passed; run again here it would fail, so a ship shows reuse

    def _gated_with_a_tower_move(self, rel, gated=True):
        """T-3468: main's CI (which this branch shares) skips the moons shards; main then took a tower move in rel;
        HEAD's code tree passed the gates (as a train records it) or not."""
        self.ci_ignores("site/genesis/moons-catalogue*.json")
        sh(self.repo, "fetch", "-q", "origin", "main")
        sh(self.repo, "rebase", "-q", "origin/main")  # the workflow is main's, not one of the shipped commits
        subprocess.run(["sh", self.mover(rel)], check=True, capture_output=True)
        self.fm("check", "add", self.FAILS)
        p = c.find_project(self.repo)
        tree = sh(self.repo, "rev-parse", "HEAD^{tree}").strip()
        if gated:
            with mock.patch.dict(os.environ, {"PYTHONPATH": KEY_SHIM}):  # the env the ship's fm child runs in (env_id, T-11020)
                env = c.env_id()
            c.log_event(p, "check_run", data={"tree": tree[:12], "code_tree": c.code_tree(self.repo, tree),
                                              "env": env, "train": [self.tid],
                                              "results": [{"cmd": self.FAILS, "exit": 0, "s": 1.0}]})
        self.grant()

    def test_a_ship_reuses_the_gates_pass_when_only_ci_skipped_tower_files_differ(self):
        # T-3468: after a train gated these very files, the ship ran the whole suite again (14-20 min) on them
        self._gated_with_a_tower_move("site/genesis/moons-catalogue-002.json")
        r = self.ship("--test", self.FAILS)  # a run would fail: the reuse is what ships
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("reusing the gates' pass", r.stdout)
        self.assertEqual(self.main_log()[:3], ["add b", "add a", "tower update"])

    def test_no_pass_or_a_tested_file_moved_runs_the_suite(self):
        self._gated_with_a_tower_move("site/genesis/moons-catalogue-002.json", gated=False)
        r = self.ship("--test", self.FAILS)
        self.assertNotEqual(r.returncode, 0, "no gates pass on record: the suite runs and fails")
        self.assertNotIn("reusing the gates' pass", r.stdout)

    def test_a_tower_move_in_a_file_tests_read_runs_the_suite(self):
        self._gated_with_a_tower_move("site/genesis/stats.json")  # not CI-skipped: test_docs reads the stats
        r = self.ship("--test", self.FAILS)  # T-3533: no affected command here, so its tests can't be picked
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("reusing the gates' pass", r.stdout)

    def _gated_with_a_linked_test(self, rel, template):
        """T-3533: a test linked (map-links) to the tower's stats, an affected runner that logs what it ran."""
        with open(os.path.join(self.repo, "test_stats.py"), "w") as f:
            f.write("# map-links: site/genesis/stats.json\n")
        sh(self.repo, "add", "test_stats.py")
        sh(self.repo, "commit", "-qm", "add test_stats")
        self.ran = os.path.join(self.tmp, "affected-ran")
        self.fm("check", "affected", f"echo {{tests}} >> {self.ran}; {template}")
        self._gated_with_a_tower_move(rel)
        return self.ship("--test", self.FAILS)  # the suite would fail: only a reuse ships

    def test_a_stats_only_difference_runs_its_affected_tests_not_the_suite(self):
        # T-3533: the tower's daily stats.json (which tests read) made every ship rerun the whole suite (17-25 min)
        r = self._gated_with_a_linked_test("site/genesis/stats.json", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("reusing the gates' pass", r.stdout)
        self.assertIn("site/genesis/stats.json", r.stdout)
        self.assertIn("test_stats.py", r.stdout)
        with open(self.ran) as f:
            self.assertEqual(f.read().split(), ["test_stats.py"], "the stats' tests ran once, not the range's")
        self.assertEqual(self.main_log()[:4], ["add test_stats", "add b", "add a", "tower update"])

    def test_a_red_affected_run_on_a_stats_difference_stops_the_ship(self):  # T-3533
        r = self._gated_with_a_linked_test("site/genesis/stats.json", "echo 'FAIL: test_x (test_stats.Cls.test_x)'; exit 1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("affected tests failed", r.stdout + r.stderr)
        self.assertNotIn("reusing the gates' pass", r.stdout)
        self.assertNotIn("add a", self.main_log())
        self.assertTrue(self.granted())

    def test_a_code_difference_still_runs_the_suite(self):  # T-3533
        r = self._gated_with_a_linked_test("plugin/lib/sampo/stats.py", "true")
        self.assertNotEqual(r.returncode, 0, "a plugin .py moved: the suite runs and fails")
        self.assertNotIn("reusing the gates' pass", r.stdout)

    def test_a_ship_test_other_than_the_gates_still_runs(self):
        # review: a saved or given --test (another runtime's suite) is not what the gates ran
        self._gated_with_a_tower_move("site/genesis/moons-catalogue-002.json")
        r = self.ship("--test", "false")
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("reusing the gates' pass", r.stdout)

    def test_a_saved_ship_test_gets_the_guards_checks_before_it_runs(self):
        # T-4240 review: --test is saved in git config and a later bare `fm ship` ran it unread by the guard
        self.grant()
        gone = os.path.join(os.path.expanduser("~"), "fm-t4240-never-there")
        sh(self.repo, "config", "--local", "foreman.shiptest", f"rm -rf {gone}")
        r = self.ship()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("won't run", r.stdout + r.stderr)
        self.assertNotIn("add b", self.main_log(), "nothing was pushed")

    def test_a_saved_ship_test_with_a_hash_comment_is_judged_as_shipped(self):
        # T-4240 review: the guard's shell reading cut at a ` #`, which shlex.split keeps as an argument, so the rest ran.
        # T-7922: the hidden part must be one that runs: `env -u #x` unsets a variable named '#x' and runs rm, where a
        # `true # rm …` only hands rm's words to true (inert, and the guard now reads it so)
        self.grant()
        gone = os.path.join(os.path.expanduser("~"), "fm-t4240-never-there")
        sh(self.repo, "config", "--local", "foreman.shiptest", f"env -u #x rm -rf {gone}")
        r = self.ship()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("won't run", r.stdout + r.stderr)
        self.assertNotIn("add b", self.main_log(), "nothing was pushed")

    def test_a_main_that_moved_in_a_shipped_file_still_refuses(self):  # T-2511
        self.grant()
        r = self.ship("--test", f"sh {self.mover('a.txt')}")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("moved while testing", r.stdout + r.stderr)
        self.assertTrue(self.granted())

    def test_ship_on_a_named_tasks_grant(self):
        # T-2007: a finished task ships on its own grant: no separate ship task focused to hold one
        r = self.ship("--task", self.tid.lower(), "--test", "true")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f"{self.tid} has no publish grant", r.stdout + r.stderr)
        self.assertNotIn("add a", self.main_log())
        r = self.ship("--task", "T-9999", "--test", "true")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no task T-9999", r.stdout + r.stderr)
        self.grant()
        other = json.loads(self.fm("task", "new", "other", "--type", "CLEAN", "--tier", "S", "--ac", "x :: true",
                                    "--step", "x", "--json").stdout)["id"]
        self.fm("checkpoint")
        self.fm("focus", other)  # the active task has no grant; the named one does
        r = self.ship("--task", self.tid, "--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add b", "add a"])
        self.assertFalse(self.granted(), "the named task's yes is spent")

    def test_check_says_whether_main_has_the_commits_without_the_grant(self):
        # T-1960: a ship task's verify was git log -n3 | grep, which a later ship pushes out of view
        first = sh(self.repo, "rev-parse", "HEAD~1").strip()
        r = self.ship("--check")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("add a", r.stdout)
        self.grant()
        self.assertEqual(self.ship(first, "--test", "true").returncode, 0)
        self.assertTrue(self.granted() is False)
        self.assertEqual(self.ship("--check", first).returncode, 0)
        r = self.ship("--check")
        self.assertEqual(r.returncode, 1, "add b is still missing")
        self.assertIn("add b", r.stdout)
        self.assertNotRegex(r.stdout, r"\badd a\b", "a word: a hash ending in 'add' before 'add b' reads as 'add a'")

    def test_a_merge_that_changes_nothing_is_skipped_not_a_refusal(self):  # T-4087
        # the rebuilt T-3482 merge 0c9ebfa1 (2026-11-09) changed nothing against its first parent and stopped every ship
        self.grant()
        self.assertEqual(self.ship("--test", "true").returncode, 0)
        self.grant()
        sh(self.repo, "branch", "side", "HEAD~1")
        tree = sh(self.repo, "rev-parse", "HEAD^{tree}").strip()
        merge = sh(self.repo, "commit-tree", tree, "-p", "HEAD", "-p", "side", "-m", "empty merge").strip()
        sh(self.repo, "merge", "-q", "--ff-only", merge)
        with open(os.path.join(self.repo, "c.txt"), "w") as f:
            f.write("c\n")
        sh(self.repo, "add", "c.txt")
        sh(self.repo, "commit", "-qm", "add c")
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:3], ["add c", "add b", "add a"], "the empty merge adds no commit to main")
        self.assertEqual(sh(self.repo, "worktree", "list").count("\n"), 1, "the scratch worktree is gone")

    def test_a_named_commit_ships_alone(self):
        self.grant()
        first = sh(self.repo, "rev-parse", "HEAD~1").strip()
        r = self.ship(first, "--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[0], "add a")
        self.assertNotIn("add b", self.main_log())

    def test_a_failed_test_pushes_nothing_and_keeps_the_grant(self):
        self.grant()
        r = self.ship("--test", "false")
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("add a", self.main_log())
        self.assertTrue(self.granted())
        self.assertEqual(sh(self.repo, "worktree", "list").count("\n"), 1)

    def verified(self, rev, cmd=None):
        """T-3666: the post-merge verify's clean uncached run on rev's tree, as pm_verify records it."""
        from sampo import lanes
        sha = sh(self.repo, "rev-parse", rev).strip()
        with mock.patch.dict(os.environ, {"PYTHONPATH": KEY_SHIM}):  # the env the ship's fm child runs in (env_id, T-11020)
            lanes.pm_full_pass(c.find_project(self.repo), self.repo, sha, cmd or self.FAILS)
        return sha

    def test_a_verified_commit_older_than_head_ships_without_the_suite(self):
        # T-3666: every ship ran the whole suite on HEAD (~80 CPU-min), a tree the verify had almost never run yet
        self.grant()
        first = self.verified("HEAD~1")
        r = self.ship("--test", self.FAILS + " -j 6")  # a run would fail; the job count runs the same tests
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[0], "add a")
        self.assertNotIn("add b", self.main_log(), "the unverified commit waits")
        self.assertIn(f"shipping {first[:9]}", r.stdout)
        self.assertIn("1 newer commit", r.stdout)
        self.assertIn("reusing the post-merge verify's full run", r.stdout)
        self.assertEqual(sh(self.repo, "rev-parse", "refs/foreman/shipped").strip(), first)
        self.grant()  # nothing newer verified: the next ship tests HEAD and lands the rest
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add b", "add a"])

    def test_a_verified_commit_at_head_ships_everything_without_the_suite(self):  # T-3666
        self.grant()
        self.verified("HEAD")
        r = self.ship("--test", self.FAILS)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add b", "add a"])
        self.assertIn("reusing the post-merge verify's full run", r.stdout)

    def test_no_verified_commit_newer_than_main_tests_head(self):  # T-3666
        self.grant()
        self.verified("origin/main")
        r = self.ship("--test", self.FAILS)
        self.assertNotEqual(r.returncode, 0, "the suite ran on HEAD and failed")
        self.assertNotIn("add a", self.main_log())
        self.assertNotIn("post-merge verify", r.stdout)

    def test_head_flag_tests_head(self):  # T-3666
        self.grant()
        self.verified("HEAD~1")
        r = self.ship("--head", "--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add b", "add a"])
        self.assertNotIn("post-merge verify", r.stdout)

    def test_another_suite_command_or_env_or_a_stale_pass_tests_head(self):  # T-3666
        from sampo import lanes
        p = c.find_project(self.repo)
        self.grant()
        self.verified("HEAD~1", "python3 plugin/tests/run.py")  # another suite than the ship's
        self.verified("HEAD~1")
        self.verified("HEAD~1")
        path = os.path.join(p.dir, "postmerge", ".full.json")
        with open(path) as f:
            rows = json.load(f)
        rows[1]["env"], rows[2]["at"] = "another-python", "2026-01-01T00:00:00Z"
        c.write_atomic(path, json.dumps(rows))
        self.assertEqual(len(lanes.pm_full_passes(p)), 3)
        r = self.ship("--test", self.FAILS)
        self.assertNotEqual(r.returncode, 0, "no pass holds: the suite ran on HEAD and failed")
        self.assertNotIn("add a", self.main_log())
        self.assertNotIn("post-merge verify", r.stdout)

    def test_the_default_fm_check_tests_head(self):  # T-3666: its lint gates are no part of the verify's suite
        self.grant()
        self.fm("check", "add", "false")
        self.verified("HEAD~1", "")
        r = self.ship()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("add a", self.main_log())
        self.assertNotIn("post-merge verify", r.stdout)

    def test_the_private_scan_still_runs_on_the_verified_commit(self):  # T-3666
        self.grant()
        self.fm("private", "add", "*.home.example-private.test")
        with open(os.path.join(self.repo, "c.txt"), "w") as f:
            f.write("url = http://llm.home.example-private.test/v1\n")
        sh(self.repo, "add", "c.txt")
        sh(self.repo, "commit", "-qm", "add c")
        leak = self.verified("HEAD")
        with open(os.path.join(self.repo, "d.txt"), "w") as f:
            f.write("d\n")
        sh(self.repo, "add", "d.txt")
        sh(self.repo, "commit", "-qm", "add d")
        r = self.ship("--test", self.FAILS)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn(f"shipping {leak[:9]}", out)
        self.assertIn("c.txt", out)
        self.assertIn("private term", out)
        self.assertNotIn("add a", self.main_log())
        self.assertTrue(self.granted())

    def test_a_term_list_that_cannot_be_read_refuses_the_ship_before_the_tests_run(self):  # T-4785 (d): it passed, silently
        self.grant()
        from sampo import core as c
        os.makedirs(c.state_dir(), exist_ok=True)
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
            f.write("{not json")
        ran = os.path.join(self.tmp, "ran")
        r = self.ship("--test", f"touch {ran}")
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("term list", out)
        self.assertNotIn(c.PRIVATE_TERMS, out, "no path in the line")
        self.assertFalse(os.path.exists(ran), "refused before the tests run")
        self.assertNotIn("add a", self.main_log())
        self.assertTrue(self.granted(), "the grant is kept for the next try")

    def test_no_term_list_is_said_at_ship_and_the_ship_goes_on(self):  # T-4785 (d)
        self.grant()
        r = self.ship("--test", "true")
        self.assertIn("the private-term check had no term list", r.stdout + r.stderr)

    def test_a_private_term_or_a_secret_value_in_the_shipped_commits_or_tree_refuses_naming_where(self):  # T-3529
        self.grant()
        self.fm("private", "add", "*.home.example-private.test")
        with open(os.path.join(self.repo, "c.txt"), "w") as f:
            f.write("url = http://llm.home.example-private.test/v1\n")
        sh(self.repo, "add", "c.txt")
        sh(self.repo, "commit", "-qm", "add c")
        leak = sh(self.repo, "rev-parse", "HEAD").strip()
        ran = os.path.join(self.tmp, "ran")
        r = self.ship("--test", f"touch {ran}")
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("c.txt", out)
        self.assertIn(leak[:8], out, "the commit that added it")
        self.assertIn("private term", out)
        self.assertNotIn("example-private", out, "the term itself is never printed")
        self.assertIn("ship again", out, "how to fix")
        self.assertFalse(os.path.exists(ran), "refused before the tests run")
        self.assertNotIn("add a", self.main_log())
        self.assertTrue(self.granted())
        sh(self.repo, "reset", "-q", "--hard", "HEAD~1")  # a redaction after it ships as one commit (T-3999, below)
        secrets = os.path.join(self.tmp, "secrets.env")
        with open(secrets, "w") as f:
            f.write("export FIXTURE_TOKEN='fixture-value-0123456789'\nSHORT=abc\nBASE_URL=http://127.0.0.1:11434/v1\n")
        os.chmod(secrets, 0o600)
        def commit(name, text, msg):  # a file each: an empty commit doesn't cherry-pick
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(text)
            sh(self.repo, "add", name)
            sh(self.repo, "commit", "-qm", msg)
        commit("d.txt", "base_url = http://127.0.0.1:11434/v1\n", "local model")
        env = {"FOREMAN_SECRETS": secrets}
        r = self.fm("ship", "--remote", "origin", "--test", "true", check=False, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)  # a URL line names no secret
        self.grant()
        commit("e.txt", "e\n", "token fixture-value-0123456789")
        commit("f.txt", "token = fixture-value-0123456789\n", "add f")
        r = self.fm("ship", "--remote", "origin", "--test", "true", check=False, env=env)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn(sh(self.repo, "rev-parse", "HEAD").strip()[:8], out)
        self.assertIn("secrets-file value", out)
        self.assertIn("f.txt", out)
        self.assertNotIn("fixture-value", out)
        self.assertNotIn("token", self.main_log()[0])
        self.assertTrue(self.granted())
        sh(self.repo, "reset", "-q", "--hard", "HEAD~1")  # T-3999: only a message holds it: main gets the work without it
        r = self.fm("ship", "--remote", "origin", "--test", "true", check=False, env=env)
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        self.assertNotIn("fixture-value", out + sh(self.origin, "log", "-p", "--format=%B", "main"))

    def test_a_term_a_later_commit_removed_ships_as_one_commit_with_the_clean_tree(self):  # T-3999
        # a builder's test named a real remote; ship refused every run after it until a history rewrite, which every
        # lane based on the branch would conflict with. Now main gets the clean tree as one commit
        self.grant()
        self.fm("private", "add", "*.home.example-private.test")
        def commit(name, text, msg):
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(text)
            sh(self.repo, "add", name)
            sh(self.repo, "commit", "-qm", msg)
        commit("c.txt", "url = http://llm.home.example-private.test/v1\n", "add c")
        leak = sh(self.repo, "rev-parse", "HEAD").strip()
        commit("d.txt", "d\n", "add d")
        commit("c.txt", "url = http://<host>/v1\n", "redact c")
        r = self.ship("--test", "true")
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        self.assertIn(f"commit {leak[:8]} held a private term the tree to push no longer has: main gets ", out)
        self.assertNotIn("example-private", out)
        squashed = self.main_log()[0]
        self.assertRegex(squashed, r"^Sampo: \d+ commits in one commit \(a private term in 1 of them, left out\)$")
        pushed = sh(self.origin, "log", "-p", "--format=%B", "main")
        self.assertNotIn("example-private", pushed, "no commit main received holds the term")
        self.assertIn("- add d", pushed)
        self.assertIn("- redact c", pushed)
        self.assertNotIn("- add c", pushed, "the subject of a commit that held it is left out")
        self.assertEqual(sh(self.origin, "show", "main:c.txt"), "url = http://<host>/v1\n")
        self.assertFalse(self.granted(), "one push, one grant")
        self.grant()  # the next ship starts after the squashed range, one pick each again
        commit("e.txt", "e\n", "add e")
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add e", squashed])
        self.grant()  # a term still in the tree to push refuses as before, squash or not
        commit("f.txt", "url = http://llm.home.example-private.test/v1\n", "add f")
        commit("g.txt", "g\n", "add g")
        r = self.ship("--test", "true")
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("f.txt", out)
        self.assertNotIn("in one commit", out)
        self.assertEqual(self.main_log()[0], "add e")

    def test_the_private_scan_never_puts_a_term_or_a_secret_on_gits_command_line(self):  # T-3529 review
        # argv shows in ps and /proc/<pid>/cmdline to anyone on the machine: needles go through a 0600 pattern file
        from unittest import mock
        from sampo import cli, release
        secrets = os.path.join(self.tmp, "secrets.env")
        with open(secrets, "w") as f:
            f.write("FIXTURE_TOKEN=fixture-value-0123456789\n")
        os.chmod(secrets, 0o600)
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
            json.dump(["*.home.example-private.test"], f)
        os.makedirs(os.path.join(self.repo, "hosts", "llm.home.example-private.test"))
        for rel, text in (("c.txt", "key fixture-value-0123456789\n"), ("hosts/llm.home.example-private.test/notes.md", "n\n")):
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", "leak")
        tip, seen, real = sh(self.repo, "rev-parse", "HEAD").strip(), [], c._git
        def spy(root, *a, **kw):
            seen.append(a)
            return real(root, *a, **kw)
        with mock.patch.dict(os.environ, {"FOREMAN_SECRETS": secrets}), mock.patch.object(c, "_git", spy):
            with self.assertRaises(cli.UsageError) as e:
                release._refuse_private(self.repo, [tip], tip)
        msg = str(e.exception)
        self.assertIn("c.txt", msg)
        self.assertIn("hosts/<host>/notes.md", msg, "a path holding a term is named redacted")
        self.assertIn(tip[:8], msg)
        self.assertTrue(any("grep" in a for a in seen))
        argv = "\0".join(x for a in seen for x in a).lower()
        for needle in ("example-private", "fixture-value"):
            self.assertNotIn(needle, argv)
            self.assertNotIn(needle, msg)
        seen.clear()  # T-3551: the tower's touched files go to git grep as the pathspec, unless one holds a needle
        with mock.patch.dict(os.environ, {"FOREMAN_SECRETS": secrets}), mock.patch.object(c, "_git", spy):
            self.assertEqual(release._private_hits(self.repo, [], tip, {"c.txt"}), ([], ["c.txt"]))
            self.assertIn(":(literal)c.txt", [x for a in seen if "grep" in a for x in a])
            seen.clear()
            got = release._private_hits(self.repo, [], tip, {"c.txt", "hosts/llm.home.example-private.test/notes.md"})
        self.assertEqual(got, ([], ["c.txt", "hosts/<host>/notes.md"]))
        self.assertNotIn("example-private", "\0".join(x for a in seen for x in a).lower())

    def test_a_tree_changed_after_the_tests_ran_refuses_with_both_hashes(self):  # T-2642
        self.grant()
        r = self.ship("--test", "sh -c 'echo x > c.txt && git add c.txt && git -c user.name=t -c user.email=t@t commit -qm sneak'")
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("tree", out)
        self.assertRegex(out, r"[0-9a-f]{40}.*[0-9a-f]{40}")
        self.assertNotIn("add a", self.main_log())
        self.assertNotIn("sneak", self.main_log())
        self.assertTrue(self.granted())

    def affected_ship(self, template):
        # T-2323: a changed test file in the range, and a stubbed affected runner; the full suite writes a marker
        self.grant()
        with open(os.path.join(self.repo, "test_new.py"), "w") as f:
            f.write("x = 1\n")
        sh(self.repo, "add", "test_new.py")
        sh(self.repo, "commit", "-qm", "add test_new")
        self.fm("check", "affected", template)
        self.marker = os.path.join(self.tmp, "full-ran")
        return self.ship("--test", f"touch {self.marker}")

    def test_a_red_affected_run_stops_the_ship_before_the_full_suite_naming_the_class(self):
        r = self.affected_ship("echo {tests}; echo 'FAIL: test_x (test_new.Cls.test_x)'; exit 1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("affected tests failed", r.stdout + r.stderr)
        self.assertIn("test_new.Cls", r.stdout + r.stderr)
        self.assertFalse(os.path.exists(self.marker), "the full suite never started")
        self.assertNotIn("add test_new", self.main_log())
        self.assertTrue(self.granted())

    def test_a_green_affected_run_goes_on_to_the_full_suite(self):
        r = self.affected_ship("echo {tests}")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(self.marker))
        self.assertIn("add test_new", self.main_log())

    def test_a_red_test_captures_one_baseline_task_naming_the_failing_test(self):
        # T-2255: the ship's red run files what fm check would, once per failing set, and still pushes nothing
        self.grant()
        red = "sh -c 'echo \"FAIL: test_x (test_mod.Cls.test_x)\"; echo Ran 1 test; echo \"FAILED (failures=1)\"; exit 1'"
        r = self.ship("--test", red)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("FAIL: test_x", r.stdout)  # still streamed
        self.assertNotIn("add a", self.main_log())
        self.assertTrue(self.granted())
        p = c.find_project(self.repo)
        base = [b for b in c.load_briefs(p) if b.meta.get("baseline")]
        self.assertEqual(len(base), 1)
        self.assertEqual(base[0].meta.get("priority"), "urgent")
        self.assertIn("fails test_mod.Cls.test_x.", base[0].section("Raw request"))
        self.assertIn(base[0].id, r.stderr + r.stdout)
        self.ship("--test", red)
        self.assertEqual(len([b for b in c.load_briefs(p) if b.meta.get("baseline")]), 1)

    def base(self):
        return [b for b in c.load_briefs(c.find_project(self.repo)) if b.meta.get("baseline")]

    def test_a_background_process_holding_the_output_doesnt_hang_the_ship(self):
        import time
        self.grant()
        t = time.time()
        r = self.ship("--test", "sh -c 'sleep 30 & exit 1'")
        self.assertNotEqual(r.returncode, 0)
        self.assertLess(time.time() - t, 20)  # wall clock: a ship child must not wait out its background sleeper
        self.assertNotIn("add a", self.main_log())

    def test_a_failing_name_is_cleaned_and_cut_before_it_is_written(self):
        self.grant()
        out = os.path.join(self.tmp, "out.txt")  # a file, so the 10k name isn't also in the command
        with open(out, "w") as f:
            f.write("FAILED t.py::test_x_" + "y" * 10000 + "\x1b[31mz\n")
        red = f"sh -c 'cat {out}; exit 1'"
        r = self.ship("--test", red)
        self.assertTrue(self.base(), r.stdout[-300:] + r.stderr[-500:])
        text = self.base()[0].section("Raw request")
        self.assertNotIn("\x1b", text)
        self.assertLess(len(text), 1500)

    def test_an_environment_failure_captures_nothing(self):
        self.grant()
        red = "sh -c 'echo \"FAIL: test_x (m.C.test_x)\"; echo \"No space left on device\"; exit 1'"
        r = self.ship("--test", red)
        self.assertIn("the test failed in the scratch tree", r.stderr + r.stdout)
        self.assertFalse(self.base())

    def rerun_ship(self, alone, affected=None, more=None):
        # T-3435: a red class is rerun alone (FM_POSTMERGE_RERUN is the seam); green alone is a flake
        self.grant()
        if affected:
            with open(os.path.join(self.repo, "test_new.py"), "w") as f:
                f.write("x = 1\n")
            sh(self.repo, "add", "test_new.py")
            sh(self.repo, "commit", "-qm", "add test_new")
            self.fm("check", "affected", "--literal", affected)  # T-3416: a stub with no {tests} needs --literal
        red = "sh -c 'echo \"FAIL: test_x (test_mod.Cls.test_x)\"; exit 1'"
        return self.fm("ship", "--remote", "origin", "--test", red, check=False,
                       env={"FM_POSTMERGE_RERUN": alone, "FOREMAN_LOAD_GATE": "0", **(more or {})})

    def test_a_class_red_in_the_suite_but_green_alone_is_a_flake_that_ships(self):  # T-3435
        r = self.rerun_ship("true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("flaky", r.stdout + r.stderr)
        self.assertIn("test_mod.Cls", r.stdout + r.stderr)
        self.assertIn("add a", self.main_log())
        self.assertFalse(self.base())  # the verdict is the rerun's: no baseline task

    def pending_verify(self, cmd):
        """T-6012: the post-merge verify holds the commit under the pushed one as pending (its suite command `cmd`)."""
        from unittest import mock

        from sampo import lanes
        p = c.find_project(self.repo)
        sha = sh(self.repo, "rev-parse", "HEAD~1").strip()
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": cmd}):
            lanes.pm_record(p, sha, self.tid, self.repo, spawn=False)
        return p, sha

    def test_the_ships_full_suite_settles_the_pending_verify_behind_it(self):  # T-6012
        self.grant()
        p, sha = self.pending_verify("true")
        r = self.fm("ship", "--remote", "origin", "--test", "true", check=False, env={"FM_POSTMERGE_CMD": "true"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        from sampo import lanes
        rec = lanes.pm_records(p)[sha]
        self.assertEqual(rec["state"], "green", r.stdout + r.stderr)
        self.assertEqual(rec["covered_by"], sh(self.repo, "rev-parse", "HEAD").strip())
        self.assertIn("covered by this run", r.stdout)

    def test_a_flaky_ship_run_covers_nothing_and_notes_its_red_class(self):  # T-6012: red in the suite, green alone
        from sampo import lanes
        red = "sh -c 'echo \"FAIL: test_x (test_mod.Cls.test_x)\"; exit 1'"
        p, sha = self.pending_verify(red)
        r = self.rerun_ship("true", more={"FM_POSTMERGE_CMD": red})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("flaky", r.stdout + r.stderr)
        rec = lanes.pm_records(p)[sha]
        self.assertEqual(rec["state"], "pending", "a flake's green rerun is no full green run")
        self.assertEqual(rec["ship_red"]["classes"], ["test_mod.Cls"])

    def test_a_class_red_alone_too_still_refuses(self):  # T-3435
        r = self.rerun_ship("false")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("the test failed in the scratch tree", r.stdout + r.stderr)
        self.assertNotIn("add a", self.main_log())

    def test_a_flaky_affected_class_goes_on_to_the_suite(self):  # T-3435
        r = self.rerun_ship("true", affected="echo 'FAIL: test_y (test_aff.Cls.test_y)'; exit 1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("flaky", r.stdout + r.stderr)
        self.assertIn("test_aff.Cls", r.stdout + r.stderr)

    def test_an_affected_class_red_alone_too_refuses(self):  # T-3435
        r = self.rerun_ship("false", affected="echo 'FAIL: test_y (test_aff.Cls.test_y)'; exit 1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("affected tests failed", r.stdout + r.stderr)

    def test_a_green_ship_records_the_footprint_and_a_red_one_does_not(self):  # T-2281
        self.grant()
        rec = os.path.join(c.find_project(self.repo).dir, "footprint.json")
        self.ship("--test", "false")
        self.assertFalse(os.path.exists(rec))
        self.assertEqual(self.ship("--test", "true").returncode, 0)
        self.assertFalse(os.path.exists(rec))  # no plugin/rules/sampo.md in this repo: not Foreman's own
        os.makedirs(os.path.join(self.repo, "plugin", "rules"))
        with open(os.path.join(self.repo, "plugin", "rules", "sampo.md"), "w") as f:
            f.write("a rule\n")
        sh(self.repo, "add", "plugin")
        sh(self.repo, "commit", "-qm", "rules")
        self.grant()
        self.assertEqual(self.ship("--test", "true").returncode, 0)
        with open(rec) as f:
            got = json.load(f)["metrics"]
        self.assertIn("rules chars", got)
        self.assertNotIn("SessionStart chars", got)  # no bench in this tree: not measured
        # T-2358: with the tree's own hook bench, the record carries injected chars and each hook's p95
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "bench_hooks.py"), "w") as f:
            f.write("import json, sys\nassert '--inject' in sys.argv and '--json' in sys.argv\n"
                    "print(json.dumps({'bench': {'PreToolUse:Bash': {'p95': 40.0, 'cpu_p95': 30.0, 'load': 0.1}},"
                    " 'injected': {'SessionStart': 1234, 'UserPromptSubmit': 56}}))\n")
        sh(self.repo, "add", "plugin")
        sh(self.repo, "commit", "-qm", "bench")
        self.grant()
        r = self.fm("ship", "--remote", "origin", "--test", "true", check=False, env={"FOREMAN_DOCTOR_BENCH": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(rec) as f:
            got = json.load(f)["metrics"]
        self.assertEqual((got.get("SessionStart chars"), got.get("PreToolUse:Bash p95 ms")), (1234, 40.0))

    def test_a_green_ship_names_an_open_baseline_task_it_turned_green(self):
        self.grant()
        flag = os.path.join(self.tmp, "ok")
        cmd = f"sh -c 'test -f {flag} || {{ echo \"FAIL: test_x (m.C.test_x)\"; exit 1; }}'"
        self.ship("--test", cmd)
        tid = self.base()[0].id
        open(flag, "w").close()
        r = self.ship("--test", cmd)
        self.assertEqual(r.returncode, 0)
        self.assertIn(f"baseline is green again: {tid}", r.stdout)

    def test_a_red_test_naming_no_failing_test_captures_nothing(self):
        self.ship("--test", "false")
        self.assertFalse([b for b in c.load_briefs(c.find_project(self.repo)) if b.meta.get("baseline")])

    def test_main_moving_during_the_test_in_no_shipped_file_is_re_picked(self):
        # T-2511: an empty commit lands on main mid-test; it touches no file the ship does, so the tested result
        # still holds on the new main (a move in a shipped file refuses: test_a_main_that_moved_in_a_shipped_file...)
        self.grant()
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "clone", "-q", self.origin, other], check=True)
        sh(other, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "someone else")
        r = self.ship("--test", f"git -C {other} push -q origin HEAD:main")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("re-picked onto it", r.stdout)
        self.assertEqual(self.main_log()[:3], ["add b", "add a", "someone else"])
        self.assertFalse(self.granted())

    def test_main_moving_between_the_last_check_and_the_push_is_re_picked_without_a_retest(self):
        # T-2555: fm genesis live's tower publish landed between ship's last fetch and its push: "cannot lock ref"
        hook = os.path.join(self.origin, "hooks", "pre-receive")
        with open(hook, "w") as f:  # the first push moves main itself (an empty commit), as a racing writer would
            f.write('#!/bin/sh\n[ -f "$GIT_DIR/moved" ] && exit 0\ntouch "$GIT_DIR/moved"\n'
                    "unset GIT_QUARANTINE_PATH GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES\n"
                    "old=$(git rev-parse refs/heads/main)\n"
                    'new=$(echo "tower publish" | GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t '
                    'GIT_COMMITTER_EMAIL=t@t git commit-tree "$old^{tree}" -p "$old")\n'
                    'git update-ref refs/heads/main "$new"\n')
        os.chmod(hook, 0o755)
        self.grant()
        runs = os.path.join(self.tmp, "runs")
        r = self.ship("--test", f"sh -c 'echo x >> {runs}'")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:3], ["add b", "add a", "tower publish"])
        with open(runs) as f:
            self.assertEqual(f.read().count("x"), 1, "the move touched no shipped file: no second test run")
        self.assertFalse(self.granted())

    def test_a_rejected_push_keeps_the_grant(self):
        # review: the grant was spent before git push, so a rejected push cost the yes
        hook = os.path.join(self.origin, "hooks", "pre-receive")
        with open(hook, "w") as f:
            f.write("#!/bin/sh\necho no >&2\nexit 1\n")
        os.chmod(hook, 0o755)
        self.grant()
        r = self.ship("--test", "true")
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("add a", self.main_log())
        self.assertTrue(self.granted(), "a push that failed gives the grant back")
        self.assertEqual(sh(self.repo, "worktree", "list").count("\n"), 1)

    def test_a_rejected_push_gives_a_held_grant_back_with_its_end(self):  # T-12411: else one refused push makes it endless
        hook = os.path.join(self.origin, "hooks", "pre-receive")
        with open(hook, "w") as f:
            f.write("#!/bin/sh\necho no >&2\nexit 1\n")
        os.chmod(hook, 0o755)
        self.grant()
        p = c.find_project(self.repo)
        end = str(c.clock().timestamp() + 600)
        b = c.find_brief(p, self.tid)
        b.meta["publish_expires"] = end
        c.save_brief(p, b)
        self.assertNotEqual(self.ship("--test", "true").returncode, 0)
        b = c.find_brief(p, self.tid)
        self.assertEqual((b.meta["allow"], str(b.meta.get("publish_expires"))), (["publish"], end))
        self.assertEqual(c.brief_summary(b)["allow"], ["publish"])
        b.meta["publish_expires"] = str(c.clock().timestamp() - 1)
        self.assertEqual(c.brief_summary(b)["allow"], [], "a lapsed grant must not read as given")

    def test_a_grant_given_again_during_a_failing_push_keeps_its_own_terms(self):  # T-12411
        from unittest import mock
        from sampo import release
        self.grant()
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["publish_expires"] = str(c.clock().timestamp() + 600)
        c.save_brief(p, b)

        def refuse(*a, **k):
            self.grant()  # the user's new yes, with no end, lands while git is pushing
            raise RuntimeError("git push failed: no")
        with mock.patch.object(release, "_git", side_effect=refuse), mock.patch.object(release, "_scan_hold"), \
                self.assertRaises(RuntimeError):
            release._push_main(p, self.tid, "0" * 40, "origin", "ship")
        b = c.find_brief(p, self.tid)
        self.assertEqual((b.meta["allow"], b.meta.get("publish_expires")), (["publish"], None))

    def test_a_relative_remote_path_and_a_missing_test_program(self):
        self.grant()
        r = self.ship("--test", "no-such-program-1943")
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)
        self.assertTrue(self.granted())
        sh(self.repo, "remote", "set-url", "origin", os.path.relpath(self.origin, self.repo))
        r = self.ship("--test", "true")  # fetched and pushed from the repo, not the scratch tree
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[0], "add b")

    def test_a_plain_ship_starts_after_the_shipped_ref(self):
        # T-1945: main held shipped commits under another patch (a merge), so git cherry listed them every time
        self.grant()
        self.assertEqual(self.ship("--test", "true").returncode, 0)
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "clone", "-q", self.origin, other], check=True)
        sh(other, "reset", "-q", "--hard", "HEAD~2")
        for name in ("a", "b"):
            with open(os.path.join(other, f"{name}.txt"), "w") as f:
                f.write(name + "\n")
        sh(other, "add", ".")
        sh(other, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "a and b squashed")
        sh(other, "push", "-qf", "origin", "HEAD:main")
        with open(os.path.join(self.repo, "c.txt"), "w") as f:
            f.write("c\n")
        sh(self.repo, "add", "c.txt")
        sh(self.repo, "commit", "-qm", "add c")
        self.grant()
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add c", "a and b squashed"])
        self.assertEqual(sh(self.repo, "rev-parse", "refs/foreman/shipped"), sh(self.repo, "rev-parse", "HEAD"))

    def test_ShipRef_moves_to_the_landed_merge_commit(self):  # T-7178: the ship ref follows the landed commits
        self.grant()
        self.assertEqual(self.ship("--test", "true").returncode, 0)
        sh(self.repo, "checkout", "-q", "-b", "lane", "refs/foreman/shipped")
        with open(os.path.join(self.repo, "c.txt"), "w") as f:
            f.write("c\n")
        sh(self.repo, "add", "c.txt")
        sh(self.repo, "commit", "-qm", "add c")
        sh(self.repo, "checkout", "-q", "work")
        with open(os.path.join(self.repo, "d.txt"), "w") as f:
            f.write("d\n")
        sh(self.repo, "add", "d.txt")
        sh(self.repo, "commit", "-qm", "add d")
        sh(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-ff", "-m", "merge lane", "lane")
        self.grant()
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        landed = sh(self.repo, "rev-parse", "HEAD").strip()
        pushed = sh(self.origin, "rev-parse", "main").strip()  # ship re-picks a merge: its sha differs, its tree is the landed one
        self.assertEqual(sh(self.origin, "rev-parse", "main^{tree}").strip(), sh(self.repo, "rev-parse", "HEAD^{tree}").strip())
        self.assertEqual(sh(self.repo, "rev-parse", "refs/foreman/shipped-tip").strip(), pushed)
        self.assertEqual(sh(self.repo, "rev-parse", "refs/foreman/shipped").strip(), landed)

    def test_a_merged_lane_whose_merge_settled_a_conflict_ships_through_the_merge(self):
        # T-2054: a builder lane's own commit didn't cherry-pick onto main alone; its merge on the branch had settled it
        self.grant()
        self.assertEqual(self.ship("--test", "true").returncode, 0)
        shipped = sh(self.repo, "rev-parse", "HEAD").strip()
        with open(os.path.join(self.repo, "shared.txt"), "w") as f:
            f.write("one\n")
        sh(self.repo, "add", "shared.txt")
        sh(self.repo, "commit", "-qm", "branch writes shared")
        sh(self.repo, "checkout", "-q", "-b", "lane", shipped)
        with open(os.path.join(self.repo, "shared.txt"), "w") as f:
            f.write("two\n")
        sh(self.repo, "add", "shared.txt")
        sh(self.repo, "commit", "-qm", "lane writes shared")
        sh(self.repo, "checkout", "-q", "work")
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "lane"], capture_output=True)
        with open(os.path.join(self.repo, "shared.txt"), "w") as f:
            f.write("one\ntwo\n")
        sh(self.repo, "add", "shared.txt")
        sh(self.repo, "commit", "-qm", "Merge lane")
        self.grant()
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(self.origin, "show", "main:shared.txt"), "one\ntwo\n")
        self.assertEqual(self.main_log()[:2], ["Merge lane", "branch writes shared"])
        self.assertEqual(sh(self.repo, "rev-parse", "refs/foreman/shipped"), sh(self.repo, "rev-parse", "HEAD"))

    def _merged_lane_then_main_moves(self, name):
        # T-2212: the T-2054 setup, then someone pushes a commit to origin main touching `name` after the last ship
        self.grant()
        self.assertEqual(self.ship("--test", "true").returncode, 0)
        shipped = sh(self.repo, "rev-parse", "HEAD").strip()
        for branch, text, msg in (("work", "one\n", "branch writes shared"), ("lane", "two\n", "lane writes shared")):
            if branch == "lane":
                sh(self.repo, "checkout", "-q", "-b", "lane", shipped)
            with open(os.path.join(self.repo, "shared.txt"), "w") as f:
                f.write(text)
            sh(self.repo, "add", "shared.txt")
            sh(self.repo, "commit", "-qm", msg)
        sh(self.repo, "checkout", "-q", "work")
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "lane"], capture_output=True)
        with open(os.path.join(self.repo, "shared.txt"), "w") as f:
            f.write("one\ntwo\n")
        sh(self.repo, "add", "shared.txt")
        sh(self.repo, "commit", "-qm", "Merge lane")
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "clone", "-q", self.origin, other], check=True)
        os.makedirs(os.path.dirname(os.path.join(other, name)), exist_ok=True)
        with open(os.path.join(other, name), "w") as f:
            f.write("main moved\n")
        sh(other, "add", ".")
        sh(other, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "main moves")
        sh(other, "push", "-q", "origin", "HEAD:main")
        self.grant()

    def test_a_merged_lane_ships_when_main_moved_only_in_other_files(self):
        self._merged_lane_then_main_moves("site/genesis.json")
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(self.origin, "show", "main:shared.txt"), "one\ntwo\n")
        self.assertEqual(sh(self.origin, "show", "main:site/genesis.json"), "main moved\n")

    def test_a_merged_lane_is_refused_when_main_touched_the_branchs_files(self):
        self._merged_lane_then_main_moves("shared.txt")
        before = sh(self.origin, "rev-parse", "main")
        r = self.ship("--test", "true")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(sh(self.origin, "rev-parse", "main"), before)

    def _two_lanes_merged_later_lane_commit(self, hand_file=None):
        # two lanes merged onto work; lane two's own commit is dated after both merges, so the fallback's date order lists it
        # last, and its tree has none of lane one's file. Nothing has shipped: no SHIPPED ref. hand_file: lane two's merge
        # also gets that file written by hand, inside the merge commit.
        base = sh(self.origin, "rev-parse", "main").strip()
        sh(self.repo, "reset", "-q", "--hard", base)
        ident = ["-c", "user.name=t", "-c", "user.email=t@t"]
        for name, lane, date in (("x", "lane1", "2026-12-10T10:00:00Z"), ("y", "lane2", "2026-12-12T10:00:00Z")):
            sh(self.repo, "checkout", "-q", "-b", lane, base)
            with open(os.path.join(self.repo, f"{name}.txt"), "w") as f:
                f.write(name + "\n")
            sh(self.repo, "add", f"{name}.txt")
            subprocess.run(["git", "-C", self.repo, *ident, "commit", "-qm", f"lane {name}"], check=True,
                           env={**os.environ, "GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": date})
        sh(self.repo, "checkout", "-q", "work")
        date = {**os.environ, "GIT_COMMITTER_DATE": "2026-12-11T10:00:00Z", "GIT_AUTHOR_DATE": "2026-12-11T10:00:00Z"}
        subprocess.run(["git", "-C", self.repo, *ident, "merge", "-q", "--no-ff", "-m", "Merge lane1", "lane1"], check=True, env=date)
        if hand_file:
            subprocess.run(["git", "-C", self.repo, *ident, "merge", "-q", "--no-ff", "--no-commit", "lane2"], check=True, env=date)
            with open(os.path.join(self.repo, hand_file), "w") as f:
                f.write("by hand\n")
            sh(self.repo, "add", hand_file)
            subprocess.run(["git", "-C", self.repo, *ident, "commit", "-qm", "Merge lane2, with a hand edit"], check=True, env=date)
        else:
            subprocess.run(["git", "-C", self.repo, *ident, "merge", "-q", "--no-ff", "-m", "Merge lane2", "lane2"], check=True,
                           env=date)
        self.grant()

    def test_a_pair_of_merged_lanes_ships_when_a_lane_commit_is_dated_after_the_merges(self):
        self._two_lanes_merged_later_lane_commit()
        self.assertNotIn("refs/foreman/shipped", sh(self.repo, "for-each-ref", "--format=%(refname)"))
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(self.origin, "show", "main:x.txt"), "x\n")
        self.assertEqual(sh(self.origin, "show", "main:y.txt"), "y\n")
        self.assertEqual(sh(self.origin, "rev-parse", "main^{tree}").strip(), sh(self.repo, "rev-parse", "HEAD^{tree}").strip())

    def test_shipped_is_head_after_a_two_lane_ship_and_a_later_hand_resolved_merge_lands(self):
        # the ship's marker is the commit it shipped (the merge), not a lane's commit under it: the next ship, whose merge was
        # resolved by hand, is not refused
        self._two_lanes_merged_later_lane_commit()
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        head = sh(self.repo, "rev-parse", "HEAD").strip()
        self.assertEqual(sh(self.repo, "rev-parse", "refs/foreman/shipped").strip(), head)
        ident = ["-c", "user.name=t", "-c", "user.email=t@t"]
        for lane, text in (("lane3", "three\n"), ("lane4", "four\n")):
            sh(self.repo, "checkout", "-q", "-b", lane, head)
            with open(os.path.join(self.repo, "c.txt"), "w") as f:
                f.write(text)
            sh(self.repo, "add", "c.txt")
            sh(self.repo, "commit", "-qm", f"lane {lane} writes c")
        sh(self.repo, "checkout", "-q", "work")
        subprocess.run(["git", "-C", self.repo, *ident, "merge", "-q", "--no-ff", "-m", "Merge lane3", "lane3"], check=True)
        subprocess.run(["git", "-C", self.repo, *ident, "merge", "-q", "--no-ff", "-m", "Merge lane4", "lane4"], capture_output=True)
        with open(os.path.join(self.repo, "c.txt"), "w") as f:
            f.write("three\nfour\n")
        sh(self.repo, "add", "c.txt")
        subprocess.run(["git", "-C", self.repo, *ident, "commit", "-qm", "Merge lane4, resolved by hand"], check=True)
        self.grant()
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(self.origin, "show", "main:c.txt"), "three\nfour\n")
        self.assertEqual(sh(self.repo, "rev-parse", "refs/foreman/shipped").strip(), sh(self.repo, "rev-parse", "HEAD").strip())

    def test_a_hand_added_file_in_a_merge_is_refused_and_main_is_unchanged(self):
        # lane two's merge also adds z.txt by hand: no pick carries that file, so the ship must refuse rather than push without it
        self._two_lanes_merged_later_lane_commit(hand_file="z.txt")
        before = sh(self.origin, "rev-parse", "main")
        r = self.ship("--test", "true")
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("the shipped files differ", r.stdout + r.stderr)
        self.assertEqual(sh(self.origin, "rev-parse", "main"), before)

    def test_a_ship_with_no_shipped_ref_is_refused_when_main_changed_a_file_the_branch_changed(self):
        # main edits line 20 of f.txt, the branch edits line 1: the picks apply cleanly, and the shipped file is not the
        # branch's head, so the ship refuses and pushes nothing (the check the fallback's fix must keep)
        other = os.path.join(self.tmp, "other-f")
        subprocess.run(["git", "clone", "-q", self.origin, other], check=True)

        def write_and_push(lines, msg):
            with open(os.path.join(other, "f.txt"), "w") as f:
                f.write("".join(ln + "\n" for ln in lines))
            sh(other, "add", "f.txt")
            sh(other, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg)
            sh(other, "push", "-q", "origin", "HEAD:main")

        lines = [f"L{i}" for i in range(1, 21)]
        write_and_push(lines, "main adds f")
        sh(self.repo, "fetch", "-q", "origin", "main")
        sh(self.repo, "reset", "-q", "--hard", "FETCH_HEAD")
        lines[0] = "X1"
        with open(os.path.join(self.repo, "f.txt"), "w") as f:
            f.write("".join(ln + "\n" for ln in lines))
        sh(self.repo, "add", "f.txt")
        sh(self.repo, "commit", "-qm", "branch changes line one")
        lines[19] = "Z20"
        write_and_push(lines, "main changes line twenty")
        self.grant()
        before = sh(self.origin, "rev-parse", "main")
        r = self.ship("--test", "true")
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("the shipped files differ", r.stdout + r.stderr)
        self.assertEqual(sh(self.origin, "rev-parse", "main"), before)

    def test_a_fallback_ship_applies_a_parent_before_its_child_when_the_dates_are_skewed(self):
        # a child committed with an earlier date than its parent: the picks must apply the parent first, whatever the dates say
        base = sh(self.origin, "rev-parse", "main").strip()
        sh(self.repo, "reset", "-q", "--hard", base)
        ident = ["-c", "user.name=t", "-c", "user.email=t@t"]
        for text, date in (("one\n", "2026-12-12T10:00:00Z"), ("one\ntwo\n", "2026-12-10T10:00:00Z")):
            with open(os.path.join(self.repo, "p.txt"), "w") as f:
                f.write(text)
            sh(self.repo, "add", "p.txt")
            subprocess.run(["git", "-C", self.repo, *ident, "commit", "-qm", f"p {text.count(chr(10))}"], check=True,
                           env={**os.environ, "GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": date})
        self.grant()
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(self.origin, "show", "main:p.txt"), "one\ntwo\n")

    def test_a_tower_update_pushed_while_the_ship_tests_is_re_picked_over(self):
        # T-2963: the live tower pushed genesis.json mid-test and the re-pick conflicted (ship 4)
        self.ci_ignores("site/genesis/**")  # as the real repo's CI does
        other = self._tower_setup()
        push = (f"cd {other} && echo tower2 > site/genesis/genesis.json && git -c user.name=t -c user.email=t@t "
                "commit -qam 'Genesis: tower update (fm genesis live)' && git push -q origin HEAD:main")
        r = self.ship("--test", f"sh -c {shlex.quote(push)}")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(self.origin, "show", "main:shared.txt"), "one\ntwo\n")
        self.assertEqual(sh(self.origin, "show", "main:site/genesis/genesis.json"), "tower2\n")

    def _tower_setup(self):
        self._merged_lane_then_main_moves("site/genesis/genesis.json")
        sh(self.repo, "checkout", "-q", "work")
        os.makedirs(os.path.join(self.repo, "site", "genesis"), exist_ok=True)
        with open(os.path.join(self.repo, "site", "genesis", "genesis.json"), "w") as f:
            f.write("branch\n")
        sh(self.repo, "add", ".")
        sh(self.repo, "commit", "-qm", "branch touches the tower file")
        other = os.path.join(self.tmp, "other")
        with open(os.path.join(other, "site", "genesis", "genesis.json"), "w") as f:
            f.write("tower\n")
        sh(other, "add", ".")
        sh(other, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "Genesis: tower update (fm genesis live)")
        sh(other, "push", "-q", "origin", "HEAD:main")
        self.grant()
        return other

    def test_a_branch_that_touched_a_tower_file_ships_over_the_live_towers_commit(self):
        # T-2955: fm genesis live publishes site/genesis/* to main behind the branch; the branch touched genesis.json
        # too, so the replay fell back to git cherry and the pick conflicted: the tower's file keeps main's version
        self._tower_setup()
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(self.origin, "show", "main:shared.txt"), "one\ntwo\n")
        self.assertEqual(sh(self.origin, "show", "main:site/genesis/genesis.json"), "tower\n")

    def test_a_remembered_test_runs_when_test_is_left_out(self):
        # T-1950: the oldest runtime's suite was retyped on every ship
        mark = os.path.join(self.tmp, "ran")
        self.grant()
        self.assertEqual(self.ship("--test", f"touch {mark}").returncode, 0)
        os.remove(mark)
        with open(os.path.join(self.repo, "c.txt"), "w") as f:
            f.write("c\n")
        sh(self.repo, "add", "c.txt")
        sh(self.repo, "commit", "-qm", "add c")
        self.grant()
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(mark), "the remembered --test ran")
        self.assertIn(f"touch {mark}", r.stdout)

    def test_a_failed_ref_write_after_the_push_still_reports_the_ship(self):
        # T-1951: main got the commits, so a refs/foreman/shipped lock must not read as a failed ship
        lock = os.path.join(self.repo, ".git", "refs", "foreman", "shipped.lock")
        os.makedirs(os.path.dirname(lock))
        open(lock, "w").close()
        self.grant()
        r = self.ship("--test", "true")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.main_log()[:2], ["add b", "add a"])
        self.assertIn("shipped 2 commits", r.stdout)
        self.assertIn("refs/foreman/shipped", r.stdout + r.stderr)

    def test_watch_watches_the_pushed_commit(self):
        # T-1946: ship, then CI on the pushed sha, in one background job
        import sys
        bin_dir = os.path.join(self.tmp, "bin")
        os.makedirs(bin_dir)
        with open(os.path.join(bin_dir, "gh"), "w") as f:
            f.write(f"#!{sys.executable}\nimport json, subprocess, sys\n"
                    "if sys.argv[1:3] != ['run', 'list']: sys.exit(3)\n"
                    f"sha = subprocess.run(['git', '-C', {self.origin!r}, 'rev-parse', 'main'], capture_output=True, text=True).stdout.strip()\n"
                    "print(json.dumps([{'databaseId': 1, 'status': 'completed', 'conclusion': 'success', 'headSha': sha, "
                    "'url': 'https://github.com/o/r/actions/runs/1'}]))\n")
        os.chmod(os.path.join(bin_dir, "gh"), 0o755)
        self.grant()
        r = self.fm("ship", "--remote", "origin", "--test", "true", "--watch",
                    env={"PATH": bin_dir + os.pathsep + os.environ["PATH"]}, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        tip = sh(self.origin, "rev-parse", "main").strip()
        self.assertIn(f"watching {tip[:7]} on main", r.stdout)
        self.assertIn("CI green", r.stdout)

    def test_a_remote_or_commit_that_reads_as_an_option_is_refused(self):
        self.grant()
        for argv in (["--remote=--upload-pack=touch x"], ["--remote", "origin", "--", "--output=x"]):
            r = self.fm("ship", *argv, "--test", "true", check=False)
            self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("add a", self.main_log())
        self.assertTrue(self.granted())


class ShipPause(ForemanTestCase):
    """T-11038: `sampo ship pause on --why "<the user's words>" | off | status`: while on, `sampo ship` pushes nothing
    (--check still runs), the publish grant is not spent, and the pause reads back with who, when and why. The fixture is
    Ship's (its setUp and helpers, not its tests: a subclass would run them all again)."""
    def setUp(self):
        ForemanTestCase.setUp(self)
        self.fm("init")
        self.origin = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.origin], check=True)
        sh(self.repo, "remote", "add", "origin", self.origin)
        sh(self.repo, "push", "-q", "origin", "HEAD:main")
        sh(self.repo, "checkout", "-q", "-b", "work")
        for name in ("a", "b"):
            with open(os.path.join(self.repo, f"{name}.txt"), "w") as f:
                f.write(name + "\n")
            sh(self.repo, "add", f"{name}.txt")
            sh(self.repo, "commit", "-qm", f"add {name}")
        self.tid = json.loads(self.fm("task", "new", "land", "--type", "FEATURE", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", self.tid, "add", "land it")
        self.fm("task", "ac", self.tid, "add", "landed", "--verify", "true")
        self.fm("focus", self.tid)

    grant = Ship.grant
    granted = Ship.granted
    main_log = Ship.main_log
    ship = Ship.ship
    WHY = "the user: pause pushes to github while they are slow"

    def pause(self, *a, check=True):
        return self.fm("ship", "pause", *a, check=check)

    def test_no_meta_file_is_nothing_paused_and_an_unreadable_one_is_paused(self):
        """T-11038 review: a project with no meta.json is not paused (a missing file must not refuse every ship); a corrupt
        meta is the brake's fail-closed read (paused until it reads again)."""
        from sampo import core
        p = core.find_project(self.repo)
        meta = os.path.join(p.dir, "meta.json")
        with open(meta, encoding="utf-8") as f:
            saved = f.read()
        try:
            os.remove(meta)
            self.assertIsNone(core.ship_pause(p), "no meta file: nothing paused")
            with open(meta, "w", encoding="utf-8") as f:
                f.write("{not json")
            rec = core.ship_pause(p)
            self.assertTrue(rec and rec.get("on") is True, "a corrupt meta reads as paused")
        finally:
            with open(meta, "w", encoding="utf-8") as f:
                f.write(saved)

    def test_a_paused_ship_pushes_nothing_and_the_grant_is_not_spent(self):
        self.grant()
        before = self.main_log()
        self.pause("on", "--why", self.WHY)
        r = self.ship()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("paused", r.stderr + r.stdout)
        self.assertEqual(self.main_log(), before, "nothing reached the remote's main")
        self.assertTrue(self.granted(), "the grant is not spent by a refused ship")

    def test_the_push_itself_refuses_while_paused_and_the_grant_is_not_spent(self):
        """T-11038: a ship already testing when the pause goes on, and `sampo release --push`, end in _push_main: it
        refuses before the grant is spent."""
        from sampo import cli, core, release
        self.grant()
        before = self.main_log()
        self.pause("on", "--why", self.WHY)
        p = core.find_project(self.repo)
        tip = sh(self.repo, "rev-parse", "HEAD").strip()
        with self.assertRaisesRegex(cli.UsageError, "paused"):
            release._push_main(p, self.tid, tip, "origin", "fm ship")
        self.assertEqual(self.main_log(), before, "nothing reached the remote's main")
        self.assertTrue(self.granted(), "the grant is not spent by a refused push")

    def test_a_paused_ship_check_still_runs(self):
        """--check pushes nothing, so the pause does not refuse it."""
        self.pause("on", "--why", self.WHY)
        r = self.fm("ship", "--check", "--remote", "origin", check=False)
        self.assertNotIn("paused", r.stderr + r.stdout)

    def test_status_says_who_when_and_why_while_paused_and_off_after_off(self):
        self.assertIn("not paused", self.pause("status").stdout)
        self.pause("on", "--why", self.WHY)
        out = self.pause("status").stdout
        self.assertIn("paused", out)
        self.assertIn("pause pushes to github", out)
        rec = c.read_meta(c.find_project(self.repo))["ship_pause"]
        self.assertTrue(rec["on"] is True and rec["why"] and rec["at"] and rec["by"])
        self.pause("off")
        self.assertIn("not paused", self.pause("status").stdout)
        self.assertFalse(c.ship_pause(c.find_project(self.repo)))

    def test_pause_on_needs_a_why_of_at_least_four_words(self):
        for why in (None, "stop", "pause the pushes"):
            with self.subTest(why=why):
                args = ["on"] + (["--why", why] if why else [])
                r = self.pause(*args, check=False)
                self.assertNotEqual(r.returncode, 0)
                self.assertFalse(c.ship_pause(c.find_project(self.repo)))

    def test_pause_off_resumes_the_next_ship(self):
        self.grant()
        self.pause("on", "--why", self.WHY)
        self.pause("off")
        r = self.ship()
        self.assertNotIn("paused", r.stderr + r.stdout)

    def _genesis_export(self, p, out):
        """T-11028: the tower's export stand-in: one genesis.json, so the publish has a change to push."""
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "genesis.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"tower": "T-11028"}))

    def test_genesis_publish_pushes_nothing_while_paused_and_pushes_after_off(self):
        """T-11028: `fm genesis publish` pushes to main too, so a paused ship pauses it: main is unchanged while paused,
        and the next publish after `pause off` pushes."""
        from unittest import mock
        from sampo import rune
        self.grant()
        self.fm("genesis", "live", "on")
        p, before = c.find_project(self.repo), self.main_log()
        with mock.patch.object(rune, "export", side_effect=self._genesis_export), \
                mock.patch.object(rune, "_refresh_works", return_value=(False, "", True)):
            self.pause("on", "--why", self.WHY)
            self.assertIn("paused", rune.publish(p)["result"])
            self.assertEqual(self.main_log(), before, "nothing reached the remote's main")
            self.pause("off")
            self.assertEqual(rune.publish(p)["result"], "pushed")
            self.assertNotEqual(self.main_log(), before)

    def test_a_pause_set_during_the_genesis_export_stops_its_push(self):
        """T-11028: the pause is read again just before the push, so one that starts while the export runs holds it."""
        from unittest import mock
        from sampo import rune
        self.grant()
        self.fm("genesis", "live", "on")
        p, before = c.find_project(self.repo), self.main_log()

        def export_then_pause(p_, out):
            self._genesis_export(p_, out)
            self.pause("on", "--why", self.WHY)
        with mock.patch.object(rune, "export", side_effect=export_then_pause), \
                mock.patch.object(rune, "_refresh_works", return_value=(False, "", True)):
            self.assertIn("paused", rune.publish(p)["result"])
        self.assertEqual(self.main_log(), before, "the pause that started mid-export stopped the push")


class ShipBg(ForemanTestCase):
    """T-5661: `sampo ship --bg` starts the ship detached with its log in state, registers a job and returns at once;
    `sampo ship --status` reads the newest one (its state, result, log and last lines). The fixture is Ship's."""
    setUp = ShipPause.setUp
    grant = Ship.grant
    main_log = Ship.main_log
    BG = {"FOREMAN_NO_BACKGROUND": ""}  # the harness turns background starts off; this test needs the one it asks for

    def wait_ended(self, timeout=90):
        import time
        end = time.time() + timeout
        while time.time() < end:
            st = self.fm("ship", "--status", env=self.BG).stdout
            if "ended" in st:
                return st
            time.sleep(0.5)
        self.fail("the background ship never ended: " + st)

    def test_bg_status_keeps_check_only_even_with_a_live_grant(self):
        self.grant()
        before = self.main_log()
        self.fm("ship", "--remote", "origin", "--task", self.tid, "--bg", "--check", env=self.BG)
        status = self.wait_ended()
        self.assertEqual(self.main_log(), before)
        self.assertTrue(Ship.granted(self))
        self.assertIn("exit 0", status, "a check that finds missing commits is a check that worked (T-15054)")
        self.assertRegex(status, r"main lacks \d+ commit")
        self.assertIn("check", status)
        r = self.fm("ship", "--remote", "origin", "--check", check=False)
        self.assertEqual(r.returncode, 1, "in the foreground the exit code is still the answer")
        self.assertEqual(len(status.splitlines()), 1)
        self.assertIn("elapsed", status)
        self.assertIn("typical", status)

    def test_bg_status_is_read_only_and_never_toggles_settings(self):
        for flags in (["auto", "on", "--status"], ["pause", "on", "--bg"], ["--bg", "--status"]):
            r = self.fm("ship", *flags, check=False, env=self.BG)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("background", r.stderr + r.stdout)
        self.assertIn("no background ship", self.fm("ship", "--status").stdout.lower())

    def test_bg_preserves_empty_arguments_and_positional_boundaries(self):
        from sampo import release
        import argparse
        args = argparse.Namespace(check=True, remote="origin", task="T-1", chance="0", test="",
                                  commits=["--watch"], head=True, watch=False)
        self.assertEqual(release._ship_bg_argv(args), ["--remote=origin", "--test=", "--chance=0", "--task=T-1",
                                                      "--head", "--check", "--", "--watch"])

    def test_bg_help_and_job_handoff_failure(self):
        from sampo import release, jobsreg, cli
        import argparse
        help_text = self.fm("ship", "--help").stdout
        self.assertIn("--bg", help_text)
        self.assertIn("--status", help_text)
        p = c.find_project(self.repo)
        args = argparse.Namespace(commits=[], check=True)
        child = mock.MagicMock(pid=os.getpid())
        child.stdin.write.side_effect = BrokenPipeError("early exit")
        with mock.patch.dict(os.environ, self.BG), mock.patch.object(release.subprocess, "Popen", return_value=child), \
                mock.patch.object(c, "reap_later"):
            with self.assertRaisesRegex(cli.UsageError, "could not start"):
                release._ship_bg(p, args)
        row, = [r for r in jobsreg.rows(p) if r["source"] == "manual"]
        self.assertEqual((row["state"], row["result"]), ("ended", "launch failed"))

    def test_bg_status_typical_excludes_checks_failures_and_current_job(self):
        from sampo import release, jobsreg, cli
        rows = [dict(name=release.SHIP_BG, source="manual", start=start, end=start+elapsed, result="exit 0",
                     state="ended", id=str(start), log="job", phase="finish")
                for start, elapsed in [(10, 2), (20, 4), (30, 60), (100, 80), (200, 90)]]
        rows[2]["name"] += " --check"
        rows[3]["result"] = "exit 1"
        with mock.patch.object(jobsreg, "rows", return_value=rows), mock.patch.object(cli, "out") as show:
            release._ship_bg_status(None, None)
        data = show.call_args.args[1]
        self.assertEqual((data["typical"], data["elapsed"]), (3, 90))

    def test_bg_status(self):
        self.grant()
        r = self.fm("ship", "--remote", "origin", "--test", "true", "--task", self.tid, "--bg", env=self.BG)
        m = re.search(r"log (\S*ship-bg\S*\.log)", r.stdout)
        self.assertTrue(m, r.stdout)
        log = m.group(1)
        self.assertTrue(os.path.exists(log))
        jobs = json.loads(self.fm("jobs", "--json").stdout)["jobs"]
        mine = [j for j in jobs if j["log"] == log]
        self.assertEqual(len(mine), 1, jobs)
        self.assertTrue(mine[0]["name"].startswith("sampo ship"))
        st = self.wait_ended()
        self.assertIn(log, st)
        self.assertIn("exit 0", st)
        self.assertEqual(len(st.splitlines()), 1)
        status = json.loads(self.fm("ship", "--status", "--json").stdout)
        self.assertEqual(status["ship"]["state"], "ended")
        self.assertIsInstance(status["elapsed"], int)
        self.assertTrue(status["ship"]["phase"])
        self.assertIn("add a", self.main_log())  # the ship ran: its commits are on main

    def test_status_with_no_background_ship_says_so(self):
        self.assertIn("no background ship", self.fm("ship", "--status").stdout.lower())

    def test_bg_is_refused_where_background_is_off(self):
        r = self.fm("ship", "--remote", "origin", "--bg", check=False)  # the harness's own FOREMAN_NO_BACKGROUND
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("background", (r.stdout + r.stderr).lower())


class ShipDirectCommits(ForemanTestCase):
    """T-4805: a commit made straight on the trunk reaches origin main through fm ship; the self-change gate judges it
    against its parent first (a lane-landed commit the train already judged is not judged twice)."""
    CASES = "plugin/tests/fixtures/guard_cases.jsonl"
    ALLOW = "plugin/tests/fixtures/guard_allow.jsonl"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.origin = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.origin], check=True)
        sh(self.repo, "remote", "add", "origin", self.origin)
        self.put({"plugin/lib/fmguard.py": "x = 1\n",
                  self.CASES: '{"id": "c1", "cmd": "rm -rf ~", "cwd": ".", "should": "block"}\n',
                  self.ALLOW: '{"id": "a1", "cmd": "ls", "cwd": ".", "should": "allow"}\n'})
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", "base")
        sh(self.repo, "push", "-q", "origin", "HEAD:main")
        sh(self.repo, "checkout", "-q", "-b", "work")
        self.p = c.find_project(self.repo)
        self.tid = json.loads(self.fm("task", "new", "land", "--type", "FEATURE", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", self.tid, "add", "land it")
        self.fm("task", "ac", self.tid, "add", "landed", "--verify", "true")
        self.fm("focus", self.tid)
        b = c.find_brief(self.p, self.tid)
        b.meta["allow"] = ["publish"]
        c.save_brief(self.p, b)

    def put(self, files):
        for rel, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)

    def commit(self, files, msg):
        self.put(files)
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", msg)
        return sh(self.repo, "rev-parse", "HEAD").strip()

    def main_log(self):
        return sh(self.origin, "log", "--format=%s", "main").split("\n")

    def ship(self, keep_cache=False):
        """(refusal text or '', how many times the guard was replayed): release.ship in this process, the gate's judge faked
        the way test_lanes.SelfChangeGate fakes it (the base tree is replayed as the base, the commit's tree as the branch)."""
        import argparse
        import contextlib
        import io
        from unittest import mock

        from sampo import cli, release, selfgate
        seen = []

        def verdicts(tree, cmds, limit=600):
            # T-6184: the role decides the verdict, not the call order: the hold judges commits in a thread pool, so a
            # count of calls swapped a commit's base and branch. _tree writes the base under .../base/plugin, the commit's
            # tree under .../branch/plugin.
            seen.append(tree)
            base = os.path.basename(os.path.dirname(os.path.normpath(tree))) == "base"
            return ["allow" if cmd == "ls" or (not base and cmd.startswith("rm")) else "destructive" for cmd, _ in cmds]
        for name in () if keep_cache else ("selfgate-base.json", "selfgate-base-push.json"):
            if os.path.exists(os.path.join(self.p.dir, name)):
                os.remove(os.path.join(self.p.dir, name))
        args = argparse.Namespace(remote="origin", commits=[], test="true", check=False, head=False, task=None,
                                  chance=None, watch=False)
        with mock.patch.object(selfgate, "_verdicts", verdicts), \
                mock.patch.object(selfgate, "_bench", lambda t: ({"Stop": {"p95": 100.0, "budget": 500}}, {"SessionStart": 2000})), \
                mock.patch.object(selfgate, "_corpus", lambda: []), contextlib.redirect_stdout(io.StringIO()):
            try:
                release.ship(self.p, args)
                return "", len(seen)
            except cli.UsageError as e:
                return str(e), len(seen)

    def landed(self, base, tip):  # what lanes.merge and the train record after a landing
        c.log_event(self.p, "lane_landed", task=self.tid, data={"base": base, "tip": tip, "tasks": [self.tid]})

    def granted(self):
        return "publish" in (c.find_brief(self.p, self.tid).meta.get("allow") or [])

    def test_direct_guard_weakening_is_held_before_any_push_naming_the_commit(self):
        sha = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard")
        why, _ = self.ship()
        self.assertIn(sha[:8], why)
        self.assertIn("loosen the guard", why)
        self.assertIn("rm -rf ~", why, "what the guard now allows")
        self.assertIn("nothing was pushed", why)
        self.assertIn(f"fm ask {self.tid} core", why)
        self.assertNotIn("loosen the guard", self.main_log(), "held before the push")
        self.assertTrue(self.granted(), "the publish grant is kept")
        refused = [e for e in c.ledger_events(self.p, ("self_change_refused",)) if (e.get("data") or {}).get("sha") == sha]
        self.assertTrue(refused, "the refusal is on record for the user's yes to answer")

    def test_direct_guard_weakening_after_a_lane_landed_commit_is_still_held(self):
        base = sh(self.repo, "rev-parse", "HEAD").strip()
        lane = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "lane work")
        self.landed(base, lane)
        sha = self.commit({"plugin/lib/fmguard.py": "x = 3\n"}, "then a direct one")
        why, _ = self.ship()
        self.assertIn(sha[:8], why)
        self.assertNotIn(lane[:8], why, "the lane's commit is the train's")

    def test_lane_landed_not_rejudged_but_pushed(self):
        base = sh(self.repo, "rev-parse", "HEAD").strip()
        lane = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "lane work")
        self.landed(base, lane)
        why, judged = self.ship()
        self.assertEqual(why, "")
        self.assertEqual(judged, 0, "the gate was not run on a commit a lane landed")
        self.assertIn("lane work", self.main_log())

    def test_lane_landed_not_rejudged_a_lane_commit_under_a_merge_is_covered_too(self):
        base = sh(self.repo, "rev-parse", "HEAD").strip()
        sh(self.repo, "checkout", "-q", "-b", "lane")
        inner = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "inner lane commit")
        sh(self.repo, "checkout", "-q", "work")
        sh(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-ff", "-m", "Merge T-1", "lane")
        merge = sh(self.repo, "rev-parse", "HEAD").strip()
        self.landed(base, merge)
        why, judged = self.ship()
        self.assertEqual((why, judged), ("", 0), inner)

    def test_lane_landed_not_rejudged_but_a_direct_commit_touching_no_judged_file_runs_no_gate(self):
        self.commit({"README.md": "hi\n", "plugin/tests/test_x.py": "pass\n", "plugin/rules/sampo.md": "r\n"}, "docs only")
        why, judged = self.ship()
        self.assertEqual((why, judged), ("", 0))
        self.assertIn("docs only", self.main_log())
        self.assertFalse(self.granted(), "pushed: the grant is spent")

    def yes(self):  # the user's answer to fm ask ID core, after the refusals
        c.log_event(self.p, "approval_granted", task=self.tid, data={"allow": ["core"]})

    def test_direct_guard_weakening_two_held_commits_one_yes_the_rerun_passes_both(self):
        """T-4805 review: approved() honoured only the last refused sha, so a yes covered B, the rerun re-judged A, logged a
        new refusal and un-approved B: it never converged. T-6048: the range's timing is its own gate task (the yes names
        the commit's refusal, not the range's), so the rerun reads that one timing's refusal back from its memo (T-10413)
        and judges no commit: each passes by the yes."""
        a = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard once")
        b = self.commit({"plugin/lib/fmguard.py": "x = 3\n"}, "and twice")
        why, _ = self.ship()
        self.assertIn(a[:8], why)
        self.assertIn(b[:8], why)
        self.yes()
        why, judged = self.ship()
        self.assertEqual(why, "", "both are covered by the one yes: the rerun passes both")
        self.assertEqual(judged, 0, "the range's timing refusal is read back from its memo (T-10413): no tree replayed")
        self.assertIn("and twice", self.main_log())

    def test_a_yes_for_one_commit_does_not_cover_one_refused_after_it(self):
        a = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard once")
        self.assertIn(a[:8], self.ship()[0])
        self.yes()
        b = self.commit({"plugin/lib/fmguard.py": "x = 3\n"}, "and a later one")
        why, _ = self.ship()
        self.assertIn(b[:8], why)
        self.assertNotIn(a[:8], why, "the yes still covers the first")

    def test_a_direct_commit_after_the_cutoff_is_judged_and_one_before_it_is_not(self):
        """T-4805 review: lanes landed before lane_landed existed have no record; the first ship after the change must not
        re-judge every one. Commits reachable from the first commit carrying log_landed are judged; later direct ones are."""
        self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "old direct commit")
        self.commit({"plugin/lib/sampo/lanes.py": "def log_landed(p, tid, base, tip):\n    pass\n"}, "the change")
        new = self.commit({"plugin/lib/fmguard.py": "x = 3\n"}, "a direct commit after it")
        why, _ = self.ship()
        self.assertIn(new[:8], why)
        self.assertNotIn("old direct", why)

    def test_the_hold_keeps_its_own_base_cache_apart_from_the_trains(self):
        """T-4805 review: each judged commit has another parent, so the one-file base cache missed every time and was
        overwritten under the next lane train; the push hold has its own file."""
        path = os.path.join(self.p.dir, "selfgate-base.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write("train's cache")
        self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard")
        self.assertIn("loosen", self.ship(keep_cache=True)[0])
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read(), "train's cache")

    def test_a_gate_that_cannot_run_holds_the_direct_commit(self):
        from unittest import mock

        from sampo import selfgate
        sha = self.commit({"plugin/lib/fmguard.py": "x = 2\n"}, "loosen the guard")
        with mock.patch.object(selfgate, "_tree", side_effect=OSError("disk full")):
            why, _ = self.ship()
        self.assertIn(sha[:8], why)
        self.assertIn("couldn't run", why)
        self.assertNotIn("loosen the guard", self.main_log())


class SigTermNotRepeated(ForemanTestCase):
    """T-6847: a ship a signal stopped (its record says `ship ended by SIGTERM`, exit 143) is a stop, not a failure: three in
    a row raise no urgent andon and no discovered task."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_three_ships_ended_by_sigterm_in_a_row_raise_no_andon(self):
        p = c.find_project(self.repo)
        for _ in range(3):
            c.log_event(p, "ship_done", data={"outcome": "exception", "exit": 143, "red": [], "seconds": 23.3,
                                              "why": "ship ended by SIGTERM"})
            c.repeat_check(p, "ship")
        self.assertEqual(c.repeat_andons(p), [])
        self.assertEqual([b for b in c.load_briefs(p) if b.title.startswith("Repeated exception")], [])

    def test_the_same_text_with_a_failing_exit_still_raises_an_andon(self):
        """T-6847: the exemption needs a signal exit, so a suite line that says `ship ended by SIGTERM` is no stop."""
        p = c.find_project(self.repo)
        for _ in range(3):
            c.log_event(p, "ship_done", data={"outcome": "exception", "exit": 1, "red": ["test_x"], "seconds": 5.0,
                                              "why": "ship ended by SIGTERM"})
            c.repeat_check(p, "ship")
        self.assertEqual(len(c.repeat_andons(p)), 1)
