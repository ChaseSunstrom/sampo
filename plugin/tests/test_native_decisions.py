"""T-5030: every Rust decision (keep, port, rejected) is recorded in plugin/native/DECISIONS.json with the python and
native milliseconds it rests on; a row missing a number, or one whose verdict the numbers contradict, fails here."""
import copy
import json
import math
import os
import re
import subprocess
import unittest
from unittest import mock

from helpers import HOOK, PLUGIN
from test_fast_equiv import Base, fast_bin, host_has_room  # T-6148: the sampo-fast-vs-Python harness, as test_usage_age imports it

SPAWN_KEYS = ("SAMPO_SPAWN_MEM_GB", "SAMPO_SPAWN_LOAD_PER_CPU", "FOREMAN_SPAWN_MEM_GB", "FOREMAN_SPAWN_LOAD_PER_CPU")

LEDGER = os.path.join(PLUGIN, "native", "DECISIONS.json")
DECISIONS = ("keep", "port", "rejected")
BASES = ("measured", "estimate")
UNITS = ("cpu", "wall", "compile")
NEED = ("hot_path", "python_ms", "native_ms", "unit", "decision", "basis", "task", "source")


def problems(doc):
    """Every reason the ledger is not trustworthy, one string each; empty when it is."""
    if not isinstance(doc, dict) or not isinstance(doc.get("decisions"), list) or not doc["decisions"]:
        return ["no decisions list"]
    out, seen = [], set()
    for i, row in enumerate(doc["decisions"]):
        if not isinstance(row, dict):
            out.append(f"row {i}: not an object")
            continue
        name = row.get("hot_path") if isinstance(row.get("hot_path"), str) and row.get("hot_path").strip() else f"row {i}"
        for key in NEED:
            if row.get(key) in (None, ""):
                out.append(f"{name}: missing {key}")
        for key in ("python_ms", "native_ms"):
            v = row.get(key)
            if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not v > 0):
                out.append(f"{name}: {key} must be a finite number above 0, got {v!r}")
        ident = " ".join(name.split()).casefold()
        if ident in seen:
            out.append(f"{name}: listed twice")
        seen.add(ident)
        if row.get("decision") not in DECISIONS and row.get("decision") not in (None, ""):
            out.append(f"{name}: decision {row['decision']!r} is not one of {DECISIONS}")
        if row.get("unit") not in UNITS and row.get("unit") not in (None, ""):
            out.append(f"{name}: unit {row['unit']!r} is not one of {UNITS}")
        if row.get("basis") not in BASES and row.get("basis") not in (None, ""):
            out.append(f"{name}: basis {row['basis']!r} is not one of {BASES}")
        if isinstance(row.get("task"), str) and not re.fullmatch(r"T-\d+", row["task"]):
            out.append(f"{name}: task {row['task']!r} is not a task id")
        py, nat, dec = row.get("python_ms"), row.get("native_ms"), row.get("decision")
        if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (py, nat)):
            if dec in ("keep", "port") and not nat < py:
                out.append(f"{name}: {dec} but native {nat} ms is not under python {py} ms")
            if dec == "rejected" and not nat >= py:
                out.append(f"{name}: rejected but native {nat} ms beats python {py} ms")
        if dec in ("keep", "rejected") and row.get("basis") == "estimate":
            out.append(f"{name}: a {dec} path needs a measured number, not an estimate")
    return out


class Ledger(unittest.TestCase):
    def setUp(self):
        with open(LEDGER, encoding="utf-8") as f:
            self.doc = json.load(f)

    def test_the_ledger_is_clean(self):
        self.assertEqual(problems(self.doc), [])

    def test_it_records_a_kept_path_and_a_rejected_one(self):
        decisions = {r["decision"] for r in self.doc["decisions"]}
        self.assertIn("keep", decisions, "sampo-fast is kept: its row is the seed")
        self.assertIn("rejected", decisions, "the regex-at-start port was measured and turned down")

    def test_a_row_missing_a_number_fails(self):
        for key in ("python_ms", "native_ms"):
            for bad in (None, "", "fast", 0, -3, True):
                doc = copy.deepcopy(self.doc)
                if bad is None:
                    del doc["decisions"][0][key]
                else:
                    doc["decisions"][0][key] = bad
                self.assertTrue(problems(doc), f"{key}={bad!r} passed")

    def test_a_row_missing_any_other_field_fails(self):
        for key in NEED:
            doc = copy.deepcopy(self.doc)
            del doc["decisions"][0][key]
            self.assertTrue(problems(doc), f"no {key} passed")

    def test_a_verdict_the_numbers_contradict_fails(self):
        doc = copy.deepcopy(self.doc)
        row = next(r for r in doc["decisions"] if r["decision"] == "keep")
        row["native_ms"] = row["python_ms"] * 2
        self.assertTrue(problems(doc), "keep with a slower native passed")
        doc = copy.deepcopy(self.doc)
        row = next(r for r in doc["decisions"] if r["decision"] == "rejected")
        row["native_ms"] = row["python_ms"] / 2
        self.assertTrue(problems(doc), "rejected with a faster native passed")
        doc = copy.deepcopy(self.doc)
        next(r for r in doc["decisions"] if r["decision"] == "keep")["basis"] = "estimate"
        self.assertTrue(problems(doc), "keep on an estimate passed")

    def test_junk_documents_fail(self):
        for doc in (None, [], {}, {"decisions": []}, {"decisions": ["x"]}, {"decisions": [{}]}):
            self.assertTrue(problems(doc), f"{doc!r} passed")

    def test_a_hot_path_listed_twice_fails(self):
        doc = copy.deepcopy(self.doc)
        doc["decisions"].append(copy.deepcopy(doc["decisions"][0]))
        self.assertTrue(problems(doc))

    def test_a_hot_path_listed_twice_in_other_case_or_spacing_fails(self):
        doc = copy.deepcopy(self.doc)
        twin = copy.deepcopy(doc["decisions"][0])
        twin["hot_path"] = "  " + twin["hot_path"].upper().replace(" ", "   ") + "  "
        doc["decisions"].append(twin)
        self.assertTrue(problems(doc), "a case and spacing variant passed as a new hot path")

    def test_an_infinite_number_fails(self):
        for dec, key in (("keep", "python_ms"), ("rejected", "native_ms")):
            doc = copy.deepcopy(self.doc)
            next(r for r in doc["decisions"] if r["decision"] == dec)[key] = float("inf")
            self.assertTrue(problems(doc), f"{dec} with {key}=Infinity passed")

    def test_a_rejection_that_rests_on_an_estimate_fails(self):
        doc = copy.deepcopy(self.doc)
        next(r for r in doc["decisions"] if r["decision"] == "rejected")["basis"] = "estimate"
        self.assertTrue(problems(doc), "rejected on an estimate passed")

    def test_every_kept_path_has_a_binary_to_keep(self):
        # a "keep" row for a crate that is gone would be a number with nothing behind it
        if any(r["decision"] == "keep" for r in self.doc["decisions"]):
            self.assertTrue(os.path.isfile(os.path.join(PLUGIN, "native", "crates", "sampo-fast", "src", "main.rs")))


_AGENT_BASE = {"prompt": "look", "description": "x"}
# (name, Agent tool_input, native): native is True when agent_ok decides the call, False when Python's rule does
AGENT_TABLE = (
    ("no type, haiku", dict(_AGENT_BASE, model="haiku"), False),  # the spawn rule fills or notes it
    ("general-purpose, haiku", dict(_AGENT_BASE, subagent_type="general-purpose", model="haiku"), False),
    ("Explore, no model", dict(_AGENT_BASE, subagent_type="Explore"), False),
    ("Explore, sonnet", dict(_AGENT_BASE, subagent_type="Explore", model="sonnet"), False),  # T-6101
    ("Explore, opus", dict(_AGENT_BASE, subagent_type="Explore", model="opus"), False),  # T-6101
    ("Explore, haiku", dict(_AGENT_BASE, subagent_type="Explore", model="haiku"), True),  # a named type: native
    ("Explore, empty model", dict(_AGENT_BASE, subagent_type="Explore", model=""), False),  # T-6308: an empty model names none
    ("Explore, inherit", dict(_AGENT_BASE, subagent_type="Explore", model="inherit"), True),  # T-6308: it names one
    ("fork, haiku", dict(_AGENT_BASE, subagent_type="fork", model="haiku"), True),  # T-6308: fork is typed again
    ("sampo:general-purpose, haiku", dict(_AGENT_BASE, subagent_type="sampo:general-purpose", model="haiku"), False),
)
# T-5774: the Rust guard defers every fixer and resolver launch, isolated or not. Haiku here, not sonnet: a sonnet
# fixer defers for T-6101 anyway and would hide a deleted guard. The Python predicate doesn't model this guard, so these
# rows run only against the binary (AgentDeferral).
FIXER_ROWS = (
    ("sampo:fixer, haiku, isolated", dict(_AGENT_BASE, subagent_type="sampo:fixer", model="haiku", isolation="worktree"), False),
    ("sampo:fixer, haiku, no isolation", dict(_AGENT_BASE, subagent_type="sampo:fixer", model="haiku"), False),
    ("sampo:resolver, haiku, isolated", dict(_AGENT_BASE, subagent_type="sampo:resolver", model="haiku", isolation="worktree"), False),
)
# T-5081: the Rust-lane disk hold (lanes.cargo_hold) runs in Python's Agent branch, so every builder launch reaches it, in
# either spelling of the type (the rename), isolated or not, haiku or not
BUILDER_ROWS = (
    ("sampo:builder, haiku, isolated", dict(_AGENT_BASE, subagent_type="sampo:builder", model="haiku", isolation="worktree"), False),
    ("sampo:builder, haiku, no isolation", dict(_AGENT_BASE, subagent_type="sampo:builder", model="haiku"), False),
    ("builder, inherit", dict(_AGENT_BASE, subagent_type="sampo:builder", model="inherit", isolation="worktree"), False),
    ("sampo:builder, haiku, isolated", dict(_AGENT_BASE, subagent_type="sampo:builder", model="haiku", isolation="worktree"), False),
)


class AgentDeferral(Base):
    """T-6148: agent_ok run on sample payloads, the built sampo-fast against the Python hook, as test_fast_equiv does. A
    deferral the source regexes used to read is now the behaviour: pair() asserts both sides print and store the same,
    and returns True only when sampo-fast decided the call. Needs a binary (cargo or SAMPO_FAST_BIN), so it skips without
    one. Without one, AgentCalls still checks the same AGENT_TABLE against the Python predicate (hooks._agent_native)."""

    def setUp(self):  # K37 (T-14453): the table checks the default bars, so no override of a test's own reaches the binary
        super().setUp()
        for k in SPAWN_KEYS:
            p = mock.patch.dict(os.environ, {k: ""})
            p.start()
            self.addCleanup(p.stop)

    def test_agent_ok_decides_and_defers_as_the_python_rule_does(self):
        if os.environ.get("GITHUB_ACTIONS") and not fast_bin():  # the suite's CI switch (run.py); a local skip shows its reason
            self.fail("CI has no sampo-fast binary: the native deferral table would go unchecked")  # a skip would pass silently
        _ = self.bin  # skips the test when there is no binary (a local run without cargo)
        room = host_has_room()  # K37: a typed haiku launch is native only while the host has room under the spawn bars
        for name, tool_input, native in AGENT_TABLE + FIXER_ROWS + BUILDER_ROWS:
            with self.subTest(name):
                self.assertEqual(self.pair({"tool_name": "Agent", "tool_input": tool_input}), native and room,
                                 f"{name}: sampo-fast should {'decide' if native and room else 'defer'}")

    def test_a_typed_haiku_launch_on_a_short_host_is_refused_the_same_way_natively_and_in_python(self):  # K37 (T-14453)
        _ = self.bin
        payload = {"tool_name": "Agent", "tool_input": {"subagent_type": "Explore", "model": "haiku", "prompt": "look",
                                                        "description": "x"}}
        short = {"SAMPO_SPAWN_MEM_GB": "1000000"}  # a floor no host clears: the short host
        self.assertFalse(self.pair(payload, env=short), "sampo-fast defers a launch the memory bar refuses")  # both sides agree
        raw = json.dumps(dict({"session_id": "sess-1", "cwd": self.repo, "hook_event_name": "PreToolUse"}, **payload))
        r = subprocess.run([HOOK, "PreToolUse"], input=raw.encode(), capture_output=True, cwd=self.repo, timeout=60,
                           env=dict(os.environ, FOREMAN_HOME=self.home, **short))
        out = r.stdout.decode("utf-8", "replace")
        self.assertIn('"permissionDecision": "deny"', out, "Python refuses the launch")
        self.assertIn("MemAvailable", out, "and names the memory it refused for")


class AgentCalls(unittest.TestCase):
    """T-5837: hooks._spawn_rule fills a missing model and refuses a lookup sent to a general agent, in output sampo-fast
    cannot make, so agent_ok hands Python every Agent or Task call the rule could touch. Which calls agent_ok keeps is the
    Python predicate hooks._agent_native, checked here on AGENT_TABLE without a binary; AgentDeferral runs the same table
    against the built binary when there is one. No test here reads the source text."""

    def test_agent_calls_the_python_rule_logs_are_the_ones_the_native_path_leaves_to_it(self):
        from sampo import hooks
        for name, tool_input, native in AGENT_TABLE + BUILDER_ROWS:  # T-5081: a builder launch is never native
            with self.subTest(name):
                self.assertIs(hooks._agent_native(tool_input.get("subagent_type"), tool_input.get("model")), native,
                              f"{name}: the Python predicate should {'keep' if native else 'leave'} this call")


if __name__ == "__main__":
    unittest.main()
