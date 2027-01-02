"""T-6405: harness parity, every feature. plugin/data/harness_parity.json says, for each family of Sampo features, whether
it works, is partial, is missing or is n/a on each harness (Claude Code plugin, sampo code headless, Codex CLI, Gemini CLI,
opencode, aider, and the OpenAI-compatible, Anthropic and local-model backends). This module finds the features from the
code (the parser's verbs, plugin/skills, plugin/commands, plugin/agents, the hook events, the guard's categories, the card
library, the fm code app commands, the provider table, plugin/lib/sampo/factory/) and fails when one has no row, so a
feature that ships for Claude Code only is caught the day it lands (like T-4333's inventories). Two axes: a host enforces the
guard by its own hooks; a backend (an API or a local model) runs only under sampo code, so its cell can never beat the
sampo code cell of the same family. A works cell names the repo path that proves it; a partial or missing cell names the
task that closes the gap. The checks are plain functions (problems) so the negative cases below can feed them bad data."""
import argparse
import copy
import json
import os
import re
import unittest

from helpers import read_text  # helpers puts plugin/lib on the path
from sampo import agents, cli, core as c, hooks, models, smithtui
import fmguard

REPO = os.path.dirname(c.PLUGIN_ROOT)
REGISTRY = os.path.join(c.PLUGIN_ROOT, "data", "harness_parity.json")
STATUSES = ("works", "partial", "missing", "na")
RANK = {"works": 3, "partial": 2, "missing": 1, "na": 0}
TASK_OK = {"planned", "active", "captured", "blocked", "done"}  # open, or done: never a dropped one
TASK_ID = re.compile(r"^T-\d+$")
KINDS = ("verbs", "skills", "commands", "agents", "hook_events", "guard_categories", "cards", "app_commands",
         "providers", "factory_modules", "manual")


def _names(folder, suffix=None):
    out = set()
    for n in os.listdir(os.path.join(c.PLUGIN_ROOT, folder)):
        if n.startswith(("_", ".")) or os.path.islink(os.path.join(c.PLUGIN_ROOT, folder, n)):  # T-5501: a link is an old name
            continue
        if suffix is None and os.path.isdir(os.path.join(c.PLUGIN_ROOT, folder, n)):
            out.add(n)
        elif suffix and n.endswith(suffix):
            out.add(n[:-len(suffix)])
    return out


def discover():
    """Every feature the code has, by kind, found from the code and not from the registry."""
    sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
    with open(os.path.join(c.PLUGIN_ROOT, "hooks", "hooks.json"), encoding="utf-8") as f:
        events = set(json.load(f)["hooks"]) | set(hooks.HANDLERS)
    fdir = os.path.join(c.PLUGIN_ROOT, "lib", "sampo", "factory")
    factory = {n[:-3] for n in os.listdir(fdir) if n.endswith(".py") and not n.startswith("_")} if os.path.isdir(fdir) else set()
    return {"verbs": set(sub.choices), "skills": _names("skills"), "commands": _names("commands", ".md"),
            "agents": _names("agents", ".md"), "hook_events": events, "guard_categories": set(fmguard.CATEGORIES),
            "cards": _names("cards"), "app_commands": {cmd for cmd, _ in smithtui.COMMAND_LABELS},
            "providers": set(models.KINDS) | {row[0] for row in models.CLOUD} | {row[0] for row in models.LOCAL},
            "factory_modules": factory}


def load():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)


def _cell_keys(cells):
    """A cells key names one harness or several joined with '+': [(harness, cell)]."""
    return [(h, cell) for key, cell in cells.items() for h in key.split("+")]


def _evidence_ok(ev):
    path, _, cls = str(ev).partition("::")
    full = os.path.join(REPO, path)
    if not path or not os.path.isfile(full):
        return False
    if cls:
        with open(full, encoding="utf-8") as f:
            return re.search(rf"^class {re.escape(cls)}\b", f.read(), re.M) is not None
    return True


def problems(reg, found):
    """Every way the registry fails to cover the code or to justify a cell, as sentences."""
    out, harnesses = [], reg.get("harnesses") or {}
    expected = {"claude_code", "sampo_code", *agents.NAMES} | {"aider"} | {"openai_api", "anthropic_api", "local_models"}
    if set(harnesses) != expected:
        out.append(f"harnesses must be exactly {sorted(expected)}, got {sorted(harnesses)}")
    hosts = {h for h, v in harnesses.items() if v.get("kind") == "host"}
    backends = {h for h, v in harnesses.items() if v.get("kind") == "backend"}
    if hosts | backends != set(harnesses):
        out.append("every harness is kind host or backend")
    tasks = reg.get("tasks") or {}
    for tid, t in tasks.items():
        if not TASK_ID.match(tid) or t.get("status") not in TASK_OK or not str(t.get("title") or "").strip():
            out.append(f"tasks[{tid}]: needs a T-NNN id, a title and a status in {sorted(TASK_OK)}")
    seen, used = {k: {} for k in KINDS}, set()
    for fam in reg.get("families") or []:
        fid = fam.get("id") or "?"
        for kind, names in (fam.get("members") or {}).items():
            if kind not in KINDS:
                out.append(f"{fid}: unknown member kind {kind!r}")
                continue
            for n in names:
                if n in seen[kind]:
                    out.append(f"{kind} {n!r} is in two families: {seen[kind][n]} and {fid}")
                seen[kind][n] = fid
        if (fam.get("members") or {}).get("manual") and not str(fam.get("manual_reason") or "").strip():
            out.append(f"{fid}: manual members need a manual_reason (why the code cannot list them)")
        if not str(fam.get("name") or "").strip():
            out.append(f"{fid}: needs a name")
        keyed = _cell_keys(fam.get("cells") or {})
        got = [h for h, _ in keyed]
        if sorted(got) != sorted(harnesses):
            out.append(f"{fid}: cells must name each harness exactly once; missing {sorted(set(harnesses) - set(got))}, "
                       f"twice or unknown {sorted(h for h in set(got) if got.count(h) > 1 or h not in harnesses)}")
            continue
        status = {}
        for h, cell in keyed:
            s = status[h] = cell.get("s")
            if s not in STATUSES:
                out.append(f"{fid}/{h}: status {s!r} is not one of {STATUSES}")
                continue
            if s == "works" and not _evidence_ok(cell.get("ev", "")):
                out.append(f"{fid}/{h}: a works cell names an existing repo path (or path::TestClass) in ev, got {cell.get('ev')!r}")
            if s != "works" and not str(cell.get("why") or "").strip():
                out.append(f"{fid}/{h}: a {s} cell needs a why")
            if s in ("partial", "missing"):
                tid = cell.get("task")
                if tid not in tasks:
                    out.append(f"{fid}/{h}: a {s} cell names a gap task listed in tasks, got {tid!r}")
                else:
                    used.add(tid)
        for h in backends:
            if h in status and "sampo_code" in status and RANK.get(status[h], 0) > RANK.get(status["sampo_code"], 0):
                out.append(f"{fid}/{h}: a backend runs under sampo code, so it cannot beat sampo_code "
                           f"({status['sampo_code']}); mark it through that row")
    for kind, names in found.items():
        for n in sorted(names - set(seen[kind])):
            out.append(f"{kind} {n!r} has no row in harness_parity.json: add it to a family's members (every feature "
                       f"needs a status on each harness)")
        for n in sorted(set(seen[kind]) - names):
            if kind != "manual":
                out.append(f"{kind} {n!r} is in family {seen[kind][n]} but not in the code: drop it")
    for tid in sorted(set(tasks) - used):
        out.append(f"tasks[{tid}] is named by no partial or missing cell: drop it")
    return out


INTERNAL_EVENTS = {"PostToolUseValidate", "SubagentStartContext"}  # an event's second hook: hooks.py's names, not Claude Code's


def _names_a_test(ref):
    path, _, name = str(ref or "").partition("::")
    cls, _, method = name.partition(".")
    full = os.path.join(REPO, path)
    if not method or not os.path.isfile(full):
        return False
    body = re.search(rf"(?ms)^class {re.escape(cls)}\(.*?(?=^class |\Z)", read_text(full))
    return bool(body and f"def {method}(" in body.group(0))


def host_problems(reg, events, matrix):
    """T-14116 (T-11470): what is wrong with hook_hosts, as sentences: each host's wiring held against the events its own
    documentation lists, so a wrong list or a wrong name in agents.EVENTS shows here and not on the user's machine."""
    out, plugin = [], read_text(os.path.join(c.PLUGIN_ROOT, "integrations", "opencode", "sampo.ts"))
    for a in (a for a in agents.NAMES if events[a]):
        h = reg["hook_hosts"][a]
        documented = set(h["documented"])
        if not h["source"] or not all(u.startswith("https://") for u in h["source"]) or not re.fullmatch(r"\d{4}-\d\d-\d\d", h["read"]):
            out.append(f"{a}: no source page, or no day it was read")
        if "wired" in h:  # opencode: Sampo's plugin turns the host's names into Claude Code's, and "wired" says which
            wired = {n for names in h["wired"].values() for n in names}
            out += [f"{a}: {e} is in one of EVENTS and wired, not both" for e in sorted(set(events[a]) ^ set(h["wired"]))]
            out += [f"{a}: the plugin has no {n}" for n in sorted(wired) if not re.search(rf"(?<![\w.]){re.escape(n)}(?![\w.])", plugin)]
        else:
            wired = set(events[a])
            out += [f"{a}: {n} is documented, but neither wired nor in unused" for n in sorted(documented - wired - set(h["unused"]))]
        out += [f"{a}: {n} is not one of its documented events" for n in sorted(wired - documented)]
        for e in agents.CLAUDE_EVENTS:
            why, proof = h["absent"].get(e), h["proof"].get(e)
            if matrix[a][e] == "absent":
                if not why:
                    out.append(f"{a}: {e} has no hook there and no reason in absent")
            elif why:
                out.append(f"{a}: {e} is wired, and absent says it is not")
            elif not _names_a_test(proof):
                out.append(f"{a}: {e} names no test that sees what it does, got {proof!r}")
    return out


class HarnessParity(unittest.TestCase):
    maxDiff = None  # a new feature lists every missing row, not a cut-off diff

    @classmethod
    def setUpClass(cls):
        cls.reg, cls.found = load(), discover()

    def test_every_feature_has_a_row_and_every_cell_is_justified(self):
        self.assertEqual(problems(self.reg, self.found), [])

    def test_http_api_and_event_modules_have_their_own_row(self):
        # the server and the event stream are not organizations: a row that lists them under the wrong family fails
        fams = {f["id"]: f for f in self.reg["families"]}
        self.assertIn("factory-http-api", fams)
        self.assertEqual(set(fams["factory-http-api"]["members"]["factory_modules"]), {"api", "events"})
        self.assertIn("agentapi", fams["factory-organizations"]["members"]["factory_modules"])
        self.assertNotIn("api", fams["factory-organizations"]["members"].get("factory_modules", []))
        self.assertNotIn("events", fams["factory-organizations"]["members"].get("factory_modules", []))

    def test_factory_and_provider_rows_exist(self):
        fams = {f["id"]: f for f in self.reg["families"]}
        for fid in ("factory-organizations", "factory-machines", "factory-providers", "factory-deployments",
                    "factory-usage-cost", "factory-relay", "provider-claude", "provider-codex", "provider-openrouter",
                    "provider-litellm", "provider-local", "provider-openai-compatible", "provider-anthropic-compatible"):
            with self.subTest(fid):
                self.assertIn(fid, fams)
        for kind in sorted(self.found["providers"]):
            with self.subTest(kind):
                self.assertTrue(any(kind in (f.get("members") or {}).get("providers", []) for f in fams.values()),
                                f"provider {kind} has no row")
        # a new file under plugin/lib/sampo/factory/ with no row fails (the registry names each module of the family)
        fake = {**self.found, "factory_modules": self.found["factory_modules"] | {"newmodule"}}
        self.assertTrue(any("'newmodule'" in p for p in problems(self.reg, fake)))

    def test_every_gap_has_a_task(self):
        gaps = [(f["id"], h, cell) for f in self.reg["families"] for h, cell in _cell_keys(f["cells"])
                if cell["s"] in ("partial", "missing")]
        self.assertTrue(gaps, "a registry with no gap at all is a registry nobody checked")
        for fid, h, cell in gaps:
            with self.subTest(f"{fid}/{h}"):
                t = self.reg["tasks"].get(cell.get("task"))
                self.assertIsNotNone(t, f"{fid}/{h}: gap task {cell.get('task')} is not in tasks")
                self.assertIn(t["status"], TASK_OK)

    def test_the_aider_cells_the_conventions_file_moved_stay_partial(self):
        # T-10612: the conventions file names the verbs for aider, so these family cells are partial. They are pinned by
        # family id, so a revert to missing fails whatever its why says; the other T-10612 aider cells are honest gaps
        moved = ["tasks-and-queue", "planning-and-research", "checks-and-proof", "debug-tools", "code-reading",
                 "edit-tools", "visual-and-ui-tools", "guard", "host-adapters", "sessions-and-fleet",
                 "release-update-and-sync", "cards-fix", "cards-panels", "provider-claude", "provider-openrouter",
                 "provider-litellm", "provider-local", "provider-openai-compatible", "provider-anthropic-compatible"]
        by_id = {f["id"]: f for f in self.reg["families"]}
        for fid in moved:
            with self.subTest(fid):
                self.assertIn(fid, by_id)
                cell = by_id[fid]["cells"].get("aider", {})
                self.assertEqual(cell.get("s"), "partial")
                self.assertEqual(cell.get("task"), "T-10612")
        now = {f["id"] for f in self.reg["families"]
               if f["cells"].get("aider", {}).get("s") == "partial" and f["cells"]["aider"].get("task") == "T-10612"}
        self.assertEqual(now, set(moved), "a new aider partial that names T-10612 must be pinned here")

    def test_hosts_are_the_agents_sampo_wires(self):
        for a in agents.NAMES:
            self.assertEqual(self.reg["harnesses"][a]["kind"], "host")
        self.assertEqual({h for h, v in self.reg["harnesses"].items() if v["kind"] == "backend"},
                         {"openai_api", "anthropic_api", "local_models"})

    def test_guard_cells_follow_the_hook_matrix(self):
        """The per-host hook events come from agents.matrix(): a host with no PreToolUse hook cannot claim the guard works."""
        m = agents.matrix()
        guard = next(f for f in self.reg["families"] if f["id"] == "guard")
        cells = dict(_cell_keys(guard["cells"]))
        for a in agents.NAMES:
            if m[a]["PreToolUse"] == "absent":
                self.assertNotEqual(cells[a]["s"], "works", f"{a} has no PreToolUse hook")
        for a in agents.NAMES:
            if m[a]["Stop"] == "absent":
                drive = next(f for f in self.reg["families"] if f["id"] == "drive-and-done-gate")
                self.assertNotEqual(dict(_cell_keys(drive["cells"]))[a]["s"], "works", f"{a} has no Stop hook")

    def test_every_event_the_hooks_json_wires_is_in_a_family(self):
        self.assertEqual(self.found["hook_events"] - INTERNAL_EVENTS, set(agents.CLAUDE_EVENTS), "agents.ROLES says what each does")

    def test_each_hosts_wiring_agrees_with_its_own_documentation(self):
        self.assertEqual(host_problems(self.reg, agents.EVENTS, agents.matrix()), [])

    def test_a_wrong_host_list_or_a_wrong_wiring_is_found(self):
        def found(edit):
            reg, events = copy.deepcopy(self.reg), copy.deepcopy(agents.EVENTS)
            edit(reg["hook_hosts"], events)
            return host_problems(reg, events, agents.matrix())
        for want, edit in {
            "gemini: AfterAgent is not one of its documented events": lambda h, e: h["gemini"]["documented"].remove("AfterAgent"),
            "codex: OnStop is not one of its documented events": lambda h, e: e["codex"].update(OnStop="Stop"),
            "codex: PostCompact is documented, but neither wired nor in unused": lambda h, e: h["codex"]["unused"].pop("PostCompact"),
            "opencode: the plugin has no session.gone": lambda h, e: h["opencode"]["wired"]["SessionEnd"].append("session.gone"),
            "gemini: TaskCompleted has no hook there and no reason in absent": lambda h, e: h["gemini"]["absent"].pop("TaskCompleted"),
            "codex: Stop is wired, and absent says it is not": lambda h, e: h["codex"]["absent"].update(Stop="none"),
            "codex: Stop names no test that sees what it does, got ''": lambda h, e: h["codex"]["proof"].update(Stop=""),
            "opencode: no source page, or no day it was read": lambda h, e: h["opencode"].update(source=[]),
        }.items():
            with self.subTest(want):
                self.assertIn(want, found(edit))


class Negative(unittest.TestCase):
    """The checks must fail on bad data: a vacuous problems() would pass everything above."""

    @classmethod
    def setUpClass(cls):
        cls.reg, cls.found = load(), discover()

    def test_a_new_unregistered_feature_fails(self):
        for kind, name in (("verbs", "brandnewverb"), ("skills", "newskill"), ("hook_events", "NewEvent"),
                           ("agents", "fm-newagent"), ("providers", "newprovider"), ("factory_modules", "brandnewmodule"),
                           ("cards", "brandnewcard")):
            with self.subTest(kind):
                found = {**self.found, kind: self.found[kind] | {name}}
                self.assertTrue(any(repr(name) in p and "no row" in p for p in problems(self.reg, found)))

    def test_a_gap_with_no_task_fails(self):
        reg = copy.deepcopy(self.reg)
        fam = next(f for f in reg["families"] if any(cell["s"] in ("partial", "missing") for cell in f["cells"].values()))
        cell = next(cell for cell in fam["cells"].values() if cell["s"] in ("partial", "missing"))
        cell["task"] = "T-99999999"
        self.assertTrue(any("gap task" in p for p in problems(reg, self.found)))
        del cell["task"]
        self.assertTrue(any("gap task" in p for p in problems(reg, self.found)))

    def test_a_works_cell_without_evidence_fails(self):
        reg = copy.deepcopy(self.reg)
        cell = next(cell for f in reg["families"] for cell in f["cells"].values() if cell["s"] == "works")
        cell["ev"] = "plugin/nothing/here.py"
        self.assertTrue(any("works cell" in p for p in problems(reg, self.found)))
        del cell["ev"]
        self.assertTrue(any("works cell" in p for p in problems(reg, self.found)))

    def test_a_cell_missing_or_doubled_fails(self):
        reg = copy.deepcopy(self.reg)
        fam = reg["families"][0]
        key = next(iter(fam["cells"]))
        gone = fam["cells"].pop(key)
        self.assertTrue(any("exactly once" in p for p in problems(reg, self.found)))
        fam["cells"][key] = gone
        fam["cells"]["codex"] = dict(gone)  # codex is already named inside the joined "codex+gemini+opencode" key
        self.assertTrue(any("exactly once" in p for p in problems(reg, self.found)))

    def test_a_backend_cannot_beat_sampo_code(self):
        reg = copy.deepcopy(self.reg)
        fam = reg["families"][0]
        cells = dict(_cell_keys(fam["cells"]))
        fam["cells"] = {h: dict(cell) for h, cell in cells.items()}
        fam["cells"]["openai_api"] = {"s": "works", "ev": "plugin/lib/sampo/models.py"}
        fam["cells"]["sampo_code"] = {"s": "missing", "why": "x", "task": next(iter(reg["tasks"]))}
        self.assertTrue(any("cannot beat sampo_code" in p for p in problems(reg, self.found)))

    def test_a_stale_member_and_a_double_row_fail(self):
        reg = copy.deepcopy(self.reg)
        reg["families"][0]["members"].setdefault("verbs", []).append("verbthatwentaway")
        self.assertTrue(any("not in the code" in p for p in problems(reg, self.found)))
        reg = copy.deepcopy(self.reg)
        a, b = reg["families"][0], reg["families"][1]
        a["members"].setdefault("skills", []).append("dupe")
        b["members"].setdefault("skills", []).append("dupe")
        self.assertTrue(any("in two families" in p for p in problems(reg, self.found)))

    def test_manual_members_need_a_reason(self):
        reg = copy.deepcopy(self.reg)
        reg["families"][0]["members"]["manual"] = ["something"]
        reg["families"][0].pop("manual_reason", None)
        self.assertTrue(any("manual_reason" in p for p in problems(reg, self.found)))


if __name__ == "__main__":
    unittest.main()
