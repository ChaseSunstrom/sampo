"""T-10563 (k2 of T-10493): the four setting layers. A value is set on the machine, organization, project or task layer;
the narrowest layer that sets a key wins, an unset key falls back one layer, and explain() lists every layer's value
with the default. A bad value is refused before any write, layer files hold only the keys set, every change is one
line in state/config/log.jsonl, and a key with an adapter reads and writes through it. The organization layer goes
through layers.org_provider, swapped here for a fake."""
import json
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo.knobs import layers as L
from sampo.knobs import registry as r


class FakeOrgs:
    """An org_provider stand-in: an in-memory organization store that records every write."""

    def __init__(self, values=None):
        self.values = {k: dict(v) for k, v in (values or {}).items()}
        self.writes = []
        self.reads = []

    def read(self, org):
        self.reads.append(org)
        return dict(self.values.get(org, {}))

    def write(self, org, key, value):
        self.writes.append((org, key, value))
        self.values.setdefault(org, {})[key] = value

    def unset(self, org, key):
        self.values.get(org, {}).pop(key, None)

    def orgs(self):
        return sorted(self.values)


class FakeAdapter:
    """A store the machine layer reads and writes through (the old settings store, here a dict). It records the
    project argument of every call: the machine layer is one per machine, so it must be None."""

    def __init__(self, store=None):
        self.store = dict(store or {})
        self.writes = []
        self.unsets = []
        self.seen_p = []

    def read(self, p):
        self.seen_p.append(p)
        return self.store.get("value", L.MISSING)

    def write(self, p, value):
        self.seen_p.append(p)
        self.writes.append(value)
        self.store["value"] = value

    def unset(self, p):
        self.seen_p.append(p)
        self.unsets.append(p)
        self.store.pop("value", None)


class Layers(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.reg = r.Registry()
        self.reg.register(r.Knob(key="spend.cap", type="int", default=5, doc="caps the day spend", lo=1, hi=100))
        self.reg.register(r.Knob(key="autonomy.level", type="choice", default="ask", doc="how much runs unattended",
                                 choices=("ask", "auto")))
        self.reg.register(r.Knob(key="drive.on", type="bool", default=False, doc="keeps working the queue"))
        self.orgs = FakeOrgs()
        patches = [mock.patch.object(L, "REG", self.reg), mock.patch.object(L, "org_provider", self.orgs),
                   mock.patch.dict(L.ADAPTERS, {}, clear=True),
                   mock.patch.dict(L.PROJECT_ADAPTERS, {}, clear=True)]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def state(self, *parts):
        return os.path.join(self.home, "state", "config", *parts)

    def read_json(self, *parts):
        with open(self.state(*parts), encoding="utf-8") as fh:
            return json.load(fh)

    def values_on_four_layers(self):
        L.set("machine", "spend.cap", 10)
        L.set("org", "spend.cap", 20, org="acme")
        L.set("project", "spend.cap", 30, p="fm")
        L.set("task", "spend.cap", 40, task="T-42")


class FixtureIsolation(ForemanTestCase):
    def test_real_project_adapter_cannot_take_over_a_fake_registry(self):
        adapter = mock.Mock()
        with mock.patch.dict(L.PROJECT_ADAPTERS, {"drive.on": adapter}):
            fixture = Files("test_project_file_under_state_config")
            result = unittest.TestResult()
            fixture.run(result)
            self.assertTrue(result.wasSuccessful(), (result.failures, result.errors))
            self.assertFalse(adapter.mock_calls)
            self.assertIs(L.PROJECT_ADAPTERS["drive.on"], adapter)


class Precedence(Layers):
    def test_narrowest_layer_wins(self):
        self.values_on_four_layers()
        full = L.resolve("spend.cap", p="fm", task="T-42", org="acme")
        self.assertEqual((full.value, full.layer), (40, "task"))
        no_task = L.resolve("spend.cap", p="fm", org="acme")
        self.assertEqual((no_task.value, no_task.layer), (30, "project"))
        no_project = L.resolve("spend.cap", org="acme")
        self.assertEqual((no_project.value, no_project.layer), (20, "org"))
        machine_only = L.resolve("spend.cap")
        self.assertEqual((machine_only.value, machine_only.layer), (10, "machine"))

    def test_chain_lists_every_layer_that_sets_it_narrowest_first(self):
        self.values_on_four_layers()
        res = L.resolve("spend.cap", p="fm", task="T-42", org="acme")
        self.assertEqual(res.chain, (("task", 40), ("project", 30), ("org", 20), ("machine", 10)))
        self.assertEqual(res.default, 5)

    def test_chain_skips_layers_that_do_not_set_the_key(self):
        L.set("machine", "spend.cap", 10)
        L.set("task", "spend.cap", 40, task="T-42")
        res = L.resolve("spend.cap", p="fm", task="T-42", org="acme")
        self.assertEqual(res.chain, (("task", 40), ("machine", 10)))

    def test_unset_falls_back_one_layer(self):
        self.values_on_four_layers()
        L.unset("task", "spend.cap", task="T-42")
        self.assertEqual(L.resolve("spend.cap", p="fm", task="T-42", org="acme").value, 30)
        L.unset("project", "spend.cap", p="fm")
        res = L.resolve("spend.cap", p="fm", task="T-42", org="acme")
        self.assertEqual((res.value, res.layer), (20, "org"))

    def test_nothing_set_gives_the_default(self):
        res = L.resolve("spend.cap", p="fm", task="T-42", org="acme")
        self.assertEqual((res.value, res.layer, res.chain, res.default), (5, "default", (), 5))

    def test_resolve_unknown_key_refused(self):
        with self.assertRaises(L.Refused) as cm:
            L.resolve("nope.here")
        self.assertIn("nope.here", str(cm.exception))

    def test_explain_lists_every_layer_with_the_default(self):
        self.values_on_four_layers()
        rows = L.explain("spend.cap", p="fm", task="T-42", org="acme")
        self.assertEqual(rows, [("task", 40, True), ("project", 30, True), ("org", 20, True), ("machine", 10, True),
                                ("default", 5, False)])
        bare = L.explain("spend.cap")
        self.assertEqual(bare, [("task", None, False), ("project", None, False), ("org", None, False),
                                ("machine", 10, True), ("default", 5, False)])


class Refusals(Layers):
    def assert_nothing_written(self):
        self.assertFalse(os.path.exists(self.state()), "no state folder was made")
        self.assertEqual(self.orgs.writes, [])

    def test_bad_value_refused_before_any_write(self):
        with self.assertRaises(L.Refused) as cm:
            L.set("machine", "spend.cap", "lots")
        self.assertIn("spend.cap", str(cm.exception))
        self.assert_nothing_written()

    def test_unreadable_layer_refused_before_the_write_lands(self):
        os.makedirs(self.state("task"))
        with open(self.state("task", "T-42.json"), "w", encoding="utf-8") as fh:
            fh.write("{bad")
        with self.assertRaises(L.Refused):
            L.set("project", "spend.cap", 9, p="fm", task="T-42")
        with self.assertRaises(L.Refused):
            L.unset("project", "spend.cap", p="fm", task="T-42")
        self.assertFalse(os.path.exists(self.state("project", "fm.json")), "no project file was written")
        self.assertFalse(os.path.exists(self.state("log.jsonl")), "no change was logged")

    def test_token_shaped_list_item_refused_and_never_logged(self):
        token = "sk-" + "a" * 40
        self.reg.register(r.Knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(L.Refused) as cm:
            L.set("machine", "x.items", [token])
        self.assertNotIn(token, str(cm.exception))
        self.assert_nothing_written()

    def test_long_plain_list_item_still_accepted(self):
        self.reg.register(r.Knob(key="x.items", type="list", default=[], doc="a list of names"))
        res = L.set("machine", "x.items", ["a" * 70])
        self.assertEqual(res.value, ["a" * 70])

    def test_bad_choice_names_the_choices(self):
        with self.assertRaises(L.Refused) as cm:
            L.set("org", "autonomy.level", "sometimes", org="acme")
        self.assertIn("ask", str(cm.exception))
        self.assertIn("auto", str(cm.exception))
        self.assert_nothing_written()

    def test_refusals_never_echo_the_bad_name_or_value(self):
        # T-10867: a refusal names the rule (the shape it wants), never the value passed in
        token = "TOKEN VALUE:42"
        for layer, kw in (("org", {"org": token}), ("project", {"p": token}), ("task", {"task": token})):
            with self.assertRaises(L.Refused, msg=layer) as cm:
                L.set(layer, "spend.cap", 3, **kw)
            self.assertNotIn(token, str(cm.exception), layer)
        with self.assertRaises(L.Refused) as cm:
            L.set("machine", "spend.cap", token)
        self.assertNotIn(token, str(cm.exception))
        with self.assertRaises(L.Refused) as cm:
            L.set(token, "spend.cap", 3)
        self.assertNotIn(token, str(cm.exception))
        with self.assertRaises(L.Refused) as cm:
            L.set("org", "autonomy.level", token, org="acme")
        self.assertNotIn(token, str(cm.exception))
        self.assert_nothing_written()

    def test_bad_value_with_adapter_is_refused_before_the_adapter_writes(self):
        adapter = FakeAdapter()
        L.ADAPTERS["spend.cap"] = adapter
        with self.assertRaises(L.Refused):
            L.set("machine", "spend.cap", 999)
        self.assertEqual(adapter.writes, [])

    def test_unknown_key_refused(self):
        with self.assertRaises(L.Refused) as cm:
            L.set("machine", "no.such", 1)
        self.assertIn("no.such", str(cm.exception))
        self.assert_nothing_written()

    def test_unknown_layer_refused(self):
        with self.assertRaises(L.Refused):
            L.set("galaxy", "spend.cap", 3)
        self.assert_nothing_written()

    def test_project_layer_needs_a_project(self):
        with self.assertRaises(L.Refused) as cm:
            L.set("project", "spend.cap", 3)
        self.assertIn("project", str(cm.exception))
        self.assert_nothing_written()

    def test_org_layer_needs_an_organization(self):
        with self.assertRaises(L.Refused):
            L.set("org", "spend.cap", 3)
        self.assert_nothing_written()

    def test_task_layer_needs_a_task_id(self):
        with self.assertRaises(L.Refused):
            L.set("task", "spend.cap", 3)
        self.assert_nothing_written()

    def test_a_path_in_a_name_is_refused(self):
        for bad in ("../escape", "a/b", ""):
            with self.assertRaises(L.Refused, msg=bad):
                L.set("project", "spend.cap", 3, p=bad)
        with self.assertRaises(L.Refused):
            L.set("task", "spend.cap", 3, task="../T-1")
        self.assert_nothing_written()

    def test_a_trailing_newline_in_a_name_is_refused(self):
        with self.assertRaises(L.Refused):
            L.set("project", "spend.cap", 3, p="fm\n")
        with self.assertRaises(L.Refused):
            L.resolve("spend.cap", p="fm\n")
        with self.assertRaises(L.Refused):
            L.set("task", "spend.cap", 3, task="T-42\n")
        self.assert_nothing_written()

    def test_value_is_cleaned_before_it_is_stored(self):
        L.set("machine", "drive.on", "yes")
        self.assertIs(L.resolve("drive.on").value, True)
        self.assertIs(self.read_json("machine.json")["drive.on"], True)


class Files(Layers):
    def test_machine_file_holds_only_the_keys_set(self):
        L.set("machine", "spend.cap", 10)
        self.assertEqual(self.read_json("machine.json"), {"spend.cap": 10})

    def test_project_file_under_state_config(self):
        L.set("project", "drive.on", True, p="fm")
        self.assertEqual(self.read_json("project", "fm.json"), {"drive.on": True})

    def test_task_file_under_state_config(self):
        L.set("task", "spend.cap", 40, task="T-42")
        self.assertEqual(self.read_json("task", "T-42.json"), {"spend.cap": 40})

    def test_setting_a_value_never_writes_the_defaults(self):
        L.set("project", "spend.cap", 9, p="fm")
        self.assertEqual(self.read_json("project", "fm.json"), {"spend.cap": 9})

    def test_unset_removes_the_key_and_an_empty_file(self):
        L.set("project", "spend.cap", 9, p="fm")
        L.set("project", "drive.on", True, p="fm")
        L.unset("project", "spend.cap", p="fm")
        self.assertEqual(self.read_json("project", "fm.json"), {"drive.on": True})
        L.unset("project", "drive.on", p="fm")
        self.assertFalse(os.path.exists(self.state("project", "fm.json")))

    def test_a_file_removed_by_another_session_is_not_an_error(self):
        L.set("project", "spend.cap", 9, p="fm")
        real_remove = os.remove

        def removed_elsewhere(path):
            real_remove(path)
            raise FileNotFoundError(path)

        with mock.patch.object(L.os, "remove", removed_elsewhere):
            L.unset("project", "spend.cap", p="fm")
        self.assertFalse(os.path.exists(self.state("project", "fm.json")))

    def test_a_layer_file_write_holds_its_lock(self):
        seen = []
        real_lock_wait = L.core.lock_wait

        def spy(path, timeout):
            self.assertEqual(timeout, 5.0)
            seen.append(path)
            return real_lock_wait(path, timeout)

        with mock.patch.object(L.core, "lock_wait", spy):
            L.set("project", "drive.on", True, p="fm")
        self.assertEqual(seen, [self.state("pins.json") + ".lock", self.state("project", "fm.json") + ".lock"])

    def test_unset_of_an_unset_key_is_a_no_op(self):
        res = L.unset("task", "spend.cap", task="T-42")
        self.assertEqual(res.value, 5)
        self.assertFalse(os.path.exists(self.state("task", "T-42.json")))

    def test_default_org_provider_is_the_file_layer(self):
        with mock.patch.object(L, "org_provider", L.FileOrgProvider()):
            L.set("org", "spend.cap", 20, org="acme")
            self.assertEqual(self.read_json("org", "acme.json"), {"spend.cap": 20})
            self.assertEqual(L.resolve("spend.cap", org="acme").layer, "org")


class ProviderNames(Layers):
    def test_the_file_org_provider_refuses_a_path_as_a_name(self):
        L.set("machine", "spend.cap", 10)
        prov = L.FileOrgProvider()
        with self.assertRaises(L.Refused):
            prov.unset("../machine", "spend.cap")
        with self.assertRaises(L.Refused):
            prov.write("../machine", "spend.cap", 99)
        self.assertEqual(self.read_json("machine.json"), {"spend.cap": 10}, "the machine file is untouched")


class Log(Layers):
    def log_lines(self):
        with open(self.state("log.jsonl"), encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def test_one_log_line_per_change(self):
        L.set("machine", "spend.cap", 10, who="tester", why="tighter day")
        L.set("project", "drive.on", True, p="fm", who="tester")
        L.unset("machine", "spend.cap", who="tester", why="back to default")
        lines = self.log_lines()
        self.assertEqual(len(lines), 3)
        self.assertEqual([(x["layer"], x["key"]) for x in lines],
                         [("machine", "spend.cap"), ("project", "drive.on"), ("machine", "spend.cap")])
        self.assertEqual(lines[0]["value"], 10)
        self.assertEqual(lines[0]["who"], "tester")
        self.assertEqual(lines[0]["why"], "tighter day")
        self.assertIsNone(lines[2]["value"])

    def test_a_refused_change_logs_nothing(self):
        with self.assertRaises(L.Refused):
            L.set("machine", "spend.cap", "lots")
        self.assertFalse(os.path.exists(self.state("log.jsonl")))


class Adapters(Layers):
    def test_machine_layer_reads_and_writes_through_the_adapter(self):
        adapter = FakeAdapter()
        L.ADAPTERS["spend.cap"] = adapter
        res = L.set("machine", "spend.cap", 12)
        self.assertEqual(adapter.writes, [12])
        self.assertEqual(res.value, 12)
        self.assertFalse(os.path.exists(self.state("machine.json")), "the adapter, not the file, holds the machine value")
        self.assertEqual(L.resolve("spend.cap").value, 12)

    def test_unset_goes_through_the_adapter_too(self):
        adapter = FakeAdapter({"value": 12})
        L.ADAPTERS["spend.cap"] = adapter
        L.unset("machine", "spend.cap")
        self.assertEqual(len(adapter.unsets), 1)
        self.assertEqual(L.resolve("spend.cap").value, 5)

    def test_machine_adapter_is_called_without_a_project(self):
        adapter = FakeAdapter()
        L.ADAPTERS["spend.cap"] = adapter
        L.set("machine", "spend.cap", 12, p="fm")
        self.assertEqual(L.resolve("spend.cap", p="fm").value, 12)
        self.assertEqual(L.resolve("spend.cap").value, 12, "a plain resolve sees the same machine value")
        L.unset("machine", "spend.cap", p="fm")
        self.assertEqual(set(adapter.seen_p), {None})

    def test_adapter_only_covers_the_machine_layer(self):
        L.ADAPTERS["spend.cap"] = FakeAdapter()
        L.set("project", "spend.cap", 9, p="fm")
        self.assertEqual(self.read_json("project", "fm.json"), {"spend.cap": 9})

    def test_key_without_adapter_keeps_its_machine_value_in_the_file(self):
        L.set("machine", "drive.on", True)
        self.assertEqual(self.read_json("machine.json"), {"drive.on": True})


class Org(Layers):
    def test_org_provider_swapped_for_a_fake(self):
        self.orgs.values["acme"] = {"autonomy.level": "auto"}
        res = L.set("org", "spend.cap", 20, org="acme", who="tester")
        self.assertEqual(self.orgs.writes, [("acme", "spend.cap", 20)])
        self.assertEqual(res.value, 20)
        self.assertEqual(L.resolve("spend.cap", org="acme").layer, "org")
        self.assertEqual(L.resolve("autonomy.level", org="acme").value, "auto")
        self.assertFalse(os.path.exists(self.state("org", "acme.json")), "the fake holds the org layer, not a file")

    def test_org_values_come_from_the_provider_read(self):
        self.orgs.values["acme"] = {"spend.cap": 33}
        self.assertEqual(L.resolve("spend.cap", org="acme").value, 33)
        self.assertIn("acme", self.orgs.reads)


class Hardening(Layers):
    """T-10870: a resolve stops at the layer that answers, so an unreadable layer below it blocks nothing; an unreadable
    layer above it, or none answering, still refuses; a folder that cannot be made is a Refused; and a project or
    organization name that differs from another only by case is refused, since a case-blind disk would share its file."""

    def corrupt_org(self):
        self.orgs.read = mock.Mock(side_effect=L.Refused("layer file cannot be read: fix it or remove it"))

    def test_corrupt_org_file_does_not_block_a_task_answer(self):
        L.set("task", "spend.cap", 40, task="T-42")
        self.corrupt_org()
        res = L.resolve("spend.cap", p="fm", task="T-42", org="acme")
        self.assertEqual((res.value, res.layer), (40, "task"))
        self.assertEqual(res.chain, (("task", 40),), "the unreadable org layer is left out of the chain")

    def test_corrupt_org_file_does_not_block_a_project_answer(self):
        L.set("project", "spend.cap", 30, p="fm")
        self.corrupt_org()
        res = L.resolve("spend.cap", p="fm", task="T-42", org="acme")
        self.assertEqual((res.value, res.layer), (30, "project"))

    def test_corrupt_org_file_above_the_answer_still_refuses(self):
        L.set("machine", "spend.cap", 10)
        self.corrupt_org()
        with self.assertRaises(L.Refused):
            L.resolve("spend.cap", org="acme")

    def test_corrupt_org_file_with_nothing_set_above_it_still_refuses(self):
        L.set("machine", "spend.cap", 10)
        self.corrupt_org()
        with self.assertRaises(L.Refused):
            L.resolve("spend.cap", task="T-42", org="acme")

    def test_corrupt_org_file_is_still_named_by_explain(self):
        self.corrupt_org()
        with self.assertRaises(L.Refused):
            L.explain("spend.cap", org="acme")

    def test_folder_that_cannot_be_made_is_refused_not_raw(self):
        with mock.patch.object(os, "makedirs", side_effect=PermissionError(13, "Permission denied")):
            with self.assertRaises(L.Refused) as cm:
                L.set("project", "spend.cap", 3, p="fm")
        self.assertIsInstance(cm.exception, L.Refused)
        self.assertIn("cannot be made", str(cm.exception))
        self.assertFalse(os.path.exists(self.state("project", "fm.json")))

    def test_folder_that_cannot_be_made_for_the_machine_layer_is_refused(self):
        with mock.patch.object(os, "makedirs", side_effect=OSError(30, "Read-only file system")):
            with self.assertRaises(L.Refused):
                L.set("machine", "drive.on", True)
        self.assertFalse(os.path.exists(self.state("machine.json")))
        self.assertEqual(self.orgs.writes, [])

    def test_set_whose_log_folder_cannot_be_made_writes_nothing(self):
        real_makedirs = os.makedirs
        config = L._config()

        def fake(folder, exist_ok=False):
            if folder == config:
                raise PermissionError(13, "Permission denied")
            return real_makedirs(folder, exist_ok=exist_ok)

        with mock.patch.object(os, "makedirs", side_effect=fake):
            with self.assertRaises(L.Refused) as cm:
                L.set("project", "spend.cap", 3, p="fm")
        self.assertIn("cannot be made", str(cm.exception))
        self.assertFalse(os.path.exists(self.state("project", "fm.json")))

    def test_a_deeply_nested_layer_file_is_refused_not_a_recursion_error(self):
        L.set("task", "spend.cap", 40, task="T-42")
        path = self.state("project", "fm.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("[" * 100000)
        with self.assertRaises(L.Refused):
            L.explain("spend.cap", p="fm")
        res = L.resolve("spend.cap", p="fm", task="T-42")
        self.assertEqual((res.value, res.layer), (40, "task"), "the unreadable project layer is below the answer")

    def test_project_and_org_names_must_be_lowercase(self):
        with self.assertRaises(L.Refused):
            L.set("project", "spend.cap", 3, p="Fm")
        with self.assertRaises(L.Refused):
            L.resolve("spend.cap", p="Fm")
        with self.assertRaises(L.Refused):
            L.set("org", "spend.cap", 3, org="Acme")
        self.assertEqual(self.orgs.writes, [])
        self.assertFalse(os.path.exists(self.state("project", "Fm.json")))

    def test_case_only_twin_of_a_project_name_is_refused(self):
        L.set("project", "spend.cap", 9, p="fm")
        with self.assertRaises(L.Refused):
            L.set("project", "spend.cap", 3, p="FM")
        self.assertEqual(self.read_json("project", "fm.json"), {"spend.cap": 9})
        self.assertFalse(os.path.exists(self.state("project", "FM.json")))


class AuditFailure(Layers):
    """T-10858: an audit row that cannot be appended after its layer was written is a Refused that says the value was
    written but not logged, names the key but neither the value, a secret nor the OSError text, and leaves the value
    stored. A layer write that fails logs nothing, so no audit row claims a change that did not happen."""

    def log_rows(self):
        if not os.path.exists(self.state("log.jsonl")):
            return []
        with open(self.state("log.jsonl"), encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def failing_append(self):
        return mock.patch.object(L, "_log", side_effect=OSError(28, "No space left on device"))

    def failing_write(self):
        return mock.patch.object(L, "_write", side_effect=OSError(5, "Input/output error"))

    def test_set_whose_append_fails_says_written_but_not_logged(self):
        with self.failing_append():
            with self.assertRaises(L.Refused) as cm:
                L.set("machine", "drive.on", True)
        msg = str(cm.exception)
        self.assertIn("written but not logged", msg)
        self.assertIn("drive.on", msg)
        self.assertNotIn("True", msg, "the value is not echoed")
        self.assertNotIn("No space", msg, "the OSError text is not echoed")

    def test_set_whose_append_fails_keeps_the_value_stored(self):
        with self.failing_append():
            with self.assertRaises(L.Refused):
                L.set("machine", "drive.on", True)
        self.assertEqual(self.read_json("machine.json"), {"drive.on": True})
        self.assertEqual(L.resolve("drive.on").value, True)

    def test_unset_whose_append_fails_says_written_but_not_logged(self):
        L.set("machine", "drive.on", True, who="fixture-actor")
        with self.failing_append():
            with self.assertRaises(L.Refused) as cm:
                L.unset("machine", "drive.on", who="fixture-actor")
        self.assertIn("written but not logged", str(cm.exception))
        self.assertNotIn("True", str(cm.exception), "the value is not echoed")
        self.assertEqual(L.resolve("drive.on").layer, "default", "the unset took effect")
        self.assertFalse(os.path.exists(self.state("machine.json")))

    def test_secret_name_is_not_echoed_when_the_append_fails(self):
        self.reg.register(r.Knob(key="ops.key", type="secret_ref", default="", doc="names the secret that holds the key"))
        with self.failing_append():
            with self.assertRaises(L.Refused) as cm:
                L.set("machine", "ops.key", "sampo_ops_key")
        self.assertIn("written but not logged", str(cm.exception))
        self.assertNotIn("sampo_ops_key", str(cm.exception))
        self.assertEqual(self.read_json("machine.json"), {"ops.key": "sampo_ops_key"})

    def test_failed_set_write_logs_nothing(self):
        with self.failing_write():
            with self.assertRaises(OSError):
                L.set("machine", "drive.on", True)
        self.assertEqual(self.log_rows(), [])
        self.assertEqual(L.resolve("drive.on").layer, "default")

    def test_failed_unset_write_logs_nothing_and_keeps_the_value(self):
        L.set("machine", "drive.on", True, who="fixture-actor")
        before = self.log_rows()
        with self.failing_write():
            with self.assertRaises(OSError):
                L.unset("machine", "drive.on", who="fixture-actor")
        self.assertEqual(self.log_rows(), before)
        self.assertEqual(L.resolve("drive.on").value, True)

    def test_successful_set_and_unset_each_log_one_row(self):
        L.set("machine", "drive.on", True, who="fixture-actor", why="on")
        L.unset("machine", "drive.on", who="fixture-actor", why="off")
        rows = self.log_rows()
        self.assertEqual([(x["key"], x["value"], x["was"]) for x in rows],
                         [("drive.on", True, False), ("drive.on", None, True)])
        self.assertEqual(L.resolve("drive.on").layer, "default")


class TornLine(Layers):
    """T-10858: a failed audit append never leaves a partial line for the next row to join. The row is written on the
    log's own descriptor and cut back to its starting size on that same descriptor when a write fails. A close error
    after the whole row was written keeps the row and says it may or may not have been recorded. The refusal is a
    WrittenNotLogged (a Refused subclass that presets and history can tell apart) and carries no OSError as context."""

    ACTOR = "fixture-actor"

    def log_rows(self):
        if not os.path.exists(self.state("log.jsonl")):
            return []
        with open(self.state("log.jsonl"), encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def raw_log(self):
        with open(self.state("log.jsonl"), encoding="utf-8") as fh:
            return fh.read()

    def torn_write(self):
        """The audit row's write stops after half its bytes, with a disk-full error. Other writes pass through."""
        real_write = os.write

        def half_then_fail(fd, data):
            if not data.endswith(b"\n"):
                return real_write(fd, data)
            real_write(fd, data[:len(data) // 2])
            raise OSError(28, "No space left on device")
        return mock.patch.object(os, "write", side_effect=half_then_fail)

    def close_error_after_the_row(self):
        """The log's descriptor closes, then reports an I/O error: the whole row was already written."""
        real_close = os.close
        log = self.state("log.jsonl")

        def close_then_fail(fd):
            st = os.fstat(fd)
            real_close(fd)
            if os.path.exists(log) and os.stat(log).st_ino == st.st_ino:
                raise OSError(5, "Input/output error")
        return mock.patch.object(os, "close", side_effect=close_then_fail)

    def test_the_refusal_is_a_written_not_logged_subclass_of_refused(self):
        self.assertTrue(issubclass(L.WrittenNotLogged, L.Refused))
        with mock.patch.object(L, "_log", side_effect=OSError(28, "No space left on device")):
            with self.assertRaises(L.WrittenNotLogged) as cm:
                L.set("machine", "drive.on", True, who=self.ACTOR)
        self.assertFalse(cm.exception.may_be_recorded, "no row reached the log")

    def test_the_refusal_carries_no_os_error_as_context(self):
        with mock.patch.object(L, "_log", side_effect=OSError(28, "No space left on device")):
            with self.assertRaises(L.WrittenNotLogged) as cm:
                L.set("machine", "drive.on", True, who=self.ACTOR)
        self.assertIsNone(cm.exception.__context__, "the OSError is not chained onto the refusal")

    def test_failed_truncation_preserves_the_fragment_and_isolates_the_next_change(self):
        from sampo.knobs import history as H
        with self.torn_write(), mock.patch.object(os, "ftruncate", side_effect=OSError("still full")):
            with self.assertRaises(L.WrittenNotLogged):
                L.set("machine", "drive.on", True)
        partial = self.raw_log()
        self.assertTrue(partial)
        self.assertFalse(partial.endswith("\n"))
        L.set("machine", "spend.cap", 9)
        self.assertTrue(self.raw_log().startswith(partial + "\n"))
        self.assertEqual([x["key"] for x in H.rows()], ["spend.cap"])
        with self.assertRaisesRegex(L.Refused, "incomplete settings history"):
            H.undo()

    def test_late_write_error_does_not_remove_a_complete_record(self):
        write = os.write

        def fail_after_write(fd, data):
            write(fd, data)
            raise OSError("failed after the write")

        with mock.patch.object(os, "write", side_effect=fail_after_write), self.assertRaises(L.WrittenNotLogged) as cm:
            L.set("machine", "drive.on", True)
        self.assertTrue(cm.exception.may_be_recorded)
        self.assertIsNone(cm.exception.__context__)
        self.assertEqual([r["key"] for r in self.log_rows()], ["drive.on"])

    def test_bad_metadata_is_rejected_before_the_layer_write(self):
        for extra in ({"batch": object()}, {"undo_of": True}, {"undo_of": -1}):
            with self.subTest(field=next(iter(extra))), self.assertRaises(L.Refused):
                L.set("machine", "drive.on", True, extra=extra)
            self.assertFalse(os.path.exists(self.state("machine.json")))

    def test_post_write_folder_error_is_distinct_from_a_refusal_to_write(self):
        with mock.patch.object(L, "_log_folder", side_effect=[None, L.Refused("private")]), \
                self.assertRaises(L.WrittenNotLogged) as cm:
            L.set("machine", "drive.on", True)
        self.assertEqual(self.read_json("machine.json"), {"drive.on": True})
        self.assertIsNone(cm.exception.__context__)
        self.assertNotIn("private", str(cm.exception))

    def test_a_redirected_log_is_never_opened_for_append_or_truncate(self):
        L._log_folder()
        other = self.state("other")
        with open(other, "wb") as f:
            f.write(b"preserve")
        os.symlink(other, self.state("log.jsonl"))
        with self.assertRaises(L.WrittenNotLogged):
            L.set("machine", "drive.on", True)
        with open(other, "rb") as f:
            self.assertEqual(f.read(), b"preserve")

    def test_partial_row_is_cut_back_and_the_next_row_still_parses(self):
        from sampo.knobs import history as H
        L.set("machine", "drive.on", True, who=self.ACTOR, why="on")
        with self.torn_write():
            with self.assertRaises(L.WrittenNotLogged):
                L.set("machine", "drive.on", False, who=self.ACTOR, why="off")
        self.assertEqual(self.raw_log().count("\n"), 1, "the partial bytes are cut back to the last whole line")
        L.set("machine", "spend.cap", 3, who=self.ACTOR, why="cap")
        rows = self.log_rows()
        self.assertEqual([x["key"] for x in rows], ["drive.on", "spend.cap"], "the next row parses on its own line")
        self.assertEqual([x["key"] for x in H.rows()], ["spend.cap", "drive.on"], "history reads the good row")
        self.assertEqual(H.rows()[0]["who"], self.ACTOR)

    def test_close_error_after_the_whole_row_keeps_the_row_and_says_may_be_recorded(self):
        with self.close_error_after_the_row():
            with self.assertRaises(L.WrittenNotLogged) as cm:
                L.set("machine", "drive.on", True, who=self.ACTOR, why="on")
        self.assertTrue(cm.exception.may_be_recorded)
        self.assertIn("the change was written; the audit row may or may not have been recorded", str(cm.exception))
        self.assertEqual(len(self.log_rows()), 1, "a complete row is not removed on a delayed failure")
        self.assertEqual(self.read_json("machine.json"), {"drive.on": True})


if __name__ == "__main__":
    unittest.main()
