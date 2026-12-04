"""T-8900: a per-remote concurrency cap on Sampo's network calls. Pushes, fetches, ls-remotes and gh calls to one host never
run more than the cap (SAMPO_REMOTE_CAP, default 2) at once, across threads and separate processes (lane pilots, the
runner and ship are separate processes), while another host proceeds; a local git call takes no slot, and a wait past the
bound proceeds and logs. The slots are flock files in the state folder, so a process that dies frees its slot."""
import os
import subprocess
import sys
import threading
import time
import types
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)
from helpers import SampoTestCase
from sampo import board, ci, claims, eco, remotecap
from sampo import core as c

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")


def git(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def peak(spans):
    """The most (start, end) spans open at one instant."""
    edges = sorted([(s, 1) for s, _ in spans] + [(e, -1) for _, e in spans], key=lambda x: (x[0], x[1]))
    now = best = 0
    for _, d in edges:
        now += d
        best = max(best, now)
    return best


class Recorder:
    """A stand-in for remotecap.slot that notes the host and wait it was asked for."""

    def __init__(self):
        self.calls = []

    def __call__(self, host, wait=None):
        if host:  # slot(None) is the local call: it holds nothing
            self.calls.append(host)
        import contextlib
        return contextlib.nullcontext(True)


class Env(SampoTestCase):
    def setUp(self):
        super().setUp()
        os.environ.pop("SAMPO_REMOTE_CAP", None)
        os.environ.pop("FOREMAN_NO_NET", None)
        os.environ.pop("GH_HOST", None)
        self.state = c.state_dir()


class HostOf(unittest.TestCase):
    def test_ssh_scp_https_and_credentials_share_one_lowercase_host(self):
        for url in ("git@GitHub.com:o/r.git", "ssh://git@github.com:22/o/r.git", "ssh://git@ssh.github.com:443/o/r.git",
                    "https://user:tok3n@github.com/o/r.git", "https://api.github.com/repos/o/r", "HTTPS://GITHUB.COM/o/r",
                    "github.com"):
            self.assertEqual(remotecap.host_of(url), "github.com", url)

    def test_another_host_keeps_its_own_name_and_never_carries_a_credential(self):
        self.assertEqual(remotecap.host_of("https://bob:secret@git.example.org:8443/x.git"), "git.example.org")
        self.assertEqual(remotecap.host_of("deploy@Git.Example.org:team/x.git"), "git.example.org")
        self.assertNotIn("secret", remotecap.host_of("https://bob:secret@git.example.org/x.git"))

    def test_a_file_url_and_a_local_path_key_by_their_path(self):
        self.assertEqual(remotecap.host_of("file:///srv/x.git"), "/srv/x.git")
        self.assertEqual(remotecap.host_of("/srv/x.git"), "/srv/x.git")
        self.assertEqual(remotecap.host_of("/srv/a/../x.git"), "/srv/x.git")
        self.assertNotEqual(remotecap.host_of("/srv/x.git"), remotecap.host_of("/srv/y.git"))


class GitHost(Env):
    def test_only_network_subcommands_have_a_host(self):
        for sub in ("push", "fetch", "pull", "ls-remote", "clone"):
            self.assertIsNotNone(remotecap.git_host(self.tmp, [sub, "file:///srv/x.git"]), sub)
        for sub in ("status", "rev-parse", "log", "remote", "commit", "merge", "diff", "worktree", "cat-file", "branch"):
            self.assertIsNone(remotecap.git_host(self.tmp, [sub, "origin"]), sub)

    def test_a_remote_name_resolves_through_its_push_url_and_options_are_skipped(self):
        repo = self.repo
        git(repo, "remote", "add", "origin", "https://tok@GitHub.com/o/r.git")
        git(repo, "remote", "set-url", "--push", "origin", "git@ssh.github.com:o/r.git")
        for argv in (["push", "origin", "main"], ["push", "-q", "--force-with-lease", "origin"], ["fetch", "--quiet", "--", "origin", "x"],
                     ["ls-remote", "--exit-code", "origin", "refs/heads/main"], ["push", "-o", "ci.skip", "origin"],
                     ["fetch", "--depth", "1", "origin"]):
            self.assertEqual(remotecap.git_host(repo, argv), "github.com", argv)

    def test_no_remote_named_means_origin_and_an_unknown_name_keys_by_itself(self):
        repo = self.repo
        git(repo, "remote", "add", "origin", "https://git.example.org/o/r.git")
        self.assertEqual(remotecap.git_host(repo, ["fetch"]), "git.example.org")
        self.assertEqual(remotecap.git_host(repo, ["push", "nowhere"]), "nowhere")

    def test_clone_keys_by_the_url_it_is_given(self):
        self.assertEqual(remotecap.git_host(self.tmp, ["clone", "--depth", "1", "--", "https://github.com/o/r", "dest"]), "github.com")


class Cap(Env):
    def test_default_two_and_the_env_sets_it(self):
        self.assertEqual(remotecap.cap(), 2)
        for val, want in (("3", 3), ("1", 1), ("0", 0), ("off", 0), ("OFF", 0), ("no", 0), ("-4", 0), ("junk", 2), ("", 2), ("9999", 64)):
            with mock.patch.dict(os.environ, {"SAMPO_REMOTE_CAP": val}):
                self.assertEqual(remotecap.cap(), want, val)

    def test_off_takes_no_slot_so_many_callers_overlap(self):
        with mock.patch.dict(os.environ, {"SAMPO_REMOTE_CAP": "off"}):
            spans, lock = [], threading.Lock()

            def one():
                with remotecap.slot("h.example") as held:
                    self.assertFalse(held)
                    s = time.time()
                    time.sleep(0.2)
                    with lock:
                        spans.append((s, time.time()))
            ts = [threading.Thread(target=one) for _ in range(5)]
            [t.start() for t in ts]
            [t.join() for t in ts]
            self.assertEqual(peak(spans), 5)

    def test_no_net_takes_no_slot_and_does_not_wait(self):
        with mock.patch.dict(os.environ, {"SAMPO_REMOTE_CAP": "1", "FOREMAN_NO_NET": "1"}), remotecap.slot("h.example"):
            t = time.time()
            with remotecap.slot("h.example", wait=5) as held:
                self.assertFalse(held)
            self.assertLess(time.time() - t, 1)


class Contention(Env):
    def test_threads_never_hold_more_than_the_cap_and_fill_it(self):
        spans, lock = [], threading.Lock()

        def one():
            with remotecap.slot("h.example", wait=30) as held:
                self.assertTrue(held)
                s = time.time()
                time.sleep(0.15)
                with lock:
                    spans.append((s, time.time()))
        ts = [threading.Thread(target=one) for _ in range(3 * remotecap.cap() + 1)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(len(spans), 7)
        self.assertEqual(peak(spans), 2)

    def test_a_second_host_proceeds_while_the_first_is_full(self):
        with remotecap.slot("a.example"), remotecap.slot("a.example"):
            t = time.time()
            with remotecap.slot("b.example", wait=5) as held:
                self.assertTrue(held)
            self.assertLess(time.time() - t, 1)

    def test_a_full_host_makes_a_third_caller_wait_then_a_freed_slot_admits_it(self):
        got = []
        with remotecap.slot("a.example"):
            with remotecap.slot("a.example"):
                th = threading.Thread(target=lambda: got.append(remotecap.slot("a.example", wait=20).__enter__()))
                th.start()
                time.sleep(0.4)
                self.assertEqual(got, [])  # still waiting: both slots are held
            th.join(10)  # one slot freed: the third caller gets in
        self.assertEqual(got, [True])

    def test_separate_processes_never_hold_more_than_the_cap(self):
        log = os.path.join(self.tmp, "spans.log")
        code = ("import os, sys, time\nsys.path.insert(0, sys.argv[1])\nfrom sampo import remotecap\n"
                "go = float(sys.argv[2])\nwhile time.time() < go:\n    time.sleep(0.005)\n"
                "with remotecap.slot('h.example', wait=60) as held:\n    s = time.time()\n    time.sleep(0.3)\n"
                "    os.write(os.open(sys.argv[3], os.O_WRONLY | os.O_APPEND | os.O_CREAT), "
                "f'{int(held)} {s} {time.time()}\\n'.encode())\n")
        env = dict(os.environ, FOREMAN_STATE=self.state, SAMPO_REMOTE_CAP="2")
        go = time.time() + 2.5
        procs = [subprocess.Popen([sys.executable, "-c", code, LIB, repr(go), log], env=env, stderr=subprocess.PIPE)
                 for _ in range(5)]
        for p in procs:
            err = p.communicate(timeout=120)[1]
            self.assertEqual(p.returncode, 0, err)
        rows = [ln.split() for ln in open(log).read().splitlines()]
        self.assertEqual(len(rows), 5)
        self.assertTrue(all(r[0] == "1" for r in rows), rows)
        self.assertEqual(peak([(float(r[1]), float(r[2])) for r in rows]), 2)

    def test_a_killed_holder_frees_its_slot(self):
        code = ("import sys, time\nsys.path.insert(0, sys.argv[1])\nfrom sampo import remotecap\n"
                "with remotecap.slot('h.example'):\n    print('in', flush=True)\n    time.sleep(60)\n")
        with mock.patch.dict(os.environ, {"SAMPO_REMOTE_CAP": "1"}):
            p = subprocess.Popen([sys.executable, "-c", code, LIB], stdout=subprocess.PIPE, env=dict(os.environ, FOREMAN_STATE=self.state))
            try:
                self.assertEqual(p.stdout.readline().strip(), b"in")
                with remotecap.slot("h.example", wait=0.3) as held:
                    self.assertFalse(held)  # the cap of one is held by the other process
            finally:
                p.kill()
                p.wait()
            with remotecap.slot("h.example", wait=5) as held:
                self.assertTrue(held)  # a dead process's flock is gone

    def test_a_wait_past_the_bound_proceeds_and_logs_without_the_credential(self):
        with mock.patch.dict(os.environ, {"SAMPO_REMOTE_CAP": "1"}), remotecap.slot("h.example"):
            t = time.time()
            with remotecap.slot(remotecap.host_of("https://u:s3cret@h.example/x"), wait=0.3) as held:
                self.assertFalse(held)
            self.assertGreaterEqual(time.time() - t, 0.3)
            self.assertLess(time.time() - t, 5)
        text = open(os.path.join(self.state, "remote-cap.log")).read()
        self.assertIn("h.example", text)
        self.assertNotIn("s3cret", text)

    def test_an_unwritable_state_folder_proceeds_without_a_slot(self):
        with mock.patch.object(remotecap, "slot_dir", side_effect=OSError("read-only")), remotecap.slot("h.example") as held:
            self.assertFalse(held)


class Wired(Env):
    def setUp(self):
        super().setUp()
        self.bare = os.path.join(self.tmp, "remote.git")
        git(self.tmp, "init", "--bare", self.bare)
        git(self.repo, "remote", "add", "origin", "file://" + self.bare)

    def test_core_git_takes_a_slot_for_network_calls_only(self):
        rec = Recorder()
        with mock.patch.object(remotecap, "slot", rec):
            c._git(self.repo, "status", "--porcelain")
            c._git(self.repo, "rev-parse", "HEAD")
            c._git(self.repo, "remote", "get-url", "origin")
            self.assertEqual(rec.calls, [])
            r = c._git(self.repo, "ls-remote", "origin", proc=True, timeout=20)
            self.assertEqual(r.returncode, 0, r.stderr)
            c._git(self.repo, "-C", ".", "fetch", "-q", "origin", timeout=20)
            r = c._git(self.repo, "push", "-q", "origin", "HEAD:refs/heads/main", proc=True, timeout=20)
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(rec.calls, [self.bare] * 3)

    def test_core_git_with_the_cap_held_by_others_still_returns_after_the_bound(self):
        with mock.patch.object(remotecap, "WAIT_MAX", 0.3), mock.patch.dict(os.environ, {"SAMPO_REMOTE_CAP": "1"}), \
                remotecap.slot(self.bare):
            t = time.time()
            r = c._git(self.repo, "ls-remote", "origin", proc=True, timeout=0.5)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertLess(time.time() - t, 10)

    def test_claims_git_takes_a_slot_for_network_calls_only(self):
        cl = claims.Claims(self.repo, remote="file://" + self.bare, session="s")
        rec = Recorder()
        with mock.patch.object(remotecap, "slot", rec):
            cl._git("cat-file", "-e", "HEAD")
            cl._git("rev-list", "--max-parents=0", "HEAD")
            self.assertEqual(rec.calls, [])
            self.assertIsNotNone(cl._remote_refs())
            cl._git("fetch", "--quiet", "--", cl.remote, "+refs/heads/none:refs/heads/none")
        self.assertEqual(rec.calls, [self.bare] * 2)

    def test_ci_and_board_gh_runners_key_by_the_forge_host(self):
        ok = types.SimpleNamespace(returncode=0, stdout="{}", stderr="")
        p = types.SimpleNamespace(root=self.repo)
        for env, want in (({}, "github.com"), ({"GH_HOST": "Ghe.Example.com"}, "ghe.example.com")):
            rec = Recorder()
            with mock.patch.dict(os.environ, env), mock.patch.object(remotecap, "slot", rec), \
                    mock.patch("subprocess.run", return_value=ok):
                ci._gh(p, "run", "list")
                board._gh(self.repo, "pr", "list")
                eco._gh(p, ["issue", "list"])
            self.assertEqual(rec.calls, [want] * 3, env)

    def test_a_gh_failure_still_raises_and_frees_the_slot(self):
        bad = types.SimpleNamespace(returncode=1, stdout="", stderr="boom")
        with mock.patch.dict(os.environ, {"SAMPO_REMOTE_CAP": "1"}), mock.patch("subprocess.run", return_value=bad):
            with self.assertRaises(RuntimeError):
                board._gh(self.repo, "pr", "list")
        with remotecap.slot("github.com", wait=2) as held:
            self.assertTrue(held)

    def test_the_public_api_fallback_shares_the_github_slot_and_a_no_net_run_takes_none(self):
        import io
        p = types.SimpleNamespace(root=self.repo, dir=self.tmp, slug="x")
        body = mock.MagicMock()
        body.__enter__.return_value = io.StringIO("[]")
        rec = Recorder()
        with mock.patch.object(remotecap, "slot", rec), mock.patch("sampo.foresight.github_repo", return_value="o/r"), \
                mock.patch.object(c, "read_meta", return_value={}), mock.patch("urllib.request.urlopen", return_value=body):
            self.assertEqual(ci._api(p, "actions/runs", RuntimeError("no gh")), [])
        self.assertEqual(rec.calls, ["github.com"])
        rec = Recorder()
        with mock.patch.object(remotecap, "slot", rec), mock.patch("sampo.foresight.github_repo", return_value="o/r"), \
                mock.patch.object(c, "read_meta", return_value={"sensitive": True}), \
                mock.patch("urllib.request.urlopen", side_effect=AssertionError("network")):
            with self.assertRaises(RuntimeError):
                ci._api(p, "actions/runs", RuntimeError("no gh"))
        self.assertEqual(rec.calls, [])


if __name__ == "__main__":
    unittest.main()
