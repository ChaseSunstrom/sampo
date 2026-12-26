"""T-5201. All destinations and Git repositories in these tests are local disposable fixtures."""
# map-links: plugin/lib/sampo/reach.py plugin/lib/sampo/train.py plugin/lib/sampo/update.py
import io
import json
import os
from pathlib import Path
import subprocess
import time
from types import SimpleNamespace
from unittest import mock

from test_lane_train import TrainCase
from test_reach_needs import commit, head
from sampo import bus, core as c, reach


# Only the fixture directories and two expected commands are accepted. No shell or real SSH.
STANDIN = """#!/usr/bin/python3
import json, os, pathlib, shlex, subprocess, sys
peer, cmd = sys.argv[-2:]
base = pathlib.Path(__file__).parent
assert peer in ('ready', 'dirty', 'down', 'wrong')
root = base / peer
with open(base/'calls', 'a') as out:
    print(peer, cmd, file=out)
if peer == 'down':
    sys.exit(255)
assert root.is_dir()
words = shlex.split(cmd)
if words == ['git-receive-pack', str(root)]:
    os.execlp('git-receive-pack', 'git-receive-pack', str(root))
assert words == [str(root/'plugin/bin/fm'), 'update', '--from', 'refs/heads/sampo-latest', '--json']
def git(*args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()
if git('status', '--porcelain'):
    print(json.dumps({'status':'refused','why':'private details'}))
    sys.exit(2)
git('merge', '--ff-only', '--quiet', words[3])
print(json.dumps({'status':'updated','to':'wrong' if peer == 'wrong' else git('rev-parse', 'HEAD')}))
"""


class Deploy(TrainCase):
    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        self.root = Path(self.repo)
        self.config = self.root / ".git/sampo-reach.json"
        self.bin = Path(self.tmp, "standins")
        self.bin.mkdir()
        ssh = self.bin / "ssh"
        ssh.write_text(STANDIN)
        ssh.chmod(0o700)
        self.calls = self.bin / "calls"
        self.enterContext(mock.patch.object(reach, "SSH", (str(ssh), *reach.SSH[1:])))
        self.enterContext(mock.patch.dict(os.environ, dict(PATH=str(self.bin) + os.pathsep + os.environ["PATH"],
                                                      FOREMAN_NO_BACKGROUND="", FOREMAN_NO_NET="", SAMPO_NO_NET="",
                                                      SAMPO_NO_BACKGROUND="")))
        self.enterContext(mock.patch.object(c, "PLUGIN_ROOT", str(self.root / "plugin")))
        self.enterContext(mock.patch.object(bus, "send"))
        self.spawn = self.enterContext(mock.patch.object(reach, "_spawn", return_value=SimpleNamespace(pid=os.getpid())))
        self.peers = {}
        self.enterContext(mock.patch.object(bus, "remotes", return_value=self.peers))
        subprocess.run(["git", "-C", self.repo, "branch", "-M", "main"], check=True)
        self.base = commit(self.repo, {"plugin/.claude-plugin/plugin.json": '{"name":"sampo"}',
                                       "plugin/lib/example.py": "n=1"}, "install")
        self.tip = commit(self.repo, {"plugin/lib/example.py": "n=2"}, "land")

    def register(self, name):
        dest = self.bin / name
        if name != "down":
            subprocess.run(["git", "clone", "-q", "--local", self.repo, str(dest)], check=True)
            c._git(str(dest), "checkout", "-qb", "installed", self.base)
            self.assertEqual(head(dest), self.base)
        self.peers[name] = dict(target=name, fm=str(dest / "plugin/bin/fm"))
        return dest

    def authorize(self, names, **kw):
        self.config.write_text(json.dumps(dict({"enabled": True, "branch": "main",
                                                "boxes": {n: self.peers[n] for n in names}}, **kw)))
        self.config.chmod(0o600)

    def events(self):
        return [e["data"] for e in c.ledger_events(self.p, ("box_live",))]

    def landed(self):
        reach.after_merge(self.p, self.repo, self.base, self.tip, time.time())

    def test_train_lands_before_delivery_failure_and_a_dead_worker_does_not_hold_the_next_merge(self):
        from sampo import train
        ready = self.register("ready")
        self.register("down")
        self.authorize(["ready", "down"])
        marker = Path(reach._marker(self.p))
        marker.parent.mkdir()
        marker.write_text(json.dumps({"pid": os.getpid(), "start": -1}))
        tid = self.lane(1, "example.md")
        result = train._run(self.p, self.repo, [tid])
        self.assertEqual(result["merged"], [tid], result["left_out"])
        self.assertEqual(head(self.repo), result["tip"])
        self.spawn.assert_called_once()
        self.assertFalse(self.calls.exists())
        reach._drain(self.p)
        self.assertEqual(head(ready), result["tip"])
        self.assertEqual({e["status"] for e in self.events()}, {"updated", "unreachable"})

    def test_local_merge_pushes_each_authorized_clone_once_and_records_only_confirmed_success(self):
        ready, dirty = self.register("ready"), self.register("dirty")
        self.register("down")
        self.register("wrong")
        self.register("extra")
        (dirty / "plugin/lib/example.py").write_text("local changes")
        self.authorize(["ready", "dirty", "down", "wrong"])
        self.landed()
        self.spawn.assert_called_once()
        self.assertFalse(self.calls.exists(), "nothing inline in the landing process")
        reach._drain(self.p)
        self.assertEqual(head(ready), self.tip)
        self.assertEqual(head(dirty), self.base)
        self.assertEqual((dirty / "plugin/lib/example.py").read_text(), "local changes")
        self.assertEqual(c._git(str(dirty), "rev-parse", reach.BOX_REF).strip(), self.tip)
        self.assertEqual({e["box"]: e["status"] for e in self.events()},
                         dict(ready="updated", dirty="refused", down="unreachable", wrong="failed"))
        self.assertTrue(all(e["sha"] == self.tip and 0 <= e["seconds"] < 60 for e in self.events()))
        self.assertNotIn("private details", str(self.events()))
        calls = self.calls.read_text()
        self.assertEqual(calls.count(" update --from "), 3)
        self.assertNotIn("extra", calls)

    def test_default_off_exact_binding_and_operator_controls(self):
        self.register("ready")
        self.landed()
        self.authorize(["ready"], enabled=False)
        self.landed()
        self.authorize(["ready"])
        self.config.chmod(0o644)
        self.landed()
        self.config.chmod(0o600)
        with mock.patch.dict(os.environ, FOREMAN_NO_NET="1"):
            self.landed()
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="1"):
            self.landed()
        with mock.patch.object(c, "PLUGIN_ROOT", str(self.bin)):
            self.landed()
        reach.push_boxes(self.p, self.base, time.time())
        self.peers["ready"]["target"] = "different"
        self.landed()
        self.authorize(["ready"], branch="big/T-0001")
        self.landed()
        self.spawn.assert_not_called()
        self.assertFalse(self.calls.exists())
        for target, path in [("-options", "/opt/sampo/plugin/bin/fm"), ("box", "/tmp/../other/plugin/bin/fm"),
                             ("box:22", bus.REMOTE_FM), ("box", "$HOME/$(date)/plugin/bin/fm")]:
            self.assertIsNone(reach._destination(dict(target=target, fm=path)))
        self.assertEqual(reach._destination(dict(target="usr@host", fm=bus.REMOTE_FM)), "usr@host:.claude/sampo")

    def test_a_registered_box_nobody_lists_gets_a_notice_and_no_push(self):  # T-5201: the default stays off, but says so
        self.register("ready")
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            self.landed()
        self.assertIn("ready", err.getvalue())
        self.assertIn("sampo-reach.json", err.getvalue())
        self.spawn.assert_not_called()
        self.authorize(["ready"])
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            self.landed()
        self.assertNotIn("sampo-reach.json", err.getvalue(), "a listed box is pushed, not named as unlisted")

    def test_only_latest_head_replayed_while_busy(self):
        box = self.register("ready")
        self.authorize(["ready"])
        self.landed()
        push = reach._push_one
        seen = []

        def during(*args):
            push(*args)
            seen.append(args[1])
            if len(seen) == 1:
                for value in (3, 4):
                    self.tip = commit(self.repo, {"plugin/lib/example.py": str(value)}, "next")
                    self.landed()

        with mock.patch.object(reach, "_push_one", during):
            reach._drain(self.p)
        self.spawn.assert_called_once()
        self.assertEqual(len(seen), 2)
        self.assertEqual(seen[-1], self.tip)
        self.assertEqual(head(box), self.tip)
        self.assertFalse(Path(reach._marker(self.p)).exists())
        self.assertEqual(self.calls.read_text().count(" update --from "), 2)

    def test_revocation_and_redirect_fail_before_transport(self):
        self.register("ready")
        self.authorize(["ready"])
        self.landed()
        self.config.unlink()
        reach._drain(self.p)
        self.authorize(["ready"])
        c._git(self.repo, "config", "url.other:.pushInsteadOf", "ready:")
        self.landed()
        reach._drain(self.p)
        self.assertEqual([e["status"] for e in self.events()], ["refused", "refused"])
        self.assertFalse(self.calls.exists())

    def test_a_box_gets_no_trunk_that_is_red(self):
        from sampo import lanes
        self.register("ready")
        self.authorize(["ready"])
        self.landed()
        os.makedirs(lanes._pm_dir(self.p), exist_ok=True)
        c.write_atomic(os.path.join(lanes._pm_dir(self.p), self.tip + ".json"),
                       json.dumps({"sha": self.tip, "task": "T-1", "state": "kept", "n": 1, "classes": ["test_x.K"], "fix": "T-2"}))
        reach._drain(self.p)
        self.assertEqual([e["status"] for e in self.events()], ["refused"])
        self.assertFalse(self.calls.exists())
        lanes.pm_set(self.p, self.tip, state="settled")
        self.landed()
        reach._drain(self.p)
        self.assertEqual(self.events()[-1]["status"], "updated", "once its fix is on trunk")

    def test_non_fast_forward_ref_is_preserved_and_timeout_recorded(self):
        box = self.register("ready")
        old = commit(str(box), {"plugin/lib/local.py": "local"}, "other")
        c._git(str(box), "branch", "sampo-latest", old)
        self.authorize(["ready"])
        self.landed()
        reach._drain(self.p)
        self.assertEqual(c._git(str(box), "rev-parse", reach.BOX_REF).strip(), old)
        self.assertNotIn(" update --from ", self.calls.read_text())
        self.assertEqual(self.events()[0]["status"], "refused")
        self.landed()
        with mock.patch.object(reach, "_command", side_effect=subprocess.TimeoutExpired("stub", 5)):
            reach._drain(self.p)
        self.assertEqual(self.events()[-1]["status"], "unreachable")
