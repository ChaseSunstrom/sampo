"""T-10529 (c1 of T-10492): the connector registry. A kind registers with read, act and send actions; `add` stores a
connector in connectors.json with the names of its secrets and never a value; `sampo connect list` and `show` print it;
an unknown kind, action or secret is refused by name. The fake kind records its calls in memory."""
import json
import os
import sys
import types
from unittest import mock

from helpers import ForemanTestCase

from sampo.connectors import cmd as connect_cmd, fake, perms, registry

TOKEN = "sk-live-0123456789abcdefABCDEF"  # pragma: allowlist secret


class Store(ForemanTestCase):
    """The registry on its own: a store path in the test's folder."""

    def setUp(self):
        super().setUp()
        self.path = os.path.join(self.tmp, "connectors.json")
        fake.reset()

    def test_the_fake_kind_registers_with_read_act_and_send(self):
        kind = registry.kind("fake")
        self.assertEqual({a.access for a in kind.actions.values()}, {"read", "act", "send"})
        self.assertEqual(kind.actions["read"].params, ("key",))
        self.assertIn("fake", registry.kinds())

    def test_an_action_with_an_unknown_access_is_refused(self):
        with self.assertRaisesRegex(registry.ConnectorError, "write"):
            registry.Action("write", ())

    def test_add_stores_the_secret_name_and_no_value(self):
        with mock.patch.dict(os.environ, {"FAKE_TOKEN": TOKEN}):
            conn = registry.add(self.path, "ops", "fake", config={"room": "general", "limit": 3}, secret_refs=["FAKE_TOKEN"])
        self.assertEqual((conn.name, conn.kind, conn.secret_refs), ("ops", "fake", ("FAKE_TOKEN",)))
        with open(self.path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("FAKE_TOKEN", text)
        self.assertNotIn(TOKEN, text)
        self.assertEqual(json.loads(text)["connectors"]["ops"],
                         {"kind": "fake", "config": {"room": "general", "limit": 3}, "secret_refs": ["FAKE_TOKEN"]})
        self.assertEqual(oct(os.stat(self.path).st_mode & 0o777), "0o600")

    def test_a_pasted_secret_value_is_refused_and_never_echoed(self):
        with self.assertRaises(registry.ConnectorError) as cm:
            registry.add(self.path, "ops", "fake", secret_refs=[TOKEN])
        self.assertNotIn(TOKEN, str(cm.exception))
        self.assertIn("NAME", str(cm.exception))
        self.assertFalse(os.path.exists(self.path), "nothing was written")

    def test_a_secret_in_the_config_is_refused_and_never_echoed(self):
        with self.assertRaises(registry.ConnectorError) as cm:
            registry.add(self.path, "ops", "fake", config={"api_key": TOKEN})
        self.assertNotIn(TOKEN, str(cm.exception))
        self.assertIn("api_key", str(cm.exception))
        self.assertFalse(os.path.exists(self.path))

    def test_config_holds_plain_values_only(self):
        with self.assertRaisesRegex(registry.ConnectorError, "room"):
            registry.add(self.path, "ops", "fake", config={"room": ["a", "b"]})

    def test_an_unknown_kind_is_refused_by_name(self):
        with self.assertRaises(registry.ConnectorError) as cm:
            registry.add(self.path, "ops", "carrier-pigeon")
        self.assertIn("carrier-pigeon", str(cm.exception))
        self.assertIn("fake", str(cm.exception), "it names the kinds there are")
        self.assertFalse(os.path.exists(self.path))

    def test_an_unknown_action_is_refused_by_name_and_runs_nothing(self):
        conn = registry.add(self.path, "ops", "fake")
        with self.assertRaises(registry.ConnectorError) as cm:
            conn.call("delete-everything", {}, {}, path=self.path, actor="task:T-1")
        self.assertIn("delete-everything", str(cm.exception))
        self.assertEqual(fake.CALLS, [])

    def test_a_name_must_be_plain_and_new(self):
        registry.add(self.path, "ops", "fake")
        with self.assertRaisesRegex(registry.ConnectorError, "ops"):
            registry.add(self.path, "ops", "fake")
        for bad in ("", "a b", "../x", "x" * 65, "-x"):
            with self.subTest(bad=bad), self.assertRaises(registry.ConnectorError):
                registry.add(self.path, bad, "fake")

    def test_get_and_list_read_the_store_back(self):
        registry.add(self.path, "b-chat", "fake", secret_refs=["B_TOKEN"])
        registry.add(self.path, "a-chat", "fake")
        self.assertEqual([x.name for x in registry.list_all(self.path)], ["a-chat", "b-chat"])
        self.assertEqual(registry.get(self.path, "b-chat").secret_refs, ("B_TOKEN",))
        self.assertEqual(sorted(registry.get(self.path, "a-chat").actions), ["act", "read", "send"])
        with self.assertRaisesRegex(registry.ConnectorError, "nope"):
            registry.get(self.path, "nope")
        self.assertEqual(registry.list_all(os.path.join(self.tmp, "none.json")), [])

    def test_a_torn_store_is_refused_not_overwritten(self):
        with open(self.path, "w") as f:
            f.write('{"connectors": {"ops": ')
        with self.assertRaisesRegex(registry.ConnectorError, "connectors.json"):
            registry.add(self.path, "new", "fake")
        with open(self.path) as f:
            self.assertEqual(f.read(), '{"connectors": {"ops": ')

    def test_a_stored_connector_of_a_kind_that_is_gone_is_listed_not_hidden(self):
        with open(self.path, "w") as f:
            json.dump({"connectors": {"old": {"kind": "retired", "config": {}, "secret_refs": []}}}, f)
        [conn] = registry.list_all(self.path)
        self.assertEqual((conn.name, conn.kind, conn.actions), ("old", "retired", {}))
        with self.assertRaisesRegex(registry.ConnectorError, "retired"):
            conn.call("read", {}, {}, path=self.path, actor="task:T-1")

    def test_add_lists_no_actions_of_a_dynamic_kind_so_its_server_never_starts(self):  # T-10535: the stored command
        kind = registry.kind("fake")
        with mock.patch.object(type(kind), "dynamic", True, create=True), \
                mock.patch.object(type(kind), "actions_for", side_effect=AssertionError("spawned at add")) as spawn:
            conn = registry.add(self.path, "ops", "fake", secret_refs=["FAKE_TOKEN"])
            self.assertEqual(connect_cmd.describe(conn, spawn=False)["actions"], {})
            self.assertEqual(spawn.call_count, 0)
            with self.assertRaises(AssertionError):
                connect_cmd.describe(conn)

    def test_call_passes_the_declared_secrets_and_only_those(self):
        conn = registry.add(self.path, "ops", "fake", config={"room": "general"}, secret_refs=["FAKE_TOKEN"])
        perms.set_rule(self.path, "ops", "allow", "*")
        out = conn.call("send", {"to": "bob", "text": "hi"}, {"FAKE_TOKEN": TOKEN, "HOME": "/root", "OTHER": "x"},
                        path=self.path, actor="task:T-1")
        self.assertEqual(out["ok"], True)
        [call] = fake.CALLS
        self.assertEqual((call["action"], call["args"], call["cfg"]), ("send", {"to": "bob", "text": "hi"}, {"room": "general"}))
        self.assertEqual(call["env"], {"FAKE_TOKEN": TOKEN})

    def test_a_missing_secret_is_a_named_refused_call(self):
        conn = registry.add(self.path, "ops", "fake", secret_refs=["FAKE_TOKEN"])
        perms.set_rule(self.path, "ops", "allow", "*")
        with self.assertRaises(registry.ConnectorError) as cm:
            conn.call("read", {"key": "k"}, {}, path=self.path, actor="task:T-1")
        self.assertIn("FAKE_TOKEN", str(cm.exception))
        self.assertEqual(fake.CALLS, [])

    def test_a_call_no_rule_allows_is_refused_and_runs_nothing(self):
        conn = registry.add(self.path, "ops", "fake")
        perms.set_rule(self.path, "ops", "deny", "act")
        for actor in ("task:T-1", "*"):
            with self.subTest(actor=actor), self.assertRaises(registry.ConnectorError):
                conn.call("read", {"key": "k"}, {}, path=self.path, actor=actor)
        with self.assertRaisesRegex(registry.ConnectorError, "deny"):
            conn.call("act", {"key": "k", "value": "v"}, {}, path=self.path, actor="task:T-1")
        self.assertEqual(fake.CALLS, [])

    def test_the_fake_reads_back_what_it_was_told_to_act_on(self):
        conn = registry.add(self.path, "ops", "fake")
        perms.set_rule(self.path, "ops", "allow", "*")
        conn.call("act", {"key": "k", "value": "v"}, {}, path=self.path, actor="task:T-1")
        self.assertEqual(conn.call("read", {"key": "k"}, {}, path=self.path, actor="task:T-1")["value"], "v")
        self.assertEqual([c["action"] for c in fake.CALLS], ["act", "read"])


class Modules(ForemanTestCase):
    """cmd.MODULES: a later child's module is listed up front and skipped until it exists."""

    def test_a_module_not_there_yet_is_skipped_but_a_broken_one_is_not(self):
        self.assertIn("sampo.connectors.perms", connect_cmd.MODULES)
        self.assertIn("sampo.connectors.gateway", connect_cmd.MODULES)
        mod = types.ModuleType("sampo.connectors.later")
        mod.SUBCOMMANDS = {"later": lambda args, words: 0}
        with mock.patch.object(connect_cmd, "MODULES", ("sampo.connectors.nothere", "sampo.connectors.later")), \
                mock.patch.dict(sys.modules, {"sampo.connectors.later": mod}):
            self.assertIn("later", connect_cmd.subcommands())
        gone = ModuleNotFoundError("No module named 'other_dep'", name="other_dep")  # the module is there, a dependency is not
        with mock.patch.object(connect_cmd, "MODULES", ("sampo.connectors.broken",)), \
                mock.patch.object(connect_cmd.importlib, "import_module", side_effect=gone):
            with self.assertRaises(ModuleNotFoundError):
                connect_cmd.subcommands()

    def test_the_builtin_subcommands_are_there_whatever_the_modules_hold(self):
        with mock.patch.object(connect_cmd, "MODULES", ()):
            self.assertEqual(sorted(connect_cmd.subcommands()), ["add", "kinds", "list", "show"])


class Verb(ForemanTestCase):
    """sampo connect through the CLI."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.env = {"FAKE_TOKEN": TOKEN}

    def store(self):
        out = self.fm("connect", "list", "--json").stdout
        return json.loads(out)

    def test_add_list_and_show(self):
        self.fm("connect", "add", "ops", "--kind", "fake", "--secret", "FAKE_TOKEN", "--set", "room=general", "--set", "limit=3",
                env=self.env)
        listed = self.fm("connect", "list").stdout
        self.assertIn("ops", listed)
        self.assertIn("fake", listed)
        shown = self.fm("connect", "show", "ops").stdout
        for part in ("ops", "fake", "FAKE_TOKEN", "room", "general", "read", "act", "send"):
            self.assertIn(part, shown)
        data = json.loads(self.fm("connect", "show", "ops", "--json").stdout)
        self.assertEqual(data["config"], {"room": "general", "limit": 3})
        self.assertEqual(data["secret_refs"], ["FAKE_TOKEN"])
        self.assertEqual(data["actions"]["send"]["access"], "send")

    def test_the_stored_file_and_every_output_hold_no_secret_value(self):
        added = self.fm("connect", "add", "ops", "--kind", "fake", "--secret", "FAKE_TOKEN", env=self.env)
        outs = [added.stdout + added.stderr, self.fm("connect", "list", env=self.env).stdout,
                self.fm("connect", "show", "ops", env=self.env).stdout]
        path = os.path.join(self.project().dir, "connectors.json")
        with open(path, encoding="utf-8") as f:
            outs.append(f.read())
        for text in outs:
            self.assertNotIn(TOKEN, text)
        self.assertIn("FAKE_TOKEN", outs[-1])

    def test_a_pasted_value_for_secret_is_refused_without_echo(self):
        r = self.fm("connect", "add", "ops", "--kind", "fake", "--secret", TOKEN, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn(TOKEN, r.stdout + r.stderr)
        self.assertEqual(self.store()["connectors"], [])

    def test_an_unknown_kind_is_refused_by_name(self):
        r = self.fm("connect", "add", "ops", "--kind", "carrier-pigeon", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("carrier-pigeon", r.stdout + r.stderr)

    def test_show_of_an_unknown_connector_is_refused_by_name(self):
        r = self.fm("connect", "show", "ghost", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("ghost", r.stdout + r.stderr)

    def test_an_unknown_subcommand_is_refused_by_name_and_lists_the_known(self):
        r = self.fm("connect", "teleport", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("teleport", r.stdout + r.stderr)
        self.assertIn("add", r.stdout + r.stderr)

    def test_kinds_lists_each_kind_with_its_actions(self):
        text = self.fm("connect", "kinds").stdout
        self.assertIn("fake", text)
        self.assertIn("send", text)

    def test_list_with_none_says_so(self):
        self.assertIn("No connectors", self.fm("connect", "list").stdout)

    def test_json_and_project_flags_work_after_the_subcommand(self):
        slug = self.project().slug
        data = json.loads(self.fm("connect", "list", "--json", "-p", slug).stdout)
        self.assertEqual(data["connectors"], [])

    def project(self):
        from sampo import core as c
        return c.find_project(self.repo)
