#!/usr/bin/env python3
"""The test suite across the cores (T-0133): the tests `unittest discover` finds, one test class per process (each
test already gets its own FOREMAN_HOME and repo), so the gate waits for the slowest class instead of the sum of all.
Exit 1 on any failure, with each failing class's report.

  python3 plugin/tests/run.py [-j N] [-k PATTERN] [-p GLOB] [--load N] [NAME ...]

Select a module with test_guard or one class with test_debug.Hypotheses.
To run several together, supply separate names, e.g. test_debug test_guard test_guard_exec_vectors.
"""
import argparse
import ast
import atexit
import base64
import builtins
import concurrent.futures
import contextlib
import errno
import hashlib
import importlib.util
import json
import math
import os
import random
import re
import shutil
import signal
import site
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import warnings
import zlib

try:
    import fcntl
except ImportError:  # Windows: no flock, so no slot pool; classes run as before
    fcntl = None
try:
    import resource
except ImportError:  # Windows: the run's own CPU goes uncounted
    resource = None

HERE = os.path.dirname(os.path.abspath(__file__))
# T-14540: remember the launcher before argument handling and runner setup.
# Library callers may import once and invoke the suite in a different process.
_STARTER = os.getppid() if __name__ == "__main__" else None


# Names a test may inherit though Sampo reads them: paths, a test's own isolation or knobs, an identity. Any other name that
# Sampo reads is kept from every class: an operator switch (OPERATOR_SWITCHES), or a new one in no list (new_switches)
HARNESS_ENV = set("""ABLATE PROFILE_INTERVAL AMBIENT_SYNC BENCH BENCH_SESSIONS CALLCARDS CALLS CARDS CGROUP CHECK_LOG CHROME CLAIMS_REMOTE CODE_ATTENDED
DISK_FREE DOCKER DOCTOR_BENCH DOCTOR_BUILD FAULT_LANE GUARD_CASES HARNESS HOME HOOK_MODULES HOOK_ORIGIN HOOK_SLACK HOOK_STAGES HOST IDEAS_WARM IMAGE_TAG JEFF_HOME LANE_CHILD LEAD_SID MARATHON
MCP_TIMEOUT NO_CARDS NO_LOCAL_MODELS NO_RIVAL NO_SESSION_LANES NOW ONEOFF PG_DIRS PILOT PILOT_ PILOT_CLAUDE PILOT_HEADLESS PILOT_LANE PILOT_VERB PLAN_TASK PLAYBOOKS PLAYWRIGHT PROJECT PY_CHILD
RECORD_OUT RECORD_ROOT RELEASE_FM RETIRED_ENGINES_TESTED RIVAL_MARK SCOUT_CHANGELOG SCOUT_INSTALLED SCOUT_LATEST SCOUT_QUICK_ONLY SCRATCH_ROOT SECRETS SESSION_ID SKILLS
CRATES_URL NATIVE_BIN NPM_URL PYPI_URL SKIP_TESTS SLOW_CLOSE_S SPEND_AS SPEND_TOWER STACK_AFTER STATE STATE_FALLBACK THREE TODAY TOWER_READONLY_EXAM WORKER_OF WORKER_SCRATCH WORKER_SESSIONS WORKS
CARGO_ROOT GENESIS_SEALED""".split())  # the last two are host paths (the cargo-lanes home, the sealed answer-key folder), read as paths only
CODE_DIRS = ("lib", "hooks", "bin")  # the folders of the plugin whose code runs
_NEW_SWITCHES = {}


def new_switches(given=None):
    """T-12264: the names set here (without their prefix) that a file of plugin/lib, hooks or bin reads and no list holds. A
    new setting changed what every test did, or reddened trunk, until somebody sorted it by hand. It is now kept from the
    tests from its first day. The library is read only when such a name is set, once a process."""
    names = {k.split("_", 1)[1] for k in (os.environ if given is None else given) if k.startswith(("FOREMAN_", "SAMPO_"))}
    names = frozenset(names - OPERATOR_SWITCHES - HARNESS_ENV)
    if names and (HERE, names) not in _NEW_SWITCHES:
        found, literal = set(), re.compile(r"""["'](?:FOREMAN|SAMPO)_([A-Z0-9_]+)["']""")
        for sub in CODE_DIRS:
            for d, _, files in os.walk(os.path.join(os.path.dirname(HERE), sub)):
                for f in files:
                    with contextlib.suppress(OSError, UnicodeDecodeError), open(os.path.join(d, f), encoding="utf-8") as fh:
                        found |= names.intersection(literal.findall(fh.read()))
        _NEW_SWITCHES[HERE, names] = found
    return _NEW_SWITCHES.get((HERE, names), set())


def child_env(tmp, cid=""):
    """A class's environment: its own TMPDIR, and local models hidden as on CI unless the caller set the switch
    (T-3229: the moons tests leaned on this box's Ollama embedders, passed here and failed on every CI run)."""
    kept_out = OPERATOR_SWITCHES | new_switches()
    env = {k: v for k, v in os.environ.items() if not (k.startswith(("FOREMAN_", "SAMPO_")) and k.split("_", 1)[1] in kept_out)  # T-3625
           and not k.startswith(override_prefixes())}  # T-4289: a test sets its own FM_STALL_ and kin, never its caller
    # Tests construct profiles under their fixture HOME. The launcher's override would redirect
    # all of them to one account, including replay, settings migration and repository trust.
    env.pop("CLAUDE_CONFIG_DIR", None)
    # T-14694: nor its session or terminal pane: the same class then had another answer in a live session than in CI.
    # A test about either sets its own.
    for key in ("CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_BRIDGE_SESSION_ID", "TMUX", "TMUX_PANE"):
        env.pop(key, None)
    # A standalone class may never import helpers, whose equivalent reset
    # then comes too late for git init -C in a fixture.
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_PREFIX"):
        env.pop(key, None)
    # T-9185: the class's scratch trees go in its own folder, never the real cache home's sampo-scratch-<uid>
    env = dict(env, TMPDIR=tmp, FOREMAN_NO_LOCAL_MODELS=os.environ.get("FOREMAN_NO_LOCAL_MODELS", "1"),
               FOREMAN_AUTO_RANK="off",  # fixture captures must never call a model, including the CLI fallback
               FOREMAN_SCRATCH_ROOT=os.path.join(tmp, "scratch"),
               # T-13534: a class whose state is the real home (no FOREMAN_HOME of its own) keeps it read-only; a fallback
               # copy of all of it (59 GB) into the class's TMPDIR filled /tmp. A test of the fallback pops this itself.
               FOREMAN_STATE_FALLBACK="0")
    # T-14276: nested fixture runners get a private run cache, even when the parent
    # selected a shared timing file explicitly. The outer runner keeps its own paths.
    env["RUNPY_PARENT_CACHE"] = _cache_base()
    env["RUNPY_PARENT_DEFAULT_CACHE"] = os.path.expanduser("~/.cache")
    env.pop("FM_TEST_TIMES", None)
    pyc = pyc_prefix()  # T-9578: the children compile what this run reads; no .pyc from an earlier run is trusted
    # A harness check must leave its checkout clean, even when a subprocess strips
    # PYTHONPYCACHEPREFIX. Permit writes in BOOT itself only, to this fresh directory.
    env.pop("RUNPY_PRIVATE_PYC", None)
    env.pop("RUNPY_PYC", None)  # an outer run's
    env.pop("RUNPY_GUARD_INDEX", None)
    if (pyc and fcntl and not SANDBOX and _env("SAMPO_TEST_WARM") != "1"
            and ".".join(cid.split(".")[:2]) in ("test_guard.GuardFriction", "test_guard.Batch6668")
            and (fd := _guard_fd()) is not None):
        env["RUNPY_GUARD_INDEX"] = str(fd)
    env.pop("FM_RUN_STOP_ON_RED", None)  # T-14728: asked of this run, never of one a test starts
    env.pop("FM_RUN_PROOF_FIRST", None)
    env.pop("FM_RUN_PROOF_UNIT", None)
    # T-14694: any run that carries the no-write flag, not a harness check alone: sampo check sets it (T-13855), and
    # every class then compiled the same large modules again, inside the tests that measure time too.
    if pyc and env.get("PYTHONDONTWRITEBYTECODE") == "1":
        env["RUNPY_PRIVATE_PYC"] = pyc
    # T-14719: helpers drops PYTHONPYCACHEPREFIX in each test, so the commands a test starts compiled every module again
    # in a tree with no __pycache__. Their own start-up shim (helpers' KEY_SHIM) reads this name.
    lib = os.path.join(os.path.dirname(HERE), "lib")
    return dict(env, PYTHONPYCACHEPREFIX=pyc, RUNPY_PYC=f"{pyc}\n{lib}") if pyc else env  # a path can hold a ":"


_PYC = {}  # T-9578: this run's bytecode folder, made on the first class and removed when the run ends
_PYC_LOCK = threading.Lock()


def pyc_prefix():
    """T-9578: a .pyc is trusted by its source's mtime (to the second) and size alone: a same-length edit that keeps the
    mtime of the text an earlier run compiled ran the old code, green, and its record named the new bytes, so the next
    run skipped the class with 'Ran 0 tests'. Each run's children keep their bytecode in one folder of this run's own, so
    they compile what they read from the text it holds. None when that folder can't be made: the children then use the
    default cache, and the risk stays."""
    with _PYC_LOCK:
        if "dir" not in _PYC:
            try:
                # T-12837: inside this pass's own folder when it has one, so the bytecode goes with the pass
                _PYC["dir"] = tempfile.mkdtemp(prefix=f"{TMP_PREFIX}{os.getpid()}-pyc-", dir=RUN_TMP)
            except OSError as e:
                _PYC["dir"] = None
                sys.stderr.write(f"run.py: no bytecode folder this run ({e.strerror}): the children use the default cache\n")
            else:
                atexit.register(shutil.rmtree, _PYC["dir"], True)
        return _PYC["dir"]


def _guard_fd():
    """No named index in a directory shared with the commands under test."""
    with _PYC_LOCK:
        if "guard" not in _PYC:
            try:
                _PYC["guard"] = tempfile.TemporaryFile()
            except OSError:
                _PYC["guard"] = None  # optional, the class can build its own in memory
            else:
                atexit.register(_PYC["guard"].close)
        return _PYC["guard"].fileno() if _PYC["guard"] else None


_OVERRIDES = None


def override_prefixes():
    """T-4289 review: core.TEST_OVERRIDES, the one list, read from the lib's source (run.py imports no sampo module, so
    the file is read, once); () when the file isn't beside this runner (a copy of run.py alone)."""
    global _OVERRIDES
    if _OVERRIDES is None:
        _OVERRIDES = ()
        why = None
        try:
            with open(os.path.join(HERE, "..", "lib", "sampo", "core.py"), encoding="utf-8") as f:
                m = re.search(r"^TEST_OVERRIDES = (\(.*?\))$", f.read(), re.M | re.S)
            if m:
                _OVERRIDES = tuple(ast.literal_eval(m.group(1)))
            else:
                why = "no TEST_OVERRIDES line matches in core.py"
        except (OSError, ValueError, SyntaxError) as e:
            why = f"core.py unreadable ({e.__class__.__name__})"
        if why:
            # T-4488: say so once; the test-env scrub then runs without the override names
            print(f"run.py: {why}; test override names are not scrubbed", file=sys.stderr)
    return _OVERRIDES

# T-3625: switches an operator sets for one run (either prefix); a test that needs one sets it itself
OPERATOR_SWITCHES = {"AHEAD_WAKE_S", "CLOSE_WORKERS", "LOAD_GATE", "LOAD_WAIT", "FULL_GATE", "SENTINEL", "SENTINEL_RUN", "SENTINEL_TREE", "NO_BACKGROUND",
                     "SLOT", "SLOTS", "SLOT_PRIORITY", "NO_SUITE_SLOT", "GATE_HELD", "GATE_WAIT", "SLOW_GATE", "INHIBITED",
                     "DRIVE_TASK", "RUN_RECOVERY", "QUIET", "AUTO_RANK", "NO_NET", "NO_LINK", "CONFINE", "SMOKE_RUNNER", "UI_CACHE_S", "UI_MIN_BUILD_S", "UI_STALE_S", "UI_HEAVY_S", "UI_HEAVY_REFRESH", "BURN_SCAN_S", "FOLD_EVERY_S",
                     "IGNORED_CACHE_S", "LAND_RED_SKIP_S", "DEFER_AS_TASK", "SECFIND_AS_TASK", "NO_TEST_CACHE",
                     "FAST",  # T-3571: SAMPO_FAST=0 sends every call past sampo-fast; test_fast_equiv needs it on
                     "NO_PREFETCH",  # T-3589: SAMPO_NO_PREFETCH=1 turns off the land's next-batch check; never a test's
                     "CPU_BASE", "CPU_GATE", "CPU_FLOOR_S",  # T-3757: the train's CPU baseline is never a test's
                     "PILOT_SWEEP_MAX",  # T-6331: lanes one lane pilot --all sweep reviews at once (FOREMAN_ prefix either way)
                     "HAND_CLOSE",  # T-6187: 0 turns off the closer pass a land ends with; a land test never inherits it
                     "SHAPE_RUNS",  # T-4947: how many lanes' repo-shape stages run at once
                     "UNMETERED_MODEL_URL",  # pricing exemptions are operator choices and never inherited by tests
                     "CC_CHANGELOG_URL"}  # T-3339: the Claude Code changelog mirror the landscape scan reads (outside.py)


SLOT_ENV = "SAMPO_SLOT"  # T-3252: set in a class's children, so a run.py inside a slot never waits on its parent's pool
OPERATOR_SWITCHES.add("NO_AUTOUPDATE")  # T-3882: isolated release fixtures control their own update switch.
OPERATOR_SWITCHES.add("VERB_ID")  # the launcher accounts for the parent. Test fixtures start a fresh chain.
OPERATOR_SWITCHES.add("TEST_WARM")  # T-12435: =1 forks each class from one warm worker (warmpool.py); a test sets its own
OPERATOR_SWITCHES.add("WORKERS")  # T-11091: SAMPO_WORKERS=0 keeps a run off the remote test workers; no class sees it
OPERATOR_SWITCHES.add("JUDGE_WINDOW_S")  # T-10780: seconds a land holds a judge lane for others to join its train; a test sets its own
OPERATOR_SWITCHES.add("TASK")  # T-10567: task-layer caps and standing autonomy
OPERATOR_SWITCHES.add("FIRST_REVIEW")  # T-10163: only a fixture may choose to relay review findings.
OPERATOR_SWITCHES.add("SHADOW_MEASURE")  # T-14506: only the operator opts into additional local comparisons
OPERATOR_SWITCHES.add("CHILD_ENV_ALLOWLIST")  # T-8173: opt-in in each synthetic child fixture.
OPERATOR_SWITCHES.add("TEST_REPEAT_LOCAL")  # exact job IDs for this invocation only
OPERATOR_SWITCHES.add("SPEND_OPERATION")  # the reservation a session runs under is never a test's (a fixture books its own).
OPERATOR_SWITCHES.add("SPEND_NIGHT")  # nor is the night whose heartbeat runs the suite: a test's spend rows name no night.
OPERATOR_SWITCHES.add("LOCAL_ONLY")  # Routing fixtures select their own policy and use fake transports.
# A child test chooses its own scheduler, resource budgets, review scope, proof settings and external roots.
OPERATOR_SWITCHES.update({"SUPERVISE", "IMPLIED", "LAND_WALL_S", "MERGE_PRIO", "NIGHT_EVERY_H", "REVIEW_PILOTS",
                          "SPEC_GATES", "WORKER_SCOPE", "AUDIT_REVIEW", "EXAM_RUN", "PROOF_ORIGIN", "CONFIG_DIR",
                          "FACTORY_BIND_ROOTS", "HOLD_FILING", "LAND_MUTATE", "LAND_MUTATE_SECONDS"})
OPERATOR_SWITCHES.add("CAPTURE_IDLE")  # T-7427: the pool's idle diagnosis is opt-in
OPERATOR_SWITCHES.add("LOOP_EVENT")  # T-5476: the suite can run inside an automation's entry; a test starts its own events
OPERATOR_SWITCHES.add("MCP_WRITES")  # T-13192: only the user lets the MCP server write; a test sets its own
OPERATOR_SWITCHES.add("LANE_TOKEN_BUDGET")  # a lane's token allowance is not a fixture's
OPERATOR_SWITCHES.update({"LANE_MEMORY_PERCENT", "LANE_OOM_ADJ", "TERMINAL"})  # Worker limits and terminal theme belong to the operator.
OPERATOR_SWITCHES.add("CHECK_WAIT")  # T-12601: seconds a criterion's check waits for the repo's check claim; a test sets its own
OPERATOR_SWITCHES.add("CLOSE_PASS_S")  # train.py: the closes-only land's time budget in seconds; a test sets its own
OPERATOR_SWITCHES.update({"MINE", "POSTMERGE_COVER"})  # T-11138: mining is opt-in. T-8470: set by a land for its own closes; a test sets its own
OPERATOR_SWITCHES.add("UI_HEAVY_REFRESH")  # T-12968: marks the detached fm ui run that reads the heavy sections; a test sets it itself
OPERATOR_SWITCHES.add("ROUTER_LOG")  # T-12969: the path of the local router's call log the pane's MODELS panel reads; a test sets its own
OPERATOR_SWITCHES.add("UI_HEAVY_S") # T-12968: seconds the kept heavy sections may age before a refresh; a test sets its own
OPERATOR_SWITCHES.add("LANE_PREVIEW_BUDGET_S")  # T-3268: the lane list preview's time budget; a test sets its own
OPERATOR_SWITCHES.add("FACTORY_DATA")  # T-10519: the Factory's state folder; a test passes --data, never an operator's folder
OPERATOR_SWITCHES.add("REQUIRE_FRAME_BUDGET")  # T-12432: 1 makes a host too busy to measure the frame intervals a miss, not a skip; a gate on an idle node sets it
OPERATOR_SWITCHES.add("REMOTE_CAP")  # T-8900: slots per remote host for network calls; a test sets its own
OPERATOR_SWITCHES.add("LAND_NICE")  # T-5527: the nice level a land or train lowers itself to; a test sets its own
OPERATOR_SWITCHES.add("LAND_HANDOFF")  # T-5733: the land lock's descriptor a restart's exec hands on; a land sets it itself, never a test's
OPERATOR_SWITCHES.add("PROVE_RED_T")  # T-6822: the cap on prove's red run of the start tree; a test sets its own
OPERATOR_SWITCHES.add("LANE_MEM_WAIT")  # T-9085: seconds a lane new waits for memory (the runner sets 0); a test sets its own
OPERATOR_SWITCHES.update({"SPAWN_MEM_GB", "SPAWN_LOAD_PER_CPU"})  # T-14453: admission tests set their own thresholds
OPERATOR_SWITCHES.add("MEM_FLOOR_MB")  # T-9085: the MemAvailable floor a run waits under; a test sets its own
OPERATOR_SWITCHES.add("MEM_PSI_BAR")  # T-9085: the memory pressure bar a run waits above; a test sets its own
OPERATOR_SWITCHES.update({"STEWARD_RETRAIN", "STEWARD_CLOSES"})  # Never inherit training cadence or opt-in.
OPERATOR_SWITCHES.add("DISK_TIDY")  # T-5316. A cleanup grant must never reach a test.
OPERATOR_SWITCHES.add("DISK_HOLD")  # T-5081: =off lets one Rust builder lane through the disk hold; a test sets its own
OPERATOR_SWITCHES.add("LOCAL_FIRST")  # T-6061: off sends every S lane to a Claude builder; a test sets its own
OPERATOR_SWITCHES.add("RUN_BATCH")  # T-13178: shared builders are explicitly opt-in
OPERATOR_SWITCHES.add("RUN_BLOCK")  # T-11454: 1 only in the runner's own task block (serve._fm); cli's block reason changes with it, so a test never inherits it
OPERATOR_SWITCHES.add("NO_JOIN")  # T-4267: a run's own switch, never a test's
OPERATOR_SWITCHES.add("SPAWN_TABLE")  # T-5835: =off turns the spawn table's fill and lookup refusal off; a test sets its own
OPERATOR_SWITCHES.add("LANE_PILOT")  # T-5708: =off stops the detached lane pilots; a test of the pilot sets its own
OPERATOR_SWITCHES.add("FAST_LAND")  # T-10630: =0 sends every land to the gated train; a test sets its own
OPERATOR_SWITCHES.add("PILOT_MAIN")  # T-5706: the lane pilot's pinned main checkout; a headless run's, never a test's: a test sets its own
OPERATOR_SWITCHES.add("NO_REEXEC")  # T-5735: stops a long-running loop's re-exec onto new code; a test of the re-exec sets its own
OPERATOR_SWITCHES.add("PROCESS_TIER")  # T-5713: =off gives today's S, M and L tiers; a test that needs it sets it itself
OPERATOR_SWITCHES.add("READ_DEDUPE")  # T-6064: =off answers every repeat Read whole; a test of the dedupe sets its own
OPERATOR_SWITCHES.add("CARD_ORIGIN")  # T-5613: a bench arm names its calls "bench"; never a test's origin, a test sets its own
OPERATOR_SWITCHES.add("TRAIN_PROBES")  # T-3770: a runner's probe switch is never a test's
OPERATOR_SWITCHES.add("REDFIRST")  # T-6155: =off stops the plan-time red-test job; helpers sets it off and RedFirst sets it on
OPERATOR_SWITCHES.add("REVIEW_DEPTH")  # T-5841: =full gives every review all five lenses; a test that needs it sets it itself
OPERATOR_SWITCHES.add("EFFORT")  # T-6124: =off restores today's effort mapping; a test that needs it sets it itself
OPERATOR_SWITCHES.add("HUNK_RESOLVER")  # T-5859: =off stops the train's local-model merge of small conflicts; a test sets its own
OPERATOR_SWITCHES.update({"RETRIEVAL", "RETRIEVAL_EMBED"})  # T-10499: =bm25 stops the retrieval layer's embedder; the embedder's profile name; a test passes its own
OPERATOR_SWITCHES.add("TOWER_GAP")  # T-3504: the tower-update push gap; a test that needs it sets it itself
OPERATOR_SWITCHES.add("TEST_RUN_ID")  # T-4268: the check's id for its gate's record; a nested run in a class never gets it
OPERATOR_SWITCHES.add("DIE_WITH_PARENT")  # T-5910: set on a local builder's child env so its whole run dies with the wrapper; a test never inherits it, a test of it sets its own
OPERATOR_SWITCHES.add("RUN_ORIGIN")  # T-6006: who started this run (land, verify, ship, probe); a class's own run names its own
OPERATOR_SWITCHES.add("CACHE_FULL")  # T-5482: a whole run skips its cached classes (the train and the behind verify set it); never a test's
OPERATOR_SWITCHES.add("RESUME_TREE")  # T-16033: the strict check's tree, for its one run.py; a class or a nested run never gets it
OPERATOR_SWITCHES.add("NO_LEAD")  # T-5771: the no-lead drill's switch (SAMPO_NO_LEAD=1); a drill test sets its own, a class never inherits it
OPERATOR_SWITCHES.add("HOLD_JOBS")  # T-5465: how many lane holds run at once; the operator's knob, a test sets its own
OPERATOR_SWITCHES.add("SHAPE_BATCH_WALL_S")  # T-5380: a shape batch's wall in seconds; the operator's, a test passes its own
OPERATOR_SWITCHES.update({"UNMERGED_MAX", "LAND_BACKLOG"})  # T-10336: the brief caps' env overrides; a test sets its own
OPERATOR_SWITCHES.add("PILOT_FIX_ROUNDS")  # T-5707: FOREMAN_PILOT_FIX_ROUNDS=1 or 2 sets the lane pilot's fix rounds; a test sets its own
OPERATOR_SWITCHES.add("ANDON_DECIDE")  # T-9007: record (default), on or off, what a stopped lane's question gets; a test sets its own
OPERATOR_SWITCHES.add("BENCH_MIN_FREE_GB")  # T-3747: the operator's disk budget for bench builds; the low-disk test sets its own
OPERATOR_SWITCHES.add("NO_COVERED")  # T-4288: the "Already covered?" note's switch; helpers set the tests' default, Covered its own
OPERATOR_SWITCHES.add("WORKSET")  # T-6062: the explorer's off switch; helpers set the tests' default, WorkingSet its own
OPERATOR_SWITCHES.update({"BRIEF_VERIFY", "BRIEF_VERIFY_S", "BRIEF_SWEEP_S"})  # T-6063: the brief-time verify's switch and cap; helpers set the tests' default, AlreadyTrue its own
# T-4239: a land's ship pin, caps and line stamp are the land's (its gate runs these tests inside it), never a test's
OPERATOR_SWITCHES.update({"SHIP_AT", "SHIP_TIMEOUT_S", "LAND_SHIP_WAIT_S", "LAND_STAMP", "LAND_STANDING_SHIP"})  # T-5938: the last is the land's marker on its standing ship
OPERATOR_SWITCHES.add("LAND_KEEP_POLL_S")  # T-5436: how often an idle land --keep looks for a finished lane; Keep tests set their own
OPERATOR_SWITCHES.update({"SHIP_HOLD_TIMEOUT_S", "SHIP_STEP_TIMEOUT_S", "SHIP_PHASE_FILE"})  # T-5985: a land's ship's per-phase bounds and the file it names its phases in
OPERATOR_SWITCHES.add("BIG_HOLD_S")  # T-4223: an operator's turn budget for a big task; a hold test sets its own
OPERATOR_SWITCHES.update({"WAIT_LIMIT_S", "WAIT_SETTLE_S", "WAIT_TRAIN_POLL_S", "WAIT_BUILDER_POLL_S"})  # T-4525, T-4692, T-6311: the wait timer's limits; its tests set their own
OPERATOR_SWITCHES.add("LANE_CHECKS")  # T-4491: how many lane checks run at once; an accept test sets its own
OPERATOR_SWITCHES.add("NO_PROMPT_MAC")  # T-4844: leaves prompt events unmarked; the hook tests set it themselves, a signing test clears it
OPERATOR_SWITCHES.add("KEEP_ORPHAN")  # T-4538: a detached run that outlives its starter; a test that needs it sets it itself
OPERATOR_SWITCHES.add("SLOT_RESERVE")  # T-4650: the reserved slots' off switch is the operator's, never a test's
OPERATOR_SWITCHES.add("SLOT_TRACE")  # T-4685: the slot trace is an operator's, never a test's
OPERATOR_SWITCHES.add("SLOT_FAIR")  # T-4688: the fair share's off switch is the operator's, never a test's
OPERATOR_SWITCHES.add("NO_CPU_IDLE")  # T-4988: helpers set it so no test idles the session's real CPU scope
OPERATOR_SWITCHES.add("SLOT_LOW")  # T-4570: the post-merge verify's runs yield slots to waiting builders; never a test's
OPERATOR_SWITCHES.add("AUTOMATIONS")  # T-6438: "draft" turns on the repo-profile nudge at SessionStart; a test sets its own
OPERATOR_SWITCHES.add("NO_LEFTOVER_SCAN")  # T-4720: the test base sets it itself; a caller's never reaches a test of the scan
OPERATOR_SWITCHES.add("NO_BOOK_CARDS")  # T-5094: the playbook notes' off switch; helpers set the tests' default
OPERATOR_SWITCHES.add("CARGO_CAP_BYTES")  # T-4717: the operator's cap on the shared cargo cache; a test sets its own
OPERATOR_SWITCHES.add("CARGO_FREE_FLOOR_BYTES")  # T-5874: the free-space floor that shrinks that cap; a test sets its own
OPERATOR_SWITCHES.add("CARGO_SHARED")  # T-4717: the operator's off switch for the shared cargo target; a test sets its own
OPERATOR_SWITCHES.add("LOCK_WAIT")  # T-3350: how long a write waits for the project lock; a lock test sets its own
OPERATOR_SWITCHES.add("KNOWN_RED_MIN")  # T-4269: how long a red class's record is believed; a nested run's is its own
OPERATOR_SWITCHES.add("EVIDENCE_TREE")  # T-3536: the tree an evidence run started on, for the command it runs; a test never inherits it
OPERATOR_SWITCHES.add("SESSION_SLOTS_DIR")  # T-5386: where an exam's endpoint session slots are locked; a slot test sets its own
OPERATOR_SWITCHES.add("TEST_MEM_MB")  # T-6926: the per-process data cap of a run's classes; a nested run in a class sets its own
# T-11509 (trunk red from the 2026-12-07 merges): the factory agent's hub and enrollment token (T-10510) would enroll a
# test against a real hub, and the bus watcher's re-exec cursor (T-5199) is its own handoff: none ever reaches a class
OPERATOR_SWITCHES.update({"FACTORY_HUB_URL", "FACTORY_ENROLLMENT_TOKEN", "WATCH_CURSOR"})
OPERATOR_SWITCHES.add("RUN_UNIT")  # T-7051: FOREMAN_RUN_UNIT marks the run unit's own start (serve); a test never inherits it
OPERATOR_SWITCHES.add("PLAN_RETRY")  # T-9691: FOREMAN_PLAN_RETRY sets the seconds before a planned head is planned again (serve.PLAN_RETRY); the tests set it low themselves, never inherit it
OPERATOR_SWITCHES.add("START_WORKERS")  # T-12441: SAMPO_START_WORKERS sets the lane starts a run runs at once (serve.START_WORKERS); a test never inherits it
OPERATOR_SWITCHES.add("OUTSIDE_EYES_MODEL")  # T-3490: =1 lets the hourly outside-eyes sweep ask a local model; a test sets its own
# T-13430: a gated land's approval handoff (its pipe's descriptor, the ack, the approving pid) is a land's own, never a test's
OPERATOR_SWITCHES.update({"LAND_APPROVAL_FD", "LAND_APPROVAL_ACK", "LAND_APPROVER"})
OPERATOR_SWITCHES.add("UNATTENDED")  # T-10926: marks an unattended spawn (deny, don't prompt); a test of it sets its own
OPERATOR_SWITCHES.add("MINE")  # T-11388: SAMPO_MINE=on starts the session-end miner; its tests switch it on themselves
OPERATOR_SWITCHES.add("POSTMERGE_COVER")  # T-8470: a land marks its own check with it; a test never inherits it
OPERATOR_SWITCHES.add("FENCE_EXEMPT")  # T-13242: the write fence's mark on its exempt CLI; the fence sets it, never a test's
MEM_MB = 6144  # T-6926: the data cap of each process a class runs, in MB (a busy loop reached 38.7 GB and took the session)
MEM_FLOOR_ENV = "SAMPO_MEM_FLOOR_MB"  # T-9085: a run waits for a CPU slot while MemAvailable is under this (0 is the default, not off)
MEM_PSI_ENV = "SAMPO_MEM_PSI_BAR"  # T-9085: ... or while the memory full avg10 is over this (0 is the default, not off)
MEM_FLOOR_MB = MEM_MB  # T-9085: one class's cap: a run starts only when one more class's memory fits (35 suites on 60 GB)
MEM_PSI_BAR = 10.0  # T-9085: full avg10 of /proc/pressure/memory: every task stalled for a tenth of the last 10 s
MEM_POLL = 1.0  # T-9085: a waiting run reads the memory at most this often
MEM_SETTLE = 2.0  # T-9085: a run that waited for memory starts at most once per this many seconds (its memory must show first)
CGROUP_ROOT = "/sys/fs/cgroup"
LIVE_CLASSES = set()  # T-4538: the class processes running now (each leads its own session, so its pid is its group)
PARENT_POLL_S = 1.0  # T-4538: how often a run checks that the process which started it is still alive
ENDED = []  # T-4399: the signal (SIGTERM, SIGINT) that ended this run from outside, set by its handler; the waits read it
ENDED_TEXT = "ended from outside"  # what a class killed by such an end, and the summary, say: 'not run', never 'failed'
ENDPOLL_S = 0.5  # T-4399: how often a class's wait reads whether the run was ended (a few wake-ups a second, not more)
STACK_WAIT_S = 1.0  # T-7361: how long a timed-out class gets to write its stacks (SIGUSR2) before its group is SIGKILLed


def _env(name):
    """T-3442: SAMPO_X, or FOREMAN_X once importing sampo renamed it (core.mirror_env), as in every test process."""
    return os.environ.get(name) or os.environ.get("FOREMAN_" + name[len("SAMPO_"):])


def mem_cap_mb():
    """T-6926: SAMPO_TEST_MEM_MB, the data cap of each process a class runs; 0 (or below) is off, a bad value keeps
    MEM_MB."""
    try:
        return max(0, int(_env("SAMPO_TEST_MEM_MB") or MEM_MB))
    except ValueError:
        return MEM_MB


def _mem_number(name, default):
    """T-9085: a finite number above 0 from the env; unset, bad, negative, 0, nan or inf: default. 0 is not an off switch
    (review r5: a builder's SAMPO_MEM_FLOOR_MB=0 switched the gate off for its process tree); a nan or a typo's minus sign
    would read as 0 and do the same."""
    try:
        value = float(_env(name) or default)
    except ValueError:
        return float(default)
    return value if math.isfinite(value) and value > 0 else float(default)


def mem_floor_default():
    """T-9085: MEM_FLOOR_MB, but never over half the machine's MemTotal (an 8 GB laptop's floor is 4 GB, not a 6 GB one it
    can never reach: every run would wait its whole wait); MEM_FLOOR_MB when /proc/meminfo can't be read."""
    try:
        with open("/proc/meminfo") as f:
            total = next(int(x.split()[1]) for x in f.read().splitlines() if x.startswith("MemTotal:")) / 1024
    except (OSError, ValueError, StopIteration):
        return float(MEM_FLOOR_MB)
    return min(float(MEM_FLOOR_MB), total / 2)


def mem_floor():
    """T-9085: SAMPO_MEM_FLOOR_MB in MB, the default floor when unset, bad or 0 (no setting turns the floor off; a floor of 1 MB
    never trips, which is how the tests keep it quiet)."""
    return _mem_number(MEM_FLOOR_ENV, mem_floor_default())


def mem_bar():
    """T-9085: SAMPO_MEM_PSI_BAR, MEM_PSI_BAR when unset, bad or 0 (a bar of 100 never trips: a full avg10 is at most 100)."""
    return _mem_number(MEM_PSI_ENV, MEM_PSI_BAR)


def psi_full_avg10(text):
    """T-9085: the full avg10 of a /proc/pressure file's text (every task stalled), or None when it isn't there."""
    for line in text.splitlines():
        if line.startswith("full "):
            try:
                return float(next(x for x in line.split() if x.startswith("avg10=")).split("=", 1)[1])
            except (StopIteration, ValueError):
                return None
    return None


def mem_short(meminfo=None, psi=None, floor=None, bar=None):
    """T-9085: why a run should not take a CPU slot now (MemAvailable under the floor, or the memory full avg10 over the
    bar), or None. A run waits in cpu_slot while this is set; unreadable files never block. meminfo and psi may be the
    text of /proc/meminfo and /proc/pressure/memory (the tests pass them)."""
    floor = mem_floor() if floor is None else floor
    bar = mem_bar() if bar is None else bar
    if floor > 0:
        try:
            if meminfo is None:
                with open("/proc/meminfo") as f:
                    meminfo = f.read()
            avail = next(int(x.split()[1]) for x in meminfo.splitlines() if x.startswith("MemAvailable:")) / 1024
        except (OSError, ValueError, StopIteration):
            avail = None
        if avail is not None and avail < floor:
            return f"{avail:.0f} MB available, floor {floor:.0f} MB"
    if bar > 0:
        try:
            if psi is None:
                with open("/proc/pressure/memory") as f:
                    psi = f.read()
        except OSError:
            psi = ""
        stall = psi_full_avg10(psi)
        if stall is not None and stall > bar:
            return f"memory full avg10 {stall:.1f} over {bar:g}"
    return None


def _cgroup_dir():
    """This process's cgroup v2 folder, or None."""
    try:
        with open("/proc/self/cgroup") as f:
            rel = next((ln.split("::", 1)[1].strip() for ln in f if ln.startswith("0::")), None)
    except OSError:
        return None
    return os.path.join(CGROUP_ROOT, rel.lstrip("/")) if rel else None


def usable_cpus(folder=None):
    """T-4531: sampo core.usable_cpus for this runner, a copy because run.py must count before sampo is importable (a
    copy of run.py alone): the smallest of os.cpu_count(), the scheduler affinity and each cgroup v2 folder's cpu.max
    from `folder` up to CGROUP_ROOT (quota over period, rounded up, "max" none), at least 1. test_cpu_cap_count keeps
    the two equal."""
    counts = [os.cpu_count() or 4]
    try:
        counts.append(len(os.sched_getaffinity(0)))
    except (AttributeError, OSError):
        pass
    top = os.path.realpath(CGROUP_ROOT)
    d = folder
    while d and _under(os.path.realpath(d), top):
        try:
            with open(os.path.join(d, "cpu.max")) as f:
                quota, period = f.read().split()[:2]
            if quota != "max":
                counts.append(max(1, math.ceil(int(quota) / int(period))))
        except (OSError, ValueError, ZeroDivisionError):
            pass
        if os.path.realpath(d) == top:
            break
        d = os.path.dirname(d)
    return max(1, min(counts))


def _under(path, top):
    return path == top or path.startswith(top.rstrip(os.sep) + os.sep)


def slot_count():
    """T-3252: the CPUs every run.py on the machine shares: SAMPO_SLOTS, else the CPU count cut to the tightest cgroup
    quota above this process (sampo cpu cap 50 on 16 CPUs gives 8). T-5485 reserves one in eight
    machine CPUs by default. A tighter quota already leaves that headroom."""
    try:
        return max(0, int(_env("SAMPO_SLOTS")))
    except (TypeError, ValueError):
        pass
    n, d = os.cpu_count() or 4, _cgroup_dir()
    n = max(1, n - max(1, n // 8))
    while d and os.path.realpath(d).startswith(os.path.realpath(CGROUP_ROOT)):
        try:
            with open(os.path.join(d, "cpu.max")) as f:
                quota, period = f.read().split()[:2]
            if quota != "max":
                n = min(n, max(1, math.ceil(int(quota) / int(period))))
        except (OSError, ValueError):
            pass
        if os.path.realpath(d) == os.path.realpath(CGROUP_ROOT):
            break
        d = os.path.dirname(d)
    return n


def _say_memory(why, wait):
    """T-9085: the memory wait's one line per run.py process (not one per class that waits for memory). T-9085 review r5:
    it names the most the wait may last (wait seconds from now), so a silent-looking hour is said at its start."""
    with _SAY_LOCK:
        if not _MEM_SAID:
            _MEM_SAID.append(True)
            sys.stderr.write(f"run.py: waiting for memory, {why} (at most {wait:.0f} s)\n")
            sys.stderr.flush()


def _wait_exclusive(fd):
    """T-14540: a blocking flock restarts after the signal handler returns.
    Poll only on contention. Never enter a write without its lock on cancellation."""
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return
        except BlockingIOError:
            if ENDED:
                raise SystemExit(128 + ENDED[0])
            time.sleep(0.05)


def _mem_admit(folder, stamp=True):
    """T-9085: the memory gate lets one run that waited start per MEM_SETTLE. Under a lock on the folder's mem.admit file, a
    fresh reading (not a cached one) must be clear and the file's mtime at least MEM_SETTLE old; the run then stamps it, so
    the next waiter reads memory with that run's footprint in it. stamp=False only checks (T-9085 review r5: a slot run
    stamps when it takes its slot, see cpu_slot's take, so a run that finds no slot starts nothing and holds no one off).
    Returns None to start, else why not yet. Unlockable file: None (fails open, as an unreadable /proc does)."""
    if not fcntl:
        return None
    try:
        fd = os.open(os.path.join(folder, "mem.admit"), os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o644)
        with os.fdopen(fd, "r+") as f:  # O_NOFOLLOW: a symlink planted in the slot folder is refused, not written through
            _wait_exclusive(f)
            try:
                st = os.fstat(f.fileno())
                age = time.time() - st.st_mtime
                if st.st_size and 0 <= age < MEM_SETTLE:  # an empty file was never stamped; a future stamp (clock set back) is not settling
                    return f"a memory start {age:.1f} s ago is settling"
                why = mem_short()
                if why is None and stamp:
                    f.seek(0)
                    f.truncate()
                    f.write("1")
                    f.flush()
                    os.utime(f.fileno())
                return why
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)
    except OSError:
        return None


def _slot_sleep(poll, deadline):
    """Spread retries without extending the wait beyond its monotonic deadline."""
    left = deadline - time.monotonic()
    if left > 0:
        time.sleep(min(left, poll * random.uniform(1, 5)))


def _memory_wait(end, poll, folder=None):
    """T-9085: a run with no slot (SAMPO_SLOTS=0, or a folder that isn't safely mine) waits while the machine is short of
    memory, until the reading clears, `end` (a monotonic time) or the run is ended from outside. With a `folder` (the
    pool's, which exists even when its slots are off) a run that waited starts through _mem_admit, one per MEM_SETTLE,
    as a slotted one does; without one, runs this wait releases together are not spaced (the folder was unusable)."""
    waited = False
    while not ENDED and time.monotonic() < end:
        why = mem_short()
        if why is None and waited and folder:
            why = _mem_admit(folder)
        if why is None:
            return
        waited = True
        _say_memory(why, max(0.0, end - time.monotonic()))
        _slot_sleep(max(poll, MEM_POLL), end)  # T-9085: reads /proc at most every MEM_POLL, like cpu_slot


@contextlib.contextmanager
def cpu_slot(wait=3600.0, poll=0.05, small=False, low=False, narrow=False, slot_cap=None, *, cwd=None):
    """T-3252: one of the machine's CPU slots, shared by every run.py on it (mine, each builder's, the ship's, the
    post-merge verify), held while the block runs: its number, or None when nested, off (SAMPO_SLOTS=0) or the wait ran
    out (the class then runs anyway: a slow run beats a hung one). A slot is a lock file, so the kernel frees it when
    its holder dies and a crashed runner leaks nothing. T-3614: while a SAMPO_SLOT_PRIORITY=1 run waits, other runs
    leave freed slots to it (the merge train's gate got 1/N of them beside ~10 testing builders) for defer_for(wait),
    then compete again, so a lane's run under a deadline isn't left NOT_STARTED by a long gate. T-4247: a small run (a
    selection of at most EXPRESS_CLASSES classes) first tries an express slot, without deferring to a priority waiter,
    so one or two classes start beside a gate; when those are taken it competes for the pool as any run does. T-4536: a
    small run waits at most SMALL_WAIT for either, then runs with none (a 14 s module's 13 per-test jobs, two on express,
    queued 786 s behind full suites); a run that waits SAY_WAIT or more says so once, with the seconds waited so far.
    T-4570: `low` (the post-merge verify's runs, SAMPO_SLOT_LOW=1) leaves freed slots to a waiting ordinary run too: a
    waiting class holds a wait- marker (one per process), and a low class does not take a slot while one is there, for
    LOW_MAX seconds from the process's first yield (_builder_waiting), then competes as before. T-5050: a gate (a
    priority run that is not small: its marker ends GATE_SUFFIX) is left freed slots for the whole of the run's own wait (a
    gate waiting 78 min starved after its first half hour: the cap was half a 3600 s wait), not defer_for(wait). Trade-off:
    a class that is neither small nor narrow defers to a gate for its whole wait, but takes the reserve's slots (which a
    gate never takes) once half its own wait is spent, so a gate never holds it NOT_STARTED past half its deadline; a small
    or narrow run takes them beside a gate at once. T-11013: a land
    run (origin land) holds a land- marker while any of its classes waits or runs (_land_enter), and an ordinary run (not
    priority, not low) leaves the ordinary pool to it for LAND_MAX s from its first yield. A builder after
    LAND_RESERVE_AFTER of the same land can take an idle reserve when no small priority run waits. Dead markers are removed."""
    n = slot_count()
    folder = _slot_folder() if n and not _env(SLOT_ENV) and fcntl else None
    now = time.monotonic()
    mem_end = now + wait  # T-9085: the memory wait runs to the full wait, a small run's too (SMALL_WAIT is for the slot)
    if not folder:  # nested, off, no flock (Windows) or a folder that isn't safely ours: run without one, after the memory
        if not _env(SLOT_ENV):  # T-9085: a nested run's parent passed the memory gate; it waits for none (the class would sit)
            _memory_wait(mem_end, poll, _slot_folder() if fcntl else None)  # the memory wait holds slotless runs as well
        yield None
        return
    fast, ordinary = lanes(n)
    order, prio, mark = random.sample(ordinary, len(ordinary)), _class_priority(folder), None  # T-9085: `now` (above) also times the memory wait
    def slot_deadlines(t0):  # T-9085 review r5: the slot wait's deadlines, from t0 (now, or the moment memory cleared)
        # T-13574: the caller's own bound (mem_end) caps each of them: a memory wait spends the deadline, and the slot
        # wait after it does not start the whole wait again (a run at its --deadline waited 2x that, under load)
        # T-3913: debit the worker queue only from the slot wait, never from the memory allowance above.
        cap = SMALL_WAIT if slot_cap is None else min(SMALL_WAIT, slot_cap)
        return (min(t0 + (min(wait, cap) if small else wait), mem_end), min(t0 + defer_for(wait), mem_end),
                min(t0 if narrow else t0 + wait / 2, mem_end))
    end, defer, reserve_at = slot_deadlines(now)
    got, said = None, False
    told = False  # T-3421: this class wrote the process's one 'waiting' line, so it writes the 'got' line
    low, marked = low and not prio, False
    fair = fair_on()
    if fair:
        tidy_slots(folder, n)
    # T-4685: a narrow run takes the reserve's slots but the last after the pool's own, and without deferring to a priority
    # waiter there (a gate draws on the ordinary slots alone, so it never wants the reserve). T-5050: a run that is neither
    # narrow nor small takes them too, but only beside a waiting gate and once half its own wait is spent: the gate keeps
    # the pool's slots for its whole wait, and the run under a deadline is then never left NOT_STARTED beside it (T-3614)
    extra = narrow_lane(n) if not small and not prio and not low else ()
    land = is_land() and _land_enter(folder)  # T-11013: this land class is counted until it ends (the finally below)
    ship = _env(PRIO_ENV) == SHIP_PRIO and not is_land()  # T-11038: a ship's class asks its priority again on every pass
    mem_at, mem_why, mem_waited = None, None, False  # T-9085: the memory reading, taken at most every MEM_POLL seconds
    slot_from = None  # T-9085 review r5: when memory cleared for this run (its slot wait starts then, not at `now`)

    def take(names):  # T-9085 review r5: a run that waited for memory stamps mem.admit only as it takes a slot, under the lock
        # its check reads under: a run that finds no slot starts nothing and holds no other run off for MEM_SETTLE
        grabbed = _take(folder, names)
        if grabbed and mem_waited and _mem_admit(folder) is not None:  # short or settling since the pass's reading: back
            os.close(grabbed[1])
            return None
        return grabbed
    try:
        while True:
            if ship:  # T-11038: a land that starts while this class waits makes it an ordinary class (it yields to the land)
                prio = _class_priority(folder)
                if mark and not prio:
                    _unmark(mark)
                    mark = None
            # T-9085: a run waits while the machine is short of memory: it takes no slot meanwhile (nor a reserve or
            # express one), says why once, and starts when the reading clears; the wait's end still starts it (as above)
            if mem_at is None or time.monotonic() - mem_at >= MEM_POLL:
                mem_at, mem_why = time.monotonic(), mem_short()
            if mem_why:
                mem_waited = True
                _say_memory(mem_why, wait)
                if ENDED or time.monotonic() >= mem_end:
                    break
                _slot_sleep(poll, mem_end)
                continue
            # T-9085: a run that waited starts through _mem_admit, one per MEM_SETTLE on a fresh reading, so the waiters
            # the reading cleared together do not all take a slot on the same stale 'clear'
            if mem_waited and (mem_why := _mem_admit(folder, stamp=False)):
                _say_memory(mem_why, wait)
                if ENDED or time.monotonic() >= mem_end:
                    break
                _slot_sleep(poll, mem_end)
                continue
            if mem_waited and slot_from is None:  # T-9085 review r5: memory cleared: the slot wait runs from now
                slot_from = time.monotonic()
                end, defer, reserve_at = slot_deadlines(slot_from)
            land_yield = not prio and not low and _land_yield(folder)
            # A wide land cannot draw on the reserve. After a minute waiting, every builder competes
            # for the same one idle spare, leaving the last for small checks. No extra slots or pods.
            if (land_yield and _ORIGIN["v"] == "builder" and not wants_priority()
                    and _land_reserve_due()
                    and (spare := narrow_lane(n)[:1]) and not _prio_waiting(folder, reserve=True) and (got := take(spare))):
                break
            if small and not land_yield and (got := take(fast)):
                break
            # T-4789: why this pass leaves a free slot alone (the closing line counts it), and one read of the folder for it
            why, snap, gated = None, {}, False
            if not prio:
                # T-4789: a run holding none yet defers only to a priority run that holds none either (its first slot goes
                # first, T-3614); a gate holding slots leaves the others their first, else its marker held a stream of short
                # runs off and the gate unmarked at every first slot it left: a race it lost. Held is this process's own
                # count (with a grace after its last), not the slot files, which read a builder between two jobs as none.
                # Fair off: the old rule, a priority waiter is deferred to whatever this run holds, for DEFER_MAX at most
                # across the process (every call restarted its own, so a marked waiter holding none held a class 300 s each)
                # A priority episode is one waiter's stay: a pass that sees no priority waiter ends it, so the next waiter (a
                # ship's gate after a small priority run) gets its own bounded deferral
                # T-5050: a gate's marker (-g: a priority run that is not small) is deferred to for as long as it waits, not
                # DEFER_MAX (a gate waiting 78 min drew 1/N of the freed slots after its first 5); it holds a marker only
                # while it waits, and small and narrow runs still take their reserve's slots first, above and below
                now_m, prio_w = time.monotonic(), _prio_waiting(folder)
                gate_w = gated = prio_w and _prio_waiting(folder, suffix=GATE_SUFFIX)
                if not prio_w:
                    _DEFER["first"] = None
                bounded = now_m < defer and (_DEFER["first"] is None or now_m < _DEFER["first"] + DEFER_MAX)
                if prio_w and ((gate_w and now_m < end) or bounded) and (not fair or _holding() or _prio_first(folder, n, order, snap)):
                    why = LEFT_PRIO
                    if _DEFER["first"] is None and not gate_w:  # a gate's wait spends no plain marker's bound
                        _DEFER["first"] = now_m
                elif low and _builder_waiting(folder, order if fair else None, n, snap):
                    why = LEFT_LOW
            if land_yield:
                why = LEFT_LAND
            behind = bool(why)
            # T-4688: a run holding its share leaves a freed slot to a waiting run that holds less (a gate held all six for
            # 10+ minutes: each job that ended took the next at once, so a second run never found one free)
            share = fair and not behind and _yield_open() and _over_share(folder, n, order, prio, snap)
            if share:
                why = LEFT_SHARE
            if share:
                _yield_begin()  # one window for the process (FAIR_MAX), then a cooldown: a stuck waiter costs it once
            # T-4789: a prio run that refuses a free slot keeps its marker: the waiter it leaves it to holds none, and a run
            # holding none does not defer to a marker whose run holds a slot (the unmark let the other runs win 15 threads to
            # 3 for the rest)
            if not behind and not share:
                if got := take(order):
                    break
            if extra and not land_yield and (narrow or (gated and time.monotonic() >= reserve_at)) and (got := take(extra)):
                break
            if not said and time.monotonic() - now >= SAY_WAIT:
                said = True
                with _SAY_LOCK:  # T-4536: one line per run.py, not one per class waiting in its pool
                    if not _SAID:
                        _SAID.append(True)
                        told = True
                        # T-13574: reuse this pass's lock snapshot. Keep paths and commands out of stderr.
                        owners = _holders(folder, n, snap)
                        pids = sorted({pid for pid in owners.values() if pid > 0})
                        label = ", ".join(map(str, pids[:8])) or ("unknown" if owners else "none observed")
                        if len(pids) > 8:
                            label += f" (+{len(pids) - 8} more)"
                        sys.stderr.write(f"run.py: waiting for a CPU slot, {time.monotonic() - now:.0f} s "
                                         f"(holder PIDs {label})\n")
                        sys.stderr.flush()
            if _env(TRACE_ENV) == "1":  # T-4685: what this refusal read
                _trace(folder, n, small, time.monotonic() - now, narrow)
            if ENDED or time.monotonic() >= end:  # T-4399: a run ended from outside takes no slot any more
                break
            if prio and not mark:
                mark = _mark(folder, suffix="" if small else GATE_SUFFIX)  # T-5050: a gate's is deferred to all its wait
            elif not prio and not low and not marked:  # T-4570: an ordinary run waiting is what a low class yields to
                marked = _wait_enter(folder, small and fair)  # the -s marker is T-4688's: fair off, the old rule
            began = time.monotonic()
            _slot_sleep(poll, end)
            if why and _free_slot(folder, n, order):  # T-4789: a slot is still free after the pass: the count is a lower bound
                _left_add(why, began, time.monotonic())
    finally:
        if marked:
            _wait_leave()
        if mark:
            _unmark(mark)
        if land and not got:  # a land class that got no slot ends here; one that got one ends after its block
            _land_leave()
    if not got:
        yield None
        return
    if told:  # T-3421: the class that said it was waiting says the wait ended: a caller's hang guard saw silence before
        sys.stderr.write(f"run.py: got a CPU slot after {time.monotonic() - now:.0f} s\n")
        sys.stderr.flush()
    counted = got[0] in ordinary  # T-4789: a reserve or express slot is not the pool's: it does not make a run a holder
    if counted:
        _held_add(1)
    try:
        # Keep the numeric first 32 bytes readable by older runners. The locked file alone
        # carries the holder's location. No command, output or environment is recorded.
        with contextlib.suppress(OSError, ValueError):
            kind = "priority" if prio else "low" if low else "normal"
            data = json.dumps([kind, os.path.abspath(cwd or os.getcwd())]).encode()
            if len(data) <= 8192 and os.fstat(got[1]).st_mode & 0o077 == 0:
                os.pwrite(got[1], str(os.getpid()).encode().ljust(32) + data, 0)
        yield got[0]
    finally:
        with contextlib.suppress(OSError):
            os.ftruncate(got[1], 0)
        os.close(got[1])  # closing it frees the slot
        if counted:
            _held_add(-1)
        if land:  # T-11013: the land's marker goes once its last class has ended
            _land_leave()


EXPRESS = ("x0", "x1")  # T-4247: the express slots' lock files, beside the pool's "0".."N-1" in the same folder
EXPRESS_CLASSES = 2  # T-4247: a run of at most this many classes may take an express slot
DEFER_MAX = 300.0  # T-4247: a non-priority run leaves freed slots to a waiting priority run at most this long
GATE_SUFFIX = "-g"  # T-5050: a waiting gate's prio- marker ends so (not a small run's): DEFER_MAX does not bound it
_DEFER = {"first": None}  # T-4789: when this process first deferred to the priority waiter now there: its DEFER_MAX runs from
# there, whichever class asks, and a pass that sees no priority waiter clears it (the next waiter gets its own)
SMALL_WAIT = 20.0  # T-4536: a small run waits at most this long for a slot (express or pool), then runs with none
SAY_WAIT = 5.0  # T-4536: a run that has waited this long writes one 'waiting for a CPU slot, N s' line to stderr
_SAID, _SAY_LOCK = [], threading.Lock()  # T-4536: the line is said once per run.py process, whichever class waited first
_MEM_SAID = []  # T-9085: the memory wait's line, once per run.py process (under _SAY_LOCK)
# T-4789: the reasons a run leaves a free slot alone (the closing line counts the wall seconds of each) and their spans
LEFT_SHARE, LEFT_PRIO, LEFT_LOW = "fair share", "a priority run", "the post-merge verify's yield"
LEFT_LAND = "yielded to a land"  # T-11013: an ordinary run's reason for leaving a free slot to a land (the summary's words)
LAND_RESERVE_AFTER = 60.0
LAND_MAX = 600.0  # T-11013: an ordinary run yields to a live land- marker for this long from its first yield, then competes
_LAND, _LAND_YIELD, _LAND_LOCK = {"n": 0, "mark": None}, {"first": None}, threading.Lock()  # T-11013: this process's land classes
# and their one land- marker, and when its ordinary run's yield window began (None: not begun)
LEFT_KEEP = 2048  # spans kept per reason before they are merged into their union (a long run polls tens of thousands of times)
_LEFT, _LEFT_LOCK = {}, threading.Lock()


LEFT_GAP = 0.1  # T-4789: spans of one reason this close (s) are one span: back-to-back passes differ by a file scan
_HELD, _HELD_LOCK = {"n": 0, "until": 0.0}, threading.Lock()  # T-4789: slots this process holds now, and when its last ended
HOLD_GRACE = 1.0  # T-4789: a process whose last slot just ended still counts as holding one this long (s)


def _held_add(delta):
    """T-4789: this process took (+1) or let go (-1) of a slot; the last one let go starts the grace."""
    with _HELD_LOCK:
        _HELD["n"] += delta
        if delta < 0:
            _HELD["until"] = time.monotonic() + HOLD_GRACE


def _holding():
    """T-4789: whether this process holds a slot, or let its last go less than HOLD_GRACE s ago: a builder whose job just
    ended is between two jobs, not a run holding none (the slot files read it holding none for an instant at every
    turnover, and it raced the gate for the freed slot as a first slot, T-3614)."""
    with _HELD_LOCK:
        return _HELD["n"] > 0 or time.monotonic() < _HELD["until"]


def _left_add(why, start, end):
    """T-4789: a pass of cpu_slot left a free slot alone for `why` from start to end (time.monotonic()). A span within
    LEFT_GAP s of the last one is one span with it (back-to-back passes), so a long wait keeps a few spans, not tens of
    thousands to sort; past LEFT_KEEP they are merged into their union."""
    with _LEFT_LOCK:
        spans = _LEFT.setdefault(why, [])
        if spans and max(start - spans[-1][1], spans[-1][0] - end) < LEFT_GAP:
            spans[-1] = (min(start, spans[-1][0]), max(end, spans[-1][1]))
            return
        spans.append((start, end))
        if len(spans) > LEFT_KEEP:
            spans[:] = merged_spans(spans)


def left_now():
    """T-4789: a copy of the spans kept so far, by reason."""
    with _LEFT_LOCK:
        return {why: list(spans) for why, spans in _LEFT.items()}


def _holders(folder, n, snap=None):
    """T-4789: {slot: pid} of the held slots; `snap` (one dict per pass of cpu_slot) keeps the one read for the others."""
    if snap is None:
        return slot_holders(folder, n)
    if "holders" not in snap:
        snap["holders"] = slot_holders(folder, n)
    return snap["holders"]


def _waiters(folder, snap=None):
    """T-4789: _waiter_pids, read once per `snap`."""
    if snap is None:
        return _waiter_pids(folder)
    if "waiters" not in snap:
        snap["waiters"] = _waiter_pids(folder)
    return snap["waiters"]


def _prio_first(folder, n, ordinary, snap=None):
    """T-4789: whether a waiting priority run holds none of the `ordinary` slots yet: its first slot goes before any other
    run's (T-3614), and once it holds one it owes the others theirs."""
    held = {pid for slot, pid in _holders(folder, n, snap).items() if slot in ordinary}
    return any(kind == "prio" and pid not in held for pid, kind in _waiters(folder, snap).items())


def _free_slot(folder, n, ordinary):
    """T-4789: whether one of the `ordinary` slots is free now."""
    held = slot_holders(folder, n)
    return any(s not in held for s in ordinary)


def merged_spans(spans):
    """T-4789: the union of (start, end) spans as sorted, disjoint spans (what wall_wait adds up)."""
    out = []
    for a, b in sorted(s for s in spans if s[1] > s[0]):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def left_note(left, run_s=0.0):
    """T-4789: the summary's '; left free slots to others: fair share A s, a priority run B s, ... of R s wall' for each
    reason that kept a free slot from this run over 1 s of its wall clock (the union of its spans, as waited_note's
    wall), else ''. Fair share and the verify's yield are the runs' own waits for a slot that was free."""
    parts = [(why, wall_wait(spans)) for why, spans in left.items()]
    parts = [f"{why} {w:.0f} s" for why, w in sorted(parts, key=lambda p: -p[1]) if w > 1]
    if not parts:
        return ""
    wall = max([run_s, *(wall_wait(s) for s in left.values())])
    return f"; left free slots to others: {', '.join(parts)} of {wall:.0f} s wall"


def slot_notes(waits, wait_spans, left, run_s):
    """T-4789: the closing line's slot notes: what the run waited for a slot (waited_note), then what it left free to others."""
    return waited_note(waits, wait_spans, run_s) + left_note(left, run_s)


def defer_for(wait):
    """T-4247: how long a non-priority run leaves freed slots to a waiting priority run: half its wait, at most DEFER_MAX
    (it was half the wait, up to 1800 s, so a lane's run waited out a whole gate)."""
    return min(wait / 2, DEFER_MAX)


RESERVE_ENV = "SAMPO_SLOT_RESERVE"  # T-4650: =0 puts back the two extra express files and the two-class size bound
RESERVE_SLOTS = 2  # T-4650: pool slots only a small run takes, of a pool of RESERVE_POOL * RESERVE_SLOTS or more
RESERVE_POOL = 4  # ... a pool of n gets min(RESERVE_SLOTS, n // RESERVE_POOL) of them; under 4 slots none (express files)
# T-4650: a run is small, beyond EXPRESS_CLASSES classes, when it has at most SMALL_CLASSES classes and they are expected
# to take SMALL_WORK_S s together (their last times, else half a second a test). Measured 2026-11-14: builders' modules of
# 3 to 10 classes and 13 to 30 tests (under 1 s of work) waited 285 to 411 s behind gates; a module of 300 tests is 150 s.
SMALL_CLASSES, SMALL_WORK_S = 8, 15.0


def reserved(n):
    """T-4650: how many of the pool's n slots (the highest numbers) only a small run may take: so a gate that holds every
    other slot leaves them, and the processes at once stay within the pool. 0: the switch is off, or the pool is under
    RESERVE_POOL slots (a tiny pool keeps T-4247's two extra express files)."""
    return 0 if _env(RESERVE_ENV) == "0" else min(RESERVE_SLOTS, n // RESERVE_POOL)


def lanes(n):
    """T-4650: (the slot names a small run tries first, the names every run draws from) for a pool of n slots."""
    r = reserved(n)
    return (tuple(range(n - r, n)), range(n - r)) if r else (EXPRESS, range(n))


# T-4685: a narrow run (a handful of named modules) may take the reserve's slots but its last, once the pool's own are
# held. Measured 2026-11-14: a 3-module run waited 176 s of its wall behind ONE other run.py that held all 6 ordinary
# slots while both reserved slots sat idle; the pool is the cap, so the reserve's idle slots are inside Sampo's share.
NARROW_MODULES = 6


def narrow_lane(n):
    """T-4685: the reserved slots a narrow run may take after the ordinary ones: all but the highest, which stays a small
    run's alone. A pool with fewer than two reserved slots has none (a lone reserved slot stays small-only)."""
    r = reserved(n)
    return tuple(range(n - r, n - 1)) if r > 1 else ()


def is_narrow(names, k=(), p=()):
    """T-4685: whether a run is narrow: modules named (or -k), at most NARROW_MODULES of them, no -p glob. A whole-suite
    run (no names, -k or -p) and a run beyond that many modules are not: they queue for the pool as before."""
    return bool(names or k) and not p and len(names) <= NARROW_MODULES


def small_selection(classes, jobs=(), times=None, parts=None):
    """T-4247: whether a run of these test classes is small enough for a reserved slot: at most EXPRESS_CLASSES distinct
    classes, not tests. T-4650: or, with the reserve on, at most SMALL_CLASSES that take SMALL_WORK_S s over their jobs."""
    classes = set(classes)
    if len(classes) <= EXPRESS_CLASSES:
        return True
    if not reserved(slot_count()) or len(classes) > SMALL_CLASSES:
        return False
    return sum(job_seconds(j, times or {}, parts or {}) for j in jobs) <= SMALL_WORK_S


def _take(folder, names, *, strict=False):
    """A free slot (name and locked fd), or None. A strict pool distinguishes contention from a broken lock."""
    for i in names:
        path = os.path.join(folder, str(i))
        try:
            fd = os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
        except OSError as exc:
            # A Linux job can see the host pool through a read-only mount. flock still
            # excludes host writers on that same inode. Only the optional PID stamp needs a write.
            if exc.errno != errno.EROFS or not sys.platform.startswith("linux"):
                if strict:
                    raise
                continue
            try:
                fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            except OSError:
                if strict:
                    raise
                continue
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            os.close(fd)
            if strict and not isinstance(exc, BlockingIOError):
                raise
            continue
        try:  # T-4688: a file the pool's tidy removed after this open is a lock on nothing: another run makes a new one
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or not os.path.samestat(os.lstat(path), info):
                raise OSError
        except OSError:
            os.close(fd)
            if strict:
                raise
            continue
        with contextlib.suppress(OSError):  # T-4708: the holder's pid, for the trace where /proc/locks is not there (macOS)
            os.ftruncate(fd, 0)
            os.pwrite(fd, str(os.getpid()).encode(), 0)
        return i, fd
    return None


FAIR_ENV = "SAMPO_SLOT_FAIR"  # T-4688: =0 puts back the old rule (any free slot is taken) and leaves the stale slot files
FAIR_MAX = 120.0  # T-4688: a process refuses a slot for another run's share at most this long in all, from its first refusal
FAIR_COOL = 300.0  # T-4688: after that window it does not refuse again for this long (one window, as _LOW's, not one per job)
FAIR_STUCK = 15.0  # T-4688: a waiter whose slots did not change in this long of refusals for it is stuck, not waited for
TIDY_AGE = 5.0  # T-4688: tidy_slots leaves a slot file touched more recently than this (a holder's take writes its pid)
TEMP_AGE = 60.0  # T-4688: a marker's temp file nobody holds is an orphan after this long
_TIDIED = set()  # T-4688: the (folder, pool size) whose slot files beyond the pool this process has already removed
_YIELD, _YIELD_LOCK = {"end": None, "cool": None, "seen": {}, "stuck": {}}, threading.Lock()  # window, cooldown, stuck clocks


def _yield_open():
    """T-4688: whether this process may still refuse a slot for another run's share: not in the cooldown that follows its
    window (FAIR_MAX from its first refusal, one window for every class of the run, not one per job)."""
    with _YIELD_LOCK:
        now = time.monotonic()
        if _YIELD["cool"] is not None:
            if now < _YIELD["cool"]:
                return False
            _YIELD["end"] = _YIELD["cool"] = None
            _YIELD["seen"].clear()
        if _YIELD["end"] is not None and now >= _YIELD["end"]:
            _YIELD["cool"] = _YIELD["end"] + FAIR_COOL  # from the window's end, not from this first call after it
            return False
        return True


def _yield_begin():
    """T-4688: this process refused a slot for another run's share: its window starts at the first such refusal."""
    with _YIELD_LOCK:
        if _YIELD["end"] is None:
            _YIELD["end"] = time.monotonic() + FAIR_MAX


def fair_on():
    """T-4688: whether runs share the ordinary slots fairly (SAMPO_SLOT_FAIR=0 turns it off)."""
    return _env(FAIR_ENV) != "0"


def fair_cap(ordinary, runs):
    """T-4688: how many of the `ordinary` slots one of `runs` runs may hold while another waits: its equal share, rounded
    up, and never under one (every run keeps one). Runs under 1 count as 1."""
    return max(1, -(-ordinary // max(1, runs)))


def _unmark(mark):
    """T-3614: take a waiting marker back, (fd, path) as _mark made it."""
    with contextlib.suppress(OSError):
        os.unlink(mark[1])
    os.close(mark[0])


def _waiter_pids(folder):
    """T-4688: {pid: its kind} of the runs waiting for a slot now: the live wait- and prio- markers (a marker nobody holds
    is a dead waiter's and is removed), the pid being the one in the marker's name. T-4789: the kind is "prio" (a priority
    run), "small" (a wait- marker ending -s: a run of a few classes, that wants its first slot and no more) or "wait"."""
    pids = {}
    rank = {"wait": 0, "small": 1, "prio": 2}
    try:
        names = [x for x in os.listdir(folder) if x.startswith(("wait-", "prio-"))]
    except OSError:
        return pids
    for name in names:
        path = os.path.join(folder, name)
        try:
            fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        except OSError:
            continue
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except OSError:  # held: its waiter is alive
            with contextlib.suppress(ValueError, IndexError):
                pid = int(name.split("-")[1])
                kind = "prio" if name.startswith("prio-") else "small" if name.endswith("-s") else "wait"
                if rank[kind] >= rank[pids.get(pid, "wait")]:
                    pids[pid] = kind
        else:
            with contextlib.suppress(OSError):
                os.unlink(path)
        finally:
            os.close(fd)
    return pids


def _over_share(folder, n, ordinary, prio=False, snap=None):
    """T-4688: whether this run leaves a free ordinary slot to another run: it holds its share of the ordinary slots
    (fair_cap over the runs holding one or waiting for one) and another run that waits holds less than that share. A run
    holding none never refuses; a waiter at its share is not waited for, so no slot idles while two runs both want it. A
    priority run (the merge train's gate, T-3614) keeps at least half the ordinary slots as its share, so ten waiting
    builders do not cut it to a tenth.
    T-4789: a gate (a priority run, or the full suite another is queued behind on the suite lock) owes a waiting run its
    FIRST slot and no more: an ordinary waiter is entitled to one slot, not to the equal share (a ship's run of 3846 CPU-s
    on half the pool took its whole deadline; the full suite took 45 min beside builders). A waiter in a small run is
    entitled to its first slot whoever I am, and is not counted in the divisor (it asks for a reserved slot, not a share).
    A priority waiter keeps its half."""
    me = os.getpid()
    waiting = {p: kind for p, kind in _waiters(folder, snap).items() if p != me}
    with _YIELD_LOCK:
        for key in ("seen", "stuck"):  # a waiter that died is forgotten
            for pid in [p for p in _YIELD[key] if p not in waiting]:
                del _YIELD[key][pid]
    if not waiting:
        return False
    holders = _holders(folder, n, snap)
    if all(slot in holders for slot in ordinary):  # none free: nothing to leave (the clocks restart; a found-stuck waiter stays so)
        with _YIELD_LOCK:
            _YIELD["seen"].clear()
        return False
    held = {}
    for slot, pid in holders.items():
        if pid and slot in ordinary:
            held[pid] = held.get(pid, 0) + 1
    gate = prio or _gate_held(folder)
    cap = fair_cap(len(ordinary), len(set(held) | {p for p, k in waiting.items() if k != "small"} | {me}))
    half = -(-len(ordinary) // 2)
    runs = set(held) | {p for p, k in waiting.items() if k != "small"} | {me}

    def pshare(pid):
        # a priority run's share: half the pool, or every slot but one for each other run (its first slot): ten waiting
        # builders do not cut it to a tenth, and one short run beside it does not cost it a half
        return max(cap, half, len(ordinary) - len(runs - {pid}))
    own = pshare(me) if gate else cap
    if not gate and "prio" in waiting.values():
        own = 1  # beside a priority run still below its share I have my first slot and leave the rest
    if gate and "prio" not in waiting.values():
        # a gate beside waiters that are no priority runs keeps one free slot for a first slot and takes the rest: half
        # the pool for 5 streams of short runs was a run of 28.6 s that is 13.3 s on its own, and the ship's deadline
        own = 1
        if sum(1 for slot in ordinary if slot not in holders) > 1:
            return False
    if held.get(me, 0) < own:
        return False
    now, entitled = time.monotonic(), False
    with _YIELD_LOCK:
        for pid, kind in waiting.items():
            count = held.get(pid, 0)
            if count >= (pshare(pid) if kind == "prio" else 1 if gate or kind == "small" else cap):
                continue
            if _YIELD["stuck"].get(pid) == count:  # found stuck at this count: it stays so across full-then-free cycles
                continue
            _YIELD["stuck"].pop(pid, None)  # it took or let go a slot since: it is not the stuck waiter it was
            was = _YIELD["seen"].get(pid)
            if not was or was[0] != count:  # new, or it took a slot since: the clock starts again
                was = _YIELD["seen"][pid] = (count, now)
            if now - was[1] < FAIR_STUCK:
                entitled = True
            else:  # a waiter left a free slot this long and took none is alive but stuck
                _YIELD["stuck"][pid] = count
    return entitled


def tidy_slots(folder, n):
    """T-4688: remove the slot files beyond the pool that nobody holds (the pool shrank from 16 to 8 and left 8 to 15, and the
    express files x0 and x1 once the reserve took their place), and the temp files of a marker whose process died between
    creating it and renaming it: once per process and pool size. A file is removed only under its own exclusive lock, which
    a holder's lock refuses; _take checks the file it locked is still the one named. A slot file touched in the last
    TIDY_AGE s is left, and so is a temp file younger than TEMP_AGE. Residual: a run.py from before this change opens then
    locks without the inode check, so it can still take a file this removes in the moment between; the age keeps that to
    a file that sat idle, which a run of the old code takes only when its pool is the larger."""
    if (folder, n) in _TIDIED:
        return
    _TIDIED.add((folder, n))
    try:
        names = os.listdir(folder)
    except OSError:
        return
    wall = time.time()
    for name in names:
        slot = name.isascii() and name.isdigit() and str(int(name)) == name and int(name) >= n
        temp = name.startswith((".prio-", ".wait-", ".suite-"))
        if not (slot or temp or (name in EXPRESS and reserved(n))):
            continue
        path = os.path.join(folder, name)
        try:
            fd = os.open(path, os.O_RDWR | getattr(os, "O_NOFOLLOW", 0))
        except OSError:
            continue
        try:
            if wall - os.fstat(fd).st_mtime < (TEMP_AGE if temp else TIDY_AGE):
                continue
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            os.unlink(path)
        except OSError:
            pass
        finally:
            os.close(fd)


def slot_holders(folder, n, *, details=False):
    """T-4708: {slot name: holder pid} of the slots held now, from the slots' own state on any system: a shared flock try
    on each (it fails exactly while another open file holds the slot, and is let go at once) and the pid the holder wrote
    in the file (0 if unreadable). The slots are the pool's 0..n-1 and the express files that exist."""
    held = {}
    for i in (*range(n), *EXPRESS):
        try:
            fd = os.open(os.path.join(folder, str(i)), os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | os.O_NONBLOCK)
        except OSError:
            continue
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except OSError:
            pid, kind, cwd = 0, "unknown", ""
            try:
                raw = os.pread(fd, 8224 if details else 32, 0)
                pid = int(raw[:32] or 0)
                if details and len(raw) > 32:
                    row = json.loads(raw[32:])
                    if (isinstance(row, list) and len(row) == 2 and row[0] in ("normal", "low", "priority")
                            and isinstance(row[1], str) and os.path.isabs(row[1])):
                        kind, cwd = row
            except (OSError, ValueError, RecursionError):
                pass
            held[i] = dict(slot=i, pid=pid, kind=kind, cwd=cwd) if details else pid
        os.close(fd)  # closing it lets go of a lock the try took
    return held


TRACE_ENV = "SAMPO_SLOT_TRACE"  # T-4685: =1: a run that waits prints what the slot decision read, every TRACE_EVERY s
TRACE_EVERY = 5.0
_TRACE, _TRACE_LOCK = {"at": None, "base": None}, threading.Lock()  # when the line was last said, the first throttle reading


def lock_holders(locks, inodes):
    """T-4685: {slot name: holder pid} from the text of /proc/locks and {slot name: inode}: the flock lines whose inode is
    a slot's. A pid the kernel shows as 0 or another namespace's is still a holder."""
    by_inode, held = {i: n for n, i in inodes.items()}, {}
    for ln in locks.splitlines():
        f = ln.split()
        if len(f) > 5 and f[1] == "FLOCK":
            try:
                ino = int(f[5].rsplit(":", 1)[1])
                if ino in by_inode:
                    held[by_inode[ino]] = int(f[4])
            except (ValueError, IndexError):
                continue
    return held


def _throttle():
    """T-4685: (periods throttled, periods) of this process's cgroup so far from cpu.stat, or None."""
    try:
        with open(os.path.join(_cgroup_dir() or "", "cpu.stat")) as f:
            d = dict(ln.split()[:2] for ln in f if ln.strip())
        return int(d["nr_throttled"]), int(d["nr_periods"])
    except (OSError, KeyError, ValueError):
        return None


def trace_line(waited, small, n, held, load, cpus, throttle=None, base=None, narrow=False):
    """T-4685: the one line SAMPO_SLOT_TRACE=1 prints on a refusal: what the decision read. held is {slot name: pid}; the
    reserved slots are the pool's highest numbers (lanes). load is the machine's 1-minute load, which the decision does
    not read: it is printed to set beside the holders."""
    r = reserved(n)
    ordinary = [s for s in held if isinstance(s, int) and s < n - r]
    small_only = [s for s in held if s not in ordinary]
    pids = sorted(set(held.values()))
    kind = "small" if small else "narrow" if narrow else "ordinary"
    line = (f"run.py: slot trace: waited {waited:.0f} s, {kind} run; pool {n} ({n - r} ordinary"
            f"{f', {r} small-only' if r else ', express files'}); held {len(ordinary)}/{n - r} ordinary, {len(small_only)} "
            f"small-only/express, by {len(pids)} run.py (pids {', '.join(map(str, pids)) or 'none'}); load {load:.1f} on "
            f"{cpus} CPUs (not read by the slot)")
    if throttle and base:
        dp = throttle[1] - base[1]
        line += f"; cgroup throttled {throttle[0] - base[0]} of {dp} periods since the first trace" if dp > 0 else ""
    return line + "\n"


def _trace(folder, n, small, waited, narrow=False):
    """T-4685: say what this refusal read (SAMPO_SLOT_TRACE=1), at most every TRACE_EVERY s per process."""
    with _TRACE_LOCK:
        now = time.monotonic()
        if _TRACE["at"] is not None and now - _TRACE["at"] < TRACE_EVERY:
            return
        _TRACE["at"] = now
        held = slot_holders(folder, n)  # T-4708: what the slots say, on any system; /proc/locks (Linux) refines the pids
        inodes = {}
        for i in held:
            with contextlib.suppress(OSError):
                inodes[i] = os.stat(os.path.join(folder, str(i))).st_ino
        try:
            with open("/proc/locks") as f:
                held.update(lock_holders(f.read(), inodes))
        except OSError:
            pass
        thr = _throttle()
        if _TRACE["base"] is None:
            _TRACE["base"] = thr
        load = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
        sys.stderr.write(trace_line(waited, small, n, held, load, os.cpu_count() or 0, thr, _TRACE["base"], narrow))
        sys.stderr.flush()


PRIO_ENV = "SAMPO_SLOT_PRIORITY"  # T-3614: =1 (the train's gate and probes, ship's suite, sampo check outside a lane)
_ORIGIN = {"v": "builder"}  # T-10676: who started this run (main sets it from SAMPO_RUN_ORIGIN, which is popped there)


def is_land(origin=None):
    """T-10676: whether a run's origin is land (the train's gate, the fast merge's runs): the run 100+ lanes wait on. Its CPU
    slots and suite lock go before a builder's run whatever SAMPO_SLOT_PRIORITY it inherited (train._spawn_check sets =0 for
    a low-priority check, and core.run_command sets =1 only when none is set: a land run with =0 waited as a builder's)."""
    return (origin or _ORIGIN["v"]) == "land"


def yields_to_a_land():
    """T-14081 (T-13065): whether a run's classes go to SCHED_IDLE, so a land's run beside them gets the CPU. Only a run that
    sits at nice 19 already, as everything a background runner started does: the land it started sits there too and can't
    raise itself, so nothing else tells the two apart (load 80 on 2026-12-12: the shape run was cut at its wall 18 times).
    A run at a normal priority keeps it: at idle beside 80 busy processes its classes would run into their own limits."""
    if is_land() or not hasattr(os, "sched_setscheduler") or not hasattr(os, "SCHED_IDLE"):
        return False
    try:
        return os.getpriority(os.PRIO_PROCESS, 0) >= 19
    except OSError:
        return False


SHIP_PRIO = "ship"  # T-11038: a ship's own suite (release.py's _suite_priority): priority, but it yields to a live land- marker


def wants_priority():
    """T-3614 + T-10676 + T-11038: whether this run takes freed slots first: SAMPO_SLOT_PRIORITY=1 or ship, or an origin of land."""
    return _env(PRIO_ENV) in ("1", SHIP_PRIO) or is_land()


def _class_priority(folder):
    """T-11038: whether a class of this run takes freed slots first. A ship's suite class (SAMPO_SLOT_PRIORITY=ship, origin
    not land) is priority only while no land- marker is live: beside a live land it is an ordinary class (it yields,
    _land_yield, for LAND_MAX s from its first yield). Asked per class, so a land that starts mid-suite is seen by the
    next class of the ship's suite."""
    if not wants_priority():
        return False
    return not (_env(PRIO_ENV) == SHIP_PRIO and not is_land() and _prio_waiting(folder, "land-"))


def _mark(folder, prefix="prio-", suffix=""):
    """T-3614: a waiting priority run's marker, (fd, path): locked before it takes its prio- name, so a prio- file
    nobody holds is a dead waiter's. None when it can't be made (the run then just competes). T-4570: prefix wait-
    is an ordinary waiting run's, made the same way. T-4789: suffix -s marks a small run's wait-; the prefix suite- is a
    full suite waiting on the machine's suite lock."""
    name = f"{prefix}{os.getpid()}-{random.getrandbits(32):08x}{suffix}"
    tmp, path = os.path.join(folder, "." + name), os.path.join(folder, name)
    try:
        fd = os.open(tmp, os.O_RDWR | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    except OSError:
        return None
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        os.rename(tmp, path)
    except OSError:
        os.close(fd)
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        return None
    return fd, path


LOW_ENV = "SAMPO_SLOT_LOW"  # T-4570: =1 (the post-merge verify's runs): their classes yield freed slots to waiting runs
LOW_MAX = 600.0  # T-4570: a low run.py yields to waiting runs for this long from its first yield, then competes as any run
_LOW, _LOW_LOCK = {"until": None}, threading.Lock()  # T-4570: when this process's window to yield ends (None: not begun)
_WAIT, _WAIT_LOCK = {"n": 0, "mark": None}, threading.Lock()  # T-4570: this process's waiting classes and their one marker


def is_low():
    """T-4570: whether this run is the post-merge verify's (SAMPO_SLOT_LOW=1): its classes yield to waiting runs."""
    return _env(LOW_ENV) == "1"


def _wait_enter(folder, small=False):
    """T-4570: a class of this process starts waiting for a slot: the process's one wait- marker is made for the first.
    True when counted (the caller then calls _wait_leave); the marker may be missing (the verify just doesn't yield).
    T-4789: a small run's marker says so (-s), so a long run does not count it as one of the runs sharing the slots."""
    with _WAIT_LOCK:
        _WAIT["n"] += 1
        if not _WAIT["mark"]:
            _WAIT["mark"] = _mark(folder, "wait-", "-s" if small else "")
    return True


def _wait_leave():
    """T-4570: a waiting class got its slot or gave up; the last one out removes the marker."""
    with _WAIT_LOCK:
        _WAIT["n"] -= 1
        if _WAIT["n"] <= 0 and _WAIT["mark"]:
            fd, path = _WAIT["mark"]
            _WAIT["mark"] = None
            with contextlib.suppress(OSError):
                os.unlink(path)
            os.close(fd)


def _builder_waiting(folder, ordinary=None, n=0, snap=None):
    """T-4570: whether a low class leaves a freed slot to a waiting ordinary run: one holds a wait- marker and this
    process's window (LOW_MAX from its first yield, one window for every class of the run) is still open.
    T-4789: only to a run that holds no slot yet (its first), and not while a run is queued behind this one's full suite
    on the suite lock: a run waiting with five slots of its own was a reason to yield, and the verify sat at zero jobs
    for 387 of 429 s beside a stream of short runs, free slots under it the whole time. `ordinary` are the pool's slots a
    holder is counted on (None: the old rule, any wait- marker)."""
    with _LOW_LOCK:
        if _LOW["until"] is not None and time.monotonic() >= _LOW["until"]:
            return False
    if ordinary is not None:
        if _gate_held(folder):
            return False
        # (this process's own marker counts: a run's classes are all low or none is, so it holds one only for a thread that
        # is not low, and that thread's first slot is as much a first as another run's. The invariant it relies on: a low
        # process never writes a wait- marker, cpu_slot's `elif not prio and not low and not marked` makes one only for a
        # class that is not low, so it can never yield to itself; letting a low class write one would recreate the self-yield)
        waiting = {p for p, kind in _waiters(folder, snap).items() if kind != "prio"}
        if not waiting:
            return False
        held = _holders(folder, n, snap)
        needy = waiting - {pid for slot, pid in held.items() if slot in ordinary}
        if not needy:
            return False  # every waiting run holds a slot already: nobody here waits for a first one
        if sum(1 for slot in ordinary if slot not in held) > len(needy):
            return False  # a free slot for each run waiting for its first, and one more: that one is mine
    elif not _prio_waiting(folder, "wait-"):
        return False
    with _LOW_LOCK:
        if _LOW["until"] is None:
            _LOW["until"] = time.monotonic() + LOW_MAX
    return True


def _prio_waiting(folder, prefix="prio-", suffix="", *, reserve=False):
    """T-3614: whether a priority run waits for a slot (holds a prio- marker); a dead waiter's marker is removed.
    T-4570: prefix wait- asks the same of ordinary waiting runs. T-5050: suffix GATE_SUFFIX asks it of a gate alone.
    On the small reserve only, ignore wide priority gates. Their ordinary slots and priority stay intact."""
    try:
        names = [x for x in os.listdir(folder) if x.startswith(prefix) and x.endswith(suffix)
                 and not (reserve and x.endswith(GATE_SUFFIX))]
    except OSError:
        return False
    for name in names:
        path = os.path.join(folder, name)
        try:
            fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        except OSError:
            continue
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except OSError:
            return True
        finally:
            os.close(fd)
        with contextlib.suppress(OSError):
            os.unlink(path)
    return False


def _queued_ahead(folder, prefix):
    """T-6737: the live markers of prefix (their waiters hold the marker's lock), for the suite wait's 'queued, N ahead'.
    A dead waiter's marker is not counted; _prio_waiting still removes it when it looks."""
    n = 0
    try:
        names = [x for x in os.listdir(folder) if x.startswith(prefix)]
    except OSError:
        return 0
    for name in names:
        try:
            fd = os.open(os.path.join(folder, name), os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        except OSError:
            continue
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except OSError:
            n += 1
        finally:
            os.close(fd)
    return n


def _land_enter(folder):
    """T-11013: a class of this land run starts waiting or running: the process's one land- marker is made for the first
    (locked for as long as the process holds it, so a dead land's file reads as dead). True: the caller _land_leave()s."""
    with _LAND_LOCK:
        _LAND["n"] += 1
        if not _LAND["mark"]:
            _LAND["mark"] = _mark(folder, "land-")
    return True


def _land_leave():
    """T-11013: a class of the land run got its slot and ended, or gave up: the last one out removes the marker."""
    with _LAND_LOCK:
        _LAND["n"] -= 1
        if _LAND["n"] <= 0 and _LAND["mark"]:
            fd, path = _LAND["mark"]
            _LAND["mark"] = None
            with contextlib.suppress(OSError):
                os.unlink(path)
            os.close(fd)


def _land_yield(folder):
    """T-11013: whether an ordinary run leaves its slots to a land: a live land- marker, while this process's window
    (LAND_MAX from its first yield) is open. A pass that sees no land ends the window, so the next land gets its own."""
    if not _prio_waiting(folder, "land-"):
        with _LAND_LOCK:
            _LAND_YIELD["first"] = None
        return False
    now = time.monotonic()
    with _LAND_LOCK:
        if _LAND_YIELD["first"] is None:
            _LAND_YIELD["first"] = now
        return now < _LAND_YIELD["first"] + LAND_MAX


def _land_reserve_due():
    """Charge a continuous land's grace once per process, including admission and successive classes."""
    with _LAND_LOCK:
        first = _LAND_YIELD["first"]
        return first is not None and time.monotonic() - first >= LAND_RESERVE_AFTER


def _pod_yields():
    """T-13148: whether an ordinary class leaves a kith pod to a land: the local rule of cpu_slot (the same land window,
    _land_yield, and the same priority and low checks), asked before each try at a pod (Pool.execute). A land never
    yields, and no slot folder (SAMPO_SLOTS off, no flock) means no land is seen here."""
    if not slot_count() or _env(SLOT_ENV) or not fcntl:
        return False
    folder = _slot_folder()
    return bool(folder) and not _class_priority(folder) and not is_low() and _land_yield(folder)


_USER_RUN_ROOT = "/run/user"


def slot_path():
    """Find the same pool for a login shell and a headless check. Never create a directory during inspection."""
    uid = getattr(os, "getuid", lambda: 0)()
    base = os.environ.get("XDG_RUNTIME_DIR")
    if not base and sys.platform.startswith("linux"):
        # task finish may lack XDG_RUNTIME_DIR even while the desktop is using this pool.
        # Respect explicit private runtimes, including fixtures, and never follow a user-dir symlink.
        candidate = os.path.join(_USER_RUN_ROOT, str(uid))
        try:
            st = os.lstat(candidate)
        except OSError:
            pass
        else:
            if stat.S_ISDIR(st.st_mode) and st.st_uid == uid and stat.S_IMODE(st.st_mode) == 0o700:
                base = candidate
    return os.path.join(base or tempfile.gettempdir(), f"sampo-slots-{uid}")


def _slot_folder():
    """Make the pool folder only for a runner. Refuse an unsafe or inaccessible folder."""
    uid = getattr(os, "getuid", lambda: 0)()
    folder = slot_path()
    try:
        os.makedirs(folder, mode=0o700, exist_ok=True)
        st = os.lstat(folder)
    except OSError:
        return None
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != uid or st.st_mode & 0o022:
        return None
    return folder


SUITE_ENV = "SAMPO_NO_SUITE_SLOT"  # T-3541: =1 runs a full suite without the machine-wide slot
_SUITE = {"held": False}  # T-4789: this process holds the machine's suite lock now (its full suite is running)


def _gate_held(folder):
    """T-4789: whether this run is a gate: it holds the machine's suite lock and another full suite is queued for it (a
    suite- marker, made while that run waits on the lock): the run everything behind it waits for, so it keeps its slots
    beyond a waiting run's first, as a priority run does."""
    return _SUITE["held"] and _prio_waiting(folder, "suite-")


END_ASK = "suite-end-"  # T-6032: the lock's folder's suite-end-<pid>: a waiting ship asks the low-priority holder of that pid to end
END_POLL_S = 0.5  # ... how often a low-priority holder looks for it
RANK_LOW, RANK_NORMAL, RANK_LAND, RANK_SHIP = "low", "normal", "land", "ship"
RANKS = (RANK_LOW, RANK_NORMAL, RANK_LAND, RANK_SHIP)  # T-10676: lowest first
LAND_SUFFIX = "-l"  # T-10676: a land suite waiting on the suite lock makes a suite- marker ending so (_gate_held counts it too)
SUITE_STANDOFF = 300.0  # T-10676: ordinary full-suite waiters stand off the lock for a waiting land suite this long at most


def suite_rank(origin):
    """T-6032: how much a full suite matters to whoever waits for it: the ship's own run (origin ship) first; the post-merge
    verify's (origin verify, or SAMPO_SLOT_LOW) last, which no one waits on; any other between. T-10676: origin land (the
    train's gate, the fast merge) between a builder's and the ship's: 100+ lanes wait on a land run, and a builder's full
    suite won the lock as often as it did. Only a ship waiting on a low holder asks it to end."""
    if origin == "ship":
        return RANK_SHIP
    if origin == "verify" or is_low():
        return RANK_LOW
    return RANK_LAND if origin == "land" else RANK_NORMAL


def _lock_holder(fd):
    """The lock file's JSON (what the holder wrote: pid, cwd, at, rank) as a dict; {} when not written yet or garbled."""
    try:
        h = json.loads(os.pread(fd, 4096, 0))
        return h if isinstance(h, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _pid_space():
    """Which set of process ids this process counts in ('' when it can't be told): a sandbox has its own, so its pid 2 and
    another sandbox's pid 2 are two processes."""
    try:
        return os.readlink("/proc/self/ns/pid")
    except OSError:
        return ""


def _holder(fd):
    """Who holds the suite slot, from what it wrote into the lock file."""
    h = _lock_holder(fd)
    try:
        return f"the full suite running in {h['cwd']} (pid {int(h['pid'])}, {(time.time() - float(h['at'])) // 60:.0f} min)"
    except (TypeError, ValueError, KeyError):
        return "another full suite"


def _ask_to_end(folder, fd, asked):
    """T-6032: when the slot's holder (per the lock file) is a low-priority run and not already asked: make its
    suite-end-<pid> marker in `folder` (the lock file's own: the one place the holder and every waiter agree on, whatever
    their runtime dirs) and say so. The holder ends itself (_watch_end); no signal goes to a pid read from a file.
    Returns the pid asked (or `asked` unchanged): a new holder is asked again."""
    h = _lock_holder(fd)
    try:
        pid = int(h["pid"])
    except (TypeError, ValueError, KeyError):
        return asked
    if h.get("rank") != RANK_LOW or pid <= 0 or pid == asked:  # an older run.py's lock has no rank: never asked
        return asked
    try:
        os.close(os.open(os.path.join(folder, f"{END_ASK}{pid}"), os.O_WRONLY | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600))
    except OSError:
        return asked
    sys.stderr.write(f"run.py: asking {_holder(fd)} (a low-priority run) to end for this one\n")
    sys.stderr.flush()
    return pid


def _watch_end(folder, stop):
    """T-6032: a low-priority holder's thread: when a waiting ship made end-<my pid>, this run ends the way an outside
    kill ends it (ENDED: the classes still running are killed, the ones not started are not run, none is red) and its
    slot frees. The marker goes at once, so a later run with this pid is not ended by it."""
    path = os.path.join(folder, f"{END_ASK}{os.getpid()}")
    while not stop.wait(END_POLL_S):
        if os.path.lexists(path):
            with contextlib.suppress(OSError):
                os.unlink(path)
            if not ENDED:
                ENDED.append(signal.SIGTERM)
                sys.stderr.write("run.py: a ship's full suite waits for this low-priority run: ending it, "
                                 "it runs again after the ship\n")
                sys.stderr.flush()
            return


class RecursiveSuite(Exception):
    """A full suite cannot wait on the process that is waiting for this run."""


@contextlib.contextmanager
def suite_slot(until, rank=RANK_NORMAL):
    """T-3541: the machine's one full-suite slot, held while the block runs: three full suites at once (two builders'
    and the ship's) each took 3x as long and slowed everything else. A second full run waits, saying for whom every
    minute, and goes ahead beside the holder once until (an epoch) passes. None when nested in a class (SAMPO_SLOT),
    SAMPO_NO_SUITE_SLOT=1 or no flock. The holder's pid, cwd, start and rank are in the lock file; the kernel frees the
    lock when the holder dies. T-6032: a ship-rank waiter asks a low-rank holder to end (_ask_to_end); a low-rank holder
    ends itself when asked (_watch_end), so a verify suite never holds the ship behind it for hours."""
    outer_held, family = _SUITE["held"], None
    fd, ask_dir = None, None
    if not (_env(SLOT_ENV) or _env(SUITE_ENV) or not fcntl):
        # Full runs in separate cache homes still compete for the same CPU slots.
        # Keep suite-end-* requests out of the pool's suite-* waiter scan.
        pool = _slot_folder() if slot_count() else None
        root = pool or os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
        path = os.path.join(root, "suite" if pool else "sampo", "suite.lock")
        ask_dir = os.path.dirname(path)  # T-6032: end requests live beside the lock: the holder and a waiter share it
        with contextlib.suppress(OSError):
            os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
            fd = os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    said, mark, asked, looked, queued = 0.0, None, 0, 0.0, False
    stop, watcher = threading.Event(), None
    off_end = None  # T-10676: when this waiter's stand-off for a waiting land suite ends (once per wait, from the first sight)
    try:
        while fd is not None:
            # T-10676: an ordinary or low waiter leaves a free lock to a land suite that waits for it (a suite- marker ending
            # LAND_SUFFIX), for SUITE_STANDOFF at most from the first sight; ranks land and ship never stand off
            off = False
            if rank in (RANK_NORMAL, RANK_LOW) and (off_end is None or time.monotonic() < off_end):
                folder = _slot_folder() if fcntl else None
                if folder and _prio_waiting(folder, "suite-", LAND_SUFFIX):
                    if off_end is None:
                        off_end = time.monotonic() + SUITE_STANDOFF
                    off = True
            try:
                if off:
                    raise BlockingIOError  # not tried: the lock is left as if held
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                if not off:  # a real contention, not a courtesy wait for a higher priority run
                    if family is None:
                        family = _family()
                        if family is None:
                            raise RecursiveSuite("run.py: process ancestry is unavailable while another full suite "
                                                 "holds the lock. Retry after that suite exits.")
                    held_by = _lock_holder(fd)
                    pid, space = held_by.get("pid"), held_by.get("space")
                    elsewhere = bool(space) and space != (_pid_space() or space)  # a number from another set names no ancestor
                    if type(pid) is int and pid > 0 and pid in family and not elsewhere:
                        raise RecursiveSuite(f"run.py: full suite blocked by its own ancestor or process (pid {pid}). "
                                             "Run a named test or use a separate runtime for a test fixture.")
            except OSError:
                pass
            else:
                if rank == RANK_LOW:  # T-6032: only a low run can be asked to end
                    with contextlib.suppress(OSError):  # an old request is not this run's: gone BEFORE the lock names this pid
                        os.unlink(os.path.join(ask_dir, f"{END_ASK}{os.getpid()}"))  # (a waiter reads the pid from the lock)
                with contextlib.suppress(OSError):
                    os.ftruncate(fd, 0)
                    os.pwrite(fd, json.dumps({"pid": os.getpid(), "cwd": os.getcwd(), "at": time.time(),
                                              "rank": rank, "space": _pid_space()}).encode(), 0)
                _SUITE["held"] = True
                if rank == RANK_LOW:
                    watcher = threading.Thread(target=_watch_end, args=(ask_dir, stop), daemon=True)
                    watcher.start()
                break
            now = time.time()
            if rank == RANK_SHIP and now - looked >= 1.0:  # T-6032: a low holder is asked to end for this run
                looked = now
                asked = _ask_to_end(ask_dir, fd, asked)
            if ENDED:  # T-4399: ended from outside: no suite starts, the wait ends now
                break
            if now >= until:
                sys.stderr.write(f"run.py: {_holder(fd)} still holds the slot; going ahead beside it\n")
                break
            if now - said >= 60:
                sys.stderr.write(f"run.py: waiting for {_holder(fd)}\n")
                sys.stderr.flush()
                said = now
            if not mark:  # T-4789: the holder sees a full suite is queued behind it (it keeps its slots: _gate_held)
                folder = _slot_folder() if fcntl else None
                if folder and not queued:  # T-6737: the wait says once how many suites are queued ahead of it
                    queued = True
                    sys.stderr.write(f"run.py: queued, {_queued_ahead(folder, 'suite-')} ahead\n")
                mark = _mark(folder, "suite-", LAND_SUFFIX if rank == RANK_LAND else "") if folder else None
            time.sleep(0.2)  # the next suite starts within 0.2 s of the slot freeing
        if mark:
            _unmark(mark)
            mark = None
        yield
    finally:
        _SUITE["held"] = outer_held
        stop.set()
        if watcher:
            watcher.join(2)
            with contextlib.suppress(OSError):
                os.unlink(os.path.join(ask_dir, f"{END_ASK}{os.getpid()}"))  # the end request of a run that is done
        if mark:
            _unmark(mark)
        if fd is not None:
            os.close(fd)  # closing it frees the slot


def skipped():
    """T-1101: the modules FOREMAN_SKIP_TESTS names (fm check: another open task's red-first test files)."""
    return {x.strip() for x in os.environ.get("FOREMAN_SKIP_TESTS", "").split(",") if x.strip()}


SPLIT_S = 5.0  # T-3166: minimum work to split a class into one job per test
BUSY_SPLIT_S = 60.0  # even with a full queue, split classes this long or previously killed at their cap
START_S = 0.3  # ... what each job's interpreter start-up costs, left out of a split class's work time
# Classes seen slow (tonight's measurements): split with no times yet (a first run, a --shard), where every other class
# stays one job (an interpreter per test of 1400 classes would swamp a 2-core runner).
SEEDED = {"LeanKind", "Stop", "ExamAuthors", "ExamGen", "Page", "ClockWindows", "PreToolUse", "SessionStart",
          "Worker", "GenesisRead"}


def keeps_whole(t):
    """T-3166: a class with setUpClass/tearDownClass, a module with setUpModule/tearDownModule, a module that won't
    import, or a class marked `run_whole = True` shares state between its tests: one job."""
    c, tc = type(t), unittest.TestCase
    m = sys.modules.get(c.__module__)
    own = lambda n: getattr(getattr(c, n, None), "__func__", None) is not getattr(tc, n).__func__  # noqa: E731  (None: whole)
    return (isinstance(t, unittest.loader._FailedTest) or getattr(c, "run_whole", False)
            or own("setUpClass") or own("tearDownClass")
            or any(hasattr(m, n) for n in ("setUpModule", "tearDownModule")))


def legacy_times_path():
    """T-3166's file: one per tree in the temp folder, lost on a reboot. T-4268: only read, never written."""
    return os.path.join(
        tempfile.gettempdir(), f"fmtest-times-{getattr(os, 'getuid', lambda: 0)()}-{hashlib.sha1(os.fsencode(HERE)).hexdigest()[:10]}.json")


def times_path():
    """T-4268: the repo's own file in the shared run-cache folder, so a worktree made today schedules by the repo's
    history; the legacy temp file outside git."""
    if env := os.environ.get("FM_TEST_TIMES"):
        return env
    common = _common()
    return os.path.join(_cache_dir(), repo_id(common) + ".times.json") if common else legacy_times_path()


def _read_times(path):
    try:
        with open(path) as f:
            if os.fstat(f.fileno()).st_uid != getattr(os, "getuid", lambda: 0)():  # someone else's file in a shared /tmp
                return {}
            d = json.load(f)
        return {k: float(v) for k, v in d.items()}
    except FileNotFoundError:
        return None
    except Exception:  # OverflowError, RecursionError ...: times only order the jobs
        return {}


def load_times():
    """T-3166: seconds each job took the last time it ran ({job id: s}); {} when there is none yet. T-4268: while the
    shared file is missing, the legacy temp file's."""
    got = _read_times(times_path())
    if got is None and not os.environ.get("FM_TEST_TIMES"):
        got = _read_times(legacy_times_path())
    return got or {}


def _retired_timings(text, jobs):
    """The cold full estimate cannot import the suite. Only discount names absent from the
    entire module, and methods of ordinary test classes with no inherited tests. Keep history
    when the module generates tests or when a custom base might supply the method."""
    # Decorators, dynamic imports and namespace updates can install cases without literal names.
    dynamic = (r"(?m)^[ \t]*@|\b(?:load_tests|(?:__dict__|importlib|__import__)\b|"
               r"import(?:\s|\\\n)*\*|(?:setattr|globals|locals|vars|exec|eval|type)\s*\()")
    if not jobs or re.search(dynamic, text):
        return set()
    ordinary = set(re.findall(r"(?m)^class (\w+)\((?:unittest\.TestCase|ForemanTestCase|SampoTestCase)\):", text))
    # Index identifiers once per timed module, never search its whole text per recorded test.
    words = set(re.findall(r"\w+", text))
    retired = set()
    for job in jobs:
        parts = job.split(".")
        if len(parts) == 2 and parts[1] not in words:
            retired.add(job)
        elif len(parts) == 3 and (parts[1] not in words or (parts[1] in ordinary and parts[2] not in words)):
            retired.add(job)
    return retired


def estimate(names, times, slots, tests_dir=None, *, cold_seconds=0, current=False):
    """T-4892: {seconds, known, slots, unknown}: what the selection `names` (modules, or Module.Class) is known to cost
    from `times` (load_times: job id -> seconds), over `slots` CPU slots. A class run whole and, another time, split into
    its tests has both kinds of key: it counts as the larger of the two. T-4879: a class of a named module with no record
    counts at the median recorded class's seconds (`unknown` says how many), so a hub selection of mostly unrecorded
    classes is not sized from its few known ones (80 of 1,017 ran in the deadline, T-4921). `tests_dir`: where the
    modules' files are (default: this file's folder). Only a full current checkout estimate can
    discard retired names. Raw and named estimates keep the recorded history."""
    names = [n.replace("::", ".").rstrip(".") for n in names]  # T-5588: parse's "mod.Class." and `mod::Class` are Module.Class
    mods = {n for n in names if "." not in n}
    named = {n for n in names if "." in n}
    declarations, recorded, retired = {}, {}, set()
    if current:
        for job in times:
            recorded.setdefault(job.partition(".")[0], []).append(job)
    if mods and (cold_seconds or any(job.partition(".")[0] in mods for job in times)):
        base = tests_dir or os.path.dirname(os.path.abspath(__file__))
        for m in sorted(mods):
            try:
                with open(os.path.join(base, m + ".py"), encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except OSError:
                continue  # a module with no file here: nothing to count
            declarations[m] = re.findall(r"(?m)^class (\w+)\(", text)
            if m in recorded:
                # Whole-class timings usually match the declarations we already read for cold costs.
                # Only a missing class or a split method needs the conservative module scan.
                known = set(declarations[m])
                pending = [job for job in recorded[m] if job.partition(".")[2] not in known]
                if pending:
                    retired.update(_retired_timings(text, pending))
    per = {}
    for k, v in times.items():
        parts = k.split(".")
        cls = ".".join(parts[:2])
        if k in retired or (parts[0] not in mods and cls not in named and k not in named):
            continue
        w = per.setdefault(cls, [0.0, 0.0])
        if len(parts) <= 2:
            w[0] = max(w[0], float(v))
        else:
            w[1] += float(v)
    values = [max(a, b) for a, b in per.values()]
    total, unknown = sum(values), 0
    if declarations and (values or cold_seconds):
        unknown = sum(f"{m}.{cls}" not in per for m, classes in declarations.items() for cls in classes)
        total += unknown * (cold_seconds or sorted(values)[len(values) // 2])
    return {"seconds": round(total, 1), "known": len(per), "slots": slots, "unknown": unknown}


def _wide_slots(workers):
    """A wide local run can start only ordinary jobs. A waiting job can otherwise
    lose its slot to this run's next job for minutes, reordering even proof hints."""
    n = slot_count() if fcntl and not _env(SLOT_ENV) else 0
    return max(1, min(workers, n - reserved(n)) if n else workers)


def _whole_cost(names, times, workers, *, discovered=False):
    # A cold two-worker run took 9,604 s for 4,807 classes. Use that measured
    # worker time only for classes with no recorded duration.
    cold_seconds = 4
    usable = {k: v for k, v in times.items() if math.isfinite(v) and v >= 0}
    slots = _wide_slots(workers)
    if not discovered:  # --estimate can count declarations without importing any test
        return estimate(names, usable, slots, tests_dir=HERE, cold_seconds=cold_seconds, current=True)
    if isinstance(names, dict):
        # Keep discovery's exact membership. Splitting a nested test ID on dots would
        # charge its enclosing class instead, or miss the method entirely.
        costs = []
        for cid, methods in names.items():
            if any(j in usable for j in methods):
                # A partial split still has to run the untimed methods. Use the scheduler's guesses.
                split = sum(job_seconds(j, usable, names) for j in methods)
                costs.append(max(usable.get(cid, 0), split))
            elif cid in usable:
                costs.append(usable[cid])
        need = {"seconds": round(sum(costs), 1), "known": len(costs), "slots": slots}
    else:
        need = estimate(names, usable, slots)
    need["unknown"] = max(0, len(names) - need["known"])
    need["seconds"] += need["unknown"] * cold_seconds
    return need


def estimate_suite(times, workers):
    """The whole run on this checkout, at the tighter of the requested width and shared CPU slots.
    Reading filenames avoids importing or executing a test to plan its own deadline."""
    names = [name[:-3] for name in os.listdir(HERE) if name.startswith("test") and name.endswith(".py")]
    return _whole_cost(names, times, workers)


def save_times(new, completed=()):
    """Merged into the file's, so a run of a few modules keeps the rest's; capped, newest kept."""
    path = times_path()
    with _cache_lock(path):  # T-4268: every worktree of the repo writes this file: the read-merge-write is one step
        d = load_times()
        if completed:
            # T-14276: a new whole-class observation supersedes its old split times.
            # Otherwise estimate() can keep the sum of those times indefinitely.
            d = {k: v for k, v in d.items() if k.rpartition(".")[0] not in completed}
        for k, v in new.items():
            d.pop(k, None)
            d[k] = round(v, 2)
        with contextlib.suppress(OSError):
            os.makedirs(os.path.dirname(path), exist_ok=True)  # the shared folder may not exist yet
        _write_json(path, dict(list(d.items())[-20000:]))


def _write_file(path, data):
    _write_chunks(path, (data,))


def _write_chunks(path, chunks, must=False):
    """must (T-16033): the caller needs it on disk: synced before the rename, and a failure raises."""
    p = f"{path}.{os.getpid()}"
    try:
        with contextlib.suppress(OSError):
            os.unlink(p)  # a stale or planted one: O_EXCL below then never follows a symlink
        with os.fdopen(os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600), "wb") as f:
            f.writelines(chunks)
            if must:
                f.flush()
                os.fsync(f.fileno())
        os.replace(p, path)  # atomic: a run beside this one reads the old file or the new, never half
    except OSError:
        if must:
            with contextlib.suppress(OSError):
                os.unlink(p)
            raise
        # else: times only order the jobs, and the cache only saves reruns


def _write_json(path, d):
    _write_file(path, json.dumps(d).encode())


NO_CACHE = "SAMPO_NO_TEST_CACHE"  # T-3502: =1 (or FOREMAN_NO_TEST_CACHE) runs every class, cached or not
CACHE_FULL = "SAMPO_CACHE_FULL"  # T-3638: =1 lets a full run (no names) skip cached classes; only the post-merge verify sets it
CLASS_IDS = True  # T-5588: names may be `module::Class` (parse): sampo check --affected reads this word to name classes
SAMPLE = 0.1 # the share of cached classes rerun anyway: a file the coverage missed shows, and the cache is dropped
# Sampo's synced task state is ".sampo/", spelt out at each use (guard review 6: a name bound to a state literal is judged
# by the write rule's name exemption, which reflection may defeat; a literal in a predicate is no write). No test reads it.
PRUNE_S = 14 * 86400  # a repo's cache unused this long (a removed lane's) is deleted
KEEP = 3  # T-3593: records kept per class, newest first: main's code beside the lanes' that changed what it reads
COVERED = {}  # T-3593: job id -> what its processes recorded (runcover.py's lines), filled by _run_one
SPAWNS = {}  # T-5107: class job -> executable counts (including its forkcli calls)
ATTEMPTS = []  # paid CPU and process starts include retries even if the lower count wins the gate
TIMED_OUT = []  # T-14985: (job, seconds) of each job killed at its own time limit, a retry's kill included


def timed_out():
    """T-14985: what a run's record keeps of TIMED_OUT: the count and the seconds are whole, the list is capped."""
    return {"n": len(TIMED_OUT), "s": round(sum(s for _, s in TIMED_OUT), 1), "jobs": [j for j, _ in TIMED_OUT[:20]]}


def timeout_note(got):
    """T-14985: the line that counts the jobs killed at their own time limit and the slot time they burned; "" with none."""
    if not (isinstance(got, dict) and got.get("n")):
        return ""
    jobs = list(dict.fromkeys(got.get("jobs") or []))
    return (f"{got['n']} killed at their own time limit after {got.get('s', 0) / 60:.1f} min of test slots: "
            + ", ".join(jobs[:5]) + (", ..." if len(jobs) > 5 or got["n"] > len(got.get("jobs") or []) else ""))
SPAWN_KINDS = ("git", "python", "fm", "hook", "bwrap", "other")
CPU = {}  # T-3757: job id -> the CPU s its processes took (BOOT's file), filled by _run_one
WAITED = {}  # T-4247: job id -> the s its class waited for a slot (run_one), not its run time: nothing else keeps it


WAIT_SPANS = []  # T-4582: (start, end) in time.monotonic() of each class's wait for a slot: wall_wait() takes their union


HELD = {}  # T-4570: job id -> the s its class held a slot (run_one): the machine's slot-seconds this run took


def slot_kind():
    """T-4570: the kind of holder this run is, as its record says: a gate (SAMPO_SLOT_PRIORITY=1), the post-merge verify
    (SAMPO_SLOT_LOW=1) or any other run (a builder's, the main thread's)."""
    return "priority" if wants_priority() else "low" if is_low() else "normal"


def slot_fields(started, ended):
    """T-4570: what a run's record says about the slots: when it started and how long it took (wall), the s its classes
    waited for a slot and held one (sums over its worker threads: with -j N they add up to about N times the wall),
    and its kind. Waiting was counted in the summary line only, and the holder nowhere: 2026-11-13's 'who held the
    slots' could not be read back from disk."""
    return {"started": round(started, 3), "seconds": round(ended - started, 1), "waited_s": round(sum(WAITED.values()), 1),
            "waited_wall_s": round(wall_wait(WAIT_SPANS), 1),  # T-4582: the wall-clock wait, not summed over threads
            "held_s": round(sum(HELD.values()), 1), "kind": slot_kind()}


def held_by_kind(recs, day):
    """T-4570: ({kind: {runs, held_s, waited_s, seconds}}, n records of that UTC day without slot fields) over run
    records: the slot-seconds each kind of holder took on `day` (YYYY-MM-DD)."""
    out, unrecorded = {}, 0
    for r in recs:
        if not isinstance(r, dict) or time.strftime("%Y-%m-%d", time.gmtime(r.get("t") or 0)) != day:
            continue
        if "held_s" not in r:
            unrecorded += 1
            continue
        k = out.setdefault(str(r.get("kind") or "normal"), {"runs": 0, "held_s": 0.0, "waited_s": 0.0, "seconds": 0.0})
        k["runs"] += 1
        for f in ("held_s", "waited_s", "seconds"):
            k[f] = round(k[f] + float(r.get(f) or 0), 1)
    return out, unrecorded


def show_known_red(a):
    """--known-red CLASS...: {class: age in s} as JSON of the named classes whose newest run record, inside the window, is
    red on the inputs this tree gives (known_red's own rule). Runs nothing, takes no slot; `{}` and exit 3 outside git.
    With --known-red-tests: {class: [its failing tests]} instead, a class whose record can't list them all left out.
    --known-red-identities includes normalized assertion digests and marks incomplete evidence for the train."""
    got = tree()
    if not got:
        print("{}")
        sys.stderr.write(f"run.py: {TREE_WHY.get('v') or 'not in a git repository'}: no run records\n")
        return 3
    try:
        tests = {}
        identify = sampo_helper().failure_ids if a.known_red_identities else None
        red = known_red(got[2], set(a.known_red), values(*got[:2]), known_red_window(), tests=tests, identify=identify)
        print(json.dumps(tests if a.known_red_tests or identify else red, sort_keys=True))
    except Exception as e:  # a record that can't be read is no word on the class
        print("{}")
        sys.stderr.write(f"run.py: the run records were not read: {repr(e)[:200]}\n")
        return 1
    return 0


def show_held(a):
    """--held [--day YYYY-MM-DD]: the slot-seconds each kind of run took that UTC day (default today), from this repo's
    run records (the newest KEEP_RUNS are kept, so an older day may be partly gone). Runs nothing, takes no slot."""
    where = _where()
    if not where:
        sys.stderr.write("run.py: not in a git repository: no run records\n")
        return 3
    day = a.day or time.strftime("%Y-%m-%d", time.gmtime())
    folder, recs = runs_dir(where[1]), []
    try:
        names = sorted(n for n in os.listdir(folder) if RUN_NAME.fullmatch(n))
    except OSError:
        names = []
    for n in names:
        try:
            with open(os.path.join(folder, n)) as f:
                recs.append(json.load(f))
        except (OSError, ValueError):
            continue
    got, unrecorded = held_by_kind(recs, day)
    for kind, v in sorted(got.items(), key=lambda kv: -kv[1]["held_s"]):
        print(f"{kind}: held {v['held_s']:.0f} slot-s, waited {v['waited_s']:.0f} s, {v['runs']} runs, "
              f"{v['seconds']:.0f} s wall (waited and held add up over each run's worker threads)")
    if not got:
        print(f"no run record of {day} has slot fields (runs before T-4570 did not write them)")
    if unrecorded:
        print(f"{unrecorded} runs of {day} wrote no slot fields")
    return 0


RERUN_CAUSES = ("function", "module", "file", "folder", "probe", "tree")  # T-10675: what a recorded key is, finest first
RERUN_SHOWN = 40  # the stale classes the text report lists (the JSON has them all)


def rerun_cause(p, blobs):
    """T-10675: what a recorded key is, as values() reads it: 'x.py::QUALNAME' a function, 'x.py::' a module's rest,
    a file (or a name no def has) whole, 'x/' a folder's listing, '?x' whether x exists, '*' the whole tree. None for
    git's own state ('\\0...'), which a diff of files never moves."""
    if p[:1] == "\0":
        return None
    if p == "*":
        return "tree"
    if p.endswith("/"):
        return "folder"
    if p.startswith("?"):
        return "probe"
    if p in blobs or "::" not in p:
        return "file"
    return "module" if not p.rpartition("::")[2] else "function"


def class_seconds(cids, times, cpu):
    """T-10675: {class: seconds}: the times file's (a class's own, else its split jobs' summed), else the record's CPU
    field (its first number), else 0."""
    out, jobs = {}, {}
    for j, s in times.items():
        if j in cids:
            out[j] = s
        elif j.rsplit(".", 1)[0] in cids:
            jobs[j.rsplit(".", 1)[0]] = jobs.get(j.rsplit(".", 1)[0], 0.0) + s
    for c in cids:
        out.setdefault(c, jobs.get(c, cpu.get(c, 0.0)))
    return out


def reruns(repo, old_blobs, blobs, recs, times, why=None):
    """T-10675: why each cached class (its newest record) would rerun on `blobs` that its record was made at `old_blobs`:
    {"cached", "stale": {classes, seconds}, "causes": {cause: {classes, seconds}} (a class counts under each cause it
    holds a changed key of), "classes": {class: {causes, seconds, keys}}, "hot": the changed keys most classes hold,
    "star": {classes, share, why: {the first word of its kept reason: classes}}}. A key's value is compared as
    values() reads it, on each tree; git's own state is taken as unmoved. Reads only."""
    old_v, new_v = values(repo, old_blobs), values(repo, blobs)
    cpu = {c: float(rs[0][3][0]) for c, rs in recs.items() if len(rs[0]) > 3 and rs[0][3]}
    secs = class_seconds(set(recs), times, cpu)
    classes, per, hot, star = {}, {c: [0, 0.0] for c in RERUN_CAUSES}, {}, {}
    for cid, rs in recs.items():
        paths = rs[0][2]
        if "*" in paths:
            word = ((why or {}).get(cid) or "unknown").split(" ", 1)[0]
            star[word] = star.get(word, 0) + 1
        changed = [p for p in paths if rerun_cause(p, blobs) and old_v(p) != new_v(p)]
        if not changed:
            continue
        found = sorted({rerun_cause(p, blobs) for p in changed}, key=RERUN_CAUSES.index)
        classes[cid] = {"causes": found, "seconds": round(secs[cid], 2), "keys": sorted(changed)[:5]}
        for c in found:
            per[c][0] += 1
            per[c][1] += secs[cid]
        for p in changed:
            hot[p] = hot.get(p, 0) + 1
    n_star = sum(star.values())
    return {"cached": len(recs),
            "stale": {"classes": len(classes), "seconds": round(sum(secs[c] for c in classes), 2)},
            "causes": {c: {"classes": n, "seconds": round(s, 2)} for c, (n, s) in per.items() if n},
            "classes": classes,
            "hot": [{"key": p, "classes": n} for p, n in sorted(hot.items(), key=lambda kv: (-kv[1], kv[0]))[:10]],
            "star": {"classes": n_star, "share": round(n_star / len(recs), 4) if recs else 0.0,
                     "why": dict(sorted(star.items(), key=lambda kv: (-kv[1], kv[0])))}}


def show_reruns(a):
    """--reruns [BASE]: which cached classes the edit BASE..this worktree makes stale, and why (reruns()): per cause the
    classes and their last seconds, biggest first. Runs nothing, takes no slot, writes no cache; exit 2 for a BASE that
    names no commit, 3 outside git."""
    got = tree()
    if not got:
        sys.stderr.write(f"run.py: --reruns: {TREE_WHY.get('v') or 'not in a git repository'}: no run cache\n")
        return 3
    repo, blobs, common = got
    base = a.reruns
    try:
        if base.startswith("-"):
            raise ValueError(base)
        commit = _git(repo, "rev-parse", "--verify", "--quiet", base + "^{commit}").strip()
        rows = _git(repo, "ls-tree", "-r", "-z", "--full-tree", commit).split("\0")
    except (ValueError, OSError, subprocess.SubprocessError):
        sys.stderr.write(f"run.py: --reruns: {base[:80]!r} names no commit of this repository\n")
        return 2
    old = {path: " ".join(meta.split()[:1] + meta.split()[2:3]) for meta, _, path in (ln.partition("\t") for ln in rows if ln)}
    cache = cache_path(common)
    try:
        recs = _counted(_read_cache(cache, None)[1])
    except Exception:  # missing or corrupt: the run reruns every class too, so say so rather than report none
        sys.stderr.write("run.py: --reruns: no usable run cache: every class reruns\n")
        recs = {}
    out = reruns(repo, old, blobs, recs, load_times(), load_why(cache))
    out["base"] = commit
    if a.json:
        print(json.dumps(out, indent=1, sort_keys=True))
        return 0
    s, st = out["stale"], out["star"]
    print(f"{s['classes']} of {out['cached']} cached classes rerun on {commit[:12]}..worktree ({s['seconds']:.0f} s last run); "
          f"{st['classes']} hold the whole tree ({st['share']:.0%})")
    for c, v in sorted(out["causes"].items(), key=lambda kv: -kv[1]["seconds"]):
        print(f"{c:<9} {v['classes']:>5} classes {v['seconds']:>8.1f} s")
    if st["why"]:
        print("whole tree, by kept reason: " + ", ".join(f"{w} {n}" for w, n in list(st["why"].items())[:8]))
    if out["hot"]:
        print("most held changed keys: " + ", ".join(f"{h['key']} ({h['classes']})" for h in out["hot"][:5]))
    for cid, v in sorted(out["classes"].items(), key=lambda kv: -kv[1]["seconds"])[:RERUN_SHOWN]:
        print(f"  {cid}  {v['seconds']:.1f} s  {','.join(v['causes'])}")
    return 0


def wall_wait(spans):
    """T-4582: the seconds of wall clock at least one job spent waiting for a slot: the length of the union of the
    (start, end) spans, so two jobs waiting at once count once. An empty or backwards span counts nothing."""
    total, end = 0.0, None
    for a, b in sorted(s for s in spans if s[1] > s[0]):
        if end is None or a > end:
            total, end = total + (b - a), b
        elif b > end:
            total, end = total + (b - end), b
    return total


def waited_note(waits, spans=(), run_s=0.0):
    """T-4247, T-4582: the summary's '; waited W s of R s wall for a slot (P%), S s summed over jobs' when some job was
    waiting for a slot over 5 s of the run's wall clock, else ''. W is the union of the wait spans, R the run's wall;
    S adds each worker thread's wait (with -j N about N times W) and is said last, as the sum it is: it read as hours."""
    wall = wall_wait(spans)
    if wall <= 5:
        return ""
    run_s = max(run_s, wall)  # a clock skew between the run's start and the spans must not read over 100%
    return (f"; waited {wall:.0f} s of {run_s:.0f} s wall for a slot ({100 * wall / run_s:.0f}%), "
            f"{sum(waits.values()):.0f} s summed over jobs")
BUDGETS = {}  # T-3757: class id -> its CPU_BUDGET_S, a costly new class's declared cost
READS = {}  # T-5484: class id -> its module's RUN_READS, the files its run reads when only a named browser's '*' is left
CPU_BASE, CPU_GATE = "SAMPO_CPU_BASE", "SAMPO_CPU_GATE"  # T-3757: the train's baseline file; =1 fails a rise
CPU_FLOOR = "SAMPO_CPU_FLOOR_S"  # T-3757: the absolute margin, 20 CPU s; a new class may take 4.5x it, a run 6x
CPU_RATIO, CPU_SUM_RATIO, CPU_KEEP, CPU_UNSEEN_DAYS = 2.0, 1.5, 9, 14
GIT_STATE = "\0git"  # tree()'s key for HEAD and the tags (a recorded "g": git run on the repo); no path is named so,
# nor any of its other "\0" keys (T-3691)


def _cache_base():
    return os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")


def _runner_cache_base():
    """Both the records and the coverage interpreter write and prune under this root."""
    base = _cache_base()
    parents = (os.environ.get("RUNPY_PARENT_CACHE"), os.environ.get("RUNPY_PARENT_DEFAULT_CACHE"))
    # A fixture can normalize the inherited XDG root or unset it and fall back to
    # the same user's home. Keep both roots read-only while respecting fixture homes.
    if base in parents or any(p and os.path.realpath(p) == os.path.realpath(base) for p in parents):
        base = os.environ.get("TMPDIR") or tempfile.gettempdir()
    return base


def _cache_dir():
    return os.path.join(_runner_cache_base(), "sampo", "run-cache")


def _keep_remote_red(cid, worker, text):
    """A class red on a worker keeps its full output in the run cache's remote-red folder (one file per class and worker,
    the last red wins), so the worker's failure can be read beside the same class's run here. Never raises. GR-1: masked as
    a worker's words in a printed line are (workers.masked: secrets, addresses, token-shaped runs), and only the user reads
    it; text that can't be masked is not written."""
    try:
        clean = sampo_helper().workers().masked(text)
        folder = os.path.join(_cache_dir(), "remote-red")
        os.makedirs(folder, mode=0o700, exist_ok=True)
        os.chmod(folder, 0o700)  # one an earlier run made wider
        fd = os.open(os.path.join(folder, f"{cid}.{worker}.err"), os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
        with open(fd, "w", encoding="utf-8", errors="replace") as fh:
            os.fchmod(fd, 0o600)
            fh.write(clean)
    except Exception:  # noqa: BLE001 - a copy for reading never fails the run
        pass


def repo_id(common):
    return hashlib.sha1(os.fsencode(common)).hexdigest()[:16]


def cache_path(repo):
    return os.path.join(_cache_dir(), repo_id(repo) + ".json")


_COMMON = {}


def _where():
    """(this worktree's root, the repo's shared git folder as tree() names it: the same for every worktree), read
    without hashing the tree; None outside git."""
    if HERE not in _COMMON:
        try:
            repo = _git(HERE, "rev-parse", "--show-toplevel").strip()
            _COMMON[HERE] = (os.path.realpath(repo),
                             os.path.realpath(os.path.join(repo, _git(repo, "rev-parse", "--git-common-dir").strip())))
        except (OSError, subprocess.SubprocessError):
            _COMMON[HERE] = None
    return _COMMON[HERE]


def _common():
    """The repo's shared git folder; None outside git."""
    return (_where() or (None, None))[1]


def in_lane(here=None):
    """T-5588: True in a linked worktree (a lane): its own git dir (`rev-parse --git-dir`) is a sub-folder of the shared
    one (`--git-common-dir`), not the shared one itself. False in the main checkout, a submodule or a checkout whose
    git dir lives elsewhere (both have the two equal: not `.git` being a file) and outside git."""
    here = here or HERE
    try:
        own, shared = (os.path.realpath(os.path.join(here, _git(here, "rev-parse", flag).strip()))
                       for flag in ("--git-dir", "--git-common-dir"))
    except (OSError, subprocess.SubprocessError):
        return False
    return own != shared


def _builder_selection(a, origin):
    """T-11617. Only direct, unqualified builder runs may become named runs."""
    if a.names or a.k or a.p or a.shard or a.whole or origin != "builder":
        return
    # A gate or evidence run can have the default CPU label "builder". Even
    # without a timeout core.run_command supplies PYTHONDONTWRITEBYTECODE.
    if (any(k in os.environ for k in ("CI", "FM_RUN_DEADLINE", "PYTHONDONTWRITEBYTECODE"))
            or any(_env(k) for k in (RUN_ID_ENV, SLOT_ENV, CACHE_FULL, PRIO_ENV, "SAMPO_GATE_HELD",
                                     "SAMPO_EVIDENCE_TREE", "SAMPO_FULL_GATE")) or not in_lane()):
        return
    branch = _git(HERE, "rev-parse", "--abbrev-ref", "HEAD").strip()
    if not re.fullmatch(r"foreman/T-[0-9]+", branch):
        return
    helper = sampo_helper()
    names = helper.builder_affected(HERE, branch.split("/")[1]) if helper else None
    if names is None:
        return
    if not names:
        raise ValueError("empty selection")
    # Reuse the parser's exact module::Class handling. The named path takes
    # normal CPU slots and writes a selected run, never a whole-suite receipt.
    a.names = parse(names).names
    sys.stderr.write(f"run.py: builder lane affected set ({len(names)}): "
                     f"{', '.join(names[:8])}{' ...' if len(names) > 8 else ''} (--whole for the full suite)\n")


def sample_rate(full):
    """T-5588: the share of cache hits rerun anyway. A lane's run is one selected class set the accept check reruns
    in full after the merge, so it skips the resample; the full gate (SAMPO_CACHE_FULL, the post-merge verify) and any
    run outside a lane keep it: a coverage miss still shows there."""
    return SAMPLE if full or not in_lane() else 0.0


# T-4268: one JSON per run under <repo id>.runs/, named by end time then pid (a whole-suite run's with its worktree's
# hash): what ran, on which tree, which classes failed and how; `run.py --last` prints the newest one written from this
# worktree. Green runs too: "this selection was green here".
KEEP_RUNS, KEEP_WHOLE = 200, 100  # the newest runs, and beyond them the newest whole-suite run of up to 100 worktrees
TEXT_MAX, FAILS_MAX, PER_CLASS, NOT_RUN_MAX = 2000, 60, 10, 50
RUN_NAME = re.compile(r"(\d{20})-(\d+)(?:-w([0-9a-f]{8}))?\.json")
RUN_TEMP = re.compile(r"\d{20}-\d+(?:-w[0-9a-f]{8})?\.json\.\d+")  # _write_json's temp file, left by a crash
TEMP_S = 3600
RUN_ID_ENV = "SAMPO_TEST_RUN_ID"  # T-4268: the check's id for its gate; the record carries it, no class or child run gets it
# T-6006: who started a run: the starter (core.run_command(origin=)) names itself, the record and the CPU log carry it, so
# `sampo cost --cpu` can say which site spent the CPU. The land gate reuses a class green at the same code (REUSING: the
# closure-hash cache, as the post-merge verify does with its CACHE_FULL); the builder's own full run, the ship's (it
# stays full, lanes.pm_cmd), a probe's (it names the classes it asks about, and a named run reuses as it always did)
# and the verify without its switch take no reuse of their own. Out of every class's environment like the run id.
ORIGIN_ENV = "SAMPO_RUN_ORIGIN"
ORIGINS = ("builder", "land", "verify", "ship", "probe")
REUSING = ("land",)
REUSE_RED_S = 86400.0  # a class red at these inputs in the run records of this long is never taken from a green record
CPU_LOG_MAX = 1 << 20  # a repo's CPU log is trimmed to its newest half past this many bytes
NAMED_MAX = 8  # the classes a reuse line names before "+N more"


def cpu_log_path(common):
    return os.path.join(_cache_dir(), repo_id(common) + ".cpu.jsonl")


def log_cpu(common, row):
    """T-6006: one JSON line per metered run appended to the repo's CPU log; past CPU_LOG_MAX the file keeps its newest
    half. Append and trim are one step under the cache's lock (_cache_lock, held beside the log), so a trim never drops
    a line a run appends between its read and its replace; the file is replaced whole, so a reader (sampo cost) sees the
    old or the new log. Best effort: it says why it wrote nothing, and never fails a run."""
    path = cpu_log_path(common)
    try:
        line = (json.dumps(row, separators=(",", ":")) + "\n").encode()
        with _cache_lock(path):
            fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
            try:
                os.write(fd, line)
                size = os.fstat(fd).st_size
            finally:
                os.close(fd)
            if size > CPU_LOG_MAX:
                with open(path, "rb") as f:
                    f.seek(size // 2)
                    f.readline()  # the half line the cut left
                    keep = f.read()
                tmp = f"{path}.{os.getpid()}"
                with open(tmp, "wb") as f:
                    f.write(keep)
                os.replace(tmp, path)
    except (OSError, TypeError, ValueError) as e:
        sys.stderr.write(f"run.py: the CPU log was not written (T-6006): {repr(e)[:200]}\n")


def read_cpu_log(common):
    """The log's rows, oldest first; a torn or foreign line is skipped, a missing log is no rows."""
    rows = []
    try:
        with open(cpu_log_path(common), "rb") as f:
            for raw in f:
                try:
                    row = json.loads(raw)
                except ValueError:
                    continue
                if isinstance(row, dict):
                    rows.append(row)
    except OSError:
        pass
    return rows


def runs_dir(common):
    return os.path.join(_cache_dir(), repo_id(common) + ".runs")


def tree_id(blobs):
    """The files' content alone (not HEAD or the tags, not Sampo's state, which every sampo call rewrites): a commit of
    what was tested is still that tree."""
    return hashlib.sha1("".join(f"{p}\0{b}\n" for p, b in sorted(blobs.items()) if p[:1] != "\0" and not p.startswith(".sampo/")
                                ).encode(errors="surrogateescape")).hexdigest()[:16]


def failures(cid, err):
    """[{class, test, first, text}] for a failed class's output: one per FAIL:/ERROR: block, `first` the exception's
    line (else the block's last), `text` the block's last TEXT_MAX characters; output with no block (an import error,
    a kill) is one entry with its last line."""
    out = []
    for name, subtest, block in re.findall(r"(?m)^(?:FAIL|ERROR): (\w+) \([^)\n]*\)([^\n]*)\n-+\n(.*?)(?=\n=+\n|\n-+\nRan |\Z)", err, re.S):
        lines = [x for x in block.splitlines() if x.strip()]
        exc = next((x for x in lines if re.match(r"(?:[\w.]+\.)?\w*(?:Error|Exception|Failure|Interrupt)\b", x)), None)
        first = (exc or (lines[-1] if lines else "")).strip()
        body = block.strip()
        out.append({"class": cid, "test": name, "first": first[:300], "text": body[-TEXT_MAX:]})
        if subtest.strip():
            # T-15170: distinguish another failing case without persisting its parameters or label.
            out[-1]["subtest"] = hashlib.sha256(subtest.strip().encode("utf-8", "replace")).hexdigest()
        start = body.find(first)
        if not first or start < 0:
            out[-1]["incomplete"] = True
        elif len(first) >= 300 or len(body) >= TEXT_MAX:
            # At either display limit a reader cannot tell whether the record was clipped.
            try:
                helper = sampo_helper() if exc else None
                if helper:
                    out[-1]["assertion_sha256"] = helper.assertion_digest(body[start:], os.path.dirname(os.path.dirname(HERE)))
                else:
                    out[-1]["incomplete"] = True
            except Exception:
                out[-1]["incomplete"] = True
    if not out:
        tail = [x.strip() for x in err.splitlines() if x.strip() and not set(x.strip()) <= set("-=~^")]
        out.append({"class": cid, "test": "", "first": (tail[-1] if tail else "no output")[:300],
                    "text": err.strip()[-TEXT_MAX:]})
        # T-15170: even a split job's method name cannot identify a crash with no exception block.
        out[-1]["incomplete"] = True
    if len(out) > PER_CLASS:
        out[0].update(incomplete=True, more=True)
    return out[:PER_CLASS]


def valid_job_index(jobs):
    """Only complete, bounded runner IDs can narrow a diagnostic replay."""
    return (isinstance(jobs, (tuple, list)) and 0 < len(jobs) <= 1024
            and all(isinstance(n, str) and len(n) <= 256 and re.fullmatch(r"test_\w+(?:\.\w+){1,2}", n, re.ASCII)
                    for n in jobs) and len(set(jobs)) == len(jobs))


def record_partials(jobs):
    """Job names only. Do not record a skip message or guess a method for a whole-class job."""
    return {"n_partial": len(jobs), "partial_jobs": jobs} if valid_job_index(jobs) else {}


def record_failures(entries, jobs=()):
    """Keep tracebacks capped. Independently retain the runner's exact job IDs for targeted diagnosis.
    Never synthesize selectors from exception text or publish a partial index."""
    result = {"failed": entries[:FAILS_MAX], "failed_truncated": len(entries) > FAILS_MAX}
    if valid_job_index(jobs):
        result["failed_jobs"] = list(jobs)
    return result


def fail_entries(results, owner, cpu_red):
    """The failures() of each failed job, each under its class (owner: a split class's job is one test of it), then a
    class entry for each CPU-over-margin red class."""
    out = []
    for job, _, err, _, _ in results:
        cid = owner(job)
        for f in failures(cid, err):
            if not f["test"] and job != cid and job.startswith(cid + "."):
                f["test"] = job[len(cid) + 1:]  # a kill or an import error of one test's job: that test
            out.append(f)
    return out + [{"class": c, "test": "", "first": _cost_failure(s, why), "text": "",
                   "own": True} for c, s, _, why in cpu_red]


_SAMPO = []  # T-9185: [the helper module or None], loaded once


def sampo_helper():
    """T-9185: plugin/tests/_run_sampo.py, loaded by path from this folder: every use of Sampo's own modules is there, so
    this file names none. None for a copy of run.py alone (the helper beside it missing), where each use falls back."""
    if not _SAMPO:
        import importlib.util
        path = os.path.join(HERE, "_run_sampo.py")
        mod = None
        if os.path.isfile(path):
            spec = importlib.util.spec_from_file_location("_run_sampo", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        _SAMPO.append(mod)
    return _SAMPO[0]


def _redactor():
    """Sampo's redactor, imported only now (a failure to write down) from the lib beside the tests folder; None for a
    copy of run.py alone (test_check_paths), where nothing is known to be safe to keep."""
    helper = sampo_helper()
    return helper.redactor() if helper else None


def safe_entries(entries, redact):
    """The entries as they may be written: failure text through `redact`; with none (or one that raises), the class and
    test names only. A line run.py made itself (`own`, the CPU margin) is kept."""
    out = []
    for e in entries:
        e = dict(e)
        if not e.get("own"):  # retain the runner's cost marker for comparisons after serialization
            try:
                e["first"], e["text"] = ((redact(e.get("first", ""))[:300], redact(e.get("text", ""))) if redact
                                         else ("", ""))
            except Exception:
                e["first"], e["text"] = "", ""
        out.append(e)
    return out


def class_costs(owner, skip, joined, records, matches, drawn):
    """T-6050: one cache decision per class, all local attempts charged, including splits and retries.
    Each row holds [decision, measured CPU, local attempts, missing readings, remote jobs]. A class that
    never started costs nothing here. Neither a sample nor a forced rerun of a matching key is a miss."""
    rows = {c: ["hit", 0., 0, 0, 0] for c in skip}
    rows.update({c: ["joined", 0., 0, 0, 0] for c in joined})

    def row(job):
        c = owner(job)
        if c not in rows:
            if records is None:
                kind = "bypass"
            elif c in matches:
                kind = "sampled" if c in drawn else "forced"
            else:
                kind = "changed" if records.get(c) else "cold"
            rows[c] = [kind, 0., 0, 0, 0]
        return rows[c]

    for job, secs, _ in ATTEMPTS:
        entry = row(job)
        entry[2] += 1
        if _finite(secs) and secs >= 0:
            entry[1] += secs
        else:
            entry[3] += 1
    for job in REMOTE_RAN:
        row(job)[4] += 1
    return rows


def class_spawns(owner):
    """T-5107. One row per class with metered local starts, including splits and retries."""
    rows = {}
    for job, _, starts in ATTEMPTS:
        if not all(k in starts for k in SPAWN_KINDS):
            continue
        row = rows.setdefault(owner(job), [0] * (1 + len(SPAWN_KINDS)))
        row[0] += 1
        for i, kind in enumerate(SPAWN_KINDS, 1):
            row[i] += starts[kind]
    return rows


def valid_starts(row, attempts):
    return (isinstance(row, list) and len(row) == 1 + len(SPAWN_KINDS)
            and all(type(n) is int and 0 <= n <= 10**8 for n in row) and 0 < row[0] <= attempts)


def record_run(common, rec, *, costs=None, starts=None):
    """The run's record written whole under its own name (atomic), then the folder pruned."""
    folder = runs_dir(common)
    with contextlib.suppress(OSError):
        os.makedirs(folder, exist_ok=True)
    wt = rec.get("worktree")
    tag = f"-w{hashlib.sha1(os.fsencode(wt)).hexdigest()[:8]}" if rec.get("whole") and wt else ""
    path = os.path.join(folder, f"{time.time_ns():020d}-{os.getpid()}{tag}.json")
    # A later gate can rely on this receipt. Sync the record before publishing it,
    # then the directory before pruning older evidence. Class costs remain a cache.
    tmp = f"{path}.{os.getpid()}"  # RUN_TEMP lets prune_runs reclaim interrupted writes
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(json.dumps(rec).encode())
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise
    if hasattr(os, "O_DIRECTORY"):
        directory = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    # T-6050: keep class costs out of the frequently scanned run records and the short CPU log.
    # Only module/class identifiers from discovery. Never include argv, tracebacks or worktree paths.
    if costs is not None and os.path.isfile(path):
        with contextlib.suppress(Exception):  # optional diagnostics cannot change a result
            if len(costs) <= 16384 and all(len(c) <= 200 and re.fullmatch(r"\w+(?:\.\w+)+", c, re.ASCII) for c in costs):
                side = {"t": rec["t"], "origin": rec["origin"], "classes": costs}
                if starts and isinstance(starts, dict):
                    with contextlib.suppress(Exception):
                        rows = {cid: row for cid, row in starts.items()
                                if cid in costs and valid_starts(row, costs[cid][2])}
                        if rows:
                            side.update(spawn_kinds=SPAWN_KINDS, starts=rows)
                _write_json(path + ".classes", side)
    prune_runs(folder)


def prune_runs(folder):
    """Records past the newest KEEP_RUNS removed, except the newest whole-suite one of each worktree (a pile of -k runs
    must not push out the one red full run); a crashed write's temp file over an hour old removed. Only names this
    module makes: a folder beside them (running/) or a file another writer adds is left alone."""
    try:
        names = os.listdir(folder)
    except OSError:
        return
    paired = {n for n in names if RUN_NAME.fullmatch(n)}
    recs = sorted(paired)
    keep, wholes = set(recs[-KEEP_RUNS:]), set()
    for n in reversed(recs):
        w = RUN_NAME.fullmatch(n).group(3)
        if w and w not in wholes and len(wholes) < KEEP_WHOLE:
            wholes.add(w)
            keep.add(n)
    now = time.time()
    folded = {}  # T-7075: the day -> kind -> held seconds of the records removed here, kept in the rollup
    for n in names:
        with contextlib.suppress(OSError):
            q = os.path.join(folder, n)
            if n in paired and n not in keep:
                row = _pruned_row(q)  # read before it goes; a record measure can't use adds nothing
                os.unlink(q)
                if row:
                    day, kind, held = row
                    dk = folded.setdefault(day, {})
                    dk[kind] = dk.get(kind, 0.0) + held
                with contextlib.suppress(FileNotFoundError):
                    os.unlink(q + ".classes")
            elif n.endswith(".classes") and n[:-8] not in paired and RUN_NAME.fullmatch(n[:-8]):
                # A runner from an older checkout can prune the parent alone. Leave recent writes alone.
                if now - os.lstat(q).st_mtime > TEMP_S:
                    os.unlink(q)
            elif RUN_TEMP.fullmatch(n.replace(".json.classes.", ".json.")) and now - os.lstat(q).st_mtime > TEMP_S:
                os.unlink(q)
    _fold_rollup(folder, folded)


RUN_ROLLUP, RUN_ROLLUP_LOCK = "rollup.json", "rollup.lock"  # T-7075: the pruned records' held seconds, per UTC day and kind
MAX_T = 253402300799  # 9999-12-31 23:59:59 UTC: the latest time time.gmtime (measure.py) can format
HELD_MAX_S = 10 * 366 * 86400  # ten years of held seconds: no real run holds longer; a corrupt record can't fold a huge sum


def _finite(x):
    """True for a JSON number that is a finite float. A JSON integer too big for a float is not one: math.isfinite
    raises OverflowError on it, and a record or rollup must never crash the prune."""
    if not isinstance(x, (int, float)) or isinstance(x, bool):
        return False
    try:
        return math.isfinite(x)
    except OverflowError:
        return False


def _pruned_row(path):
    """(UTC day start, kind, held_s) of a run record about to be pruned, or None when it has no finite t in [0, MAX_T]
    and held_s in [0, HELD_MAX_S]."""
    try:
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
    except (OSError, ValueError, RecursionError):
        return None
    if not isinstance(r, dict):
        return None
    t, held = r.get("t"), r.get("held_s")
    if not (_finite(t) and _finite(held)) or not 0 <= held <= HELD_MAX_S or not 0 <= t <= MAX_T:
        return None
    kind = r.get("kind") if isinstance(r.get("kind"), str) else "normal"
    return int(t - t % 86400), kind, float(held)


def _fold_rollup(folder, folded):
    """T-7075: adds the held seconds of pruned records to the folder's rollup (day start -> kind -> seconds). The keep
    prunes past 200 records, so a day older than those used to read n/a for the cpu-per-lane meter; the rollup keeps its
    CPU at about 65 bytes a day. Locked (two runs can prune at once) and written whole, like every record."""
    if not folded:
        return
    try:
        import fcntl
    except ImportError:  # no flock here: a race can lose a fold, never a record
        fcntl = None
    with contextlib.suppress(OSError):
        with open(os.path.join(folder, RUN_ROLLUP_LOCK), "a") as lk:
            if fcntl:
                fcntl.flock(lk, fcntl.LOCK_EX)
            path = os.path.join(folder, RUN_ROLLUP)
            try:
                with open(path, encoding="utf-8") as f:
                    rol = json.load(f)
            except FileNotFoundError:
                rol = {}
            except (ValueError, RecursionError):  # a torn file: kept aside, never written over (its days are its only copy)
                os.replace(path, path + ".bad")
                rol = {}
            if not isinstance(rol, dict):
                rol = {}
            for day, kinds in folded.items():
                row = rol.get(str(day)) if isinstance(rol.get(str(day)), dict) else {}
                for kind, s in kinds.items():
                    prev = row.get(kind)
                    prev = float(prev) if _finite(prev) else 0.0
                    row[kind] = round(prev + s, 1)
                rol[str(day)] = row
            _write_json(path, rol)


def selection_key(a):
    """T-6569: a digest of what a -k run selects (its -k, names, modules, shard and skip list); '' for a run with no -k.
    A later run of the same tree reuses only a green record that carries this key."""
    if not a.k:
        return ""
    what = [sorted(a.k), sorted(a.names), sorted(a.p or []), str(a.shard), sorted(skipped())]
    return hashlib.sha256(json.dumps(what).encode()).hexdigest()


def green_selection(common, key, content):
    """T-6569: (the time, the tests) of the record that says the tree `content` was green for the selection `key`, or
    None. Require the same tree before and after the run. Older records without an end tree cannot prove it."""
    rec = last_record(common, tree=content)
    if (rec and content and rec.get("selection_key") == key and rec.get("ok") and not rec.get("partial")
            and rec.get("tree") == content == rec.get("tree_end") and (rec.get("ran") or 0) > 0):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(rec.get("t") or 0)), int(rec["ran"])
    return None


def last_record(common, tree=None, worktree=None, whole=None, run_id=None):
    """The newest record that matches every filter given, or None: `tree` its content id at the start or the end of
    the run, `worktree` the path it was written from, `whole` a whole-suite run, `run_id` the check's id."""
    folder = runs_dir(common)
    try:
        names = sorted((n for n in os.listdir(folder) if RUN_NAME.fullmatch(n)), reverse=True)
    except OSError:
        return None
    if whole:  # the names say it: no need to read the others
        names = [n for n in names if RUN_NAME.fullmatch(n).group(3)]
    for n in names:
        try:
            with open(os.path.join(folder, n)) as f:
                rec = json.load(f)
        except (OSError, ValueError):  # half-written or removed by a run beside this one: the next
            continue
        if (isinstance(rec, dict)
                and (tree is None or (tree and tree in (rec.get("tree"), rec.get("tree_end"))))
                and (worktree is None or rec.get("worktree") == worktree)
                and (not whole or rec.get("whole"))
                and (run_id is None or rec.get("run_id") == run_id)):
            return rec
    return None


HIT_RUNS = 150  # T-9091: the hit rate is read over the newest run records this many


def hit_line(folder, n=HIT_RUNS):
    """T-9091: the line the suite prints after a whole-suite run: the hit rate over the newest n run records."""
    cached, total, share = hit_rate(folder, n)
    if share is None:
        return f"run.py: hit rate over the last {n} runs: no record counts a test"
    return f"run.py: hit rate over the last {n} runs: {share:.0%} ({cached} of {total} tests from the cache)"


def hit_rate(folder, n=HIT_RUNS):
    """T-9091: the share of tests the newest n run records of a folder served from the cache: cached / (ran + cached),
    with the two counts ((cached, total, share); share None when no record counts a test). A record without integer
    ran and cached counts is skipped and takes no place among the n."""
    try:
        names = sorted((x for x in os.listdir(folder) if RUN_NAME.fullmatch(x)), reverse=True)
    except OSError:
        return 0, 0, None
    cached = total = taken = 0
    for x in names:
        if taken >= n:
            break
        try:
            with open(os.path.join(folder, x)) as f:
                rec = json.load(f)
        except (OSError, ValueError):
            continue
        ran, hit = (rec.get("ran"), rec.get("cached")) if isinstance(rec, dict) else (None, None)
        if not (isinstance(ran, int) and isinstance(hit, int) and ran >= 0 and hit >= 0):
            continue
        taken += 1
        cached, total = cached + hit, total + ran + hit
    return cached, total, (cached / total if total else None)


KNOWN_RED_MIN = "SAMPO_KNOWN_RED_MIN"  # T-4269: minutes a record of a red class is believed (default 60); 0: no reordering
KNOWN_RED_DEFAULT_MIN = 60.0
KNOWN_CLASSES_MAX, KNOWN_PATHS_MAX, KNOWN_PATH_LEN = 10, 1500, 400  # what a record keeps of a red class's inputs


def known_red_window():
    """T-4269: seconds a record of a red class is believed; 0 turns known-red-first off (a bad value: the default)."""
    raw = _env(KNOWN_RED_MIN)
    try:
        minutes = float(raw) if raw not in (None, "") else KNOWN_RED_DEFAULT_MIN
    except ValueError:
        minutes = KNOWN_RED_DEFAULT_MIN
    return minutes * 60 if minutes > 0 else 0.0  # a negative or NaN one is off, never "forever"


def red_inputs(failed_classes, results, owner, base, repo, blobs, value):
    """T-4269: {class: [digest, paths]} for the red classes of a run: the paths its jobs read (what the cache records
    for a green class, shared files included) and their digest on the tree the run started on. A class whose reads
    went unrecorded, or too many of them, is left out: nothing is then known of its inputs. At most KNOWN_CLASSES_MAX."""
    out = {}
    for cid in list(dict.fromkeys(failed_classes))[:KNOWN_CLASSES_MAX]:
        texts = [COVERED.get(r[0]) for r in results if owner(r[0]) == cid]
        if not texts or None in texts:
            continue
        paths = sorted(p for p in run_paths(base, texts, repo, blobs, READS.get(cid), cid)  # T-5484: the declared reads, as the cache's
                       if not p.startswith(RAN))  # T-3939: no input, and KNOWN_PATHS_MAX counts them
        if len(paths) <= KNOWN_PATHS_MAX and all(len(p) <= KNOWN_PATH_LEN for p in paths):
            out[cid] = [digest(paths, value), paths]
    return out


def known_red(common, cids, value, window, now=None, tests=None, identify=None):
    """T-4269: {class: age in s} for each of cids whose newest word in the repo's run records, within `window` s, is
    'red' on the inputs the current tree gives: the record's paths read on this tree (`value`) digest to the one the
    record kept (the digest the green cache keys on). A newer record naming the class red without inputs, or
    'cleared' (red once, then green on the same inputs: flaky), or on other inputs, ends the search: not known red.
    Reads only the records inside the window, newest first; any it can't read is skipped. `tests` (a dict) gets the failing
    tests (class.test) that record names, for each such class whose list is whole: none cut off, none without a name."""
    now = time.time() if now is None else now
    out, left = {}, set(cids)
    if window <= 0 or not left:
        return out
    try:
        names = sorted((n for n in os.listdir(runs_dir(common)) if RUN_NAME.fullmatch(n)), reverse=True)
    except OSError:
        return out
    for n in names:
        if not left or now - int(n[:20]) / 1e9 > window:  # names sort by time: every later one is older still
            break
        try:
            with open(os.path.join(runs_dir(common), n)) as f:
                rec = json.load(f)
        except (OSError, ValueError):
            continue
        t = rec.get("t") if isinstance(rec, dict) else None
        if not isinstance(t, (int, float)) or now - t > window:
            continue
        inputs = rec.get("inputs") if isinstance(rec.get("inputs"), dict) else {}
        named = {f.get("class") for f in rec.get("failed") or [] if isinstance(f, dict)}
        named |= set(x for x in rec.get("cleared") or [] if isinstance(x, str))
        for cid in sorted(left & (named | set(inputs))):
            left.discard(cid)
            got = inputs.get(cid)
            if (isinstance(got, list) and len(got) == 2 and isinstance(got[0], str) and isinstance(got[1], list)
                    and len(got[1]) <= KNOWN_PATHS_MAX and all(isinstance(p, str) and len(p) <= KNOWN_PATH_LEN for p in got[1])
                    and digest(got[1], value) == got[0]):
                out[cid] = max(0.0, now - t)
                rows = [f for f in rec.get("failed") or [] if isinstance(f, dict) and f.get("class") == cid]
                if tests is not None and not rec.get("failed_truncated") and 0 < len(rows) < PER_CLASS \
                        and all(isinstance(r.get("test"), str) and r["test"] for r in rows):
                    tests[cid] = identify(cid, rows) if identify else sorted({f"{cid}.{r['test']}" for r in rows})
    return out


def record_lines(rec):
    """`red at <time>: <class>.<test>: <first>` per failure, or `green at <time> (N tests, M more green in the cache;
    selection: <what was asked>)`."""
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(rec.get("t") or 0))
    if rec.get("ok"):
        picked = [f"{rec['selected']} of {rec['of_tests']} tests selected"] if "selected" in rec else []  # T-4342
        bits = [f"{rec.get('ran', 0)} tests"] + picked + ([f"{rec['cached']} more green in the cache"] if rec.get("cached") else []) \
            + ([f"joined {rec['joined']}"] if rec.get("joined") else [])  # T-5557: the classes another run's green vouched for
        return [f"green at {at} ({', '.join(bits)}{'; selection: ' + rec['selection'] if rec.get('selection') else ''})"]
    out = [f"red at {at}: {f['class']}{'.' + f['test'] if f.get('test') else ''}{': ' + f['first'] if f.get('first') else ''}"
           for f in rec.get("failed") or []]
    if note := timeout_note(rec.get("timed_out")):  # T-14985: `sampo check` shows a red run's lines
        out.append(note)
    if rec.get("failed_truncated"):
        jobs = rec.get("failed_jobs")
        note = f"{len(jobs)} failed job IDs in --last --json" if jobs else "no complete job index"
        out.append(f"failure details truncated, {note}")
    if rec.get("not_run"):
        count = rec.get("n_not_run") or len(rec["not_run"])
        if count == rec.get("n_admission_stop"):
            out.append(f"incomplete at {at}: worker or local admission deadline, {count} jobs not run")
        else:
            # A class can be split into many jobs. The not_run list is capped and cannot recover its owner count.
            classes = rec.get("classes_not_run")
            detail = f"{count} jobs not run"
            if type(classes) is int and classes > 0:
                detail = f"{classes} classes not run" + (f" ({count} jobs)" if count != classes else "")
            out.append(f"red at {at}: stopped at its deadline, {detail}")
    return out or [f"red at {at}: no failure line recorded"]


def show_last(a):
    """--last: print the newest record written from this worktree (no tree read), its short tree id after it; --same-tree
    the newest of this content (reads the tree), --any-tree of the repo, --run-id the one stamped by that check's id.
    Runs nothing, takes no slot. A green selection is followed by the worktree's newest whole-suite run when that is red."""
    where = _where()
    rec, what = None, "this worktree"
    if where and a.run_id:
        rec, what = last_record(where[1], run_id=a.run_id), f"run id {a.run_id}"
    elif where and a.any_tree:
        rec, what = last_record(where[1]), "any worktree of this repo"
    elif where and a.same_tree:
        got = tree()
        rec, what = (last_record(where[1], tree=tree_id(got[1])) if got else None), "this tree's content"
    elif where:
        rec = last_record(where[1], worktree=where[0])
    if not rec:
        sys.stderr.write(f"run.py: no record of a run for {what}\n")
        return 3
    if a.json:
        print(json.dumps(rec, indent=1))
        return 0
    out = record_lines(rec) + [f"tree {rec['tree'][:12]}" if rec.get("tree") else "tree not read (found by worktree path)"]
    if rec.get("ok") and not rec.get("whole") and rec.get("worktree"):
        old = last_record(where[1], worktree=rec["worktree"], whole=True)
        if old and not old.get("ok"):
            out += [f"{x} (newest whole-suite run)" for x in record_lines(old)[:5]]
    print("\n".join(out))
    return 0


MAGIC = b"RUNCACHE 2\n"  # T-9091: the layout a save writes: this line, a header line, then each class's records as one blob


def _decode(v, table):
    """A stored record as the callers read it: [digest, tests, [path, ...]] with the cpu and the trunk's pin (True) when
    set, so a record reads as it was written (cpu, then pin, each only when there is one)."""
    cpu = v[3] if len(v) > 3 else None
    out = [v[0], int(v[1]), [table[i] for i in v[2]]]
    if len(v) > 5 and v[5]:  # T-11385: a worker's green: the workers' names, after the cpu and the pin
        return out + [cpu, bool(v[4]), list(v[5])]
    if len(v) > 4 and v[4]:
        return out + [cpu, True]
    return out + ([cpu] if cpu is not None else [])


def _read_cache(path, names):
    """(generation, {class id: records}, header) of a cache file: only the classes in names when names is given (T-9091:
    layout 2 seeks to each one's blob by the header's index, so a named run decodes its own classes, not the file). The
    old single JSON (layout 1) is read whole. Raises when the file is missing or unreadable."""
    with open(path, "rb") as f:
        if f.read(len(MAGIC)) == MAGIC:
            head = json.loads(f.readline())
            base, table, index = f.tell(), head["paths"], head["index"]
            want = index if names is None else {c: index[c] for c in names if c in index}
            recs = {}
            for c, (off, n) in want.items():
                f.seek(base + off)
                recs[c] = [_decode(v, head["paths"]) for v in json.loads(f.read(n))]
            return int(head["gen"]), recs, head
    with open(path) as f:
        d = json.load(f)
    table = d.get("paths", [])
    recs = {c: [_decode(v, table) for v in vs] for c, vs in d["classes"].items() if names is None or c in names}
    return int(d["gen"]), recs, {"why": d.get("why", {}), "origins": d.get("origins", {})}


def load_cache(path, names=None):
    """(generation, {class id: [[digest, tests, [path, ...], cpu?, True?], ...]}): per class up to KEEP records of a whole
    green run, each the paths it read and their digest then (T-3593), and the CPU s it took when known (T-3757), and
    the trunk's pinned record (T-9091); (0, {}) when missing or corrupt. names: only those classes are decoded. The
    generation goes up each time a run finds the cache wrong and drops it (T-3502)."""
    try:
        gen, recs, _ = _read_cache(path, names)
        return gen, recs
    except Exception:  # a corrupt cache, or T-3502's keys, only costs reruns
        return 0, {}


def migrate_cache(path):
    """T-9091: a layout-1 file (the old single JSON) is rewritten once in layout 2, under the cache lock, so every later
    named run decodes only its own classes. Its generation and records stay; a layout-2 or unreadable file is left alone.
    Ceiling: the first run after the upgrade still decodes the whole old file, once."""
    with _cache_lock(path):
        try:
            with open(path, "rb") as f:
                if f.read(len(MAGIC)) == MAGIC:
                    return
            gen, recs, head = _read_cache(path, None)
            _write_cache(path, gen, recs, head.get("why", {}), head.get("origins", {}))
        except Exception:  # a corrupt or missing file: nothing to migrate, the loads already read it as empty
            return


def load_why(path):
    """{class id: cause} kept beside the records in the file's "why" (T-5484): the cause of a whole-tree record, what
    its run read past (why_of); {} when none is kept or the file is unreadable."""
    try:
        why = _read_cache(path, [])[2].get("why", {})  # the header only (T-9091): no class is decoded
        return {str(c): str(w) for c, w in why.items()} if isinstance(why, dict) else {}
    except Exception:
        return {}


def load_origins(path):
    """{class id: origin} kept beside the records in the file's "origins" (T-8063): who started the run that wrote each
    record (builder, land, verify, ship or probe); {} when none is kept or the file is unreadable."""
    try:
        origins = _read_cache(path, [])[2].get("origins", {})  # the header only (T-9091): no class is decoded
        return {str(c): str(o) for c, o in origins.items()} if isinstance(origins, dict) else {}
    except Exception:
        return {}


def why_of(texts):
    """The cause of a whole-tree record (T-5484): the first "* " line of the cover texts its run wrote, runcover's
    "* {why} {command}", cut to 120 characters; None when no text has one."""
    for t in texts:
        for line in (t or "").splitlines():
            if line.startswith("* "):
                return line[2:122]
    return None


def causes(cov, new):
    """{class id: why_of(its cover texts)} for the whole-tree records in new (T-5484): those whose paths hold "*"."""
    out = {}
    for c, r in new.items():
        w = why_of(cov.get(c, ())) if "*" in r[2] else None
        if w:
            out[c] = w
    return out


@contextlib.contextmanager
def _cache_lock(path):
    """The cache's lock file held, so a read-merge-write is one step among the runs beside this one; no lock without
    flock (Windows) or a folder it can't write."""
    fd = None
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
    with contextlib.suppress(OSError):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        try:
            fd = os.open(path + ".lock", flags, 0o600)
        except OSError as e:  # T-9091: a link where the lock goes is not a lock (O_NOFOLLOW refuses it, so no lock was
            if e.errno != errno.ELOOP:  # held at all): the link is replaced by the lock file, the only one that locks
                raise
            os.unlink(path + ".lock")
            fd = os.open(path + ".lock", flags, 0o600)
    try:
        if fd is not None:
            if fcntl:
                _wait_exclusive(fd)
            with contextlib.suppress(OSError):
                os.utime(path + ".lock", follow_symlinks=False)  # keep the lock fresh while held
        yield
    finally:
        if fd is not None:
            os.close(fd)  # closing it frees the lock


def _pinned(r):
    """A record the trunk pinned (T-9091): its fifth element is True; a lane's save never evicts it."""
    return len(r) > 4 and bool(r[4])


def _by_workers(r):
    """T-11385: whose green a record is: "name:mark" of each worker, the mark of the trust it had then; [] for one from here."""
    return list(r[5]) if len(r) > 5 and r[5] else []


def _trust_now():
    """T-11385: the "name:mark" that count at this moment. None does when the trust can't be read."""
    try:
        return {f"{name}:{mark}" for name, mark in sampo_helper().workers().trust_marks().items()}
    except Exception:  # noqa: BLE001 — no sampo beside run.py, an older workers module, a damaged file
        return set()


def _counted(recs):
    """T-11385: the records that may stand for a run now. A worker's green counts only under the very trust it was given in:
    the cache is one repository's, a copy of it can come back, and the run that caught the worker may have died before it
    dropped a record, so each reader asks for itself."""
    if not any(_by_workers(r) for rs in recs.values() for r in rs):
        return recs
    live = _trust_now()
    kept = {c: [r for r in rs if live.issuperset(_by_workers(r))] for c, rs in recs.items()}
    return {c: rs for c, rs in kept.items() if rs}


def _merge(old, v):
    """A class's records after a save of v, newest first (T-9091): v, then the old records it doesn't replace, KEEP of
    them ordinary. The trunk's pinned record stays where a lane's save leaves it (at the end, never evicted); a trunk's
    save (v pinned) demotes the old pinned record to an ordinary one."""
    trunk = _pinned(v)
    if _by_workers(v):  # T-11385: the same inputs green here already: that record says more than a worker's
        v = next((r for r in old if r[0] == v[0] and not _by_workers(r) and _pinned(r) == trunk), v)
    pins = [] if trunk else [r for r in old if _pinned(r)]
    plain = lambda r: [*r[:4], False, r[5]] if _by_workers(r) else r[:4]  # noqa: E731
    rest = [plain(r) if _pinned(r) else r for r in old if trunk or not _pinned(r)]
    rest = [r for r in rest if r[0] != v[0]][:KEEP if trunk else KEEP - 1]  # KEEP ordinary records, the pin beside them
    # a lane whose record is the pin's: that one stays, but a worker's (T-11385: its trust may be over) stands for no other
    first = [] if not trunk and any(r[0] == v[0] and _by_workers(r) in ([], _by_workers(v)) for r in pins) else [v]
    return first + rest + pins


def _encode(r, table):
    """One record in the file (T-9091): [digest, tests, [index of each path]] then cpu and the pin (True) when set, then
    the names of the workers its green came from (T-11385)."""
    out = [r[0], int(r[1]), [table.setdefault(p, len(table)) for p in r[2]]]
    cpu = r[3] if len(r) > 3 else None
    if _by_workers(r):
        return out + [cpu, _pinned(r), _by_workers(r)]
    if _pinned(r):
        return out + [cpu, True]
    return out + ([cpu] if cpu is not None else [])


def _sweep_orphans(path):
    """Temp files of a cache write (path.PID) whose process is gone are deleted (T-9091): a killed run leaves one, and a
    live pid's file is another run's write in progress."""
    base = os.path.basename(path)
    folder = os.path.dirname(path) or "."
    with contextlib.suppress(OSError):
        for name in os.listdir(folder):
            pid = name[len(base) + 1:] if name.startswith(base + ".") else ""
            if not re.fullmatch(r"[1-9][0-9]{0,6}", pid):  # ASCII digits, a pid os.kill takes (no "²", no overflow)
                continue
            try:
                os.kill(int(pid), 0)
            except ProcessLookupError:
                with contextlib.suppress(OSError):
                    os.unlink(os.path.join(folder, name))
            except (OSError, OverflowError, ValueError):
                pass  # a process we may not signal is alive


def _write_cache(path, gen, recs, why, origins=None):
    """The whole cache in layout 2 (T-9091), written atomically: MAGIC, a header line (gen, paths, why, and each class's
    byte range in the blobs after it), then one JSON blob per class. Under the caller's lock."""
    table, blobs = {}, {}
    for c, vs in list(recs.items())[-20000:]:
        blobs[c] = json.dumps([_encode(r, table) for r in vs], separators=(",", ":")).encode()
    _write_blobs(path, gen, table, blobs, why, origins)


def _write_blobs(path, gen, table, blobs, why, origins):
    _sweep_orphans(path)
    index, off = {}, 0
    for c, blob in blobs.items():
        index[c] = [off, len(blob)]
        off += len(blob)
    kept = {c: w for c, w in why.items() if c in index}
    kept_o = {c: o for c, o in (origins or {}).items() if c in index}  # T-8063: who started the run that wrote each record
    head = json.dumps({"gen": gen, "paths": list(table), "why": kept, "origins": kept_o, "index": index}, separators=(",", ":"))
    _write_chunks(path, (MAGIC, head.encode(), b"\n", *blobs.values()))


def _save_metadata(head, new, why, origins):
    def updated(field, additions):
        old = head.get(field)
        kept = {k: str(v) for k, v in old.items() if k not in new} if isinstance(old, dict) else {}
        kept.update(additions or {})
        return kept
    return updated("why", why), updated("origins", origins)


def _save_indexed(path, new, gen, why, origins):
    """Update a small set of existing classes under the cache lock. Only copy opaque
    records when their path IDs stay identical. A full save compacts the table again."""
    if not new or len(new) > 64:
        return False
    try:
        with open(path, "rb") as f:
            if f.read(len(MAGIC)) != MAGIC:
                return False
            head = json.loads(f.readline())
            index, paths = head["index"], head["paths"]
            if (head["gen"] != gen or not 256 <= len(index) <= 20000 or not new.keys() <= index.keys()
                    or not isinstance(paths, list)):
                return False
            table = {p: i for i, p in enumerate(paths)}
            if len(table) != len(paths) or any(p not in table for v in new.values() for p in v[2]):
                return False
            blobs, end = {}, 0
            size = os.fstat(f.fileno()).st_size - f.tell()
            for cid, (offset, n) in index.items():
                if offset != end or n <= 0 or end + n > size:
                    return False
                blob = f.read(n)
                if len(blob) != n:
                    return False
                end += n
                if cid in new:
                    previous = [_decode(v, paths) for v in json.loads(blob)]
                    rows = [_encode(v, table) for v in _merge(previous, new[cid])]
                    blob = json.dumps(rows, separators=(",", ":")).encode()
                blobs[cid] = blob
            if end != size:
                return False
            kept, kept_o = _save_metadata(head, new, why, origins)
    except (OSError, TypeError, ValueError, IndexError, KeyError, AttributeError, OverflowError, RecursionError):
        return False
    _write_blobs(path, gen, table, blobs, kept, kept_o)
    return True


def save_cache(path, new, gen, why=None, trunk=False, origins=None):
    """New records ({class id: [digest, tests, paths]}) merged into the file's under its lock, each first among its
    class's KEEP, newest 20000 classes kept; nothing when the cache was dropped since this run read it at gen (its
    records came from a cache found wrong). The other repos' caches unused for PRUNE_S go. why ({class id: cause},
    T-5484) is kept beside the records; a class's old cause goes when its record is replaced and why has none for it.
    trunk (T-9091): the records are main's, pinned so a lane's saves never evict them (see _merge). origins ({class id:
    origin}, T-8063) is kept the same way as why, so the misses can be counted by who started the run that wrote each record."""
    if trunk:
        new = {c: [v[0], v[1], v[2], v[3] if len(v) > 3 else None, True, *v[5:6]] for c, v in new.items()}
    with _cache_lock(path):
        if not _save_indexed(path, new, gen, why, origins):
            try:
                cur_gen, recs, head = _read_cache(path, None)
            except Exception:  # a missing or damaged cache only costs reruns
                cur_gen, recs, head = 0, {}, {}
            if cur_gen != gen:
                names = sorted(new)  # T-5484: say which classes' records were dropped (no behaviour change)
                more = f" and {len(names) - 5} more" if len(names) > 5 else ""
                print(f"run cache: dropped the records of {', '.join(names[:5])}{more}: the cache changed during the run",
                      file=sys.stderr)
                return
            for c, v in new.items():
                recs[c] = _merge(recs.get(c, []), v)
            _write_cache(path, gen, recs, *_save_metadata(head, new, why, origins))
    folder = os.path.dirname(path)
    with contextlib.suppress(OSError):
        for name in os.listdir(folder):
            q = os.path.join(folder, name)
            with contextlib.suppress(OSError):
                if q not in (path, path + ".lock") and time.time() - os.lstat(q).st_mtime > PRUNE_S:
                    if name.endswith(".runs") and os.path.isdir(q) and not os.path.islink(q):
                        shutil.rmtree(q, ignore_errors=True)  # T-4268: a repo's run records, unused as long
                    else:
                        os.unlink(q)


def _floor():
    try:
        return max(0.0, float(_env(CPU_FLOOR) or 20))
    except ValueError:
        return 20.0


def _median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def _sn(x):
    """A CPU sample as (CPU s, the jobs it ran in, or None when not known): a split class's jobs each pay the
    interpreter and its fixtures again, so a sample compares only with samples of the same split."""
    if isinstance(x, (list, tuple)) and len(x) in (2, 3):
        return float(x[0]), (int(x[1]) if isinstance(x[1], (int, float)) else None)
    return float(x), None


def _sample(x):
    """Keep the optional process count on new samples. Older pairs still compare on CPU."""
    sample = list(_sn(x))
    if isinstance(x, (list, tuple)) and len(x) == 3 and type(x[2]) is int and x[2] >= 0:
        sample.append(x[2])
    return sample


def _spawn_over(history, current):
    if len(_sample(current)) < 3:
        return None
    _, jobs, count = current
    prev = _median([s[2] for x in history if len(s := _sample(x)) == 3 and s[1] == jobs])
    if prev is not None and count > 2 * prev and count - prev > 20:
        return f"{count} spawns, usual {prev} (over twice and more than 20 extra)"
    return None


def _cost_failure(s, why):
    if " spawns, usual " in why:
        return f"processes over their margin (T-5112): {why}"
    return f"CPU over its margin (T-3757): {s:.1f} CPU s, {why}"


def cpu_over(hist, now, budgets=None):
    """T-3757: [(class, CPU s now, its usual or None, why)] for each class in `now` ({class: sample}) over its margin
    against `hist` ({class: [samples of its last green runs]}); a sample is CPU s or [CPU s, jobs], and the median of
    the samples with the same number of jobs is the usual. Over CPU_RATIO times its usual and the floor more; a class
    the baseline has never seen, once the baseline has any class, over 4.5 floors and its own CPU_BUDGET_S (`budgets`)
    (with an empty baseline nothing is new: the first green run seeds it); one seen only at another split is not
    compared. And when the compared classes took CPU_SUM_RATIO times their usual together and 6 floors more, each of
    them that grew by a quarter (all of them if none did): a rise spread too thin for any one class still fails."""
    budgets, floor, out, usual, spent = budgets or {}, _floor(), [], {}, {}
    for cid, x in sorted(now.items()):
        s, n = _sn(x)
        spent[cid] = s
        h = [_sn(y) for y in hist.get(cid) or () if isinstance(y, (int, float, list, tuple))]
        same = [hs for hs, hn in h if n is None or hn is None or hn == n]
        if same:
            usual[cid] = m = _median(same)
            if s > CPU_RATIO * m and s - m > floor:
                out.append((cid, s, m, f"{s / m:.1f}x its usual" if m else "its usual was 0"))
            elif reason := _spawn_over(hist[cid], x):
                out.append((cid, s, None, reason))
        elif not h and hist and s > max(4.5 * floor, budgets.get(cid) or 0):
            cap = max(4.5 * floor, budgets.get(cid) or 0)
            out.append((cid, s, None, f"a new class over {cap:g} CPU s"
                        + ("" if budgets.get(cid) else " (a CPU_BUDGET_S on the class declares more)")))
    tot, base = sum(spent[c] for c in usual), sum(usual.values())
    if base > 0 and tot > CPU_SUM_RATIO * base and tot - base > 6 * floor:
        named = {c for c, *_ in out}
        why = f"the run's {len(usual)} known classes took {tot:.0f} CPU s, {tot / base:.1f}x their usual {base:.0f}"
        grew = [c for c in usual if spent[c] > 1.25 * usual[c]] or list(usual)
        out += [(c, spent[c], usual[c], why) for c in sorted(grew) if c not in named]
    return out


def load_cpu(path):
    """T-3757: the baseline: {"classes": {class: [CPU s of its last CPU_KEEP green runs]}, "seen": {class: day},
    "days": {day: the suite's estimate}}; empty when missing or corrupt."""
    try:
        with open(path) as f:
            d = json.load(f)
        return {"classes": {c: [_sample(x) for x in v][-CPU_KEEP:] for c, v in d.get("classes", {}).items()
                            if isinstance(v, list)},
                "seen": {c: str(v) for c, v in (d.get("seen") or {}).items()},
                "days": {k: float(v) for k, v in (d.get("days") or {}).items()}}
    except Exception:  # a corrupt baseline only costs a comparison
        return {"classes": {}, "seen": {}, "days": {}}


def record_cpu(path, now):
    """T-3757: a green run's {class: sample} added to the baseline under its lock, each class's last CPU_KEEP kept; a
    class unseen for CPU_UNSEEN_DAYS (renamed, deleted) dropped; today's estimate of the whole suite (every class's
    usual, summed) kept per day, the last 90."""
    today = time.strftime("%Y-%m-%d")
    old = time.strftime("%Y-%m-%d", time.localtime(time.time() - CPU_UNSEEN_DAYS * 86400))
    with _cache_lock(path):
        d = load_cpu(path)
        for cid, x in now.items():
            s, *other = _sample(x)
            d["classes"][cid] = (d["classes"].get(cid, []) + [[round(s, 2), *other]])[-CPU_KEEP:]
            d["seen"][cid] = today
        gone = [c for c in d["classes"] if d["seen"].get(c, today) < old]
        for cid in gone:
            d["classes"].pop(cid, None)
            d["seen"].pop(cid, None)
        d["days"][today] = round(sum(_median([x[0] for x in v]) for v in d["classes"].values() if v), 1)
        d["days"] = dict(sorted(d["days"].items())[-90:])
        _write_json(path, d)


def partial_note(results, jobs=None):
    """Carry unittest's partial successes through the aggregate OK footer for proof readers."""
    skipped = expected = 0
    for job, code, err, _, _ in results:
        if code or not err:
            continue
        before = skipped + expected
        for counts in re.findall(r"^OK \(([^()\r\n]+)\)\s*$", err, re.M):
            for label, number in re.findall(r"\b(skipped|expected failures)=(\d+)", counts):
                if label == "skipped":
                    skipped += int(number)
                else:
                    expected += int(number)
        if jobs is not None and skipped + expected > before:
            jobs.append(job)
    return (f"; skipped={skipped}" if skipped else "") + (f"; expected failures={expected}" if expected else "")


def whole_green(results, owner, ids, parts):
    """T-3502: ({class: its test count}, {class: [what each of its jobs recorded, None for a job nothing recorded]}) of
    the classes that ran whole and green, none skipped, every test there and no part missing. T-5093: the judging is
    this named function, which shared() counts in every class's record (a change to it reruns them all)."""
    size, ran, cov = {}, {}, {}
    for t in set(ids):
        size[t.rsplit(".", 1)[0]] = size.get(t.rsplit(".", 1)[0], 0) + 1
    for job, code, err, n, _ in results:  # a skip (skipUnless a browser) passes here, maybe not elsewhere
        ok, m = ran.get(owner(job), (True, 0))
        ran[owner(job)] = ok and code == 0 and not re.search(r"\b(?:skipped|expected failures)=\d", err), m + n
        cov.setdefault(owner(job), []).append((REMOTE_COVER if job in REMOTE_RAN else COVERED).get(job))  # None: a job nothing recorded for
    # T-11091: a pass on a worker whose reads did not come back is never cached. T-11385: one that sent them (REMOTE_COVER,
    # only from a worker the user marked trusted) is judged like a class that ran here
    remote = {owner(j) for j in REMOTE_RAN if j not in REMOTE_COVER}
    return {c: n for c, (ok, n) in ran.items()
            if ok and c not in remote and None not in cov[c] and n == size.get(c) == len(parts.get(c, ()))}, cov


RESUME_TREE = "SAMPO_RESUME_TREE"  # T-16033: the git tree the strict check after a merge names (lanes._pm_first_run alone)
RESUME_S, RESUME_KEEP_S = 24 * 3600, 60  # how long a cut run's passes stand, and how often a run writes them down


class Resume:
    """T-16033: the mark of the strict check of one tree, <cache>.cut: {tree, files, began, passed: {class: [tests, cpu,
    workers]}}, written whole (a temp file renamed) before the first class starts and every RESUME_KEEP_S, so a killed run
    loses its last minute at most. A run naming the same tree, on the same files (tree_id: every input a record can
    hash), within RESUME_S of `began` takes these passes as its records (self.rows); any other run of the check, and a
    mark with anything odd in it, starts a new one. The cache's records are never taken here, so no other run's green
    gets in, and `began` and the passes are written by this machine's run alone."""

    def __init__(self, cache, repo, tree, files):
        self.path, self.repo, self.rows, self.said = cache + ".cut", repo, {}, False
        self.head = {"tree": tree, "files": files, "began": time.time()}
        try:
            _git(repo, "diff", "--quiet", tree, "--")  # the tracked files are the tree that was named
            with open(self.path, "rb") as f:
                old = json.load(f)
            if (old["tree"], old["files"]) == (tree, files) and 0 <= time.time() - old["began"] < RESUME_S:
                rows = {}
                for cid, (n, cpu, by) in old["passed"].items():
                    if not (type(n) is int and n > 0 and type(by) is list and all(type(w) is str for w in by)
                            and (cpu is None or len(cpu) in (2, 3) and all(type(x) in (int, float) for x in cpu))):
                        raise ValueError("an odd row")
                    rows[cid] = [None, n, [], cpu, False, by]  # a record's shape: _counted and the CPU gate read it
                self.rows, self.head["began"] = rows, old["began"]
        except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, subprocess.SubprocessError):
            pass

    def keep(self, rows):
        """rows() -> {class: row} of every pass that stands now. Written only while the tracked files are still the tree;
        a failure is said once a run, and costs a rerun, never the run."""
        try:
            _git(self.repo, "diff", "--quiet", self.head["tree"], "--")
            passed = {c: [r[1], r[3] if len(r) > 3 else None, _by_workers(r)] for c, r in rows().items()}
            data = json.dumps({**self.head, "passed": passed}).encode()
            _write_chunks(self.path, (data,), must=True)  # a hard stop of the machine must not leave an empty mark
        except Exception as e:
            if not self.said:
                self.said = True
                sys.stderr.write(f"run.py: the cut-run mark was not written (T-16033): {repr(e)[:200]}\n")

    def drop(self):
        with contextlib.suppress(OSError):
            os.remove(self.path)


def class_cpu(results, owner):
    """T-3757: {class: [CPU s, jobs]} of the classes whose every job ran green and reported its CPU."""
    got, bad, counts, missing = {}, set(), {}, set()
    for job, code, *_ in results:
        cid = owner(job)
        if code != 0 or job not in CPU:
            bad.add(cid)
        else:
            s, n = got.get(cid, (0.0, 0))
            got[cid] = (s + CPU[job], n + 1)
            if job in SPAWNS:
                counts[cid] = counts.get(cid, 0) + sum(SPAWNS[job].values())
            else:
                missing.add(cid)
    return {cid: [round(s, 2), n] + ([] if cid in missing else [counts[cid]])
            for cid, (s, n) in got.items() if cid not in bad}


def drop_cache(path):
    """T-3502: the cache found wrong: emptied at the next generation, so a run that read it before can't save it back."""
    with _cache_lock(path):
        _write_cache(path, load_cache(path, names=())[0] + 1, {}, {})


def drop_worker(path, name):
    """T-11385: every record whose green the worker `name` gave goes (it called a class green that is red here), whatever
    class it is of. The other records and the generation stay. Returns the classes that lost one."""
    with _cache_lock(path):
        try:
            gen, recs, head = _read_cache(path, None)
        except Exception:  # a missing or damaged cache holds no record to drop
            return []
        its = lambda r: any(w.partition(":")[0] == name for w in _by_workers(r))  # noqa: E731
        gone = sorted(c for c, rs in recs.items() if any(map(its, rs)))
        if gone:
            kept = {c: [r for r in rs if not its(r)] for c, rs in recs.items()}
            _write_cache(path, gen, {c: rs for c, rs in kept.items() if rs}, *_save_metadata(head, (), {}, {}))
    return gone


def drop_class(path, name):
    """T-9091: a red resampled class's records dropped alone: the other classes' records, their why and the generation
    stay (a whole drop bumps the generation so a save from before it is refused; this doesn't)."""
    with _cache_lock(path):
        gen, recs = load_cache(path)
        if name not in recs:
            return
        del recs[name]
        _write_cache(path, gen, recs, {c: w for c, w in load_why(path).items() if c != name})


EVENTS_KEEP = 500  # T-4274: the newest lines the events file keeps


def events_path(cache):
    return cache[:-len(".json")] + ".events.jsonl" if cache.endswith(".json") else cache + ".events.jsonl"


def _event_sample(load=None):
    at = int(time.time())
    if load is None:
        with contextlib.suppress(OSError):
            load = load_per_cpu()
    return at, round(float(load), 2) if load is not None else None


def _flake_probe(go, job, cid, cache, load=None):
    """Attribute an isolated recovery to the observed red, before the probe can change the host load."""
    sample = _event_sample(load)
    again = go(job)
    if cache and again[1] == 0:
        note_event(cache, "flake", cid, sample=sample)
    return again, "?" if sample[1] is None else f"{sample[1]:.1f}"


def note_event(cache, kind, cid, *, sample=None):
    """T-4274: one line in the cache's events file (the class, the time, the load per CPU) for a flake (a class the
    cache has green failed once and passed again) or a drop (it failed twice: the cache was emptied). A run's stderr
    is rarely kept, so until this nothing said how often the cache was lost, or to which class. Never fails a run."""
    path = events_path(cache)
    at, load = _event_sample() if sample is None else sample
    line = json.dumps({"at": at, "kind": kind, "class": cid, "load": load})
    with contextlib.suppress(OSError):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with _cache_lock(path):
            flags = os.O_RDWR | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
            with os.fdopen(os.open(path, flags, 0o600), "r+b") as f:
                # Keep existing rows as bytes. A corrupt byte or interrupted append must not cost a run its verdict.
                st = os.fstat(f.fileno())
                if not stat.S_ISREG(st.st_mode) or st.st_size > 1024 * 1024:
                    return
                raw = f.read()
                old = raw.splitlines()
                if len(old) >= EVENTS_KEEP:
                    f.seek(0)
                    f.truncate()
                    f.writelines(ln + b"\n" for ln in old[len(old) - EVENTS_KEEP + 1:])
                elif raw and not raw.endswith(b"\n"):
                    f.write(b"\n")
                f.write((line + "\n").encode("utf-8"))


NO_JOIN = "SAMPO_NO_JOIN"  # T-4267: =1 never joins a class another run is running, nor marks the ones this run runs
POLL = 0.2  # T-4267: how often a waiter reads the owner's marker
JOIN_MIN_S, JOIN_TIMES = 120, 3  # T-4267: a marker older than max(JOIN_MIN_S, JOIN_TIMES x the class's known time) is dead
FLUSH_S = 2  # T-4267: a finished class waits at most this long for the one read of the tree that vouches for its green
SWEEP_S = 3600  # T-4267: a finished or dead marker this old is no run's any more (a run takes only one made while it ran)
DEFERRED = "run.py: deferred to a run beside this one (T-4267)\n"  # the result of a job another run's class took


def proc_ticks(pid):
    """T-4267: the process's start time in clock ticks (/proc/PID/stat field 22), so a recycled pid is told from the
    process that made a marker; '' where there is no /proc or no such process."""
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rpartition(")")[2].split()[19]
    except (OSError, IndexError, ValueError):
        return ""


def pid_alive(pid, ticks):
    """T-4267: whether pid is the process that recorded ticks (its start time); without ticks, whether pid exists."""
    if not isinstance(pid, int) or pid <= 0:  # os.kill(0, 0) is a whole process group
        return False
    if ticks:
        return proc_ticks(pid) == ticks
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:  # not ours to signal: it exists
        return True
    return True


def read_marker(path):
    """T-4267: a marker's dict, None when there is none, {} when it can't be read (a dead one: markers are made whole)."""
    try:
        with open(path) as f:
            d = json.load(f)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


def joined_note(joined, own):
    """T-4406: the summary's join clause: which classes another run's green vouched for, and the tests of them this run
    itself asked for (own: class -> this run's count), not the other run's totals (joined: class -> its count)."""
    if not joined:
        return ""
    names = sorted(joined)
    shown = ", ".join(names[:3]) + (f", +{len(names) - 3} more" if len(names) > 3 else "")
    return (f"; joined {len(joined)} class{'es' if len(joined) != 1 else ''} from a run beside this one "
            f"({shown}: {sum(own.get(c, 0) for c in joined)} of this run's tests)")


def selection_digest(ids):
    """T-4446: the identity of the tests a run selected from one class (its test ids, sorted, hashed): a -k or a
    test name can pick part of a class, so two runs' greens for one class are the same result only for the same ids."""
    return hashlib.sha1("\n".join(sorted(ids)).encode("utf-8", "surrogateescape")).hexdigest()[:24]


def run_ok(failed, cpu_red, total, skip, joined, ended):
    """T-4446: the run record's ok: a run whose every class was joined (another run's green) is green too, as its exit
    code and its OK line say; nothing red and something ran, from the cache or the join."""
    return not failed and not cpu_red and bool(total or skip or joined) and not ended


class Joins:
    """T-4267 (part A of T-4266): two runs never run one test class on the same inputs at once. A class's inputs
    identity is the digest, on this tree, of the paths its newest cache record read (ident: class -> digest; a class
    never green has none and runs as before). The first run to start the class makes a marker for (class, digest) in
    the run-cache folder, shared by every worktree: its pid and start ticks, a time and a state (running, then green or
    red once every job of the class is in). A run that finds a marker held by a live owner defers the class (start()
    says no), runs its other classes, then wait()s: the owner's green is joined, not run; a red, dead or too-old owner,
    or no marker, means it runs the class itself.
    A join is a cache hit on a record made while this run ran, and held to the cache's rules (review): green is said
    only once the owner has read its tree again and what the class read is unchanged (flush(); a file edited mid-run
    makes it red: nobody else's), the marker carries the digest of what the class read (and the paths, when they are
    not its last record's) and the waiter takes it only when they read the same in its own tree, the whole class ran,
    and it finished after the waiter began (a plain full run takes no earlier result, so the cache is never asked);
    the owner's CPU sample comes with it (cpu), so a gate with a baseline compares a joined class too. A finished
    marker stays for the runs that were waiting; one a run left unfinished goes at its exit, and the next run sweeps
    what is older than SWEEP_S. Two waiters replacing one stale marker at once can both run the class: a duplicate,
    never a wrong result."""

    def __init__(self, cache, ident, value, owner, jobs, times, want=None, paths=None, read=None, fresh=None, t0=None,
                 ids=None):
        self.cache, self.ident, self.value, self.owner, self.times, self.want = cache, ident, value, owner, times, want
        self.ids = ids or {}  # T-4446: class -> selection_digest of the tests this run selected from it
        # paths: class -> what its newest record read (ident digests them); read(jobs): the sorted paths those jobs
        # read in this run, None when nothing recorded it (without read: the record's); fresh(): the tree's values
        # now, None when it can't be read (without fresh: nothing to read again)
        self.paths, self.read, self.fresh = paths or {}, read, fresh
        self.t0 = time.time() if t0 is None else t0
        self.dir = os.path.join(os.path.dirname(cache), "running")
        self.tag = os.path.basename(cache).partition(".")[0]
        self.jobs = {}
        for j in jobs:
            self.jobs.setdefault(owner(j), []).append(j)
        self.state, self.got, self.made = {}, {}, {}  # class -> mine/theirs/free; job -> result; class -> its marker
        self.pend, self.cpu, self.flusher = {}, {}, None  # class -> its green not yet vouched for; joined class -> CPU
        self.lock, self.flock = threading.Lock(), threading.Lock()
        self.me = {"pid": os.getpid(), "ticks": proc_ticks(os.getpid())}
        self._sweep()
        atexit.register(self.close)

    def path(self, c):
        return os.path.join(self.dir, f"{self.tag}.{hashlib.sha1(c.encode('utf-8', 'surrogateescape')).hexdigest()[:12]}."
                                      f"{self.ident[c][:24]}")

    def limit(self, c):
        return max(JOIN_MIN_S, JOIN_TIMES * self.times.get(c, 0))

    def _sweep(self):
        """Markers and claims' temp files older than SWEEP_S go, but a class a live run is still running."""
        with contextlib.suppress(OSError):
            for name in os.listdir(self.dir):
                q = os.path.join(self.dir, name)
                with contextlib.suppress(OSError):
                    if time.time() - os.lstat(q).st_mtime > SWEEP_S:
                        m = None if name.endswith(".new") else read_marker(q)
                        if not (m and m.get("state") == "running" and pid_alive(m.get("pid"), m.get("ticks"))):
                            os.unlink(q)

    def _live(self, m, c):
        """Whether the marker m is a run to wait for: running, its owner alive, younger than the class's limit."""
        at = m.get("at")
        return (m.get("state") == "running" and _finite(at) and 0 <= time.time() - at < self.limit(c)
                and pid_alive(m.get("pid"), m.get("ticks")))

    def _good(self, m, c):
        """The tests of a green marker this run may take, else None: finished since this run began, the whole class,
        and what the owner's class read reads the same in this tree."""
        n, read, done = m.get("n"), m.get("paths", self.paths.get(c, [])), m.get("done")
        if m.get("state") != "green" or not _finite(done) or not self.t0 <= done <= time.time():
            return None
        if not isinstance(n, int) or isinstance(n, bool) or not self._fit(c, n):
            return None
        if not isinstance(read, list) or not all(isinstance(p, str) for p in read) or not isinstance(m.get("sum"), str):
            return None
        if m.get("ids") != self.ids.get(c):  # T-4446: another selection of the class (same count, other tests)
            return None
        return n if digest(read, self.value) == m["sum"] else None

    def _claim(self, c):
        """'mine' (a marker made), 'theirs' (another's: running, or a green to take) or 'free' (no marker could be
        made: run anyway)."""
        path = self.path(c)
        mine = {**self.me, "at": time.time(), "state": "running"}
        temp = f"{path}.{os.getpid()}.new"  # the process's own: a name two shared let one publish the other's pid
        for _ in range(3):
            m = read_marker(path)
            if m is not None:
                if self._live(m, c) or self._good(m, c) is not None:
                    return "theirs"
                if read_marker(path) == m:  # the same stale one still: gone before the new one is made
                    with contextlib.suppress(OSError):
                        os.unlink(path)
            try:
                os.makedirs(self.dir, mode=0o700, exist_ok=True)
                _write_json(temp, mine)
                try:
                    os.link(temp, path)  # whole content or none, and never over another's marker
                finally:
                    with contextlib.suppress(OSError):
                        os.unlink(temp)
            except FileExistsError:
                continue
            except OSError:
                return "free"
            self.made[c] = mine
            return "mine"
        return "free"

    def start(self, job):
        """Whether to run this job: False when its class is another run's, which is deferred to wait()."""
        c = self.owner(job)
        with self.lock:
            if c not in self.state:
                self.state[c] = self._claim(c) if c in self.ident and c in self.jobs else "free"
            return self.state[c] != "theirs"

    def deferred(self):
        with self.lock:
            return {c for c, s in self.state.items() if s == "theirs"}

    def _say(self, c, state, **more):
        self.made[c] = {**self.made[c], "state": state, "done": time.time(), **more}
        _write_json(self.path(c), self.made[c])

    def done(self, res):
        """A job's result: once every job of a class this run owns is in, its marker says red at once (a failure, a
        skip, or nothing recorded what it read), or green after the next flush()."""
        c = self.owner(res[0])
        with self.lock:
            self.got[res[0]] = res
            if self.state.get(c) != "mine" or c not in self.made or not all(j in self.got for j in self.jobs[c]):
                return
            rs = [self.got[j] for j in self.jobs[c]]
        green = all(r[1] == 0 and not re.search(r"\b(?:skipped|expected failures)=\d", r[2]) for r in rs)
        read = None if not green else list(self.paths.get(c, [])) if self.read is None else self.read(self.jobs[c])
        with self.lock:
            if read is None:
                reason = ("untracked_inputs" if green else "nonzero" if any(r[1] != 0 for r in rs)
                          else "skip_or_expected_failure")
                self._say(c, "red", reason=reason)
                return
            cpu = class_cpu(rs, self.owner).get(c)
            self.pend[c] = {"n": sum(r[3] for r in rs), "read": read, "ids": self.ids.get(c),
                            **({"cpu": cpu} if cpu else {})}
            later = self.fresh is not None and self.flusher is None
            if later:
                self.flusher = threading.Thread(target=self._later, daemon=True)
                self.flusher.start()
        if self.fresh is None:
            self.flush()

    def _later(self):
        time.sleep(FLUSH_S)
        with self.lock:
            self.flusher = None  # a class finished from here on starts the next
        self.flush()

    def flush(self):
        """Say green for the finished classes waiting for it: one read of the tree now vouches for all of them. A
        class one of whose paths reads otherwise now than at the start (it ran the old code or the new), or a tree
        that can't be read, is red: this run's result, nobody else's."""
        with self.flock:
            with self.lock:
                pend, self.pend = self.pend, {}
            if not pend:
                return
            now = self.fresh() if self.fresh else self.value
            for c, d in pend.items():
                total = digest(d["read"], self.value)
                same = now is not None and (now is self.value or digest(d["read"], now) == total)
                with self.lock:
                    if c not in self.made:  # closed meanwhile
                        continue
                    if same:
                        self._say(c, "green", n=d["n"], sum=total, ids=d["ids"], **({"cpu": d["cpu"]} if "cpu" in d else {}),
                                  **({} if d["read"] == self.paths.get(c, []) else {"paths": d["read"]}))
                    else:
                        self._say(c, "red", reason="unconfirmed_inputs")

    def _fit(self, c, n):
        return self.want is None or self.want.get(c) == n  # a run that ran part of the class is not the class's result

    def take(self, classes):
        """These deferred classes are this run's to run after all (a joined one over its CPU margin), unmarked."""
        with self.lock:
            for c in classes:
                self.state[c] = "free"

    def wait(self, end):
        """Wait (at most until the epoch end) for every deferred class: {class: tests} of those joined, the owner's
        green result taken (its CPU sample in self.cpu). A class not joined (a red, dead or old owner, no marker, a
        green that reads otherwise here, the deadline) is this run's to run: start() now says yes."""
        pend, joined = sorted(self.deferred()), {}
        if pend:
            sys.stderr.write(f"run.py: joining {len(pend)} class(es) a run beside this one is running: "
                             f"{', '.join(pend[:3])}{', ...' if len(pend) > 3 else ''}\n")
            sys.stderr.flush()
        while pend:
            late = time.time() >= end - 1 or bool(ENDED)  # T-4399: ended from outside: nothing more is waited for
            for c in list(pend):
                m = read_marker(self.path(c))
                if m and self._live(m, c) and not late:
                    continue  # still running
                n = self._good(m, c) if m else None
                if n is not None:
                    joined[c] = n
                    if m.get("cpu") is not None:
                        self.cpu[c] = m["cpu"]
                else:  # runs it: marks it if it can, unmarked at the deadline
                    with self.lock:
                        self.state[c] = "free" if late else self._claim(c)
                        if self.state[c] == "theirs":  # another waiter took it meanwhile, or its green came in
                            continue
                pend.remove(c)
            if pend:
                time.sleep(POLL)
        return joined

    def close(self):
        """Say what is still to say, then remove the markers of the classes this process never finished (idempotent;
        a marker another run replaced is not touched). A finished one stays for the runs waiting on it."""
        self.flush()
        with self.lock:
            for c, mine in list(self.made.items()):
                m = read_marker(self.path(c)) if mine.get("state") == "running" else None
                if m is not None and m.get("state") == "running" and m.get("pid") == mine["pid"] \
                        and m.get("ticks") == mine["ticks"]:
                    with contextlib.suppress(OSError):
                        os.unlink(self.path(c))
                del self.made[c]


def _git(cwd, *args, data=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}  # a hook's GIT_DIR would hash another tree
    return subprocess.run(["git", "-C", cwd, *args], input=data, capture_output=True, text=True, errors="surrogateescape", env=env, timeout=60,
                          check=True).stdout


TREE_WHY = {}  # T-14174: why the last tree() call gave None, when it is more than "not in a git repository"


def tree():
    """T-3502: (repo root, {path: "mode blob"}, the repo's shared git folder) of the files as they are on disk: the
    index's, a modified or untracked file hashed again; GIT_STATE: HEAD and the tags, hashed. None outside git. T-3593: the cache is the git folder's,
    so every worktree of the repo (a lane's, a train's scratch tree) reads and adds to one. T-3691: "\\0HEAD" HEAD's
    commit, "\\0ref:HEAD" its branch's full name, "\\0ref:refs/remotes/X/HEAD" a remote's default branch (both with
    the tags' and remote branches' names)."""
    TREE_WHY.clear()
    try:
        repo = _git(HERE, "rev-parse", "--show-toplevel").strip()
        common = os.path.realpath(os.path.join(repo, _git(repo, "rev-parse", "--git-common-dir").strip()))
        blobs = {}
        for ln in _git(repo, "ls-files", "-s", "-z").split("\0"):
            if ln:
                meta, path = ln.split("\t", 1)
                blobs[path] = " ".join(meta.split()[:2])  # mode and blob: a chmod -x is a change (review)
        dirty = _git(repo, "ls-files", "-z", "-m", "-o", "--exclude-standard").split("\0")
        dirty = list(dict.fromkeys(f for f in dirty if f))
        for f in dirty:
            blobs.pop(f, None)  # deleted ones stay out
        live = [f for f in dirty if os.path.isfile(os.path.join(repo, f))]
        if any("\n" in f for f in live):
            TREE_WHY["v"] = "a dirty file's name has a newline"  # T-14174: said by --reruns and --known-red, not a no-repo
            return None  # hash-object reads a path a line
        if live:
            hashed = _git(repo, "hash-object", "--stdin-paths", data="\n".join(live) + "\n").split()
            blobs.update((f, f"{'100755' if os.stat(os.path.join(repo, f)).st_mode & 0o100 else '100644'} {b}")
                         for f, b in zip(live, hashed))
        try:  # what git itself says (log, describe, rev-parse) to a class that ran git on the repo: HEAD and the tags,
            head = _git(repo, "rev-parse", "HEAD", "--symbolic-full-name", "HEAD")  # not every ref: a lane's commit
        except subprocess.CalledProcessError:  # no commit yet                       moves one, review
            head = ""
        rows = [ln.split(" ", 2) for ln in _git(repo, "for-each-ref", "--format=%(symref) %(objectname) %(refname)",
                                                "refs/tags", "refs/remotes").splitlines() if ln]
        tags = "".join(f"{o} {r}\n" for _, o, r in rows if r.startswith("refs/tags/"))
        blobs[GIT_STATE] = hashlib.sha1((head + tags).encode()).hexdigest()
        # T-3691: a short ref name's ambiguity (abbrev-ref, --short) rides on these names: the mark (not refs/heads,
        # which every lane adds to)
        mark = hashlib.sha1("".join(r + "\n" for _, _, r in rows).encode()).hexdigest()[:12]
        h = head.split("\n")
        blobs["\0HEAD"] = h[0] if head else ""
        blobs["\0ref:HEAD"] = f"{h[1]} {mark}" if head else os.urandom(8).hex()  # unborn: abbrev-ref fails, rerun
        blobs.update(("\0ref:" + r, f"{s} {mark}") for s, _, r in rows
                     if r.startswith("refs/remotes/") and r.endswith("/HEAD"))
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None
    return repo, blobs, common


def _roots(repo):
    """The repo's folder as git names it, resolved, and as this run.py reaches it, each ending in a separator."""
    # The runner may surround a nested checkout. Strip the most specific prefix first.
    roots = {os.path.join(r, "") for r in (repo, os.path.realpath(repo), os.path.dirname(os.path.dirname(HERE)))}
    return sorted(roots, key=lambda path: (-len(path), path))


def cover_python(cache=None):
    """T-3593: a venv whose python loads runcover.py (through a .pth) in every Python started with it, so each process
    records the repo files it reads; that python, or None where it can't be made (not POSIX, no runcover.py beside
    run.py, a python that doesn't start). One per interpreter and runcover.py under the runner's cache root.
    `cache` names another root: a class on a worker keeps its copy in its own folder there (COVER_BOOT).
    A nested fixture keeps its own copy in scratch. Sandboxed runs skip this interpreter since they hide /tmp.
    Install by rename so other runs see it whole. Prune copies unused for PRUNE_S."""
    src = os.path.join(HERE, "runcover.py")
    if os.name != "posix" or not os.path.isfile(src):
        return None
    real = os.path.realpath(sys.executable)
    own = [p for p in site.getsitepackages() + ([site.getusersitepackages()] if site.ENABLE_USER_SITE else [])
           if os.path.isdir(p)]  # run.py's own packages (a venv's) stay importable
    with open(src, "rb") as f:
        key = hashlib.sha1(f"{real}\0{sys.version}\0{own}\0python python3\0".encode() + f.read()).hexdigest()[:16]
    top = os.path.join(cache or _runner_cache_base(), "sampo", "run-py")
    d = os.path.join(top, key)
    py = os.path.join(d, "bin", "python3")
    try:
        if not os.path.exists(py):
            os.makedirs(top, exist_ok=True)
            new = tempfile.mkdtemp(dir=top, prefix=".new-")
            try:
                lib = os.path.join(new, os.path.relpath(site.getsitepackages([d])[0], d))
                os.makedirs(lib)
                os.mkdir(os.path.join(new, "bin"))
                for name in ("python", "python3"):  # first on a class's PATH: `python3 x.py`, fm's #! line record too
                    os.symlink(real, os.path.join(new, "bin", name))
                with open(os.path.join(new, "pyvenv.cfg"), "w") as f:
                    f.write(f"home = {os.path.dirname(real)}\ninclude-system-site-packages = true\n")
                shutil.copy(src, lib)
                with open(os.path.join(lib, "runcover.pth"), "w") as f:
                    f.write("".join(p + "\n" for p in own) + f"import runcover; runcover.setup({py!r})\n")
                subprocess.run([os.path.join(new, "bin", "python3"), "-c", "import runcover, sys; sys.exit(not runcover.PY)"],
                               check=True, timeout=120, capture_output=True)
                with contextlib.suppress(OSError):  # a run beside this one's won: the same venv
                    os.rename(new, d)
            finally:
                shutil.rmtree(new, ignore_errors=True)  # gone once renamed
        os.utime(d)  # in use: the pruning below keeps it
        for name in os.listdir(top):
            if name != key and time.time() - os.lstat(os.path.join(top, name)).st_mtime > PRUNE_S:
                shutil.rmtree(os.path.join(top, name), ignore_errors=True)
    except (OSError, IndexError, subprocess.SubprocessError):
        return None
    return py if os.path.exists(py) else None


def _in_temp(path, roots):
    """T-5484: whether a path is a scratch repo a test built in its own temp folder: under a fmtest-<pid>- folder (the
    class child's TMPDIR, made directly in the temp folder). Never when the temp folder is '/' or holds a repo root:
    then no folder of it is one the test made, and a HEAD there may be the tree's."""
    tmp = os.path.join(os.path.realpath(tempfile.gettempdir()), "")
    if tmp == os.sep or any(r.startswith(tmp) for r in roots):
        return False
    p = os.path.join(os.path.realpath(path), "")
    if not p.startswith(tmp):
        return False

    def fmtest(name):  # the name tmp.mkdtemp gives a class child's folder: TMP_PREFIX, its run.py's pid, a dash
        return name.startswith(TMP_PREFIX) and name[len(TMP_PREFIX):].split("-", 1)[0].isdigit()
    # the class child's own folder is the temp root; the run.py parent's view has it as a folder of the temp root
    return fmtest(os.path.basename(tmp.rstrip(os.sep))) or fmtest(p[len(tmp):].split(os.sep, 1)[0])


RAN = "\0ran:"  # T-3939: "\0ran:x.py::f" in a record: the class ran f of a file it also read whole. No blob is named so:
# its value never changes, so it says nothing of the inputs. map.ran_tests reads it to tell who ran an edited function


def covered(text, repo, blobs, ran=None, away=False):
    """T-3593: the paths a class's recorded lines name, relative to the repo: its files (a module's source for its
    .pyc), its listed folders ('x/', './' the root), '*' for the whole tree. A file on disk that git doesn't see
    (ignored, or under .git/) and Sampo's task state are left out; a missing one stays, so creating it reruns.
    Accepted gaps (the 1-in-10 rerun is their backstop): the import system's own folder listings, so a new module
    shadowing one later on sys.path goes unseen, and where an in-repo symlink points.
    T-3603: a module it ran is 'x.py::' (the file less its functions' bodies), a function it ran 'x.py::QUALNAME' and
    its module's 'x.py::'; a lambda's, a generator expression's or an annotation's outside any function counts as the
    module's. A file it read whole stands for its parts; a .py it only stat'ed (T-5586) is its 'x.py::' too.
    A function body edit alone leaves this stat-only dependency unchanged, even if the class used the file's
    size or mtime. The 1-in-10 resample on ordinary cached runs helps catch that gap, logged line numbers and
    code read through f.__code__. A traceback reads the file and therefore tracks the whole file.
    `away` (T-11385): the class ran on a worker, whose copy holds no file git ignores and no task state: one it opened
    that is here is a question whether it is there ('?x'), and _met_all's answer is no."""
    roots, out = _roots(repo), set()
    for ln in text.splitlines():
        kind, _, p = ln.partition(" ")
        if kind in ("*", "g"):  # a child it couldn't follow; "g": that child was git on the repo
            out.add("*" if kind == "*" else GIT_STATE)
            continue
        if kind in ("r", "h"):  # T-3691: git on a repo read a ref or a path at HEAD: this tree's, else unbounded
            top, _, name = p.partition("\0")
            if os.path.join(top, "") in roots:
                out.add(("\0ref:" + name) if kind == "r" else "\0HEAD" + (":" + name if name else ""))
            elif not _in_temp(top, roots):
                # T-5484: a scratch repo the test built in the temp folder reads nothing of the tree.
                out.update(("*", GIT_STATE))
            continue
        qual = None
        if kind == "c":
            p, _, qual = p.rpartition(" ")
            qual = "" if qual.rsplit(".", 1)[-1].startswith("<") else qual  # no def names it: the module's code
        root = next((r for r in roots if (p + os.sep).startswith(r)), None)
        if root is None or kind not in ("f", "d", "s", "m", "c"):
            continue
        rel = p[len(root):].replace(os.sep, "/")
        if away and (rel + "/").startswith(".sampo/"):
            out.add("?" + rel)
            continue
        if kind == "s":  # stat, exists, access: a file's content and mode, else whether it is there (review)
            if rel and not rel.startswith(".sampo/"):
                # T-5586: a stat tracks mode and module-level code. A change confined to a function body
                # invalidates the records of callers and whole-file readers. See the stat gap above.
                out.add(rel + "::" if rel in blobs and rel.endswith(".py") else rel if rel in blobs else "?" + rel)
            continue
        if kind == "d":
            if not (rel + "/").startswith(".sampo/"):
                out.add(rel.rstrip("/") + "/" if rel else "./")
            continue
        if "__pycache__/" in rel and rel.endswith(".pyc"):
            with contextlib.suppress(ValueError):
                rel = importlib.util.source_from_cache(rel)
        if rel and not rel.startswith(".sampo/") and (rel in blobs or not os.path.lexists(os.path.join(repo, rel))):
            out.update([rel] if kind == "f" else [rel + "::", rel + "::" + qual] if qual else [rel + "::"])
        elif away and rel and not rel.startswith(".sampo/"):
            out.add("?" + rel)
    kept = {p for p in out if p in blobs or "::" not in p or p.rpartition("::")[0] not in out}  # a part of a whole one
    if ran is not None:
        ran.update(RAN + p for p in out - kept)
    return kept


SHARED_SEEDS = ("child_env", "digest", "red_inputs", "run_paths", "values", "whole_green", "_owner_of",
                "UnitMemo.__init__", "UnitMemo._bucket", "UnitMemo.lookup", "UnitMemo.remember", "UnitMemo.save",
                "Joins._good", "add_part", "_take_reads", "_rebase_page", "_met_all", "_counted")  # T-5093: record and judge code; T-11534: a class's judging method by its qualname;
# T-14229: the part a class is judged by is added here, by the one def the judging and the scheduling both read
_SHARED = {}  # T-5093: run.py's blob sha -> the names of its defs shared() counts


def _owner_of(parts):
    """T-5093: a job's class: the job itself when its class is split (a split class's job is one test), else the name
    before its last dot. whole_green and red_inputs judge a class's jobs through it, so shared() counts this def."""
    return lambda j: j if j in parts else j.rsplit(".", 1)[0]


def _shared_defs(repo, rel, blob):
    """T-5093: the names of run.py's own top-level defs every class's record counts: the seeds and the defs they call,
    transitively (by name, from this run.py's bytes, verified against the blob as _units does). The bootstrap and
    child_env are in the module part of run.py (BOOT is a constant there) and in child_env's closure. None when the
    bytes can't be had: shared() then counts run.py whole, which over-counts (reruns classes) and never under-counts."""
    mode, _, sha = blob.partition(" ")
    if mode not in ("100644", "100755"):  # a symlink (120000) or a submodule: its bytes are not run.py's defs
        return None
    if sha not in _SHARED:
        data = _blob_bytes(repo, rel, sha)
        if data is None:
            return None
        try:
            tree = ast.parse(data.decode("utf-8", "surrogateescape"))
        except (SyntaxError, ValueError):  # conflict markers, a null byte, a symlink's link text: run.py counts whole
            return None
        defs = {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        # T-11534: a method a counted def calls on self (self._good) is the class's own code: its qualname, by the
        # method's bare name in any top-level class (an over-count at worst, never an under-count)
        methods, quals = {}, {}
        for c in tree.body:
            if isinstance(c, ast.ClassDef):
                for m in c.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        methods.setdefault(m.name, []).append((f"{c.name}.{m.name}", m))
                        quals[f"{c.name}.{m.name}"] = m
        todo, out, seen = [("def", s) for s in SHARED_SEEDS], set(), set()
        while todo:
            kind, name = todo.pop()
            if (kind, name) in seen:
                continue
            seen.add((kind, name))
            if kind == "def":  # a seed: a top-level def, or a class's method by its qualname ("Joins._good")
                found = [(name, defs[name])] if name in defs else [(name, quals[name])] if name in quals else []
            else:
                found = methods.get(name, [])
            for qual, node in found:
                out.add(qual)
                todo += [("def", n.id) for n in ast.walk(node) if isinstance(n, ast.Name)]
                todo += [("self", n.attr) for n in ast.walk(node) if isinstance(n, ast.Attribute)
                         and isinstance(n.value, ast.Name) and n.value.id == "self"]
        _SHARED[sha] = out
    return _SHARED[sha]


def shared(repo, blobs):
    """T-3593, T-5093: what every class depends on, as the units a record holds. runcover.py whole (the recorder runs
    from the venv copy and records none of its own functions); forkcli.py whole (its server's worker runs a class's fm
    calls in processes no class record sees); run.py's module part (BOOT, the constants) and the defs its bootstrap,
    child_env and its record-reading and judging code call, and the methods those call on self (_shared_defs).
    Scheduling, slot, join and report code and the other scripts beside run.py (bench_*.py, perf_bench.py,
    speed_promises.py) count only through the lines a class's processes recorded; helpers.py, killguard.py and
    cachecost.py too, by the functions they ran."""
    rel = os.path.relpath(os.path.realpath(HERE), os.path.realpath(repo)).replace(os.sep, "/")
    out = {rel + "/" + f for f in ("runcover.py", "forkcli.py", "spawncount.py") if rel + "/" + f in blobs}
    run = rel + "/run.py"
    if run in blobs:
        defs = _shared_defs(repo, run, blobs[run])
        if defs is None:
            out.add(run)  # the file whole: its bytes are unknown here
        else:
            out.add(run + "::")
            out.update(run + "::" + n for n in defs)
    # T-6430: override_prefixes() reads core.py's TEST_OVERRIDES from its text, so no class records that line: its module
    # part is every class's, and an edit to the list reruns them all (a function's body in core.py is still its callers' only)
    core = os.path.normpath(os.path.join(rel, "..", "lib", "sampo", "core.py")).replace(os.sep, "/")
    if core in blobs:
        out.add(core + "::")
    return out


def _yields(body):
    """Whether a function's own code (not a function or class inside it, whose defaults and bases are its) yields."""
    todo = list(body)
    while todo:
        n = todo.pop()
        if isinstance(n, (ast.Yield, ast.YieldFrom)):
            return True
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            todo.extend(c for name, v in ast.iter_fields(n) if name != "body"
                        for c in (v if isinstance(v, list) else [v]) if isinstance(c, ast.AST))
        else:
            todo.extend(ast.iter_child_nodes(n))
    return False


_BY_NAME = ("globals", "dir", "vars", "locals")  # T-5499: what reads a module's names without writing them
_BY_UNITTEST = ("setUpModule", "tearDownModule", "load_tests")  # T-5499: unittest looks these up on a module by name


def _notes(fn):
    """T-5499: a def's annotations (its arguments' and its return), which run at import before Python 3.14."""
    a = fn.args
    return [x.annotation for x in a.posonlyargs + a.args + a.kwonlyargs + [a.vararg, a.kwarg] if x and x.annotation] \
        + ([fn.returns] if fn.returns else [])


def _own(tree):
    """T-5499: the module-level defs that are only a name and a signature: ({id(def)}), the rest of the module not
    able to tell which def it is. A def with no decorator, constant defaults (a number, string, None, True, a minus
    sign before one), constant annotations (any, with `from __future__ import annotations`), a name bound nowhere
    else in the module (an import, an assignment, a second def, a global statement, a builtin, a dunder like
    __getattr__, setUpModule, tearDownModule or load_tests, which unittest finds by name) and no use at import time
    (a default, a decorator, a class body, module code: a use inside any function, or in the body of
    `if __name__ == "__main__":`, is a call that runs the def, so its caller's record holds it; its else branch and
    other tests run at import). A module that reads its own names (globals(), dir(), vars(), locals()) or imports
    `*` has none."""
    # Only undecorated top-level functions can qualify. Test modules often define only classes.
    if not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.decorator_list for n in tree.body):
        return set()
    binds, loads = [], set()
    todo = [(n, True, False) for n in tree.body]  # a node, whether it binds a module name, whether its loads count
    while todo:
        n, bind, quiet = todo.pop()
        kids = []
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bind and binds.append(n.name)
            kids += n.decorator_list
            if isinstance(n, ast.ClassDef):
                kids += n.bases + [k.value for k in n.keywords]
                todo.extend((c, False, quiet) for c in n.body)  # a name a class binds is the class's
            else:
                kids += n.args.defaults + [d for d in n.args.kw_defaults if d] + _notes(n)
        elif isinstance(n, ast.Lambda):
            kids += n.args.defaults + [d for d in n.args.kw_defaults if d]
        else:
            if isinstance(n, ast.Name):
                if isinstance(n.ctx, ast.Load):
                    quiet or loads.add(n.id)
                elif bind:
                    binds.append(n.id)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                if any(a.name == "*" for a in n.names):
                    return set()
                bind and binds.extend((a.asname or a.name).split(".")[0] for a in n.names)
            elif isinstance(n, ast.ExceptHandler):
                bind and n.name and binds.append(n.name)
            elif isinstance(n, (ast.MatchAs, ast.MatchStar)):
                bind and n.name and binds.append(n.name)
            elif isinstance(n, ast.MatchMapping):
                bind and n.rest and binds.append(n.rest)
            if (isinstance(n, ast.If) and isinstance(n.test, ast.Compare) and isinstance(n.test.left, ast.Name)
                    and n.test.left.id == "__name__" and [type(o) for o in n.test.ops] == [ast.Eq]
                    and [getattr(c, "value", 0) for c in n.test.comparators] == ["__main__"]):
                todo.extend((c, bind, True) for c in n.body)  # `if __name__ == "__main__":` runs as a script: only its body
                kids += [n.test] + n.orelse
            else:
                kids += ast.iter_child_nodes(n)
        todo.extend((k, bind, quiet) for k in kids)
    of_other = set()  # dir(x), vars(x): not the module's (ast.walk gives a call before its func)
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("dir", "vars") and (n.args or n.keywords):
            of_other.add(id(n.func))
        elif isinstance(n, ast.Name) and n.id in _BY_NAME and id(n) not in of_other:
            return set()
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            binds.extend(n.names)
        elif isinstance(n, ast.NamedExpr) and isinstance(n.target, ast.Name):
            binds.append(n.target.id)
    const = lambda d: isinstance(d, ast.Constant) or (isinstance(d, ast.UnaryOp) and isinstance(d.operand, ast.Constant))  # noqa: E731
    lazy = any(isinstance(n, ast.ImportFrom) and n.module == "__future__" and any(a.name == "annotations" for a in n.names)
               for n in tree.body)  # no annotation runs at import
    return {id(n) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.decorator_list
            and all(const(d) for d in n.args.defaults + [d for d in n.args.kw_defaults if d])
            and (lazy or all(isinstance(a, ast.Constant) for a in _notes(n)))
            and binds.count(n.name) == 1 and n.name not in loads and not hasattr(builtins, n.name)
            and n.name not in _BY_UNITTEST and not (n.name.startswith("__") and n.name.endswith("__"))}


def _sha1(s):
    return hashlib.sha1(s.encode("utf-8", "surrogateescape")).hexdigest()


def _verb_units(tree):
    """T-5098: a module-level `_build_parser` split per verb: {"_build_parser@VERB": hash}. A statement that is
    `x = add("VERB", ...)` (or a bare call) starts VERB's part; the statements before the first one are every
    verb's, as are those that register verbs some other way (a loop over a table: a verb it names is no part of its own,
    so `_build_parser@` holds the builder's shared statements, which a verb not split out (`_build_parser@x`) takes).
    A local helper that calls add() (t = tadd("plan")) registers the verb it names; one that only adds subcommands to the
    current verb's parser (cli's tadd) is the current verb's part, as before."""
    out = {}
    for fn in tree.body:
        if not (isinstance(fn, ast.FunctionDef) and fn.name == "_build_parser"):
            continue
        label, verb, owners = [], None, {}  # owners: the verb whose parser each name holds (its add()'s target, then what its statements bind); a bare add binds none
        defs = {f.name for f in fn.body if isinstance(f, ast.FunctionDef)}  # a local helper may register a verb: t = tadd("plan")
        # the helpers that call add() register the verb they name; the others (cli's tadd: tsp.add_parser) add subcommands to the current verb's parser
        adds = {f.name for f in fn.body if isinstance(f, ast.FunctionDef) and any(
            isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "add" for n in ast.walk(f))}
        for s in fn.body:
            calls = [] if isinstance(s, ast.FunctionDef) else [
                n for n in ast.walk(s) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "add"]
            if calls:
                direct = isinstance(s, (ast.Expr, ast.Assign)) and s.value is calls[0] and len(calls) == 1
                arg = calls[0].args[0] if direct and calls[0].args else None
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    verb = arg.value
                    label.append(verb)
                    out.setdefault(f"{fn.name}@{verb}", "")
                    if isinstance(s, ast.Assign):
                        owners.update({t.id: verb for t in s.targets if isinstance(t, ast.Name)})
                    continue
                label.append("")  # a registration by name (a loop): every verb's
                verb = ""  # and the statements that follow use its parser, no one verb's
                owners.clear()
            else:  # a statement that uses no verb's parser (an import, a table a loop reads) may be read by any verb's code
                names = {n.id for n in ast.walk(s) if isinstance(n, ast.Name)}
                registers = (isinstance(s, (ast.Expr, ast.Assign)) and isinstance(s.value, ast.Call)
                             and isinstance(s.value.func, ast.Name) and s.value.func.id in defs
                             and bool(s.value.args) and isinstance(s.value.args[0], ast.Constant))
                owned = {owners[n] for n in names if n in owners}  # the verbs whose parsers this statement uses
                if verb is None:
                    label.append(None)
                elif verb:  # a verb's: it registers on the current verb's parser, or uses one verb's parser (s, tsp, t, ...)
                    who = verb if registers else (next(iter(owned)) if len(owned) == 1 else "")
                    if registers and s.value.func.id in adds:  # a helper that calls add() registers the verb it names (t = tadd("plan")): its part, even with no direct add
                        who = s.value.args[0].value
                        out.setdefault(f"{fn.name}@{who}", "")
                    label.append(who)
                    if isinstance(s, ast.Assign):  # what it binds is that verb's parser now (none when shared)
                        for t in s.targets:
                            if isinstance(t, ast.Name):
                                if who:
                                    owners[t.id] = who
                                else:
                                    owners.pop(t.id, None)
                else:
                    label.append("")
        # T-14174: a statement that binds a name a later verb's statement reads is every verb's: the reader's segment holds
        # only the reading statement, so a change to the binding would reach the reader's digest through no one else. A
        # name bound again (each verb's own s = add(...)) is read from its newest binding, so the look ends there.
        targets = [{t.id for t in s.targets if isinstance(t, ast.Name)} if isinstance(s, ast.Assign) else set()
                   for s in fn.body]
        reads = [{n.id for n in ast.walk(s) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
                 | {n.target.id for n in ast.walk(s) if isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name)}
                 for s in fn.body]
        for i, bound in enumerate(targets):
            if not label[i]:
                continue
            for j in range(i + 1, len(fn.body)):
                if not bound:
                    break
                if label[j] != label[i] and bound & reads[j]:
                    label[i] = ""
                    break
                bound = bound - targets[j]
        dumps = [ast.dump(s) for s in fn.body]
        for name in [k for k in out if k.startswith(fn.name + "@")]:
            verb = name[len(fn.name) + 1:]
            out[name] = _sha1("\n".join(d for d, lb in zip(dumps, label) if lb in (None, "", verb)))
        out[f"{fn.name}@"] = _sha1("\n".join(d for d, lb in zip(dumps, label) if lb in (None, "")))
    return out


def units(data):
    """T-3603: a Python source's parts, ({function qualname: its hash}, the rest's hash), None when it doesn't
    parse. A function's body with its docstring (no code here reads a __doc__ it didn't call) and the functions and
    classes in it ("f.<locals>.g" is f's); the rest is the file with each body cut to whether it yields (a generator
    never started ran none of its body: turning one into a function reruns every class that ran its module). Neither
    holds line numbers or comments. A qualname defined twice (an if/else) is one part of both bodies.
    T-5098: a module-level `_build_parser` is no one function's part: it is split per verb (_verb_units: `_build_parser@VERB`
    for each verb, `_build_parser@` for the rest).
    T-5499: a module-level def that is only its name and signature (_own()) is no part of the rest: its part holds its
    signature too, so adding, removing or re-signing one moves its own part and no class that ran the module reruns
    for it; the rest keeps a note of each such def that yields. A method stays in its class's part of the rest.
    Accepted gaps (the 1-in-10 rerun is their backstop): a class that imported a name without calling it isn't rerun
    when it goes, nor one that lists it in `__all__` and is star-imported by another module, nor one that
    mock.patch("mod.g")es a g it never ran."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # an invalid escape's SyntaxWarning is the module's business
            tree = ast.parse(data)
    except Exception:  # not Python: a syntax error, a null byte, too deep
        return None
    funcs, own = _verb_units(tree), _own(tree)  # T-5098: before walk() cuts the builders' bodies

    def walk(body, prefix):
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                b, name = node.body, prefix + node.name
                head = (f"{type(node).__name__} {ast.dump(node.args)} {ast.dump(node.returns) if node.returns else ''} "
                        f"{[ast.dump(t) for t in getattr(node, 'type_params', ())]}" if id(node) in own else "")
                body_dump = "\n".join(ast.dump(s) for s in b)
                funcs[name] = funcs.get(name, "") + "\0" + head + body_dump
                # Both Yield and YieldFrom appear by node name in the dump we already need.
                # A string or nested generator can match too, so still check its scope.
                node.body = [ast.Expr(ast.Constant("Yield" in body_dump and _yields(b)))]
            elif isinstance(node, ast.ClassDef):
                walk(node.body, prefix + node.name + ".")
            else:  # if, for, while, with, try, match: a def in them is the module's (or class's)
                for field in ("body", "orelse", "finalbody"):
                    walk(getattr(node, field, None) or [], prefix)
                for sub in (getattr(node, "handlers", None) or []) + (getattr(node, "cases", None) or []):
                    walk(sub.body, prefix)
    walk(tree.body, "")
    tree.body = [ast.Expr(ast.Constant("yields " + n.name)) if id(n) in own and n.body[0].value.value else n
                 for n in tree.body if id(n) not in own or n.body[0].value.value]  # a stub: whether the def yields
    return {q: _sha1(s) for q, s in funcs.items()}, _sha1(ast.dump(tree))


_UNITS = {}  # T-3603: blob -> units() of its bytes, for every values() of this run


def _blob_bytes(repo, rel, sha):
    """A tree file's bytes at blob sha: from disk when they are that blob's, else from git; None if neither gives them."""
    data = None
    with contextlib.suppress(OSError):
        with open(os.path.join(repo, rel), "rb") as f:
            data = f.read()
    if data is None or hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != sha:
        data = None
        with contextlib.suppress(OSError, subprocess.SubprocessError):
            data = subprocess.run(["git", "-C", repo, "cat-file", "blob", sha], capture_output=True, timeout=60,
                                  check=True, env={k: v for k, v in os.environ.items()
                                                   if not k.startswith("GIT_")}).stdout
    return data


class UnitMemo:
    """Parsed function hashes for the next run of this repo. No source bytes or verdicts.
    Key the file by runner, interpreter and cache generation, each entry by the bytes
    _blob_bytes actually returned. Concurrent replacements can only lose work.
    The checksum detects damage within the same trust boundary as the green records."""
    LIMIT = 16 << 20

    def __init__(self, path, gen):
        self.path = path
        self.stamp = f"{RUNNER_SUM}\0{sys.version}\0{gen}\0".encode()
        self.rows, self.changed = {}, set()
        # The control primes this cache. A reversal's temporary blobs are
        # immediately discarded, so don't rewrite the index for each hunk.
        self.enabled = all(hasattr(os, n) for n in ("O_NOFOLLOW", "O_NONBLOCK", "geteuid"))
        self.read_only = self.enabled and _env("FM_RUN_STOP_ON_RED") == "1"

    def _bucket(self, part):
        # One file per leading hex digit. Load only requested parts, and rewrite
        # at most one sixteenth of the original size limit for a single new blob.
        if part in self.rows:
            return self.rows[part]
        rows = {}
        try:
            fd = os.open(f"{self.path}.{part}", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as f:
                st = os.fstat(fd)
                limit = self.LIMIT // 16
                if stat.S_ISREG(st.st_mode) and st.st_uid == os.geteuid() and not st.st_mode & 0o077:
                    data = f.read(limit + 1)
                    if len(data) <= limit and data[:32] == hashlib.sha256(self.stamp + data[32:]).digest():
                        rows = {line[:64]: line[64:] for line in data[32:].splitlines()
                                if len(line) > 64 and line.startswith(part.encode())}
        except OSError:
            pass
        return self.rows.setdefault(part, rows)

    def lookup(self, data):
        if not self.enabled:
            return None
        key = hashlib.sha256(data).hexdigest().encode()
        row = self._bucket(chr(key[0])).get(key)
        if row is not None:
            try:
                funcs, rest = json.loads(row)
                if (isinstance(funcs, dict) and all(isinstance(v, str) and re.fullmatch("[0-9a-f]{40}", v)
                                                  for v in (*funcs.values(), rest))):
                    return funcs, rest
            except (TypeError, ValueError, RecursionError):
                pass
        return None

    def remember(self, data, result):
        if not self.enabled or self.read_only:
            return
        key = hashlib.sha256(data).hexdigest().encode()
        part = chr(key[0])
        self._bucket(part)[key] = json.dumps(result, separators=(",", ":")).encode()
        self.changed.add(part)

    def save(self):
        for part in self.changed:
            bucket = self.rows[part]
            rows, size = [], 32
            for key in reversed(bucket):
                line = key + bucket[key] + b"\n"
                if size + len(line) <= self.LIMIT // 16:
                    rows.append(line)
                    size += len(line)
            if rows:
                body = b"".join(reversed(rows))
                _write_chunks(f"{self.path}.{part}", (hashlib.sha256(self.stamp + body).digest(), body))
        self.changed.clear()


def _units(repo, rel, blob, memo=None):
    """units() of a tree's file ("mode blob"): its bytes from disk when they are the blob's, else from git; None for a
    symlink or a submodule, or bytes git can't give (a dirty file a filter changed)."""
    mode, _, sha = blob.partition(" ")
    if mode not in ("100644", "100755"):
        return None
    if sha not in _UNITS:
        data = _blob_bytes(repo, rel, sha)
        parsed = memo.lookup(data) if data is not None and memo is not None else None
        if data is not None and parsed is None:
            parsed = units(data)
            if parsed is not None and memo is not None:
                memo.remember(data, parsed)
        _UNITS[sha] = parsed
    return _UNITS[sha]


_HEADS = {}  # T-3691: commit -> {path: "mode type object"} of its tree, for every values() of this run


def _at_head(repo, commit, path):
    """T-3691: what `git show HEAD:path` prints rides on: path's entry in the commit's tree ('' when absent, '-' with
    no commit); a git that fails gives a value no record has (rerun)."""
    if not commit:
        return "-"
    if commit not in _HEADS:
        try:
            rows = _git(repo, "ls-tree", "-r", "-t", "-z", "--full-tree", commit).split("\0")
            _HEADS[commit] = {name: meta for meta, _, name in (ln.partition("\t") for ln in rows if ln)}
        except (OSError, subprocess.SubprocessError):
            return os.urandom(8).hex()
    return _HEADS[commit].get(path, "")


NAMED_BLIND = ("* browser ", "* page ")  # T-5484: a browser's launch, and the page a driver sent it (sampo.page)


def _module_files(cid, blobs):
    """Review (T-14459): the test module file of class cid ('module.Class'), by its name in the tree: a declared
    RUN_READS list replaces the whole tree, and without this the module's own source (a test-only change) left the
    record's key unchanged. Over-counting a same-named file is safe; missing one is not."""
    if cid.count(".") < 1:
        return set()
    name = cid.rsplit(".", 2)[-2] + ".py"
    return {f for f in blobs if f[:1] != "\0" and (f == name or f.endswith("/" + name))}


def run_paths(base, texts, repo, blobs, reads, cid="", away=False):
    """T-5484: the paths a class's record holds: base, and what each run's recorded lines name (covered()). The '*'
    (the whole tree) gives way to the class's RUN_READS only when every '*' its runs wrote is a named browser's or
    page's line (NAMED_BLIND): then the declared files, each tracked, a declared folder ('x/') with tracked files under
    it, and the class's own module file (_module_files). Anything else, an undeclared or untracked entry, no declaration,
    keeps the whole tree."""
    out, named, pages = set(base), False, []
    for text in texts:
        lines = text.splitlines()
        named = named or any(ln.startswith(NAMED_BLIND) for ln in lines)
        pages += [ln[len("* page "):] for ln in lines if ln.startswith("* page ")]
        out.update(covered("\n".join(ln for ln in lines if not ln.startswith(NAMED_BLIND)), repo, blobs, ran := set(), away), ran)
    if not named or "*" in out:
        return out
    if not reads:
        return out | {"*"}
    got = set()
    for e in reads:
        if not isinstance(e, str) or not e or e.startswith(("/", ".sampo/")) or ".." in e.split("/"):
            return out | {"*"}
        if e.endswith("/"):
            files = {f for f in blobs if f.startswith(e) and f[:1] != "\0"}
            if not files:
                return out | {"*"}
            got |= {e} | files
        elif e in blobs:
            got.add(e)
        else:
            return out | {"*"}
    roots = _roots(repo)
    for url in pages:  # T-5484: a page the declaration omits loads a file of the tree the declared reads don't name
        rel = _page_rel(url, roots)
        if rel is not None and rel not in got:
            return out | {"*"}
    return out | got | (_module_files(cid, blobs) if cid else set())


def _page_rel(url, roots):
    """T-5484: the repo-relative path of the file a page's URL loads (file: only, resolved as the browser does), None
    when the URL names no file under a root (another scheme, or outside the repo); '' for the root itself."""
    from urllib.parse import unquote, urlsplit
    if url.strip()[:5].lower() != "file:":
        return None
    path = unquote(urlsplit(url.strip()).path)
    if not path.startswith("/"):
        return ""  # a relative file: URL resolves in the browser's folder, which no entry names
    full = os.path.join(os.path.realpath(path), "")
    root = next((r for r in roots if full.startswith(r)), None)
    if root is None:
        return None
    return full[len(root):].rstrip(os.sep).replace(os.sep, "/")


def _unit_part(funcs, q):
    """T-5098: a unit's hash for qualname q (None when it has none): its own part, else for a `name@verb` the name's
    shared part `name@` (the verb isn't split out of the builder)."""
    if q in funcs:
        return funcs[q]
    return funcs.get(q.partition("@")[0] + "@") if "@" in q else None


def home_inputs():
    """T-14394: standalone run.py and sampo.core agree on user roots and Git discovery above HOME.
    Only the hashes leave memory. Ignore directory mtimes so an unrelated Git write does not evict every class.
    """
    # Direct reads distinguish cache inputs from environment assignments in a runner.
    get = os.environ.get
    roots = [get("HOME"), get("XDG_CONFIG_HOME"), get("XDG_DATA_HOME"), get("XDG_CACHE_HOME"),
             get("XDG_STATE_HOME"), get("GIT_CEILING_DIRECTORIES"), get("GIT_CONFIG_GLOBAL"), get("GIT_CONFIG_NOSYSTEM")]
    home = os.path.realpath(os.path.expanduser("~"))
    markers = []
    folder = home
    while True:
        try:
            s = os.stat(os.path.join(folder, ".git"))
        except FileNotFoundError:
            pass
        except OSError as e:
            markers.append((folder, e.errno))
        else:
            version = None if stat.S_ISDIR(s.st_mode) else (s.st_size, s.st_mtime_ns)
            markers.append((folder, s.st_dev, s.st_ino, s.st_mode, version))
        parent = os.path.dirname(folder)
        if parent == folder:
            break
        folder = parent
    return json.dumps((roots, home, markers), separators=(",", ":"))


def values(repo, blobs, unit_memo=None):
    """T-3593: what a recorded path is worth in a tree: a file its mode and blob ('' when gone), a folder ('x/') the
    names in it, '?x' whether x is a file, a folder or absent, '*' the whole tree's files (Sampo's task state left
    out), GIT_STATE HEAD and the tags. T-3603: 'x.py::QUALNAME' its function's body, 'x.py::' its mode and the rest
    of the file (units()); either the file's blob when it doesn't parse or no def has that name (code compiled from
    a string with the file's name), an annotation function's the rest's."""
    memo, kids = {}, {}

    def value(p):
        if p not in memo:
            if p[:1] == "\0":  # T-3691: git's own state (tree()); a path at HEAD its entry in HEAD's tree
                memo[p] = _at_head(repo, blobs.get("\0HEAD", ""), p[6:]) if p.startswith("\0HEAD:") else blobs.get(p, "")
            elif p == "*":
                memo[p] = hashlib.sha1("".join(f"{f}\0{b}\0" for f, b in sorted(blobs.items())
                                               if not f.startswith(".sampo/") and f[:1] != "\0").encode("utf-8", "surrogateescape")).hexdigest()
            elif p.endswith("/") or p.startswith("?"):
                if not kids:
                    for f in blobs:
                        parts = f.split("/") if f[:1] != "\0" else []
                        for i, name in enumerate(parts):
                            kids.setdefault("/".join(parts[:i]) + "/" if i else "./", set()).add(name)
                q = p[1:]
                memo[p] = ("/".join(sorted(kids.get(p, ()))) if p.endswith("/") else
                           "file" if q in blobs else "dir" if q + "/" in kids else "")
            elif p in blobs or "::" not in p:
                memo[p] = blobs.get(p, "")
            else:
                rel, _, q = p.rpartition("::")
                b = blobs.get(rel, "")
                u = _units(repo, rel, b, unit_memo) if b else None
                part = _unit_part(u[0], q) if u else None  # T-5098: a verb with no part of its own: the shared one
                memo[p] = (b if u is None else part if part is not None else
                           f"{b.partition(' ')[0]} {u[1]}" if not q or q.rsplit(".", 1)[-1] == "__annotate__" else b)
        return memo[p]
    # Snapshot once per tree, including the fresh reads before publishing joins and saving results.
    value.home_inputs = home_inputs()
    return value


def _runner_sum():
    """T-4897: this runner's own bytes. A class's record is keyed on the files the class read, which never include run.py
    (the parent that runs it): a change to the runner's helpers left every class green at the same code. Keyed here, a
    changed runner makes every record stale."""
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            return hashlib.sha1(f.read()).hexdigest()
    except OSError:
        return "unreadable"


RUNNER_SUM = _runner_sum()


def digest(paths, value):
    """T-3593: one hash of the paths' values (sorted paths), Python's version, --sandbox, the local-models switch and
    the runner's own bytes (T-4897) and the home environment (T-14394)."""
    h = hashlib.sha1(f"{sys.version}\0{bool(SANDBOX)}\0{os.environ.get('FOREMAN_NO_LOCAL_MODELS', '1')}\0{RUNNER_SUM}".encode())
    context = getattr(value, "home_inputs", None)
    h.update((context if isinstance(context, str) else home_inputs()).encode("ascii"))
    for p in paths:
        h.update(f"{p}\0{value(p)}\0".encode("utf-8", "surrogateescape"))  # T-3651: a name with a stray byte
    return h.hexdigest()


def _matching_records(todo, recs, value):
    """A class keeps its first matching green row, in newest-first order. Joining a running job
    always uses the newest row's inputs, even if only an older green row matched. Both results
    belong to this one snapshot. Recompute after a tree change."""
    matches, latest = {}, {}
    for cid in todo:
        rows = recs.get(cid)
        if not rows:
            continue
        paths = rows[0][2]
        latest[cid] = digest(paths, value)
        for row in rows:
            key = latest[cid] if row[2] == paths else digest(row[2], value)
            if row[0] == key:
                matches[cid] = row
                break
    return matches, latest


def work_time(secs):
    """A split class's work: its tests' seconds less each one's start-up, so it stays split only while it is slow."""
    return round(max(0.0, sum(secs) - START_S * len(secs)), 2)


def plan(todo, parts, whole, times, *, workers=0, timeout=480):
    """Keep short classes together if other classes already fill the local pool. A method job starts a fresh
    interpreter and repeats every process-local fixture. Preserve the narrow run's fan-out and cold shard order."""
    threshold = SPLIT_S
    if workers > 0 and len(todo) >= 2 * workers:
        # Long outliers themselves split. Bound their contribution so one stale timing can't make everything serial.
        work = sum(min(seconds, BUSY_SPLIT_S) for cid in todo
                   if math.isfinite(seconds := times.get(cid, 0)) and seconds > 0)
        threshold = max(SPLIT_S, min(BUSY_SPLIT_S, timeout / 4, work / workers))
    jobs = []
    for cid in todo:
        ids = parts.get(cid, [])
        split = cid not in whole and len(ids) > 1 and (times[cid] >= threshold if cid in times else cid.rsplit(".", 1)[-1] in SEEDED)
        jobs += ids if split else [cid]

    return sorted(jobs, key=lambda j: -job_seconds(j, times, parts))  # stable: ties keep the biggest-class-first order


def _reader_order(jobs, parts, times, owner, recs, unit, promoted=None):
    """T-6673: prefer a quick reader of the reversed function over an unrelated
    long fixture. A stale header or record can cost time, never select or skip a test."""
    if not unit or len(unit) > 512 or "::" not in unit:
        return jobs
    readers = {cid for cid, rows in recs.items() if rows and unit in rows[0][2]}
    if not readers:
        return jobs

    # A widely read function can cover hundreds of jobs. Promote at most
    # four and only one per class. Keep the original order for every other job.
    seen, priority = set(), {}
    candidates = (j for j in jobs if owner(j) in readers)
    for job in sorted(candidates, key=lambda j: job_seconds(j, times, parts)):
        cid = owner(job)
        if cid not in seen:
            seen.add(cid)
            priority[job] = len(priority)
            if len(priority) == 4:
                break
    if promoted is not None:
        promoted.update(priority)
    return sorted(jobs, key=lambda j: priority.get(j, len(priority)))


def _proof_order(jobs, parts, hints, promoted=None):
    """T-14728: prefer the task's checks to unrelated slow jobs. Never change membership or split a fixture."""
    if not hints or len(hints) > 2048:
        return jobs
    wanted = [h.partition(":") for h in hints.split()
              if re.fullmatch(r"test_\w+(?:\.\w+){0,2}(?::\w+)?|:\w+", h, re.ASCII) and ("." in h or ":" in h)]
    if not wanted or len(wanted) > 16:
        return jobs

    def preferred(job):
        # A literal :word uses run.py's -k substring rule after selection.
        return any((not name or tid == name or tid.startswith(name + ".")) and word in tid
                   for tid in parts.get(job, (job,)) for name, _, word in wanted)

    matches = {job for job in jobs if preferred(job)}
    if promoted is not None:
        promoted.update(matches)
    return sorted(jobs, key=matches.__contains__, reverse=True)


def job_seconds(j, times, parts):
    """Seconds a job (a class, or one test of a split class) is expected to take: its last time, else a guess."""
    if j in times:
        return times[j]
    if j in parts:  # a whole class never timed: half a second a test
        return 0.5 * max(1, len(parts[j]))
    c = j.rsplit(".", 1)[0]  # a test never timed: its class's average
    return times[c] / max(1, len(parts[c])) if c in times and c in parts else 0.5


def _named(name, tid, via=()):
    """T-6138: whether a module name (or `module.Class.`) argument names the test id tid. A test_ name matches whole
    dotted parts, so `test_live` no longer pulls in test_live_page's or test_readme_claims.test_live_sources_are_found's
    tests; any other name keeps the substring match. via: the `module.Class.` prefixes _imported_classes gave the name
    (T-14269), whose tests carry the imported class's module as their id."""
    if any(tid.startswith(v) for v in via):
        return True
    if not name.startswith("test"):
        return name in tid
    return tid == name or tid.startswith(name if name.endswith(".") else name + ".")


def _imported_classes(names):
    """T-14269: a test_ module argument that defines no TestCase class of its own (test_canary: e.g. `from test_lane_train
    import PipelineCanary`) names the classes it imports. Their test ids carry the defining module, so the name matched
    nothing, and the repo-shape canary's check failed as 'no test matches' on every close's ablation scratch tree. A module
    with classes of its own is unchanged, so a sibling's base class it imports does not join its run."""
    out = {}
    for n in names:
        m = sys.modules.get(n) if n.startswith("test") and "." not in n else None
        if m is None:
            continue
        cases = [v for v in vars(m).values() if isinstance(v, type) and issubclass(v, unittest.TestCase)]
        if not any(v.__module__ == m.__name__ for v in cases):
            out[n] = tuple(f"{v.__module__}.{v.__name__}." for v in cases)
    return out


def verified_modules(results, owner):
    """Whole verify runs only. An empty, failed or partial job disqualifies the
    module, including an alias that selected the same class via a re-export."""
    ran, incomplete = set(), set()
    for result in results:
        job, code, _, count, _ = result
        cid = owner(job)
        ran.add(cid)
        if code or not count or partial_note([result]):
            incomplete.add(cid)
    direct = {cid.partition(".")[0] for cid in ran}
    direct.difference_update(cid.partition(".")[0] for cid in incomplete)
    modules = {key for key, mod in tuple(sys.modules.items()) if re.fullmatch(r"test_\w+", key)
               and getattr(mod, "__file__", None) == os.path.join(HERE, key + ".py")}
    good = ran - incomplete
    for name, cases in _imported_classes(modules - direct).items():
        if cases and all(cid.rstrip(".") in good for cid in cases):
            direct.add(name)
    return sorted(direct & modules)


def _by_module(names, via=None):
    """Index dotted test names once. Only substring patterns can match in any module. During discovery an
    import-only module also needs to count as a hit for the test classes it re-exports."""
    groups, broad = {}, []
    for name in dict.fromkeys(names):
        if not name.startswith("test"):
            broad.append(name)
            continue
        modules = {name.partition(".")[0]}
        if via:
            modules.update(alias.partition(".")[0] for alias in via.get(name, ()))
        for module in modules:
            groups.setdefault(module, []).append(name)
    if broad:
        for group in groups.values():
            group.extend(broad)
    return lambda tid: groups.get(tid.partition(".")[0], broad)


class DiscoveryError(Exception):
    """A requested test module could not be loaded."""


def add_part(parts, cid, tid):
    """T-14229: a class's part (one test id each) for the judging (whole_green) and the scheduling alike: the one place a
    part is added. A TestCase imported under two names is walked twice, and is one part."""
    if tid not in parts.setdefault(cid, []):
        parts[cid].append(tid)


def classes(patterns, k, hit=None, names=(), ids=None, parts=None, whole=None, picked=None):
    """Every test class id (module.Class) discover would run, biggest first so the long ones start early; hit (a set)
    gets each -k pattern or name that matched a test. T-1994: with names and -k both, a test matches one of each.
    ids (a list) gets every test id walked, before any filter. T-3166: parts (a dict) gets each class's matching
    test ids, and whole (a set) the classes that keeps_whole. picked (a list) gets each test id the -k and names keep."""
    sys.path.insert(0, HERE)
    counts, skip, hit = {}, skipped(), set() if hit is None else hit

    def walk(suite):
        for t in suite:
            if isinstance(t, unittest.TestSuite):
                walk(t)
                continue
            if skip and (t.id().rsplit(".", 1)[-1] if type(t).__name__ == "_FailedTest"  # a module that won't import
                           else type(t).__module__) in skip:
                continue
            tid = t.id()
            if type(t).__name__ == "_FailedTest":
                # Discovery stores the original traceback on a synthetic test
                # whose id begins with unittest.loader, not the requested module.
                module = t._testMethodName
                if not names or any(n.partition(".")[0] == module for n in names):
                    detail = str(t._exception).strip()
                    if len(detail) > 3000:
                        detail = detail[:1800] + "\n...\n" + detail[-1100:]
                    raise DiscoveryError(f"cannot load {module}: {_class_stderr(detail)}")
                continue
            if ids is not None:
                ids.append(tid)
            patterns_hit = [x for x in k if x in tid] if k else ()
            if k and not patterns_hit:
                continue
            matches = [x for x in candidates(tid) if _named(x, tid, via.get(x, ()))] if names else ()
            if not names or matches:
                hit.update(patterns_hit)
                hit.update(matches)
                cid = f"{type(t).__module__}.{type(t).__name__}"
                if isinstance(getattr(type(t), "CPU_BUDGET_S", None), (int, float)):  # T-3757
                    BUDGETS[cid] = float(type(t).CPU_BUDGET_S)
                reads = getattr(sys.modules.get(type(t).__module__), "RUN_READS", None)  # T-5484: module-level
                if isinstance(reads, (list, tuple)):
                    READS[cid] = list(reads)
                counts[cid] = counts.get(cid, 0) + 1
                if picked is not None:  # T-4342: K of M tests selected
                    picked.append(tid)
                if parts is not None:
                    add_part(parts, cid, tid)
                if whole is not None and keeps_whole(t):
                    whole.add(cid)
    # A proof can name many modules. Filter one discovery walk by exact filenames,
    # independently of the small-job reservation. Substrings and unknown names
    # still require broad discovery. A -k filter only narrows a named selection.
    loader = unittest.TestLoader
    if names and patterns == ["test*.py"]:
        modules = {n.partition(".")[0] for n in names}
        if all(re.fullmatch(r"test_\w+", mod) and os.path.isfile(os.path.join(HERE, mod + ".py"))
               for mod in modules):
            selected = {mod + ".py" for mod in modules}
            if len(modules) <= 8:
                # Existing small selections pass the exact filename to load_tests.
                patterns = sorted(selected)
            else:
                class NamedLoader(unittest.TestLoader):
                    depth = 0

                    def discover(self, *args, **kwargs):
                        self.depth += 1
                        try:
                            return super().discover(*args, **kwargs)
                        finally:
                            self.depth -= 1

                    def _match_path(self, path, full_path, pattern):
                        if self.depth != 1 or pattern != "test*.py":  # nested discovery belongs to load_tests
                            return super()._match_path(path, full_path, pattern)
                        return path in selected

                loader = NamedLoader
    # not the shared loader: unittest -k filters it. Every pattern is discovered first: the imports it makes are what
    # _imported_classes reads (T-14269)
    # T-14258, T-14262: -B prevents writes but still reads old timestamp caches. Discover from
    # source under an empty prefix so a same-size edit cannot leave a class off the schedule.
    with tempfile.TemporaryDirectory(prefix=f"{TMP_PREFIX}{os.getpid()}-discovery-") as fresh:
        original = sys.pycache_prefix, sys.dont_write_bytecode
        # Importing helpers installs a 1 MiB floor and 100% pressure bar for
        # fixtures. The controller must keep its real limits between classes,
        # including when importing core mirrors SAMPO_ names to FOREMAN_.
        # Literal environment keys let a worker verify exactly what can change.
        floor = os.environ.get("SAMPO_MEM_FLOOR_MB")
        bar = os.environ.get("SAMPO_MEM_PSI_BAR")
        old_floor = os.environ.get("FOREMAN_MEM_FLOOR_MB")
        old_bar = os.environ.get("FOREMAN_MEM_PSI_BAR")
        try:
            sys.pycache_prefix, sys.dont_write_bytecode = fresh, True
            suites = [loader().discover(HERE, pattern=pattern) for pattern in dict.fromkeys(patterns)]
        finally:
            sys.pycache_prefix, sys.dont_write_bytecode = original
            if floor is None:
                os.environ.pop("SAMPO_MEM_FLOOR_MB", None)
            else:
                os.environ["SAMPO_MEM_FLOOR_MB"] = floor
            if bar is None:
                os.environ.pop("SAMPO_MEM_PSI_BAR", None)
            else:
                os.environ["SAMPO_MEM_PSI_BAR"] = bar
            if old_floor is None:
                os.environ.pop("FOREMAN_MEM_FLOOR_MB", None)
            else:
                os.environ["FOREMAN_MEM_FLOOR_MB"] = old_floor
            if old_bar is None:
                os.environ.pop("FOREMAN_MEM_PSI_BAR", None)
            else:
                os.environ["FOREMAN_MEM_PSI_BAR"] = old_bar
    via = _imported_classes(names)
    candidates = _by_module(names, via)
    for suite in suites:
        walk(suite)
    return sorted(counts, key=lambda c: -counts[c])


def annotations(cid, err):
    """T-1248: one GitHub ::error line per failing test (its title, the line that failed and the exception); output
    with no FAIL:/ERROR: blocks (an import error) keeps its last four lines."""
    out = []
    for name, block in re.findall(r"(?m)^(?:FAIL|ERROR): (\w+) \([^)]*\)\n-+\n(.*?)(?=\n=+\n|\n-+\nRan |\Z)", err, re.S):
        lines = [x.strip() for x in block.splitlines() if x.strip()]
        code = [x for x in lines if not x.startswith(("Traceback", "File ")) and lines.index(x) < len(lines) - 1]
        body = ([code[-1]] if code else []) + lines[-1:]
        out.append(f"::error title={cid}.{name}::" + "%0A".join(x[:250] for x in body).replace("::", ": :"))
    if not out:  # T-1911: lines cut to 250, and a class that wrote nothing says so (an empty message isn't shown)
        tail = [x.strip()[:120] for x in err.splitlines() if x.strip() and not set(x.strip()) <= set("-=~^")][-4:]
        out.append(f"::error title={cid}::" + ("%0A".join(tail) or "no output").replace("::", ": :"))
    return out


NOT_STARTED = "run.py: not started: the run reached its --deadline (T-1809)\n"
ADMISSION_STOP = "run.py: not started: worker or local admission deadline reached (T-3913)\n"
UNSTARTED = (NOT_STARTED, ADMISSION_STOP)
TMP_PREFIX = "fmtest-"  # not fm-: fm tidy reads ~/.claude/projects/-tmp-fm-* as its own claude -p runs' folders


# T-2034: a class dies with run.py, even a SIGKILLed one (a Bash timeout): its own session kept it alive, and one
# orphan spun a core for a day. Like -m unittest after that; off Linux the prctl is a no-op.
# T-3757: with RUNPY_CPU set, the class runs under a small parent of its own, a child subreaper: whatever the class
# orphans (a killed browser's renderers) reparents to it and is reaped as it ends, and what is still running when the
# class exits is killed and reaped. Its file then gets the class's CPU: the class, all of those, its forked fm calls.
# Without fork or the prctl (not Linux) the class counts itself and the children it waited for.
BOOT = """\
import ctypes, os, signal, sys, unittest
# T-6673: consume the private fixture location before a class can spawn commands.
_guard = os.environ.pop('RUNPY_GUARD_INDEX', None)
if _guard is not None:
    _guard = int(_guard)
    os.set_inheritable(_guard, False)
_lib = os.path.join(os.path.dirname(os.environ.get('RUNPY_TESTS') or os.getcwd()), 'lib')
if (sys.pycache_prefix and os.environ.get('PYTHONPYCACHEPREFIX') == sys.pycache_prefix
        and os.environ.get('RUNPY_PYC') == sys.pycache_prefix + chr(10) + _lib):
    sys._sampo_run_pyc = sys.pycache_prefix
    if _guard:
        sys._sampo_guard_index = _guard
if os.environ.pop('RUNPY_PRIVATE_PYC', '') == sys.pycache_prefix and sys.pycache_prefix:
    sys.dont_write_bytecode = False  # keep PYTHONDONTWRITEBYTECODE for every new interpreter
try:
    ctypes.CDLL(None).prctl(1, signal.SIGKILL)  # PR_SET_PDEATHSIG
except Exception:
    pass
if sys.argv[1] != '0' and os.getppid() != int(sys.argv[1]):
    os._exit(1)  # run.py was gone before the prctl
import faulthandler  # T-7361: the timeout's stacks come by SIGUSR2, which dumps and goes on (SIGABRT made a core)
faulthandler.register(signal.SIGUSR2, all_threads=True)
_cpu = os.environ.pop('RUNPY_CPU', '')
if os.environ.pop('RUNPY_IDLE', '') == '1':  # T-13065: yields_to_a_land said so; what the class starts inherits it
    try:
        os.sched_setscheduler(0, os.SCHED_IDLE, os.sched_param(0))
    except (AttributeError, OSError):
        pass
try:  # T-6926: the class and what it starts get RUNPY_MEM MB of data a process and dump no core (T-7361: 1 does not stop a piped core_pattern's helper; no SIGABRT is sent)
    import resource
    _mem = int(os.environ.pop('RUNPY_MEM', '') or 0) << 20
    _caps = ((resource.RLIMIT_DATA, _mem), (resource.RLIMIT_CORE, 1))
except (ImportError, ValueError):
    _caps = ()
for _lim, _cap in _caps:  # each on its own: a cap past rlim_t (OverflowError) or one the kernel refuses leaves the other
    try:
        _soft, _hard = resource.getrlimit(_lim)
        if _hard != resource.RLIM_INFINITY:
            _cap = min(_cap, _hard)
        if _cap > 0 and (_soft == resource.RLIM_INFINITY or _soft > _cap):  # only ever lowered: a tighter limit stands
            resource.setrlimit(_lim, (_cap, _hard))
    except (ValueError, OSError, OverflowError):
        pass
try:  # T-6926: when memory runs out the kernel takes a test process before the session that started the run
    with open('/proc/self/oom_score_adj', 'r+') as _f:
        if int(_f.read() or 0) < 500:  # only ever raised: a higher score stands
            _f.seek(0)
            _f.write('500')
except (OSError, ValueError):
    pass
if _cpu:
    import atexit, resource, time
    def _forked():
        f = sys.modules.get('forkcli')
        return f.SPENT[0] if f is not None and hasattr(f, 'SPENT') else 0.0
    def _put(path, secs):
        try:
            with open(path, 'w') as out:
                out.write(repr(secs))
        except OSError:
            pass
    try:
        ctypes.CDLL(None).prctl(36, 1)  # PR_SET_CHILD_SUBREAPER
        kid = os.fork()
    except Exception:
        kid = None
    if kid:
        import faulthandler
        faulthandler.disable()
        def _stacks(*_):  # run.py's timeout: the kid dumps its stacks (SIGUSR2 is its handler too, T-7361)
            try:
                os.kill(kid, signal.SIGUSR2)
            except OSError:
                pass
        signal.signal(signal.SIGUSR2, _stacks)
        code = 1
        while True:
            try:
                pid, status = os.wait()
            except ChildProcessError:
                break
            if pid == kid:
                code = os.waitstatus_to_exitcode(status)
                break
        end = time.time() + 5
        while time.time() < end:
            kids = []
            for t in os.listdir('/proc/self/task'):
                try:
                    with open(f'/proc/self/task/{t}/children') as f:
                        kids += [int(x) for x in f.read().split()]
                except (OSError, ValueError):
                    pass
            if not kids:
                break
            for k in kids:
                try:
                    os.kill(k, signal.SIGKILL)
                except OSError:
                    pass
            time.sleep(0.02)
            try:
                while os.waitpid(-1, os.WNOHANG)[0]:
                    pass
            except ChildProcessError:
                break
        me, them = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
        try:
            with open(_cpu + '.fork') as f:
                forked = float(f.read())
        except (OSError, ValueError):
            forked = 0.0
        _put(_cpu, me.ru_utime + me.ru_stime + them.ru_utime + them.ru_stime + forked)
        _put(_cpu + '.rss', them.ru_maxrss)  # T-6926: the largest process's peak (KB; bytes on macOS)
        if code < 0:  # the class died of a signal: so does its parent, so run.py reads the same negative code
            try:
                signal.signal(-code, signal.SIG_DFL)
            except (OSError, ValueError):
                pass  # SIGKILL and SIGSTOP can't be caught, so they need no reset
            os.kill(os.getpid(), -code)
        os._exit(code if code >= 0 else 1)
    if kid == 0:
        try:
            ctypes.CDLL(None).prctl(1, signal.SIGKILL)  # dies with its subreaper too
        except Exception:
            pass
        atexit.register(lambda: _put(_cpu + '.fork', _forked()))
    else:
        def _alone():
            me, them = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
            _put(_cpu, me.ru_utime + me.ru_stime + them.ru_utime + them.ru_stime + _forked())
            _put(_cpu + '.rss', max(me.ru_maxrss, them.ru_maxrss))  # T-6926
        atexit.register(_alone)
sys.path.insert(0, os.environ.get('RUNPY_TESTS') or os.getcwd())  # the tests folder, not whatever folder the class starts in
if _cpu and os.path.isfile(os.path.join(sys.path[0], 'spawncount.py')):
    import spawncount
    spawncount.start(_cpu + '.spawns')
try:
    import killguard  # T-5900: a stubbed Popen's pid must never reach killpg(1): refuse it for every class, plain unittest too
    killguard.install()
except ModuleNotFoundError as e:  # run.py copied alone into a scratch folder: toy classes only (test_killguard pins the file)
    if e.name != 'killguard' or os.path.isfile(os.path.join(sys.path[0], 'killguard.py')):  # beside it: a real failure
        raise
unittest.main(module=None, argv=['python -m unittest', *sys.argv[2:]])
"""


SANDBOX = []  # T-3222: run.py --sandbox, once its job sandbox is known to work here
COVER_PY = []  # T-3593: the venv python recording each class's reads (cover_python), when there is one


def root_record_fd():
    """T-14631: a fresh descriptor of the host's root-owner record for one class's sandbox, or None (in _run_sampo.py)."""
    return sampo_helper().root_record_fd()


def sandboxed(argv, tmp, env, record=None):
    """T-3222: argv and env for a class in Sampo's job sandbox: the repo read-only, only its own temp folder
    writable, no network, credential folders empty, secret variables gone."""
    return sampo_helper().sandboxed(argv, tmp, env, HERE, record)  # T-9185: in _run_sampo.py (SANDBOX is set only with it)


WORKER_POOL = []  # T-11091: [the run's remote workers (sampo.workers.Pool)] while a big run has any, else empty
WORKER_GATE = []  # [a semaphore of the local slots' size]: with workers the pool has more threads than local slots
WORKER_POLL_S = 0.25
WORKER_MIN_CLASSES = 8  # a run of fewer classes would not repay a tree sync


def _wants_pool(n, wmod):
    """T-11618: a run of WORKER_MIN_CLASSES or more classes uses the workers; with workers first on (sampo workers first
    on) any run with a class does, so a builder's one-class run leaves this machine's CPU to the agents too."""
    if n >= WORKER_MIN_CLASSES:
        return True
    try:
        return n > 0 and bool(wmod.first_on())
    except Exception:  # noqa: BLE001 — an older workers module or an unreadable registry: the floor, as before
        return False
REMOTE_RAN = set()  # the classes whose result came from a worker: their seconds are another machine's, never the history's
# T-11385: a trusted worker's green joins the run cache as one from here does, for the class records what it reads there too.
REMOTE_COVER = {}  # job -> what its processes recorded there, in this tree's paths. Apart from COVERED: no joins marker reads it
REMOTE_BY = {}  # job -> the name of the worker whose green this run counts, trusted or not
REMOTE_TRUST = {}  # job -> "name:mark", the trust its reads came under: the record keeps it
RECHECK_RATE = 0.02  # the share of those greens that run here too. The first of a run always does
RECHECKED = []  # the jobs of this run that did
CAUGHT = set()  # the workers that called a class green that is red here, twice: none of their greens is kept
DOUBTED = {}  # job -> (the worker's name, its open doubt's key): red here twice, but on a loaded machine (LOAD_BAR)
ALONE = set()  # the job that is looked at once more for that, by itself and on this machine
LOOKED = set()  # the jobs that were
READS_MAX = 64 << 20  # a longer read set (unpacked) is not taken, and the class is not cached
READS_LINE = "sampo-reads "
TAKE_BACK = 'the lead gives it a new trust: sampo workers trust %s --why "<what you found>"'
PAGE_CUT = 200  # runcover.py writes no more of a page's address: one this long may be cut, so it names no file for certain
# Runs before a class on a worker, once: it starts the class again under the interpreter that records (cover_python), as a
# class here is started, so its child processes record too. Without that only the class's own process did, and a green would
# have been kept without what a `sampo` it started had read. When it can't be made the class runs unrecorded.
COVER_BOOT = """\
import os, sys
_rel = os.environ.pop('RUNPY_COVER_REL', None)
if _rel is not None:
    import subprocess
    _here, _own = os.getcwd(), os.environ.get('TMPDIR') or ''
    _root = _here[:len(_here) - len(_rel)].rstrip(os.sep) if _rel and _here.endswith(os.sep + _rel) else '' if _rel else _here
    try:
        _p = subprocess.run([sys.executable, '-B', '-c', 'import run, sys; print(run.cover_python(sys.argv[1]) or "")',
                             os.path.join(_own, 'cover')], stdin=subprocess.DEVNULL,
                            capture_output=True, text=True, timeout=60) if _root and _own else None
        _py = _p.stdout.strip() if _p and _p.returncode == 0 else ''
    except (OSError, subprocess.SubprocessError):
        _py = ''
    if _py and os.path.isfile(_py):
        # for the new process alone: this one, when it records already, would write its own restart down as one it can't follow
        os.execve(_py, [_py, *sys.orig_argv[1:]],
                  dict(os.environ, RUNPY_COVER=os.path.join(_own, '.runcover'), RUNPY_COVER_ROOTS=os.path.join(_root, ''),
                       PATH=os.path.dirname(_py) + os.pathsep + os.environ.get('PATH', os.defpath)))
"""


def _recheck_due(job):
    """T-11385: whether a worker's green that is to be kept runs here too: the run's first one, then RECHECK_RATE of them.
    A worker that lies is so found by a sample, and a lie that the sample missed goes with its name (drop_worker)."""
    if RECHECKED and random.random() >= RECHECK_RATE:
        return False
    RECHECKED.append(job)
    return True


def _look_alone(results, once):
    """T-11385: the results after one more look, alone and here, at each class of DOUBTED: a loaded machine fails classes the
    code did not (T-4442), and an honest worker must not be lost to that. Green: the doubt is settled, the trust stays.
    Red with the load gone: the worker is caught. Red under load again, or no look at all: nothing is proved, so the doubt
    stays open, which keeps none of its greens and lets it run classes, until the lead gives it a new trust."""
    while DOUBTED:
        cid, (name, key) = DOUBTED.popitem()
        LOOKED.add(cid)
        res = None
        if os.environ.get("FOREMAN_LOAD_RERUN") != "0" and not ENDED:
            ALONE.add(cid)
            try:
                res = once(cid)
            finally:
                ALONE.discard(cid)
        if res is None or res[1] < 0 or res[2] in (*UNSTARTED, DEFERRED) or deadline_stop(res) or ended_stop(res):
            said = "could not be looked at alone"
        elif res[1] == 0:
            results = [res if r[0] == cid else r for r in results]
            with contextlib.suppress(OSError):  # unwritten, the doubt stays: classes run again for nothing, no more
                sampo_helper().workers().settle(name, key)
            sys.stderr.write(f"run.py: {cid} passed alone: its reds here were the load's, worker {name} keeps its trust\n")
            continue
        elif (lp := load_per_cpu()) <= LOAD_BAR:
            CAUGHT.add(name)
            for pool in WORKER_POOL:
                pool.catch(name, f"called {cid} green, red here")
            sys.stderr.write(f"run.py: {cid}: worker {name} called it green and it is red here alone too: none of its greens "
                             f"is kept until {TAKE_BACK % name}\n")
            continue
        else:
            said = f"is red alone too, on a machine still loaded ({lp:.1f} per CPU)"
        sys.stderr.write(f"run.py: {cid} {said}: worker {name} still runs classes, its greens are not kept until {TAKE_BACK % name}\n")
    return results


def _redo_caught(results, again):
    """T-11385: the results with every green of a worker that was caught run once more. It takes no more classes
    (Pool.distrust), so another worker or this machine does; if that worker is caught in turn, its greens follow. In a run
    that is being ended a job comes back as not run, never as the caught worker's green."""
    _caught_elsewhere()
    while redo := [r[0] for r in results if r[0] in REMOTE_RAN and REMOTE_BY.get(r[0]) in CAUGHT]:
        sys.stderr.write(f"run.py: running the {len(redo)} other jobs again that {', '.join(sorted(CAUGHT))} called green\n")
        for j in redo:
            REMOTE_RAN.discard(j)
            for kept in (REMOTE_COVER, REMOTE_BY, REMOTE_TRUST):
                kept.pop(j, None)
        fresh = {r[0]: r for r in again(redo)}
        results = [fresh.get(r[0], r) for r in results]
        _caught_elsewhere()
    return results


def _caught_elsewhere():
    """T-11385: a run beside this one caught a worker whose greens this run counts: they are no better here."""
    for name in {REMOTE_BY.get(j) for j in REMOTE_RAN} - CAUGHT - {None}:
        with contextlib.suppress(Exception):  # no sampo beside run.py or an older one: no worker either
            if why := sampo_helper().workers().distrusted(name):
                CAUGHT.add(name)
                for pool in WORKER_POOL:
                    pool.leave(name, why)


def rebase_reads(text, there, here):
    """T-11385: recorded lines (runcover.py) with the folder `there` named `here`. Only a path that begins a line after its
    kind is meant, and never a folder whose name merely starts as `there` does."""
    return re.sub(r"(?m)^([fdsmcrh] )" + re.escape(there.rstrip("/")) + r"(?=[/\0]|$)", lambda m: m[1] + here.rstrip("/"), text)


def _rebase_page(url, there, own, root, here):
    """T-11385: a page's address on the worker as the one it has here: a file of the copy as this tree's, one the class made
    in its own folder as a temp file. None for any other page, for nobody here can say what it stands for."""
    from urllib.parse import quote, unquote, urlsplit
    parts = urlsplit(url)
    if parts.scheme.lower() != "file" or parts.netloc not in ("", "localhost") or len(url) >= PAGE_CUT:
        return None
    path = os.path.normpath(unquote(parts.path)) if parts.path.startswith("/") else ""
    for old, new in ((own, here), (there, root)):
        old = old.rstrip("/")
        if (path + "/").startswith(old + "/"):
            return "file://" + quote(new.rstrip("/") + path[len(old):])
    return None


def _take_reads(err, args, root):
    """T-11385: (the output without its last line when that holds the class's reads, the reads in this tree's paths). None
    for the reads when none came, or when they are not this attempt's: the line is bound to `args`, as the receipt is."""
    body, _, last = err.rstrip().rpartition("\n")
    if not last.startswith(READS_LINE):
        return err, None
    body += "\n"
    blob, _, bound = last[len(READS_LINE):].partition(" ")
    if hashlib.sha256((repr(args) + blob).encode()).hexdigest() != bound:
        return body, None
    try:
        unpack = zlib.decompressobj()
        head, _, text = unpack.decompress(base64.b64decode(blob, validate=True), READS_MAX).partition(b"\n")
        there, own = json.loads(head)
        if not unpack.eof or not all(isinstance(d, str) and os.path.isabs(d) and len(d) > 1 for d in (there, own)):
            return body, None
    except (ValueError, TypeError, zlib.error):
        return body, None
    # the class's own temp folder there is named as one here is, so that a scratch repo in it is known as one (_in_temp)
    here = os.path.join(os.path.realpath(tempfile.gettempdir()), TMP_PREFIX + "0-worker")
    lines = rebase_reads(rebase_reads(text.decode("utf-8", "surrogateescape"), there, root), own, here).split("\n")
    for i, line in enumerate(lines):
        if line.startswith("* page "):
            try:
                url = _rebase_page(line[len("* page "):], there, own, root, here)
            except ValueError:
                url = None
            if url is None:
                return body, None
            lines[i] = "* page " + url
    return body, "\n".join(lines)


def _met_all(repo, blobs, sent):
    """T-11385: a check of one record's paths: whether a worker's class met everything they stand for. Its copy has the
    tracked files less those that never leave this machine, and no git state of this tree. A class that passed there because
    something was not in the copy has no word on the tree here: a file it asked for, a folder that lacks a name (one of a file
    git ignores too), or git's state. One held by the whole tree read what nobody can list: it is never kept."""
    def up(p):  # p and the folders above it
        while p:
            yield p
            p = p.rpartition("/")[0]
    there = {x for p in sent for x in up(p)}
    hidden = {p for p in blobs if p[:1] != "\0" and not p.startswith(".sampo/") and p not in there}
    lacking = {(x.rpartition("/")[0] or ".") + "/" for p in hidden for x in up(p) if x not in there}

    def met(paths):
        for p in paths:
            if p.startswith(RAN):
                continue
            if p[:1] == "\0" or p == "*" or p in lacking or p.partition("::")[0] in hidden:
                return False
            if p[-1:] == "/" and p[:1] != "?":
                try:
                    names = set(os.listdir(os.path.join(repo, p))) - {"__pycache__"} - ({".git"} if p == "./" else set())
                except OSError:
                    return False
                if any((p if p != "./" else "") + n not in there for n in names):
                    return False
            if p[:1] == "?" and p[1:].rstrip("/") not in there and os.path.lexists(os.path.join(repo, p[1:])):
                return False  # it asked whether something is there: not in the copy, but here
        return True
    return met
ROUTED_LOCAL = {}  # T-12429: class -> why a browser class ran here (no live worker reports a headless Chrome); the run's record keeps it


def cleared_classes(results, owner, known):
    """Previously red classes that ran here and passed every scheduled part."""
    if not known:
        return []
    ran = {}
    for job, code, *_ in results:
        cid = owner(job)
        if cid in known:
            ran[cid] = ran.get(cid, True) and code == 0
    return sorted(cid for cid, ok in ran.items() if ok)


def split_failures(failed):
    """Partition in report order without searching the potentially very long list of stopped jobs."""
    real, stopped = [], []
    for result in failed:
        if result[2] in UNSTARTED or deadline_stop(result) or ended_stop(result):
            stopped.append(result)
        else:
            real.append(result)
    return real, stopped


def timed_results(results, seen, parts):
    """The seconds a run adds to the timing history: {class: seconds} of the results that ran on this machine. A killed
    class (negative rc) counts as slow, so the next run splits it instead of killing it again (T-3338); a class a worker
    ran is left out (T-11091: its seconds are another machine's)."""
    timer = lambda r: r[1] < 0 and "killed (T-1808)" in r[2]  # noqa: E731  # not a deadline kill or a SIGKILL
    return {r[0]: max(r[4], BUSY_SPLIT_S if r[0] in parts else SPLIT_S) if timer(r) else r[4]
            for r in results if (r[1] >= 0 or timer(r)) and r[2] not in UNSTARTED and (r[0] in seen or r[0] in parts)
            and r[0] not in REMOTE_RAN}


def _run_remote(pool, lease, cid, k, timeout, deadline, est=None):
    """T-11091: the class on a worker, run as _run_one runs it here (same BOOT, same deadline and cap). A green result
    in the same shape as a local one, or None: the worker lost it or the class was red there, and the caller runs it here.
    T-11383: est (its seconds here, None if none) is what the worker's speed record learns from."""
    t0 = time.time()
    if deadline is not None:
        if deadline - t0 < 1:
            lease.nofree = True  # not sent: no time left, so no red there either
            return None
        timeout = min(timeout, round(deadline - t0))
    # T-11385: bind a worker's reply to this attempt and its actual selectors. A valid summary
    # from another invocation can otherwise pass a red class. This detects stale or mixed-up
    # results, not a malicious host. Remove the challenge before running the ordinary BOOT.
    args = [os.urandom(16).hex(), "-q", cid, *[a for x in k for a in ("-k", x)]]
    receipt = "sampo-receipt " + hashlib.sha256(repr(args).encode()).hexdigest()
    wmod = sampo_helper().workers()
    mark = COVER_PY and wmod.trust_marks().get(lease.name)  # read before the class starts: a trust given later is not its
    record = bool(mark)
    boot = (COVER_BOOT if record else "") + """\
import atexit, hashlib, os, sys
def _reply(bound=repr(sys.argv[2:]), cover=os.environ.get('RUNPY_COVER')):
    # T-11385: what the class read, before the receipt. Only the record COVER_BOOT began in this class's own folder: one
    # inherited from a run around the worker holds another class's reads, and its line would hide the summary.
    if cover and cover == os.path.join(os.environ.get('TMPDIR') or '', '.runcover'):
        try:
            import base64, json, zlib
            with open(cover, 'rb') as f:
                blob = json.dumps([os.environ['RUNPY_COVER_ROOTS'], os.path.dirname(cover)]).encode() + bytes([10]) + f.read()
            blob = base64.b64encode(zlib.compress(blob)).decode()
            print('sampo-reads ' + blob, hashlib.sha256((bound + blob).encode()).hexdigest(), file=sys.stderr)
        except Exception:
            pass  # unrecorded: the class is not cached
    print("sampo-receipt " + hashlib.sha256(bound.encode()).hexdigest(), file=sys.stderr)
atexit.register(_reply)
del sys.argv[2]
# T-14723: every transport runs in the tests directory with a new, private
# TMPDIR per class. Resolve both paths there, never on the sending machine.
import os
_pyc = os.path.join(os.environ['TMPDIR'], 'pyc')
os.mkdir(_pyc, 0o700)
_lib = os.path.join(os.path.dirname(os.environ.get('RUNPY_TESTS') or os.getcwd()), 'lib')
sys.pycache_prefix = _pyc
os.environ['PYTHONPYCACHEPREFIX'] = _pyc
os.environ['RUNPY_PYC'] = _pyc + chr(10) + _lib
if os.environ.get('PYTHONDONTWRITEBYTECODE') == '1':
    os.environ['RUNPY_PRIVATE_PYC'] = _pyc
""" + BOOT
    pyargs = ["-X", "faulthandler", "-c", boot, "0", *args]
    # T-13148: a land retries a full pod sooner, and an ordinary class yields to a live land there (_pod_yields)
    env = wmod.class_env(SLOT_ENV, mem_cap_mb(), operator=OPERATOR_SWITCHES | new_switches())
    if record:
        env["RUNPY_COVER_REL"] = pool.rel
    r = pool.execute(lease, pyargs, env, timeout, est=est, land=is_land(), yields=_pod_yields)  # its names in workers.py
    if r.rc == wmod.NO_SLOT:  # the box's slots were all busy (another run's): the class runs here, unmarked
        lease.nofree = True
        return None
    if getattr(lease, "deadline_cut", False) is True:
        sys.stderr.write(f"run.py: {cid}: worker {lease.name} reached the suite deadline, incomplete\n")
        return cid, -9, f"run.py: {cid} still running at the run's deadline (worker): killed (T-1809)\n", 0, r.seconds
    if r.lost and ENDED:  # T-14703: this run was stopped from outside and took its remote classes with it: not the box's loss
        lease.nofree = True
        return None
    if r.lost:  # T-11382: the reason the worker gave (no path, no address) goes to this line, the health file and the run's line
        why = r.why or "lost a class"
        sys.stderr.write(f"run.py: {cid}: worker {lease.name} lost it: {why}: running it here\n")
        pool.suspect(lease, why)
        return None
    if r.rc != 0:  # T-14389: the red's reason (its failing tests and exception types, no path) goes to this run's output
        why = wmod.red_reason(r.err) or f"exit {r.rc}"
        sys.stderr.write(f"run.py: {cid}: red on worker {lease.name}: {why}: running it here\n")
        _keep_remote_red(cid, lease.name, r.err)  # the worker's full output, for comparing it with this machine's run
        return None
    err, _, returned = r.err.rstrip().rpartition("\n")
    if returned != receipt:
        if re.fullmatch(r"sampo-receipt [0-9a-f]{64}", returned):
            pool.suspect(lease, "reply for a different test invocation")
        sys.stderr.write(f"run.py: {cid}: worker {lease.name} sent no matching receipt: running it here\n")
        return None
    err, reads = _take_reads(err + "\n", args, pool.root) if record else (err + "\n", None)
    # T-11819: a wrapper can exit successfully without running the class. Require one unambiguous
    # unittest summary. Truncation, nested runs or a transport trailer get a fresh verdict here.
    m = re.search(r"(?m)^Ran ([1-9][0-9]{0,7}) tests? in [0-9]+(?:\.[0-9]+)?s\r?\n\r?\n"
                  r"OK(?: \((?:skipped=[0-9]+(?:, expected failures=[0-9]+)?|expected failures=[0-9]+)\))?\s*\Z", err)
    if not m or re.search(r"(?m)^(?:Ran [0-9]+ tests?|FAILED|ERROR|FAIL)\b", err[:m.start()]):
        sys.stderr.write(f"run.py: {cid}: worker {lease.name} sent no clear passing summary: running it here\n")
        return None
    if re.search(r"\bskipped=[1-9]", m.group()):  # T-15613: a test the box can't run says nothing, and a land refuses the
        sys.stderr.write(f"run.py: {cid}: worker {lease.name} skipped a test: running it here\n")  # run as partial. A green
        return None  # with none skipped here keeps the class off that box (Pool.remote_red), so it is sent there once
    REMOTE_BY[cid] = lease.name
    if reads is not None:  # T-11385
        REMOTE_COVER[cid], REMOTE_TRUST[cid] = reads, f"{lease.name}:{mark}"
    return cid, 0, err, int(m.group(1)), time.time() - t0


def _browser_job(job):
    """Class owners of browser sessions, including borrowed fixtures and split methods.
    Keep local dispatch independent of the remote worker's cold library call-graph scan.
    BrowserSlots checks this list against the checkout's browser fixtures."""
    cid = ".".join(job.split(".", 2)[:2])
    return (cid.startswith("test_factory_ui.Looks") and cid != "test_factory_ui.LooksFiles") or cid in {
        "test_factory_ui.Page", "test_factory_ui_views.Page", "test_factory_design.Gallery",
        "test_factory_agentapi.AgentConsole", "test_factory_agentapi.AgentAPI", "test_factory_web.ServedShot", "test_factory_hostile.InTheBrowser",
        "test_factory_settings_ui.SettingsPage", "test_factory_settings_ui.SettingsBrowser",
        "test_art_card_pair.Check", "test_board_mount.ExtraMount", "test_board_slots.Slots", "test_critique.InABrowser",
        "test_design_lint.OverflowGate", "test_design_surfaces.Xray", "test_design_works.Rendered",
        "test_flow.InABrowser", "test_fmshot.Diff", "test_fmshot.InABrowser", "test_lanes.DomSvgBoxExtraction",
        "test_library.ShaderLooks", "test_live_net_kit.Network", "test_live_page.Page", "test_motion_verify.Sample",
        "test_panels.Project", "test_panels.TreatmentContrast", "test_panels_html.Browser", "test_perf_bench.Bench",
        "test_readme.LaunchGuard", "test_readme.Diagram", "test_readme_figures.Rendered", "test_scene_verify.Soak",
        "test_shot.FullPage", "test_shot.ConsoleErrors", "test_showcase.Renders", "test_showpieces.CityBrowser",
        "test_live_offkit.KitViews", "test_showpieces.OneFileBrowser", "test_showpieces.GraphBrowser",
        "test_site.Header", "test_site_build.CardsPage", "test_site_build.WorksPage",
        "test_site_hero.Session", "test_site_landing.Landing", "test_site_sections.Built", "test_site_sections.ProvingLayout",
        "test_small_cards.ExamplesRendered", "test_smoke.SmokeInABrowser", "test_smoke_profiles.ProfilesInABrowser",
        "test_stories.InABrowser",
    }


def _browser_limit():
    return max(1, min(3, usable_cpus(_cgroup_dir()) // 4))


def _local_place(gate, deadline, wait_until):
    """Local fallback and browser admission share the remaining job and queue budgets."""
    remaining = deadline - time.time() if deadline is not None else 3600.0
    if wait_until is not None:
        remaining = min(remaining, wait_until - time.monotonic())
    if ENDED or remaining <= 0 or (deadline is not None and deadline - time.time() < 1):
        return False
    return gate.acquire(timeout=remaining)


def _local_browser(cid, deadline, wait_until, busy):
    """Local dispatch only. A remote attempt spends no browser place on this host.
    Keep the original job and queue deadlines, including on a fallback to local execution."""
    if not fcntl or not _browser_job(cid):
        return None, ""
    start = time.monotonic()
    until = start + (deadline - time.time() - 1 if deadline is not None else 3600)
    limited = wait_until is not None and wait_until < until
    folder = _slot_folder()
    if folder is None:
        return None, ADMISSION_STOP
    names = tuple(f"browser{i}" for i in range(_browser_limit()))
    end = wait_until if limited else until
    while not ENDED and time.monotonic() < end:
        try:
            slot = _take(folder, names, strict=True)
        except OSError:
            return None, ADMISSION_STOP
        if slot:
            break
        if busy is not None:
            busy()
            busy = None
        _slot_sleep(0.02, end)
    else:
        slot = None
    got = time.monotonic()
    WAITED[cid] = WAITED.get(cid, 0.0) + got - start
    WAIT_SPANS.append((start, got))
    if slot:
        return slot[1], ""
    return None, NOT_STARTED if ENDED or (deadline is not None and not limited) else ADMISSION_STOP


def run_one(cid, k, timeout=480, deadline=None, small=False, joins=None, narrow=False, est=None, *, local_lead=False):
    """T-3252: the class runs in one of the machine's CPU slots; waiting for it counts against neither its timeout nor
    its recorded time, and the run's deadline still applies once it starts. T-4247: small (the run's selection is at
    most EXPRESS_CLASSES classes) lets it take an express slot; the seconds it waited are kept in WAITED.
    T-11091: with workers, a class first tries a free worker slot (waiting for a local slot by polling for either); one
    lost to a worker or red there reruns here, and a pass here that was red there marks the worker suspect. T-11383: a
    worker is tried only when its expected finish beats the local queue's (Pool.take); est is the class's local seconds."""
    # Match _run_one's one-second floor before touching any marker, slot or worker.
    if ENDED or (deadline is not None and deadline - time.time() < 1):
        return cid, 1, NOT_STARTED, 0, 0.0
    pool = WORKER_POOL[0] if WORKER_POOL else None
    started, gate, lease, there = False, None, None, False
    wait_until = vouched = None  # vouched: a worker's green that runs here too (T-11385)
    if pool is not None:
        gate = WORKER_GATE[0]
        # The operator supplies exact IDs. Keep admission, deadlines and the real local result.
        repeat_here = cid in ALONE or cid in (_env("SAMPO_TEST_REPEAT_LOCAL") or "").split(",")
        held = False
        began = time.monotonic()
        # T-3913: one queue budget across worker selection, busy-box retries and local slots.
        # T-15752: SMALL_WAIT for each minute the run has left, at least one: a busy host dropped tests of a run with 20 minutes to go.
        share = max(1.0, (deadline - time.time()) / 60) if deadline is not None else 1.0
        wait_until = began + SMALL_WAIT * share if small else None
        while not ENDED and (deadline is None or deadline - time.time() >= 1):
            poll = WORKER_POLL_S
            if wait_until is not None:
                poll = min(poll, wait_until - time.monotonic())
                if poll <= 0:
                    break
            if not (local_lead or repeat_here) and (lease := pool.take(cid, est, time.monotonic() - began)) is not None:
                if hasattr(lease, "wait_until"):
                    lease.wait_until, lease.deadline = wait_until, deadline
                break
            if not repeat_here and getattr(pool, "first", False) and pool.serves(cid):  # T-11509: workers first: no local slot while a worker may take it
                time.sleep(poll)
                continue
            if gate.acquire(timeout=poll):
                held = True
                break
        if held and repeat_here:
            sys.stderr.write(f"run.py: {cid} runs here: " + ("it is looked at once more alone\n" if cid in ALONE else
                                                             "same worker failure and local pass in both prior runs\n"))
        elif held and (why := pool.browser_reason(cid)):  # T-12429: a browser class routed here says why
            ROUTED_LOCAL[cid] = why  # kept in the run's record (record_run), not only on stderr
            sys.stderr.write(f"run.py: {cid} runs here: {why}\n")
        if lease is not None:
            try:
                if joins and not joins.start(cid):
                    return cid, 0, DEFERRED, 0, 0.0
                started = True
                res = _run_remote(pool, lease, cid, k, timeout, deadline, est)
            finally:
                lease.release()
            if res is not None:  # T-11091 review 4 F1: no joins.done here, so no green marker under the local tree's digest
                REMOTE_RAN.add(cid)
                if cid not in REMOTE_COVER or not _recheck_due(cid):
                    return res
                vouched = res
            there = res is None and not lease.nofree  # sent there and not run for want of a slot: a red there is the worker's to answer for
            if wait_until is not None and hasattr(lease, "wait_until"):
                wait_until = lease.wait_until  # excludes time actually running the remote class
            held = _local_place(gate, deadline, wait_until)
        gate = gate if held else None

    def yield_place():
        nonlocal gate
        gate.release()
        gate = None

    def compared(slot):
        """T-11385: the class here beside the worker's green. A green or a second red here is this run's result. A look that
        was cut short says nothing: the worker's green stands for this run and is not kept."""
        red = key = None
        load = 0.0  # the highest at a red: past LOAD_BAR two reds are a doubt, not a catch (_look_alone settles it)
        wmod = sampo_helper().workers()
        for _ in range(2):
            res = _run_one(cid, k, timeout, deadline, slot)
            if res[1] < 0 or res[2] in UNSTARTED or deadline_stop(res) or ended_stop(res):
                REMOTE_COVER.pop(cid, None)
                if red is None:
                    return vouched
                res = red  # red here once and no second word: red it is. No proof, but its trust stays off with the doubt
                sys.stderr.write(f"run.py: {cid}: worker {lease.name} called it green, it was red here once and could not be "
                                 f"looked at again: its greens are not kept until {TAKE_BACK % lease.name}\n")
                break
            if res[1] == 0:
                if key:
                    with contextlib.suppress(OSError):  # unwritten, the doubt stays: classes run again for nothing, no more
                        wmod.settle(lease.name, key)
                break
            load = max(load, load_per_cpu())
            if red is not None and load > LOAD_BAR:
                DOUBTED[cid] = lease.name, key
                sys.stderr.write(f"run.py: {cid}: worker {lease.name} called it green and it is red here twice, on a loaded "
                                 f"machine ({load:.1f} per CPU): it is looked at once more alone\n")
            elif red is not None:
                CAUGHT.add(lease.name)
                pool.distrust(lease, f"called {cid} green, red here")
                sys.stderr.write(f"run.py: {cid}: worker {lease.name} called it green and it is red here, twice: none of its "
                                 f"greens is kept until {TAKE_BACK % lease.name}\n")
            else:
                with contextlib.suppress(OSError):
                    key = wmod.doubt(lease.name, f"{cid} was red here after its green there, and not looked at twice")
            red = res
        for kept in (REMOTE_COVER, REMOTE_BY, REMOTE_TRUST):
            kept.pop(cid, None)
        REMOTE_RAN.discard(cid)
        return res

    browser, stop = None, ""
    try:
        if not ENDED and (pool is None or gate is not None) and (deadline is None or deadline - time.time() >= 1):
            # A contended browser must not occupy the last place for ordinary local work.
            local = gate
            browser, stop = _local_browser(cid, deadline, wait_until, yield_place if local is not None else None)
            if not stop and local is not None and gate is None and _local_place(local, deadline, wait_until):
                gate = local
        # Worker selection, remote work and both local gates share one deadline.
        wait = deadline - time.time() if deadline is not None else 3600.0
        if stop or ENDED or wait < 1 or (pool is not None and gate is None):
            if vouched is not None:  # T-11385: no place here to look again: green for this run, and not kept
                REMOTE_COVER.pop(cid, None)
                return vouched
            reason = stop or (NOT_STARTED if ENDED or wait < 1 else ADMISSION_STOP)
            res = cid, 1, reason, 0, 0.0
            if started and joins:
                joins.done(res)
            return res
        t = time.monotonic()
        options = {} if wait_until is None else {"slot_cap": max(0.0, wait_until - t)}
        with cpu_slot(wait, small=small, low=is_low(), narrow=narrow, **options) as slot:
            got = time.monotonic()
            WAITED[cid] = WAITED.get(cid, 0.0) + got - t
            WAIT_SPANS.append((t, got))  # T-4582: kept apart for the wall-clock wait (list.append is atomic across threads)
            try:
                if joins and not started and not joins.start(cid):  # T-4267: another run is running this class on these inputs: wait for it later
                    return cid, 0, DEFERRED, 0, 0.0
                res = _run_one(cid, k, timeout, deadline, slot) if vouched is None else compared(slot)
                if joins and res is not vouched:
                    joins.done(res)
                if there and res[1] == 0:  # red there, green here: the class is this worker's; a lost one was marked already
                    if pool.remote_red(lease, cid):
                        sys.stderr.write(f"run.py: {cid} was red on worker {lease.name}, green here: it stays here on that worker\n")
                return res
            finally:
                if slot is not None:  # T-4570: the slot-seconds this class took, for the run's record
                    HELD[cid] = HELD.get(cid, 0.0) + time.monotonic() - got
    finally:
        if browser is not None:
            os.close(browser)
        if gate is not None:
            gate.release()


# T-4720: ending what a test left running. The same reading and ending is in plugin/lib/sampo/lanes.py (proc_table,
# proc_facts, under, holders, end_procs, _family), kept as a second copy because this file must run alone (an install
# has no tests folder, a checkout's lib is not on this file's path); test_leftover_procs.OneAnswer holds the two alike.
HAS_PROC = os.path.isdir("/proc/self")  # macOS has none: processes are read through lsof and ps there


def _undeleted(path):
    """T-4720: Linux reads a working folder that was removed as '<path> (deleted)'."""
    return path[:-10] if path.endswith(" (deleted)") else path


def _tool(argv, timeout=10, ok=(0,)):
    """T-4720: a program's stdout, or None when it isn't there, times out or exits with a code not in `ok`."""
    try:
        got = subprocess.run(argv, capture_output=True, text=True, errors="replace", timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return got.stdout if got.returncode in ok else None


def _lsof_table(uid):
    """T-4720: where there is no /proc (macOS): [(pid, working folder)] of the user's processes from lsof, or None."""
    out = _tool(["lsof", "-a", "-u", str(uid), "-d", "cwd", "-Fpn"], timeout=60, ok=(0, 1))
    if out is None:
        return None
    table, pid = [], None
    for line in out.splitlines():
        if line.startswith("p") and line[1:].isdigit():
            pid = int(line[1:])
        elif line.startswith("n") and pid is not None:
            table.append((pid, line[1:]))
            pid = None
    return table


def proc_table(root=None, uid=None):
    """T-4720: [(pid, working folder)] of this user's processes, never another user's; None when nothing can read them
    (no /proc and no lsof), so the caller ends nothing. root and uid are for tests."""
    uid = os.getuid() if uid is None else uid
    root = root or "/proc"
    if root == "/proc" and not HAS_PROC:
        return _lsof_table(uid)
    try:
        names = os.listdir(root)
    except OSError:
        return None
    table = []
    for name in names:
        if not name.isdigit():
            continue
        d = os.path.join(root, name)
        try:
            if os.stat(d).st_uid != uid:
                continue
            table.append((int(name), _undeleted(os.readlink(os.path.join(d, "cwd")))))
        except OSError:  # gone, or not readable: not ours to end
            continue
    return table


def _family():
    """This process and its ancestors: never ended, whatever folder they stand in. Through /proc one stat read per
    ancestor; without it (macOS) one `ps -A` for them all. None when an ancestor can't be read at all (no /proc and no
    ps): the family is then unknown, and holders names nothing, as lanes._family does."""
    fam, pid = {os.getpid(), os.getppid()}, os.getppid()  # T-6231: the walk starts at the parent, as lanes._family does
    parents = None
    for _ in range(64):
        try:
            with open(f"/proc/{pid}/stat") as f:
                pid = int(f.read().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            if parents is None:
                out = _tool(["ps", "-A", "-o", "pid=,ppid="])
                if out is None:  # T-6231: an unreadable ps is not the end of the chain: the family is unknown
                    return None
                parents = {}
                for line in out.splitlines():
                    a = line.split()
                    if len(a) == 2 and a[0].isdecimal() and a[1].isdecimal():
                        parents[int(a[0])] = int(a[1])
            pid = parents.get(pid, 0)
        if not pid or pid in fam:
            break
        fam.add(pid)
    return fam


def _terminal(link):
    return link.startswith(("/dev/pts/", "/dev/tty", "/dev/console"))


def proc_facts(pids, proc=None):
    """T-4720: {pid: (has a terminal, same mount namespace as this process, command name)} for these pids; a pid that is
    gone is left out; None when nothing can read them (no /proc and no ps), so the caller ends nothing. A terminal is
    the controlling one or one of stdin, stdout or stderr: that process is a person's (a shell, an editor, a claude
    session), never a leftover. A mount namespace that differs or can't be read is another sandbox's: its /tmp is not
    ours (a path that reads as deleted here may be live there). Same read as plugin/lib/sampo/lanes.py's."""
    if not pids:
        return {}
    if proc is None and not HAS_PROC:
        out = _tool(["ps", "-o", "pid=,tty=,comm=", "-p", ",".join(str(p) for p in pids)], ok=(0, 1))
        if out is None:
            return None
        facts = {}
        for line in out.splitlines():
            a = line.split(None, 2)
            if len(a) >= 2 and a[0].isdecimal():
                facts[int(a[0])] = (a[1] not in ("?", "??", "-"), True, os.path.basename(a[2].strip()) if len(a) > 2 else "")
        return facts
    proc = proc or "/proc"
    try:
        mine = os.readlink(f"{proc}/self/ns/mnt")
    except OSError:
        mine = None
    facts = {}
    for pid in pids:
        d = f"{proc}/{pid}"
        try:
            with open(d + "/stat") as f:
                stat = f.read()
        except OSError:
            continue
        try:
            tty = int(stat.rsplit(")", 1)[1].split()[4]) != 0
        except (IndexError, ValueError):
            tty = True  # can't tell: a person's until shown otherwise
        for fd in (0, 1, 2) if not tty else ():
            with contextlib.suppress(OSError):
                tty = tty or _terminal(os.readlink(f"{d}/fd/{fd}"))
        try:  # T-6380: as lanes.py's copy: an unreadable namespace of this process proves no pid ours (fail closed)
            same = mine is not None and os.readlink(d + "/ns/mnt") == mine
        except OSError:
            same = False
        facts[pid] = (tty, same, stat[stat.find("(") + 1:stat.rfind(")")])
    return facts


def under(*folders):
    """T-4720: a test on a path: is it one of these folders or inside one (a name that only starts alike is not)."""
    roots = set()
    for f in folders:
        if f and os.path.realpath(f) != os.sep:  # never the root: that would name every process
            roots.update((f.rstrip(os.sep), os.path.realpath(f)))

    def match(path):
        return any(path == r or path.startswith(r + os.sep) for r in roots)
    return match


def holders(match, table=None, facts=None, fds=False, ns=False, note=None):
    """T-4720: [(pid, folder)] of this user's processes whose working folder satisfies match (and, with fds on Linux,
    whose open files do) and that are not a person's: never this process or its ancestors, never one with a terminal
    (proc_facts), and with ns on never one in another mount namespace. note, when given, is filled {pid: (folder, command,
    has a terminal)} for every process that was judged. table and facts (a function of pids) are for tests; None reads
    the machine, and a machine that can't be read names nothing. Same answer as plugin/lib/sampo/lanes.py's holders."""
    live = table is None
    table = proc_table() if live else table
    if table is None:
        return []
    skip = _family()
    if skip is None:  # the family can't be read: nothing is named, as lanes.holders does
        return []
    found = {pid: path for pid, path in table if pid not in skip and match(path)}
    if fds and live and HAS_PROC:  # a process that left the folder but still holds a file in it
        for pid, _ in table:
            if pid in found or pid in skip:
                continue
            try:
                for fd in os.listdir(f"/proc/{pid}/fd"):
                    with contextlib.suppress(OSError):
                        link = _undeleted(os.readlink(f"/proc/{pid}/fd/{fd}"))
                        if link.startswith(os.sep) and match(link):
                            found[pid] = link
                            break
            except OSError:
                continue
    if not found:
        return []
    ordered = [(pid, found[pid]) for pid, _ in table if pid in found]  # the table's order, as lanes.holders names them
    got = (proc_facts if facts is None else facts)([pid for pid, _ in ordered])
    if got is None:
        return []
    out = []
    for pid, path in ordered:
        tty, same, comm = got.get(pid, (False, True, ""))  # a pid with no entry is gone
        if ns and not same:
            continue
        if note is not None:
            note[pid] = (path, comm, tty)
        if not tty:
            out.append((pid, path))
    return out


def end_procs(find, grace=3.0, poll=0.1, sleep=time.sleep, kill=None):
    """T-4720: SIGTERM what find() names, SIGKILL what is left after grace s, and read again so a process that forked a
    replacement meanwhile goes too; bounded (grace, then three more rounds). find() is read afresh each round, so a pid
    that is gone or reused is not signalled by an old list. Returns the pids signalled; find() None ends nothing."""
    sent = set()
    kill = kill or os.kill  # at call time, not as a default: main() installs the pid guard (killguard) after this def runs

    def signal_all(sig):
        found = find()
        for pid, _ in found or ():
            with contextlib.suppress(OSError):  # gone already, or not ours
                kill(pid, sig)
                sent.add(pid)
        return bool(found)

    if not signal_all(signal.SIGTERM):
        return sent
    end = time.monotonic() + grace
    while time.monotonic() < end:
        sleep(poll)
        if not find():
            return sent
    for _ in range(4):
        if not signal_all(signal.SIGKILL):
            break
        sleep(poll)
    return sent


OWN_FOLDERS = set()  # T-4720: the class folders this run made and still holds (their lock is ours, so held() reads True)
RUN_TMP = None  # T-12837: this pass's own folder in the temp root (fmtest-<pid>-run-…): every folder the pass makes (a class's,
# its bytecode's) is inside it, and the whole of it ends with the pass. None when there is none: folders go in the temp root.


def clear_folder(tmp, deep=False, lock=None):
    """T-4720: end what still lives in a test folder, then remove it (shutil.rmtree alone leaves a detached hook looping
    in the deleted folder). On Linux one /proc scan (about 5 ms; deep also reads open files, about 60 ms on a busy
    machine) and a stat read per hit. Without /proc (macOS) every read is an lsof over all processes, so nothing is read
    per class: end_run and the next run's sweep do that, once each. deep forces the read. T-4728: the caller's own lock
    (the one hold() took) is held while its processes end, then closed, then the folder goes: the lock outlives the
    processes it guards, so a sweep never sees the folder free while something still runs in it."""
    if HAS_PROC or deep:
        with contextlib.suppress(Exception):  # cleaning up never fails a class
            end_procs(lambda: holders(under(tmp), fds=deep))
    if lock:
        lock.close()
    shutil.rmtree(tmp, ignore_errors=True)


def end_run(base=None):
    """T-4720: at this run's end, what its own class folders (fmtest-<this pid>-*) still hold, open files too.
    T-4728: a folder another live run holds is not ours: a pid reused in another pid namespace that shares this temp root
    names the same prefix, and its lock says whose it is. Our own folders read as held too (our lock), so they are named."""
    base = base or tempfile.gettempdir()
    prefixes = tuple({os.path.join(b, f"{TMP_PREFIX}{os.getpid()}-") for b in (base, os.path.realpath(base))})
    own = {os.path.realpath(d) for d in OWN_FOLDERS} | set(OWN_FOLDERS)
    if RUN_TMP:  # T-12837: the pass's own folder is ours too: whatever its processes hold ends with the pass
        own.update((RUN_TMP, os.path.realpath(RUN_TMP)))

    def mine(p):
        for pre in prefixes:
            if p.startswith(pre):
                top = pre + p[len(pre):].partition(os.sep)[0]
                return top in own or not held(top)
        return False

    with contextlib.suppress(Exception):
        end_procs(lambda: holders(mine, fds=True))


@contextlib.contextmanager
def run_parent():
    """T-12837: this pass's own folder in the temp root, made before the pass and removed after it: what the pass makes in
    the shared temp root is this one folder, and it ends with the pass however the pass ends (a kill leaves the folder
    named for the dead pid, which the next run's sweep removes). With no folder (the maker failed) the pass goes on as
    before, its folders made in the temp root directly."""
    global RUN_TMP
    try:
        RUN_TMP = tempfile.mkdtemp(prefix=f"{TMP_PREFIX}{os.getpid()}-run-")
    except OSError as e:  # T-3236: a pass without a folder still runs; its classes fail by name if the maker stays failed
        sys.stderr.write(f"run.py: no run folder this pass ({e.strerror}): the run's folders go in the temp root\n")
        yield
        return
    _PYC.pop("dir", None)  # T-9578: an earlier pass of this process compiled into the folder that went with its parent
    lock = hold(RUN_TMP)  # T-4728: a sweep of another pid namespace keeps a folder a live run sits in, however its pid reads
    try:
        yield
    finally:
        if lock:
            lock.close()
        folder, RUN_TMP = RUN_TMP, None
        shutil.rmtree(folder, ignore_errors=True)  # T-12837: the pass's folders go with the pass, whatever is still in them


def _last_line(r):
    """T-4399: a class result's last line: the run.py line _run_one appends (a class's output above it may quote a
    nested run's text, so the text anywhere in err does not count)."""
    return r[2].rstrip().rsplit("\n", 1)[-1] if r[2] else ""


def ended_stop(r):
    """T-4399: whether a class result is one the run's end from outside stopped: killed at the end."""
    return bool(ENDED) and _last_line(r).startswith(f"run.py: {r[0]} still running when the run was {ENDED_TEXT} ")


SHORT_RUN_S, SHORT_RUN_CLASSES = 100, 2  # T-4262: under the Bash tool's 120 s limit, which killed such runs with no output


def default_deadline(classes, cap):
    """T-4262: the deadline a run gets when none is asked for: 8 class timers, at least 600 s; a run of at most two
    classes gets SHORT_RUN_S, so it finishes or says what it did inside the harness's limit (its output is kept)."""
    return SHORT_RUN_S if classes <= SHORT_RUN_CLASSES else max(8 * cap, 600)


def whole_deadline(classes, times, workers, cap):
    """Size only an unbudgeted full run. A class-to-methods dict supplies exact IDs after discovery.
    Keep the usual class timers, margin and one-day sizing cap when given only class names too."""
    floor = default_deadline(len(classes), cap)
    if len(classes) <= SHORT_RUN_CLASSES:
        return floor
    need = _whole_cost(classes, times, workers, discovered=True)
    return max(floor, math.ceil(min(86400, 1.5 * need["seconds"] / need["slots"])))


def _proof_head(jobs, promoted, workers, pool, end):
    """Give a likely witness a short start before remote leases that outlive a confirmed failure."""
    head = []
    if not promoted or pool is None or getattr(pool, "first", False) or end - time.time() < 30:
        return head
    for job in jobs[:min(4, workers)]:
        if job not in promoted:
            break
        head.append(job)
    return head if len(head) < len(jobs) else []


def _browser_submit(ex, go, mixed):
    """Limit a wave's browser workers without filling the executor with semaphore waiters.
    One Chrome family per test interpreter, even for split methods. Use the same executor
    and admission path, with a separate result for every job (including a raised exception)."""
    from collections import deque
    limit = _browser_limit()
    if mixed:  # leave a thread for ordinary jobs while browser slots are held by another runner
        limit = min(limit, max(1, ex._max_workers - 1))
    pending, lock, active = deque(), threading.Lock(), 0

    def drain():
        nonlocal active
        while True:
            with lock:
                if not pending:
                    active -= 1
                    return
                job, result = pending.popleft()
            if result.set_running_or_notify_cancel():
                try:
                    result.set_result(go(job))
                except BaseException as error:
                    result.set_exception(error)

    def submit(job):
        nonlocal active
        future = concurrent.futures.Future()
        with lock:
            pending.append((job, future))
            if active >= limit:
                return future
            active += 1
        ex.submit(drain)
        return future

    return submit


def _submit_jobs(ex, go, jobs, owner, head=()):
    """Measure live latency before other jobs in this wave can compete for the host.

    Keep the same executor, admission, deadline, result order and verdicts. Use the
    owning class so a split benchmark still measures one job at a time.
    """
    # A sibling can exhaust the cgroup's CPU quota between two animation frames even
    # when host load is low. Measure the frame budgets in the same quiet window.
    gallery = "test_factory_design.Gallery"
    frame_jobs = {gallery, gallery + ".test_the_frame_budget_at_phone_width",
                  gallery + ".test_the_light_follows_the_pointer_inside_the_frame_budget"}
    quiet = {}
    for i, job in enumerate(jobs):
        if owner(job) == "test_speed_promises.Live" or job in frame_jobs:
            quiet[i] = ex.submit(go, job)
            quiet[i].result()

    # One browser can go straight to run_one. It still needs its shared slot, as do the quiet jobs above.
    browsers = {job for i, job in enumerate(jobs) if i not in quiet and _browser_job(job)}
    browser = _browser_submit(ex, go, len(browsers) < len(jobs) - len(quiet)) if len(browsers) > 1 else None

    def submit(job):
        if browser and job in browsers:
            return browser(job)
        return ex.submit(go, job)

    if head:
        # The quiet jobs above retain their own window. A green or slow leader
        # cannot hold the rest of the queue for more than four seconds.
        for i, job in enumerate(head):
            if i not in quiet:
                quiet[i] = submit(job)
        concurrent.futures.wait(list(quiet.values()), timeout=4)
    return [(job, quiet[i] if i in quiet else submit(job)) for i, job in enumerate(jobs)]


def progress_lines(pairs, owner, out):
    """T-4479: one line as each class finishes (its last job's: 'run.py: progress: N of M classes finished'), so a
    caller that streams the run sees it move; the results themselves keep their order (the caller reads them after)."""
    jobs = {f: j for j, f in pairs}
    left = {}
    for j, _ in pairs:
        left[owner(j)] = left.get(owner(j), 0) + 1
    secs, pending, done = {}, set(), 0
    stopped, deferred = set(), set()
    last = time.monotonic()
    for returned, fut in enumerate(concurrent.futures.as_completed(jobs), 1):
        c = owner(jobs[fut])
        result = fut.result()
        secs[c] = secs.get(c, 0.0) + result[4]
        # A shutdown drains the queue with placeholder results. Use the final report's
        # classification even when the last result for a split happens to be green.
        if result[2] == DEFERRED:
            deferred.add(c)
        elif result[1]:
            _, cut = split_failures([result])
            if cut:
                stopped.add(c)
            else:
                pending.add(c)  # load retries can still change the final verdict
        left[c] -= 1
        now = time.monotonic()
        if left[c] == 0:
            note = " [nonzero exit, verdict pending]" if c in pending else ""
            if c in stopped or c in deferred:
                if not note:
                    continue  # one summary for the whole queue
                out.write(f"run.py: progress: incomplete class {c}{note}\n")
            else:
                done += 1
                out.write(f"run.py: progress: {done} of {len(left)} classes finished (last: {c}, {secs[c]:.0f} s){note}\n")
            out.flush()
            last = now
        elif now - last >= 30:
            # One large split can keep every worker busy for minutes. Report
            # actual returns only. The class and suite verdicts are still pending.
            out.write(f"run.py: progress: {returned} of {len(jobs)} jobs returned (last split: {c})\n")
            out.flush()
            last = now
    if stopped or deferred:
        out.write(f"run.py: progress: {done} of {len(left)} classes finished "
                  f"({len(stopped)} stopped, {len(deferred - stopped)} deferred)\n")
        out.flush()


def rerun_hint(deadline):
    """T-4262: the line a stopped run without --deadline prints: the flag that lets the classes it cut finish."""
    return f"run.py: rerun with --deadline {2 * deadline} to let the classes it stopped finish (T-4262)\n"


def deadline_stop(r):
    """T-1809 (T-4399: matched on the last line, as ended_stop is): whether the run's --deadline killed this class."""
    return _last_line(r).startswith(f"run.py: {r[0]} still running at the run's deadline ")


def _wait_class(p, timeout):
    """T-4399: p.wait(timeout=timeout), but read every ENDPOLL_S whether the run was ended from outside: then it raises
    TimeoutExpired at once, as a cap's kill does (the caller says which). The class's output is a file (T-4758), so
    nothing is read here."""
    end = time.monotonic() + timeout
    while True:
        try:
            return p.wait(timeout=max(0.01, min(end - time.monotonic(), ENDPOLL_S)))
        except subprocess.TimeoutExpired:
            if ENDED or time.monotonic() >= end:
                raise


WARM = {}  # T-12435: the run's warm worker pool (warmpool.py), made on the first class when SAMPO_TEST_WARM=1
WARM_LOCK = threading.Lock()


def warm_pool():
    """T-12435: this run's warm worker pool, or None: SAMPO_TEST_WARM=1 turns it on (off by default); a sandboxed class
    (its own namespace) and a covered class (the venv's python) are always started the plain way; run.py copied without
    warmpool.py has none."""
    if _env("SAMPO_TEST_WARM") != "1" or SANDBOX or COVER_PY:
        return None
    with WARM_LOCK:
        if "pool" not in WARM:
            try:
                # Only the helper that shipped with this runner can implement its fork protocol.
                # A copied runner may still see an unrelated checkout on PYTHONPATH.
                path = os.path.join(HERE, "warmpool.py")
                if not stat.S_ISREG(os.lstat(path).st_mode):
                    raise ImportError("no local worker helper")
                spec = importlib.util.spec_from_file_location("warmpool", path)
                warmpool = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(warmpool)
                WARM["pool"] = warmpool.Pool()
            except (ImportError, OSError):
                WARM["pool"] = None
        return WARM["pool"]


def warm_start(args, env, errf):
    """T-12435: the class started as a fork of the warm worker (the same BOOT, the same argv after it, stdout and stdin
    on /dev/null, stderr in errf), as a Popen-shaped handle; None when there is no pool or the worker cannot be reached
    (the caller then starts the class with Popen, so a pool failure never fails a class)."""
    pool = warm_pool()
    if pool is None:
        return None
    try:
        return pool.spawn(["0", *args], env, HERE, errf.fileno(), BOOT)
    except Exception as e:
        sys.stderr.write(f"run.py: the warm worker did not start the class (T-12435), starting it the plain way: {e}\n")
        return None


def _class_stderr(text):
    """T-14489: leave nested timing reports readable, but reserve control lines for the parent."""
    return re.sub(r"(?m)^(?=run\.py: (?:\S+ still running |stopped at its deadline|ended from outside \()|INCOMPLETE \(|  not run class: )",
                  "[test output] ", text)


HOME_LEAK = "HOME/.git appeared while running"


def _absent_home_git():
    """Track the inherited home, never a HOME the child substitutes. Never remove anything."""
    path = os.path.abspath(os.path.expanduser("~/.git"))
    return None if os.path.lexists(path) else path


def _run_one(cid, k, timeout, deadline, slot):
    """T-1808: a class still running after timeout s is killed and fails by name, with every thread's stack
    (faulthandler's stacks on SIGUSR2, T-7361); its own session, so a child holding the pipes dies with it. T-1809: the run's
    deadline (an epoch) shortens that, and a class not started by then fails as NOT_STARTED."""
    home_git = _absent_home_git()
    t0 = time.time()
    why = f"still running after {timeout}s: killed (T-1808)"
    if ENDED:  # T-4399: the run was ended from outside: this class is not started
        return cid, 1, NOT_STARTED, 0, 0.0
    if deadline is not None:
        if deadline - t0 < 1:  # review: round() of under 0.5 s left would start the class and kill it at once
            return cid, 1, NOT_STARTED, 0, 0.0
        if deadline - t0 < timeout:  # review: said apart from the per-class cap
            timeout = round(deadline - t0)
            why = f"still running at the run's deadline ({timeout}s in): killed (T-1809)"
    extra = [a for x in k for a in ("-k", x)]
    try:
        # T-2019: whatever the class leaks goes with it; T-12837: inside this pass's own folder when it has one
        tmp = tempfile.mkdtemp(prefix=f"{TMP_PREFIX}{os.getpid()}-", dir=RUN_TMP)
    except OSError as e:  # T-3236: /tmp out of space or inodes fails this class by name, not the whole run
        return cid, 1, f"run.py: couldn't make the class's temp folder: {e}\n", 0, 0.0
    OWN_FOLDERS.add(tmp)
    lock = rec = None
    try:  # T-4728: an exception before the class runs (the lock, the env, the spawn) leaks neither the lock nor the folder
        lock = hold(tmp)  # a sweep from another run (or pid namespace) never takes a folder a class is running in
        argv, env = [sys.executable, "-X", "faulthandler", "-c", BOOT, "0" if SANDBOX else str(os.getpid()), "-q", cid,
                     *extra], child_env(tmp, cid)
        env[SLOT_ENV] = "none" if slot is None else str(slot)  # T-3442: with no slot too, its runs never queue again
        env["RUNPY_CPU"] = os.path.join(tmp, ".runcpu")  # T-3757: what the class's processes cost, written as it exits
        if yields_to_a_land():
            env["RUNPY_IDLE"] = "1"
        env["RUNPY_TESTS"] = os.path.dirname(os.path.abspath(__file__))  # T-5900: where BOOT finds killguard
        cap = mem_cap_mb()
        if cap:  # T-6926: BOOT caps each of the class's processes at this much data
            env["RUNPY_MEM"] = str(cap)
        if COVER_PY:  # T-3593: its processes append the repo files they read here, the venv's python first on PATH
            env["RUNPY_COVER"] = os.path.join(tmp, ".runcover")
            env["PATH"] = os.path.dirname(COVER_PY[0]) + os.pathsep + env.get("PATH", os.defpath)
        # T-14631: a job sandbox (--sandbox) is a user namespace of its own, so it gets the host's root-owner record. A plain
        # class runs where this run does: on the host ideas.safe_root reads the owners as they are, and in a fenced session
        # the fence has put the same record there (SafeRootHere in test_fence.py covers it).
        rec = root_record_fd() if SANDBOX else None
        if SANDBOX:  # its own pid namespace: it dies with bwrap (--die-with-parent), not by a parent pid check
            argv, env = sandboxed(argv, tmp, env, rec)
        # T-4758: its stderr goes to a file, not a pipe: a process the class leaves behind in its own session keeps the pipe
        # open, and without a subreaper (macOS) nothing ends it with the class, so the read of the pipe waited for the
        # class's whole timeout and, after the kill, for ever (RunSweeps took 1218 s there). A wait on the class itself ends
        # when the class does.
        errf = open(os.path.join(tmp, ".runerr"), "wb")
        try:
            p = warm_start(argv[6:], env, errf)  # T-12435: SAMPO_TEST_WARM=1 forks the class from the warm worker
            if p is None:
                guard = env.get("RUNPY_GUARD_INDEX")
                p = subprocess.Popen(argv, cwd=HERE, stdout=subprocess.DEVNULL, stderr=errf, stdin=subprocess.DEVNULL,
                                     start_new_session=True, env=env,
                                     pass_fds=((int(guard),) if guard else ()) + ((rec,) if rec is not None else ()))
        finally:
            errf.close()
            if rec is not None:  # the child holds its own copy; bwrap read the record when it set up the job
                os.close(rec)
                rec = None
    except BaseException:
        if lock:
            lock.close()
        if rec is not None:
            os.close(rec)
        shutil.rmtree(tmp, ignore_errors=True)
        OWN_FOLDERS.discard(tmp)
        raise
    LIVE_CLASSES.add(p.pid)  # T-4538: watch_parent kills it if this run's starter is gone
    tail = ""
    try:
        _wait_class(p, timeout)  # T-4758 (no pipes: a wait on the class) with T-4399's end poll
    except subprocess.TimeoutExpired:
        if ENDED:  # T-4399: named as the end's, not as a timeout's: 'not run', never 'failed'
            why = f"still running when the run was {ENDED_TEXT} ({signal.Signals(ENDED[0]).name}): killed (T-4399)"  # ended_stop reads this line
        # T-7361: the stacks by SIGUSR2 (the class goes on), then SIGKILL. SIGABRT made a core dump, and systemd-coredump
        # started a helper for each one (2012 in 6 h); a SIGKILL makes none
        p.send_signal(signal.SIGUSR2)
        time.sleep(STACK_WAIT_S)  # the handler writes the stacks to stderr before it returns; the kill waits for that
        kill_group(p.pid)
        p.wait()
        tail = f"\nrun.py: {cid} {why}\n"
        if why.endswith("(T-1808)"):  # T-14985: its own limit, not the run's deadline or an outside end
            TIMED_OUT.append((cid, round(time.time() - t0, 1)))
    else:  # passed or failed on its own: what it left in its process group goes now (no subreaper to sweep it on macOS)
        kill_group(p.pid)
    finally:
        LIVE_CLASSES.discard(p.pid)  # T-4538: after p.wait reaped it, so the pid cannot name another group
        if COVER_PY:
            with contextlib.suppress(OSError), open(os.path.join(tmp, ".runcover"), encoding="utf-8",
                                                    errors="surrogateescape") as f:
                COVERED[cid] = f.read()
        CPU.pop(cid, None)
        SPAWNS.pop(cid, None)
        with contextlib.suppress(OSError, ValueError), open(os.path.join(tmp, ".runcpu")) as f:
            CPU[cid] = float(f.read())
        with contextlib.suppress(OSError, ValueError, TypeError), open(os.path.join(tmp, ".runcpu.spawns")) as f:
            counts = json.load(f)
            if isinstance(counts, dict):
                SPAWNS[cid] = {k: max(0, int(counts.get(k, 0))) for k in SPAWN_KINDS}
        rss = 0
        ATTEMPTS.append((cid, CPU.get(cid), SPAWNS.get(cid, {})))
        with contextlib.suppress(OSError, ValueError), open(os.path.join(tmp, ".runcpu.rss")) as f:
            rss = int(float(f.read()))  # T-6926: the peak RSS of its largest process (KB; bytes on macOS)
        with contextlib.suppress(OSError), open(os.path.join(tmp, ".runerr"), encoding="utf-8", errors="replace") as f:
            tail = _class_stderr(f.read()) + tail  # T-4758: read before the folder goes
        clear_folder(tmp, lock=lock)  # T-4720: what a class's git hook left running in it ends first; T-4728: then the lock
        OWN_FOLDERS.discard(tmp)
    if cap and p.returncode:  # T-6926: a class that failed at its memory cap says so, with its peak and the knob
        mb = rss // (1 << 20 if sys.platform == "darwin" else 1 << 10)
        if mb >= cap * 0.9 or re.search(r"(?m)^(MemoryError|.*Cannot allocate memory|memory allocation of)", tail):
            tail += (f"\nrun.py: {cid} over its memory cap ({cap} MB of data a process, SAMPO_TEST_MEM_MB; 0 turns it "
                     f"off): peak RSS {mb} MB (T-6926)\n")
    err = tail
    # An assertion can quote another run, even a complete report. Count this child's
    # final unittest summary only. An interrupted child may have no summary.
    totals = re.findall(r"(?m)^-{10,}\r?\nRan ([0-9]{1,9}) tests? in [0-9]+(?:\.[0-9]+)?s\r?\n\r?\n"
                        r"(?:OK|FAILED)\b", err)
    count = int(totals[-1]) if totals else 0
    if home_git and os.path.lexists(home_git):
        # A concurrent class may also have seen this transition. Report the
        # observation without attributing authorship or retrying it away.
        return cid, 1, err + f"\nrun.py: {HOME_LEAK} {cid} (T-14474)\n", count, time.time() - t0
    return cid, p.returncode, err, count, time.time() - t0  # killed: negative


def kill_group(pid):
    """T-4897: SIGKILL a class's process group. Only ESRCH (the group is already gone) and EPERM (no group of ours to
    kill) mean there is nothing to do; any other errno is said on stderr with the pgid, as kill_orphans says it (T-4829),
    never swallowed. Never raises: a run's own cleanup must not stop the run's report."""
    try:
        os.killpg(pid, signal.SIGKILL)
    except OSError as e:
        if e.errno in (errno.ESRCH, errno.EPERM):
            return
        sys.stderr.write(f"run.py: killpg({pid}, SIGKILL) failed: errno {e.errno} ({e.strerror})\n")
        sys.stderr.flush()


def kill_orphans():
    """T-4829: SIGKILL each live class's group once its starter is gone. A killpg that fails is said on stderr with its
    errno and the pgid, not swallowed: CI's macOS orphan check reported only 'its class kept running'."""
    for pid in list(LIVE_CLASSES):
        try:
            os.killpg(pid, signal.SIGKILL)
        except OSError as e:
            sys.stderr.write(f"run.py: killpg({pid}, SIGKILL) failed: errno {e.errno} ({e.strerror})\n")
            sys.stderr.flush()


_WATCHING = []  # T-14535: the watch of the starter is armed (watch_parent's once-per-run mark)


def watch_parent(poll=PARENT_POLL_S):
    """T-4538: a run whose starter has exited (a check killed mid-run; nobody reads its result) ends now, its classes
    with it, so their CPU slots are freed. A run started detached on purpose sets SAMPO_KEEP_ORPHAN=1 and keeps going.
    The starter is compared with the one at startup, not with pid 1: a subreaper adopts an orphan, not init."""
    if _env("SAMPO_KEEP_ORPHAN") or _WATCHING:
        return
    _WATCHING.append(True)  # T-14535: armed once per run, whichever of the suite's paths calls first
    parent = _STARTER if _STARTER is not None else os.getppid()

    def watch():
        while True:
            time.sleep(poll)
            if os.getppid() != parent:
                _starter_gone()

    threading.Thread(target=watch, daemon=True, name="run-parent-watch").start()


_MARKERS_BEFORE = None  # main's snapshot while its run is active


def _starter_gone():
    """T-7682: os._exit skips main's leak check. A closed stderr pipe must never keep the orphan alive."""
    before = _MARKERS_BEFORE
    try:
        kill_orphans()
        end_run()  # T-4720: atexit does not run after os._exit
        if before is not None:
            _report_moved(before)
    finally:
        os._exit(1)


RUNLOCK = ".runlock"


def hold(folder):
    """T-4728: the open lock file a live run keeps on its temp folder (flock, released when the file closes or the process
    ends, however it ends); None where flock isn't there. A pid says nothing of a run in another pid namespace that shares
    this temp root (its pid reads as dead, or as another process's), a lock does."""
    if fcntl is None:
        return None
    f = None
    try:
        f = open(os.path.join(folder, RUNLOCK), "w")
        fcntl.flock(f, fcntl.LOCK_EX)
    except OSError:
        if f:  # T-14213: a lock that could not be taken is closed here, not left open until the garbage collector
            f.close()
        return None
    return f


def held(folder):
    """T-4728: True when a live run holds `folder`'s lock. A folder with no lock file is nobody's."""
    if fcntl is None:
        return False
    try:
        with open(os.path.join(folder, RUNLOCK)) as f:  # read only: it never creates the file
            try:
                fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
    except OSError:
        pass
    return False


def _runs_as_us(pid):
    """T-13534: whether pid is a process of this user, by its real uid in /proc. Where /proc can't say, no: the lock decides,
    and a live run always holds its lock."""
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                if line.startswith("Uid:"):
                    return int(line.split()[1]) == os.getuid()
    except (OSError, ValueError, IndexError):
        pass
    return False


def _our_folder(path):
    """T-13534: whether the folder is this user's own (its owner is this uid); one that can't be stat'ed is not."""
    try:
        return os.lstat(path).st_uid == os.getuid()
    except OSError:
        return False


def sweep(base=None):
    """T-2019: a run killed before its cleanup leaves its classes' temp dirs; the next run removes dead runs' ones.
    T-4728: dead means its pid is gone and nobody holds its lock; a removal is only ever a real folder directly under the
    temp root (never a link, never a name that resolves elsewhere)."""
    base = base or tempfile.gettempdir()
    dead = []
    root = os.path.realpath(base)
    for name in os.listdir(base):
        m = re.match(rf"(?:{TMP_PREFIX}|fmfork-)(\d+)-", name)  # T-3572: and a run's fork server's folder
        if not m:
            continue
        path = os.path.join(base, name)
        if os.path.islink(path) or os.path.dirname(os.path.realpath(path)) != root:
            continue
        try:
            os.kill(int(m.group(1)), 0)
            if not _runs_as_us(int(m.group(1))) and _our_folder(path) and not held(path):  # T-13534: a pid that signals but
                dead.append(path)  # is no process of this user (kthreadd on this box) can't be this user's run: the lock decides
        except ProcessLookupError:
            if not held(path):  # T-4728: a held folder is a live run's, so nothing in it is a leftover (T-4720)
                dead.append(path)
        except PermissionError:  # T-13534: the pid is no process this host can signal (a sandboxed run's pid 2 on the host, or
            # another user's): the lock decides, as for a pid that is gone. Another user's folder is never ours to remove.
            if _our_folder(path) and not held(path):
                dead.append(path)
        except (OverflowError, ValueError):
            pass  # a name whose number is no pid (a folder of ours can't be one): not a leftover
    if dead:  # T-4720: one read for all of them; a hook that outlived its run must not loop on in a removed folder
        with contextlib.suppress(Exception):
            end_procs(lambda: holders(under(*[d for d in dead if not held(d)]), fds=True, ns=True))  # another sandbox's /tmp is not a dead run's
    for d in dead:
        if not held(d):  # looked at again: a run may have taken the lock since the listing
            shutil.rmtree(d, ignore_errors=True)


# T-12837: the names the test folders of these prefixes are made under (a fixture's, a class's, a run's leftovers). A bare
# "tmp" is not here: any tool's tempfile.mkdtemp() folder would match it, and only the fixtures that made one are fixed.
STALE_PREFIXES = ("sampo-kith", "sweb", "run-test-cache", "kith-os", "kithd", "deliv", "fmtest-times")
STALE_S = 6 * 3600  # T-12837: a folder this old under one of those names is a leftover of a run that is not around


def sweep_stale(base=None):
    """T-12837: the test folders the known prefixes left in the shared temp root go at a run's start: an entry (folder or
    file) of this user whose name starts with one of STALE_PREFIXES and whose mtime is older than STALE_S is removed, so a
    RAM-backed /tmp does not fill with earlier runs' folders (3.3 GB of them helped OOM-kill the local engine). As sweep's
    rules: never a link, never a name that resolves elsewhere, and a folder a live run holds stays however old (T-4728).
    Returns the removed paths."""
    base = base or tempfile.gettempdir()
    root = os.path.realpath(base)
    cutoff = time.time() - STALE_S
    gone = []
    for name in os.listdir(base):
        if not name.startswith(STALE_PREFIXES):
            continue
        path = os.path.join(base, name)
        if os.path.islink(path) or os.path.dirname(os.path.realpath(path)) != root or not _our_folder(path):
            continue
        try:
            if os.stat(path).st_mtime >= cutoff:
                continue  # younger than 6 h: somebody's working folder, however the name reads
            if os.path.isdir(path) and held(path):
                continue  # a live run's lock (T-4728): not a leftover
        except OSError:
            continue  # gone or unreadable in the race: nothing to sweep
        gone.append(path)
    dirs = [d for d in gone if os.path.isdir(d)]
    if dirs:  # a folder a process of this user is in, or holds a file in, is in use (another tool's too): it stays, and
        # nothing is killed here (sweep's end_procs is for a dead run's own hooks, not for a name that only looks like one)
        try:
            busy = [d for d in dirs if holders(under(d), fds=True)] if holders(under(*dirs), fds=True) else []
        except Exception:
            busy = dirs  # the read failed: no folder is judged a leftover
        gone = [p for p in gone if p not in busy]
    for p in gone:
        if os.path.isdir(p):  # rmtree on a file does nothing, however it is asked: a file (a listing, a times record) unlinks
            shutil.rmtree(p, ignore_errors=True)
        else:
            with contextlib.suppress(OSError):
                os.unlink(p)
    return gone


DISK_FLOOR_GB = 9  # T-13538: the watchdog's train floor, also for standalone runner copies


def fixture_requirements(classes):
    """Use the fixtures discovery already loaded. A missing capability changes placement only."""
    need = (DISK_FLOOR_GB * 10**9 + 1023) // 1024  # disk_refusal uses decimal GB, a pod reports df -Pk
    floors, fixtures = {}, {}
    for cid in classes:
        module, _, name = cid.rpartition(".")
        loaded = sys.modules.get(module)
        if loaded is None:
            continue
        cls = vars(loaded).get(name)
        if getattr(cls, "RUNS_TEST_RUNNER", False) is True:
            floors[cid] = need
        required = set()
        if getattr(cls, "NEEDS_BWRAP", False) is True:
            required.add("bwrap")
        if getattr(cls, "NEEDS_VAR_TMP", False) is True:
            required.add("var_tmp")
        if vars(loaded).get("USES_WORKER_TEMP") is True:
            required.add("worker_temp")
        if required:
            fixtures[cid] = frozenset(required)
    return floors, fixtures


def disk_refusal():
    """Check each filesystem used by the runner after sweeping abandoned scratch folders. Never create a cache here."""
    fenced = any(os.environ.get(f"{p}_TEST_FENCED") for p in ("SAMPO", "FOREMAN"))
    for label, root in (("test scratch", tempfile.gettempdir()), ("test cache", _cache_base()), ("checkout", HERE)):
        path = os.path.abspath(root)
        if fenced and path == "/tmp":  # T-15762: the fence's private /tmp is half the memory, no disk: 16 GB would read as full
            continue
        while True:
            try:
                free = shutil.disk_usage(path).free
            except FileNotFoundError:
                parent = os.path.dirname(path)
                if parent == path:
                    break
                path = parent
                continue
            except OSError:
                break  # An unavailable reading gives no evidence that this disk is full.
            if free < DISK_FLOOR_GB * 10**9:
                # Same prefix as doctor. The merge train classifies this as a machine hold before blaming any lane.
                return (f"FAIL  disk                 {free // 10**6} MB free on {label}, below the {DISK_FLOOR_GB} GB "
                        "test floor. No tests started. Check sampo tidy and retry after freeing space.")
            break
    return ""


def slowest(results, n):
    return ", ".join(f"{'.'.join(c.split('.')[1:][-2:])} {s:.0f}s" for c, _, _, _, s in sorted(results, key=lambda r: -r[4])[:n])


def runtime_refusal_note(failed, owner):
    """A single hint for the common T-14631 signature. A pretty-printed failure can wrap before the paths."""
    jobs = {cid for cid, _, err, _, _ in failed if "no folder of ours to run children in" in err
            and "(/run, /tmp can be written by someone else or is not ours)" in err}
    if len(jobs) < 2:
        return ""
    classes = len({owner(job) for job in jobs})
    return (f"run.py: shared child directory refusal across {len(jobs)} jobs in {classes} "
            f"{'class' if classes == 1 else 'classes'}. Check whether /run changed during the suite "
            "and whether the fixture has a trusted cache outside /tmp.\n")


def summary_notes(results, elapsed, deadline):
    """T-1809: the run's time and five slowest classes as a public ::notice, a ::warning past 75% of the deadline,
    and one ::error for the classes the deadline left unstarted."""
    notes = [f"::notice title=run.py::Ran {sum(r[3] for r in results)} tests in {elapsed:.0f}s; "
             f"slowest: {slowest(results, 5)}"]
    if deadline and elapsed > 0.75 * deadline:
        notes.append(f"::warning title=run.py::the suite took {elapsed:.0f}s, {100 * elapsed / deadline:.0f}% of its "
                     f"{deadline}s deadline: speed up the slowest classes or raise the job's timeout")
    unstarted = sum(r[2] == NOT_STARTED for r in results)
    if unstarted:
        notes.append(f"::error title=run.py::{unstarted} classes never started: the run reached its {deadline}s deadline")
    if queued := sum(r[2] == ADMISSION_STOP for r in results):
        notes.append(f"::error title=run.py::{queued} classes never started: worker or local admission deadline reached")
    broke = [f"{r[0]} (exit {r[1]})" for r in results if r[1] != 0 and r[2] not in UNSTARTED]
    if broke:  # T-1911: one line naming them all, should a class's own annotations go missing
        notes.append(f"::error title=run.py::{len(broke)} classes failed: {', '.join(broke)}"[:1000])
    return notes


@contextlib.contextmanager
def burn(n):
    """T-1730: n busy-loop children for the block's duration (a load flake on demand), killed after; each also stops
    by itself once its parent is gone (a run killed with SIGKILL leaves no spinner behind)."""
    procs, spin = [], f"import os\nwhile os.getppid() == {os.getpid()}: pass"
    try:
        for _ in range(max(0, n)):
            procs.append(subprocess.Popen([sys.executable, "-c", spin], stdin=subprocess.DEVNULL))
        yield procs
    finally:
        for p in procs:
            p.kill()
        for p in procs:
            p.wait()


LOAD_BAR = 1.5  # T-3936: as core.LOAD_BAR: load per CPU past which a cap-kill is a busy host's, retried alone


def load_per_cpu():
    return os.getloadavg()[0] / (os.cpu_count() or 1) if hasattr(os, "getloadavg") else 0.0


def load_room(n, cpus=None, load=None, spinners=None):
    """T-3441: how many of --load's n busy loops fit under twice the CPU count, given the 1-minute load and the burn
    spinners already running (counted from /proc: the average lags a run started seconds ago)."""
    cpus = cpus or os.cpu_count() or 4
    if load is None:
        load = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    if spinners is None:
        spinners = 0
        for pid in os.listdir("/proc") if os.path.isdir("/proc") else ():
            try:
                with open(f"/proc/{pid}/cmdline", "rb") as f:
                    spinners += b"while os.getppid() == " in f.read()
            except OSError:
                continue
    return max(0, min(n, int(2 * cpus - max(load, spinners))))


def parse(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    # T-3252: the pool bounds this run's workers; T-4531: this run gets only the CPUs it may use (cgroup cap, affinity)
    # Nested classes inherit one admission and never enter cpu_slot themselves. Giving each
    # the host-wide default would multiply that one slot by the entire pool again.
    cpus = usable_cpus(_cgroup_dir())
    jobs = 1 if _env(SLOT_ENV) else min(slot_count() or cpus, cpus)
    ap.add_argument("-j", type=int, default=jobs)
    ap.add_argument("-k", action="append", default=[], help="only tests whose id contains this (repeatable)")
    ap.add_argument("-p", action="append", help="module glob, as unittest discover's -p (repeatable; default "
                                                "test*.py)")  # T-0389: a second -p replaced the first
    ap.add_argument("--load", type=int, default=0, metavar="N",
                    help="run beside N busy-loop processes (T-1730: reproduce a flake that shows only under load)")
    ap.add_argument("--timeout", type=int, default=480, metavar="S",
                    help="kill a test class still running after S seconds and fail it with its stack (T-1808)")
    ap.add_argument("--deadline", type=int, metavar="S",
                    help="end the whole run after S seconds, waits for a CPU slot included: running classes are killed "
                         "with their stacks, unstarted ones do not start; both count as not run, not as failed (T-1809: "
                         "set it below a CI job's cap, so the run names what was slow)")
    ap.add_argument("--shard", metavar="K/N",
                    help="run only the Kth of N interleaved slices of the classes (T-1842: CI splits the suite "
                         "across N jobs; biggest-first order keeps the slices even)")
    ap.add_argument("--whole", action="store_true", help="keep a direct unnamed builder run on the full suite "
                    "instead of its lane's affected set")
    ap.add_argument("--sandbox", action="store_true", help="run each class in Sampo's job sandbox (T-3222): the repo "
                    "read-only, only its own temp folder writable, no network; plain, with a note, where it can't run")
    ap.add_argument("--last", action="store_true", help="print the newest record of a run written from this worktree (red: "
                    "each failed test and its first line; green: its test count, and the selection it ran) and run "
                    "nothing, reading no tree (T-4268); exit 3 when none")
    ap.add_argument("--same-tree", action="store_true", help="with --last: the newest record of a run on this tree's "
                    "content now, from any worktree (reads the tree)")
    ap.add_argument("--any-tree", action="store_true", help="with --last: the newest record of any worktree of this repo")
    ap.add_argument("--run-id", metavar="ID", help="with --last: the record stamped with this id (the check's, "
                    "SAMPO_TEST_RUN_ID), of any worktree")
    ap.add_argument("--json", action="store_true", help="with --last or --reruns: the whole record or report as JSON")
    ap.add_argument("--held", action="store_true", help="print the slot-seconds each kind of run (priority gate, post-merge "
                    "verify, other) took on a UTC day, from this repo's run records, and run nothing (T-4570)")
    ap.add_argument("--day", metavar="YYYY-MM-DD", help="with --held: the UTC day (default today)")
    ap.add_argument("--known-red", action="append", metavar="CLASS", help="print, as JSON, {class: age in s} of the named "
                    "classes (test_x.Class, repeatable) the run records show red on this tree's inputs now, and run "
                    "nothing (T-5912: the land skips a leftover whose close failed only on these)")
    ap.add_argument("--known-red-identities", action="store_true", help="with --known-red: compare recorded assertions by digest")
    ap.add_argument("--known-red-tests", action="store_true", help="with --known-red: print {class: [its failing tests]} instead, "
                    "so an excuse covers only the tests trunk is red on")
    ap.add_argument("--estimate", action="store_true", help="print, as JSON, the recorded seconds of the named modules' "
                                                            "classes and CPU slots (no names estimates the whole suite). Runs nothing")
    ap.add_argument("--reruns", nargs="?", const="HEAD", metavar="BASE", help="print which cached classes the edit BASE..this "
                    "worktree (default HEAD) makes stale and why (a function they ran, a module part, a file read whole, "
                    "a folder, the whole tree), per cause their classes and last seconds; with --json as JSON; runs "
                    "nothing and writes no cache (T-10675)")
    ap.add_argument("names", nargs="*", help="test module names (T-0808: fm check affected's {names}); with -k, only "
                                             "their tests that match a -k (T-1994)")
    a = ap.parse_intermixed_args(argv)  # names may sit on either side of -k
    for i, n in enumerate(a.names):  # T-3428: a path into the tests dir names its module
        # T-5588: `module::Class` (the module as below) selects that one class: its id as t.id() holds it, "mod.Class."
        mod, sep, cls = n.partition("::")
        if sep and not (mod and cls.isidentifier()):
            ap.error(f"{n}: a class id is module::Class, like test_run::Args")
        if "/" in mod or mod.endswith(".py"):
            d, f = os.path.split(mod)
            if not (f.startswith("test") and f.endswith(".py") and (not d or os.path.realpath(d) == os.path.realpath(HERE))):
                ap.error(f"{n}: not a test name or a test_*.py file in {HERE}")
            mod = f[:-3]
        if sep:
            if not mod.isidentifier():
                ap.error(f"{n}: a class id is module::Class, like test_run::Args")
            mod += f".{cls}."
        a.names[i] = mod
    if a.deadline is not None and a.deadline < 1:  # review: 0 is falsy and turned the deadline off
        ap.error("--deadline takes a number of seconds, 1 or more")
    if a.shard is not None:
        k, _, n = a.shard.partition("/")
        if not (k.isdigit() and n.isdigit() and 1 <= int(k) <= int(n)):
            ap.error("--shard takes K/N with 1 <= K <= N, like 1/2")
        a.shard = int(k), int(n)
    a.error = ap.error
    return a


def _marker_paths():
    """Watch the native fallbacks and the exported home (also available to a standalone runner)."""
    helper = sampo_helper()
    dirs = helper.marker_dirs() if helper else []
    if not dirs or not os.environ.get("XDG_STATE_HOME"):
        base = os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state")
        dirs.extend(os.path.join(base, d) for d in ("foreman", "sampo"))
    return [os.path.join(d, ".foreman-state.json") for d in dict.fromkeys(dirs)]


def real_markers():
    """T-4941: snapshot marker entries without following links or blocking on a FIFO in a shared temp dir."""
    out = {}
    for path in _marker_paths():
        try:
            st = os.lstat(path)
            out[path] = (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
            if stat.S_ISREG(st.st_mode):
                fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0))
                try:
                    if stat.S_ISREG(os.fstat(fd).st_mode):
                        out[path] += (os.read(fd, 4096),)
                finally:
                    os.close(fd)
        except OSError:
            pass
    return out


def main():
    """T-4941: a run that creates or changes a real-home state-fallback marker (a test leaking into the machine's own
    state, the way T-3914's did) fails, and says which."""
    global _MARKERS_BEFORE
    before = _MARKERS_BEFORE = real_markers()
    try:
        home_git = _absent_home_git()
        code = _run_main()
        if home_git and os.path.lexists(home_git):  # includes discovery and child setup
            sys.stderr.write(f"run.py: {HOME_LEAK} this suite (T-14474)\n")
            code = code or 1
        moved = _report_moved(before)
        return code or int(bool(moved))
    finally:
        _MARKERS_BEFORE = None


def _report_moved(before):
    """Report state marker changes on normal completion and when the starter goes away."""
    after = real_markers()
    moved = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
    for p in moved:
        sys.stderr.write(f"run.py: the real state-fallback marker {p} was {'created' if p not in before else 'removed' if p not in after else 'changed'} by this run (T-4941): a test leaked into the real home\n")
    return moved


def _run_main():
    try:  # T-3503: no core dump from a worker (the kill paths send no SIGABRT since T-7361); children inherit the limit
        import resource
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    except (ImportError, ValueError, OSError):
        pass
    try:
        import killguard  # T-5900: the runner's own killpg calls (a hung class, a leftover) take a real pid or raise
        killguard.install()
    except ModuleNotFoundError as e:  # run.py copied alone into a scratch folder (test_check_paths): toy classes only
        if e.name != "killguard" or os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "killguard.py")):
            raise  # killguard.py beside run.py: a failed import is a real one, not a missing copy (T-7560)
    a = parse()
    ap = a
    if a.last:  # T-4268: a reader: no slot, no sweep, no test
        return show_last(a)
    if a.held:  # T-4570: a reader too
        return show_held(a)
    if a.known_red:  # T-5912: a reader too: the land asks which of its skipped leftovers' classes are still red on trunk
        return show_known_red(a)
    if a.reruns:  # T-10675: a reader too: what an edit makes stale in the run cache
        return show_reruns(a)
    if a.estimate:  # T-4892: a reader: what the named selection is known to cost, for the check that sizes its deadline
        need = estimate(a.names, load_times(), slot_count()) if a.names else estimate_suite(load_times(), a.j)
        print(json.dumps(need))
        return 0
    return _with_end_handlers(_suite, a)  # T-4399: the readers above return with the default signals (a kill ends them)


def _suite(a):
    """a suite run (the readers were answered in main): its classes, its report, its exit code. T-9091: the whole suite
    (no names, -k or -p) takes its CPU slot before _suite_run reads the cache or imports a test module, and holds it to
    the end; a named run takes its classes' slots as they start."""
    watch_parent()  # T-14535: armed before any slot wait, so a starter that dies while this run queues ends it there too
    # The external timer is already running. Count admission once, even when this selection is entirely cached.
    started = time.time(), time.monotonic()
    origin = (_env(ORIGIN_ENV) or "builder").strip()  # T-6006: who started this run; out of every class's environment too
    for k in (ORIGIN_ENV, "FOREMAN_" + ORIGIN_ENV[len("SAMPO_"):]):
        os.environ.pop(k, None)
    if origin not in ORIGINS:
        origin = "other"  # an unknown starter is metered, never trusted to skip a class
    _ORIGIN["v"] = origin  # T-10676: the slot rank follows it (cpu_slot, slot_kind), read where the env is gone
    # the wait's bound: the run's deadline (a full suite's class count is not known yet), half of it at most
    bound = a.deadline if a.deadline is not None else int(os.environ.get("FM_RUN_DEADLINE") or 0) \
        or default_deadline(SHORT_RUN_CLASSES + 1, round(a.timeout))
    try:
        _builder_selection(a, origin)
    except Exception as exc:
        sys.stderr.write(f"run.py: no test matches the builder lane affected set ({type(exc).__name__}). "
                         "Name tests explicitly or request --whole.\n")
        return 2
    with run_parent():  # T-12837: the pass runs inside its own folder in the temp root, which ends with the pass
        if a.names or a.k or a.p:
            # T-9091: a named run takes a CPU slot before _suite_run imports the modules and loads the cache; the slot is
            # given back once the load is done (the classes take their own slots as they start). Its wait is bounded by the
            # run's deadline like a full suite's, so a busy host cannot hold it past the run's own limit.
            gate = contextlib.ExitStack()
            small = bool(a.names) and not a.p and len(set(a.names)) <= EXPRESS_CLASSES  # T-4247: as narrow_lane bounds it
            with gate:
                gate.enter_context(cpu_slot(wait=bound / 2, small=small, low=is_low(), narrow=is_narrow(a.names, a.k, a.p)))
                return _suite_run(a, started, gate)
        try:
            with suite_slot(started[0] + bound / 2, suite_rank(origin)):
                return _suite_run(a, started)
        except RecursiveSuite as exc:
            sys.stderr.write(f"{exc}\n")
            return 2


def _suite_run(a, started, gate=None):
    """gate: an ExitStack holding the CPU slot a named run took before this call (T-9091); released after the load."""
    ap = a
    t0, queued = started
    admitted = time.monotonic()
    admission_s = admitted - queued
    WAITED.clear()
    WAITED["admission"] = admission_s
    WAIT_SPANS[:] = [(queued, admitted)]
    HELD.clear()
    watch_parent()  # T-4538: a run whose starter is gone ends with its classes
    run_id = _env(RUN_ID_ENV)  # T-4268: the check's id for this gate: kept for the record, out of every class's environment
    for k in (RUN_ID_ENV, "FOREMAN_" + RUN_ID_ENV[len("SAMPO_"):]):
        os.environ.pop(k, None)
    origin = _ORIGIN["v"]
    if any(re.search(r"\s", k) for k in a.k + a.names):  # T-0357: '-k "a or b"' matched nothing and failed only at the end
        ap.error("-k matches a substring of test ids; repeat -k for each pattern (-k test_guard -k test_cli)")
    if a.sandbox:
        helper = sampo_helper()
        ok, why = helper.sandbox_status() if helper else (False, "sampo is not beside this runner")
        if ok:
            SANDBOX.append(why)
        else:
            sys.stderr.write(f"run.py: --sandbox: not available here ({why}); running plain\n")
    key = selection_key(a)  # T-6569: a builder's -k run reuses its tree's green record of the same selection
    key_tree = tree() if key and origin == "builder" and (_env(NO_CACHE) or "0") == "0" and _where() else None
    if key_tree:
        seen = green_selection(_where()[1], key, tree_id(key_tree[1]))
        if seen:  # the evidence reader takes this as a green run: the "more green" count and the OK line it reads
            at, ran = seen
            sys.stderr.write(f"\nRan 0 tests in 0.0s (reused: green at {at} for this -k selection; {ran} more green in the cache)\n"
                             "\nOK\n"
                             "run.py: reused a green run of this tree and selection (FOREMAN_NO_TEST_CACHE=1 runs it)\n")
            return 0
    sweep()
    sweep_stale()  # T-12837: the test folders the known prefixes left older than 6 h go at the run's start
    if why := disk_refusal():
        sys.stderr.write(why + "\n")
        return 75  # temporary machine refusal, no test result
    atexit.register(end_run)  # T-4720: what this run's class folders still hold when it ends
    hit, ids = set(), []
    parts, whole, picked = {}, set(), []
    try:
        todo = classes(a.p or ["test*.py"], a.k, hit, a.names, ids, parts, whole, picked)
    except DiscoveryError as exc:
        sys.stderr.write(f"run.py: {exc}\n")
        return 1
    missing = [n for n in a.names if n not in hit]
    if a.k and not a.names:  # T-8128: a -k pattern that matches no test selects nothing, as an unmatched name does
        missing += [p for p in a.k if p not in hit]  # (beside a matching -k, it passed unseen)
    if missing:  # T-1287: a name that matches nothing (a test file that doesn't exist) fails, not passes unseen
        fold = lambda s: s.lower().replace("_", "")  # noqa: E731
        near = dict.fromkeys(seg for i in ids if any(n in i for n in missing) for seg in i.split(".")
                             if any(fold(x) in fold(seg) for x in a.k))  # T-2003: -k core_integrity meant CoreIntegrity
        shown = [n[:-1].replace(".", "::", 1) if n.endswith(".") else n for n in missing]  # T-5588: a class id as typed
        sys.stderr.write(f"run.py: no test matches {', '.join(shown)}"  # T-1999: say what filtered it out
                         + (f" with -k {' -k '.join(a.k)}" if a.k else "")
                         + (f"; did you mean {' or '.join('-k ' + s for s in list(near)[:3])}?" if near else "") + "\n")
        return 1
    if a.shard:
        todo = todo[a.shard[0] - 1::a.shard[1]]
    # T-3502: a run naming modules skips the classes green at the same code, but 1 in 10 drawn; every run records
    # them. Not with -k (part of a class), switched off, or nested in a class's slot (a test's own run.py).
    # T-3593: "the same code" is what the class read when it passed (its coverage), so a change elsewhere skips it
    # T-3638: the post-merge verify alone sets SAMPO_CACHE_FULL=1 to let a run naming no modules skip too; taken out
    # of the environment here so no class or child run inherits it (ship and a plain full run never skip)
    incr = (_env(CACHE_FULL) or "0") != "0"
    resume_tree, resume = _env(RESUME_TREE) or "", None  # T-16033: read and taken out as CACHE_FULL is
    for k in (CACHE_FULL, RESUME_TREE):
        os.environ.pop(k, None)
        os.environ.pop("FOREMAN_" + k[len("SAMPO_"):], None)
    # T-6006: the land gate takes the same reuse as the verify's (its class ran green on the builder's tree at the same
    # closure: what it read, hashed); every off switch below applies to it, and so does the resample of the run itself
    # (sample_rate(incr): the land in a lane tree keeps the lane's 0%, the verify's full gate its 10%)
    reuse = incr or origin in REUSING
    saved = 0.0  # the CPU s the reused classes cost when they ran (from the cache's cpu field), what this run did not spend
    # T-3757: the train's gate and the post-merge verify name a baseline; out of the environment too, so no class or
    # child run compares or records. Not for -k or a shard (part of the suite).
    cpu_base, cpu_gate = _env(CPU_BASE) or "", (_env(CPU_GATE) or "0") != "0"
    for name in (CPU_BASE, CPU_GATE):
        os.environ.pop(name, None)
        os.environ.pop("FOREMAN_" + name[6:], None)
    cpu_base = "" if a.k or a.shard else cpu_base
    hist, cached_cpu, cpu_red = (load_cpu(cpu_base)["classes"] if cpu_base else {}), {}, []
    skip, drawn, got, ident, joined = {}, set(), None, {}, {}
    if not (a.k or (_env(NO_CACHE) or "0") != "0" or _env(SLOT_ENV)):
        got = tree()
    rtree, end_tree = got, None  # T-4268: the tree the cache read, for the record: a run that read none records no content id
    if got:
        cache = cache_path(got[2])
        COVERED.clear()
        for kept in (REMOTE_COVER, REMOTE_BY, REMOTE_TRUST, RECHECKED, CAUGHT, DOUBTED, LOOKED):
            kept.clear()
        migrate_cache(cache)  # T-9091: a layout-1 file becomes layout 2 once, so the load below decodes only this run's classes
        gen, recs = load_cache(cache, names=set(todo))  # T-9091: only the classes this run may reuse are decoded
        recs = _counted(recs)  # T-11385: before any use of them: the match, the newest row, a join's identity
        unit_memo = UnitMemo(cache + ".units", gen)
        value = values(*got[:2], unit_memo)
        rec, latest = _matching_records(todo, recs, value) if a.names or reuse else ({}, {})
        # T-16033: the strict check alone: a whole run of the verify with no reuse of its own (-k never gets here)
        if (re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", resume_tree) and origin == "verify"
                and not (reuse or a.names or a.p or a.shard or skipped())):
            resume = Resume(cache, got[0], resume_tree, tree_id(got[1]))
            rec = {c: r for c, (r,) in _counted({c: [r] for c, r in resume.rows.items() if c in todo}).items()}
        hits = {c: r[1] for c, r in rec.items()}
        # T-5588: none in a lane, unless the full gate. None of a cut run's either: a red there would be a flake, and
        # would be read as the cache's fault
        drawn = set() if resume else {c for c in hits if random.random() < sample_rate(incr)}
        skip = {c: n for c, n in hits.items() if c not in drawn}
        if skip:  # T-6006: a green record is no word on inputs a run since found red: that class runs
            try:
                red = known_red(got[2], set(skip), value, max(known_red_window(), REUSE_RED_S))
            except Exception as e:  # fail closed: a record that can't be read reuses nothing
                sys.stderr.write(f"run.py: the run records were not read for a reuse check (T-6006): {repr(e)[:200]}\n")
                red = dict.fromkeys(skip, 0.0)
            if red:
                sys.stderr.write(f"run.py: not reused, red on these inputs in a run record: {', '.join(sorted(red))}\n")
                skip = {c: n for c, n in skip.items() if c not in red}
        if cpu_base:  # T-3757: a cached class costs what it cost then; one over its margin runs, so it is measured
            known = {c: rec[c][3] for c in skip if len(rec[c]) > 3 and rec[c][3]}  # T-9091: a pinned record may have none
            over = {c for c, *_ in cpu_over(hist, known, BUDGETS)}
            skip = {c: n for c, n in skip.items() if c not in over}
            cached_cpu = {c: s for c, s in known.items() if c in skip}
        todo = [c for c in todo if c not in skip]
        if (_env(NO_JOIN) or "0") == "0":  # T-4267: what a class would read, by its newest record, on this tree: its inputs' identity
            ident = {c: latest[c] if c in latest else digest(recs[c][0][2], value) for c in todo if recs.get(c)}
        if resume:  # T-16033: on disk before the first class starts
            resume.keep(lambda: {c: rec[c] for c in skip})
        if skip:
            sys.stderr.write(f"run.py: took {len(skip)} classes from the cut run of this tree: they passed there and are not "
                             "run again\n" if resume else f"run.py: skipped {len(skip)} classes green at the same code; "
                             "FOREMAN_NO_TEST_CACHE=1 runs them\n")
            saved = sum(float(rec[c][3][0]) for c in skip if len(rec[c]) > 3 and rec[c][3])  # the cpu field is [CPU s, jobs]
            named = sorted(skip)  # T-6006: the second run of a class says it was reused, and for whom
            sys.stderr.write(f"run.py: reused from a green run at the same code ({origin}): {', '.join(named[:NAMED_MAX])}"
                             + (f", +{len(named) - NAMED_MAX} more" if len(named) > NAMED_MAX else "") + "\n")
        unit_memo.save()
        if not SANDBOX and (py := cover_python()):
            COVER_PY.append(py)
            sys.executable = py  # every Python run.py starts records, a fork server it starts (T-3572) too
            os.environ["RUNPY_COVER_ROOTS"] = os.pathsep.join(_roots(got[0]))  # what runcover.py records
    if gate is not None:  # T-9091: the slot covered the imports and the load above; the classes below take their own
        gate.close()
    owner = _owner_of(parts)  # T-5093: the def shared() counts; a split class's job is one test
    times = {} if a.shard else load_times()  # a shard's slice must not depend on this machine's last run
    scheduled = todo  # Classes still due after cache reuse, before splitting into qualified method IDs.
    todo = plan(scheduled, parts, whole, times, workers=a.j, timeout=a.timeout)
    promoted = set()
    if not a.shard and _env("FM_RUN_STOP_ON_RED") == "1":
        if got:
            todo = _reader_order(todo, parts, times, owner, recs, os.environ.get("FM_RUN_PROOF_UNIT"), promoted)
        todo = _proof_order(todo, parts, os.environ.get("FM_RUN_PROOF_FIRST"), promoted)
    known = {}  # T-4269: class -> age (s) of the record that shows it red on these inputs; those jobs go first, none is dropped
    if got:
        try:
            known = known_red(got[2], {owner(j) for j in todo}, value, known_red_window())
        except Exception as e:  # a record that can't be read only costs the order
            sys.stderr.write(f"run.py: the run records were not read for known red classes (T-4269): {repr(e)[:200]}\n")
    if known:
        todo = sorted(todo, key=lambda j: owner(j) not in known)  # stable: the rest keep their longest-first order
        lo, hi = (round(f(known.values()) / 60) for f in (min, max))
        sys.stderr.write(f"run.py: known red on these inputs (recorded {f'{lo}-{hi}' if lo != hi else lo} min ago): running first: "
                         f"{', '.join(sorted(known))}\n")
    if a.load and (room := load_room(a.load)) < a.load:
        sys.stderr.write(f"run.py: --load {a.load} cut to {room}: the host already runs near twice its CPU count\n")
        a.load = room
    try:  # T-3572: one fork server answers every class's fm calls
        import forkcli
    except ImportError:  # a copy of run.py alone (test_check_paths) has no forkcli
        forkcli = None
    if forkcli and SANDBOX:  # a sandboxed class can't reach a server outside its sandbox
        os.environ.pop(forkcli.SHARED, None)
    elif forkcli:
        forkcli.share(pyc_prefix())  # stopped and waited for at exit, so the run's rusage counts its forked calls
    try:
        import helpers  # T-3338: lazily, after classes() put the tests folder on sys.path
        busy = helpers.busy_factor()
    except ImportError:  # a copy of run.py alone (test_check_paths) has no helpers
        busy = 1
    cap = round(a.timeout * busy)  # a loaded host's class runs slower; the deadline still clamps
    # T-3338: explicit budgets and the gate's own deadline always win.
    dl = a.deadline if a.deadline is not None else int(os.environ.get("FM_RUN_DEADLINE") or 0)
    if a.deadline is None and not dl:
        dl = (default_deadline(len({owner(j) for j in todo}), cap) if a.names or a.k or a.p or a.shard
              else whole_deadline({cid: parts.get(cid, []) for cid in scheduled}, times, a.j, cap))
    unasked = a.deadline is None and not os.environ.get("FM_RUN_DEADLINE")  # T-4262: the run's own default, not asked for
    a.deadline, end = dl, t0 + dl
    # T-3541: the whole suite (the gate: no names, -k or -p) waits for any other on the machine, at most half its deadline
    slot = contextlib.nullcontext()  # T-9091: the whole suite's slot is _suite's, held before this run read anything
    # T-4247: at most two classes to run: they may take an express slot; T-4650: so may a few classes of little work
    small = small_selection((owner(j) for j in todo), todo, times, parts)
    narrow = is_narrow(a.names, a.k, a.p)  # T-4685: a handful of named modules may also take the reserve's idle slots
    # T-4267: a class another run is running on the same inputs is that run's: this one does its other classes, then waits
    joins = None
    if ident:
        base = shared(*got[:2])

        def read(jobs):  # what a class's jobs read in this run, as its cache record would name it; None: unrecorded
            texts = [COVERED.get(j) for j in jobs]
            return None if None in texts else sorted(run_paths(  # T-5484: as the cache's record names them
                base, texts, *got[:2], READS.get(owner(jobs[0])) if jobs else None, owner(jobs[0]) if jobs else ""))

        def fresh():  # the tree's values now; None when it can't be read or is another repo's
            again = tree()
            return values(*again[:2]) if again and again[0] == got[0] else None
        joins = Joins(cache, ident, value, owner, todo, times, {c: len(parts.get(c, ())) for c in ident},
                      {c: recs[c][0][2] for c in ident}, read, fresh, t0,
                      ids={c: selection_digest(parts.get(c, ())) for c in ident})  # T-4446: which tests, not how many
    pool = None
    if (todo and not ENDED and end - time.time() >= 1 and not _env(SLOT_ENV) and not a.sandbox
            and (wmod := sampo_helper() and sampo_helper().workers()) and _wants_pool(len(todo), wmod)):
        try:  # T-11091: a registry and a health file read, no network: workers warm in the background
            pool = wmod.open_pool(HERE, deadline=max(60.0, end - time.time()))  # its containers last to the run's deadline
        except Exception as e:
            sys.stderr.write(f"run.py: no workers this run: {repr(e)[:160]}\n")
    if pool is not None:
        pool.scratch_kb, pool.fixture_needs = fixture_requirements(parts)
        WORKER_POOL[:] = [pool]
        WORKER_GATE[:] = [threading.BoundedSemaphore(max(1, a.j))]
    via = _imported_classes(a.names)  # T-14269: an import-only module's class child filters on the classes it imports
    child_filters = _by_module(p for n in a.names for p in via.get(n) or (n,))
    # T-14607: a pooled short run has one SMALL_WAIT per job for each minute it
    # has left (T-15752). Extra threads for potential remote slots can time out
    # at WORKER_GATE behind this very run's local jobs when the workers are
    # warming or decline the class. Queue the excess before admission. Each job
    # still tries the workers, and time in the executor queue still costs the
    # same suite deadline.
    width = max(1, a.j) + (pool.capacity() if pool and not small else 0)
    if pool is None and not (small or narrow):
        width = _wide_slots(a.j)
    with slot, burn(a.load), concurrent.futures.ThreadPoolExecutor(width) as ex:
        told, told_lock = set(), threading.Lock()  # T-4269: the known-red classes whose second red was said (once each)

        head = _proof_head(todo, promoted, a.j, pool, end)

        def execute(c, *, confirm=False):
            kwargs = {"local_lead": True} if c in head else {}
            # Confirmation needs a second execution of this job. Never join
            # another run's green or let a deferred marker erase the first red.
            return run_one(c, a.k or child_filters(c), cap, end, small, None if confirm else joins, narrow,
                           est=times.get(c), **kwargs)

        def go(c):  # T-1994: the class is in a named module, so -k alone
            r = execute(c)
            if (known and r[1] != 0 and owner(r[0]) in known and r[2] not in (*UNSTARTED, DEFERRED)
                    and not deadline_stop(r) and not ended_stop(r)):
                with told_lock:  # red again on the inputs its record had it red on: said now, not at the end
                    first = owner(r[0]) not in told
                    told.add(owner(r[0]))
                if not first:
                    return r
                f = fail_entries([r], owner, [])[0]
                sys.stderr.write(f"run.py: known red again: {f['class']}{'.' + f['test'] if f['test'] else ''}"
                                 f"{': ' + f['first'] if f['first'] else ''}\n")
            return r

        finish = go
        confirmed_red = threading.Event()
        unconfirmed = {}

        def go_until_red(c):
            """T-14728: only a second completed red can end a proof. If a different
            class already confirmed its failure, keep the first red for diagnostics."""
            first = finish(c)
            if first[1] <= 0 or first[2] in (*UNSTARTED, DEFERRED) or deadline_stop(first) or ended_stop(first):
                return first
            # run_one also returns NOT_STARTED if an outside stop raced the first answer.
            again = execute(c, confirm=True)
            if again[2] in (*UNSTARTED, DEFERRED) or deadline_stop(again) or ended_stop(again):
                if confirmed_red.is_set():
                    return first
                # Preserve the observed red separately. A failed-class line on an
                # interrupted run is proof of a mutation, which one flake cannot give.
                with told_lock:
                    unconfirmed[first[0]] = first[1]
                if again[2] == DEFERRED:
                    return c, 1, NOT_STARTED, 0, 0.0
                return again
            if again[1] > 0 and not ENDED:
                confirmed_red.set()
                sys.stderr.write(f"run.py: {again[0]} failed twice: this run stops at its first failing class\n")
                ENDED.append(signal.SIGTERM)
            return again
        if _env("FM_RUN_STOP_ON_RED") == "1":
            go = go_until_red

        def greens(done):  # T-16033: the mark's rows of these results: whole_green's classes, shaped as records
            by = {}
            for j in set(REMOTE_RAN) & set(REMOTE_COVER):
                by.setdefault(owner(j), set()).add(REMOTE_TRUST.get(j, ""))
            cpu, new = class_cpu(done, owner), whole_green(done, owner, ids, parts)[0]
            return {c: [None, n, [], cpu.get(c), False, sorted(by.get(c, ()))] for c, n in new.items()}

        futs = _submit_jobs(ex, go, todo, owner, head)
        if _env("FM_RUN_PROGRESS") == "1":  # T-4479: a held run (sampo check --hold) prints a line as each class finishes
            progress_lines(futs, owner, sys.stderr)
        if resume:  # T-16033: the passes reach the disk while the run goes on: a killed run loses the last stretch only
            left = {f for _, f in futs}
            while left:
                left = concurrent.futures.wait(left, timeout=RESUME_KEEP_S).not_done
                resume.keep(lambda: {**{c: rec[c] for c in skip}, **greens([f.result() for _, f in futs if f.done()])})
        results = [f.result() for _, f in futs]
        if joins:
            theirs = joins.deferred()
            results = [r for r in results if r[2] != DEFERRED]
            if theirs:
                joined = joins.wait(end)
                if cpu_base:  # T-3757: a joined class costs what it cost its owner; one over its margin runs here, measured
                    known = {c: joins.cpu[c] for c in joined if c in joins.cpu}
                    over = {c for c, *_ in cpu_over(hist, known, BUDGETS)}
                    joins.take(over)
                    joined = {c: n for c, n in joined.items() if c not in over}
                    cached_cpu.update({c: s for c, s in known.items() if c in joined})
                remaining = [j for j in todo if owner(j) in theirs and owner(j) not in joined]
                results += [f.result() for _, f in _submit_jobs(ex, go, remaining, owner)]

        def without_the_caught():
            """T-11385: this run's results with no word left of a worker that lost its trust: the doubts looked at alone, the
            greens of a caught one run again, and what was skipped on its word run after all. -> the classes that ran."""
            nonlocal results, skip, cached_cpu, todo
            fresh = set()

            def again(jobs):
                fresh.update(map(owner, jobs))
                return [f.result() for _, f in _submit_jobs(ex, go, jobs, owner)]
            while True:
                fresh.update(map(owner, DOUBTED))
                results = _redo_caught(_look_alone(results, go), again)
                if DOUBTED:  # the redo brought a new one
                    continue
                still = _counted({c: [rec[c]] for c in skip}) if got else skip
                if not (stale := [c for c in skip if c not in still]):
                    return fresh
                sys.stderr.write(f"run.py: running {len(stale)} classes after all: they were skipped on the word of a worker that "
                                 "is trusted no more\n")
                skip = {c: n for c, n in skip.items() if c in still}
                cached_cpu = {c: v for c, v in cached_cpu.items() if c not in stale}
                more = plan(stale, parts, whole, times, workers=a.j, timeout=a.timeout)
                todo = todo + more
                results += again(more)
        without_the_caught()
        retried = {r[0] for r in results if HOME_LEAK in r[2]} | LOOKED
        for i, r in enumerate(results):  # T-3936: a cap-kill on a loaded host runs once more alone, the pool drained
            if r[1] < 0 and "killed (T-1808)" in r[2] and (lp := load_per_cpu()) > LOAD_BAR:
                again = go(r[0])
                if again[1] == 0:
                    sys.stderr.write(f"run.py: {r[0]} passed alone (load {lp:.1f} per CPU): "
                                     f"its kill at the cap was the host's\n")
                    results[i] = again
                retried.add(r[0])
        for i, r in enumerate(results):  # T-4442: a class red while the host is past the bar runs once more alone: a
            # loaded host fails timing-sensitive classes the code did not (T-4358: 16 of 17 green alone). The drawn
            # classes have their own rerun below, a cap-kill had its, and a deadline's cut is not a failure.
            if (r[1] != 0 and r[0] not in retried and owner(r[0]) not in drawn and r[2] not in UNSTARTED
                    and not deadline_stop(r) and not ended_stop(r) and not ENDED and os.environ.get("FOREMAN_LOAD_RERUN") != "0"
                    and (lp := load_per_cpu()) > LOAD_BAR):  # FOREMAN_LOAD_RERUN=0: a red class is never run twice
                # No cache read (-k, FOREMAN_NO_TEST_CACHE) means no events file either.
                again, shown = _flake_probe(go, r[0], owner(r[0]), cache if got else None, lp)
                if again[1] == 0:
                    results[i] = again
                    sys.stderr.write(f"run.py: {r[0]} load flake: failed once, passed alone (load {shown} per CPU)\n")
        bad = [r[0] for r in results if r[1] != 0 and owner(r[0]) in drawn  # a deadline's stop says nothing of it
               and r[2] not in UNSTARTED and not deadline_stop(r) and not ended_stop(r) and not ENDED]
        for i, r in enumerate(results):  # T-4274: red on code the cache has green is a flake (a loaded host fails the
            if r[0] in bad and HOME_LEAK not in r[2]:  # timing-sensitive classes) far more often than a file the coverage missed:
                again, shown = _flake_probe(go, r[0], owner(r[0]), cache)
                if again[1] == 0:
                    results[i] = again
                    bad.remove(r[0])
                    sys.stderr.write(f"run.py: {r[0]} failed once and passed again on code the cache has green (load "
                                     f"{shown} per CPU): a flake, the cache stands\n")
                elif again[2] in UNSTARTED or deadline_stop(again) or ended_stop(again):
                    bad.remove(r[0])  # the deadline's or the end's stop says nothing of the cache; the first red stands
        if bad and not ENDED:  # T-3502 (T-4399: an ended run's reds say nothing of the cache): green in the cache at this code, red twice now: the cache is wrong, so nothing it said holds
            # T-9091: only the red classes' own records go; the other classes skipped here are green at this code still
            for c in sorted({owner(b) for b in bad}):
                note_event(cache, "drop", c)
                drop_class(cache, c)
            sys.stderr.write(f"run.py: {', '.join(sorted({owner(b) for b in bad}))} failed though the cache had it green "
                             "at the same code: its records dropped" + (f"; running the {len(skip)} classes it skipped\n"
                                                                       if skip else ", the cache's other records stand\n"))
            more = plan(list(skip), parts, whole, times, workers=a.j, timeout=a.timeout)
            results += [f.result() for _, f in _submit_jobs(ex, go, more, owner)]
            todo, skip, got, cached_cpu = todo + more, {}, None, {}
        now = class_cpu(results, owner)
        if cpu_base and (redo := [c for c, *_ in cpu_over(hist, {**cached_cpu, **now}, BUDGETS) if c in now]):
            # T-3757: remeasure once. T-5112: CPU and process counts must come from the
            # same run. Taking separate minima can pass a class that failed both attempts.
            recheck = [r[0] for r in results if owner(r[0]) in redo]
            again = class_cpu([f.result() for _, f in _submit_jobs(ex, go, recheck, owner)], owner)
            for cid in redo:
                if cid in again:
                    # Only compare complete measurements of the same job split.
                    before, after = now[cid], again[cid]
                    if len(before) != len(after) or before[1] != after[1]:
                        continue
                    history = hist.get(cid, ())
                    if after[0] <= before[0] or (_spawn_over(history, before) and not _spawn_over(history, after)):
                        now[cid] = after
        if fresh := without_the_caught():  # T-11385: the reruns above can catch a worker too: before anything is counted
            now = {**{c: v for c, v in now.items() if c not in fresh},
                   **{c: v for c, v in class_cpu(results, owner).items() if c in fresh}}
        over = cpu_over(hist, {**cached_cpu, **now}, BUDGETS) if cpu_base else []
        if over and not cpu_gate:  # the post-merge verify: what landed is shown, and becomes the new usual
            sys.stderr.write("".join(f"run.py: CPU over its margin, not gated: {c} took {s:.1f} CPU s, {why}\n"
                                     for c, s, _, why in over))
        cpu_red = over if cpu_gate else []
    # T-4269: a class its record had red on these inputs that now passes in every job it ran: a flaky one. The run's
    # exit follows the results alone; the record says 'cleared' so the next run does not take it for red again.
    flaky = cleared_classes(results, owner, known)
    for c in flaky:
        sys.stderr.write(f"run.py: was red, now green on the same inputs: {c} (flaky?)\n")
    if got:  # T-3502: each class that ran whole and green, none skipped, recorded with what it read (T-3593)
        new, cov = whole_green(results, owner, ids, parts)
        again = end_tree = tree() if new else None  # a file edited while the run ran: its class ran the old code or the new
        if again and again[0] == got[0]:
            base, after = shared(*got[:2]), values(*again[:2])
            names = {}  # T-11385: class -> the workers its jobs' greens came from, each with the mark of its trust then
            for j in REMOTE_RAN & REMOTE_COVER.keys():
                names.setdefault(owner(j), set()).add(REMOTE_TRUST.get(j, ""))
            paths = {c: sorted(run_paths(base, cov[c], *got[:2], READS.get(c), c, away=c in names)) for c in new}
            if names:
                met = _met_all(*got[:2], WORKER_POOL[0].sent() if WORKER_POOL else ())
                new = {c: n for c, n in new.items() if c not in names or met(set(paths[c]) - set(base))}
            new = {c: [digest(paths[c], value), n, paths[c],
                       *([now.get(c), False, sorted(names[c])] if c in names else [now[c]] if c in now else [])]
                   for c, n in new.items()}
            new = {c: r for c, r in new.items() if digest(r[2], after) == r[0]}
            new = {c: r for c, (r,) in _counted({c: [r] for c, r in new.items()}).items()}  # T-11385: asked again, last thing
            if new:
                save_cache(cache, new, gen, causes(cov, new), trunk=not in_lane(), origins={c: origin for c in new})  # T-9091: main's records are pinned; T-5484: why each whole-tree record reruns always; T-8063: and its origin
        for w in sorted(CAUGHT):  # T-11385: what it called green before this run goes too
            if gone := drop_worker(cache, w):
                sys.stderr.write(f"run.py: worker {w}: the records of its greens dropped ({len(gone)} classes)\n")
    if joins:
        joins.close()  # the last greens said; the markers of classes it never finished go
    if got:
        unit_memo.save()  # the last background flush can compute more hashes
    if not a.shard:
        seen = set(ids)
        # T-3338: a killed class (negative rc) counts as slow, so the next run splits it instead of killing it again
        new = timed_results(results, seen, parts)
        for cid, js in parts.items():  # a split class's work, so the next run still knows if it is slow
            if js and all(j in new for j in js):
                new[cid] = work_time([new[j] for j in js])
        if a.k:  # a -k run ran part of each class: its time is no class's
            new = {j: s for j, s in new.items() if j not in parts}
        if new:
            completed = {cid for cid, code, err, n, _ in results
                         if cid in new and cid in parts and code == 0 and n == len(parts[cid]) > 0
                         and not re.search(r"\b(?:skipped|expected failures)=\d", err)}
            save_times(new, completed)
    failed = [r for r in results if r[1] != 0]
    if cpu_base and not failed and not cpu_red and now:  # T-3757: a green run is the next usual
        record_cpu(cpu_base, now)
    ci = os.environ.get("GITHUB_ACTIONS")  # T-1223: a run's log needs a login; its annotations are public
    for cid, _, err, _, _ in failed:
        if err in UNSTARTED:
            continue  # one line for all of them, below
        sys.stderr.write(f"\n==== {cid}\n{err}")
        if ci:
            print("\n".join(annotations(cid, err)), flush=True)
    if ENDED:  # T-4399: one line says the end was an outside kill, what was killed and what was not started
        sys.stderr.write(f"\nrun.py: {ENDED_TEXT} ({signal.Signals(ENDED[0]).name}) after {time.time() - t0:.0f} s: "
                         "the classes still running were killed, the classes not started were not run\n")
    for job, code in unconfirmed.items():
        sys.stderr.write(f"run.py: unconfirmed failure: {job} (exit {code}), confirmation did not finish\n")
    queued = [r[0] for r in failed if r[2] == ADMISSION_STOP]
    if queued:
        sys.stderr.write(f"\nrun.py: not started (worker or local admission deadline): {', '.join(queued)}\n")
    late = [r[0] for r in failed if r[2] == NOT_STARTED]
    if late:  # review: outside CI too, which classes the deadline left out
        why_late = ENDED_TEXT if ENDED else f"the run's {a.deadline}s deadline"
        sys.stderr.write(f"\nrun.py: not started ({why_late}): {', '.join(late)}\n")
    if rtree:  # T-4275: only a run that read this cache reports its recent flaky classes
        with contextlib.suppress(Exception):  # optional diagnostics never change the verdict
            if (helper := sampo_helper()) and (note := helper.flaky_note(events_path(cache))):
                sys.stderr.write("\n" + note)
    if ci:
        print("\n".join(summary_notes(results, time.time() - t0, a.deadline)), flush=True)
    total = sum(r[3] for r in results)
    cached = f"; {sum(skip.values())} more green in the cache" if skip else ""  # T-3502: core._SOME_TESTS reads it
    # T-16033: a pass of the cut run is this check's own, on this tree: the record counts it as run, and says how many
    resumed = skip if resume else {}
    cached += f" ({len(resumed)} classes taken from the cut run of this tree)" if resumed else ""
    partial_jobs = []
    partial = partial_note(results, partial_jobs)
    cached += partial
    cached += joined_note(joined, joins.want if joins else {})  # T-4267: so does it; T-4406: which classes, this run's count
    cached += f"; flaky {len(flaky)} (red before on these inputs, green now)" if flaky else ""  # T-4269
    slow = slowest(results, 3)
    if TIMED_OUT:
        sys.stderr.write(f"\nrun.py: {timeout_note(timed_out())}\n")
    if partial_jobs:  # T-15613: a land that refuses a partial run names these (fastmerge._selected)
        sys.stderr.write(f"\nrun.py: not every test ran in: {', '.join(sorted(partial_jobs)[:20])}\n")
    if skipped():
        sys.stderr.write(f"\nleft out (FOREMAN_SKIP_TESTS):{', '.join(sorted(skipped()))}")
    for cid, s, usual, why in cpu_red:  # T-3757: a red class like any other, so the train's probes narrow to it
        sys.stderr.write(f"\n==== {cid}\nrun.py: {_cost_failure(s, why)}"
                         + (f" ({usual:.1f} s)" if usual is not None else "") + "\n")
    # T-3936: a class the deadline cut is 'not run', never 'failed': the host was slow, nothing regressed
    real, stopped = split_failures(failed)
    if resume:  # T-16033: the last word, after every rerun: a class red now, or over its CPU margin, is not kept
        red_cpu = {c for c, *_ in cpu_red}
        resume.keep(lambda: {c: r for c, r in {**{c: rec[c] for c in skip}, **greens(results)}.items() if c not in red_cpu})
    cut_off = {r[0] for r in stopped}
    names = [r[0] for r in real]
    failed_ids = set(names)
    names.extend(c for c, *_ in cpu_red if c not in failed_ids)
    # Split jobs retain their exact method ids for reruns. CPU overages already name the class.
    owners = list(dict.fromkeys(owner(j) if j in failed_ids else j for j in names))
    classes_failed = len(owners)
    # Only collapse the footer when several jobs share an owner. Keep every rerun ID above it.
    preview = owners if classes_failed < len(names) else names
    said = ", ".join(preview[:5]) + (f", +{classes_failed - 5} more" if classes_failed > 5 else "")
    spawns = {k: sum(row.get(k, 0) for _, _, row in ATTEMPTS) for k in SPAWN_KINDS}
    starts = "spawns " + " ".join(f"{k}={v}" for k, v in spawns.items())
    me = resource.getrusage(resource.RUSAGE_SELF) if resource else None
    spent = sum(secs or 0 for _, secs, _ in ATTEMPTS) + (me.ru_utime + me.ru_stime if me else 0)  # T-3757: the classes' own count, and run.py's
    try:  # T-4268: the run's record, red or green, for `run.py --last` and the check's naming of what failed; never the
        # run's result (not for a test's own run.py in a slot, nor outside git)
        if not _env(SLOT_ENV) and (where := _where()):
            entire = not (a.names or a.k or a.p or a.shard or skipped())  # else a selection: its green says less
            sel = " ".join(sys.argv[1:]) + (f" (left out: {', '.join(sorted(skipped()))})" if skipped() else "")
            # A builder's -k selection bypasses the class cache. It still needs its own final read.
            start_tree = rtree or key_tree
            end_tree = end_tree or (tree() if start_tree else None)
            start_id = tree_id(start_tree[1]) if start_tree else ""
            end_id = tree_id(end_tree[1]) if end_tree else ""
            ents = fail_entries(real, owner, cpu_red)
            red = _redactor()
            ents = safe_entries(ents, red if any(e["text"] or e["first"] for e in ents if not e.get("own")) else None)
            # T-4446: argv and the selection hold a test name or a token pasted by mistake: through the redactor, or not kept
            shown = (lambda s: red(s) if red else "")
            made = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "t": round(time.time(), 3),
                    "worktree": where[0], "tree": start_id, "tree_end": end_id, "run_id": run_id or "",
                    "argv": [shown(x) for x in sys.argv[1:]], "whole": entire,
                    "selection": "" if entire else shown(sel.strip()), "partial": bool(partial),
                    "ok": run_ok(failed, cpu_red, total, skip, joined, ENDED), "ran": total + sum(resumed.values()),  # T-4446: joined is green
                    "cached": sum(skip.values()) - sum(resumed.values()), "joined": len(joined),  # T-5557: a run whose every class was joined is green
                    **({"resumed": len(resumed)} if resumed else {}),  # T-16033: classes of the cut run, in ran and classes
                    "n_failed": len(names), "n_not_run": len(stopped), "admission_s": round(admission_s, 3),
                    "n_admission_stop": len(queued),
                    **({"selected": len(picked), "of_tests": len(ids)} if a.k else {}),  # T-4342: K of M selected
                    **({"selection_key": key} if key and start_id and start_id == end_id else {}),  # T-6569
                    **slot_fields(t0, time.time()),
                    "classes": len({owner(r[0]) for r in results}) + len(resumed),  # T-4491: the deadline line says 'N of M classes ran'
                    "classes_failed": classes_failed,
                    "classes_not_run": len({owner(r[0]) for r in stopped}),
                    **record_failures(ents, names), **record_partials(partial_jobs),
                    **({"timed_out": timed_out()} if TIMED_OUT else {}),
                    **({"unconfirmed": dict(list(unconfirmed.items())[:NOT_RUN_MAX])} if unconfirmed else {}),
                    "not_run": [r[0] for r in stopped][:NOT_RUN_MAX],
                    # T-4253: the slowest finished classes, named on the deadline line beside the still-running ones. T-7692: a
                    # class the deadline killed has its full time but did not finish: it was named on both lists
                    "slow": [[r[0], round(r[4], 1)] for r in sorted(results, key=lambda r: -r[4]) if r[0] not in cut_off][:3],
                    "spawns": spawns, "origin": origin, "cpu_s": round(spent, 2), "saved_cpu_s": round(saved, 2),  # T-6006
                    "reused": sorted(skip)[:NAMED_MAX * 8],
                    "routed_local": dict(sorted(ROUTED_LOCAL.items())[:NAMED_MAX * 8])}  # T-12429: browser classes that ran here, and why
            if origin == "verify" and entire and made["ok"] and not (len(skip) > len(resumed) or joined or stopped or queued):
                with contextlib.suppress(Exception):  # no module proof means a fresh run at close
                    made["verified_modules"] = verified_modules(results + [(c, 0, "", n, 0.0) for c, n in resumed.items()], owner)
            if rtree:  # T-4269: what each red class read, so a later run on the same inputs knows it red; and the flaky ones
                made["inputs"] = red_inputs([e["class"] for e in ents if not e.get("own")], real, owner,
                                            shared(*rtree[:2]), *rtree[:2], value)
                made["cleared"] = flaky
            per_class_starts = costs = None
            with contextlib.suppress(Exception):  # T-6050: preserve the original lookup even after a resample invalidation
                costs = class_costs(owner, skip, joined, recs if rtree and (a.names or reuse) else None,
                                    rec if rtree else {}, drawn)
                per_class_starts = class_spawns(owner)
            try:
                record_run(where[1], {**made, "lines": record_lines(made)}, costs=costs, starts=per_class_starts)
                if resume and not (stopped or ENDED or unconfirmed):
                    resume.drop()  # T-16033: every class has run and the record says so: the next check starts over
            finally:  # T-4268: a failed receipt still consumed CPU. Keep both cost reports independent.
                with contextlib.suppress(Exception):  # CPU telemetry can never take down a test run
                    if helper := sampo_helper():
                        helper.record_cost(made)
                try:  # T-6006: its own message: a CPU log that can't be written never reads as a lost run record
                    log_cpu(where[1], {k: made.get(k) for k in ("t", "origin", "cpu_s", "saved_cpu_s", "ran", "cached", "ok", "whole",
                                                                "worktree", "tree", "run_id", "admission_s", "waited_wall_s",
                                                                "n_failed", "n_not_run", "n_admission_stop")}
                            | {"reused": len(skip), "wall_s": round(time.time() - t0, 1)})
                except Exception as e:
                    sys.stderr.write(f"run.py: the CPU log was not written (T-6006): {repr(e)[:200]}\n")
            if entire:  # T-9091: the hit rate over the newest runs, before and after the change, read from the folder
                sys.stderr.write(hit_line(runs_dir(where[1])) + "\n")
    except Exception as e:
        sys.stderr.write(f"run.py: the run's record was not written (T-4268): {repr(e)[:200]}\n")
    if note := runtime_refusal_note(real, owner):
        sys.stderr.write("\n" + note)
    sys.stderr.write("".join(f"\n  failed class: {n}" for n in names) + ("\n" if names else ""))  # T-3397: all of them, one per line
    if WORKER_POOL and (line := WORKER_POOL[0].summary()):  # T-11091: by worker name, never an address
        sys.stderr.write(f"\nrun.py: {line}\n")
    if WARM.get("pool"):  # T-12435: the warm worker's one line, then it ends (its atexit and its starter check cover the rest)
        if line := WARM["pool"].summary():
            sys.stderr.write(f"\nrun.py: {line}\n")
        WARM["pool"].close()
    if WORKER_POOL:
        WORKER_POOL[0].close()  # each box's container, copy and lease of this run go now (atexit and the time limit cover the rest)
    if skip:  # T-6134: each cached class's recorded count, one line before the Ran line that carries the total
        sys.stderr.write("\ncached (recorded counts, not rerun): " + ", ".join(f"{k} {n}" for k, n in sorted(skip.items()))
                         + "\n")
    # T-14607: retain the timeout sentinel for callers, but keep the real
    # cause visible in the tail when admission alone cut a short run.
    admission = bool(queued) and len(queued) == len(stopped)
    why = "worker or local admission deadline" if admission else "deadline"
    incomplete = f"INCOMPLETE ({why}, suite limit {a.deadline}s)" if admission else "INCOMPLETE (stopped at its deadline)"
    if unconfirmed:
        incomplete = "INCOMPLETE (unconfirmed failure)"
    sys.stderr.write(f"\nRan {total} tests in {time.time() - t0:.1f}s ({len(todo)} jobs, {a.j} at a time; "
                     f"slowest: {slow}; {starts}; cpu {spent:.1f} s{slot_notes(WAITED, WAIT_SPANS, left_now(), time.time() - t0)}){cached}\n\n"
                     f"{f'FAILED ({classes_failed} classes: {said})' if names else 'INCOMPLETE (ended from outside)' if ENDED else incomplete if stopped else 'OK' if total or skip or joined else 'NO TESTS RAN'}\n")
    if stopped:
        sys.stderr.write(f"not run ({ENDED_TEXT if ENDED else why}): {len(stopped)}\n"
                         + "".join(f"  not run class: {r[0]}\n" for r in stopped))
        if unasked and not ENDED and not queued:  # T-4262: the rerun line a short run's default needs
            sys.stderr.write(rerun_hint(a.deadline))
    if ENDED:  # T-4399: the exit code says how the run ended (143 SIGTERM, 130 SIGINT, as the shell's own), never 124
        return 128 + ENDED[0]
    if unconfirmed and not names:
        # 125 keeps a single red distinct from host timeouts and outside
        # signals. core.incomplete_check rejects it as reversal evidence.
        sys.stderr.write("run.py: unconfirmed failure, confirmation did not finish\n")
        return 125
    # T-2944: stopped at its own deadline with nothing really failed: exit 124 and say so last, so a caller (the
    # sentinel's re-verify) reads a busy machine, not a regression
    if stopped and not names:
        sys.stderr.write("run.py: stopped at its deadline\n")
        return 124
    return 1 if failed or cpu_red or not (total or skip or joined) else 0


def _end_from_outside(signum, frame):
    """T-4399: SIGTERM or SIGINT from outside (a shell's timeout, a Ctrl-C) ends the run the way --deadline does: the
    classes still running are killed, the ones not started are not run, and the report says so. The default handlers
    come back at once, so a second signal ends the process without waiting for the report."""
    ENDED.append(signum)
    for s in (signal.SIGTERM, signal.SIGINT):
        signal.signal(s, signal.SIG_DFL)


def _with_end_handlers(fn, a):
    """T-4399: fn(a) (a suite run) with the end handlers installed, and the callers' own handlers back when it returns:
    a run imported and called in-process keeps its signals."""
    old = {s: signal.signal(s, _end_from_outside) for s in (signal.SIGTERM, signal.SIGINT)}
    try:
        return fn(a)
    finally:
        for s, h in old.items():
            signal.signal(s, signal.SIG_DFL if h is None else h)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # T-1911: a crash after the notes was a bare exit 1 in CI
        if os.environ.get("GITHUB_ACTIONS"):
            print(f"::error title=run.py::run.py crashed: {e!r}"[:1000], flush=True)
        raise
