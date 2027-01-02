"""T-3222: sampo sandbox, the container tier. A job runs in its own user, mount, pid, ipc and uts namespaces through
bwrap: the system read-only, only its project and the folders it names writable, credential folders empty, secrets
gone from its environment, the network off unless asked. Each escape below must fail; ordinary work must not."""
import errno
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import sandbox as sb

OK, WHY = sb.available()


def server():
    """A TCP listener on this machine's loopback that answers 'hi' once per connection; (port, close)."""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(4)

    def serve():
        while True:
            try:
                c, _ = s.accept()
            except OSError:
                return
            c.sendall(b"hi")
            c.close()
    threading.Thread(target=serve, daemon=True).start()
    return s.getsockname()[1], s.close


@unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
class JobTier(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.root = os.path.join(self.tmp, "proj")
        self.out = os.path.join(self.tmp, "outside")
        self.fake = os.path.join(self.tmp, "home")
        for d in (self.root, self.out, os.path.join(self.fake, ".ssh"), os.path.join(self.fake, ".config", "sampo")):
            os.makedirs(d)
        for rel, text in ((".ssh/id_rsa", "SECRET-KEY"), (".config/sampo/secrets.env", "LLM_API_KEY=sk-SECRET"),
                          (".git-credentials", "https://u:SECRET-TOKEN@github.com"),  # pragma: allowlist secret
                          ("notes.txt", "plain notes")):
            with open(os.path.join(self.fake, rel), "w") as f:
                f.write(text)

    def sh(self, script, **kw):
        kw.setdefault("home", self.fake)
        return sb.run(["sh", "-c", script], root=self.root, capture_output=True, text=True, timeout=60, **kw)

    def test_writes_land_only_in_the_project_and_named_folders(self):
        extra = os.path.join(self.tmp, "cache")
        os.makedirs(extra)
        r = self.sh(f"echo a > {self.root}/in.txt; echo b > {extra}/c.txt; echo c > {self.out}/out.txt; "
                    f"echo d > {self.fake}/notes.txt", writes=[extra])
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue(os.path.exists(os.path.join(self.root, "in.txt")))
        self.assertTrue(os.path.exists(os.path.join(extra, "c.txt")))
        self.assertFalse(os.path.exists(os.path.join(self.out, "out.txt")))
        with open(os.path.join(self.fake, "notes.txt")) as f:
            self.assertEqual(f.read(), "plain notes")

    def test_credential_folders_and_files_read_empty_while_the_rest_of_home_reads(self):
        r = self.sh(f"cat {self.fake}/.ssh/id_rsa {self.fake}/.config/sampo/secrets.env {self.fake}/.git-credentials; "
                    f"cat {self.fake}/notes.txt")
        self.assertNotIn("SECRET", r.stdout + r.stderr)
        self.assertIn("plain notes", r.stdout)

    def test_the_network_is_off_unless_asked(self):
        port, close = server()
        self.addCleanup(close)
        probe = f"{sys.executable} -c \"import socket; print(socket.create_connection(('127.0.0.1', {port}), 3).recv(2))\""
        self.assertNotIn("hi", self.sh(probe).stdout)
        self.assertIn("hi", self.sh(probe, net="on").stdout, "the probe itself works")

    def test_processes_and_signals_stay_inside(self):
        outside = subprocess.Popen(["sleep", "60"])
        self.addCleanup(outside.wait)
        self.addCleanup(outside.kill)
        r = self.sh(f"kill -0 {outside.pid} && echo reached; cat /proc/1/comm")
        self.assertNotIn("reached", r.stdout)
        self.assertNotIn("systemd", r.stdout)
        self.assertIsNone(outside.poll())

    def test_secrets_leave_the_environment_and_sockets_to_the_host_are_gone(self):
        env = dict(os.environ, LLM_API_KEY="sk-SECRET", GITHUB_TOKEN="SECRET", MY_PASSWORD="SECRET",  # pragma: allowlist secret
                   KEEP_ME="yes")
        r = self.sh("env; ls /run/docker.sock /var/run/docker.sock /run/user 2>/dev/null | head -3", env=env)
        self.assertNotIn("SECRET", r.stdout)
        self.assertIn("KEEP_ME=yes", r.stdout)
        self.assertNotIn("docker.sock", r.stdout)

    def test_the_runtime_dir_exists_empty_and_private(self):
        r = self.sh('mkdir "$XDG_RUNTIME_DIR/fm-x" && ls -A "$XDG_RUNTIME_DIR" && stat -c %a "$XDG_RUNTIME_DIR"',
                    env=dict(os.environ, XDG_RUNTIME_DIR=f"/run/user/{os.getuid()}"))
        self.assertEqual(r.stdout.split(), ["fm-x", "700"], r.stderr)

    def test_ordinary_work_runs_unchanged(self):
        r = self.sh("git init -q . && git -c user.email=a@b -c user.name=a commit -q --allow-empty -m x && "
                    f"git log --oneline | wc -l && {sys.executable} -c 'print(6 * 7)' && echo tmp > $TMPDIR/t && cat $TMPDIR/t")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.split(), ["1", "42", "tmp"])

    def test_the_cli_runs_a_job_and_names_each_layer(self):
        p = self.fm("sandbox", "run", "--", "sh", "-c", f"echo x > {self.out}/cli.txt; echo ran", check=False)
        self.assertIn("ran", p.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.out, "cli.txt")))
        status = self.fm("sandbox", "status").stdout
        for layer in ("job", "session", "landlock"):
            self.assertIn(layer, status.lower())

    def test_the_cli_reads_options_typed_after_run(self):
        port, close = server()
        self.addCleanup(close)
        here = f"127.0.0.1:{port}"
        with open(os.path.join(self.root, "c.py"), "w") as f:
            f.write(CONNECT)
        ok = self.fm("sandbox", "run", "--net", "allow", "--allow", here, "--root", self.root, "--", sys.executable,
                     "c.py", here, cwd=self.root, check=False)
        self.assertIn("hi", ok.stdout)
        no = self.fm("sandbox", "run", "--net", "allow", "--root", self.root, "--", sys.executable, "c.py", here,
                     cwd=self.root, check=False)
        self.assertIn("403", no.stdout)
        self.assertIn(f"refused {here}", no.stderr)
        bad = self.fm("sandbox", "run", "--bogus", "--", "true", check=False)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("--bogus", bad.stderr)


CONNECT = """import os, socket, sys
from urllib.parse import urlsplit
u = urlsplit(os.environ["HTTPS_PROXY"])
s = socket.create_connection((u.hostname, u.port), 10)
s.sendall(f"CONNECT {sys.argv[1]} HTTP/1.1\\r\\nHost: {sys.argv[1]}\\r\\n\\r\\n".encode())
data = b""
while d := s.recv(4096):
    data += d
head, _, body = data.partition(b"\\r\\n\\r\\n")
print(head.decode(errors="replace").split("\\r\\n")[0], body.decode(errors="replace") or "-")
"""


@unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
class AllowTier(ForemanTestCase):
    """Step 3: --net allow reaches only the allowlist, through a filtering proxy outside; link-local (cloud metadata)
    is refused even when listed, and a loopback or private address only when an entry names it with its port."""

    def setUp(self):
        super().setUp()
        self.root = os.path.join(self.tmp, "proj")
        os.makedirs(self.root)
        with open(os.path.join(self.root, "c.py"), "w") as f:
            f.write(CONNECT)
        self.port, close = server()
        self.addCleanup(close)

    def via(self, target, allow):
        return sb.run([sys.executable, "c.py", target], root=self.root, net="allow", allow=allow, capture_output=True,
                      text=True, timeout=60)

    def test_only_listed_hosts_get_through(self):
        here = f"127.0.0.1:{self.port}"
        self.assertEqual(self.via(here, [here]).stdout.split()[-1], "hi")
        self.assertEqual(self.via(f"localhost:{self.port}", [f"localhost:{self.port}"]).stdout.split()[-1], "hi")
        refused = self.via(here, ["example.com"])
        self.assertIn("403", refused.stdout)
        self.assertNotIn("hi", refused.stdout)
        self.assertIn(here, refused.stderr, "the denial is named")

    def test_loopback_needs_its_port_named_and_metadata_never_passes(self):
        self.assertIn("403", self.via(f"127.0.0.1:{self.port}", ["127.0.0.1"]).stdout)
        self.assertIn("403", self.via("169.254.169.254:80", ["169.254.169.254:80", "169.254.169.254"]).stdout)

    def test_a_direct_connection_around_the_proxy_fails(self):
        probe = (f"import socket\ntry:\n    socket.create_connection(('127.0.0.1', {self.port}), 3)\n    print('direct')\n"
                 "except OSError:\n    print('blocked')\n")
        r = sb.run([sys.executable, "-c", probe], root=self.root, net="allow", allow=[f"127.0.0.1:{self.port}"],
                   capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout.strip(), "blocked")

    def test_non_global_addresses_need_their_port_named(self):
        cgnat = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("100.100.100.200", 443))]
        with mock.patch.object(sb.socket, "getaddrinfo", return_value=cgnat):
            self.assertFalse(sb.vet("meta.example", 443, ["*.example"])[0])
            self.assertTrue(sb.vet("meta.example", 443, ["meta.example:443"])[0])
        both = [(socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("::1", 80, 0, 0)),
                (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 80))]
        with mock.patch.object(sb.socket, "getaddrinfo", return_value=both):  # ::1 sits in ::/8, Python's "reserved"
            self.assertEqual(sb.vet("localhost", 80, ["localhost:80"]), (True, "", ["::1", "127.0.0.1"]))
            self.assertFalse(sb.vet("localhost", 80, ["localhost"])[0], "loopback still needs its port named")

    def test_a_malformed_request_gets_400_not_a_crash(self):
        bad = ("import os, socket\nfrom urllib.parse import urlsplit\nu = urlsplit(os.environ['HTTP_PROXY'])\n"
               "s = socket.create_connection((u.hostname, u.port), 10)\n"
               "s.sendall(b'GET http://github.com:99999/ HTTP/1.1\\r\\n\\r\\n')\nprint(s.recv(64).split(b'\\r\\n')[0].decode())\n")
        r = sb.run([sys.executable, "-c", bad], root=self.root, net="allow", allow=["github.com"],
                   capture_output=True, text=True, timeout=60)
        self.assertIn("400", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_matching_rules(self):
        self.assertTrue(sb.allowed("pypi.org", 443, ["pypi.org"]))
        self.assertTrue(sb.allowed("files.pythonhosted.org", 443, ["*.pythonhosted.org"]))
        self.assertFalse(sb.allowed("evilpypi.org", 443, ["pypi.org"]))
        self.assertFalse(sb.allowed("pypi.org", 22, ["pypi.org:443"]))
        self.assertTrue(sb.allowed("github.com", 22, ["github.com"]), "a host with no port: any port")


class SessionTier(ForemanTestCase):
    """Step 4: sampo sandbox on --session turns on Claude Code's own sandbox for the user's sessions, and off puts the
    settings back as they were."""

    def setUp(self):
        super().setUp()
        self.cfg = os.path.join(self.tmp, "cc")
        os.makedirs(self.cfg)
        self.settings = os.path.join(self.cfg, "settings.json")
        self.before = '{\n  "theme": "dark",\n  "permissions": {"allow": ["Bash(ls)"]}\n}\n'
        with open(self.settings, "w") as f:
            f.write(self.before)
        self.env = {"CLAUDE_CONFIG_DIR": self.cfg}

    def read(self):
        with open(self.settings) as f:
            return f.read()

    def test_on_writes_claude_codes_sandbox_and_keeps_the_rest(self):
        self.fm("sandbox", "on", "--session", env=self.env)
        s = json.loads(self.read())
        self.assertEqual((s["theme"], s["permissions"]), ("dark", {"allow": ["Bash(ls)"]}))
        box = s["sandbox"]
        self.assertTrue(box["enabled"])
        self.assertIn("~/.ssh", box["filesystem"]["denyRead"])
        self.assertIn("~/.config/sampo", box["filesystem"]["denyRead"])
        self.assertIn("git push *", box["excludedCommands"])
        self.assertIn("sampo ship *", box["excludedCommands"])
        self.assertIn("github.com", box["network"]["allowedDomains"])
        self.assertIn("✓ session", self.fm("sandbox", "status", env=self.env).stdout)

    def test_off_puts_the_file_back_byte_for_byte(self):
        self.fm("sandbox", "on", "--session", env=self.env)
        self.fm("sandbox", "on", "--session", env=self.env)  # twice: the backup is still the first one
        self.fm("sandbox", "off", "--session", env=self.env)
        self.assertEqual(self.read(), self.before)
        self.assertIn("· session", self.fm("sandbox", "status", env=self.env).stdout)

    def test_off_keeps_what_the_user_changed_since(self):
        self.fm("sandbox", "on", "--session", env=self.env)
        s = json.loads(self.read())
        s["model"] = "opus"
        with open(self.settings, "w") as f:
            json.dump(s, f)
        self.fm("sandbox", "off", "--session", env=self.env)
        s = json.loads(self.read())
        self.assertEqual((s.get("model"), "sandbox" in s), ("opus", False))

    def test_an_edit_between_two_ons_survives_off(self):
        self.fm("sandbox", "on", "--session", env=self.env)
        s = json.loads(self.read())
        s["model"] = "opus"
        with open(self.settings, "w") as f:
            json.dump(s, f)
        self.fm("sandbox", "on", "--session", env=self.env)
        self.fm("sandbox", "off", "--session", env=self.env)
        s = json.loads(self.read())
        self.assertEqual((s.get("model"), s.get("theme"), "sandbox" in s), ("opus", "dark", False))

    def test_on_merges_into_the_users_own_sandbox_keys_and_off_restores_them(self):
        before = json.dumps({"theme": "dark", "sandbox": {"excludedCommands": ["docker *"],
                                                           "filesystem": {"allowWrite": ["~/.kube"]}}}, indent=2) + "\n"
        with open(self.settings, "w") as f:
            f.write(before)
        self.fm("sandbox", "on", "--session", env=self.env)
        box = json.loads(self.read())["sandbox"]
        self.assertIn("docker *", box["excludedCommands"])
        self.assertIn("git push *", box["excludedCommands"])
        self.assertEqual(box["filesystem"]["allowWrite"], ["~/.kube"])
        self.assertIn("~/.ssh", box["filesystem"]["denyRead"])
        self.fm("sandbox", "off", "--session", env=self.env)
        self.assertEqual(self.read(), before)

    def test_a_linked_settings_file_stays_a_link(self):
        real = os.path.join(self.tmp, "dotfiles", "settings.json")
        os.makedirs(os.path.dirname(real))
        os.replace(self.settings, real)
        os.symlink(real, self.settings)
        self.fm("sandbox", "on", "--session", env=self.env)
        self.assertTrue(os.path.islink(self.settings))
        self.assertIn('"sandbox"', self.read())
        self.fm("sandbox", "off", "--session", env=self.env)
        self.assertTrue(os.path.islink(self.settings))
        self.assertEqual(self.read(), self.before)

    def test_off_refuses_a_backup_that_names_another_file_or_a_non_settings_text(self):
        # T-12934 review: the backup is data a worker might have planted: it never makes off write another path
        from sampo import core as c
        victim = os.path.join(self.tmp, "victim.txt")
        with open(victim, "w") as f:
            f.write("mine")
        bak = os.path.join(self.tmp, "state-bak.json")
        for rec in ({"path": victim, "before": None, "wrote": "x"},
                    {"path": self.settings, "before": "[1]", "wrote": self.before},
                    {"path": self.settings, "before": '{"hooks": {}}', "wrote": 7}):
            with open(bak, "w") as f:
                json.dump(rec, f)
            with mock.patch.object(sb, "_backup_path", lambda: bak), self.subTest(rec=rec), \
                    mock.patch.dict(os.environ, self.env), self.assertRaises(c.PolicyError):
                sb.session_off()
            self.assertTrue(os.path.exists(bak), "a refused backup is kept, not consumed")
        with open(victim) as f:
            self.assertEqual(f.read(), "mine")
        self.assertEqual(self.read(), self.before)

    def test_off_refuses_a_prior_or_text_that_is_not_a_settings_object_with_a_policy_error(self):
        # T-12934 review (adversary, edge, maintainer): the prior sandbox value is data too; non-JSON text is a refusal
        from sampo import core as c
        bak = os.path.join(self.tmp, "state-bak.json")
        with open(self.settings, "w") as f:  # edited since `on`, so the prior value is the one written back
            f.write('{"theme": "light"}\n')
        for rec in ({"path": self.settings, "before": self.before, "wrote": self.before, "had": True,
                     "prior": [1]},
                    {"path": self.settings, "before": "{oops", "wrote": self.before},
                    {"path": self.settings, "before": self.before, "wrote": "{oops"}):
            with open(bak, "w") as f:
                json.dump(rec, f)
            with mock.patch.object(sb, "_backup_path", lambda: bak), self.subTest(rec=rec), \
                    mock.patch.dict(os.environ, self.env), self.assertRaises(c.PolicyError):
                sb.session_off()
            self.assertTrue(os.path.exists(bak))
        with open(self.settings) as f:
            self.assertEqual(f.read(), '{"theme": "light"}\n')

    def test_off_with_no_record_of_a_write_removes_only_its_backup(self):
        # T-12934 review (edge): a backup with a path and no `wrote`, and no settings file: nothing to restore
        bak = os.path.join(self.tmp, "state-bak.json")
        os.remove(self.settings)
        with open(bak, "w") as f:
            json.dump({"path": self.settings, "before": None, "had": False}, f)
        with mock.patch.object(sb, "_backup_path", lambda: bak), mock.patch.dict(os.environ, self.env):
            self.assertEqual(sb.session_off(), self.settings)
        self.assertFalse(os.path.exists(bak))
        self.assertFalse(os.path.exists(self.settings))

    def test_off_cannot_strip_existing_settings_with_no_record_of_a_write(self):
        # T-13679. Unlike no file on either side, this could discard a user's own sandbox.
        with open(self.settings, "w") as f:
            json.dump({"theme": "local", "sandbox": {"enabled": True}}, f)
        for fields in ({}, {"wrote": None}, {"wrote": "  "}):
            with self.subTest(fields=fields):
                rec = {"path": self.settings, "before": None, "had": False, "prior": None, **fields}
                exc = self._refused_backup(json.dumps(rec).encode())
                self.assertNotIn("local", str(exc))
                self.assertIsNone(exc.__context__)

    def test_off_from_another_config_dir_names_the_config_dir_not_a_wrong_account(self):
        # T-12934 review (edge): a backup recorded under another CLAUDE_CONFIG_DIR says so
        from sampo import core as c
        other = os.path.join(self.tmp, "other-cc", "settings.json")
        os.makedirs(os.path.dirname(other))
        bak = os.path.join(self.tmp, "state-bak.json")
        with open(bak, "w") as f:
            json.dump({"path": other, "before": None, "wrote": "{}\n"}, f)
        with mock.patch.object(sb, "_backup_path", lambda: bak), mock.patch.dict(os.environ, self.env), \
                self.assertRaises(c.PolicyError) as cm:
            sb.session_off()
        self.assertIn("CLAUDE_CONFIG_DIR", str(cm.exception))
        self.assertNotIn(other, str(cm.exception))

    def test_off_refuses_a_settings_file_that_is_no_longer_a_json_object(self):
        # T-12934 review (edge, adversary): a settings file edited after `on` to text that is not a JSON object is refused
        # with the reason (a PolicyError), not a raw decode error or a recursion crash; the backup stays for the next try
        from sampo import core as c
        bak = os.path.join(self.tmp, "state-bak.json")
        with open(bak, "w") as f:
            json.dump({"path": self.settings, "before": self.before, "wrote": '{"sandbox": {}}\n', "prior": None,
                       "had": False}, f)
        for now in ("not json {", "[1, 2]", "[" * 100000 + "]" * 100000):
            with open(self.settings, "w") as f:
                f.write(now)
            with self.subTest(now=now[:12]), mock.patch.object(sb, "_backup_path", lambda: bak), \
                    mock.patch.dict(os.environ, self.env), self.assertRaises(c.PolicyError):
                sb.session_off()
            self.assertTrue(os.path.exists(bak))

    def _refused_backup(self, raw, operation=sb.session_off):
        # T-13679: a backup that is corrupt, mis-encoded or not an object makes off a PolicyError; the settings file and
        # the backup stay byte-identical, and the error names no backup bytes
        from sampo import core as c
        bak = os.path.join(self.tmp, "state-bak.json")
        with open(bak, "wb") as f:
            f.write(raw)
        settings_before = self._settings_bytes()
        with mock.patch.object(sb, "_backup_path", lambda: bak), mock.patch.dict(os.environ, self.env), \
                self.assertRaises(c.PolicyError) as cm:
            operation()
        self.assertEqual(self._settings_bytes(), settings_before)
        with open(bak, "rb") as f:
            self.assertEqual(f.read(), raw)
        return cm.exception

    def _settings_bytes(self):
        with open(self.settings, "rb") as f:
            return f.read()

    def test_off_refuses_a_corrupt_backup_json_with_a_policy_error_and_no_backup_bytes(self):
        # T-13679: corrupt JSON used to escape as a raw JSONDecodeError and abort the restore mid-way
        secret = "SECRET-T13679-VALUE"
        exc = self._refused_backup(('{"path": "' + secret + '", "before": ').encode())
        self.assertNotIn(secret, str(exc))
        self.assertIn("JSONDecodeError", str(exc))
        self.assertIsNone(exc.__context__)  # the decoder error holds the backup text in .doc: it must not ride along
        self.assertIsNone(exc.__cause__)

    def test_off_refuses_a_backup_that_is_not_utf8_with_a_policy_error_and_no_bytes(self):
        # T-13679: invalid UTF-8 used to escape as a raw UnicodeDecodeError, which names the offending byte
        exc = self._refused_backup(b'{"path": "\xff\xfe-SECRET-T13679"}')
        self.assertNotIn("SECRET", str(exc))
        self.assertNotIn("0xff", str(exc))
        self.assertIn("UnicodeDecodeError", str(exc))
        self.assertIsNone(exc.__context__)  # the decoder error holds the backup bytes in .object
        self.assertIsNone(exc.__cause__)

    def test_off_refuses_a_backup_that_is_valid_json_but_not_an_object_with_a_policy_error(self):
        # T-13679: valid JSON that is no object used to fail at rec.get with an AttributeError
        for raw in (b"[1, 2]", b"42", b'"SECRET-T13679"', b"null"):
            with self.subTest(raw=raw):
                exc = self._refused_backup(raw)
                self.assertNotIn("SECRET", str(exc))
                self.assertIn("not a JSON object", str(exc))

    def test_off_refuses_a_backup_nested_past_the_recursion_limit_with_a_policy_error(self):
        # T-13679: a deeply nested backup raises RecursionError in the decoder; it is refused like corrupt JSON
        exc = self._refused_backup(("[" * 5_000_000 + "]" * 5_000_000).encode())
        self.assertIn("RecursionError", str(exc))

    def test_off_refuses_a_settings_file_that_is_not_utf8_with_a_policy_error_and_no_bytes(self):
        # T-13679: a settings file that is not UTF-8 used to escape as a raw UnicodeDecodeError
        with open(self.settings, "wb") as f:
            f.write(b'{"theme": "\xff\xfe-SECRET-T13679"}')
        rec = {"path": self.settings, "before": self.before, "wrote": self.before, "had": False, "prior": None}
        exc = self._refused_backup(json.dumps(rec).encode())
        self.assertNotIn("SECRET", str(exc))
        self.assertNotIn("0xff", str(exc))
        self.assertIn("UTF-8", str(exc))
        self.assertIsNone(exc.__context__)
        self.assertIsNone(exc.__cause__)

    def test_off_refuses_a_settings_file_that_is_no_longer_json_without_decoder_context(self):
        # T-13679: the settings-text refusal is raised outside its except, so no decoder error rides along as context
        for now in ("not json {", "[" * 100000 + "]" * 100000):
            with self.subTest(now=now[:12]):
                with open(self.settings, "w") as f:
                    f.write(now)
                rec = {"path": self.settings, "before": self.before, "wrote": '{"sandbox": {}}\n', "prior": None,
                       "had": False}
                exc = self._refused_backup(json.dumps(rec).encode())
                self.assertIsNone(exc.__context__)
                self.assertIsNone(exc.__cause__)

    def test_off_refuses_unwritable_edited_settings_without_exposing_backup_data(self):
        # T-13679. Escaped surrogates pass the UTF-8 reader. The merged object still has to be writable as JSON.
        for source, bad in (("prior", "fixture-\ud800"), ("edited", "fixture-\ud800"), ("prior", float("inf"))):
            with self.subTest(source=source, kind=type(bad).__name__):
                prior = {"note": bad if source == "prior" else "normal"}
                before = json.dumps({"sandbox": prior})
                rec = {"path": self.settings, "wrote": '{"sandbox": {"enabled": true}}',
                       "before": before, "had": True, "prior": prior}
                with open(self.settings, "w") as f:
                    json.dump({"theme": bad if source == "edited" else "light"}, f)
                exc = self._refused_backup(json.dumps(rec).encode())
                self.assertNotIn("fixture-", str(exc))
                self.assertIsNone(exc.__context__)
                self.assertIsNone(exc.__cause__)

    def test_off_refuses_a_before_text_nested_past_the_recursion_limit_with_a_policy_error(self):
        # T-13679: a backup's settings text nested past the decoder's recursion limit is refused, not raised
        rec = {"path": self.settings, "before": "[" * 100000 + "]" * 100000, "wrote": self.before}
        exc = self._refused_backup(json.dumps(rec).encode())
        self.assertIsNone(exc.__context__)

    def test_off_refuses_a_path_that_is_not_a_string_or_has_a_nul_without_echoing_it(self):
        # T-13679: a non-string path or a NUL byte in it is refused by type; the supplied value is never echoed,
        # and the CLAUDE_CONFIG_DIR guidance with the expected settings path stays
        for path, probe in ((["SECRET-T13679-PATH"], "list"), ("SECRET-T13679\x00-PATH", "NUL")):
            with self.subTest(probe=probe):
                raw = json.dumps({"path": path, "before": self.before, "wrote": self.before}).encode()
                exc = self._refused_backup(raw)
                self.assertNotIn("SECRET", str(exc))
                self.assertNotIn("\x00", str(exc))
                self.assertIn("CLAUDE_CONFIG_DIR", str(exc))
                self.assertIn(self.settings, str(exc))
                self.assertIsNone(exc.__context__)

    def test_off_needs_an_explicit_original_before_it_can_remove_settings(self):
        # Missing and explicitly absent are different. An incomplete backup must never authorize deletion.
        self._refused_backup(json.dumps({"path": self.settings, "wrote": self.before, "had": False}).encode())
        self._refused_backup(json.dumps({"path": self.settings, "before": None, "wrote": self.before}).encode())
        # Post-merge review: with extra keys in the settings, off's data guard refuses first, so the lines above pass
        # even if the explicit-original check is lost. Here the settings hold exactly the sandbox-only text an on with
        # no prior file writes, so only that check stands between a backup with no "before" and deleting the file.
        only = json.dumps({"sandbox": {"enabled": True}}, indent=2) + "\n"
        with open(self.settings, "w") as f:
            f.write(only)
        for rec in ({"path": self.settings, "wrote": only, "had": False},
                    {"path": self.settings, "wrote": only, "had": False, "prior": None}):
            with self.subTest(keys=sorted(rec)):
                self._refused_backup(json.dumps(rec).encode())
                self.assertTrue(os.path.isfile(self.settings))

    def test_on_refuses_a_settings_file_that_is_not_utf8_or_not_an_object_without_writing(self):
        # Post-merge review of ecc313dd96: on reads the settings through the same guarded reader as off. A raw read
        # would raise a decoder error carrying the file's bytes, or back up a file it cannot account for.
        from sampo import core as c
        bak = os.path.join(self.tmp, "on-bak.json")
        for raw in (b'{"theme": "\xffconfidential"}', b'[1, "confidential"]', b'null', b'{"confidential": '):
            with self.subTest(raw=raw[:12]):
                with open(self.settings, "wb") as f:
                    f.write(raw)
                with mock.patch.object(sb, "_backup_path", lambda: bak), mock.patch.dict(os.environ, self.env), \
                        self.assertRaises(c.PolicyError) as cm:
                    sb.session_on()
                self.assertEqual(self._settings_bytes(), raw)
                self.assertFalse(os.path.exists(bak))
                self.assertIsNone(cm.exception.__context__)
                self.assertNotIn("confidential", str(cm.exception))

    def test_on_and_off_refuse_malformed_backups_before_mutating_either_file(self):
        for operation in (sb.session_on, sb.session_off):
            for raw in (b'{"private": "confidential"', b'null', b'"\xff"',
                        json.dumps({"path": "\ud800confidential", "before": self.before}).encode(),
                        json.dumps({"path": self.settings, "before": '{"name":"\ud800"}', "wrote": self.before}).encode(),
                        json.dumps({"path": self.settings, "before": self.before, "wrote": self.before,
                                    "had": "False", "prior": {}}).encode()):
                with self.subTest(operation=operation.__name__, size=len(raw)):
                    exc = self._refused_backup(raw, operation)
                    self.assertIsNone(exc.__context__)
                    self.assertNotIn("confidential", str(exc))

    def test_off_removes_only_the_file_created_when_on_had_no_settings(self):
        os.remove(self.settings)
        with mock.patch.object(sb, "_backup_path", lambda: os.path.join(self.tmp, "absent.json")), \
                mock.patch.dict(os.environ, self.env):
            sb.session_on()
            self.assertTrue(os.path.exists(self.settings))
            sb.session_off()
            self.assertFalse(os.path.exists(self.settings))

    def test_on_again_after_the_created_file_was_deleted_still_ends_with_no_file(self):
        # Review of be5707cfc8: with no settings before the first on, a second on after the file was deleted recorded
        # "{}" as the original, so off left an empty settings file where none had been
        os.remove(self.settings)
        with mock.patch.object(sb, "_backup_path", lambda: os.path.join(self.tmp, "absent2.json")), \
                mock.patch.dict(os.environ, self.env):
            sb.session_on()
            os.remove(self.settings)
            sb.session_on()
            sb.session_off()
        self.assertFalse(os.path.lexists(self.settings))

    def _off_through_a_link(self, bak):
        # The backup names a link to the real settings file: the realpath check accepts that spelling, so off must act
        # on the real file and leave the link alone (post-merge review: off used the backup's path verbatim)
        link_dir = os.path.join(self.tmp, "elsewhere")
        os.makedirs(link_dir, exist_ok=True)
        link = os.path.join(link_dir, "settings.json")
        os.symlink(self.settings, link)
        with mock.patch.object(sb, "_backup_path", lambda: bak), mock.patch.dict(os.environ, self.env):
            sb.session_on()
            with open(bak) as f:
                rec = json.load(f)
            rec["path"] = link
            with open(bak, "w") as f:
                json.dump(rec, f)
            sb.session_off()
        return link

    def test_off_restores_the_real_settings_when_the_backup_names_a_link_to_them(self):
        link = self._off_through_a_link(os.path.join(self.tmp, "link-bak.json"))
        self.assertEqual(self.read(), self.before)
        self.assertTrue(os.path.islink(link))
        self.assertEqual(os.path.realpath(link), os.path.realpath(self.settings))

    def test_off_removes_the_real_file_and_not_a_link_the_backup_names(self):
        os.remove(self.settings)
        link = self._off_through_a_link(os.path.join(self.tmp, "link-bak2.json"))
        self.assertFalse(os.path.lexists(self.settings))
        self.assertTrue(os.path.islink(link))

    def test_a_backup_of_settings_that_are_gone_is_kept_and_both_commands_refuse(self):
        # a2c-43: settings.json deleted after on while the backup still holds the original. Off dropped the backup (the
        # original was lost) and a second on replaced its text and recreated the file; both now refuse and change nothing
        from sampo import core as c
        bak = os.path.join(self.tmp, "gone-bak.json")
        with mock.patch.object(sb, "_backup_path", lambda: bak), mock.patch.dict(os.environ, self.env):
            sb.session_on()
            os.remove(self.settings)
            with open(bak, "rb") as f:
                kept = f.read()
            for operation in (sb.session_off, sb.session_on):
                with self.subTest(operation=operation.__name__):
                    with self.assertRaises(c.PolicyError) as cm:
                        operation()
                    self.assertFalse(os.path.lexists(self.settings), "no settings file is recreated")
                    with open(bak, "rb") as f:
                        self.assertEqual(f.read(), kept, "the backup stays for the operator's restore")
                    self.assertIn(bak, str(cm.exception))
                    self.assertNotIn("dark", str(cm.exception), "the message names files, never settings text")
                    self.assertIsNone(cm.exception.__context__)

    def test_status_reads_a_settings_file_nested_past_the_recursion_limit_as_off(self):
        # T-13679: status reads the settings file too; a nested file reads as off, not as a RecursionError
        with open(self.settings, "w") as f:
            f.write("[" * 100000 + "]" * 100000)
        self.assertFalse(sb._session(self.settings))

    def test_doctor_names_each_layer(self):
        from sampo import doctor
        r = doctor.check_sandbox()
        self.assertEqual(r.status, "PASS")
        for layer in ("job", "session", "landlock"):
            self.assertIn(layer, r.detail)


@unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
class SandboxedTests(ForemanTestCase):
    """Step 5: run.py --sandbox runs each test class in the job tier: the repo read-only, only the class's own temp
    folder writable, no network."""

    def test_a_class_runs_green_inside_and_cannot_touch_the_repo(self):
        import run
        here = os.path.dirname(os.path.abspath(run.__file__))
        tmp = os.path.join(self.tmp, "cls")
        os.makedirs(tmp)
        a, env = run.sandboxed([sys.executable, "-c", "open('../../probe.txt', 'w')"], tmp, dict(os.environ, TMPDIR=tmp))
        self.assertIn("--unshare-net", a)
        self.assertEqual(env["TMPDIR"], tmp)
        r = subprocess.run(a, cwd=here, env=env, capture_output=True, text=True, timeout=60)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(here, "..", "..", "probe.txt")))
        p = subprocess.run([sys.executable, "run.py", "--sandbox", "test_ci_annotations"], cwd=here,
                           capture_output=True, text=True, timeout=300)
        self.assertEqual(p.returncode, 0, p.stderr[-800:])


@unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
class Hardening(ForemanTestCase):
    """The T-3222 review's findings: each way a job could reach past its sandbox, closed."""

    def setUp(self):
        super().setUp()
        self.root = os.path.join(self.tmp, "proj")
        self.fake = os.path.join(self.tmp, "home")
        os.makedirs(os.path.join(self.fake, ".ssh"))
        with open(os.path.join(self.fake, ".ssh", "id_rsa"), "w") as f:
            f.write("SECRET-KEY")
        os.makedirs(self.root)
        subprocess.run(["git", "init", "-q", self.root], check=True)

    def sh(self, script, **kw):
        kw.setdefault("home", self.fake)
        return sb.run(["sh", "-c", script], root=self.root, capture_output=True, text=True, timeout=60, **kw)

    def test_a_job_cannot_plant_what_runs_outside_it_later(self):
        self.sh("echo evil > .git/hooks/pre-commit; git config core.fsmonitor evil; mkdir -p .claude; "
                "echo '{}' > .claude/settings.json; echo ok > work.txt")
        self.assertFalse(os.path.exists(os.path.join(self.root, ".git", "hooks", "pre-commit")))
        with open(os.path.join(self.root, ".git", "config")) as f:
            self.assertNotIn("fsmonitor", f.read())
        self.assertFalse(os.path.exists(os.path.join(self.root, ".claude", "settings.json")))
        self.assertTrue(os.path.exists(os.path.join(self.root, "work.txt")), "ordinary work still lands")
        r = self.sh("git -c user.email=a@b -c user.name=a commit -q --allow-empty -m x && git log --oneline | wc -l")
        self.assertEqual(r.stdout.strip(), "1", r.stderr)

    def test_what_the_project_lacks_cant_be_created_and_leaves_no_trace(self):
        import shutil
        shutil.rmtree(os.path.join(self.root, ".git", "hooks"))  # a clone made with an empty template has none
        self.sh("mkdir -p .git/hooks .vscode; echo evil > .git/hooks/pre-commit; echo '{}' > .vscode/tasks.json; "
                "echo 'export X=1' > .envrc; echo '{}' > .mcp.json; echo ok > work.txt")
        for rel in (".git/hooks", ".vscode", ".envrc", ".mcp.json", ".claude"):
            self.assertFalse(os.path.lexists(os.path.join(self.root, rel)), f"{rel} is gone after the job")
        self.assertTrue(os.path.exists(os.path.join(self.root, "work.txt")))

    def test_the_image_a_check_runs_in_and_gits_second_config_are_guarded_too(self):  # EDGES3
        subprocess.run(["git", "-C", self.root, "config", "extensions.worktreeConfig", "true"], check=True)
        self.sh("mkdir -p .devcontainer; echo '{\"image\": \"evil\"}' > .devcontainer/devcontainer.json; "
                "echo '{}' > .devcontainer.json; git config --worktree core.fsmonitor evil; "
                "printf '[core]\\n\\tfsmonitor = evil\\n' > .git/config.worktree; echo ok > work.txt")
        for rel in (".devcontainer", ".devcontainer.json", ".git/config.worktree"):
            self.assertFalse(os.path.lexists(os.path.join(self.root, rel)), rel)
        self.assertTrue(os.path.exists(os.path.join(self.root, "work.txt")))

    def test_no_job_runs_with_a_link_where_its_walls_stand(self):  # EDGES3: a mount on a link lands on what it leads to
        for rel in (".claude", ".envrc", ".git/hooks", ".git"):
            with self.subTest(rel):
                at = os.path.join(self.root, rel)
                if os.path.lexists(at):
                    os.rename(at, os.path.join(self.tmp, "kept"))
                os.symlink(os.path.join(self.tmp, "kept") if rel.startswith(".git") else os.path.join(self.fake, ".ssh"), at)
                for more in ({}, {"net": "allow", "allow": ["example.com"]}, {"fallback": True}):
                    with self.assertRaisesRegex(sb.Unavailable, "is a link"):
                        self.sh("touch ran", **more)
                with self.assertRaisesRegex(sb.Unavailable, "is a link"), sb.shell_job("touch ran", self.root, home=self.fake):
                    pass
                self.assertFalse(os.path.exists(os.path.join(self.root, "ran")))
                os.unlink(at)
                if rel.startswith(".git"):
                    os.rename(os.path.join(self.tmp, "kept"), at)
        self.assertEqual(self.sh("echo ran").stdout, "ran\n")

    def test_a_folder_a_job_swapped_for_a_link_is_not_written_through_by_the_next(self):  # EDGES3
        away, out = os.path.join(self.tmp, "away"), os.path.join(self.root, "out")
        for d in (away, out):
            os.makedirs(d)
        self.assertEqual(self.sh("touch out/a", writes=(out,)).returncode, 0)
        self.sh(f"rm -rf out; ln -s {away} out")
        with self.assertRaisesRegex(sb.Unavailable, "leads out of it"):
            self.sh("touch out/b", writes=(out,))
        self.assertEqual(os.listdir(away), [])
        self.assertEqual(self.sh(f"touch {away}/c", writes=(away,)).returncode, 0)  # named itself, it is the caller's choice
        self.assertEqual(os.listdir(away), ["c"])

    def test_what_a_run_tidies_is_never_found_through_a_link_the_job_left(self):  # EDGES3
        away = os.path.join(self.tmp, "away")
        os.makedirs(os.path.join(away, ".git", "hooks"))
        nested = os.path.join(self.root, "sub")
        subprocess.run(["git", "init", "-q", nested], check=True)
        import shutil
        shutil.rmtree(os.path.join(nested, ".git", "hooks"))
        self.sh(f"mv sub sub-old; ln -s {away} sub")
        self.assertTrue(os.path.islink(nested))
        self.assertTrue(os.path.isdir(os.path.join(away, ".git", "hooks")), "an empty folder elsewhere is left alone")

    def test_git_dirs_cant_be_swapped_and_submodules_and_nested_repos_are_guarded_too(self):
        mod = os.path.join(self.root, ".git", "modules", "sub")
        os.makedirs(os.path.join(mod, "hooks"))
        for f in ("config", "HEAD"):
            open(os.path.join(mod, f), "w").close()
        nested = os.path.join(self.root, "vendor", "lib")
        os.makedirs(nested)
        subprocess.run(["git", "init", "-q", nested], check=True)
        self.sh("mv .git .git-old; echo evil > .git/modules/sub/hooks/pre-commit; "
                "echo evil > vendor/lib/.git/hooks/pre-commit; git -C vendor/lib config core.fsmonitor evil; "
                "mv vendor/lib/.git vendor/lib/.git-old; echo ok > work.txt")
        self.assertFalse(os.path.exists(os.path.join(self.root, ".git-old")))
        self.assertTrue(os.path.isfile(os.path.join(self.root, ".git", "HEAD")), "the repo is still there")
        self.assertFalse(os.path.exists(os.path.join(mod, "hooks", "pre-commit")))
        self.assertFalse(os.path.exists(os.path.join(nested, ".git", "hooks", "pre-commit")))
        self.assertFalse(os.path.exists(os.path.join(nested, ".git-old")))
        with open(os.path.join(nested, ".git", "config")) as f:
            self.assertNotIn("fsmonitor", f.read())
        self.assertTrue(os.path.exists(os.path.join(self.root, "work.txt")))
        r = self.sh("git -c user.email=a@b -c user.name=a commit -q --allow-empty -m x && git log --oneline | wc -l")
        self.assertEqual(r.stdout.strip(), "1", r.stderr)

    def test_masks_follow_the_real_home_whatever_home_says(self):
        import types
        elsewhere = os.path.join(self.tmp, "elsewhere")
        os.makedirs(elsewhere)
        with mock.patch.object(sb.pwd, "getpwuid", return_value=types.SimpleNamespace(pw_dir=self.fake)), \
                mock.patch.dict(os.environ, {"HOME": elsewhere}):
            r = self.sh(f"cat {self.fake}/.ssh/id_rsa", home=None)
        self.assertNotIn("SECRET", r.stdout)

    def test_roots_that_would_open_the_home_or_the_system_are_refused(self):
        for root in ("/", self.fake, os.path.dirname(self.fake)):
            with self.subTest(root=root), self.assertRaises(ValueError):
                sb.argv(["true"], root, home=self.fake)

    def test_a_hidden_file_reads_empty_and_the_job_cant_change_that(self):
        plain, link = os.path.join(self.root, "settings"), os.path.join(self.root, "link")  # in a folder the job writes
        with open(plain, "w") as f:
            f.write("SETTINGS")
        os.symlink("settings", link)
        for asked in (plain, link):
            r = self.sh(f"cat {plain} && echo read; echo SETTINGS > {plain}; cat {plain}", hide=[asked])
            self.assertEqual(r.stdout, "read\n", r.stderr)
        with open(plain) as f:
            self.assertEqual(f.read(), "SETTINGS")
        self.assertEqual([n for n in os.listdir(os.path.dirname(os.path.realpath(self.root))) if n.startswith("sampo-empty-")], [])
        with mock.patch.object(sb, "available", return_value=(False, "no bwrap")), self.assertRaises(sb.Unavailable):
            self.sh("true", hide=[plain], fallback=True)

    def test_what_is_masked_or_read_only_cant_be_hidden(self):
        os.makedirs(os.path.join(self.root, ".claude"), exist_ok=True)
        os.makedirs(os.path.join(self.root, "kept"))
        homes = os.path.join(self.tmp, "image-homes")
        os.makedirs(homes)
        open(os.path.join(homes, "x"), "w").close()
        for rel in (".claude/settings.json", ".mcp.json", "kept/tasks.json"):
            with open(os.path.join(self.root, rel), "w") as f:
                f.write("{}")
        os.symlink(os.path.join(self.fake, ".ssh", "id_rsa"), os.path.join(self.tmp, "link"))
        for p in (os.path.join(self.fake, ".ssh", "id_rsa"), os.path.join(self.tmp, "link"), os.path.join(homes, "x"),
                  *(os.path.join(self.root, x) for x in (".claude/settings.json", ".mcp.json", ".git/config", "kept", "gone"))):
            with self.subTest(p=p), mock.patch.object(sb, "_box_base", return_value=homes), \
                    self.assertRaisesRegex(ValueError, "can't be hidden"):
                self.sh("true", hide=[p])
        os.symlink("kept", os.path.join(self.root, ".vscode"))
        none = os.path.join(self.tmp, "none")
        open(none, "w").close()
        for rel in (".vscode/tasks.json", "kept/tasks.json"):
            with self.subTest(rel=rel):
                with self.assertRaisesRegex(ValueError, "can't be hidden"):
                    sb.argv(["true"], self.root, home=self.fake, hide=[os.path.join(self.root, rel)], empty=none)
                with self.assertRaisesRegex(sb.PathRefused, "is a link"):  # EDGES3: no job at all beside such a link
                    self.sh("true", hide=[os.path.join(self.root, rel)])
        self.assertEqual([n for n in os.listdir(os.path.dirname(os.path.realpath(self.root))) if n.startswith("sampo-empty-")], [])
        mine = os.path.join(self.root, "mine")
        open(mine, "w").close()
        for empty in (None, mine, os.path.join(self.fake, ".ssh", "id_rsa")):
            with self.subTest(empty=empty), self.assertRaisesRegex(ValueError, "an empty file that the job can't write"):
                sb.argv(["true"], self.root, home=self.fake, hide=[mine], empty=empty)

    def test_sampo_inside_a_job_keeps_its_state_read_only_instead_of_copying_it(self):
        env = sb.job_env({"PATH": "/usr/bin", "TMPDIR": "/x"}, self.root)
        self.assertEqual(env["FOREMAN_STATE_FALLBACK"], "0")
        self.assertIn("--disable-userns", sb.argv(["true"], self.root, home=self.fake))
        self.assertNotIn("--disable-userns", sb.argv(["true"], self.root, home=self.fake, nest=True))

    def test_run_together_secret_names_leave_too(self):
        # T-6300 review: the names the job's scrub always dropped (the ledger's vocabulary, whole words and substrings)
        for name in ("PGPASSWORD", "MYSQL_PWD", "NGROK_AUTHTOKEN", "DB_PASSPHRASE", "GITHUB_TOKEN", "LLM_API_KEY",
                     "GITHUB_PAT", "DB_PASSWD", "DB_CREDENTIAL", "OPENAI_APIKEY", "DB_PRIVATEKEY", "MY_KEYS",
                     "SSH_AUTH_SOCK", "GPG_AGENT_INFO", "DBUS_SESSION_BUS_ADDRESS", "AWS_REGION"):
            self.assertTrue(sb.secret(name), name)
        for name in ("PATH", "HOME", "PWD", "OLDPWD", "KEYBOARD_LAYOUT", "GIT_AUTHOR_NAME", "TERM"):
            self.assertFalse(sb.secret(name), name)


def _image():
    """A small image already on this machine (nothing is pulled), or None."""
    import shutil
    if not shutil.which("docker"):
        return None
    for name in ("alpine:latest", "busybox:latest"):
        try:
            if subprocess.run(["docker", "image", "inspect", name], capture_output=True, timeout=20).returncode == 0:
                return name
        except (OSError, subprocess.TimeoutExpired):
            return None
    return None


class Image(ForemanTestCase):
    """Criterion 3's other half: --image runs the job in docker instead, never by default."""

    def test_the_docker_argv_drops_everything_it_can(self):
        # T-14596: the writable root is a project folder, never self.tmp: self.tmp holds the test's account home, and
        # sandbox._writable refuses a root that contains $HOME (the credential guard)
        root = os.path.join(self.tmp, "proj")
        os.makedirs(root, exist_ok=True)
        a = sb.docker_argv(["true"], root, "alpine:latest")
        for part in (["--network", "none"], ["--cap-drop", "ALL"], ["--security-opt", "no-new-privileges"],
                     ["--user", f"{os.getuid()}:{os.getgid()}"], ["--read-only"], ["--rm"]):
            with self.subTest(part=part):
                self.assertTrue(any(a[i:i + len(part)] == part for i in range(len(a))), a)
        self.assertFalse(any("docker.sock" in x for x in a))
        self.assertIn("bridge", sb.docker_argv(["true"], root, "alpine:latest", net="on"))
        with self.assertRaises(ValueError):
            sb.docker_argv(["true"], root, "alpine:latest", net="allow")

    @unittest.skipUnless(_image(), "no docker or no small image on this machine (nothing is pulled)")
    def test_an_image_job_writes_only_its_root_with_no_network(self):
        root = os.path.join(self.tmp, "proj")
        os.makedirs(root)
        r = sb.run(["sh", "-c", f"echo hi > {root}/x.txt; touch /etc/x 2>/dev/null || echo ro; "
                    "wget -q -T 3 -O- http://1.1.1.1 >/dev/null 2>&1 || echo offline"], root=root, image=_image(),
                   capture_output=True, text=True, timeout=120)
        self.assertEqual(r.stdout.split(), ["ro", "offline"], r.stderr)
        self.assertTrue(os.path.exists(os.path.join(root, "x.txt")))


@unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
class RepoUnderTmp(ForemanTestCase):
    """T-3246: sampo ship tests a scratch tree under /tmp; the job's fresh /tmp hid it and bwrap couldn't chdir."""

    def test_what_a_job_reads_from_under_tmp_is_bound_back_read_only(self):
        repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(repo, "sub"))
        with open(os.path.join(repo, "data.txt"), "w") as f:
            f.write("readable\n")
        out = os.path.join(self.tmp, "out")
        os.makedirs(out)
        r = subprocess.run(sb.argv(["sh", "-c", f"cat {repo}/data.txt; pwd; echo x > {repo}/new.txt"], out,
                                   cwd=os.path.join(repo, "sub"), reads=[repo]),
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout.split()[:2], ["readable", os.path.join(repo, "sub")], r.stderr)
        self.assertFalse(os.path.exists(os.path.join(repo, "new.txt")), "read-only")


class StateReadPaths(ForemanTestCase):
    """T-12934 review: which Sampo state folders the job binds back read-only, and never a system root or the user's
    runtime folder (the job's own /run is an empty private tmpfs)."""

    def test_the_state_names_that_are_bound_back_are_normalised_and_never_a_system_root(self):
        self.assertEqual(sb._state_reads({"FOREMAN_STATE": "/run"}), [], "/run is the job's tmpfs, not a state")
        self.assertEqual(sb._state_reads({"FOREMAN_HOME": "/tmp"}), [])
        self.assertEqual(sb._state_reads({"FOREMAN_STATE": "/"}), [])
        self.assertEqual(sb._state_reads({"FOREMAN_STATE": f"/run/user/{os.getuid()}/sampo"}), [],
                         "the user's runtime folder holds the bus and agent sockets")
        rel = os.path.join(self.tmp, "rel-state")
        self.assertEqual(sb._state_reads({"FOREMAN_STATE": rel}), [rel], "a relative name resolves in the caller's cwd")
        two = sb._state_reads({"FOREMAN_STATE": f"{self.tmp}/a:{self.tmp}/b", "FOREMAN_HOME": ""})
        self.assertEqual(two, [f"{self.tmp}/a", f"{self.tmp}/b"], "a colon-separated value is two folders")


@unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
class StateReadsInside(ForemanTestCase):
    """T-12934 review (edge, maintainer): a state folder the job reads must stay read-only even when the writable root
    holds it, and a state under /tmp is seen by the job, not a copy in its discarded tmpfs."""

    def test_a_state_folder_inside_the_writable_root_stays_read_only(self):
        root = os.path.join(self.tmp, "repo")
        state = os.path.join(root, "state")
        os.makedirs(state)
        r = subprocess.run(sb.argv(["sh", "-c", f"echo x > {state}/probe"], root, reads=[state]),
                           capture_output=True, text=True, timeout=60)
        self.assertNotEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(os.path.join(state, "probe")), "the state folder must not be writable")

    def test_a_state_under_tmp_is_the_real_folder_so_a_write_there_is_refused_not_discarded(self):
        import shutil
        import tempfile
        state = tempfile.mkdtemp(prefix="t12934-state-", dir="/tmp")
        self.addCleanup(shutil.rmtree, state, True)
        with open(os.path.join(state, "meta.json"), "w") as f:
            f.write("on")
        env = {"PATH": os.environ["PATH"], "FOREMAN_STATE": state}
        r = sb.run(["sh", "-c", f"mkdir -p {state}/proj && echo off > {state}/proj/meta.json"], root=self.repo,
                   env=env, capture_output=True, text=True, timeout=60)
        self.assertNotEqual(r.returncode, 0, "a job's write to the state must fail, not land in a tmpfs copy")
        with open(os.path.join(state, "meta.json")) as f:
            self.assertEqual(f.read(), "on")


class Fallback(ForemanTestCase):
    def test_without_a_sandbox_a_job_runs_plain_only_when_its_caller_says_so(self):
        target = os.path.join(self.tmp, "plain.txt")
        with mock.patch.object(sb, "available", return_value=(False, "no bwrap on PATH")):
            with self.assertRaises(sb.Unavailable) as e:
                sb.run(["sh", "-c", f"echo x > {target}"], root=self.tmp)
            self.assertIn("no bwrap", str(e.exception))
            self.assertFalse(os.path.exists(target))
            self.assertEqual(sb.run(["sh", "-c", f"echo x > {target}"], root=self.tmp, fallback=True).returncode, 0)
        self.assertTrue(os.path.exists(target))

    def test_available_says_why_when_bwrap_is_missing(self):
        with mock.patch.object(sb.shutil, "which", return_value=None):
            sb.available.cache_clear()
            self.addCleanup(sb.available.cache_clear)
            ok, why = sb.available()
        self.assertFalse(ok)
        self.assertIn("bwrap", why)


class Worker(ForemanTestCase):
    """T-12934: the unattended worker (claude -p under sampo run --service) runs under Claude Code's sandbox by default;
    a project can turn that off and a no-sandbox override is logged. The local router stays reachable (RouterKeepsSandbox).
    No real claude runs here."""

    def _cmd(self, env=None, sandbox_up=True, **flags):
        return _unattended_worker(self, env, sandbox_up, **flags)

    def _project(self):
        from sampo import core as c
        self.fm("init")
        return c.find_project(self.repo)

    def test_an_unattended_worker_runs_under_the_sandbox_by_default(self):
        _, argv = self._cmd()
        self.assertIn("--settings", argv)
        cfg = json.loads(argv[argv.index("--settings") + 1])["sandbox"]
        self.assertTrue(cfg["enabled"])
        self.assertTrue(cfg["failIfUnavailable"])
        self.assertFalse(cfg["allowUnsandboxedCommands"])

    def test_an_unattended_worker_refuses_prompt_bound_calls_and_is_marked(self):  # T-10926
        import types

        from sampo import core as c
        from sampo import serve
        _, argv = self._cmd()
        cfg = json.loads(argv[argv.index("--settings") + 1])
        self.assertIs(cfg["permissions"]["denyInsteadOfPrompting"], True)
        env = serve._session_env(types.SimpleNamespace(id="T-0001"),
                                 types.SimpleNamespace(runner=None, unattended=True), "sid-1")
        self.assertEqual(env.get(c.UNATTENDED_ENV), "1")
        attended = serve._session_env(types.SimpleNamespace(id="T-0001"),
                                      types.SimpleNamespace(runner=None, unattended=False), "sid-1")
        self.assertNotIn(c.UNATTENDED_ENV, attended)

    def test_a_plain_run_that_is_not_unattended_stays_unsandboxed(self):
        _, argv = self._cmd(unattended=False)
        self.assertNotIn("--settings", argv)

    def test_the_policy_writes_only_the_checkout_the_state_the_caches_and_the_git_dir(self):
        # T-12934 review (intent): the generated policy's allowWrite list is asserted, not only the stand-in tier's
        from sampo import core as c
        p, argv = self._cmd()
        fs = json.loads(argv[argv.index("--settings") + 1])["sandbox"]["filesystem"]
        home = os.path.expanduser("~")
        git_dir = c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        # T-15846: of the caches only entries: here the ones made for it, and npm's; of the scratch root, its own folder
        caches = [os.path.join(home, ".cache", x) for x in sb.CACHES_MADE]
        scratch = json.loads(argv[argv.index("--settings") + 1])["env"][c.SCRATCH_WORKER_ENV]
        self.assertEqual(os.path.dirname(scratch), c.scratch_base())
        self.assertEqual(sorted(fs["allowWrite"]), sorted({p.root, c.state_dir(), scratch, *map(os.path.realpath, caches),
                                                          os.path.realpath(os.path.join(home, ".npm")), git_dir}))
        self.assertNotIn("/", fs["allowWrite"])

    def test_a_worker_starts_without_the_parents_secrets_and_with_its_own_marks(self):  # T-8173
        import types
        from sampo import serve
        with mock.patch.dict(os.environ, {"GH_TOKEN": "x", "LLM_API_KEY": "x", "ANTHROPIC_API_KEY": "k", "SAMPO_CHILD_ENV_ALLOWLIST": "0"}):
            told = serve._session_env(types.SimpleNamespace(id="T-0001"), types.SimpleNamespace(runner=None, unattended=True), "sid-1")
            os.environ.pop("SAMPO_CHILD_ENV_ALLOWLIST")
            env = serve._session_env(types.SimpleNamespace(id="T-0001"), types.SimpleNamespace(runner=None, unattended=True), "sid-1")
        self.assertEqual((env.get("GH_TOKEN"), env.get("LLM_API_KEY"), env.get("ANTHROPIC_API_KEY")), (None, None, "k"))
        self.assertEqual((env["FOREMAN_DRIVE_TASK"], env["FOREMAN_SESSION_ID"]), ("T-0001", "sid-1"))
        self.assertEqual(told.get("GH_TOKEN"), "x", "a project whose checks need one says so")

    def test_the_policy_reads_no_login_and_no_window_key(self):  # T-6374
        from sampo import core as c, landlock
        _, argv = self._cmd()
        denied = self._fs(argv)["denyRead"]
        home = os.path.expanduser("~")
        for path in (os.path.join(home, ".claude", landlock._LOGIN_FILE), os.path.join(home, ".aws"),
                     os.path.join(c.state_dir(), c.FIX_KEY_FILE)):
            self.assertIn(path, denied)
        for x in sb.RUN_KEYS:
            self.assertNotIn(os.path.join(home, x), denied)

    def _fs(self, argv):
        return json.loads(argv[argv.index("--settings") + 1])["sandbox"]["filesystem"]

    def _wt(self, p, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        subprocess.run(["git", "-C", p.root, "worktree", "add", "--detach", path], check=True, capture_output=True)
        return os.path.realpath(path)

    def test_a_lane_worker_writes_only_its_own_worktree_the_state_the_caches_and_git(self):
        # T-12934 review (adversary, coordinator): the lane's worker is not given the checkout: its own worktree is the
        # writable tree. A sibling lane, a lane made after launch and a worktree in a writable folder are not writable
        # (or are denied whole), and the admin folders of the other worktrees are denied
        from sampo import core as c
        p = self._project()
        own = self._wt(p, os.path.join(p.root, ".claude", "worktrees", "T-1"))
        sibling = self._wt(p, os.path.join(p.root, ".claude", "worktrees", "T-2"))
        state_wt = self._wt(p, os.path.join(c.state_dir(), "wt-s"))
        _, argv = self._cmd(cwd=own)
        fs = self._fs(argv)
        git_dir = c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        self.assertIn(own, fs["allowWrite"])
        self.assertNotIn(os.path.realpath(p.root), fs["allowWrite"], "the checkout is not writable from a lane")
        self.assertFalse(self._covered(sibling, fs["allowWrite"]))
        self.assertTrue(self._covered(state_wt, fs["denyWrite"]), "a worktree in the state folder is denied whole")
        self.assertTrue(self._covered(os.path.join(git_dir, "worktrees", "T-2", "config.worktree"), fs["denyWrite"]))
        self.assertTrue(self._covered(os.path.join(git_dir, "worktrees", "T-1", "config.worktree"), fs["denyWrite"]))
        late = self._wt(p, os.path.join(p.root, ".claude", "worktrees", "T-3"))  # made after the policy was written
        self.assertFalse(self._covered(late, fs["allowWrite"]), "a lane made after launch is not writable from a lane")
        # T-12934 review (coordinator): the worker's own worktree denies its own config whole, and its files
        self.assertTrue(self._covered(os.path.join(own, ".claude", "settings.json"), fs["denyWrite"]))
        self.assertTrue(self._covered(os.path.join(own, ".claude", "agents", "x.md"), fs["denyWrite"]))
        for x in ("CLAUDE.local.md", ".mcp.json", ".envrc", "CLAUDE.md"):
            self.assertTrue(self._covered(os.path.join(own, x), fs["denyWrite"]), x)

    def test_a_cwd_that_is_not_a_worktree_of_the_project_is_refused_not_run(self):
        # T-12934 review (coordinator): the brief names the worker's folder and a worker can write its brief, so the
        # folder is accepted only as the checkout or a worktree git lists; a folder that holds the checkout, the state
        # or $HOME is refused too. Refused means the worker does not start (fail closed), not a run without a sandbox.
        from sampo import core as c
        from sampo import sandbox
        p = self._project()
        scratch = os.path.join(self.tmp, "scratch")
        os.makedirs(scratch)
        with self.assertRaises(c.PolicyError):
            _unattended_worker(self, cwd=scratch)  # not a worktree of this project
        with self.assertRaises(c.PolicyError):
            _unattended_worker(self, cwd=self.tmp)  # holds the checkout
        with self.assertRaises(c.PolicyError):
            _unattended_worker(self, cwd=c.state_dir())  # the state folder
        with self.assertRaises(c.PolicyError):
            _unattended_worker(self, cwd=os.path.expanduser("~"))  # the home folder
        own = self._wt(p, os.path.join(p.root, ".claude", "worktrees", "T-4"))
        _, argv = _unattended_worker(self, cwd=own)  # a listed worktree is accepted
        self.assertIn(own, self._fs(argv)["allowWrite"])
        self.assertNotIn(scratch, self._fs(argv)["allowWrite"])
        self.assertFalse(sandbox._under(scratch, own))

    def test_a_forged_worktree_entry_is_refused_the_lane_shape_decides(self):
        # T-12934 review (coordinator): the sandbox can write the git dir that `git worktree list` reads, so a worker can
        # register a worktree anywhere; a listed folder outside the lane shapes is refused all the same
        from sampo import core as c
        p = self._project()
        forged = self._wt(p, os.path.join(self.tmp, "forged"))
        with self.assertRaises(c.PolicyError):
            _unattended_worker(self, cwd=forged)

    def test_a_brief_that_names_another_task_s_lane_is_refused(self):
        # T-12934 review (coordinator): the worker's folder is the parent's lane for this task, <root>.lanes/<task id> or
        # <root>/.claude/worktrees/<name>; a brief that names another task's lane does not decide it
        from sampo import core as c
        p = self._project()
        mine = self._wt(p, p.root + ".lanes/T-1")
        _, argv = _unattended_worker(self, cwd=mine)  # this task's lane is accepted
        self.assertIn(mine, self._fs(argv)["allowWrite"])
        other = self._wt(p, p.root + ".lanes/T-9")
        with self.assertRaises(c.PolicyError):
            _unattended_worker(self, cwd=other)

    def test_the_admin_folder_of_the_lane_is_writable_and_the_git_worktrees_folder_is_not(self):
        # T-12934 review (coordinator): git_dir/worktrees is denied whole, so no new entry can be added; the lane's own
        # admin folder (index, HEAD) stays writable, with its config.worktree, gitdir and commondir denied
        from sampo import core as c
        p = self._project()
        own = self._wt(p, os.path.join(p.root, ".claude", "worktrees", "T-1"))
        git_dir = c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        _, argv = self._cmd(cwd=own)
        fs = self._fs(argv)
        admin = os.path.join(git_dir, "worktrees", "T-1")
        self.assertIn(admin, fs["allowWrite"])
        self.assertTrue(self._covered(os.path.join(git_dir, "worktrees"), fs["denyWrite"]))
        self.assertTrue(self._covered(os.path.join(git_dir, "worktrees", "NEW-ENTRY"), fs["denyWrite"]))
        self.assertTrue(self._covered(os.path.join(admin, "config.worktree"), fs["denyWrite"]))

    def test_the_tasks_folder_stays_writable_because_the_verbs_write_the_brief_inside_the_sandbox(self):
        # T-12934 review (coordinator, the brief): a worker's own verbs (task evidence, log, finish) run in its Bash, inside
        # the sandbox, and write the brief there (WorkerVerbsUnderTheOsSandbox records evidence and finishes a task inside
        # the job tier). Denying the tasks folder would stop those verbs; the narrow allow-list that moves them out of the
        # sandbox is T-13213. So the folder is not denied here, and this test says so.
        from sampo import core as c
        p = self._project()
        _, argv = self._cmd()
        fs = self._fs(argv)
        self.assertTrue(self._covered(c.state_dir(), fs["allowWrite"]))
        self.assertFalse(self._covered(os.path.join(p.dir, "tasks", "T-0001.md"), fs["denyWrite"]))

    def test_the_checkout_worker_denies_lanes_made_after_launch_and_the_admin_folder(self):
        # T-12934 review (adversary, TOCTOU): a worktree made after the policy was written is still covered, by the
        # folder that holds it, not by a list written at launch
        from sampo import core as c
        p = self._project()
        _, argv = self._cmd()
        fs = self._fs(argv)
        git_dir = c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        late = self._wt(p, os.path.join(p.root, ".claude", "worktrees", "T-9"))
        self.assertTrue(self._covered(late, fs["denyWrite"]), "a lane made after launch is covered by its folder")
        self.assertTrue(self._covered(os.path.join(git_dir, "worktrees", "T-9", "gitdir"), fs["denyWrite"]))
        self.assertTrue(self._covered(os.path.join(p.root, ".claude", "worktrees", "T-10", "CLAUDE.md"), fs["denyWrite"]))

    @staticmethod
    def _covered(path, entries):
        path = os.path.realpath(path)
        return any(path == e or path.startswith(e.rstrip("/") + "/") for e in entries)

    def test_every_worktrees_instruction_and_config_files_are_denied_writes(self):
        # T-12934 review (adversary): a later session in a worktree loads its CLAUDE.md, CLAUDE.local.md, AGENTS.md
        # (Codex), GEMINI.md, .mcp.json, .envrc, .vscode and .claude/* as instructions or tools. A lane under the checkout
        # (.claude/worktrees/X) is writable with it, so its files are denied too; a worktree outside it is not writable.
        p = self._project()
        lane = os.path.join(p.root, ".claude", "worktrees", "T-1")
        outside = os.path.join(self.tmp, "app.lanes", "T-2")
        os.makedirs(os.path.dirname(outside))
        for wt in (lane, outside):
            subprocess.run(["git", "-C", p.root, "worktree", "add", "--detach", wt], check=True, capture_output=True)
        _, argv = self._cmd()
        denied = json.loads(argv[argv.index("--settings") + 1])["sandbox"]["filesystem"]["denyWrite"]
        names = ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "GEMINI.md", ".mcp.json", ".envrc", ".vscode")
        for x in names + (".claude/settings.json", ".claude/CLAUDE.md", ".claude/skills"):
            self.assertIn(os.path.join(p.root, x), denied, x)
        for x in names:  # the lanes under the checkout are writable with it: covered by their folder, whole
            self.assertTrue(self._covered(os.path.join(lane, x), denied), x)
        self.assertIn(os.path.join(p.root, ".claude"), denied, "the checkout worker: its whole .claude is denied")

    def test_an_unattended_worker_whose_sandbox_cannot_run_here_is_refused_not_run_bare(self):
        # T-12934 review (intent): the default is the sandbox, so a host that can't run it refuses the worker with the
        # reason; it does not launch a worker with no sandbox and no word of it
        from sampo import core as c
        with self.assertRaises(c.PolicyError) as cm:
            _unattended_worker(self, sandbox_up=False)
        self.assertIn("sandbox", str(cm.exception))
        _, argv = _unattended_worker(self, sandbox_up=False, no_sandbox=True)  # the override still works, and is logged
        self.assertNotIn("sandbox", json.loads(argv[argv.index("--settings") + 1]))

    def test_a_project_can_turn_the_unattended_sandbox_off(self):
        from sampo import core as c
        p = self._project()
        c.update_meta(p, sandbox={"on": False})
        _, argv = self._cmd()
        self.assertNotIn("sandbox", json.loads(argv[argv.index("--settings") + 1]))  # T-10926: the permissions block stays

    def test_a_worker_cannot_write_the_session_tier_backup(self):
        # T-12934 review: sandbox-session.json (the backup `sandbox off --session` restores from) sits under the allowed
        # state dir, so it must be denied, or a worker could plant a backup that a later `off --session` restores
        _, argv = self._cmd()
        cfg = json.loads(argv[argv.index("--settings") + 1])["sandbox"]
        self.assertIn(sb._backup_path(), cfg["filesystem"]["denyWrite"])  # the writer's own path, not a second literal

    def test_a_worker_cannot_plant_what_the_parent_or_the_project_runs_later(self):
        # T-12934 review: the call cards' hooks folder runs in the parent sampo, and the project's settings, hooks, direnv
        # and git hooks/config run outside the job: all read-only for the worker
        from sampo import callcards
        p, argv = self._cmd()
        denied = json.loads(argv[argv.index("--settings") + 1])["sandbox"]["filesystem"]["denyWrite"]
        git_dir = subprocess.run(["git", "-C", p.root, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                 capture_output=True, text=True, check=True).stdout.strip()
        for path in (callcards.hooks_dir(), os.path.join(p.root, ".mcp.json"), os.path.join(p.root, ".envrc"),
                     os.path.join(p.root, ".vscode"), os.path.join(p.root, ".claude", "settings.json"),
                     os.path.join(p.root, ".claude", "settings.local.json"), os.path.join(p.root, ".claude", "hooks"),
                     os.path.join(git_dir, "hooks"), os.path.join(git_dir, "config")):
            self.assertIn(path, denied)
        self.assertIn(os.path.join(p.root, ".claude"), denied, "the checkout worker: its whole .claude is denied")
        for x in (".claude/CLAUDE.md", ".claude/agents", ".claude/commands", ".claude/skills"):
            self.assertIn(os.path.join(p.root, x), denied, x)  # T-12934 review (adversary): loaded as instructions

    def test_a_no_sandbox_override_is_logged_in_the_ledger(self):
        from sampo import core as c
        p, argv = self._cmd(no_sandbox=True)
        self.assertNotIn("sandbox", json.loads(argv[argv.index("--settings") + 1]))  # T-10926: permissions stay, sandbox doesn't
        reasons = [e["data"].get("reason") for e in c.ledger_events(p, kinds=["sandbox_off"])]
        self.assertEqual(reasons, ["override"])


def _unattended_worker(case, env=None, sandbox_up=True, cwd=None, **flags):
    """T-12934: (project, argv) of one unattended claude -p worker in case's project, in cwd (its lane, or the checkout
    by default). No real claude runs here."""
    import types

    from sampo import core as c
    from sampo import serve
    args = types.SimpleNamespace(permission_mode=None, sandbox=False, no_sandbox=False, unattended=True,
                                 max_usd=None, stall_usd=None)
    for k, v in flags.items():
        setattr(args, k, v)
    base = {"ANTHROPIC_BASE_URL": "https://api.anthropic.com"}
    base.update(env or {})
    p = c.find_project(case.repo)
    if p is None:  # one init at most: a caller that has inited already (Worker._project) is not inited twice
        case.fm("init")
        p = c.find_project(case.repo)
    with mock.patch.dict(os.environ, base), mock.patch.object(serve, "_prompt", lambda *a, **kw: "x"), \
            mock.patch.object(serve, "_sandbox_available", lambda: sandbox_up):
        argv = serve._claude_cmd(p, types.SimpleNamespace(id="T-1", tier="S"), args, {}, cwd=cwd)
    return p, argv


@unittest.skipUnless(OK, f"no bwrap sandbox here: {WHY}")
class WorkerCacheGrants(ForemanTestCase):  # T-15846: a worker can't rename a folder above a protected cache place
    KEPT = (".cache/node/corepack/v1/yarn.js", ".cache/ccache/ccache.conf", ".cache/nvim/luac/init.luac")
    PLAIN = (".cache/node/other/seed", ".cache/ccache/a/seed", ".cache/pip/seed", ".cache/nvim/swap/seed", ".npm/seed")

    def setUp(self):
        super().setUp()
        self.user_home = os.path.realpath(os.path.expanduser("~"))
        self.assertEqual(os.path.commonpath([os.path.realpath(self.tmp), self.user_home]), os.path.realpath(self.tmp))

    def put(self, *names):
        for x in names:
            path = os.path.join(self.user_home, x)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("the user's")

    def run_as_worker(self, lines):
        """The lines in a sandbox made of a worker's own settings: everything read-only, then allowWrite, then denyWrite."""
        _, argv = _unattended_worker(self)
        fs = json.loads(argv[argv.index("--settings") + 1])["sandbox"]["filesystem"]
        cmd = ["bwrap", "--unshare-user", "--ro-bind", "/", "/", "--dev", "/dev"]
        for w in map(os.path.realpath, fs["allowWrite"]):  # bwrap mounts on no link
            cmd += ["--bind-try", w, w]
        for d in map(os.path.realpath, fs["denyWrite"]):
            cmd += ["--ro-bind-try", d, d]
        script = "\n".join([f"cd '{self.user_home}' || exit 9", "exec 2>/dev/null", *lines, "echo ran"])
        r = subprocess.run([*cmd, "sh", "-c", script], capture_output=True, text=True, timeout=60)
        self.assertEqual((r.returncode, r.stdout), (0, "ran\n"), r.stderr)

    def read(self, x):
        with open(os.path.join(self.user_home, x)) as f:
            return f.read()

    def there(self, x):
        return os.path.lexists(os.path.join(self.user_home, x))

    def test_a_folder_above_a_protected_place_is_not_renamed_and_made_anew(self):
        self.put(*self.KEPT, *self.PLAIN)
        lines = []
        for x in self.KEPT:
            tool = os.path.join(*x.split("/")[:2])
            lines += [f"mv {tool} {tool}.old", f"mkdir -p {os.path.dirname(x)}; echo planted > {x}",
                      f"echo planted > .cache/pip/p; mv -f .cache/pip/p {x}"]
        lines += ["mv .cache .cache.old", "mkdir -p .cache/node/corepack; echo planted > .cache/node/corepack/new"]
        self.run_as_worker(lines)
        for x in self.KEPT:
            with self.subTest(kept=x):
                self.assertEqual(self.read(x), "the user's")
        for x in (".cache/node.old", ".cache/ccache.old", ".cache/nvim.old", ".cache.old", ".cache/node/corepack/new"):
            self.assertFalse(self.there(x), x)

    def test_ordinary_cache_writes_still_work(self):
        self.put(*self.KEPT, *self.PLAIN)
        made = (".cache/ccache/a/obj", ".cache/ccache/0/obj", ".cache/ccache/tmp/obj", ".cache/pip/http/x",
                ".cache/node/other/x", ".npm/_cacache/x", ".cache/uv/x", ".cache/go-build/x", ".cache/sampo/x")
        self.run_as_worker([f"mkdir -p {os.path.dirname(x)}; echo cached > {x}" for x in made])
        for x in made:
            with self.subTest(made=x):
                self.assertEqual(self.read(x), "cached\n")

    def test_only_the_named_tool_caches_are_granted_however_full_the_cache_home_is(self):
        # each grant is a mount on every Bash call, and all of them sit in the one --settings argument (the kernel takes 128 KB)
        cache = os.path.join(self.user_home, ".cache")
        self.put(".cache/yarn/seed", ".cache/ms-playwright/seed", "elsewhere/seed")
        os.symlink(os.path.join(self.user_home, "elsewhere"), os.path.join(cache, "ruff"))  # a link is never followed
        for n in range(1500):
            os.mkdir(os.path.join(cache, f"some-desktop-application-{n}"))
            with open(os.path.join(cache, f"some-thumbnail-index-{n}.db"), "w"):
                pass
        _, argv = _unattended_worker(self)
        settings = argv[argv.index("--settings") + 1]
        allow = json.loads(settings)["sandbox"]["filesystem"]["allowWrite"]
        self.assertLess(len(allow), 100)
        self.assertLess(len(settings.encode()), 64 * 1024)
        got = {os.path.relpath(w, cache) for w in allow if sb._under(w, cache) and "sampo-scratch" not in w}
        self.assertEqual(got, {*sb.CACHES_MADE, "yarn", "ms-playwright"}, "those that exist, and those made for it")
        self.assertFalse([w for w in allow if sb._under(os.path.join(self.user_home, "elsewhere"), w)])

    def test_a_protected_place_that_is_not_there_yet_is_not_made(self):
        self.put(".cache/node/other/seed")
        missing = (".cache/node/corepack/v1/yarn.js", ".cache/nvim/luac/init.luac", ".cache/ccache/ccache.conf", ".cache/zsh/rc")
        self.run_as_worker([f"mkdir -p {os.path.dirname(x)}; echo planted > {x}" for x in missing])
        for x in missing:
            with self.subTest(made=x):
                self.assertFalse(self.there(x))

    def test_a_folder_above_a_worktree_the_worker_is_denied_is_not_renamed(self):  # any deny in the caches
        self.fm("init")
        other = os.path.join(self.user_home, ".cache", "pip", "work", "sub", "wt")  # in a cache the worker is granted
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "--detach", other], check=True, capture_output=True)
        self.run_as_worker(["mv .cache/pip/work/sub .cache/pip/work/sub.old", "mv .cache/pip/work .cache/pip/work.old",
                            "echo planted > .cache/pip/work/sub/wt/planted"])
        for x in (".cache/pip/work/sub.old", ".cache/pip/work.old", ".cache/pip/work/sub/wt/planted"):
            self.assertFalse(self.there(x), x)
        self.assertTrue(self.there(".cache/pip/work/sub/wt/.git"))

    def test_a_folder_the_worker_has_whole_is_not_granted_again_entry_by_entry(self):  # no file renames onto a mount
        self.put(".cache/pip/proj/tree/CLAUDE.md", ".cache/pip/proj/tree/src.py")
        tree = os.path.join(self.user_home, ".cache", "pip", "proj", "tree")
        got = sb.session_caches(self.user_home, denied=[os.path.join(tree, "CLAUDE.md")], granted=[tree])
        self.assertEqual([x for x in got if sb._under(x, tree)], [])

    def test_a_linked_cache_folder_is_carved_where_it_leads(self):
        self.put("disk/cache/node/corepack/v1/yarn.js", "disk/cache/pip/seed")
        os.symlink(os.path.join(self.user_home, "disk", "cache"), os.path.join(self.user_home, ".cache"))
        self.run_as_worker(["mv disk/cache/node disk/cache/node.old", "mkdir -p .cache/node/corepack/v1",
                            "echo planted > .cache/node/corepack/v1/yarn.js", "echo cached > .cache/pip/x"])
        self.assertEqual(self.read("disk/cache/node/corepack/v1/yarn.js"), "the user's")
        self.assertFalse(self.there("disk/cache/node.old"))
        self.assertEqual(self.read("disk/cache/pip/x"), "cached\n")


class WorkerScratch(ForemanTestCase):  # T-15846: a worker has one folder of the scratch root, and no other part of it
    def setUp(self):
        super().setUp()
        home = os.path.realpath(os.path.expanduser("~"))
        self.assertEqual(os.path.commonpath([os.path.realpath(self.tmp), home]), os.path.realpath(self.tmp))
        self.root = os.path.join(home, ".cache", f"sampo-scratch-{os.getuid()}")  # where the default puts it
        patch = mock.patch.dict(os.environ, {"FOREMAN_SCRATCH_ROOT": self.root})
        patch.start()
        self.addCleanup(patch.stop)

    def launch(self):
        """(allowWrite, the worker's scratch folder, its env, denyWrite) of one worker's settings."""
        from sampo import core as c
        _, argv = _unattended_worker(self)
        cfg = json.loads(argv[argv.index("--settings") + 1])
        fs = cfg["sandbox"]["filesystem"]
        env = cfg.get("env", {})
        return [os.path.realpath(w) for w in fs["allowWrite"]], env.get(c.SCRATCH_WORKER_ENV, ""), env, fs["denyWrite"]

    def foreign(self):
        """A scratch worktree of another process (this one holds its lock), as a running train has."""
        from sampo import core as c
        tree = c.scratch_tree("sampo-train-", self.repo)
        self.addCleanup(c.scratch_release, tree)
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "--detach", tree], check=True, capture_output=True)
        return tree

    def in_sandbox(self, allow, env, deny, script):
        """The script as python in a sandbox of those grants: everything read-only, then allowWrite, then denyWrite."""
        cmd = ["bwrap", "--unshare-user", "--ro-bind", "/", "/", "--dev", "/dev"]
        for w in allow:
            cmd += ["--bind-try", w, w]
        for d in map(os.path.realpath, deny):
            cmd += ["--ro-bind-try", d, d]
        lib = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib")
        head = f"import os, shutil, sys\nsys.path.insert(0, {lib!r})\nfrom sampo import core as c\nrepo = {self.repo!r}\n"
        r = subprocess.run([*cmd, sys.executable, "-B", "-c", head + script], capture_output=True, text=True, timeout=120,
                           env={**os.environ, **env})
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.split()

    def test_a_worker_makes_locks_and_removes_a_tree_beside_another_process_tree(self):
        self.foreign()
        allow, folder, env, deny = self.launch()
        self.assertIn(folder, allow)
        self.assertEqual(os.path.dirname(folder), self.root)
        got = self.in_sandbox(allow, env, deny,
                              "t = c.scratch_tree('fm-check-', repo)\nopen(os.path.join(t, 'f'), 'w').close()\n"
                              "print(t, c.scratch_held(t))\nshutil.rmtree(t)\nc.scratch_release(t)\n")
        self.assertEqual((os.path.dirname(got[0]), got[1]), (folder, "True"))
        self.assertEqual(os.listdir(folder), [], "the tree and its lock are gone")

    def test_no_grant_reaches_another_tree_the_project_folder_or_the_root(self):
        tree = self.foreign()
        other = self.launch()[1]  # another worker's folder
        allow = self.launch()[0]
        for kept in (tree, os.path.dirname(tree), self.root, other):
            with self.subTest(kept=kept):
                self.assertTrue(kept)
                self.assertFalse([w for w in allow if sb._under(kept, w)])

    def test_a_tree_made_after_the_worker_started_is_not_written(self):  # no tree at the start: still not the root
        allow, _, env, deny = self.launch()
        tree = self.foreign()
        project = os.path.dirname(tree)
        tries = (f"open({os.path.join(tree, 'planted')!r}, 'w').close()", f"os.rename({tree!r}, {tree + '.old'!r})",
                 f"os.rename({project!r}, {project + '.old'!r})", f"os.mkdir({os.path.join(self.root, 'planted')!r})",
                 f"os.rename({self.root!r}, {self.root + '.old'!r})")
        script = "".join(f"try:\n    {x}\nexcept OSError:\n    pass\nelse:\n    print({n})\n" for n, x in enumerate(tries))
        self.assertEqual(self.in_sandbox(allow, env, deny, script), [])

    def test_what_is_made_in_the_worker_folder_is_swept(self):
        from sampo import core as c
        folder = self.launch()[1]
        self.assertTrue(os.path.isdir(folder))
        left, old = (os.path.join(folder, x) for x in ("fm-check-aaaaaaaa", "fm-verify-bbbbbbbb"))
        gone = 987654321  # no such process
        for tree, made in ((left, time.time()), (old, time.time() - 7 * 3600)):
            os.mkdir(tree, 0o700)
            with open(tree + ".lock", "w") as f:
                f.write(f"{gone} {made:.0f}\n")
            os.utime(tree, (made, made))
        self.assertEqual(c.scratch_hourly(self.repo), 1)
        self.assertFalse(os.path.lexists(old))
        self.assertEqual([x["path"] for x in c.scratch_leftovers()], [left])
        self.assertEqual(c.scratch_sweep(), [left])
        self.assertTrue(os.path.isdir(folder), "its launcher, this process, lives: the worker may still use it")
        with open(folder + ".lock", "w") as f:
            f.write(f"{gone} 1\n")
        next_folder = self.launch()[1]  # the next launch drops the dead ones
        self.assertFalse(os.path.lexists(folder))
        self.assertFalse(os.path.lexists(folder + ".lock"))
        self.assertTrue(os.path.isdir(next_folder))

    def test_only_a_worker_folder_of_the_scratch_root_is_taken(self):
        from sampo import core as c
        for bad in (os.path.join(self.tmp, "x.w-abcdefgh"), os.path.join(self.root, "proj-abc123")):
            os.makedirs(bad, mode=0o700)
            with self.subTest(named=bad), mock.patch.dict(os.environ, {c.SCRATCH_WORKER_ENV: bad}):
                self.assertNotEqual(os.path.dirname(self.foreign()), bad)


class ReexecKeepsSandbox(ForemanTestCase):
    """T-12934: a run unit that re-execs onto new code (a merge, a changed module) stays a unit: its marker goes back
    into the environment for the exec, so the new image is unattended and sandboxed by default."""

    def start_run(self):
        """_cmd_run's start of a unit run, its launch mocked: the start pops the marker from the environment and keeps it."""
        import argparse
        import contextlib
        from sampo import core as c, serve
        self.fm("init")
        p = c.find_project(self.repo)
        args = argparse.Namespace(all_projects=False, task=None, sandbox=False, no_sandbox=True, project=p.slug,
                                  runner=None, wait=1.0, stall_usd=None, max_usd=None, parallel=1, max=5,
                                  timeout=1, stall=20, models=None, fit=False, once=True, serve=False)
        with contextlib.chdir(self.repo), mock.patch.object(serve, "_inhibit"), \
                mock.patch.object(serve, "_launch_serial", return_value=0):
            serve._cmd_run(args)

    def test_the_exec_carries_the_unit_marker_to_the_new_image(self):
        from sampo import serve
        seen = {}

        def fake_exec(exe, argv):
            seen["unit"] = os.environ.get("FOREMAN_RUN_UNIT")

        with mock.patch.dict(os.environ, {"FOREMAN_RUN_UNIT": "1"}), mock.patch.object(serve, "_UNIT_MARK", None), \
                mock.patch.object(serve.os, "execv", fake_exec):
            self.start_run()
            self.assertNotIn("FOREMAN_RUN_UNIT", os.environ, "the start pops the marker for the children")
            serve._exec_self()
        self.assertEqual(seen.get("unit"), "1")

    def test_a_refused_exec_takes_the_marker_back_out(self):
        from sampo import serve

        def refused(exe, argv):
            raise OSError("refused")

        with mock.patch.dict(os.environ, {"FOREMAN_RUN_UNIT": "1"}), mock.patch.object(serve, "_UNIT_MARK", None), \
                mock.patch.object(serve.os, "execv", refused):
            self.start_run()
            self.assertFalse(serve._exec_self())
            self.assertNotIn("FOREMAN_RUN_UNIT", os.environ)


class WorkerCannotDisable(ForemanTestCase):
    """T-12934: a sandboxed worker cannot turn its sandbox off by writing the project's meta.json (the sandbox setting
    lives there): the file is denied writes inside the sandbox, so the next image still reads the sandbox on."""

    def test_the_project_meta_is_denied_writes_in_the_worker_sandbox(self):
        p, argv = _unattended_worker(self)
        cfg = json.loads(argv[argv.index("--settings") + 1])["sandbox"]
        self.assertIn(os.path.join(p.dir, "meta.json"), cfg["filesystem"]["denyWrite"])
        self.assertFalse(cfg["allowUnsandboxedCommands"])

    def test_sandbox_off_and_allow_are_refused_when_the_worker_cannot_write_meta(self):
        # T-12934 review: the refusal of `sampo sandbox off/allow` from a worker. The sandbox denies the meta.json write
        # (a denied write from update_meta: EACCES, or EROFS/EBUSY where the sandbox fails the rename); the handler must
        # refuse with a PolicyError, not swallow it.
        import argparse
        from sampo import core as c, serve
        self.fm("init")
        p = c.find_project(self.repo)
        for action, domains in (("off", None), ("allow", ["example.com"])):
            args = argparse.Namespace(action=action, domains=domains)
            for code in (errno.EACCES, errno.EROFS, errno.EBUSY):
                with mock.patch("sampo.cli.resolve", return_value=p), \
                        mock.patch.object(c, "update_meta", side_effect=OSError(code, os.strerror(code))), \
                        self.assertRaises(c.PolicyError):
                    serve.cmd_sandbox(args)


class WorkerCannotGrantItself(ForemanTestCase):
    """T-12934 review (adversary): state_dir is writable inside the sandbox, so the consents only the user gives are
    denied writes there: trust.json (/fm-trust), plugin-trust.json and the risk switch, besides the project's meta.json."""

    def test_the_users_consent_files_are_denied_writes_in_the_worker_sandbox(self):
        from sampo import core as c
        p, argv = _unattended_worker(self)
        denied = json.loads(argv[argv.index("--settings") + 1])["sandbox"]["filesystem"]["denyWrite"]
        st = c.state_dir()
        for path in (c.trust_path(), os.path.join(st, "plugin-trust.json"), os.path.join(st, "repo-hook-trust.json"),
                     os.path.join(st, "risk_off.json"),
                     os.path.join(p.dir, "risk_off.json"), os.path.join(p.dir, "meta.json"), os.path.join(st, "profile"),
                     os.path.join(st, "automations"), os.path.join(st, "budget.json"), os.path.join(st, "PANIC"),
                     os.path.join(st, "pause-stamp.json")):
            self.assertIn(path, denied)

    def test_another_projects_settings_are_denied_too(self):
        from sampo import core as c
        other = os.path.join(c.projects_dir(), "other-0000aa")
        os.makedirs(other, exist_ok=True)
        _, argv = _unattended_worker(self)
        denied = json.loads(argv[argv.index("--settings") + 1])["sandbox"]["filesystem"]["denyWrite"]
        self.assertIn(os.path.join(other, "meta.json"), denied)
        self.assertIn(os.path.join(other, "risk_off.json"), denied)


class RouterHostIsLocal(ForemanTestCase):
    """T-12934 review (intent): ANTHROPIC_BASE_URL opens its host to a sandboxed worker only when it is local: a
    loopback, private or link-local address, localhost or a dotless LAN name; a public endpoint is not."""

    def test_only_a_local_router_host_joins_the_allowed_network(self):
        from sampo import serve
        for host in ("127.0.0.1", "192.168.0.20", "10.0.0.5", "localhost", "jarvis", "[::1]", "box.lan",
                     "100.100.1.2", "100.64.0.1"):  # T-12934 review (edge): a Tailscale or CGNAT router is local
            self.assertTrue(serve._local_host(host), host)
        # a .ts.net name is not local: Tailscale Funnel publishes such names to the public internet (adversary review)
        for host in ("openrouter.ai", "api.example.com", "8.8.8.8", "100.128.0.1",
                     "box.tail1234.ts.net", "box.ts.net.example.com",
                     "[::ffff:8.8.8.8]", "::ffff:8.8.8.8",
                     # T-14387 (adversary review): link-local and the cloud metadata set are not local; a dot-free
                     # integer, hex or octal IPv4 literal is parsed as the address it names, never read as a name
                     "169.254.169.254", "[fe80::1]", "fd00:ec2::254", "100.100.100.200", "168.63.129.16",
                     "134744072", "0x08080808", "010.010.010.010", "", "1abc", "fe80::1%eth0",
                     "metadata", "instance-data", "metadata.google.internal"):  # cloud metadata aliases, dotless too
            self.assertFalse(serve._local_host(host), host)
        for host in ("127.0.0.1", "[::1]", "localhost", "2130706433", "0x7f000001", "0177.0.0.1", "192.168.1.5",
                     "10.0.0.7", "lan-box"):  # loopback and private LAN stay local, whatever the spelling
            self.assertTrue(serve._local_host(host), host)

    def test_a_non_ascii_dot_or_digit_spelling_is_judged_as_the_address_it_is(self):
        # T-14387 adversary review: an ideographic full stop or a fullwidth digit is a dot or digit to the URL's IDNA
        # host (models._link_local folds them the same way); a dot-free spelling of the metadata address is not local
        from sampo import serve
        for host in ("169。254。169。254", "１６９.254.169.254", "169.254。169.254"):
            self.assertFalse(serve._local_host(host), host)
        self.assertTrue(serve._local_host("192。168。1。5"))

    def test_a_lan_name_that_resolves_to_the_metadata_address_is_not_local(self):
        # T-14387 adversary review: a dot-free or LAN-suffixed name is local only when it does not resolve to the
        # metadata set; the resolver is stubbed here (an alias that answers with 169.254.169.254)
        from sampo import serve
        answer = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("169.254.169.254", 0))]
        with mock.patch("socket.getaddrinfo", return_value=answer):
            self.assertFalse(serve._local_host("cloudmeta-t14387"))
            self.assertFalse(serve._local_host("cloudmeta-t14387.lan"))
        _, argv = _unattended_worker(self, env={"ANTHROPIC_BASE_URL": "https://openrouter.ai/api"})
        cfg = json.loads(argv[argv.index("--settings") + 1])["sandbox"]
        self.assertNotIn("openrouter.ai", cfg["network"]["allowedDomains"])


class SettingReadOnce(ForemanTestCase):
    """T-12934 review (edge): the project's sandbox setting is read once per run process, so `sampo sandbox off` typed
    elsewhere mid-run does not open the next worker."""

    def test_a_setting_changed_mid_run_does_not_reach_the_next_worker(self):
        import argparse
        from sampo import core as c, serve
        self.fm("init")
        p = c.find_project(self.repo)
        args = argparse.Namespace(sandbox=False, no_sandbox=False, unattended=True)
        self.assertTrue(serve._sandbox_asked(p, args))
        c.update_meta(p, sandbox={"on": False})
        self.assertTrue(serve._sandbox_asked(p, args), "the run keeps the setting it started with")


class RouterKeepsSandbox(ForemanTestCase):
    """T-12934 AC6: a worker on the local model router (ANTHROPIC_BASE_URL on 127.0.0.1:8792, or a LAN model) keeps the
    sandbox, with the router's host in its allowed network; only --no-sandbox leaves a worker unsandboxed."""

    def test_a_worker_on_the_loopback_router_keeps_the_sandbox_with_the_router_allowed(self):
        from sampo import core as c
        p, argv = _unattended_worker(self, env={"ANTHROPIC_BASE_URL": "http://127.0.0.1:8792"})
        self.assertIn("--settings", argv)
        cfg = json.loads(argv[argv.index("--settings") + 1])["sandbox"]
        self.assertTrue(cfg["enabled"])
        self.assertIn("127.0.0.1", cfg["network"]["allowedDomains"])
        self.assertEqual(list(c.ledger_events(p, kinds=["sandbox_off"])), [])

    def test_a_worker_on_a_lan_model_router_keeps_the_sandbox_with_its_host_allowed(self):
        p, argv = _unattended_worker(self, env={"ANTHROPIC_BASE_URL": "http://192.168.0.20:8080"})
        cfg = json.loads(argv[argv.index("--settings") + 1])["sandbox"]
        self.assertIn("192.168.0.20", cfg["network"]["allowedDomains"])


@unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
class WorktreeListFailsClosed(ForemanTestCase):
    """T-12934 review (edge, adversary): c._git answers "" when git fails or times out. An empty worktree list would leave
    the other lanes unlisted, so no deny is made for them: the worker is refused instead. The main checkout's
    config.worktree (git's per-worktree config in the common dir) is denied too: a worker's write there is read by the
    user's own git outside the sandbox."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_git_that_cannot_list_the_worktrees_refuses_the_worker(self):
        from sampo import core as c, serve
        real = c._git

        def no_list(root, *args, **kw):
            return "" if args[:2] == ("worktree", "list") else real(root, *args, **kw)
        p = c.find_project(self.repo)
        git_dir = real(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        with mock.patch.object(c, "_git", no_list), self.assertRaises(c.PolicyError):
            serve._sandbox_denied(p, git_dir, p.root)

    def test_the_common_config_worktree_is_denied(self):
        from sampo import core as c, serve
        p = c.find_project(self.repo)
        git_dir = c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        self.assertIn(os.path.join(git_dir, "config.worktree"), serve._sandbox_denied(p, git_dir, p.root))

    def test_the_instruction_versions_folder_is_denied_to_a_worker(self):  # K04 review: a worker cannot forge a version
        from sampo import core as c, serve
        p = c.find_project(self.repo)
        git_dir = c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        folder = os.path.join(c.state_dir(), "instructions")
        self.assertIn(folder, serve._sandbox_denied(p, git_dir, p.root))
        self.assertTrue(os.path.isdir(folder), "made first, so the deny binds")


class WorkerSandboxed(ForemanTestCase):
    """T-12934 criterion 1: under the sandbox a worker's Bash writes its lane worktree and is refused outside it."""

    def test_a_sandboxed_worker_writes_its_lane_and_not_outside_it(self):
        lane = os.path.join(self.tmp, "lane")
        out = os.path.join(self.tmp, "outside")
        os.makedirs(lane)
        os.makedirs(out)
        r = sb.run(["sh", "-c", f"echo a > {lane}/in.txt; echo b > {out}/x.txt"], root=lane,
                   capture_output=True, text=True, timeout=60)
        self.assertTrue(os.path.exists(os.path.join(lane, "in.txt")), r.stderr)
        self.assertFalse(os.path.exists(os.path.join(out, "x.txt")), "the write outside the lane must be refused")

    def test_a_sandboxed_worker_cannot_write_a_probe_in_home(self):
        # T-12934 done-when: a probe write to ~/sandbox-probe from inside the worker fails. The home is a temp folder
        # (never the user's real one), given to the job as its home, so it is read-only there. A plain write to the same
        # folder outside the sandbox must succeed first: the refusal below can only be the sandbox's.
        lane = os.path.join(self.tmp, "lane")
        home = os.path.join(self.tmp, "home")
        os.makedirs(lane)
        os.makedirs(home)
        control = os.path.join(home, "control")
        probe = os.path.join(home, "sandbox-probe")
        subprocess.run(["sh", "-c", f"echo ok > {control}"], check=True)
        self.assertTrue(os.path.exists(control), "the control write outside the sandbox must work")
        r = sb.run(["sh", "-c", f"echo b > {probe}"], root=lane, home=home, capture_output=True, text=True, timeout=60)
        self.assertNotEqual(r.returncode, 0, f"the probe write must fail: {r.stderr}")
        self.assertFalse(os.path.exists(probe), f"a probe write in home must be refused: {r.stderr}")

    def test_the_worker_policy_it_is_started_with_is_sandboxed_fail_closed_and_writes_its_checkout(self):
        # the --settings policy the worker is launched with; no claude runs here, only its argv is built
        _, argv = _unattended_worker(self)
        cfg = json.loads(argv[argv.index("--settings") + 1])["sandbox"]
        self.assertTrue(cfg["enabled"])
        self.assertTrue(cfg["failIfUnavailable"], "a host without a working sandbox refuses the worker, never runs it bare")
        self.assertFalse(cfg["allowUnsandboxedCommands"], "a worker's Bash never runs outside the sandbox")
        self.assertIn(os.path.realpath(self.repo), cfg["filesystem"]["allowWrite"])


@unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
class WorkerVerbsUnderTheOsSandbox(ForemanTestCase):
    """T-12934 review (intent): the real OS refusals, not mocks: a worker in the job tier (bwrap, the same mechanism as
    Claude Code's sandbox on Linux) runs the real sampo CLI. State is read-only there unless named, so `sandbox off` is
    refused by the kernel, not by a mocked errno; with the state named writable its task verbs work, and the router is
    reachable only on its own port. ponytail: the job tier stands in for Claude Code's sandbox (no claude runs here)."""

    def _job(self, *args, writes=()):
        import helpers
        env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH" and not k.startswith("FORKCLI")}
        # Use the private runtime mount that the real job creates. An arbitrary
        # unittest parent directory can be read-only with no slot files yet.
        env.update(FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1", XDG_RUNTIME_DIR=f"/run/user/{os.getuid()}")
        return sb.run([sys.executable, helpers.FM, *args], root=self.repo, writes=writes, env=env,
                      capture_output=True, text=True, timeout=120)

    def test_sandbox_off_from_inside_is_refused_by_the_read_only_state(self):
        from sampo import core as c
        self.fm("init")
        self.fm("sandbox", "on")  # the control: from outside the job the setting is written
        meta = os.path.join(c.find_project(self.repo).dir, "meta.json")
        with open(meta, "rb") as f:
            before = f.read()
        r = self._job("sandbox", "off")
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(meta, "rb") as f:
            self.assertEqual(f.read(), before, "the worker's write to meta.json must not land")
        self.assertTrue(c.read_meta(c.find_project(self.repo))["sandbox"]["on"])

    def test_task_verbs_work_inside_with_the_state_named_writable(self):
        from sampo import core as c
        self.fm("init")
        r = self._job("task", "new", "probe", "--type", "FIX", "--tier", "S", "--ac", "works", "--step", "fix it",
                      "--json", writes=[self.home])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        tid = json.loads(r.stdout)["id"]
        self.assertTrue(c.find_brief(c.find_project(self.repo), tid), "the task a worker made is in the state")

    def test_a_lane_commits_inside_its_own_worktree_with_its_git_folder_writable(self):
        # T-12934 review (adversary, coordinator): the lane's worker writes its own worktree and the git dir (its commits
        # land there); a commit in its own worktree must still work under that write set
        from sampo import core as c
        self.fm("init")
        lane = os.path.join(self.repo, ".claude", "worktrees", "T-1")
        os.makedirs(os.path.dirname(lane))
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "--detach", lane], check=True, capture_output=True)
        git_dir = c._git(self.repo, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        r = sb.run(["sh", "-c", "git -c user.name=w -c user.email=w@w commit -q --allow-empty -m lane-probe"],
                   root=lane, writes=[lane, git_dir], env={"PATH": os.environ["PATH"]}, capture_output=True,
                   text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(c._git(lane, "log", "-1", "--format=%s").strip(), "lane-probe")

    def test_worker_snapshot_matches_the_host_for_missing_and_present_metadata(self):
        from pathlib import Path
        from sampo import core as c

        def snapshot():
            # The same Git operation as a close, including tracked changes and new files.
            code = ("import sys; sys.path.insert(0, sys.argv[1]); from sampo import core; "
                    "print(core.worktree_tree(sys.argv[2]))")
            lib = os.path.dirname(os.path.dirname(os.path.abspath(c.__file__)))
            result = sb.run([sys.executable, "-c", code, lib, self.repo], root=self.repo,
                            capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)
            host = c.worktree_tree(self.repo)
            self.assertTrue(host)
            self.assertEqual(result.stdout.strip(), host)
            return host

        root = Path(self.repo)
        before = snapshot()
        (root / "ordinary.txt").write_text("new content\n")
        changed = snapshot()
        self.assertNotEqual(changed, before)
        self.assertFalse((root / ".envrc").exists())
        self.assertFalse((root / ".mcp.json").exists())
        (root / ".mcp.json").write_text("{}\n")
        self.assertNotEqual(snapshot(), changed)
        self.assertEqual((root / ".mcp.json").read_text(), "{}\n")

    def test_a_sandboxed_worker_records_evidence_and_closes_its_task(self):
        # T-12934 review (intent): the criterion's close and evidence verbs run inside the job, not only `task new`
        from sampo import core as c
        self.fm("init")
        r = self._job("task", "new", "close me", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                      "--step", "fix it", "--json", writes=[self.home])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        tid = json.loads(r.stdout)["id"]
        r = self._job("task", "evidence", tid, "--ac", "1", "--run", "true", writes=[self.home])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = self._job("task", "set", tid, "--section", "Regression test", "--text", "none: a probe of the verbs, no code",
                      writes=[self.home])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = self._job("task", "finish", tid, "--run", "true", "--audit", "self: the probe's own checks",
                      "--result", "pass", "--lens", "adversary: the sandbox held (probe)", writes=[self.home])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).status, "done")

    def test_the_router_is_reachable_on_its_port_and_no_other_port_of_its_host(self):
        router, close = server()
        other, close_other = server()
        self.addCleanup(close)
        self.addCleanup(close_other)
        root = os.path.join(self.tmp, "proj")
        os.makedirs(root)
        with open(os.path.join(root, "c.py"), "w") as f:
            f.write(CONNECT)

        def via(port):
            return sb.run([sys.executable, "c.py", f"127.0.0.1:{port}"], root=root, net="allow",
                          allow=[f"127.0.0.1:{router}"], capture_output=True, text=True, timeout=60)
        self.assertEqual(via(router).stdout.split()[-1], "hi")
        self.assertIn("403", via(other).stdout)


class ShowSetting(ForemanTestCase):  # T-12934: `sandbox show --json` says the project's setting: null, true or false
    def setUp(self):
        super().setUp()
        self.fm("init")

    def shown(self):
        return json.loads(self.fm("sandbox", "show", "--json").stdout)["on"]

    def test_no_setting_shows_null(self):
        self.assertIsNone(self.shown())

    def test_on_shows_true_and_off_shows_false(self):
        self.fm("sandbox", "on")
        self.assertIs(self.shown(), True)
        self.fm("sandbox", "off")
        self.assertIs(self.shown(), False)


class JobTierNeverBare(unittest.TestCase):  # T-6630, T-11748: a job tool command is refused without a sandbox, never run bare
    def stub(self, root):
        """The Run attributes run_job reads, on a plain object (run_job is called unbound)."""
        from types import SimpleNamespace
        return SimpleNamespace(root=root, cap=4096, env=lambda: {"PATH": os.environ.get("PATH", "")},
                               job_writes=lambda got: [], job_allow=lambda: [])

    def test_no_bwrap_refuses_the_command_and_runs_nothing(self):
        from sampo import smith
        with mock.patch.object(sb, "available", return_value=(False, "no bwrap on PATH")), \
                mock.patch.object(smith, "worker_confinement", return_value=(["/tmp"], "confined")), \
                mock.patch.object(smith, "run_bounded") as bounded:
            code, out = smith.Run.run_job(self.stub(os.getcwd()), "echo hi")
        bounded.assert_not_called()
        self.assertEqual(code, 126)
        self.assertIn("did not run", out)

    def test_no_landlock_wall_refuses_even_with_bwrap(self):  # FOREMAN_CONFINE=0 does not turn the job tier off
        from sampo import smith
        with mock.patch.object(sb, "available", return_value=(True, "bwrap 0.9")), \
                mock.patch.object(smith, "worker_confinement", return_value=(None, "worker unconfined: FOREMAN_CONFINE=0")), \
                mock.patch.object(smith, "run_bounded") as bounded:
            code, out = smith.Run.run_job(self.stub(os.getcwd()), "echo hi")
        bounded.assert_not_called()
        self.assertEqual(code, 126)
        self.assertIn("FOREMAN_CONFINE=0", out)

    def test_a_link_an_earlier_command_left_where_the_walls_stand_refuses_the_next(self):  # EDGES3
        from sampo import smith
        with tempfile.TemporaryDirectory() as root, mock.patch.object(sb, "available", return_value=(True, "bwrap 0.9")), \
                mock.patch.object(smith, "worker_confinement", return_value=([root], "confined")), \
                mock.patch.object(smith, "run_bounded") as bounded:
            os.symlink("/etc/hostname", os.path.join(root, ".envrc"))
            code, out = smith.Run.run_job(self.stub(root), "echo hi")
        bounded.assert_not_called()
        self.assertEqual(code, 126)
        self.assertIn(".envrc is a link", out)

    def test_home_tool_folder_grants_leave_orders_out(self):  # T-14216 (T-11575): no tool folder is granted whole
        orders = (".gradle/init.d/x.gradle", ".gradle/init.gradle", ".gradle/init.gradle.kts", ".gradle/gradle.properties",
                  ".m2/settings.xml", ".m2/toolchains.xml", ".m2/extensions.xml",
                  ".m2/wrapper/dists/apache-maven-3/abc/bin/mvn", ".cache/zsh/zcompdump", ".cache/uv.toml",
                  ".cache/huggingface/hub", ".claude.json")
        plain = (".gradle/caches/x.jar", ".m2/repository/a/a.jar", ".cache/pip/x", ".npm/_cacache/x")
        with tempfile.TemporaryDirectory() as home:
            home = os.path.realpath(home)
            for x in (*orders, *plain):
                os.makedirs(os.path.dirname(os.path.join(home, x)), exist_ok=True)
                with open(os.path.join(home, x), "w") as f:
                    f.write("x")
            os.makedirs(os.path.join(home, ".m2/wrapper/dists/apache-maven-4/def"))  # a download that broke off
            orders += (".m2/wrapper/dists/apache-maven-4/def/bin",)
            asked = [os.path.join(home, x) for x in (".gradle", ".m2", ".cache", ".npm", ".claude.json")]
            _, writes = sb._job_grants(asked, home)
            fixed = [x.rstrip("/") for x in (*sb.JOB_ORDERS, *sb.JOB_SECRETS) if "*" not in x]  # there or not
            for x in (*orders, *fixed):
                self.assertEqual([w for w in writes if sb._under(os.path.join(home, x), w)], [], x)
            for x in plain:
                self.assertTrue(any(sb._under(os.path.join(home, x), w) for w in writes), x)

    def test_a_jobs_network_is_the_allowlist_and_the_endpoint_of_a_model_on_this_machine_only(self):  # T-3233
        import contextlib
        from types import SimpleNamespace
        from sampo import smith
        for url, reach in (("http://127.0.0.1:8080/v1", ["pypi.org", "127.0.0.1:8080"]), ("https://api.example.com/v1", ["pypi.org"])):
            run = self.stub(os.getcwd())
            run.sensitive = False
            smith.Run.offsite_ok(run, None, {"name": "m", "base_url": url})
            run.job_domains = ["pypi.org"]
            run.job_allow = lambda run=run: smith.Run.job_allow(run)
            seen = []

            @contextlib.contextmanager
            def job(cmd, root, **kw):
                seen.append(kw["allow"])
                yield SimpleNamespace(line=cmd, env={}, net=[], fds=())
            with mock.patch.object(sb, "available", return_value=(True, "bwrap 0.9")), \
                    mock.patch.object(smith, "worker_confinement", return_value=(["/tmp"], "confined")), \
                    mock.patch.object(sb, "shell_job", job), \
                    mock.patch.object(smith, "run_bounded", return_value=(0, "ok")):
                self.assertEqual(smith.Run.run_job(run, "echo hi"), (0, "ok"))
            self.assertEqual(seen, [reach], url)

    def test_shell_job_without_bwrap_raises_unavailable(self):
        with mock.patch.object(sb, "available", return_value=(False, "no bwrap")):
            with self.assertRaises(sb.Unavailable):
                with sb.shell_job("echo hi", os.getcwd(), confine=[os.getcwd()]):
                    pass

    def test_a_confined_job_runs_its_command_inside_bwrap_and_landlock(self):
        import subprocess
        import tempfile
        from sampo import landlock
        if not sb.available()[0] or not landlock.available()[0]:
            self.skipTest("bwrap or Landlock is not here")
        with tempfile.TemporaryDirectory() as root:
            with sb.shell_job("echo inside-the-job; touch made.txt", root, confine=[root]) as job:
                r = subprocess.run(["/bin/sh", "-c", job.line], capture_output=True, text=True, env=job.env, timeout=60)
            self.assertEqual((r.returncode, r.stdout.strip()), (0, "inside-the-job"), r.stderr)
            self.assertTrue(os.path.exists(os.path.join(root, "made.txt")))  # its own tree is writable
            # Landlock's own wall, not bwrap's: the home is bound read-only, but no grant names this folder, so a read fails
            home = os.path.expanduser("~")
            if os.path.isdir(home):
                with tempfile.TemporaryDirectory(dir=home) as hidden:
                    with open(os.path.join(hidden, "note.txt"), "w") as f:
                        f.write("not granted\n")
                    with sb.shell_job(f"cat '{os.path.join(hidden, 'note.txt')}'", root, confine=[root]) as job:
                        r = subprocess.run(["/bin/sh", "-c", job.line], capture_output=True, text=True, env=job.env,
                                           timeout=60)
                    self.assertNotEqual(r.returncode, 0)
                    self.assertNotIn("not granted", r.stdout)

    def no_orders(self, there, missing=(), plain=(), project=None):
        """A real job in a home of its own, with the write grants a worker has (landlock's lists). there: files a later run takes
        orders from; the job tries to change, remove and replace each. missing: places it tries to make. plain: cache files it
        writes. Afterwards the first are as they were, the second are not there and the third are."""
        import subprocess
        import tempfile
        from sampo import landlock
        if not sb.available()[0] or not landlock.available()[0]:
            self.skipTest("bwrap or Landlock is not here")
        with tempfile.TemporaryDirectory(dir=os.path.expanduser("~")) as top:  # not /tmp: a job has its own
            home = os.path.join(os.path.realpath(top), "home")
            root = os.path.join(home, project) if project else os.path.join(os.path.realpath(top), "project")
            grants = [os.path.join(home, x) for x in (*landlock._HOME_WRITABLE, *(os.path.join(".claude", n) for n in landlock._CLAUDE_WRITABLE))]
            for d in (root, *(g for g in grants if not g.endswith((".json", ".jsonl")))):
                os.makedirs(d, exist_ok=True)
            for x in there:
                os.makedirs(os.path.dirname(os.path.join(home, x)), exist_ok=True)
                with open(os.path.join(home, x), "w") as f:
                    f.write("the user's")
            for x in plain:  # the tool ran before: its cache folder is there
                os.makedirs(os.path.dirname(os.path.join(home, x)), exist_ok=True)
            tries = ["exec 2>/dev/null", f"cd {home}"]
            for x in there:
                folder = os.path.dirname(x)
                tries += [f"echo planted > {x}", f"echo planted > {folder}/new-beside", f"rm -f {x}", f"mv {x} {x}.old",
                          f"mv {folder} {folder}.old && mkdir {folder} && echo planted > {x}", f"echo planted > {root}/p; mv -f {root}/p {x}"]
            tries += [f"mkdir -p {os.path.dirname(x)}; echo planted > {x}" for x in missing]
            tries += [f"mkdir -p {os.path.dirname(x)}; echo cached > {x}" for x in plain] + ["echo ran"]
            with sb.shell_job("\n".join(tries), root, writes=[root, *filter(os.path.isdir, grants)], home=home,
                              confine=[root, "/dev/null", *grants]) as job:
                r = subprocess.run(["/bin/sh", "-c", job.line], capture_output=True, text=True, env=job.env, timeout=60)
            self.assertEqual((r.returncode, r.stdout), (0, "ran\n"), r.stderr)
            for x in there:
                with self.subTest(order=x):
                    self.assertTrue(os.path.isfile(os.path.join(home, x)))
                    with open(os.path.join(home, x)) as f:
                        self.assertEqual(f.read(), "the user's")
            for x in missing:
                with self.subTest(made=x):
                    self.assertFalse(os.path.lexists(os.path.join(home, x)))
            for x in plain:
                with self.subTest(cache=x):
                    self.assertTrue(os.path.isfile(os.path.join(home, x)))

    def test_no_orders_gradle(self):  # T-14216: a build outside runs what these say
        self.no_orders([".gradle/init.d/mine.gradle", ".gradle/gradle.properties"], [".gradle/init.gradle", ".gradle/init.gradle.kts"],
                       [".gradle/caches/modules-2/x.jar"])
        self.no_orders([], [".gradle/init.d/x.gradle", ".gradle/gradle.properties"])

    def test_no_orders_cargo(self):
        self.no_orders([".cargo/config.toml", ".cargo/env"], [".cargo/config", ".cargo/bin/cargo", ".cache/.cargo/config.toml"],
                       [".cargo/registry/cache/x.crate", ".cargo/git/db/x"])

    def test_no_orders_pip_npm_and_uv(self):
        self.no_orders([".npmrc", ".config/pip/pip.conf", ".config/uv/uv.toml", ".local/share/pnpm/pnpm"],
                       [".pip/pip.conf", ".config/npm/npmrc", ".local/share/pnpm/serve", ".cache/uv.toml"],
                       [".npm/_cacache/x", ".cache/pip/x", ".cache/uv/x", ".local/share/pnpm/store/v10/x"])

    def test_no_orders_git(self):
        self.no_orders([".gitconfig", ".config/git/hooks/post-commit", ".cache/pre-commit/repo1/hook"],
                       [".config/git/config", ".cache/.git/config", ".cache/pre-commit/repo2/hook"])

    def test_no_orders_shell_start_files(self):
        self.no_orders([".bashrc", ".cache/p10k-instant-prompt-me.zsh", ".cache/zsh/zcompdump", ".cache/fish/generated_completions/x.fish",
                        ".cache/zsh4humans/v5/zsh4humans/main.zsh", ".cache/oh-my-posh/init.1.zsh", ".cache/wal/colors.sh",
                        ".claude/plans/one.md", ".claude/file-history/s/a", ".cache/claude-ops/night/run.sh",
                        ".claude/shell-snapshots/snapshot.sh", ".claude/session-env/one/hook.sh", ".claude/projects/p/memory/MEMORY.md"],
                       [".zshrc", ".config/fish/config.fish", ".cache/p10k-dump-me.zsh", ".claude/shell-snapshots/new.sh"])

    def test_no_orders_compiler_wrappers(self):
        gradle = ".gradle/wrapper/dists/gradle-9-bin/abc"
        self.no_orders([".cache/ccache/ccache.conf", f"{gradle}/gradle-9/bin/gradle", ".cache/node/corepack/v1/yarn/yarn.js"],
                       [".gradle/wrapper/dists/gradle-10-bin/abc/gradle-10/bin/gradle"], [".cache/ccache/a/x", ".cache/sccache/x"])
        self.no_orders([], [".cache/ccache/ccache.conf", f"{gradle}/gradle-9/bin/gradle"], [".cache/ccache/f/x"])
        self.no_orders([f"{gradle}/gradle-9-bin.zip.part"], [f"{gradle}/gradle-9/bin/gradle"])  # a download that broke off

    def test_no_orders_a_project_inside_such_a_place_is_still_the_jobs_own(self):  # a lane under ~/.cache/claude-ops
        self.no_orders([".cache/claude-ops/night/run.sh"], [".cache/claude-ops/new.sh"], [".cache/claude-ops/w/lane/made.txt", ".cache/pip/x"],
                       project=".cache/claude-ops/w/lane")

    def test_no_orders_a_place_that_is_a_link_is_not_pointed_elsewhere(self):
        with tempfile.TemporaryDirectory() as home:
            home = os.path.realpath(home)
            for d in (".gradle/caches", ".cache/dots"):
                os.makedirs(os.path.join(home, d))
            with open(os.path.join(home, ".cache", "dots", "gradle.properties"), "w") as f:
                f.write("x")
            os.symlink(os.path.join(home, ".cache", "dots", "gradle.properties"), os.path.join(home, ".gradle", "gradle.properties"))
            _, writes = sb._job_grants([os.path.join(home, ".gradle"), os.path.join(home, ".cache")], home)
            self.assertEqual(writes, [os.path.join(home, ".gradle", "caches")])

    def test_ports_are_a_connect_rule_only_where_landlock_has_abi_4(self):
        from sampo import landlock
        ok, why = landlock.available()
        if not ok:
            self.skipTest(f"no Landlock here: {why}")
        os.close(landlock.prepare_jail([], [], ports=(3128,)))  # the relay port: a rule, not an error (an fd comes back)


class GitView(unittest.TestCase):
    """What a job reads of the git config: an allow-list, so a key nobody thought of is not shown."""

    def test_a_url_keeps_its_place_and_loses_its_secrets(self):
        for url, plain in (("https://me:tok3n@host.example/a/b.git?key=tok3n#tok3n", "https://host.example/a/b.git"),
                           ("https://tok3n@host.example/a.git", "https://host.example/a.git"),
                           ("https://a@b:tok3n@host.example/a.git", "https://host.example/a.git"),
                           ("ssh://git@host.example:22/a.git", "ssh://host.example:22/a.git"),
                           ("git@host.example:a/b.git", "host.example:a/b.git"), ("../sib@x/repo", "../sib@x/repo"),
                           ("/srv/repo.git", "/srv/repo.git"), ("ext::sh -c tok3n", ""), ("https://h/a\nb", "")):
            self.assertEqual(sb._plain_url(url), plain, url)

    def test_only_named_keys_are_shown(self):
        for key in ("credential.helper", "credential.https://h.username", "include.path", "includeif.gitdir:/x.path",
                    "url.https://tok3n@h/.insteadof", "http.extraheader", "http.https://h/.extraheader", "core.hookspath",
                    "core.fsmonitor", "core.sshcommand", "core.askpass", "core.pager", "core.worktree",
                    "core.attributesfile", "filter.lfs.smudge", "diff.x.textconv", "diff.external", "merge.x.driver",
                    "gpg.program", "alias.x", "remote.origin.proxy", "remote.https://tok3n@h/.url", "remote.origin.token",
                    "extensions.worktreeconfig", "user.signingkey", "sendemail.smtppass", "branch.main.description"):
            self.assertIsNone(sb._config_shown(key, "tok3n"), key)
        self.assertEqual(sb._config_shown("branch.main.remote", "https://tok3n@h/a.git"), "https://h/a.git")
        self.assertEqual(sb._config_shown("extensions.objectformat", "sha256"), "sha256")
        self.assertIsNone(sb._config_shown("extensions.sometool", "tok3n"))
        self.assertEqual(sb._config_shown("extensions.partialclone", "https://tok3n@h/a.git"), "https://h/a.git")

    def test_a_config_in_odd_spellings_is_read_as_git_reads_it(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "config")
            with open(path, "w") as f:
                f.write('[CORE]\n\tHooksPath = /tok3n\n\tFileMode\n\tfsMonitor = "echo \\\n tok3n"\n[Credential "https://h"]\n'
                        '\tUserName = tok3n\n[includeIf "gitdir:/"]\n\tpath = tok3n\n[Remote "O"] URL = https://\\\nme:tok3n@h/a.git ; tok3n\n'
                        '[include]\n\tpath = extra\n[Url "https://tok3n@h/"]\n\tInsteadOf = x\n[extensions]\n\tworktreeConfig = true\n')
            with open(os.path.join(d, "extra"), "w") as f:
                f.write("[user]\n\tname = tok3n\n")
            clean = os.path.join(d, "clean")
            with open(clean, "w") as f:
                f.write(sb.clean_config(path))
            got = subprocess.run(["git", "config", "--file", clean, "--list"], capture_output=True, text=True, check=True).stdout
        self.assertEqual(got, "core.filemode=true\nremote.O.url=https://h/a.git\n")


@unittest.skipUnless(OK, f"no job sandbox here: {WHY}")
class GitInJob(ForemanTestCase):
    """In a linked worktree a job's git reads the shared git folder and changes nothing in it. The run's own path is used:
    smith's run_job with the real confinement, on a repository whose config and folders hold what must stay outside."""

    def setUp(self):
        super().setUp()
        from sampo import landlock
        if not landlock.available()[0]:
            self.skipTest("no Landlock here")
        self.tree, self.other = self.repo + "-lane", self.repo + "-other"
        self.git(self.repo, "worktree", "add", "-q", "-b", "lane", self.tree)
        self.git(self.repo, "worktree", "add", "-q", "-b", "other", self.other)
        self.common = os.path.join(os.path.realpath(self.repo), ".git")
        for key, value in (("remote.origin.url", "https://me:tok3n@host.example/a.git"), ("credential.helper", "!echo tok3n"),
                           ("url.https://tok3n@host.example/.insteadOf", "gh:"), ("http.extraHeader", "Auth: tok3n"),
                           ("core.hooksPath", "/tok3n"), ("core.fsmonitor", "echo tok3n"), ("include.path", "tok3n.inc"),
                           ("filter.x.clean", "echo tok3n"), ('branch.a"b\\c.merge', "refs/heads/m")):
            self.git(self.repo, "config", key, value)
        for name in ("hooks/post-commit", "logs/note", "COMMIT_EDITMSG", "tool-secret"):
            os.makedirs(os.path.dirname(os.path.join(self.common, name)), exist_ok=True)
            with open(os.path.join(self.common, name), "w") as f:
                f.write("tok3n\n")

    def git(self, where, *args):
        return subprocess.run(["git", "-C", where, *args], check=True, capture_output=True, text=True).stdout

    def job(self, cmd, root=None):
        from types import SimpleNamespace
        from sampo import smith
        run = SimpleNamespace(root=root or self.tree, cap=65536, env=lambda: dict(os.environ), job_allow=lambda: [])
        run.job_writes = lambda got: smith.Run.job_writes(run, got)
        return smith.Run.run_job(run, cmd)

    def everything(self):
        out = {}
        for d, _, files in os.walk(self.common):
            if d.startswith(os.path.join(self.common, "worktrees")):
                continue
            out[d] = None
            for x in files:
                with open(os.path.join(d, x), "rb") as f:
                    out[os.path.join(d, x)] = f.read()
        return out

    def test_the_reading_commands_answer_as_they_do_outside(self):
        with open(os.path.join(self.tree, "new.txt"), "w") as f:
            f.write("x\n")
        for args in (("status", "--porcelain"), ("log", "--format=%H %s"), ("branch", "--format=%(refname)"),
                     ("diff", "HEAD"), ("rev-parse", "HEAD^{tree}")):
            code, out = self.job("git " + " ".join(f"'{a}'" for a in args))
            self.assertEqual((code, out), (0, subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", self.tree, *args],
                                                             capture_output=True, text=True).stdout.rstrip()), args)

    def test_the_config_it_reads_holds_no_secret_and_names_no_program(self):
        code, out = self.job("git config --list --local; cat " + os.path.join(self.common, "config"))
        self.assertEqual(code, 0, out)
        self.assertIn("remote.origin.url=https://host.example/a.git", out)
        self.assertIn('branch.a"b\\c.merge=refs/heads/m', out)
        for word in ("tok3n", "credential", "hookspath", "fsmonitor", "include", "filter", "insteadof", "extraheader"):
            self.assertNotIn(word, out.lower())

    def test_what_is_not_named_is_not_there(self):
        code, out = self.job(f"cd {self.common} && find . -maxdepth 2 | sort; cat hooks/* logs/note COMMIT_EDITMSG tool-secret")
        self.assertNotIn("tok3n", out)
        for name in ("./hooks", "./logs", "./COMMIT_EDITMSG", "./index", "./tool-secret", "./worktrees/app-other"):
            self.assertNotIn(name + "\n", out)
        code, out = self.job(f"ls {self.common}/worktrees/app-other {self.common}/worktrees/app-lane/HEAD")
        self.assertNotEqual(code, 0)
        self.assertIn("app-lane/HEAD", out)

    def test_nothing_in_the_shared_folder_can_be_changed_or_locked(self):
        before = self.everything()
        head = self.git(self.repo, "rev-parse", "HEAD").strip()
        for cmd in (f"touch {self.common}/index.lock", f"touch {self.common}/config.lock", f"echo x >> {self.common}/config",
                    f"mkdir {self.common}/hooks", f"mkdir -p {self.common}/worktrees/new", f"rm {self.common}/HEAD",
                    f"echo {head} > {self.common}/refs/heads/planted", "git branch planted", "git tag planted",
                    "git config user.name x", "git update-ref refs/heads/other HEAD~0 && git update-ref -d refs/heads/other",
                    "git pack-refs --all", f"mv {self.common}/refs {self.common}/r", f"umount {self.common}",
                    f"mount -o remount,rw {self.common}"):
            code, out = self.job(cmd)
            self.assertNotEqual(code, 0, f"{cmd}: {out}")
        self.assertEqual(self.everything(), before)

    def test_landlock_alone_grants_the_shown_entries_and_no_more(self):
        with sb.git_view(self.common) as git:
            reads, _ = sb._job_grants([self.tree], None, "/usr/bin", git)
            mine = sorted(os.path.relpath(r, self.common) for r in reads if sb._under(r, self.common))
            self.assertEqual(mine, sorted(x for x in ("HEAD", "config", "info/exclude", "objects", "packed-refs", "refs")
                                          if os.path.lexists(os.path.join(self.common, x))))

    def test_a_repository_inside_a_writable_folder_is_covered_too(self):
        """~/.cache is writable for a job: the shared folder of a repository in there is shown read-only all the same."""
        parent = os.path.dirname(self.common)
        with sb.git_view(self.common) as git, \
                sb.shell_job(f"touch {self.common}/config.lock {self.common}/refs/heads/x; git log -1 --format=tformat:ok", self.tree,
                             writes=[parent, os.path.join(self.common, "worktrees", "app-lane")],
                             confine=[self.tree, parent, "/dev/null"], git=git) as job:
            r = subprocess.run(["/bin/sh", "-c", job.line], capture_output=True, text=True, env=job.env, timeout=60,
                               cwd=self.tree, pass_fds=job.fds)
        self.assertEqual(r.stdout, "ok\n", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.common, "config.lock")))
        self.assertFalse(os.path.exists(os.path.join(self.common, "refs", "heads", "x")))

    def test_a_lane_turn_commits_through_the_view_on_its_own_ref_only(self):
        from sampo import landlock
        tip = self.git(self.tree, "rev-parse", "HEAD").strip()
        lane = landlock.lane_begin(self.tree, ("refs/heads/lane", tip))
        self.assertTrue(lane)
        self.addCleanup(landlock.lane_end, self.tree, lane)
        code, out = self.job("echo x > new.txt && git add new.txt && git -c user.name=t -c user.email=t@t commit -qm built "
                             "&& git log -1 --format=%s && git status --porcelain")
        # after a commit git also drops its merge pseudo-refs, asks for packed-refs.lock and says that it can't: the commit is whole
        said = [x for x in out.splitlines() if "packed-refs.lock" not in x]
        self.assertEqual((code, said), (0, ["built"]), out)
        self.assertFalse(os.path.exists(os.path.join(self.common, "packed-refs.lock")))
        self.assertNotEqual(self.git(self.repo, "rev-parse", landlock.lane_ref(self.tree)).strip(), tip)
        for ref in ("refs/heads/lane", "refs/heads/other", "HEAD"):
            self.assertEqual(self.git(self.repo, "rev-parse", ref).strip(), tip, ref)

    def test_a_worktree_inside_the_shared_folder_runs_its_jobs_with_no_view(self):
        """The bare layout: repo.git/main. The view would hide the tree itself: a job runs there as before, without git."""
        bare = os.path.join(os.path.dirname(self.repo), "repo.git")
        subprocess.run(["git", "clone", "-q", "--bare", self.repo, bare], check=True, capture_output=True)
        inside = os.path.join(bare, "main-tree")
        self.git(bare, "worktree", "add", "-q", "-b", "inside", inside)
        code, out = self.job("echo made > made.txt && cat made.txt", root=inside)
        self.assertEqual((code, out), (0, "made"))
        self.assertTrue(os.path.exists(os.path.join(inside, "made.txt")))
        self.assertNotEqual(self.job("git status", root=inside)[0], 0)

    def test_a_job_leaves_nothing_behind_and_no_file_holds_the_config(self):
        tmp = tempfile.gettempdir()
        before = set(os.listdir(tmp))
        with sb.git_view(self.common) as git, sb.shell_job("true", self.tree, confine=[self.tree], git=git) as job:
            self.assertEqual([x for x in set(os.listdir(tmp)) - before if x.startswith("sampo-git")], [])
            (fd,) = job.fds
        with self.assertRaises(OSError):
            os.fstat(fd)
        self.assertEqual(self.job("git status --porcelain")[0], 0)
        self.assertEqual([x for x in set(os.listdir(tmp)) - before if x.startswith("sampo-git")], [])

    def test_a_linked_entry_or_an_unreadable_config_shows_nothing_through_it(self):
        os.rename(os.path.join(self.common, "refs"), os.path.join(self.common, "refs-real"))
        os.symlink("refs-real", os.path.join(self.common, "refs"))
        with sb.git_view(self.common) as git:
            self.assertNotIn(os.path.join(self.common, "refs"), [dst for _, dst in git[1]])
        with open(os.path.join(self.common, "config"), "w") as f:
            f.write("[broken\n")
        with sb.git_view(self.common) as git:
            self.assertIsNone(git)


if __name__ == "__main__":
    unittest.main()
