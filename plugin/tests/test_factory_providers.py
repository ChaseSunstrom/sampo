"""Sampo Factory providers (T-10512): one provider of each kind per org, its key write-only in a 0600 file outside the
database, no response, audit row, database row or log line ever shows the key, and a health probe against a stand-in
server."""
import ast
import functools
import http.server
import json
import logging
import os
import shutil
import socket
import sqlite3
import ssl
import stat
import tempfile
import threading
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase, busy_factor  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import providers as pv
from sampo.factory import store as st

KEY = "fixture-key-value-0001"
LOCAL_BASE = "http://127.0.0.1:1"  # storage tests only, never contacted
KINDS = ["anthropic", "openai", "openrouter", "litellm", "ollama", "llamacpp", "vllm", "compatible"]


class StandIn(http.server.ThreadingHTTPServer):
    """A local stand-in for a provider: records each request and answers with `status`. A refusal echoes the key
    back in its body, the way some servers do, so the probe must redact it. With `location` set it redirects."""

    def __init__(self):
        self.seen = []
        self.status = 200
        self.location = None
        super().__init__(("127.0.0.1", 0), _Handler)

    @property
    def base(self):
        return "http://127.0.0.1:%d" % self.server_address[1]


class _Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.server.seen.append((self.path, {k.lower(): v for k, v in self.headers.items()}))
        if self.server.location:
            self.send_response(302)
            self.send_header("Location", self.server.location)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.server.status == 200:
            body = json.dumps({"data": []}).encode()
        else:
            body = ("bad key " + KEY).encode()
        self.send_response(self.server.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class FakeActor:
    member_id = "m-owner"
    scopes = frozenset({"orgs:read", "providers:write"})

    def can(self, scope, org_id=None):
        return True


class FakeCtx:
    """What an API route handler gets: the store, the actor and the factory's volume root."""

    def __init__(self, store, root):
        self.store = store
        self.root = root
        self.actor = FakeActor()


class FactoryProviders(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-providers-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = os.path.join(self.tmp, "data")
        os.makedirs(self.root)
        self.db = os.path.join(self.root, "factory.db")
        self.set_config(probe_loopback=True)  # the stand-in server is on loopback: a hub tells what it answers only when told to
        self.store = st.Store(self.db)
        self.addCleanup(self.store.close)
        self.ctx = FakeCtx(self.store, self.root)
        fresh = mock.patch.object(pv, "_outbound", pv.security.RateLimiter(pv.OUTBOUND_PER_MINUTE, 60))  # one per test, not per process
        fresh.start()
        self.addCleanup(fresh.stop)

    def set_config(self, **values):
        with open(os.path.join(self.root, "config.json"), "w", encoding="utf-8") as f:
            json.dump(values, f)

    @functools.cached_property
    def server(self):
        # Filesystem tests need no HTTP server.
        server = StandIn()
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        self.addCleanup(server.shutdown)
        return server

    def routes(self):
        return {(m, p): (scope, h) for m, p, scope, h in pv.routes()}

    def create_via_route(self, org, kind, name, key=KEY, base_url=None):
        body = {"kind": kind, "name": name}
        if key is not None:
            body["key"] = key
        if base_url is not None:
            body["base_url"] = base_url
        scope, handler = self.routes()[("POST", "/api/v1/orgs/{org}/providers")]
        return handler(self.ctx, {"org": org}, body)

    def all_text(self):
        """Every byte the factory keeps: the database file with its WAL and shared memory, and every row of every
        table (a tripwire for a key put in some column the file scan would miss)."""
        parts = []
        for suffix in ("", "-wal", "-shm"):
            path = self.db + suffix
            if os.path.exists(path):
                with open(path, "rb") as f:
                    parts.append(f.read().decode("latin-1"))
        for (name,) in self.store.query("SELECT name FROM sqlite_master WHERE type = 'table'"):
            for row in self.store.query('SELECT * FROM "%s"' % name.replace('"', '""')):
                parts.append(repr(row))
        return "\n".join(parts)

    # --- kinds and creation ---

    def files_beside_the_database(self):
        return [os.path.join(d, f) for d, _dirs, files in os.walk(self.root) for f in files
                if not f.startswith("factory.db") and (d, f) != (self.root, "config.json")]  # setUp's own file

    def test_kinds_table_names_every_kind(self):
        self.assertEqual(sorted(pv.KINDS), sorted(KINDS))

    def test_each_kind_creates_and_each_org_lists_its_own(self):
        for kind in KINDS:
            out = self.create_via_route("org-a", kind, "p-" + kind, key=None if kind == "ollama" else KEY,
                                        base_url=self.server.base)
            self.assertEqual(out[0], 201, out)
            self.assertEqual(out[1]["kind"], kind)
            self.assertEqual(out[1]["org_id"], "org-a")
        status, listed = self.routes()[("GET", "/api/v1/orgs/{org}/providers")][1](
            self.ctx, {"org": "org-a"}, None)
        self.assertEqual(status, 200)
        self.assertEqual(sorted(p["kind"] for p in listed["providers"]), sorted(KINDS))
        # another org has its own list
        status, other = self.routes()[("GET", "/api/v1/orgs/{org}/providers")][1](
            self.ctx, {"org": "org-b"}, None)
        self.assertEqual(other["providers"], [])

    def test_a_reader_who_cannot_manage_providers_does_not_see_base_urls(self):  # T-11352
        self.create_via_route("org-a", "openai", "main", base_url=self.server.base)
        list_route = self.routes()[("GET", "/api/v1/orgs/{org}/providers")][1]
        status, owner = list_route(self.ctx, {"org": "org-a"}, None)
        self.assertEqual(owner["providers"][0]["base_url"], self.server.base)

        class Reader(FakeActor):
            scopes = frozenset({"orgs:read"})

            def can(self, scope, org_id=None):
                if scope == "providers:write":  # the audited check writes a denial row: a page load must not ask it
                    raise AssertionError("the provider list asked can() for providers:write")
                return scope != "providers:write"
        reader = FakeCtx(self.store, self.root)
        reader.actor = Reader()
        status, seen = list_route(reader, {"org": "org-a"}, None)
        self.assertEqual(status, 200)
        self.assertEqual([p["name"] for p in seen["providers"]], ["main"])
        self.assertIsNone(seen["providers"][0]["base_url"])
        self.assertTrue(seen["providers"][0]["base_url_hidden"], "the page says the address is hidden, not vendor default")

    def test_a_resolver_that_is_down_is_unavailable_and_a_name_that_is_missing_is_failed(self):  # T-11352
        cases = [("eai-fail.example", socket.gaierror(socket.EAI_FAIL, "fail"), "unavailable"),
                 ("eai-noname.example", socket.gaierror(socket.EAI_NONAME, "no such name"), "failed"),
                 ("no-errno.example", OSError("resolver gone"), "unavailable")]
        for host, err, want in cases:
            with mock.patch.object(pv.socket, "getaddrinfo", side_effect=err):
                self.assertEqual(pv._resolve(host)[0], want, host)

    def test_duplicate_name_in_one_org_refused_but_ok_in_another(self):
        self.assertEqual(self.create_via_route("org-a", "openai", "main", base_url=self.server.base)[0], 201)
        self.assertEqual(self.create_via_route("org-a", "openai", "main", base_url=self.server.base)[0], 409)
        self.assertEqual(self.create_via_route("org-b", "openai", "main", base_url=self.server.base)[0], 201)

    def test_unknown_kind_refused(self):
        status, body = self.create_via_route("org-a", "gopher", "x")
        self.assertEqual(status, 400)
        self.assertEqual(body["error"]["code"], "bad_request")

    def test_key_must_be_text_and_bounded(self):
        for bad in ("", "   ", "line one\nline two", "x" * 5000, None, 42):
            status, _ = self.create_via_route("org-a", "openai", "k", key=bad, base_url=self.server.base)
            self.assertEqual(status, 400, repr(bad)[:40])

    # --- key storage ---

    def test_key_file_is_0600_outside_the_database(self):
        status, out = self.create_via_route("org-a", "openai", "main", base_url=LOCAL_BASE)
        self.assertEqual(status, 201)
        key_files = self.files_beside_the_database()
        self.assertEqual(len(key_files), 1, key_files)
        path = key_files[0]
        self.assertNotEqual(os.path.abspath(path), os.path.abspath(self.db))
        self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)
        with open(path) as f:
            self.assertEqual(f.read().strip(), KEY)

    def _local_provider(self, name="fixture"):
        with mock.patch.object(pv, "_validate_base", return_value="https://fixture.invalid"):
            return pv.create(self.store, self.root, "owner", "org", "openai", name, "fixture")

    def test_local_store_sweeps_only_old_managed_files(self):
        out = self._local_provider()
        keys = pv._keys_dir(self.root)
        live, = os.listdir(keys)
        old = time.time() - pv.ORPHAN_KEY_GRACE - 1
        os.utime(pv.key_path(self.root, live), (old, old))
        orphans = {st.new_id(), st.new_id() + ".tmp"}
        keep = {"notes", "notes.tmp", st.new_id() + ".tmp.tmp", live + ".tmp"}
        recent, public, linked, hard = (st.new_id() for _ in range(4))
        for name in orphans | keep | {recent, public, hard}:
            path = os.path.join(keys, name)
            with open(path, "x") as f:
                os.fchmod(f.fileno(), 0o644 if name == public else 0o600)
                f.write("fixture")
            if name != recent:
                os.utime(path, (old, old))
        os.symlink(live, os.path.join(keys, linked))
        os.link(os.path.join(keys, hard), os.path.join(self.tmp, "other"))
        pv._sweep_orphan_keys(self.store, self.root)
        self.assertEqual(set(os.listdir(keys)), keep | {live, recent, public, linked, hard})
        self.assertEqual(pv.read_key(self.store, self.root, "org", out["id"]), "fixture")

    def test_a_future_dated_orphan_key_is_swept_and_a_fresh_one_stays(self):  # T-11305
        self._local_provider()
        keys = pv._keys_dir(self.root)
        future, fresh = st.new_id(), st.new_id()
        for name in (future, fresh):
            with open(os.path.join(keys, name), "x") as f:
                os.fchmod(f.fileno(), 0o600)
                f.write("fixture")
        later = time.time() + 3600
        os.utime(os.path.join(keys, future), (later, later))
        pv._sweep_orphan_keys(self.store, self.root)
        self.assertFalse(os.path.exists(os.path.join(keys, future)))
        self.assertTrue(os.path.exists(os.path.join(keys, fresh)))

    def test_repeated_slow_lookups_of_one_host_share_one_thread(self):  # T-11305
        release, calls = threading.Event(), []

        def slow(*args, **kwargs):
            calls.append(args)
            release.wait(5)
            return [(2, 1, 6, "", ("93.184.216.34", 443))]
        try:
            with mock.patch.object(pv.models, "RESOLVE_TIMEOUT", 0.05), mock.patch.object(pv.socket, "getaddrinfo", slow):
                answers = [pv._resolve("slow-host.example")[0] for _ in range(3)]
            self.assertEqual(answers, ["slow"] * 3)
            self.assertEqual(len(calls), 1)
        finally:
            release.set()

    def test_at_the_lookup_cap_a_new_host_answers_slow_without_a_thread(self):  # T-11305
        release = threading.Event()

        def slow(*args, **kwargs):
            release.wait(5)
            return []
        try:
            with mock.patch.object(pv.models, "_LOOKUPS", threading.BoundedSemaphore(1)), \
                    mock.patch.object(pv.models, "RESOLVE_TIMEOUT", 0.05), mock.patch.object(pv.socket, "getaddrinfo", slow):
                self.assertEqual(pv._resolve("first-host.example")[0], "slow")  # takes the one slot, and keeps it
                with mock.patch.object(pv.threading, "Thread") as started:
                    self.assertEqual(pv._resolve("second-host.example"), ("slow", []))
                started.assert_not_called()
                release.set()  # the stuck lookup finishes and gives its slot back, while the patched table is still in place
                deadline = time.monotonic() + 5
                while pv.models._INFLIGHT and time.monotonic() < deadline:
                    time.sleep(0.01)
        finally:
            release.set()

    def test_local_store_sweeps_an_interrupted_publication_only_as_an_exact_pair(self):
        self._local_provider()
        keys = pv._keys_dir(self.root)
        path = pv.key_path(self.root, st.new_id())
        with open(path, "x") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write("fixture")
        os.link(path, path + ".tmp")
        os.utime(path, (1, 1))
        pv._sweep_orphan_keys(self.store, self.root)
        self.assertFalse(os.path.exists(path))
        self.assertFalse(os.path.exists(path + ".tmp"))

    def test_local_store_linked_directory_disallows_read_write_sweep_and_delete(self):
        out = self._local_provider()
        keys = pv._keys_dir(self.root)
        moved = os.path.join(self.tmp, "separate")
        os.rename(keys, moved)
        os.symlink(moved, keys)
        old = os.path.join(moved, st.new_id())
        with open(old, "x") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write("keep")
        os.utime(old, (1, 1))
        before = set(os.listdir(moved))
        with self.assertRaises(pv.ProviderError) as error:
            pv.read_key(self.store, self.root, "org", out["id"])
        self.assertEqual(error.exception.code, "key_missing")
        with self.assertRaises(OSError):
            self._local_provider("second")
        pv._sweep_orphan_keys(self.store, self.root)
        with self.assertRaises(OSError):
            pv.delete(self.store, self.root, "owner", "org", out["id"])
        self.assertEqual(set(os.listdir(moved)), before)
        self.assertEqual(pv.list_for_org(self.store, "org"), [out])

    def test_local_store_rollback_leaves_collisions_and_other_providers_alone(self):
        out = self._local_provider()
        keys = pv._keys_dir(self.root)
        live, = os.listdir(keys)
        for name in (live, st.new_id(), st.new_id() + ".tmp"):
            if name != live:
                with open(os.path.join(keys, name), "x") as f:
                    f.write("keep")
            with mock.patch.object(st, "new_id", side_effect=["candidate", name.removesuffix(".tmp")]):
                with self.assertRaises(FileExistsError):
                    self._local_provider("other")
            self.assertTrue(os.path.exists(os.path.join(keys, name)))
        before = set(os.listdir(keys))
        with self.assertRaises(pv.ProviderError):
            self._local_provider()
        self.assertEqual(set(os.listdir(keys)), before)
        self.assertEqual(pv.read_key(self.store, self.root, "org", out["id"]), "fixture")
        pv.delete(self.store, self.root, "owner", "org", out["id"])
        self.assertEqual(set(os.listdir(keys)), before - {live})

    def test_local_store_preserves_files_still_referenced_by_another_provider(self):
        out = self._local_provider()
        live, = os.listdir(pv._keys_dir(self.root))
        second = self._local_provider("other")
        with self.store.tx() as db:
            db.execute("UPDATE providers SET key_id = ? WHERE id = ?", (live, second["id"]))
        with self.assertRaises(pv.ProviderError):
            pv.delete(self.store, self.root, "owner", "org", second["id"])
        with self.assertRaises(pv.ProviderError):
            pv.read_key(self.store, self.root, "org", out["id"])
        self.assertTrue(os.path.isfile(pv.key_path(self.root, live)))

    def test_local_store_rejects_damaged_files_and_validates_both_delete_targets_first(self):
        out = self._local_provider()
        keys = pv._keys_dir(self.root)
        live, = os.listdir(keys)
        path = pv.key_path(self.root, live)
        for data in (b"", b"x" * (pv.MAX_KEY + 1), b"invalid\nline", b"\xff"):
            with open(path, "wb") as f:
                f.write(data)
            with self.assertRaises(pv.ProviderError) as err:
                pv.read_key(self.store, self.root, "org", out["id"])
            self.assertEqual(err.exception.code, "key_missing")
        os.mkdir(path + ".tmp")
        with self.assertRaises(OSError):
            pv.delete(self.store, self.root, "owner", "org", out["id"])
        self.assertTrue(os.path.isfile(path))
        self.assertTrue(os.path.isdir(path + ".tmp"))

    def test_local_store_refuses_unmanaged_entries_and_invalid_row_ids(self):
        out = self._local_provider()
        keys = pv._keys_dir(self.root)
        live, = os.listdir(keys)
        path = os.path.join(keys, live)
        other = os.path.join(self.tmp, "fixture")
        os.rename(path, other)
        os.symlink(other, path)
        for key_id in (live, "not-a-key", live + ".tmp"):
            with self.store.tx() as db:
                db.execute("UPDATE providers SET key_id = ?", (key_id,))
            with self.assertRaises(pv.ProviderError) as error:
                pv.read_key(self.store, self.root, "org", out["id"])
            self.assertEqual(error.exception.code, "key_missing")
            with self.assertRaises(OSError):
                pv.delete(self.store, self.root, "owner", "org", out["id"])
            self.assertTrue(os.path.islink(path))
            self.assertTrue(os.path.isfile(other))

    def test_write_key_refuses_a_planted_symlink_at_its_tmp(self):  # T-12890: the tmp name is predictable; a link there is refused
        victim = os.path.join(self.tmp, "victim.txt")
        with open(victim, "w", encoding="utf-8") as f:
            f.write("keep me")
        path = pv.key_path(self.root, "abcdefghijkl")
        tmp_path = pv._tmp_of(path)
        os.makedirs(os.path.dirname(tmp_path), exist_ok=True)  # the folder _write_key makes before its open
        os.symlink(victim, tmp_path)  # a link planted at the predictable tmp: the write must refuse it, not truncate
        with self.assertRaises(OSError):
            pv._write_key(self.root, "abcdefghijkl", KEY)
        with open(victim, encoding="utf-8") as f:
            self.assertEqual(f.read(), "keep me")
        self.assertFalse(os.path.exists(path), "no key file was renamed into place")
        self.assertTrue(os.path.islink(tmp_path), "the planted link stands: neither written through nor removed")

    def test_write_key_refuses_a_keys_folder_that_is_a_symlink(self):  # T-11352: a link at keys/ would send keys elsewhere
        elsewhere = os.path.join(self.tmp, "elsewhere")
        os.makedirs(elsewhere)
        os.symlink(elsewhere, pv._keys_dir(self.root))
        with self.assertRaises(OSError):
            pv._write_key(self.root, "abcdefghijkl", KEY)
        self.assertEqual(os.listdir(elsewhere), [], "no key was written through the link")

    def test_write_key_flushes_the_file_to_disk_before_publication(self):
        # T-11335: with no fsync, a power cut after publication can leave an empty key file, which reads as key_missing
        calls = []
        real_fsync, real_link = os.fsync, os.link

        def fsync(fd):
            calls.append(("fsync", os.fstat(fd).st_size))  # the key is already in the file when it is flushed
            return real_fsync(fd)

        def link(src, dst, **kwargs):
            calls.append(("link", src.endswith(".tmp")))
            return real_link(src, dst, **kwargs)

        with mock.patch.object(pv.os, "fsync", fsync), mock.patch.object(pv.os, "link", link):
            pv._write_key(self.root, "abcdefghijkl", KEY)
        self.assertEqual([c[0] for c in calls][:2], ["fsync", "link"], calls)
        self.assertEqual(calls[0][1], len(KEY.encode()))
        self.assertEqual(calls[-1][0], "fsync", "the published folder entry is flushed too")
        with open(pv.key_path(self.root, "abcdefghijkl"), encoding="utf-8") as f:
            self.assertEqual(f.read(), KEY)

    def test_write_key_that_cannot_flush_leaves_no_key_and_no_tmp(self):
        with mock.patch.object(pv.os, "fsync", side_effect=OSError("disk gone")):
            with self.assertRaises(OSError):
                pv._write_key(self.root, "abcdefghijkl", KEY)
        self.assertEqual(os.listdir(pv._keys_dir(self.root)), [])

    def test_read_key_is_internal_and_round_trips(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=LOCAL_BASE)
        self.assertEqual(pv.read_key(self.store, self.root, "org-a", out["id"]), KEY)
        self.assertNotIn("key", out)
        self.assertNotIn(KEY, json.dumps(out))

    # --- no response, audit row, database row or log line shows the key ---

    def test_no_response_shows_the_key(self):
        seen = []
        seen.append(self.create_via_route("org-a", "openai", "main", base_url=self.server.base))
        seen.append(self.create_via_route("org-a", "gopher", "bad", key=KEY))  # the key on an error path
        seen.append(self.create_via_route("org-a", "openai", "k2", key=""))
        pid = seen[0][1]["id"]
        seen.append(self.routes()[("GET", "/api/v1/orgs/{org}/providers")][1](self.ctx, {"org": "org-a"}, None))
        seen.append(self.routes()[("POST", "/api/v1/orgs/{org}/providers/{id}/probe")][1](
            self.ctx, {"org": "org-a", "id": pid}, None))
        self.server.status = 401
        seen.append(self.routes()[("POST", "/api/v1/orgs/{org}/providers/{id}/probe")][1](
            self.ctx, {"org": "org-a", "id": pid}, None))
        for status, body in seen:
            self.assertNotIn(KEY, json.dumps(body), status)

    def test_probe_refusal_detail_is_redacted(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=self.server.base)
        self.server.status = 401
        result = pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], 401)
        self.assertNotIn(KEY, json.dumps(result))

    def test_audit_rows_and_database_never_hold_the_key(self):
        pid = self.create_via_route("org-a", "openai", "main", base_url=self.server.base)[1]["id"]
        self.server.status = 401
        self.routes()[("POST", "/api/v1/orgs/{org}/providers/{id}/probe")][1](
            self.ctx, {"org": "org-a", "id": pid}, None)
        self.server.status = 200
        self.routes()[("POST", "/api/v1/orgs/{org}/providers/{id}/probe")][1](
            self.ctx, {"org": "org-a", "id": pid}, None)
        audit = self.store.query("SELECT action, detail FROM audit ORDER BY seq")
        self.assertIn("provider.create", [a for a, _ in audit])
        self.assertIn("provider.probe", [a for a, _ in audit])
        for _action, detail in audit:
            self.assertNotIn(KEY, detail)
        self.assertNotIn(KEY, self.all_text())
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_logs_never_show_the_key(self):
        records = []

        class Keep(logging.Handler):
            def emit(self, record):
                records.append(record.name + " " + record.getMessage() + " " + str(record.exc_info or ""))

        handler = Keep(logging.DEBUG)
        root = logging.getLogger()
        old = root.level
        root.addHandler(handler)
        root.setLevel(logging.DEBUG)
        self.addCleanup(root.removeHandler, handler)
        self.addCleanup(root.setLevel, old)
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=self.server.base)
        self.server.status = 401
        pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")
        pv.delete(self.store, self.root, "m-owner", "org-a", out["id"])
        self.assertTrue([r for r in records if r.startswith("sampo.factory.providers ")], records)
        self.assertFalse([r for r in records if KEY in r], records)

    # --- health probe against a stand-in server ---

    def test_probe_openai_style_sends_bearer_to_models(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=self.server.base)
        result = pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["status"], 200)
        self.assertIsInstance(result["latency_ms"], (int, float))
        path, headers = self.server.seen[-1]
        self.assertEqual(path, "/v1/models")
        self.assertEqual(headers.get("authorization"), "Bearer " + KEY)

    def test_probe_anthropic_style_sends_x_api_key(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "anthropic", "main", KEY,
                        base_url=self.server.base)
        self.assertTrue(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"])
        path, headers = self.server.seen[-1]
        self.assertEqual(path, "/v1/models")
        self.assertEqual(headers.get("x-api-key"), KEY)
        self.assertIn("anthropic-version", headers)

    def test_probe_ollama_hits_tags_with_no_key_header(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "ollama", "local", None,
                        base_url=self.server.base)
        self.assertTrue(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"])
        path, headers = self.server.seen[-1]
        self.assertEqual(path, "/api/tags")
        self.assertNotIn("authorization", headers)

    def test_probe_failure_is_recorded_on_the_provider(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=self.server.base)
        self.server.status = 401
        result = pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], 401)
        listed = pv.list_for_org(self.store, "org-a")[0]
        self.assertEqual(listed["last_probe_ok"], False)
        self.assertIsNotNone(listed["last_probe_at"])

    def test_probe_unreachable_reports_not_ok(self):
        # a port that was just bound and released: nothing listens there
        probe_sock = socket.socket()
        probe_sock.bind(("127.0.0.1", 0))
        port = probe_sock.getsockname()[1]
        probe_sock.close()
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url="http://127.0.0.1:%d" % port)
        result = pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")
        self.assertFalse(result["ok"])
        self.assertIsNone(result["status"])
        self.assertEqual(result["detail"], "unreachable")
        self.assertNotIn(KEY, json.dumps(result))

    def test_v1_suffix_in_base_is_not_doubled(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=self.server.base + "/v1")
        self.assertTrue(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"])
        self.assertEqual(self.server.seen[-1][0], "/v1/models")

    def test_base_url_refuses_metadata_and_link_local_addresses(self):
        for bad in ("http://169.254.169.254/latest", "https://[fe80::1]:8080", "https://[fd00:ec2::254]/",
                    "https://100.100.100.200/", "https://168.63.129.16/"):
            with self.assertRaises(pv.ProviderError, msg=bad):
                pv.create(self.store, self.root, "m-owner", "org-a", "compatible", "x", KEY, base_url=bad)

    def test_plain_http_off_loopback_refused_for_a_key_https_allowed(self):
        with self.assertRaises(pv.ProviderError):
            pv.create(self.store, self.root, "m-owner", "org-a", "compatible", "lan", KEY,
                      base_url="http://192.0.2.10:8000")
        out = pv.create(self.store, self.root, "m-owner", "org-a", "compatible", "lan", KEY,
                        base_url="https://192.0.2.10:8000")
        self.assertEqual(out["base_url"], "https://192.0.2.10:8000")

    def test_ollama_plain_http_off_loopback_allowed_it_sends_no_key(self):
        # ollama takes no key header, so no key goes to its base: plain http on a LAN host is the normal setup
        out = pv.create(self.store, self.root, "m-owner", "org-a", "ollama", "lan", None,
                        base_url="http://192.0.2.10:11434")
        self.assertEqual(out["base_url"], "http://192.0.2.10:11434")

    def test_name_that_does_not_resolve_in_time_is_refused(self):
        # a slow lookup lets _link_local pass a name unchecked: the create must refuse it instead (fails closed)

        def slow(*args, **kwargs):
            time.sleep(0.5)
            return [(2, 1, 6, "", ("93.184.216.34", 443))]
        with mock.patch.object(pv.models, "RESOLVE_TIMEOUT", 0.05), mock.patch.object(pv.socket, "getaddrinfo", slow):
            with self.assertRaises(pv.ProviderError) as ctx:
                pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                          base_url="https://slow-name.example")
        self.assertEqual(ctx.exception.status, 400)
        self.assertIn("in time", ctx.exception.message)
        self.assertEqual(pv.list_for_org(self.store, "org-a"), [])

    def test_stalled_lookups_stay_under_the_thread_cap_and_the_rest_answer_slow(self):  # T-13981
        release, started, calls = threading.Event(), [], []
        guard = threading.Lock()

        def stuck(*args, **kwargs):
            with guard:
                calls.append(args)
            release.wait(5)
            return [(2, 1, 6, "", ("93.184.216.34", 443))]
        with mock.patch.object(pv.models, "RESOLVE_TIMEOUT", 0.05), mock.patch.object(pv.socket, "getaddrinfo", stuck):
            answers = []
            workers = [threading.Thread(target=lambda: answers.append(pv._resolve("stuck.example"))) for _ in range(20)]
            for w in workers:
                w.start()
            for w in workers:
                w.join(10)
            release.set()
            self.assertLessEqual(len(calls), pv.LOOKUP_THREADS)  # no thread past the cap
            self.assertEqual(sorted({a[0] for a in answers}), ["slow"])
        # once the stuck lookups finish, their slots come back
        with mock.patch.object(pv.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 443))]):
            deadline = time.monotonic() + 5
            while pv._resolve("ok.example")[0] != "ok" and time.monotonic() < deadline:
                time.sleep(0.05)
            self.assertEqual(pv._resolve("ok.example")[0], "ok")

    def test_a_base_url_with_no_host_is_refused_as_a_400(self):  # T-13981
        with mock.patch.object(pv, "_resolve", side_effect=AssertionError("no lookup for a host-less URL")), \
                mock.patch.object(pv.models, "_check_url", return_value=None):
            with self.assertRaises(pv.ProviderError) as ctx:
                pv._check_base("openai", "https:///v1", True)
        self.assertEqual(ctx.exception.status, 400)

    def test_unparseable_base_url_is_a_400(self):
        with self.assertRaises(pv.ProviderError) as ctx:
            pv.create(self.store, self.root, "m-owner", "org-a", "compatible", "x", KEY, base_url="http://[::1")
        self.assertEqual(ctx.exception.status, 400)

    def test_bad_port_is_a_400_at_create_not_a_probe_crash(self):
        for bad in ("http://127.0.0.1:abc", "http://127.0.0.1:99999"):
            with self.assertRaises(pv.ProviderError, msg=bad) as ctx:
                pv.create(self.store, self.root, "m-owner", "org-a", "compatible", "x", KEY, base_url=bad)
            self.assertEqual(ctx.exception.status, 400)

    def test_handler_refuses_a_token_without_the_scope_and_writes_nothing(self):
        class DenyActor:
            member_id = "m-viewer"

            def can(self, scope, org_id=None):
                return False
        self.ctx.actor = DenyActor()
        status, body = self.create_via_route("org-a", "openai", "main", base_url=self.server.base)
        self.assertEqual(status, 403)
        self.assertEqual(body["error"]["code"], "scope_missing")
        self.assertEqual(pv.list_for_org(self.store, "org-a"), [])

    def test_ollama_needs_an_explicit_base_url(self):
        status, body = self.create_via_route("org-a", "ollama", "local", key=None, base_url=None)
        self.assertEqual(status, 400)
        self.assertEqual(body["error"]["code"], "bad_request")

    def test_non_ascii_key_refused(self):
        status, _ = self.create_via_route("org-a", "openai", "k", key="sk-café", base_url=self.server.base)
        self.assertEqual(status, 400)

    def test_probe_ignores_an_environment_proxy(self):
        # a proxy in the environment would carry the key in cleartext: the probe goes direct
        dead = socket.socket()
        dead.bind(("127.0.0.1", 0))
        proxy = "http://127.0.0.1:%d" % dead.getsockname()[1]
        dead.close()
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=self.server.base)
        with mock.patch.dict(os.environ, {"http_proxy": proxy, "HTTP_PROXY": proxy}):
            self.assertTrue(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"])

    def test_probe_ollama_given_the_v1_base_still_hits_its_native_tags(self):
        # an OpenAI-style base (".../v1") must not turn Ollama's native /api/tags into /v1/api/tags
        base = self.server.base + "/v1"
        out = pv.create(self.store, self.root, "m-owner", "org-a", "ollama", "local-v1", None, base_url=base)
        self.assertTrue(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"])
        path, _ = self.server.seen[-1]
        self.assertEqual(path, "/api/tags")

    def test_probe_dials_the_checked_address_not_a_second_lookup(self):
        # the name resolves only through the stand-in's lookup: the check's answer (127.0.0.1) is what the probe
        # connects to; a probe that looked the name up again would find nothing and report unreachable
        port = self.server.server_address[1]
        base = "http://pinned.stand-in.invalid:%d" % port
        with mock.patch.object(pv, "_resolve", return_value=("ok", ["127.0.0.1"])):
            out = pv.create(self.store, self.root, "m-owner", "org-a", "ollama", "pinned", None, base_url=base)
            result = pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")
        self.assertTrue(result["ok"], result)
        path, headers = self.server.seen[-1]
        self.assertEqual(path, "/api/tags")
        self.assertEqual(headers.get("host"), "pinned.stand-in.invalid:%d" % port)

    def test_base_url_rejects_query_and_fragment(self):
        for bad in ("http://127.0.0.1:1/?x=1", "http://127.0.0.1:1/#frag"):
            with self.assertRaises(pv.ProviderError, msg=bad):
                pv.create(self.store, self.root, "m-owner", "org-a", "compatible", "x", KEY, base_url=bad)

    def test_non_text_kind_is_a_400_not_an_exception(self):
        for bad in (["openai"], {"k": 1}, None, 3):
            status, body = self.create_via_route("org-a", bad, "x", base_url=self.server.base)
            self.assertEqual(status, 400, bad)
            self.assertEqual(body["error"]["code"], "bad_request")

    def test_disk_error_is_a_500_with_no_detail(self):
        with mock.patch.object(pv, "_write_key", side_effect=OSError("disk full at " + self.root)):
            status, body = self.create_via_route("org-a", "openai", "x", base_url=self.server.base)
        self.assertEqual(status, 500)
        self.assertEqual(body["error"]["code"], "internal")
        self.assertNotIn(self.root, json.dumps(body))

    def test_base_url_must_be_plain_http_without_credentials(self):
        for bad in ("file:///etc/passwd", "ftp://example.test", "http://user:pw@127.0.0.1:1", "http://"):
            with self.assertRaises(pv.ProviderError, msg=bad):
                pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY, base_url=bad)
        self.assertEqual(pv.list_for_org(self.store, "org-a"), [])

    # --- keyless kinds, DNS answers, the fast-fail message, input bounds (review round 2) ---

    def test_ollama_creates_without_a_key_and_stores_no_key_file(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "ollama", "local", None,
                        base_url=self.server.base)
        self.assertEqual(out["kind"], "ollama")
        self.assertEqual(self.files_beside_the_database(), [])
        self.assertEqual(pv.read_key(self.store, self.root, "org-a", out["id"]), "")
        self.assertTrue(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"])

    def test_optional_key_kinds_create_and_probe_without_a_key(self):
        # llamacpp, vllm and compatible keep a key only when one is given: a keyless local server is accepted
        for kind in ("llamacpp", "vllm", "compatible"):
            out = pv.create(self.store, self.root, "m-owner", "org-a", kind, "local-" + kind, None,
                            base_url=self.server.base)
            self.assertEqual(pv.read_key(self.store, self.root, "org-a", out["id"]), "")
            self.assertTrue(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"])
            path, headers = self.server.seen[-1]
            self.assertEqual(path, "/v1/models")
            self.assertNotIn("authorization", headers)

    def test_keyless_kind_refuses_a_key_it_would_never_send(self):
        with self.assertRaises(pv.ProviderError) as ctx:
            pv.create(self.store, self.root, "m-owner", "org-a", "ollama", "local", KEY,
                      base_url=self.server.base)
        self.assertEqual(ctx.exception.status, 400)
        self.assertEqual(pv.list_for_org(self.store, "org-a"), [])

    def test_keyed_kind_still_needs_its_key(self):
        status, body = self.create_via_route("org-a", "openai", "main", key=None, base_url=self.server.base)
        self.assertEqual(status, 400)
        self.assertEqual(body["error"]["code"], "bad_request")

    def test_a_base_url_is_looked_up_once_and_every_rule_reads_that_answer(self):  # T-11264, T-11270
        # a name whose second answer would differ: no rule may ask again
        answers = {"metadata-alias.example": ("169.254.169.254", "link-local"), "null.example": ("0.0.0.0", "unspecified"),
                   "app.localhost": ("192.0.2.7", "plain http")}
        for host, (address, why) in answers.items():
            calls = []

            def answer(name, *args, **kwargs):
                calls.append(name)
                return [(2, 1, 6, "", (address if len(calls) == 1 else "192.0.2.1", 443))]
            with self.subTest(host=host), mock.patch.object(pv.socket, "getaddrinfo", answer):
                with self.assertRaises(pv.ProviderError) as ctx:
                    pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                              base_url=("http://" if host.endswith("localhost") else "https://") + host)
                self.assertEqual((ctx.exception.status, calls), (400, [host]))
                self.assertIn(why, ctx.exception.message)
        self.assertEqual(pv.list_for_org(self.store, "org-a"), [])

    def test_fast_nxdomain_gets_its_own_message(self):

        def nxdomain(host, *args, **kwargs):
            raise socket.gaierror(-2, "Name or service not known")
        with mock.patch.object(pv.socket, "getaddrinfo", nxdomain):
            with self.assertRaises(pv.ProviderError) as ctx:
                pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                          base_url="https://no-such-name.example")
        self.assertEqual(ctx.exception.status, 400)
        self.assertIn("does not resolve", ctx.exception.message)
        self.assertNotIn("in time", ctx.exception.message)

    def test_dns_outage_is_not_called_a_missing_name(self):

        def outage(host, *args, **kwargs):
            raise socket.gaierror(socket.EAI_AGAIN, "Temporary failure in name resolution")
        with mock.patch.object(pv.socket, "getaddrinfo", outage):
            with self.assertRaises(pv.ProviderError) as ctx:
                pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                          base_url="https://no-dns-here.example")
        self.assertIn("could not be looked up", ctx.exception.message)
        self.assertNotIn("no such name", ctx.exception.message)

    def test_probe_refuses_a_redirect_and_sends_the_key_nowhere_else(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=self.server.base)
        other = StandIn()
        self.addCleanup(other.server_close)
        threading.Thread(target=other.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        self.addCleanup(other.shutdown)
        self.server.location = other.base + "/v1/models"
        result = pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], 302)
        self.assertEqual(other.seen, [])  # the Authorization header never reached the redirect target

    def test_non_utf8_key_file_is_a_missing_key(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY, base_url=LOCAL_BASE)
        key_id = self.store.query("SELECT key_id FROM providers WHERE id = ?", (out["id"],))[0][0]
        with open(pv.key_path(self.root, key_id), "wb") as f:
            f.write(b"\xff\xfe\x00 damaged")
        with self.assertRaises(pv.ProviderError) as ctx:
            pv.read_key(self.store, self.root, "org-a", out["id"])
        self.assertEqual(ctx.exception.code, "key_missing")

    def test_name_and_base_url_bounds(self):
        for bad_name in ("bad\x00name", "line\nbreak", "tab\tname", "del\x7fname"):
            with self.assertRaises(pv.ProviderError, msg=repr(bad_name)) as ctx:
                pv.create(self.store, self.root, "m-owner", "org-a", "compatible", bad_name, KEY,
                          base_url=self.server.base)
            self.assertEqual(ctx.exception.status, 400)
        with self.assertRaises(pv.ProviderError) as ctx:
            pv.create(self.store, self.root, "m-owner", "org-a", "compatible", "long", KEY,
                      base_url=self.server.base + "/" + "a" * 2100)
        self.assertEqual(ctx.exception.status, 400)
        self.assertEqual(pv.list_for_org(self.store, "org-a"), [])

    def test_empty_key_file_is_a_missing_key_not_an_empty_one(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY, base_url=LOCAL_BASE)
        key_id = self.store.query("SELECT key_id FROM providers WHERE id = ?", (out["id"],))[0][0]
        with open(pv.key_path(self.root, key_id), "w"):
            pass  # a power cut can leave the file empty
        with self.assertRaises(pv.ProviderError) as ctx:
            pv.read_key(self.store, self.root, "org-a", out["id"])
        self.assertEqual(ctx.exception.code, "key_missing")

    def test_database_error_is_a_500_with_no_detail(self):
        with mock.patch.object(pv, "_insert", side_effect=sqlite3.OperationalError("database is locked at " + self.root)):
            status, body = self.create_via_route("org-a", "openai", "x", base_url=self.server.base)
        self.assertEqual(status, 500)
        self.assertEqual(body["error"]["code"], "internal")
        self.assertNotIn(self.root, json.dumps(body))

    def test_every_route_refuses_a_token_without_its_scope(self):
        class DenyActor:
            member_id = "m-viewer"

            def can(self, scope, org_id=None):
                return False
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY, base_url=self.server.base)
        self.ctx.actor = DenyActor()
        table = self.routes()
        denied = {
            ("GET", "/api/v1/orgs/{org}/providers"): {"org": "org-a"},
            ("POST", "/api/v1/orgs/{org}/providers/{id}/probe"): {"org": "org-a", "id": out["id"]},
            ("DELETE", "/api/v1/orgs/{org}/providers/{id}"): {"org": "org-a", "id": out["id"]},
        }
        for route, params in denied.items():
            status, body = table[route][1](self.ctx, params, None)
            self.assertEqual(status, 403, route)
            self.assertEqual(body["error"]["code"], "scope_missing", route)
        self.assertEqual(len(pv.list_for_org(self.store, "org-a")), 1)

    # --- delete and routes ---

    def test_delete_removes_row_and_key_file(self):
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=LOCAL_BASE)
        pv.delete(self.store, self.root, "m-owner", "org-a", out["id"])
        self.assertEqual(pv.list_for_org(self.store, "org-a"), [])
        self.assertEqual(self.files_beside_the_database(), [])
        self.assertNotIn(KEY, self.all_text())

    def test_delete_removes_a_stray_key_tmp_left_by_a_killed_write(self):
        # a kill between the write and the rename leaves <key_id>.tmp holding the plaintext key: delete sweeps it too
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                        base_url=LOCAL_BASE)
        key_id = self.store.query("SELECT key_id FROM providers WHERE id = ?", (out["id"],))[0][0]
        with open(pv.key_path(self.root, key_id) + ".tmp", "w", encoding="utf-8") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(KEY)
        pv.delete(self.store, self.root, "m-owner", "org-a", out["id"])
        self.assertFalse(os.path.exists(pv.key_path(self.root, key_id) + ".tmp"))
        self.assertNotIn(KEY, self.all_text())

    def test_create_sweeps_an_old_orphan_key_tmp_from_a_killed_create(self):
        # a kill after the key was written but before the row exists leaves an orphan .tmp with no providers row:
        # the next create sweeps it once it is old enough that no live create could still own it
        stray = pv.key_path(self.root, st.new_id()) + ".tmp"
        os.makedirs(os.path.dirname(stray), exist_ok=True)
        with open(stray, "w", encoding="utf-8") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(KEY)
        os.utime(stray, (time.time() - 3600, time.time() - 3600))
        pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY, base_url=LOCAL_BASE)
        self.assertFalse(os.path.exists(stray))
        self.assertNotIn(KEY, self.all_text())

    def test_a_sweep_cannot_remove_the_key_of_a_create_that_stalled_before_its_row(self):
        # T-11336: a create stalled between its key write and its row commit for longer than ORPHAN_KEY_GRACE owns
        # its key file no matter how old it looks: another request's sweep must wait for it, not remove the file
        real_write, threads = pv._write_key, []

        def stalled_write(root, key_id, key):
            real_write(root, key_id, key)
            path = pv.key_path(root, key_id)
            os.utime(path, (time.time() - 3600, time.time() - 3600))  # the stall, as the sweep sees it

            def other_request():
                pv._sweep_orphan_keys(self.store, root)  # (after the fix this waits for the create)
            t = threading.Thread(target=other_request, daemon=True)
            t.start()
            t.join(0.5)  # the sweep may wait for the create (the fix) or run now (the bug); either way go on
            threads.append(t)

        with mock.patch.object(pv, "_write_key", stalled_write):
            out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY,
                            base_url=LOCAL_BASE)
        threads[0].join(5)
        self.assertEqual(pv.read_key(self.store, self.root, "org-a", out["id"]), KEY)

    def test_delete_sweeps_an_old_orphan_key_from_a_killed_create(self):
        # the sweep is not only the next create's: a delete also clears a key file no row names, once it is old
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "main", KEY, base_url=LOCAL_BASE)
        stray = pv.key_path(self.root, st.new_id())
        with open(stray, "w", encoding="utf-8") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(KEY)
        os.utime(stray, (time.time() - 3600, time.time() - 3600))
        pv.delete(self.store, self.root, "m-owner", "org-a", out["id"])
        self.assertFalse(os.path.exists(stray))
        self.assertNotIn(KEY, self.all_text())

    def test_delete_of_a_keyless_provider_survives_an_unreadable_keys_folder(self):
        # the sweep is best-effort cleanup: a keys/ that is not a folder must not fail a delete that needs no key file
        out = pv.create(self.store, self.root, "m-owner", "org-a", "ollama", "local", None, base_url=LOCAL_BASE)
        os.makedirs(self.root, exist_ok=True)
        with open(pv._keys_dir(self.root), "w", encoding="utf-8") as f:
            f.write("not a folder")
        self.assertEqual(pv.delete(self.store, self.root, "m-owner", "org-a", out["id"]), {"deleted": out["id"]})

    def test_control_characters_refused_in_name_and_base_url(self):
        with self.assertRaises(pv.ProviderError) as name:
            pv._validate_name("main\x9b")  # a C1 control, which a plain ord<32 test misses
        with self.assertRaises(pv.ProviderError):
            pv._validate_name("abc‮xyz")  # a bidi override: the name would show reversed
        self.assertEqual(name.exception.status, 400)
        with self.assertRaises(pv.ProviderError) as base:
            pv._validate_base("main", "openai", "https://api.example.com/\x1b[2Jv1", True)
        self.assertEqual(base.exception.status, 400)
        for bad in ("https://api.example.com/\nv1", "https://api.example.com/\x7fv1",
                    "https://api.example.com/\x9bv1", "https://api.example.com/‮v1"):
            with self.assertRaises(pv.ProviderError) as refused:  # DEL, C1 and a bidi override, not only ESC
                pv._validate_base("main", "openai", bad, True)
            self.assertEqual(refused.exception.status, 400)

    def test_https_pin_checks_the_certificate_with_the_default_context(self):
        # the real context, not a mock: the certificate must chain to a trusted root and match the name asked for
        conn = pv._PinnedHTTPS("api.example", 443, ["93.184.216.34"], 5.0)
        self.assertEqual(conn._context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(conn._context.check_hostname)
        self.assertIsNone(conn._context.keylog_filename)  # SSLKEYLOGFILE in the hub's environment is not honoured

    def test_https_probe_dials_the_checked_address_and_verifies_the_asked_name(self):
        # the TLS layer: the bytes go to a checked address, and the certificate is checked against the name asked for
        conn = pv._PinnedHTTPS("api.example", 443, ["93.184.216.34"], 5.0)
        conn._context = mock.Mock()
        conn._context.wrap_socket.return_value = "tls-socket"
        raw = mock.Mock()
        with mock.patch.object(pv, "_connect_first", return_value=raw) as dial:
            conn.connect()
        dial.assert_called_once_with(["93.184.216.34"], 443, 5.0)
        conn._context.wrap_socket.assert_called_once_with(raw, server_hostname="api.example")
        self.assertEqual(conn.sock, "tls-socket")

    def test_https_handshake_that_drips_is_cut_at_the_deadline(self):
        # a real socket: a record header promising 16 KB, then one byte every 50 ms, so no read ever times out. The
        # handshake must end at the deadline (0.3 s), not when the drip runs out (about 5 s)
        server, client = socket.socketpair()
        self.addCleanup(server.close)
        stop = threading.Event()
        self.addCleanup(stop.set)

        def drip():
            for byte in b"\x16\x03\x03\x40\x00" + b"\x02" * 100:
                if stop.wait(0.05):
                    return
                try:
                    server.sendall(bytes([byte]))
                except OSError:
                    return
        threading.Thread(target=drip, daemon=True).start()
        conn = pv._PinnedHTTPS("api.example", 443, ["93.184.216.34"], 0.3)
        with mock.patch.object(pv, "_connect_first", return_value=client):
            t0 = time.monotonic()
            with self.assertRaises(OSError):
                conn.connect()
            seconds = time.monotonic() - t0
        self.assertLess(seconds, 1.5)

    def test_https_handshake_gets_only_what_the_connect_left(self):
        conn = pv._PinnedHTTPS("api.example", 443, ["93.184.216.34"], 1.0)
        conn._context = mock.Mock()
        raw = mock.Mock()
        with mock.patch.object(pv, "_connect_first", side_effect=lambda *a: time.sleep(0.4) or raw):
            conn.connect()
        self.assertLessEqual(raw.settimeout.call_args[0][0], 0.6)

    def probe_at(self, addresses, answer=401):
        with mock.patch.object(pv, "_resolve", return_value=("ok", addresses)), \
                mock.patch.object(pv, "_get_status", return_value=answer), \
                mock.patch.object(pv, "PROBE_TIMEOUT", 0.05):
            out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "at %d" % len(pv.list_for_org(self.store, "org-a")), KEY,
                            base_url="https://target.stand-in.invalid")
            return pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")

    def test_keyless_optional_key_kind_takes_plain_http_on_the_lan(self):
        # no key goes, so the plain-http rule does not apply; with a key it does
        for kind in ("llamacpp", "vllm", "compatible"):
            out = pv.create(self.store, self.root, "m-owner", "org-a", kind, "lan-" + kind, None,
                            base_url="http://192.0.2.10:8000")
            with mock.patch.object(pv, "_get_status", return_value=200), mock.patch.object(pv, "PROBE_TIMEOUT", 0.05):
                self.assertTrue(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"], kind)
            with self.assertRaises(pv.ProviderError, msg=kind):
                pv.create(self.store, self.root, "m-owner", "org-a", kind, "keyed-" + kind, KEY,
                          base_url="http://192.0.2.10:8000")

    def test_unspecified_address_is_refused(self):
        for base in ("http://0.0.0.0:11434", "http://[::]:11434", "http://[::ffff:0.0.0.0]:11434"):
            with self.assertRaises(pv.ProviderError, msg=base) as ctx:
                pv.create(self.store, self.root, "m-owner", "org-a", "ollama", "any", None, base_url=base)
            self.assertIn("unspecified", ctx.exception.message)

    def test_metadata_and_unspecified_embedded_in_nat64_or_6to4_are_refused(self):
        # the IPv4 target a NAT64 (64:ff9b::/96) or 6to4 (2002::/16) literal carries is checked like a mapped one
        for base, message in (("http://[64:ff9b::a9fe:a9fe]:11434", "link-local"),
                              ("http://[2002:a9fe:a9fe::1]:11434", "link-local"),
                              ("http://[64:ff9b::]:11434", "unspecified"),
                              ("http://[2002::1]:11434", "unspecified")):
            with self.assertRaises(pv.ProviderError, msg=base) as ctx:
                pv.create(self.store, self.root, "m-owner", "org-a", "ollama", "any", None, base_url=base)
            self.assertIn(message, ctx.exception.message, base)

    def refused_by_name(self, address, kind="ollama", key=None, base="http://target.stand-in.invalid:11434"):
        """The message create refuses with when the name resolves to `address`, else None."""
        with mock.patch.object(pv, "_resolve", return_value=("ok", [address])):
            try:
                pv.create(self.store, self.root, "m-owner", "org-a", kind, "by-name " + address, key, base_url=base)
            except pv.ProviderError as e:
                return e.message
        return None

    def test_may_report_follows_the_one_unwrap_the_refusals_use(self):  # T-12745
        self.assertTrue(pv._may_report(["2001:4860:4860::8888"]))  # a public v6 address is told
        with mock.patch.object(pv, "_carried", return_value=pv.ipaddress.ip_address("10.0.0.1")):
            self.assertFalse(pv._may_report(["2001:4860:4860::8888"]))  # a private target it carries is not

    def test_the_unwrap_is_the_shared_one_that_models_uses(self):  # T-12745
        self.assertIs(pv.ipembed, pv.models.ipembed)
        ten = pv.ipaddress.ip_address("10.0.0.1")
        with mock.patch.object(pv.ipembed, "carried", return_value=ten), mock.patch.object(pv.ipembed, "mapped", return_value=ten):
            self.assertEqual((pv._carried("any"), pv._embedded("any")), (ten, ten))
        with open(pv.__file__, encoding="utf-8") as f:
            nodes = list(ast.walk(ast.parse(f.read())))
        docs = {id(n.body[0].value) for n in nodes if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Module))
                and n.body and isinstance(n.body[0], ast.Expr)}
        words = [n.attr for n in nodes if isinstance(n, ast.Attribute)] + [
            str(n.value) for n in nodes if isinstance(n, ast.Constant) and id(n) not in docs]
        for own in ("64:ff9b", "2002:", "ipv4_mapped", "sixtofour"):
            self.assertFalse([w for w in words if own in w], "an unwrap of its own beside ipembed")

    def test_resolved_name_carrying_unspecified_or_metadata_is_refused_in_every_spelling(self):
        # T-11364: a name that resolves to a NAT64, 6to4 or IPv4-compatible (::/96) address carrying 0.0.0.0 or the
        # metadata address is refused like the literal; 169.254.169.254 = a9fe:a9fe, 0.0.0.0 = 0:0
        for address, word in (("64:ff9b::", "unspecified"), ("2002::1", "unspecified"), ("2002:0:0::", "unspecified"),
                              ("::ffff:0.0.0.0", "unspecified"), ("::", "unspecified"),
                              ("::a9fe:a9fe", "link-local"), ("64:ff9b::a9fe:a9fe", "link-local"),
                              ("2002:a9fe:a9fe::", "link-local")):
            message = self.refused_by_name(address)
            self.assertIsNotNone(message, address)
            self.assertIn(word, message, address)

    def test_ipv4_compatible_addresses_are_never_told_as_public(self):
        # T-11364: ::a.b.c.d (the deprecated ::/96 form) is not a public address: it carries an IPv4 target the way
        # NAT64 does, so none of it is reported, not even one that names a public host; ::1 stays loopback
        for address in ("::8.8.8.8", "::5db8:d822", "::a00:5", "::7f00:1", "::c000:209"):
            self.assertIsNone(self.probe_at([address])["status"], address)
        self.assertEqual(self.probe_at(["::1"])["status"], 401)

    def test_a_localhost_name_is_loopback_only_when_it_resolves_there(self):
        # T-11364: models._loopback trusted any *.localhost name by its suffix, so a key could go over plain http to
        # whatever the name resolves to; a keyless kind may still use one, and a name that resolves to loopback passes
        from sampo import models
        # The model URL check and the provider check resolve independently. Keep the two fixture
        # answers consistent even on machines without wildcard localhost resolution.
        self.assertTrue(models.is_loopback("localhost"))
        with mock.patch.object(models.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]):
            self.assertFalse(models.is_loopback("evil.localhost"))
            message = self.refused_by_name("93.184.216.34", kind="openai", key=KEY, base="http://evil.localhost:8000")
            self.assertIsNotNone(message)
            self.assertIn("plain http", message)
            self.assertIsNone(self.refused_by_name("93.184.216.34", base="http://evil.localhost:11434"))  # no key goes
        with mock.patch.object(models.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("127.0.0.1", 0))]):
            self.assertTrue(models.is_loopback("dev.localhost"))
            self.assertIsNone(self.refused_by_name("127.0.0.1", kind="openai", key=KEY, base="http://dev.localhost:8000"))
        with mock.patch.object(models.socket, "getaddrinfo", side_effect=socket.gaierror(-2, "unknown")):
            self.assertFalse(models.is_loopback("nowhere.localhost"))

    def test_probe_of_a_private_address_embedded_in_ipv6_reports_only_ok(self):
        # NAT64 (64:ff9b::/96) and 6to4 (2002::/16) carry an IPv4 target: 10.0.0.5 and the gateway's own 127.0.0.1
        for address in ("64:ff9b::a00:5", "64:ff9b::7f00:1", "2002:a00:5::1"):
            self.assertIsNone(self.probe_at([address])["status"], address)
        self.assertEqual(self.probe_at(["64:ff9b::5db8:d822"])["status"], 401)  # a public 93.184.216.34

    def test_probe_of_a_lan_address_reports_only_ok(self):
        # status and timing would let a member with providers:write map the hub's network
        for addresses in (["192.0.2.9"], ["10.0.0.7"], ["100.64.0.1"], ["fd00::9"], ["::ffff:192.0.2.9"],
                          ["93.184.216.34", "192.0.2.9"]):
            with self.assertLogs("sampo.factory.providers", logging.INFO) as logs:
                result = self.probe_at(addresses)
            self.assertEqual((result["ok"], result["status"], result["latency_ms"]), (False, None, None), addresses)
            self.assertNotIn("401", result["detail"])
            self.assertNotIn("401", logs.output[-1])
            detail = self.store.query("SELECT detail FROM audit WHERE action = 'provider.probe' ORDER BY seq DESC")
            self.assertIsNone(json.loads(detail[0][0])["status"], addresses)
        self.assertTrue(self.probe_at(["172.16.0.2"], answer=200)["ok"])

    def test_probe_of_a_public_or_loopback_address_reports_its_status(self):
        for addresses in (["93.184.216.34"], ["127.0.0.1"], ["::1"]):
            result = self.probe_at(addresses)
            self.assertEqual((result["status"], result["detail"]), (401, "HTTP 401"), addresses)

    def test_a_probe_of_this_machine_tells_ok_alone_unless_its_owner_allows_more(self):  # the third reading: any org's admin could map it
        for config in ({}, {"probe_loopback": "true"}, {"probe_loopback": 1}):
            self.set_config(**config)
            with mock.patch.object(pv.time, "sleep"):
                for addresses in (["127.0.0.1"], ["::1"], ["93.184.216.34", "127.0.0.1"]):
                    self.assertEqual(self.probe_at(addresses)["status"], None, (config, addresses))
            self.assertEqual(self.probe_at(["93.184.216.34"])["status"], 401)
        self.assertFalse(pv._loopback_told(os.path.join(self.root, "nowhere")))

    def test_one_orgs_stalled_lookups_leave_the_slots_to_the_others(self):  # the third reading: 8 dead names stopped every org
        go = threading.Event()
        self.addCleanup(go.set)
        real = pv.models.socket.getaddrinfo

        def look(host, *a, **kw):
            if host.endswith(".stuck.example"):
                go.wait(30)
                raise OSError("no answer")
            return real("127.0.0.1", *a, **kw)
        with mock.patch.object(pv.models.socket, "getaddrinfo", look), mock.patch.object(pv.models, "RESOLVE_TIMEOUT", 0.05):
            answers = [pv._resolve_for("acme", "%d.stuck.example" % n)[0] for n in range(5)]
            self.assertEqual(answers, ["slow"] * pv.ORG_LOOKUPS + ["busy"] * (5 - pv.ORG_LOOKUPS))
            with self.assertRaises(pv.ProviderError) as refused:
                pv._check_base("x", "http://more.stuck.example", False, "acme")
            self.assertEqual(refused.exception.status, 429)
            with mock.patch.object(pv.models, "RESOLVE_TIMEOUT", 20):
                kind, found = pv._resolve_for("beta", "ok.example")
                self.assertEqual((kind, set(found)), ("ok", {"127.0.0.1"}))
                go.set()
                end = time.monotonic() + 20 * busy_factor()
                while pv._looking and time.monotonic() < end:
                    time.sleep(0.01)
                self.assertEqual(pv._looking, {}, "a lookup that ends gives its place back, however late")
                self.assertEqual(pv._resolve_for("acme", "ok.example")[0], "ok")

    def test_probe_of_a_lan_address_takes_the_same_time_however_it_ends(self):
        # a fast refusal and a silent drop would otherwise tell the two apart by the caller's own clock.
        # T-11337: on a fake clock, so the check is exact (PROBE_TIMEOUT to the microsecond, not "at least") and does
        # not depend on how loaded the machine is: a probe that took twice as long would fail it
        class Clock:
            now = 1000.0

            def monotonic(self):
                return self.now

            def sleep(self, seconds):
                self.now += seconds

            def time(self):
                return self.now

        clock = Clock()

        def get_status(took, outcome):
            def call(*args):
                clock.now += took  # how long the exchange itself ran on this path
                if isinstance(outcome, Exception):
                    raise outcome
                return outcome
            return call

        paths = [(False, 0.001, ConnectionRefusedError()), (True, 0.2, 200), (False, 0.399, TimeoutError())]
        with mock.patch.object(pv, "_resolve", return_value=("ok", ["192.0.2.9"])), \
                mock.patch.object(pv, "PROBE_TIMEOUT", 0.4):
            out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "lan", KEY,
                            base_url="https://target.stand-in.invalid")
            for ok, took, outcome in paths:
                with mock.patch.object(pv, "_get_status", get_status(took, outcome)), \
                        mock.patch.object(pv, "time", clock):
                    t0 = clock.now
                    self.assertEqual(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"], ok)
                    self.assertAlmostEqual(clock.now - t0, 0.4, places=6, msg="path %r" % (outcome,))

    def probe_seconds_of_a_dripping_server(self, scheme, answer):
        listener = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(listener.close)
        stop = threading.Event()
        self.addCleanup(stop.set)

        def drip():
            conn, _ = listener.accept()
            with conn:
                for byte in answer:  # one byte per tick: no single read ever times out
                    if stop.wait(0.1):
                        return
                    try:
                        conn.sendall(bytes([byte]))
                    except OSError:
                        return
        threading.Thread(target=drip, daemon=True).start()
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "drip " + scheme, KEY,
                        base_url="%s://127.0.0.1:%d" % (scheme, listener.getsockname()[1]))
        with mock.patch.object(pv, "PROBE_TIMEOUT", 0.5):
            t0 = time.monotonic()
            self.assertFalse(pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")["ok"])
        return time.monotonic() - t0

    def test_probe_of_a_server_that_drips_its_answer_ends_at_the_timeout(self):
        self.assertLess(self.probe_seconds_of_a_dripping_server("http", b"HTTP/1.1 200 " + b"o" * 100), 4)

    def test_probe_of_a_server_that_drips_its_tls_handshake_ends_at_the_timeout(self):
        # a handshake record header promising 16 KB, then the body a byte at a time
        seconds = self.probe_seconds_of_a_dripping_server("https", b"\x16\x03\x03\x40\x00" + b"\x02" * 100)
        self.assertGreater(seconds, 0.4)  # it waited on the drip: an early TLS error would prove nothing
        self.assertLess(seconds, 4)

    def test_a_change_whose_audit_row_fails_does_not_happen(self):
        broken = mock.patch.object(self.store, "audit", side_effect=sqlite3.OperationalError("disk full"))
        with broken, self.assertRaises(sqlite3.OperationalError):
            pv.create(self.store, self.root, "m-owner", "org-a", "openai", "a", KEY, base_url=self.server.base)
        self.assertEqual(pv.list_for_org(self.store, "org-a"), [])
        self.assertEqual(os.listdir(os.path.join(self.root, "keys")), [])
        out = pv.create(self.store, self.root, "m-owner", "org-a", "openai", "a", KEY, base_url=self.server.base)
        with broken, self.assertRaises(sqlite3.OperationalError):
            pv.probe(self.store, self.root, "org-a", out["id"], "m-owner")
        self.assertIsNone(pv.list_for_org(self.store, "org-a")[0]["last_probe_at"])
        with broken, self.assertRaises(sqlite3.OperationalError):
            pv.delete(self.store, self.root, "m-owner", "org-a", out["id"])
        self.assertEqual([p["id"] for p in pv.list_for_org(self.store, "org-a")], [out["id"]])

    def test_routes_table_shape_and_scopes(self):
        table = pv.routes()
        self.assertTrue(table)
        for method, pattern, scope, handler in table:
            self.assertIn(method, ("GET", "POST", "DELETE"))
            self.assertTrue(pattern.startswith("/api/v1/orgs/{org}/providers"), pattern)
            self.assertTrue(callable(handler))
            self.assertTrue(scope.startswith(("providers:", "orgs:")), scope)
        write_scopes = {scope for m, _p, scope, _h in table if m != "GET"}
        self.assertEqual(write_scopes, {"providers:write"})

    def test_routes_cover_create_list_probe_delete(self):
        keys = set(self.routes())
        self.assertIn(("POST", "/api/v1/orgs/{org}/providers"), keys)
        self.assertIn(("GET", "/api/v1/orgs/{org}/providers"), keys)
        self.assertIn(("POST", "/api/v1/orgs/{org}/providers/{id}/probe"), keys)
        self.assertIn(("DELETE", "/api/v1/orgs/{org}/providers/{id}"), keys)

    def test_schema_applied_once_under_its_module_name(self):
        self.create_via_route("org-a", "openai", "main", base_url=self.server.base)
        self.assertEqual(self.store.query(
            "SELECT module, version FROM schema_registry WHERE module = 'providers'"), [("providers", 1)])


if __name__ == "__main__":
    unittest.main()
