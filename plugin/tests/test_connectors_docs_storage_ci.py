"""T-10540 (c11 of T-10492): the docs, storage and CI connector kinds. Each is a service definition over the http kind: a docs
connector reads and searches pages and writes one (act); a storage connector lists, downloads and uploads (upload is act);
a CI connector lists runs, reads a run's status and triggers one (act). An act is held by perms until a person's rule
allows it, so an upload or a trigger sends nothing without that yes. Every call runs against the local fake, never a real
service."""
import os
from unittest import mock

from helpers import ForemanTestCase

from fixtures import fake_docs_storage_ci as fake
from sampo.connectors import cipipeline, docs, gateway, perms, registry, storage

TOKEN = "fake-token-for-the-docs-storage-ci-tests"  # a stand-in for a secret: the tests check it is never echoed


class DocsStorageCi(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.server, self.base = fake.start()
        fake.REQUESTS.clear()
        self.path = os.path.join(self.tmp, "connectors.json")
        self.env = {"SERVICE_TOKEN": TOKEN}
        self.cfg = {"url": self.base, "allow_private": True}

    def tearDown(self):
        fake.stop(self.server)
        super().tearDown()

    def kind(self, name):
        return registry.kind(name)

    def add(self, name, kind_name):
        registry.add(self.path, name, kind_name, config=dict(self.cfg), secret_refs=("SERVICE_TOKEN",))

    def run_as(self, name, action, args, actor="role:ops"):
        return registry.get(self.path, name).call(action, args, environ=self.env, path=self.path, actor=actor)

    # the action tables: the access class of each action

    def test_an_http_success_cannot_override_a_service_refusal_on_write(self):
        for body in ('{"ok":false}', '{"error":"not saved"}'):
            receipt = {"ok": True, "body": body, "status": 200}
            with self.subTest(body=body), mock.patch.object(self.kind("http"), "call", return_value=receipt):
                self.assertFalse(docs.over_http("post", "/test", {}, {}, {})["ok"])

    def test_each_kind_registers_with_its_access_classes(self):
        docs, storage, ci = self.kind("docs"), self.kind("storage"), self.kind("cipipeline")
        self.assertEqual({k: a.access for k, a in docs.actions.items()},
                         {"get_page": "read", "search": "read", "write_page": "act"})
        self.assertEqual({k: a.access for k, a in storage.actions.items()},
                         {"list": "read", "download": "read", "upload": "act"})
        self.assertEqual({k: a.access for k, a in ci.actions.items()},
                         {"list_runs": "read", "run_status": "read", "trigger": "act"})

    # docs: read and search are answered; write is an act

    def test_a_docs_connector_reads_a_page_with_the_token(self):
        out = self.kind("docs").call("get_page", {"page": "p1"}, dict(self.cfg), self.env)
        self.assertTrue(out["ok"])
        self.assertIn("Page p1", out["body"])
        sent = fake.REQUESTS[-1]
        self.assertEqual((sent["method"], sent["path"]), ("GET", "/pages/p1"))
        self.assertEqual(sent["headers"].get("Authorization"), f"Bearer {TOKEN}")

    def test_a_docs_connector_searches_pages(self):
        out = self.kind("docs").call("search", {"query": "hello world"}, dict(self.cfg), self.env)
        self.assertTrue(out["ok"])
        self.assertIn("hello world", out["body"])
        self.assertEqual(fake.REQUESTS[-1]["path"], "/search?q=hello%20world")

    def test_a_page_name_cannot_escape_its_path(self):
        # T-12655: a slash or a backslash is refused here, not sent encoded for the server to decode (or not) as a path
        for page in ("../admin", "a\\b", "a/b"):
            with self.assertRaisesRegex(registry.ConnectorError, "slash or a backslash"):
                self.kind("docs").call("get_page", {"page": page}, dict(self.cfg), self.env)
        self.assertEqual(fake.REQUESTS, [])

    def test_an_object_key_keeps_its_slashes_as_an_encoded_name(self):  # T-12655: keys are the one place slashes are legitimate
        self.kind("storage").call("download", {"key": "reports/2026/a.txt"}, dict(self.cfg), self.env)
        self.assertEqual(fake.REQUESTS[-1]["path"], "/objects/reports%2F2026%2Fa.txt")

    def test_an_empty_page_name_is_refused_and_nothing_is_sent(self):
        with self.assertRaisesRegex(registry.ConnectorError, "page"):
            self.kind("docs").call("get_page", {"page": ""}, dict(self.cfg), self.env)
        self.assertEqual(fake.REQUESTS, [])

    def test_writing_a_docs_page_is_held_until_a_person_allows_it(self):
        self.add("wiki", "docs")
        with self.assertRaisesRegex(registry.ConnectorError, "no rule allows it"):
            self.run_as("wiki", "write_page", {"page": "p1", "body": "new text"})
        self.assertEqual([r for r in fake.REQUESTS if r["method"] == "POST"], [])

    def test_writing_a_docs_page_runs_once_a_rule_allows_it(self):
        self.add("wiki", "docs")
        perms.set_rule(self.path, "wiki", "allow", "write_page", actor="role:ops")
        out = self.run_as("wiki", "write_page", {"page": "p1", "body": "new text"})
        self.assertTrue(out["ok"])
        sent = fake.REQUESTS[-1]
        self.assertEqual((sent["method"], sent["path"]), ("POST", "/pages/p1"))
        self.assertIn("new text", sent["body"])

    # storage: list and download are reads; upload is an act

    def test_a_storage_connector_lists_and_downloads(self):
        listed = self.kind("storage").call("list", {"prefix": "hel"}, dict(self.cfg), self.env)
        self.assertEqual([o["key"] for o in listed["data"]["objects"]], ["hello.txt"])
        got = self.kind("storage").call("download", {"key": "hello.txt"}, dict(self.cfg), self.env)
        self.assertTrue(got["ok"])
        self.assertEqual(got["body"], "hello")

    def test_uploading_to_storage_is_held_until_a_person_allows_it(self):
        self.add("bucket", "storage")
        with self.assertRaisesRegex(registry.ConnectorError, "no rule allows it"):
            self.run_as("bucket", "upload", {"key": "new.txt", "body": "data"})
        self.assertEqual([r for r in fake.REQUESTS if r["method"] == "POST"], [])
        self.assertNotIn("new.txt", fake.OBJECTS)

    def test_an_allowed_upload_stores_the_object(self):
        self.add("bucket", "storage")
        perms.set_rule(self.path, "bucket", "allow", "upload", actor="role:ops")
        out = self.run_as("bucket", "upload", {"key": "new.txt", "body": "data"})
        self.assertTrue(out["ok"])
        self.assertEqual(fake.OBJECTS["new.txt"], b"data")

    # CI: list and status are reads; trigger is an act

    def test_a_ci_connector_lists_runs_and_reads_a_status(self):
        runs = self.kind("cipipeline").call("list_runs", {}, dict(self.cfg), self.env)
        self.assertEqual(runs["data"]["runs"][0]["id"], "r1")
        status = self.kind("cipipeline").call("run_status", {"run": "r1"}, dict(self.cfg), self.env)
        self.assertEqual(status["data"]["status"], "success")

    def test_triggering_a_pipeline_is_held_until_a_person_allows_it(self):
        self.add("ci", "cipipeline")
        with self.assertRaisesRegex(registry.ConnectorError, "no rule allows it"):
            self.run_as("ci", "trigger", {"pipeline": "build", "body": {}})
        self.assertEqual([r for r in fake.REQUESTS if r["method"] == "POST"], [])

    def test_an_allowed_trigger_starts_the_run(self):
        self.add("ci", "cipipeline")
        perms.set_rule(self.path, "ci", "allow", "trigger", actor="role:ops")
        out = self.run_as("ci", "trigger", {"pipeline": "build", "body": {"ref": "main"}})
        self.assertTrue(out["ok"])
        sent = fake.REQUESTS[-1]
        self.assertEqual((sent["method"], sent["path"]), ("POST", "/pipelines/build/runs"))
        self.assertIn('"ref": "main"', sent["body"])

    def test_an_explicit_empty_text_body_is_a_post_with_nothing_in_it(self):
        out = self.kind("docs").call("write_page", {"page": "p1", "body": ""}, dict(self.cfg), self.env)
        self.assertTrue(out["ok"])
        sent = fake.REQUESTS[-1]
        self.assertEqual((sent["method"], sent["path"], sent["body"]), ("POST", "/pages/p1", ""))

    def test_a_write_with_no_body_is_refused_and_nothing_is_sent(self):
        for args in ({"page": "p1"}, {"page": "p1", "body": None}):
            with self.assertRaisesRegex(registry.ConnectorError, "body"):
                self.kind("docs").call("write_page", args, dict(self.cfg), self.env)
        self.assertEqual(fake.REQUESTS, [])

    def test_an_upload_with_no_body_is_refused_and_nothing_is_sent(self):
        with self.assertRaisesRegex(registry.ConnectorError, "body"):
            self.kind("storage").call("upload", {"key": "k", "body": None}, dict(self.cfg), self.env)
        self.assertEqual(fake.REQUESTS, [])
        self.assertNotIn("k", fake.OBJECTS)

    def test_a_dot_segment_name_is_refused_and_nothing_is_sent(self):
        for page in (".", ".."):
            with self.assertRaisesRegex(registry.ConnectorError, "dot"):
                self.kind("docs").call("get_page", {"page": page}, dict(self.cfg), self.env)
        self.assertEqual(fake.REQUESTS, [])

    def test_a_read_through_the_connector_is_held_without_a_rule(self):
        self.add("bucket", "storage")
        with self.assertRaisesRegex(registry.ConnectorError, "no rule allows it"):
            self.run_as("bucket", "list", {"prefix": ""})
        self.assertEqual(fake.REQUESTS, [])
        perms.set_rule(self.path, "bucket", "allow", "list", actor="role:ops")
        self.assertTrue(self.run_as("bucket", "list", {"prefix": ""})["ok"])

    def test_a_docs_page_read_through_the_connector_is_held_without_a_rule(self):
        self.add("wiki", "docs")
        with self.assertRaisesRegex(registry.ConnectorError, "no rule allows it"):
            self.run_as("wiki", "get_page", {"page": "p1"})
        self.assertEqual(fake.REQUESTS, [])
        perms.set_rule(self.path, "wiki", "allow", "get_page", actor="role:ops")
        self.assertTrue(self.run_as("wiki", "get_page", {"page": "p1"})["ok"])

    def test_a_body_nested_too_deep_to_parse_is_returned_with_no_data(self):
        # json.loads raises RecursionError (not ValueError) on a deep nest: the answer must still come back, data None
        deep = "[" * 5_000_000 + "]" * 5_000_000  # Python 3.14 follows the C stack: 100,000 parse on a large one
        answer = {"ok": True, "status": 200, "body": deep, "truncated": False}
        with mock.patch.object(registry.kind("http"), "call", return_value=answer):
            out = docs.over_http("get", "/pages/p1", None, dict(self.cfg), self.env)
        self.assertTrue(out["ok"])
        self.assertIsNone(out["data"])

    def test_the_token_is_never_in_a_result(self):
        out = self.kind("cipipeline").call("list_runs", {}, dict(self.cfg), self.env)
        self.assertNotIn(TOKEN, repr(out))

    def test_a_truncated_response_does_not_look_like_a_complete_result(self):
        answer = {"ok": True, "status": 200, "body": '{"items":[]}', "truncated": True}
        with mock.patch.object(registry.kind("http"), "call", return_value=answer):
            out = self.kind("docs").call("get_page", {"page": "p1"}, self.cfg, self.env)
        self.assertIsNone(out["data"])

    def test_an_allowed_write_still_waits_for_gateway_approval(self):
        self.add("wiki", "docs")
        perms.set_rule(self.path, "wiki", "allow", "write_page", actor="role:ops")
        held = gateway.call(self.path, "wiki", "write_page", {"page": "p1", "body": "new"}, "role:ops",
                            environ=self.env)
        self.assertEqual(held.status, "pending")
        self.assertEqual(fake.REQUESTS, [])
        self.assertEqual(gateway.answer(self.path, held.event_id, False).status, "denied")
        self.assertEqual(fake.REQUESTS, [])
