"""Sampo Factory deployment targets (T-10517): docker, compose and systemd runners and the agent's deploy hook.

Each runner plans the exact command lines for build, deploy, rollback and logs; the tests run them through fake
binaries that record every argv, so the recorded lines are the contract."""
import http.server
import json
import os
import shutil
import stat
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import agent as ag
from sampo.factory import targets as tg

# A fake binary: records its own name, argv, SAMPO_IMAGE_TAG, the environment names and PATH it was given, then prints
# FAKE_OUT (a log's text) and obeys FAKE_FAIL / FAKE_BIG.
FAKE = """#!{python} -I
import json, os, sys
with open(os.environ["FAKE_LOG"], "a") as f:
    f.write(json.dumps({{"prog": os.path.basename(sys.argv[0]), "argv": sys.argv[1:],
                         "tag": os.environ.get("SAMPO_IMAGE_TAG"),
                         "env": sorted(os.environ), "path": os.environ.get("PATH")}}) + "\\n")
if os.environ.get("FAKE_OUT") and sys.argv[1:2] != ["inspect"]:
    print(os.environ["FAKE_OUT"])
if os.environ.get("FAKE_BIG"):
    print("x" * 20000)
fail = os.environ.get("FAKE_FAIL")
if fail and fail in sys.argv[1:]:
    print("boom")
    sys.exit(3)
if sys.argv[1:2] == ["ps"]:   # what the running Sampo containers mount, from FAKE_MOUNTS
    print(os.environ.get("FAKE_MOUNTS") or "")
    sys.exit(0)
if sys.argv[1:2] == ["inspect"]:   # the label-and-image check and the running check, from FAKE_LABEL and FAKE_RUNNING
    if "Running" in " ".join(sys.argv):
        print(os.environ.get("FAKE_RUNNING") or "true")
    elif sys.argv[-1].endswith(("-next", "-prev")):   # the side containers: absent, unless FAKE_SIDE names their label
        if not os.environ.get("FAKE_SIDE"):
            print("Error: No such object: " + sys.argv[-1])
            sys.exit(1)
        print(os.environ["FAKE_SIDE"])
    else:
        found = os.environ.get("FAKE_LABEL") or "app|app:1.2"
        print(found if ".Config.Image" in " ".join(sys.argv) else found.split("|")[0])
    sys.exit(0)
print("ok " + " ".join(sys.argv[1:]))
"""

DOCKER = {"name": "app", "image": "app:1.2", "context": "/srv/app", "previous_image": "app:1.1"}
COMPOSE = {"project": "app", "file": "/srv/app/compose.yaml", "tag": "1.2", "previous_tag": "1.1"}
SYSTEMD = {"unit": "app.service"}
OWNED = ["inspect", "--format", '{{index .Config.Labels "sampo.target"}}', "app"]  # what a logs job asks first


class FakeClient:
    """The agent's client as the hook sees it. The hub challenge precedes the report. The job pull is a POST
    to JOBS_PATH (as collab's inbox pull is); each result is a POST to its job's result path."""

    def __init__(self, jobs=None, pull_error=None, post_error=None):
        self.jobs = jobs or []
        self.pull_error = pull_error
        self.post_error = post_error
        self.pulls, self.posts, self.challenges = [], [], []

    def post(self, path, body, auth=True):
        if path.endswith("/challenge"):  # T-12748: the tick proves the hub first; this fake is the hub that enrolled m1
            self.challenges.append((path, auth, len(self.posts), len(self.pulls)))
            from sampo.factory import machines
            return {"proof": machines.proof("t", path.split("/")[-2], body["nonce"])}
        if path == tg.JOBS_PATH:
            self.pulls.append(path)
            if self.pull_error:
                raise self.pull_error
            return {"jobs": self.jobs}
        if self.post_error:
            raise self.post_error
        self.posts.append((path, body))   # the posts the hub took
        return {}


class FactoryTargets(ForemanTestCase):
    # T-14195: a docker deploy first reads the old container's ports, env and volumes: three inspects before it acts
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-targets-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.log = os.path.join(self.tmp, "calls.jsonl")
        self.bindir = os.path.join(self.tmp, "bin")
        os.makedirs(self.bindir)
        for name in ("docker", "systemctl", "journalctl"):
            path = os.path.join(self.bindir, name)
            with open(path, "w") as f:
                f.write(FAKE.format(python=sys.executable))
            os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        self.bins = {n: os.path.join(self.bindir, n) for n in ("docker", "systemctl", "journalctl")}
        env = {"FAKE_LOG": self.log}
        for k in ("FAKE_FAIL", "FAKE_BIG", "FAKE_OUT", "FAKE_RUNNING", "FAKE_LABEL"):
            env[k] = ""
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        settle = mock.patch.object(tg, "SETTLE_SECONDS", 0)   # the settle wait is for real runs, not the tests
        settle.start()
        self.addCleanup(settle.stop)
        self.journal = os.path.join(self.tmp, "factory-targets.json")
        self.units = os.path.join(self.tmp, "factory-units.json")
        self.allow({"app.service": None})
        units = mock.patch.object(tg, "units_path", return_value=self.units)
        units.start()
        self.addCleanup(units.stop)
        self.docker_list = os.path.join(self.tmp, "factory-docker.json")
        self.allow_docker({"compose": {"app": "/srv/app/compose.yaml"}, "build": ["/srv/app"]})
        listed = mock.patch.object(tg, "docker_path", return_value=self.docker_list)
        listed.start()
        self.addCleanup(listed.stop)

    def allow_docker(self, listed):
        with open(self.docker_list, "w") as f:
            f.write(listed if isinstance(listed, str) else json.dumps(listed))

    def allow(self, units):
        with open(self.units, "w") as f:
            json.dump(units, f)

    def runner(self, kind):
        return tg.runner_for(kind, bins=self.bins)

    def calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return [json.loads(ln) for ln in f if ln.strip()]

    def argvs(self):
        return [(c["prog"], c["argv"]) for c in self.calls()]

    # -- command lines (planned; then executed through the fakes) ------------------------------------

    def test_docker_command_lines(self):
        r = self.runner("docker")
        self.assertEqual([s.argv[1:] for s in r.plan("build", DOCKER)], [["build", "-t", "app:1.2", "/srv/app"]])
        label = ["inspect", "--format", '{{index .Config.Labels "sampo.target"}}|{{.Config.Image}}', "app"]
        running = ["inspect", "--format", "{{.State.Running}}", "app-next"]
        side = [["inspect", "--format", '{{index .Config.Labels "sampo.target"}}|{{.Config.Image}}', n]
                for n in ("app-next", "app-prev")]
        self.assertEqual([s.argv[1:] for s in r.plan("deploy", DOCKER)], [
            label, *side,
            ["rm", "-f", "app-next"],
            ["run", "-d", "--label", "sampo.target=app", "--name", "app-next", "--restart", "unless-stopped", "app:1.2"],
            running,
            ["rm", "-f", "app-prev"],
            ["rename", "app", "app-prev"],
            ["rename", "app-next", "app"],
            ["rm", "-f", "app-prev"],
        ])
        self.assertEqual([s.argv[1:] for s in r.plan("rollback", DOCKER)], [
            label, *side,
            ["rm", "-f", "app-next"],
            ["run", "-d", "--label", "sampo.target=app", "--name", "app-next", "--restart", "unless-stopped", "app:1.1"],
            running,
            ["rm", "-f", "app-prev"],
            ["rename", "app", "app-prev"],
            ["rename", "app-next", "app"],
            ["rm", "-f", "app-prev"],
        ])
        self.assertEqual([s.argv[1:] for s in r.plan("logs", DOCKER, since="10m")],
                         [OWNED, ["logs", "--tail", "500", "--since", "10m", "app"]])

    def test_docker_deploy_keeps_the_old_container_until_the_new_one_runs(self):
        steps = self.runner("docker").plan("deploy", DOCKER)
        self.assertEqual([s.tolerate for s in steps],
                         [True, True, True, True, False, False, True, True, False, True])
        # the old one moves aside only after the new one ran and was seen running, and goes only once the new one has its name
        self.assertEqual(steps[7].argv[1:], ["rename", "app", "app-prev"])
        self.assertEqual(steps[9].argv[1:], ["rm", "-f", "app-prev"])

    def test_docker_extras_go_through_a_private_env_file_and_bad_values_are_refused(self):
        spec = dict(DOCKER, ports=["8080:80", "127.0.0.1:9000:9000/tcp"], env={"LOG_LEVEL": "info"},
                    volumes=["/srv/data:/var/lib/app:ro", "appdata:/cache"])
        with mock.patch.dict(os.environ, {"SAMPO_FACTORY_BIND_ROOTS": "/srv"}):
            run = self.runner("docker").plan("deploy", spec)[8]  # the host ports move the old container aside first
        self.assertEqual(run.argv[1:], ["run", "-d", "--label", "sampo.target=app", "--name", "app-next",
                                        "--restart", "unless-stopped", "--env-file", "@env-file",
                                        "-p", "8080:80", "-p", "127.0.0.1:9000:9000/tcp",
                                        "-v", "/srv/data:/var/lib/app:ro", "-v", "appdata:/cache", "app:1.2"])
        self.assertNotIn("LOG_LEVEL=info", run.argv)  # the value is not on the command line
        self.assertEqual(run.file_env, {"LOG_LEVEL": "info"})
        for bad in ({"ports": ["99999:80"]}, {"ports": ["1.2.3.999:80:80"]}, {"ports": "80"},
                    {"env": {"A B": "x"}}, {"env": {"A": 1}}, {"env": ["A=1"]}, {"env": {"A": "x\ny=z"}},
                    {"volumes": ["/srv/data"]}, {"volumes": ["/srv/data:/x;rm"]}, {"volumes": "/a:/b"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError), \
                    mock.patch.dict(os.environ, {"SAMPO_FACTORY_BIND_ROOTS": "/srv"}):
                self.runner("docker").plan("deploy", dict(DOCKER, **bad))

    def test_a_host_port_moves_the_old_container_aside_before_the_new_one_starts(self):
        steps = self.runner("docker").plan("deploy", dict(DOCKER, ports=["8080:80"]))
        argvs = [s.argv[1:] for s in steps]
        run = argvs.index(["run", "-d", "--label", "sampo.target=app", "--name", "app-next", "--restart",
                           "unless-stopped", "-p", "8080:80", "app:1.2"])
        self.assertLess(argvs.index(["stop", "app"]), run)
        self.assertLess(argvs.index(["rename", "app", "app-prev"]), run)
        self.assertEqual([b.argv[1:] for b in steps[run].on_fail],
                         [["rm", "-f", "app-next"], ["rename", "app-prev", "app"], ["start", "app"]])
        self.assertNotIn(["stop", "app"], [s.argv[1:] for s in self.runner("docker").plan("deploy", DOCKER)],
                         "a deploy with no host port keeps the old container running until the new one has started")

    def test_a_bind_mount_outside_the_listed_folders_and_the_docker_socket_are_refused(self):
        with mock.patch.dict(os.environ, {"SAMPO_FACTORY_BIND_ROOTS": "/srv"}):
            self.runner("docker").plan("deploy", dict(DOCKER, volumes=["/srv/data:/x", "appdata:/cache"]))
            for bad in ("/var/run/docker.sock:/var/run/docker.sock", "/srv/docker.sock:/x", "/etc:/x",
                        "/srv/../etc:/x", "/srvx/data:/x"):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    self.runner("docker").plan("deploy", dict(DOCKER, volumes=[bad]))
        with mock.patch.dict(os.environ, {"SAMPO_FACTORY_BIND_ROOTS": ""}), self.assertRaises(ValueError):
            self.runner("docker").plan("deploy", dict(DOCKER, volumes=["/srv/data:/x"]))  # none listed: none allowed

    def test_a_bind_folder_swapped_for_a_link_before_the_run_is_refused(self):  # the third reading
        root = os.path.realpath(os.path.join(self.tmp, "binds"))
        sub, old = os.path.join(root, "data", "sub"), os.path.join(root, "data", "old")
        os.makedirs(sub)
        os.symlink("data", os.path.join(root, "link"))
        spec = dict(DOCKER, volumes=[root + "/link/sub:/x"])

        def started():
            return [argv for _, argv in self.argvs() if argv[0] == "run"]
        self.enterContext(mock.patch.dict(os.environ, {"SAMPO_FACTORY_BIND_ROOTS": root}))
        for mounts in (root, root + "/data", "appdata," + root + "/data"):
            with self.subTest(mounts=mounts), mock.patch.dict(os.environ, {"FAKE_MOUNTS": mounts}):
                res = self.runner("docker").deploy(spec)
                self.assertEqual((res.ok, started()), (False, []))
                self.assertIn("mounts a folder above this one", res.output)
                self.assertIn("If it is app itself, which still runs while the new one starts, stop it first", res.output)
        with mock.patch.dict(os.environ, {"FAKE_MOUNTS": "appdata,%s,%s/dat" % (sub, root)}):
            self.assertTrue(self.runner("docker").deploy(spec).ok, "the same folder, or one beside it, is no danger")
        self.assertIn(sub + ":/x", started()[0], "docker gets the folder, not a path with a link in it")
        real = tg._execute

        def swap(step, timeout):
            if step.argv[1] == "ps":
                os.rename(sub, old)
                os.symlink("/", sub)
            return real(step, timeout)
        with mock.patch.object(tg, "_execute", swap):
            res = self.runner("docker").deploy(spec)
        self.assertEqual((res.ok, len(started())), (False, 1), "the job before it is the only one that ran")
        self.assertIn("volumes is not allowed", res.output)
        self.assertEqual(self.argvs()[-1][1], ["rm", "-f", "app-next"], "what the plan undoes is undone")

    def test_an_owner_check_accepts_an_unlabelled_container_of_either_image(self):
        check = tg._owned_by("app", {"app:1.2", "app:1.1"})
        self.assertTrue(check(0, "|app:1.1\n"))  # docker prints a missing label as an empty string
        self.assertTrue(check(0, "<no value>|app:1.2\n"))
        self.assertTrue(check(0, "app|app:0.9\n"))  # labelled for this target: whatever it runs
        self.assertFalse(check(0, "|app:0.9\n"))
        self.assertFalse(check(0, "other|app:1.2\n"))

    def test_a_side_container_another_target_owns_is_never_removed(self):
        with mock.patch.dict(os.environ, {"FAKE_SIDE": "other|app:1.2"}):
            res = self.runner("docker").deploy(DOCKER)
        self.assertFalse(res.ok)
        self.assertNotIn("rm", [c["argv"][0] for c in self.calls()], "nothing of another target is removed")
        self.assertIn("container app-next was not started by Sampo for app; remove or rename it", res.output)

    def test_a_refused_container_says_why_in_the_result(self):
        with mock.patch.dict(os.environ, {"FAKE_LABEL": "other|app:1.2"}):
            res = self.runner("docker").deploy(DOCKER)
        self.assertFalse(res.ok)
        self.assertIn("container app was not started by Sampo; remove or rename it", res.output)

    def test_compose_command_lines_and_tag_env(self):
        r = self.runner("compose")
        up = ["compose", "-p", "app", "-f", "/srv/app/compose.yaml", "up", "-d", "--remove-orphans"]
        build = r.plan("build", COMPOSE)
        self.assertEqual([s.argv[1:] for s in build], [["compose", "-p", "app", "-f", "/srv/app/compose.yaml", "build"]])
        self.assertEqual(build[0].env, {"SAMPO_IMAGE_TAG": "1.2"})
        deploy = r.plan("deploy", COMPOSE)
        self.assertEqual([s.argv[1:] for s in deploy], [up])
        self.assertEqual(deploy[0].env, {"SAMPO_IMAGE_TAG": "1.2"})
        rollback = r.plan("rollback", COMPOSE)
        self.assertEqual([s.argv[1:] for s in rollback], [up])
        self.assertEqual(rollback[0].env, {"SAMPO_IMAGE_TAG": "1.1"})
        logs = r.plan("logs", dict(COMPOSE, service="web"), since="10m")
        self.assertEqual([s.argv[1:] for s in logs], [
            ["compose", "-p", "app", "-f", "/srv/app/compose.yaml", "logs", "--no-color", "--tail", "500",
             "--since", "10m", "web"]])

    def test_systemd_command_lines(self):
        r = self.runner("systemd")
        with self.assertRaises(ValueError):   # no build step: refused, not a silent success
            r.plan("build", SYSTEMD)
        self.assertEqual([s.argv[1:] for s in r.plan("deploy", SYSTEMD)], [["daemon-reload"], ["restart", "app.service"]])
        self.assertEqual([s.argv[1:] for s in r.plan("logs", SYSTEMD, since="10m")],
                         [["-u", "app.service", "--since=-10m", "--no-pager", "-n", "500"]])
        self.assertEqual(r.plan("deploy", SYSTEMD)[0].argv[0], self.bins["systemctl"])
        self.assertEqual(r.plan("logs", SYSTEMD, since="10m")[0].argv[0], self.bins["journalctl"])

    def test_systemd_rollback_is_refused_not_reported_as_done(self):
        # nothing stages a previous release, so a restart of the same release would roll nothing back
        r = self.runner("systemd")
        with self.assertRaises(ValueError):
            r.plan("rollback", SYSTEMD)
        client = FakeClient(jobs=[{"id": "j1", "op": "rollback", "kind": "systemd", "seq": 1, "spec": SYSTEMD}])
        self.tick(client)
        self.assertEqual(self.calls(), [])
        self.assertFalse(client.posts[-1][1]["ok"])
        self.assertIn("staged previous release", client.posts[-1][1]["output"])

    def test_a_unit_the_machine_does_not_list_is_never_restarted(self):  # T-14211 (T-11181): the hub names sshd
        r = self.runner("systemd")
        for op in ("deploy", "rollback", "logs"):  # its journal is no more for the hub to read
            with self.assertRaisesRegex(ValueError, "sshd.service is not a unit a Factory job may restart"):
                r.plan(op, {"unit": "sshd.service", "tag": "1.2"})
        client = FakeClient(jobs=[{"id": "j1", "op": "deploy", "kind": "systemd", "seq": 1, "spec": {"unit": "sshd.service"}}])
        self.tick(client)
        self.assertEqual(self.calls(), [])
        self.assertFalse(client.posts[-1][1]["ok"])
        for text in ("[]", '{"app.service": "srv/app"}', "{"):  # a list that is not known is no list
            with open(self.units, "w") as f:
                f.write(text)
            with self.subTest(text=text), self.assertRaises(ValueError):
                r.plan("deploy", SYSTEMD)
        os.remove(self.units)
        with self.assertRaisesRegex(ValueError, "not a unit"):
            r.plan("deploy", SYSTEMD)

    def test_a_list_that_someone_else_can_write_allows_nothing(self):  # review of S-A2: all four lists are read by _owner_list
        path = os.path.join(self.tmp, "list.json")
        with open(path, "w") as f:
            f.write("{}")
        os.chmod(path, 0o600)
        self.assertEqual(tg._owner_list(path, "x"), {})
        for mode in (0o620, 0o602, 0o666):
            os.chmod(path, mode)
            with self.subTest(mode=oct(mode)), self.assertRaisesRegex(ValueError, "chmod 600"):
                tg._owner_list(path, "x")
        os.chmod(path, 0o644)
        self.assertEqual(tg._owner_list(path, "x"), {}, "others may read it")
        with mock.patch.object(tg.os, "geteuid", return_value=os.geteuid() + 1), self.assertRaisesRegex(ValueError, "another user"):
            tg._owner_list(path, "x")
        link = os.path.join(self.tmp, "link.json")
        os.symlink(path, link)
        with self.assertRaisesRegex(ValueError, "link"):
            tg._owner_list(link, "x")
        for odd in (self.tmp, os.path.join(self.tmp, "pipe")):
            if odd != self.tmp:
                os.mkfifo(odd)
            with self.subTest(odd=odd), self.assertRaises(ValueError):
                tg._owner_list(odd, "x")

    def test_a_compose_file_project_or_build_folder_the_machine_does_not_list_is_never_used(self):  # guard3-edges
        compose, docker = self.runner("compose"), self.runner("docker")
        self.assertGreaterEqual(set(tg.OPS), set("build deploy rollback logs".split()))  # none leaves the list with its case unseen
        for op in tg.OPS:
            for bad in ({"file": "/etc/evil/compose.yaml"}, {"project": "other"}, {"file": "/srv/app/../app/compose.yaml"}):
                with self.subTest(op=op, bad=bad), self.assertRaisesRegex(ValueError, "not one a Factory job may touch"):
                    compose.plan(op, dict(COMPOSE, **bad))
        for bad in ("/", "/srv/app/sub", "/srv/app/"):
            with self.subTest(context=bad), self.assertRaisesRegex(ValueError, "not a folder a Factory job may build"):
                docker.plan("build", dict(DOCKER, context=bad))
        client = FakeClient(jobs=[{"id": "j1", "op": "deploy", "kind": "compose", "seq": 1, "spec": dict(COMPOSE, project="x")},
                                  {"id": "j2", "op": "build", "kind": "docker", "spec": dict(DOCKER, context="/")}])
        self.tick(client)
        self.assertEqual(self.calls(), [])
        self.assertEqual([body["ok"] for path, body in client.posts if path.endswith("/result")], [False, False])
        for text in ("[]", "{", '{"compose": []}', '{"build": "/srv/app"}', '{"build": ["srv/app"]}', '{"files": []}',
                     '{"compose": {"app": null}}', '{"compose": {"-p": "/x"}}'):  # a list that is not known is no list
            self.allow_docker(text)
            with self.subTest(text=text), self.assertRaises(ValueError):
                compose.plan("deploy", COMPOSE)
            with self.subTest(text=text, op="build"), self.assertRaises(ValueError):
                docker.plan("build", DOCKER)
        os.remove(self.docker_list)
        with self.assertRaisesRegex(ValueError, "not one a Factory job may touch"):
            compose.plan("deploy", COMPOSE)
        with self.assertRaisesRegex(ValueError, "not a folder"):
            docker.plan("build", DOCKER)

    def test_only_the_targets_own_container_has_its_logs_read(self):  # guard3-edges
        for label in ("other|app:1.2", "<no value>|app:1.2", "|app:1.2"):  # the image does not vouch: the hub names it
            with self.subTest(label=label), mock.patch.dict(os.environ, {"FAKE_LABEL": label, "FAKE_OUT": "a secret line"}):
                res = self.runner("docker").logs(DOCKER)
                self.assertFalse(res.ok)
                self.assertEqual(res.output, "container app was not started by Sampo: its logs are not the hub's to read\n")
        self.assertEqual({c["argv"][0] for c in self.calls()}, {"inspect"})
        with mock.patch.dict(os.environ, {"FAKE_OUT": "a line"}):
            res = self.runner("docker").logs(DOCKER)
        self.assertTrue(res.ok)
        self.assertEqual(res.output.splitlines()[0], "a line", "the check's own output is no part of the log")

    def releases(self, *tags):
        root = os.path.join(self.tmp, "srv-app")
        for tag in tags:
            os.makedirs(os.path.join(root, "releases", tag), exist_ok=True)
        self.allow({"app.service": root})

        def link(name):
            path = os.path.join(root, name)
            return os.path.basename(os.readlink(path)) if os.path.islink(path) else None
        return root, lambda: (link("current"), link("previous"))

    def test_a_systemd_deploy_stages_the_release_before_it_and_a_rollback_returns_to_it(self):  # T-14211 (T-11181)
        root, links = self.releases("1.1", "1.2", "1.3")
        r = self.runner("systemd")
        with self.assertRaisesRegex(ValueError, "nothing to roll back to"):
            r.plan("rollback", SYSTEMD)
        with mock.patch.dict(os.environ, {"FAKE_OUT": "active"}):
            for tag, want in (("1.1", ("1.1", None)), ("1.2", ("1.2", "1.1")), ("1.2", ("1.2", "1.1")), ("1.3", ("1.3", "1.2"))):
                got = r.deploy(dict(SYSTEMD, tag=tag))
                self.assertTrue(got.ok, got.output)
                self.assertEqual(links(), want, "the same tag again keeps the release before it")
            self.assertEqual([a for _, a in self.argvs()][-3:],
                             [["daemon-reload"], ["restart", "app.service"], ["is-active", "app.service"]])
            self.assertTrue(r.rollback(SYSTEMD).ok)
            self.assertEqual(links(), ("1.2", "1.3"))
        with self.assertRaisesRegex(ValueError, "not staged"):
            r.plan("deploy", dict(SYSTEMD, tag="9.9"))
        for bad in ("../../etc", "", None):
            with self.subTest(tag=bad), self.assertRaises(ValueError):
                r.plan("deploy", dict(SYSTEMD, tag=bad))
        self.assertEqual(links(), ("1.2", "1.3"))
        os.remove(os.path.join(root, "previous"))
        os.symlink("/etc", os.path.join(root, "previous"))
        with self.assertRaisesRegex(ValueError, "must point into releases/"):
            r.plan("rollback", SYSTEMD)

    def test_a_deadline_after_a_systemd_release_is_up_still_records_the_one_before(self):
        """Else the job said failed while the new release ran, and a rollback went one release too far."""
        _, links = self.releases("1.1", "1.2", "1.3")
        r, real, clock = self.runner("systemd"), tg._execute, [0.0]

        def execute(step, timeout):
            got = real(step, timeout)
            if "is-active" in step.argv:
                clock[0] = 100.0
            return got
        with mock.patch.dict(os.environ, {"FAKE_OUT": "active"}):
            for tag in ("1.1", "1.2"):
                self.assertTrue(r.deploy(dict(SYSTEMD, tag=tag)).ok)
            with mock.patch.object(tg, "_execute", side_effect=execute), \
                    mock.patch.object(tg, "time", mock.Mock(monotonic=lambda: clock[0], sleep=lambda s: None)):
                res = r.run("deploy", dict(SYSTEMD, tag="1.3"), deadline=50.0)
        self.assertEqual((res.ok, links()), (True, ("1.3", "1.2")), res.output)

    def test_a_systemd_release_that_does_not_stay_up_goes_back_to_the_one_before(self):
        _, links = self.releases("1.1", "1.2")
        r = self.runner("systemd")
        with mock.patch.dict(os.environ, {"FAKE_OUT": "active"}):
            self.assertTrue(r.deploy(dict(SYSTEMD, tag="1.1")).ok)
        with mock.patch.dict(os.environ, {"FAKE_OUT": "failed"}):
            res = r.deploy(dict(SYSTEMD, tag="1.2"))
        self.assertFalse(res.ok)
        self.assertIn("app.service is not active on releases/1.2: back on releases/1.1", res.output)
        self.assertEqual(links(), ("1.1", None))
        self.assertEqual([a for _, a in self.argvs()][-1], ["restart", "app.service"], "restarted on the release before")

    def test_logs_since_in_days_is_sent_as_hours(self):
        # docker's --since has no days: 1d would be rejected at run time, so it is planned as 24h
        r = self.runner("docker")
        self.assertEqual([s.argv[1:] for s in r.plan("logs", DOCKER, since="1d")],
                         [OWNED, ["logs", "--tail", "500", "--since", "24h", "app"]])
        self.assertEqual(r.plan("logs", DOCKER, since="2d")[1].argv[5], "48h")

    # -- executed through the fakes -----------------------------------------------------------------

    def test_run_executes_exact_lines_through_fake_docker(self):
        res = self.runner("docker").deploy(DOCKER)
        self.assertTrue(res.ok)
        self.assertEqual(self.argvs(), [
            ("docker", ["inspect", "--format", '{{index .Config.Labels "sampo.target"}}|{{.Config.Image}}', "app"]),
            ("docker", ["inspect", "--format", '{{index .Config.Labels "sampo.target"}}|{{.Config.Image}}', "app-next"]),
            ("docker", ["inspect", "--format", '{{index .Config.Labels "sampo.target"}}|{{.Config.Image}}', "app-prev"]),
            ("docker", ["rm", "-f", "app-next"]),
            ("docker", ["run", "-d", "--label", "sampo.target=app", "--name", "app-next", "--restart", "unless-stopped",
                        "app:1.2"]),
            ("docker", ["inspect", "--format", "{{.State.Running}}", "app-next"]),
            ("docker", ["rm", "-f", "app-prev"]),
            ("docker", ["rename", "app", "app-prev"]),
            ("docker", ["rename", "app-next", "app"]),
            ("docker", ["rm", "-f", "app-prev"]),
        ])

    def test_a_failed_rename_puts_the_old_container_back_under_its_name(self):
        # the new container is renamed into place last: when that fails, the old one (moved to app-prev) goes back
        # under app, and the new one is removed, so the name serves the old release again
        ran = []

        def fake(step, timeout):
            ran.append(step.argv[1:])
            if step.argv[1:2] == ["inspect"]:
                return (0, "app|app:1.2\n") if "Labels" in step.argv[3] else (0, "true\n")
            return (1, "name in use\n") if step.argv[1:] == ["rename", "app-next", "app"] else (0, "")

        with mock.patch.object(tg, "_execute", side_effect=fake):
            res = self.runner("docker").deploy(DOCKER)
        self.assertFalse(res.ok)
        self.assertEqual(ran[-3:], [
            ["rename", "app-next", "app"],
            ["rename", "app-prev", "app"],
            ["rm", "-f", "app-next"],
        ])
        self.assertIn("name in use", res.output)

    def test_unreadable_binary_is_a_failed_result_not_an_exception(self):
        bad = os.path.join(self.tmp, "not-executable")
        with open(bad, "w") as f:
            f.write("echo hi\n")
        with mock.patch.dict(os.environ, {"SAMPO_DOCKER": bad}):
            res = tg.runner_for("docker").deploy(DOCKER)
        self.assertFalse(res.ok)
        self.assertEqual(res.code, 126)
        self.assertEqual(self.calls(), [])

    def test_compose_run_sets_the_tag_in_the_environment(self):
        res = self.runner("compose").rollback(COMPOSE)
        self.assertTrue(res.ok)
        self.assertEqual(self.calls()[0]["tag"], "1.1")

    def test_systemd_build_is_refused_and_runs_nothing(self):
        with self.assertRaises(ValueError):
            self.runner("systemd").build(SYSTEMD)
        client = FakeClient(jobs=[{"id": "j1", "op": "build", "kind": "systemd", "spec": SYSTEMD}])
        with mock.patch.dict(os.environ, {"SAMPO_DOCKER": self.bins["docker"]}):
            self.tick(client)
        self.assertEqual(self.calls(), [])
        self.assertFalse(client.posts[-1][1]["ok"])

    def test_a_crashing_new_container_keeps_the_old_one(self):
        with mock.patch.dict(os.environ, {"FAKE_RUNNING": "false"}):
            res = self.runner("docker").deploy(DOCKER)
        self.assertFalse(res.ok)
        self.assertEqual([c["argv"][0] for c in self.calls()], ["inspect", "inspect", "inspect", "rm", "run", "inspect", "rm"])
        self.assertEqual(self.calls()[-1]["argv"], ["rm", "-f", "app-next"])  # the old container was never moved

    def test_a_container_that_is_neither_labelled_nor_the_same_image_is_refused_before_anything_runs(self):
        with mock.patch.dict(os.environ, {"FAKE_LABEL": "<no value>|app:0.9"}):
            res = self.runner("docker").deploy(DOCKER)
        self.assertFalse(res.ok)
        self.assertEqual([c["argv"][0] for c in self.calls()], ["inspect"])

    def test_an_unlabelled_container_running_the_target_image_is_adopted(self):
        with mock.patch.dict(os.environ, {"FAKE_LABEL": "<no value>|app:1.2"}):
            res = self.runner("docker").deploy(DOCKER)
        self.assertTrue(res.ok)
        self.assertEqual(self.calls()[-2]["argv"], ["rename", "app-next", "app"])  # adopted: it is replaced like any other

    def test_only_a_missing_container_counts_as_absent_for_the_label_check(self):
        check = self.runner("docker").plan("deploy", DOCKER)[0].expect
        self.assertTrue(check(1, "Error: No such object: app\n"))
        self.assertFalse(check(1, "Cannot connect to the Docker daemon\n"))  # a daemon error is not "no container"
        self.assertFalse(check(124, "timed out after 600 s\n"))
        self.assertTrue(check(0, "app|app:1.2\n"))

    def test_a_name_outside_the_pattern_or_the_side_names_is_refused_and_runs_nothing(self):
        for name in ("app-next", "app-prev", "app;rm", "-app"):
            with self.assertRaises(ValueError):
                self.runner("docker").deploy(dict(DOCKER, name=name))
        self.assertEqual(self.calls(), [])

    def test_each_step_is_capped_by_the_time_left_in_the_tick(self):
        seen = []

        def fake(step, timeout):
            seen.append(timeout)
            return 0, ("app|app:1.2\n" if "Labels" in " ".join(step.argv) else "true\n")

        with mock.patch.object(tg, "_execute", side_effect=fake):
            self.assertTrue(self.runner("docker").run("deploy", DOCKER, deadline=time.monotonic() + 3).ok)
            self.assertEqual(len(seen), 10)
            self.assertTrue(all(t <= 3 for t in seen[:-2]), seen)
            self.assertEqual(seen[-2:], [tg.RUN_SECONDS] * 2, "the swap, once begun, and the clearing up after it are not cut")
            seen.clear()
            self.assertTrue(self.runner("docker").run("deploy", DOCKER).ok)
            self.assertEqual(set(seen), {tg.RUN_SECONDS})
            seen.clear()
            res = self.runner("docker").run("deploy", DOCKER, deadline=time.monotonic() - 1)
        self.assertFalse(res.ok)
        self.assertEqual(seen, [])  # the tick is already spent: no step runs

    def deploy_cut_at(self, spec, k, how="before", old=True, **more):
        """A deploy on a docker held in memory, whose deadline ends at command k: `before` it is sent, or while it runs, with
        its work "done" or "undone" where the deadline cuts it. A command given its own full limit runs on to its end.
        Returns (the result, the containers left as {name: [release, running]}, commands sent)."""
        boxes = {"app": ["old", True]} if old else {}
        boxes.update(more)
        clock, sent = [0.0], []

        def docker(argv):
            verb, last = argv[0], argv[-1]
            if verb == "ps":
                return 0, ""
            if verb == "run":
                name = argv[argv.index("--name") + 1]
                if name in boxes:
                    return 125, "name in use\n"
                boxes[name] = ["new", True]
                return 0, "id\n"
            name = argv[1] if verb == "rename" else last
            if name not in boxes:
                return 1, "Error: No such object: %s\n" % name
            if verb == "inspect":
                return 0, ("true\n" if boxes[name][1] else "false\n") if "Running" in argv[2] else "app|app:1.1\n"
            if verb == "rename":
                if last in boxes:
                    return 1, "name in use\n"
                boxes[last] = boxes.pop(name)
            elif verb == "rm":
                del boxes[name]
            else:
                boxes[name][1] = {"stop": False, "start": True}[verb]
            return 0, ""

        def execute(step, timeout):
            self.assertGreater(timeout, 0)
            sent.append(step.argv[1:])
            if len(sent) == k + 1 and how != "before":
                clock[0] = 100.0
                if timeout > 50:
                    return docker(sent[-1])
                if how == "done":
                    docker(sent[-1])
                return 124, "timed out\n"
            got = docker(sent[-1])
            if len(sent) == k and how == "before":
                clock[0] = 100.0
            return got

        clock[0] = 100.0 if k == 0 and how == "before" else 0.0
        with mock.patch.object(tg, "_execute", side_effect=execute), \
                mock.patch.object(tg, "time", mock.Mock(monotonic=lambda: clock[0], sleep=lambda s: None)):
            res = self.runner("docker").run("deploy", spec, deadline=50.0)
        return res, boxes, sent

    def test_a_deadline_at_any_step_leaves_the_old_container_serving_or_the_new_one_in_its_place(self):
        bind = os.path.realpath(self.tmp)
        self.enterContext(mock.patch.dict(os.environ, {"SAMPO_FACTORY_BIND_ROOTS": bind}))
        for what, spec in (("side", DOCKER), ("side, a folder", dict(DOCKER, volumes=[bind + ":/x"])),
                           ("host port", dict(DOCKER, ports=["8080:80"])),
                           ("host port, a folder", dict(DOCKER, ports=["8080:80"], volumes=[bind + ":/x"]))):
            whole, boxes, sent = self.deploy_cut_at(spec, 99)
            self.assertEqual((whole.ok, boxes), (True, {"app": ["new", True]}), what)
            for how in ("before", "done", "undone"):
                for k in range(len(sent)):
                    with self.subTest(what=what, how=how, at=" ".join(sent[k][:3])):
                        res, left, _ = self.deploy_cut_at(spec, k, how)
                        # the swap has begun, or only the old one's removal is left: the deploy is done, and it says so
                        done = k == len(sent) - 1 or (how != "before" and sent[k] == ["rename", "app-next", "app"])
                        self.assertEqual((res.ok, left), (done, {"app": ["new" if done else "old", True]}), res.output)

    def test_a_deadline_during_a_first_deploy_leaves_no_container(self):
        for spec in (DOCKER, dict(DOCKER, ports=["8080:80"])):
            _, _, sent = self.deploy_cut_at(spec, 99, old=False)
            for k in range(len(sent) - 1):
                with self.subTest(ports=spec.get("ports"), at=sent[k]):
                    res, left, _ = self.deploy_cut_at(spec, k, old=False)
                    self.assertEqual((res.ok, left), (False, {}), res.output)

    def test_a_deadline_never_removes_a_side_container_of_another_owner(self):
        inspected = [["inspect", "inspect", "inspect"][:n] for n in (0, 1, 2)]
        for k, verbs in enumerate(inspected):
            res, left, sent = self.deploy_cut_at(DOCKER, k, **{"app-next": ["theirs", True]})
            self.assertEqual((res.ok, [a[0] for a in sent]), (False, verbs))
            self.assertEqual(left["app-next"], ["theirs", True], "before the checks are through, nothing is undone")

    def test_an_env_file_that_cannot_be_written_puts_the_stopped_container_back(self):
        spec = dict(DOCKER, ports=["8080:80"], env={"A": "b"})
        for error, said in ((OSError(28, "No space left on device"), "No space left on device"),
                            (UnicodeEncodeError("utf-8", "s3cret\ud800", 6, 7, "surrogates not allowed"), "UnicodeEncodeError")):
            with self.subTest(said=said), mock.patch.object(tg, "_env_file", side_effect=error):
                res, left, _ = self.deploy_cut_at(spec, 99)
                self.assertEqual((res.ok, left), (False, {"app": ["old", True]}))
                self.assertIn(said, res.output)
                self.assertNotIn("s3cret", res.output)

    def test_an_env_value_that_is_no_text_is_refused_before_anything_runs(self):
        with self.assertRaisesRegex(ValueError, "env is not allowed: 'A'"):
            self.runner("docker").deploy(dict(DOCKER, env={"A": "s3cret\ud800"}))
        self.assertEqual(self.calls(), [])

    def test_an_env_file_whose_write_fails_is_not_left_behind(self):  # it holds secrets, and its path is lost with the error
        kept = os.path.join(self.tmp, "envs")
        os.mkdir(kept)
        with mock.patch.object(tg.tempfile, "tempdir", kept):
            with self.assertRaises(ValueError):
                tg._env_file({"A": "s3cret", "B": "\ud800"})
            with mock.patch.object(tg.os, "fchmod", side_effect=OSError(28, "No space left on device")), self.assertRaises(OSError):
                tg._env_file({"A": "s3cret"})
            self.assertEqual(os.listdir(kept), [])
            with open(tg._env_file({"A": "é"}), encoding="utf-8") as f:
                self.assertEqual(f.read(), "A=é\n")

    def test_the_settle_wait_is_bounded_by_the_time_left(self):
        slept = []
        with mock.patch.object(tg, "SETTLE_SECONDS", 5), mock.patch.object(tg.time, "sleep", side_effect=slept.append):
            self.assertTrue(self.runner("docker").run("deploy", DOCKER, deadline=time.monotonic() + 2).ok)
        settles = [s for s in slept if s > 1]  # the one settle wait; the other sleeps are the lock's short polls
        self.assertEqual(len(settles), 1)
        self.assertLessEqual(settles[0], 2)

    def test_the_env_file_is_private_and_removed_after_the_run(self):
        seen = {}

        def fake(step, timeout):
            if "--env-file" in step.argv:
                path = step.argv[step.argv.index("--env-file") + 1]
                seen["path"], seen["mode"] = path, os.stat(path).st_mode & 0o777
                with open(path) as f:
                    seen["text"] = f.read()
            return 0, ("app|app:1.2\n" if "Labels" in " ".join(step.argv) else "true\n")

        with mock.patch.object(tg, "_execute", side_effect=fake):
            res = self.runner("docker").deploy(dict(DOCKER, env={"TOKEN_X": "s3cret"}))
        self.assertTrue(res.ok)
        self.assertEqual(seen["mode"], 0o600)
        self.assertEqual(seen["text"], "TOKEN_X=s3cret\n")
        self.assertFalse(os.path.exists(seen["path"]))
        self.assertNotIn("s3cret", str(self.calls()))

    def test_failed_run_stops_the_deploy_and_keeps_the_old_container(self):
        with mock.patch.dict(os.environ, {"FAKE_FAIL": "run"}):
            res = self.runner("docker").deploy(DOCKER)
        self.assertFalse(res.ok)
        self.assertEqual(res.code, 3)
        self.assertIn("boom", res.output)
        # the new container never started, so the old one is never removed or renamed over
        self.assertEqual([c["argv"][0] for c in self.calls()], ["inspect"] * 3 + ["rm", "run", "rm"])
        self.assertEqual(self.calls()[-1]["argv"], ["rm", "-f", "app-next"])

    def test_failed_rm_does_not_stop_the_run(self):
        with mock.patch.dict(os.environ, {"FAKE_FAIL": "rm"}):
            res = self.runner("docker").deploy(DOCKER)
        self.assertTrue(res.ok)
        self.assertEqual([c["prog"] for c in self.calls()], ["docker"] * 10)

    def test_output_is_capped(self):
        with mock.patch.dict(os.environ, {"FAKE_BIG": "1"}):
            res = self.runner("docker").build(DOCKER)
        self.assertTrue(res.ok)
        self.assertLessEqual(len(res.output), tg.OUTPUT_TAIL)

    def test_docker_binary_follows_sampo_docker(self):
        with mock.patch.dict(os.environ, {"SAMPO_DOCKER": self.bins["docker"]}):
            r = tg.runner_for("docker")
        self.assertEqual(r.plan("logs", DOCKER)[0].argv[0], self.bins["docker"])
        self.assertTrue(r.logs(DOCKER, since="5m").ok)
        self.assertEqual(self.argvs(), [("docker", OWNED), ("docker", ["logs", "--tail", "500", "--since", "5m", "app"])])

    def test_a_relative_sampo_docker_path_is_used_as_given(self):
        with mock.patch.dict(os.environ, {"SAMPO_DOCKER": "./fake/docker"}):
            r = tg.runner_for("docker")
        self.assertEqual(r.bins["docker"], os.path.abspath("./fake/docker"))

    def test_a_secret_cut_by_the_output_cap_is_still_masked(self):
        text = "DB_PASSWORD=hunter2" + "a" * (tg.OUTPUT_TAIL - len("SSWORD=hunter2"))
        with mock.patch.dict(os.environ, {"SAMPO_DOCKER": self.bins["docker"]}), \
                mock.patch.object(tg, "_execute", return_value=(0, text)):
            res = tg.run_job({"op": "build", "kind": "docker", "spec": DOCKER})
        self.assertNotIn("hunter2", res["output"])

    # -- validation: nothing runs for a bad spec ----------------------------------------------------

    def test_bad_values_are_refused_before_any_command(self):
        r = self.runner("docker")
        for spec in [dict(DOCKER, name="-rf"), dict(DOCKER, image="app:1.2; rm -rf /"),
                     dict(DOCKER, image="--privileged")]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                r.deploy(spec)
        for spec in [dict(DOCKER, context="srv/app"), dict(DOCKER, context="/srv/app\x00")]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                r.build(spec)
        with self.assertRaises(ValueError):
            r.logs(DOCKER, since="--all")
        with self.assertRaises(ValueError):
            self.runner("systemd").deploy({"unit": "app"})
        self.assertEqual(self.calls(), [])

    def test_unknown_kind_is_refused(self):
        with self.assertRaises(ValueError):
            tg.runner_for("kubernetes", bins=self.bins)
        self.assertEqual(tg.KINDS, ("docker", "compose", "systemd"))

    # -- the agent hook: agent_tick(client, snapshot) ----------------------------------------------

    def tick(self, client):
        with mock.patch.dict(os.environ, {"SAMPO_DOCKER": self.bins["docker"]}):
            return tg.agent_tick(client, {}, journal_path=self.journal)

    def test_tick_runs_a_queued_deploy_and_reports_the_result(self):
        job = {"id": "j1", "op": "deploy", "kind": "docker", "spec": DOCKER}
        client = FakeClient(jobs=[job])
        self.tick(client)
        self.assertEqual(client.pulls, [tg.JOBS_PATH])
        self.assertEqual([c["argv"][0] for c in self.calls()], ["inspect"] * 3 + ["rm", "run", "inspect", "rm", "rename", "rename", "rm"])
        path, body = client.posts[0]
        self.assertEqual(path, "/api/v1/agent/deploy-jobs/j1/result")
        self.assertTrue(body["ok"])
        self.assertEqual(body["code"], 0)

    def test_tick_reports_a_failure_and_still_runs_the_next_job(self):
        client = FakeClient(jobs=[
            {"id": "j1", "op": "deploy", "kind": "docker", "spec": DOCKER},
            {"id": "j2", "op": "build", "kind": "docker", "spec": DOCKER},
        ])
        with mock.patch.dict(os.environ, {"FAKE_FAIL": "run"}):
            self.tick(client)
        self.assertEqual(client.posts[0][1]["ok"], False)
        self.assertEqual(client.posts[1][0], "/api/v1/agent/deploy-jobs/j2/result")
        self.assertEqual(client.posts[1][1]["ok"], True)

    def test_tick_refuses_unknown_ops_and_kinds_without_raising(self):
        client = FakeClient(jobs=[
            {"id": "j1", "op": "format-disk", "kind": "docker", "spec": DOCKER},
            {"id": "j2", "op": "deploy", "kind": "kubernetes", "spec": {}},
        ])
        self.tick(client)
        self.assertEqual([b["ok"] for _, b in client.posts], [False, False])
        self.assertEqual(self.calls(), [])

    def test_tick_skips_a_job_with_an_unsafe_id(self):
        client = FakeClient(jobs=[{"id": "../x", "op": "deploy", "kind": "docker", "spec": DOCKER}])
        self.tick(client)
        self.assertEqual(client.posts, [])
        self.assertEqual(self.calls(), [])

    def test_tick_with_the_hub_down_returns_quietly(self):
        client = FakeClient(pull_error=OSError("hub down"))
        self.assertIsNone(self.tick(client))
        self.assertEqual(client.posts, [])

    def test_a_200_html_result_reply_clears_the_job_and_flushes_the_next_result(self):
        # T-14195: the hub took both results and answered each with a 200 HTML page, not JSON: both are settled
        class HtmlHub(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length") or 0))
                body = b"<html>received</html>"
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), HtmlHub)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        hub = ag.Client(f"http://127.0.0.1:{srv.server_address[1]}")
        with self.assertRaises(ag.HubError) as cm:
            hub.post("/probe", {})
        self.assertEqual(cm.exception.status, 200)
        ok = {"ok": True, "code": 0, "output": ""}
        j = tg._load_journal(self.journal)
        j["jobs"]["j1"] = {"state": "done", "posted": False, "body": ok}
        j["jobs"]["j2"] = {"state": "done", "posted": False, "body": ok}
        self.assertTrue(tg._flush(hub, j, self.journal))
        self.assertTrue(j["jobs"]["j1"]["posted"])
        self.assertTrue(j["jobs"]["j2"]["posted"])

    def test_a_result_the_hub_rejects_for_good_does_not_stop_the_next_pull(self):
        client = FakeClient(jobs=[{"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}],
                            post_error=ag.HubError("/api/v1/agent/deploy-jobs/j1/result: HTTP 400", status=400))
        self.tick(client)
        client.jobs = [{"id": "j2", "op": "build", "kind": "docker", "spec": DOCKER}]
        self.tick(client)
        self.assertEqual(len(self.calls()), 2)   # j2 ran: j1's refused result did not hold the queue

    def test_a_tick_while_another_session_holds_the_journal_skips_and_runs_nothing(self):
        import fcntl
        client = FakeClient(jobs=[{"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}])
        with open(self.journal + ".lock", "a") as held:
            fcntl.flock(held.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.tick(client)
        self.assertEqual(self.calls(), [])
        self.assertEqual(client.pulls, [])
        self.tick(client)   # the lock is free again: the tick runs
        self.assertEqual(len(self.calls()), 1)

    def test_a_journal_entry_that_is_not_an_object_is_logged_and_no_job_runs(self):
        path = os.path.join(self.tmp, "journal.json")
        with open(path, "w") as f:
            f.write('{"jobs": {"j0": 5}, "applied": {}}')
        client = FakeClient(jobs=[{"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}])
        with self.assertLogs("sampo.factory.targets", level="WARNING"):
            tg.agent_tick(client, {}, journal_path=path)
        self.assertEqual(self.calls(), [])

    def test_a_journal_applied_seq_that_is_not_an_int_is_logged_and_no_job_runs(self):
        path = os.path.join(self.tmp, "journal.json")
        with open(path, "w") as f:
            f.write('{"jobs": {}, "applied": {"docker:other": "x"}}')
        client = FakeClient(jobs=[{"id": "j1", "op": "deploy", "kind": "docker", "seq": 3, "spec": DOCKER}])
        with self.assertLogs("sampo.factory.targets", level="WARNING"):
            tg.agent_tick(client, {}, journal_path=path)
        self.assertEqual(self.calls(), [])

    def test_a_corrupt_journal_is_logged_and_no_job_runs(self):
        path = os.path.join(self.tmp, "journal.json")
        with open(path, "w") as f:
            f.write("{not json")
        client = FakeClient(jobs=[{"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}])
        with self.assertLogs("sampo.factory.targets", level="WARNING"):
            tg.agent_tick(client, {}, journal_path=path)
        self.assertEqual(self.calls(), [])

    def test_tick_with_the_hub_refusing_the_pull_returns_quietly(self):
        client = FakeClient(pull_error=ag.HubError("/api/v1/agent/deploy-jobs: HTTP 404", status=404))
        self.assertIsNone(self.tick(client))
        self.assertEqual(client.posts, [])

    def test_the_machine_agent_tick_runs_a_pending_deployment_through_the_runner(self):
        # agent.tick is the machine agent's loop: it reports the snapshot, then calls the deploy hook, which pulls
        # the queued job, runs it on this machine and posts its result. Only the deploy hook is armed here.
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        state_path = os.path.join(d, "factory-agent.json")
        with open(state_path, "w") as f:
            json.dump({"machine_id": "m1", "token": "t"}, f)
        a = ag.Agent("https://hub.example", state_path=state_path, snapshot_fn=lambda: {"machine_id": "m1"})
        client = FakeClient(jobs=[{"id": "j1", "op": "deploy", "kind": "docker", "spec": DOCKER}])
        a.client = client
        with mock.patch.object(ag, "HOOKS", ("deploy",)), \
                mock.patch.object(tg, "default_journal_path", return_value=self.journal), \
                mock.patch.dict(os.environ, {"SAMPO_DOCKER": self.bins["docker"]}):
            self.assertTrue(ag.tick(a))
        self.assertEqual(client.challenges, [("/api/v1/machines/m1/challenge", False, 0, 0)])
        self.assertEqual(client.pulls, [tg.JOBS_PATH])
        self.assertEqual([c["argv"][0] for c in self.calls()], ["inspect"] * 3 + ["rm", "run", "inspect", "rm", "rename", "rename", "rm"])
        self.assertEqual(client.posts[-1][0], "/api/v1/agent/deploy-jobs/j1/result")
        self.assertTrue(client.posts[-1][1]["ok"])

    def test_tick_stops_starting_jobs_when_its_time_budget_is_spent(self):
        client = FakeClient(jobs=[{"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}])
        with mock.patch.object(tg, "TICK_SECONDS", 0):
            self.tick(client)
        self.assertEqual(self.calls(), [])
        self.assertEqual(client.posts, [])  # left for the next tick

    def test_tick_survives_a_failed_report(self):
        client = FakeClient(jobs=[{"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}],
                            post_error=OSError("hub down"))
        self.assertIsNone(self.tick(client))
        self.assertEqual(len(self.calls()), 1)

    # -- exactly once: the journal records each job before it runs and its result before it is posted -----

    def test_a_result_that_fails_to_post_is_not_run_again_when_the_hub_reissues_the_job(self):
        job = {"id": "j1", "op": "deploy", "kind": "docker", "spec": DOCKER}
        client = FakeClient(jobs=[job], post_error=OSError("hub down"))
        self.tick(client)
        self.assertEqual(len(self.calls()), 10)
        client.post_error = None
        self.tick(client)   # the hub reissues j1: the stored result is posted, the job does not run again
        self.assertEqual(len(self.calls()), 10)
        self.assertEqual(client.posts[-1][0], "/api/v1/agent/deploy-jobs/j1/result")
        self.assertTrue(client.posts[-1][1]["ok"])

    def test_a_pending_result_is_posted_on_the_next_tick_even_when_the_hub_does_not_reissue(self):
        job = {"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}
        client = FakeClient(jobs=[job], post_error=OSError("hub down"))
        self.tick(client)
        client.post_error, client.jobs = None, []
        self.tick(client)
        self.assertEqual([p for p, _ in client.posts], ["/api/v1/agent/deploy-jobs/j1/result"])
        self.assertEqual(len(self.calls()), 1)

    def test_a_job_already_run_is_not_run_again_when_the_hub_reissues_it(self):
        job = {"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}
        client = FakeClient(jobs=[job])
        self.tick(client)
        self.tick(client)
        self.assertEqual(len(self.calls()), 1)
        self.assertEqual(len(client.posts), 2)

    def test_a_job_whose_run_was_cut_short_is_reported_failed_and_not_run_again(self):
        job = {"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}
        client = FakeClient(jobs=[job])
        with mock.patch.object(tg, "run_job", side_effect=SystemExit(1)):
            with self.assertRaises(SystemExit):
                self.tick(client)
        self.tick(client)
        self.assertEqual(self.calls(), [])
        self.assertFalse(client.posts[-1][1]["ok"])
        self.assertIn("not run again", client.posts[-1][1]["output"])

    def test_a_result_the_journal_cannot_record_is_still_posted_and_the_job_is_not_run_again(self):
        job = {"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}
        client = FakeClient(jobs=[job])
        real_record, saves = tg._record, []

        def fail_the_result_record(path, j, job_id, entry):
            saves.append(entry["state"])
            if len(saves) == 2:   # the first save is 'started' (before the run); the second is the result
                raise OSError("disk full")
            return real_record(path, j, job_id, entry)

        with mock.patch.object(tg, "_record", side_effect=fail_the_result_record):
            self.tick(client)
        self.assertEqual(len(self.calls()), 1)
        self.assertEqual(client.posts[-1][0], "/api/v1/agent/deploy-jobs/j1/result")
        self.assertTrue(client.posts[-1][1]["ok"])
        client.jobs = []
        self.tick(client)   # the next tick settles the journal: the true result stands, nothing is reported interrupted
        self.assertEqual(len(client.posts), 1)
        self.assertEqual(len(self.calls()), 1)

    def test_a_result_the_journal_cannot_record_and_the_hub_refused_is_posted_on_a_later_tick(self):
        job = {"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}
        client = FakeClient(jobs=[job], post_error=OSError("hub down"))
        real_record, saves = tg._record, []

        def fail_the_result_record(path, j, job_id, entry):
            saves.append(entry["state"])
            if len(saves) == 2:
                raise OSError("disk full")
            return real_record(path, j, job_id, entry)

        with mock.patch.object(tg, "_record", side_effect=fail_the_result_record):
            self.tick(client)
        client.post_error, client.jobs = None, []
        self.tick(client)
        self.assertEqual([p for p, _ in client.posts], ["/api/v1/agent/deploy-jobs/j1/result"])
        self.assertTrue(client.posts[-1][1]["ok"])
        self.assertEqual(len(self.calls()), 1)

    def test_a_job_is_not_run_when_its_journal_cannot_be_written(self):
        job = {"id": "j1", "op": "build", "kind": "docker", "spec": DOCKER}
        client = FakeClient(jobs=[job])
        blocker = os.path.join(self.tmp, "blocker")
        open(blocker, "w").close()
        with mock.patch.dict(os.environ, {"SAMPO_DOCKER": self.bins["docker"]}):
            self.assertIsNone(tg.agent_tick(client, {}, journal_path=os.path.join(blocker, "journal.json")))
        self.assertEqual(self.calls(), [])
        self.assertEqual(client.posts, [])

    def test_a_stale_rollback_is_refused_for_the_same_compose_project_from_another_file(self):
        # docker compose -p finds the containers by project name, whatever file made them
        deploy = {"id": "d1", "op": "deploy", "kind": "compose", "seq": 5,
                  "spec": dict(COMPOSE, file="/srv/app/compose.yaml")}
        stale = {"id": "r1", "op": "rollback", "kind": "compose", "seq": 4,
                 "spec": dict(COMPOSE, file="/srv/other/compose.yaml")}
        client = FakeClient(jobs=[deploy, stale])
        self.tick(client)
        self.assertFalse(client.posts[-1][1]["ok"])
        self.assertIn("refused", client.posts[-1][1]["output"])

    def test_a_stale_rollback_is_refused_after_a_newer_deploy(self):
        deploy = {"id": "d1", "op": "deploy", "kind": "docker", "spec": DOCKER, "seq": 5}
        old = {"id": "r1", "op": "rollback", "kind": "docker", "spec": DOCKER, "seq": 4}
        unsequenced = {"id": "r3", "op": "rollback", "kind": "docker", "spec": DOCKER}
        new = {"id": "r2", "op": "rollback", "kind": "docker", "spec": DOCKER, "seq": 6}
        client = FakeClient(jobs=[deploy])
        self.tick(client)
        ran = len(self.calls())
        client.jobs = [old, unsequenced]
        self.tick(client)
        self.assertEqual(len(self.calls()), ran)
        refused = client.posts[-2:]
        self.assertEqual([p for p, _ in refused], ["/api/v1/agent/deploy-jobs/r1/result",
                                                   "/api/v1/agent/deploy-jobs/r3/result"])
        self.assertFalse(refused[0][1]["ok"])
        self.assertIn("older", refused[0][1]["output"])
        self.assertFalse(refused[1][1]["ok"])
        client.jobs = [new]
        self.tick(client)
        self.assertEqual(len(self.calls()), ran + 10)   # the newer rollback runs its steps
        self.assertTrue(client.posts[-1][1]["ok"])

    def test_a_system_binary_is_looked_up_again_after_a_miss(self):
        name = "zz-tool"
        first, second = tg.SYSTEM_DIRS[0], tg.SYSTEM_DIRS[1]
        with mock.patch.object(tg.os.path, "isfile", return_value=False):
            self.assertEqual(tg.system_bin(name), os.path.join(first, name))
        with mock.patch.object(tg.os.path, "isfile", side_effect=lambda p: p == os.path.join(second, name)), \
                mock.patch.object(tg.os, "access", return_value=True):
            self.assertEqual(tg.system_bin(name), os.path.join(second, name))

    # -- what leaves the machine ------------------------------------------------------------------------

    def test_a_log_line_with_a_password_and_a_token_is_masked_before_the_hub_gets_it(self):
        client = FakeClient(jobs=[{"id": "j1", "op": "logs", "kind": "docker", "spec": DOCKER}])
        line = "app | DB_PASSWORD=hunter2 connecting with ghp_" + "a" * 36 + " ok"
        with mock.patch.dict(os.environ, {"FAKE_OUT": line}):
            self.tick(client)
        out = client.posts[-1][1]["output"]
        self.assertNotIn("hunter2", out)
        self.assertNotIn("ghp_" + "a" * 36, out)
        self.assertIn("connecting", out)

    # -- the children: system binaries by absolute path, no agent secrets in their environment ----------

    def test_the_children_get_no_enrollment_token_no_sampo_or_foreman_or_secret_name_from_the_agent(self):
        client = FakeClient(jobs=[{"id": "j1", "op": "build", "kind": "compose", "spec": COMPOSE}])
        env = {"SAMPO_FACTORY_ENROLLMENT_TOKEN": "enroll-secret", "FOREMAN_LOAD_GATE": "1",
               "MY_API_TOKEN": "api-secret", "PATH": "/home/evil/bin"}
        with mock.patch.dict(os.environ, env):
            self.tick(client)
        (call,) = self.calls()
        self.assertNotIn("SAMPO_FACTORY_ENROLLMENT_TOKEN", call["env"])
        self.assertNotIn("FOREMAN_LOAD_GATE", call["env"])
        self.assertNotIn("MY_API_TOKEN", call["env"])
        self.assertEqual(call["tag"], "1.2")   # the step's own image tag still reaches the compose file
        self.assertNotIn("/home/evil/bin", call["path"])

    def test_systemd_runs_the_system_binaries_by_absolute_path(self):
        sysdir = os.path.join(self.tmp, "sys")
        os.makedirs(sysdir)
        for name in ("systemctl", "journalctl"):
            path = os.path.join(sysdir, name)
            with open(path, "w") as f:
                f.write(FAKE.format(python=sys.executable))
            os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        with mock.patch.object(tg, "SYSTEM_DIRS", (sysdir,)):
            r = tg.runner_for("systemd")
            self.assertEqual(r.plan("deploy", SYSTEMD)[0].argv[0], os.path.join(sysdir, "systemctl"))
            self.assertEqual(r.plan("logs", SYSTEMD, since="1h")[0].argv[0], os.path.join(sysdir, "journalctl"))
            self.assertTrue(r.deploy(SYSTEMD).ok)
        self.assertEqual([c["prog"] for c in self.calls()], ["systemctl", "systemctl"])

    def test_a_system_binary_that_is_not_installed_is_a_failed_result_not_a_crash(self):
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        with mock.patch.object(tg, "SYSTEM_DIRS", (empty,)):
            r = tg.runner_for("systemd")
            self.assertEqual(r.plan("deploy", SYSTEMD)[0].argv[0], os.path.join(empty, "systemctl"))
            res = r.deploy(SYSTEMD)
        self.assertFalse(res.ok)
        self.assertEqual(res.code, 127)
        self.assertIn("not installed", res.output)

    def test_docker_outside_the_system_dirs_is_found_on_the_agents_path(self):
        snap = os.path.join(self.tmp, "snap-bin")
        os.makedirs(snap)
        path = os.path.join(snap, "docker")
        with open(path, "w") as f:
            f.write(FAKE.format(python=sys.executable))
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        with mock.patch.object(tg, "SYSTEM_DIRS", (os.path.join(self.tmp, "none"),)), \
                mock.patch.dict(os.environ, {"PATH": snap, "SAMPO_DOCKER": "docker"}):
            self.assertEqual(tg.runner_for("docker").plan("build", DOCKER)[0].argv[0], path)
            self.assertTrue(tg.runner_for("docker").build(DOCKER).ok)


if __name__ == "__main__":
    unittest.main()
