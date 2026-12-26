"""Sampo Factory container (T-10519): `sampo factory serve` runs the hub on one port with its state under one data
folder, refuses a non-loopback bind the security gate does not pass, exits cleanly on SIGTERM and keeps its data across
a restart. The Dockerfile exposes one port and one volume, runs the entrypoint and checks health.

Every server test runs `plugin/bin/sampo factory serve` as a subprocess on port 0 with a temporary data folder."""
import http.client
import json
import os
import re
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)
from sampo.factory import api
from sampo.factory import orgs
from sampo.factory import store as st

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SAMPO = os.path.join(REPO, "plugin", "bin", "sampo")
DOCKER_DIR = os.path.join(REPO, "docker", "factory")
DOCKERFILE = os.path.join(DOCKER_DIR, "Dockerfile")
ENTRYPOINT = os.path.join(DOCKER_DIR, "entrypoint.sh")
LISTENING = re.compile(r"listening on http://127\.0\.0\.1:(\d+)")
WAIT = 30


def _env(home):
    env = dict(os.environ, FOREMAN_HOME=os.path.join(home, "home"), FOREMAN_NO_LOCAL_MODELS="1",
               TMPDIR=home, XDG_CACHE_HOME=os.path.join(home, "cache"), PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONPYCACHEPREFIX", None)  # as a hub starts outside the test run
    return env


def _serve(home, data, *extra):
    cmd = [sys.executable, SAMPO, "factory", "serve", "--port", "0", "--data", data, *extra]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=_env(home))


def _port_of(proc):
    """The port the server printed once it listened; fails the test if the process exits or stays silent."""
    deadline = time.monotonic() + WAIT
    seen = ""
    while time.monotonic() < deadline:
        ready, _, _ = select.select([proc.stdout], [], [], 0.2)
        if ready:
            line = proc.stdout.readline()
            if not line:
                break
            seen += line
            m = LISTENING.search(line)
            if m:
                return int(m.group(1))
        elif proc.poll() is not None:
            break
    err = proc.stderr.read() if proc.poll() is not None else ""
    raise AssertionError("serve did not listen (exit %s): stdout %r stderr %r" % (proc.poll(), seen, err))


def _stop(proc):
    """SIGTERM, then the exit code: a clean stop exits 0 within the wait."""
    proc.send_signal(signal.SIGTERM)
    return _wait_for_exit(proc)[0]


def _wait_for_exit(proc):
    """Drain both pipes and reap a child that did not exit before the deadline."""
    with proc:
        try:
            _, err = proc.communicate(timeout=WAIT)
        except BaseException:
            if proc.poll() is None:
                proc.kill()
            raise
    return proc.returncode, err


def _get(port, path):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=WAIT)
    try:
        conn.request("GET", path)
        resp = conn.getresponse()
        return resp.status, resp.read()
    finally:
        conn.close()


def _post(port, path, body):
    """A hub request that writes: the org below is created by the server, not seeded into the database."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=WAIT)
    try:
        conn.request("POST", path, body=json.dumps(body), headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        return resp.status, resp.read()
    finally:
        conn.close()


class FactoryServe(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="factory-container-")
        self.data = os.path.join(self.home, "data")
        os.makedirs(self.data)

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def test_serve_listens_on_one_port_and_exits_cleanly_on_sigterm(self):
        proc = _serve(self.home, self.data)
        try:
            port = _port_of(proc)
            status, body = _get(port, "/api/v1/health")
            self.assertEqual(status, 200)
            self.assertTrue(json.loads(body)["ok"])
            self.assertTrue(os.path.isfile(os.path.join(self.data, "factory.db")), os.listdir(self.data))
        finally:
            code = _stop(proc)
        self.assertEqual(code, 0)
        self.assertTrue(proc.stdout.closed and proc.stderr.closed)

    def test_restart_keeps_the_org(self):
        proc = _serve(self.home, self.data)
        try:
            _port_of(proc)  # the schema exists once the server listens
        finally:
            self.assertEqual(_stop(proc), 0)
        store = st.Store(os.path.join(self.data, "factory.db"))
        try:
            token = orgs.new_bootstrap_token(store)  # arms the first-owner token, as the operator surface does
        finally:
            store.close()
        proc = _serve(self.home, self.data)
        try:
            port = _port_of(proc)
            status, body = _post(port, "/api/v1/bootstrap", {"org_name": "Acme", "owner_name": "Ada", "token": token})
            self.assertEqual(status, 201, body)  # the hub wrote the org
        finally:
            self.assertEqual(_stop(proc), 0)
        proc = _serve(self.home, self.data)
        try:
            port = _port_of(proc)
            self.assertEqual(_get(port, "/api/v1/health")[0], 200)
        finally:
            self.assertEqual(_stop(proc), 0)
        listed = subprocess.run([sys.executable, SAMPO, "factory", "org", "list", "--data", self.data, "--json"],
                                capture_output=True, text=True, env=_env(self.home), timeout=WAIT)
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertIn("Acme", [o["name"] for o in json.loads(listed.stdout)["orgs"]])

    def test_refuses_a_non_loopback_bind_without_a_proxy(self):
        proc = _serve(self.home, self.data, "--host", "0.0.0.0")
        code, err = _wait_for_exit(proc)
        self.assertTrue(proc.stdout.closed and proc.stderr.closed)
        self.assertEqual(code, 2, err)
        self.assertIn("trusted_proxy", err)


class FactoryServeRefusals(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="factory-refuse-")
        self.data = os.path.join(self.home, "data")
        os.makedirs(self.data)

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def _refused(self, *extra):
        proc = _serve(self.home, self.data, *extra)
        code, err = _wait_for_exit(proc)
        self.assertTrue(proc.stdout.closed and proc.stderr.closed)
        self.assertEqual(code, 2, err)
        return err

    def test_tls_on_a_plain_http_listener_is_refused(self):
        with open(os.path.join(self.data, "config.json"), "w", encoding="utf-8") as f:
            json.dump({"tls": True}, f)
        self.assertIn("trusted_proxy", self._refused("--host", "0.0.0.0"))

    def test_a_match_all_trusted_proxy_does_not_open_a_non_loopback_bind(self):
        with open(os.path.join(self.data, "config.json"), "w", encoding="utf-8") as f:
            json.dump({"trusted_proxy": ["0.0.0.0/0"], "tls": True}, f)
        self.assertIn("trusted_proxy", self._refused("--host", "0.0.0.0"))

    def test_a_non_loopback_host_name_is_refused(self):
        self.assertIn("trusted_proxy", self._refused("--host", "example.invalid"))

    def test_a_port_outside_the_range_is_refused(self):
        self.assertIn("outside 0-65535", self._refused("--port", "70000"))

    def test_a_config_that_is_not_an_object_is_refused(self):
        with open(os.path.join(self.data, "config.json"), "w", encoding="utf-8") as f:
            json.dump(["tls"], f)
        self.assertIn("must be a JSON object", self._refused())

    def test_json_before_the_subcommand_reaches_org_list(self):
        listed = subprocess.run([sys.executable, SAMPO, "factory", "--json", "org", "list", "--data", self.data],
                                capture_output=True, text=True, env=_env(self.home), timeout=WAIT)
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertEqual(json.loads(listed.stdout), {"orgs": []})


class PeerCheck(unittest.TestCase):
    """The listener refuses a client whose address is neither loopback nor inside the configured trusted_proxy, so the
    setting means what the Dockerfile says (T-10519 review, LOW). Server.verify_request is the socketserver hook that
    closes a refused connection before any request is read."""

    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="factory-peer-")
        self.store = st.Store(os.path.join(self.home, "factory.db"))

    def tearDown(self):
        self.store.close()
        shutil.rmtree(self.home, ignore_errors=True)

    def _server(self, trusted_proxy=None):
        server = api.make_server(self.store, lambda store, header: None, port=0, trusted_proxy=trusted_proxy)
        self.addCleanup(server.server_close)
        return server

    def test_loopback_clients_are_served(self):
        server = self._server()
        self.assertTrue(server.verify_request(None, ("127.0.0.1", 40000)))
        self.assertTrue(server.verify_request(None, ("::1", 40000, 0, 0)))

    def test_a_foreign_client_is_refused_without_a_proxy(self):
        server = self._server()
        self.assertFalse(server.verify_request(None, ("192.0.2.7", 40000)))
        self.assertFalse(server.verify_request(None, ("2001:db8::7", 40000, 0, 0)))

    def test_the_configured_proxy_address_is_served(self):
        server = self._server(["10.0.0.1"])
        self.assertTrue(server.verify_request(None, ("10.0.0.1", 40000)))
        self.assertTrue(server.verify_request(None, ("::ffff:10.0.0.1", 40000, 0, 0)))
        self.assertFalse(server.verify_request(None, ("10.0.0.2", 40000)))

    def test_a_configured_proxy_network_serves_its_members_only(self):
        server = self._server("10.0.0.0/8")
        self.assertTrue(server.verify_request(None, ("10.200.1.9", 40000)))
        self.assertFalse(server.verify_request(None, ("11.0.0.1", 40000)))

    def test_a_match_all_proxy_admits_no_foreign_client(self):
        server = self._server(["0.0.0.0/0", "::/0"])
        self.assertFalse(server.verify_request(None, ("192.0.2.7", 40000)))
        self.assertTrue(server.verify_request(None, ("127.0.0.1", 40000)))


class DockerImage(unittest.TestCase):
    def _lines(self):
        with open(DOCKERFILE, encoding="utf-8") as f:
            return [ln.strip() for ln in f if ln.strip() and not ln.lstrip().startswith("#")]

    def _copied(self):
        """{repo path: path in the image} of each COPY line, one source each."""
        rows = [ln.split()[1:] for ln in self._lines() if ln.upper().startswith("COPY ")]
        self.assertTrue(rows and all(len(row) == 2 for row in rows), rows)
        return {src: dest for src, dest in rows}

    def test_every_file_the_review_record_covers_is_in_the_image(self):  # T-11325 review
        from sampo.factory import security
        copied = self._copied()
        beside = [os.path.dirname(security.SERVE_LIB) + "/" + n for n in os.listdir(os.path.join(REPO, os.path.dirname(security.SERVE_LIB)))]
        covered = [*security.SERVE_DIRS, *security.SERVE_FILES, security.RECORD, *(rel for rel in beside if security.covered_path(rel))]
        self.assertIn("plugin/cards/_lib/panelkit.py", covered)
        missing = [rel for rel in covered
                   if not any((rel == src or rel.startswith(src + "/")) and dest == "/opt/sampo/" + src for src, dest in copied.items())]
        self.assertEqual(missing, [], "docker/factory/Dockerfile copies none of these, or to another place: the image's hub needs them")

    def test_a_hub_starts_from_the_files_the_image_copies(self):  # T-11325 review: it stopped at the live map's kit
        home = tempfile.mkdtemp(prefix="factory-image-")
        self.addCleanup(shutil.rmtree, home, True)
        for src, dest in self._copied().items():
            out = os.path.join(home, os.path.relpath(dest, "/opt/sampo"))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            if os.path.isdir(os.path.join(REPO, src)):
                shutil.copytree(os.path.join(REPO, src), out, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copy2(os.path.join(REPO, src), out)
        data = os.path.join(home, "data")
        os.makedirs(data)
        proc = subprocess.Popen([sys.executable, os.path.join(home, "plugin", "bin", "sampo"), "factory", "serve", "--host", "127.0.0.1",
                                 "--port", "0", "--data", data], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=_env(home))
        try:
            self.assertEqual(_get(_port_of(proc), "/api/v1/health")[0], 200)
        finally:
            code = _stop(proc)
        self.assertEqual(code, 0)

    def test_one_port_and_one_volume(self):
        lines = self._lines()
        expose = [ln for ln in lines if ln.upper().startswith("EXPOSE ")]
        volume = [ln for ln in lines if ln.upper().startswith("VOLUME ")]
        self.assertEqual(len(expose), 1, expose)
        self.assertEqual(len(volume), 1, volume)
        self.assertEqual(expose[0].split()[1:], ["8080"])
        self.assertIn("/data", volume[0])

    def test_the_dockerfile_says_what_reaches_the_hub(self):
        with open(DOCKERFILE, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("entrypoint.sh pins it", text)
        self.assertNotIn("Until T-12196", text)

    def test_entrypoint_listens_on_loopback_only(self):
        with open(ENTRYPOINT, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("0.0.0.0", text)
        self.assertIn("127.0.0.1", text)

    def test_runs_the_entrypoint_and_checks_health(self):
        lines = self._lines()
        entry = [ln for ln in lines if ln.upper().startswith("ENTRYPOINT ")]
        self.assertEqual(len(entry), 1, entry)
        self.assertIn("entrypoint.sh", entry[0])
        health = [ln for ln in lines if ln.upper().startswith("HEALTHCHECK ")]
        self.assertEqual(len(health), 1, health)
        with open(DOCKERFILE, encoding="utf-8") as f:  # the check's command continues on the next line
            self.assertIn("/api/v1/health", f.read())

    def test_entrypoint_pins_host_port_and_data_after_the_container_arguments(self):
        # argparse keeps the last value: the pinned flags must come after "$@" so a `--port 9000` argument cannot move the
        # listener away from the port HEALTHCHECK probes
        with open(ENTRYPOINT, encoding="utf-8") as f:
            text = f.read()
        args = text.index('"$@"')
        self.assertLess(args, text.index("--host 127.0.0.1"))
        self.assertLess(args, text.index("--port 8080"))
        self.assertLess(args, text.index('--data "$SAMPO_FACTORY_DATA"'))

    def test_entrypoint_says_the_published_port_reaches_nothing(self):  # T-12196 is in, and the entrypoint still pins loopback
        with open(ENTRYPOINT, encoding="utf-8") as f:
            text = f.read()
        self.assertRegex(text, r'echo ".*a published port does not reach the hub" >&2')  # to the container log: `docker logs`

    def test_the_data_folder_is_the_hubs_alone(self):
        self.assertTrue(any("chmod 700 /data" in ln for ln in self._lines()), "a new volume takes the image folder's mode")

    def test_entrypoint_starts_the_serve_verb_on_the_data_volume(self):
        with open(ENTRYPOINT, encoding="utf-8") as f:
            text = f.read()
        self.assertTrue(text.startswith("#!/bin/sh"))
        self.assertIn("factory serve", text)
        self.assertIn("/data", text)


if __name__ == "__main__":
    unittest.main()
