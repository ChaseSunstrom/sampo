"""T-11205: every setting is in the catalogue. The walk reads the code for what a person can set: a project field that a command
line verb writes, and an environment switch the plugin reads. Each must be a Knob (typed, with its one-line help), or stand below
with why it is not one, so a new setting that nobody lists turns this red."""
# map-links: plugin/lib/sampo/knobs/registry.py plugin/lib/sampo/knobs/cat_work.py plugin/lib/sampo/cli.py
import ast
import contextlib
import os
import re
import unittest

import run
from helpers import PLUGIN, SampoTestCase, after

from sampo import core as c
from sampo.knobs import cat_project, presets, registry
from sampo.knobs import layers as L

LIB = os.path.join(PLUGIN, "lib", "sampo")


def sources():
    for folder, _, files in os.walk(LIB):
        for name in sorted(files):
            if name.endswith(".py"):
                path = os.path.join(folder, name)
                with open(path, encoding="utf-8") as f:
                    yield os.path.relpath(path, LIB), f.read()


def typed_fields():
    """{project field: where} for each meta field a verb writes: a function that takes the parsed `args`."""
    out = {}
    for rel, text in sources():
        if "update_meta(" not in text and "write_meta(" not in text:
            continue
        for fn in ast.walk(ast.parse(text)):
            if not isinstance(fn, ast.FunctionDef) or "args" not in [a.arg for a in fn.args.args]:
                continue
            for node in ast.walk(fn):
                keys = []
                if isinstance(node, ast.Call) and getattr(node.func, "attr", getattr(node.func, "id", "")) == "update_meta":
                    keys = [k.arg for k in node.keywords if k.arg]
                elif isinstance(node, ast.Assign):
                    keys = [t.slice.value for t in node.targets if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name)
                            and t.value.id in ("meta", "m") and isinstance(t.slice, ast.Constant)]
                out.update({k: f"{rel}:{node.lineno}" for k in keys if k not in out})
    return out


def switches():
    """The FOREMAN_X / SAMPO_X names (without the prefix) that a file of the plugin reads: any literal, as run.new_switches."""
    found = set()
    for sub in run.CODE_DIRS:
        for folder, _, files in os.walk(os.path.join(PLUGIN, sub)):
            for name in files:
                with contextlib.suppress(OSError, UnicodeDecodeError), open(os.path.join(folder, name), encoding="utf-8") as f:
                    found |= set(re.findall(r"""["'](?:FOREMAN|SAMPO)_([A-Z0-9_]+)["']""", f.read()))
    return found


# fields a verb writes that are not a setting: what happened, not what a person chose
RECORDS = set("""closing pending_approvals ask_tally ask_digest trust_seen gates_running doctor_at deadends rsi_brief_at taste_declined
goal_verdict predictions_unmuted landscape_at landscape_pending cc_unread page_url clauses ship_testing ship_resume run_next
notify_to_result notify_previous_result stage_replies""".split())
# environment switches with no entry in the catalogue yet: `sampo config` does not show them. This list only gets shorter
# (a new switch gets a Knob that names it, or a place in run.HARNESS_ENV when no person sets it)
UNLISTED = set("""
AHEAD_WAKE_S ANDON_DECIDE AUDIT_REVIEW AUTOMATIONS AUTO_RANK BENCH_MIN_FREE_GB BIG_HOLD_S BRIEF_SWEEP_S BRIEF_VERIFY
BRIEF_VERIFY_S BURN_SCAN_S CACHE_FULL CAPTURE_IDLE CARD_ORIGIN CARGO_FREE_FLOOR_BYTES CARGO_SHARED CC_CHANGELOG_URL
CHECK_WAIT CHILD_ENV_ALLOWLIST CLOSE_PASS_S CLOSE_WORKERS COMMIT_REVIEW CONFIG_DIR CONFINE CPU_BASE CPU_GATE DEFER_AS_TASK
DEPLOY_REF DEPLOY_TARGET DIE_WITH_PARENT DISK_HOLD DISK_TIDY DRIVE_TASK EFFORT EVIDENCE_TREE EXAM_RUN FACTORY_BIND_ROOTS
FACTORY_DATA FACTORY_ENROLLMENT_TOKEN FACTORY_HUB_URL FAST_LAND FENCE_EXEMPT FIRST_REVIEW FOLD_EVERY_S FULL_GATE GATE_HELD
GATE_WAIT HAND_CLOSE HOLD_FILING HOLD_JOBS HUNK_RESOLVER IGNORED_CACHE_S IMPLIED INHIBITED JUDGE_WINDOW_S KNOWN_RED_MIN
LAND_APPROVAL_ACK LAND_APPROVAL_FD LAND_APPROVER LAND_HANDOFF LAND_KEEP_POLL_S LAND_MUTATE LAND_MUTATE_SECONDS LAND_NICE
LAND_RED_SKIP_S LAND_SHIP_WAIT_S LAND_STAMP LAND_STANDING_SHIP LAND_WALL_S LANE_CHECKS LANE_MEMORY_PERCENT LANE_MEM_WAIT
LANE_OOM_ADJ LANE_PILOT LANE_PREVIEW_BUDGET_S LANE_TOKEN_BUDGET LOAD_GATE LOAD_WAIT LOCAL_FIRST LOCAL_ONLY LOCK_WAIT
LOOP_EVENT LOOP_HOOK MCP_WRITES MEM_FLOOR_MB MEM_PSI_BAR MERGE_PRIO MINE NIGHT_EVERY_H NIGHT_JOB NO_AUTOUPDATE NO_BACKGROUND
NO_BOOK_CARDS NO_COVERED NO_CPU_IDLE NO_LEAD NO_LEFTOVER_SCAN NO_LINK NO_NET NO_PREFETCH NO_PROMPT_MAC NO_REEXEC
OUTSIDE_EYES_MODEL PILOT_FIX_ROUNDS PILOT_MAIN PILOT_SWEEP_MAX PLAN_RETRY POSTMERGE_COVER PROCESS_TIER PROOF_ORIGIN
PROVE_RED_T QUIET READ_DEDUPE REDFIRST REMOTE_CAP RESUME_TREE RETRIEVAL RETRIEVAL_EMBED REVIEW_DEPTH REVIEW_PILOTS ROUTER_LOG RUN_BATCH
RUN_BLOCK RUN_ORIGIN RUN_RECOVERY RUN_UNIT SECFIND_AS_TASK SENTINEL SENTINEL_RUN SENTINEL_TREE SESSION_SLOTS_DIR
SHADOW_MEASURE SHAPE_BATCH_WALL_S SHAPE_RUNS SHIP_AT SHIP_HOLD_TIMEOUT_S SHIP_PHASE_FILE SHIP_STEP_TIMEOUT_S SHIP_TIMEOUT_S
SLOT SLOT_LOW SLOT_PRIORITY SLOTS SLOW_GATE SMOKE_RUNNER SPAWN_LOAD_PER_CPU SPAWN_MEM_GB SPAWN_TABLE SPEC_GATES SPEND_NIGHT
SPEND_OPERATION START_WORKERS STEWARD_CLOSES STEWARD_RETRAIN SUPERVISE TASK TERMINAL TEST_RUN_ID TOWER_GAP TRAIN_PROBES
UI_CACHE_S UI_HEAVY_REFRESH UI_HEAVY_S UI_MIN_BUILD_S UI_STALE_S UNATTENDED UNMETERED_MODEL_URL VERB_ID WAIT_BUILDER_POLL_S
WAIT_EXIT WAIT_LIMIT_S WAIT_SETTLE_S WAIT_TRAIN_POLL_S WATCH_CURSOR WORKERS WORKER_SCOPE WORKSET""".split())


class EverySetting(unittest.TestCase):
    def setUp(self):
        L._load_catalogue()

    def test_the_project_settings_are_owner_only_in_an_organization(self):
        # T-11205 (the Factory's low point): these say how much runs unasked or past which gate, so an organization's member
        # who is no owner must not set them on the Settings page
        self.assertEqual([k.key for k in cat_project.KNOBS if not k.owner], [], "owner=True for every project setting")
        self.assertEqual(len(cat_project.KNOBS), 23)

    def test_every_project_field_a_verb_writes_is_in_the_catalogue(self):
        typed = typed_fields()
        self.assertGreater(len(typed), 40, "the walk found too little: its pattern is stale")
        listed = {"run_models", "notify", "notify_to"}  # route.run_*, notify.command: read through a function
        for a in L.PROJECT_ADAPTERS.values():
            listed |= set(getattr(a, "fields", None) or [getattr(a, "field", "")])
        missing = {k: where for k, where in typed.items() if k not in listed | RECORDS}
        self.assertEqual(missing, {}, "give it a Knob (knobs/cat_project.py), or name it in RECORDS if no person chooses it")
        self.assertEqual(sorted(RECORDS - set(typed)), [], "no verb writes it any more: take it off the list")

    def test_a_new_environment_switch_is_named_by_a_setting(self):
        read = switches()
        said = {n for k in L.REG.all() for n in re.findall(r"(?:FOREMAN|SAMPO)_([A-Z0-9_]+)", k.doc)}
        self.assertEqual(sorted(read - said - run.HARNESS_ENV - UNLISTED), [], "give it a Knob whose help names it")
        self.assertEqual(sorted(UNLISTED - read | UNLISTED & said), [], "gone, or listed now: take it off")

    def test_every_setting_has_a_type_a_default_of_it_and_one_line_of_help(self):
        for k in L.REG.all():
            with self.subTest(key=k.key):
                self.assertIn(k.type, registry.TYPES)
                self.assertTrue(k.doc.strip() and "\n" not in k.doc)
                self.assertEqual(L.validate(k.key, k.default), k.default)


class ShownSettings(SampoTestCase):
    """The settings that keep their own verb: a set value shows in `sampo config`, and the refusal of a write names the verb."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_what_a_verb_sets_is_what_config_shows(self):
        rows = {r["key"]: r["value"] for r in self.fm_json("config", "list")}
        for k in cat_project.KNOBS:
            self.assertEqual(rows[k.key], list(k.default) if k.type == "list" else k.default, f"{k.key}: nothing is set yet")
        for words in (("sensitive", "on"), ("posture", "lite"), ("lib", "inject", "off"), ("relate", "--clear"), ("loop", "on"),
                      ("check", "add", "echo hidden-words"), ("friction", "--every", "7"), ("turnreview", "on")):
            self.fm(*words)
        shown = self.fm("config", "list").stdout
        self.assertNotIn("hidden-words", shown, "a command may hold a private value: only how many there are")
        rows = {r["key"]: r["value"] for r in self.fm_json("config", "list")}
        for key, want in (("project.sensitive", True), ("project.hooks", "lite"), ("tasks.library", False), ("tasks.relate", False),
                          ("loop.on", True), ("checks.commands", 1), ("loop.improve_every", 7), ("review.each_turn", True)):
            self.assertEqual(rows[key], want, key)

    def test_a_contract_shows_only_while_it_still_stops_the_work(self):
        for contract, want in (({"until": after(3600)}, True), ({"usd": 5}, True), ({"until": 1.0}, False),
                               ({"until": after(3600), "ended": "time", "ended_at": 2.0}, False)):
            with self.subTest(contract=contract):
                c.update_meta(self.p, contract=contract)
                self.assertEqual(L.resolve("loop.contract", p=self.p.slug).value, want)

    def test_a_share_code_leaves_out_what_no_import_can_write(self):
        c.update_meta(self.p, sensitive=True, run_servers=["box"], code_runner="mine", cpu_goal=25)
        code = presets.export_code("project", p=self.p.slug)
        held = presets.decode(code)
        self.assertEqual(held["cpu.goal"], 25.0)
        self.assertEqual(sorted(set(held) & set(cat_project.PROJECT_ADAPTERS)), [], "no server, no runner, not that it is sensitive")
        with self.assertRaisesRegex(L.Refused, "read-only"):
            presets.export_code("project", p=self.p.slug, keys=["run.servers"])

    def test_a_write_is_refused_and_names_the_verb_and_every_verb_exists(self):
        with self.assertRaisesRegex(L.Refused, "sampo posture"):
            L.set("project", "project.hooks", "lite", p=self.p.slug)
        with open(os.path.join(LIB, "cli.py"), encoding="utf-8") as f:
            text = f.read()
        for key, a in cat_project.PROJECT_ADAPTERS.items():
            self.assertIn(f'"{a.verb.split()[1]}"', text, key)


if __name__ == "__main__":
    unittest.main()
