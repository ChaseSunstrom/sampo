"""T-11205: the project settings that have a verb of their own, shown in `sampo config` with their type, their default and that
verb. They are read-only here: each verb checks what a plain write would skip (a consent, a runner that exists, a user's own
word). The other cat_*.py modules hold the settings `sampo config` can also write; test_knobs_walk finds a setting that is in
none of them. A command or an address is shown as a count or a yes, never as its text: it can hold a private value."""
import time

from sampo import core as c
from sampo.knobs import layers as L
from sampo.knobs.cat_work import _Shown
from sampo.knobs.registry import Knob


class _Field(_Shown):
    """One or more project fields read through `pick(meta)`; `fields` names them for the walk."""

    def __init__(self, fields, pick, verb):
        super().__init__(None, verb)
        self.fields, self.pick = tuple(fields.split()), pick

    def read(self, slug):
        from sampo.knobs.cat_spend import _project
        meta = c.consent_meta(c.read_meta(_project(slug)))  # as the readers do: a consent under a state override reads as none
        return self.pick(meta) if any(meta.get(f) is not None for f in self.fields) else L.MISSING


def _is(field, on=True):
    return lambda m: bool(m.get(field)) is on


def _on(field, default=False):
    """The "on" of a record such as {"on": true, "round": 3}."""
    return lambda m: bool(m[field].get("on", default)) if isinstance(m.get(field), dict) else default


def _bound(m):
    """A contract that still stops the work: not one that ended, nor one whose hour has passed and nobody noted it yet."""
    from sampo import contract
    k = m.get("contract")
    return bool(isinstance(k, dict) and k and not k.get("ended") and not contract._expired(k, time.time()))


# (key, type, default, what it changes, the project's fields, how to read them, the verb that changes it, choices)
_ROWS = (
    ("project.sensitive", "bool", False, "asks you before every change in this repo", "sensitive", _is("sensitive"), "sampo sensitive on|off", ()),
    ("project.hooks", "choice", "full", "lite runs only the guard's hook here, full runs every hook", "posture",
     lambda m: "lite" if m["posture"] == "lite" else "full", "sampo posture lite|full", ("full", "lite")),
    ("project.approve_reads", "bool", False, "answers Claude Code's permission dialog for commands that only read", "approve_reads",
     _is("approve_reads"), "sampo approve-reads on|off", ()),
    ("project.sync", "bool", False, "keeps this project's tasks in the repo so that a clone has them", "sync", _is("sync"), "sampo sync on|off", ()),
    ("project.sandbox", "bool", True, "confines unattended work to its own folders and domains", "sandbox", _on("sandbox", True), "sampo sandbox on|off", ()),
    ("models.default", "choice", "haiku", "haiku: every builder starts on Haiku; route: the history picks the model", "models_default",
     lambda m: "route" if m["models_default"] == "route" else "haiku", "sampo models default haiku|route", ("haiku", "route")),
    ("models.claude_bench", "bool", False, "lets benchmarks, evals and comparisons call a Claude model", "claude_bench non_claude_workers",
     _is("claude_bench"), "sampo claude-bench on|off", ()),
    ("models.code_runner", "str", "", "the runner that sampo code starts here; empty: the machine's own", "code_runner",
     lambda m: str(m["code_runner"] or ""), "sampo code runners --use NAME --here", ()),
    ("run.servers", "list", (), "the model servers a run may give work to", "run_servers", lambda m: list(m["run_servers"] or ()),
     "sampo run --servers NAMES --save", ()),
    ("run.slate", "int", 0, "how many batches of related tasks a run keeps open, 0 for none", "run_slate", lambda m: int(m["run_slate"] or 0),
     "sampo run --slate N --save", ()),
    ("checks.commands", "int", 0, "how many commands must pass before a task closes", "checks check_paths", lambda m: len(m.get("checks") or ()),
     "sampo check add CMD", ()),
    ("checks.on_write", "int", 0, "how many kinds of file are checked as they are written", "onwrite", lambda m: len(m["onwrite"] or ()),
     "sampo check onwrite GLOB CMD", ()),
    ("checks.affected", "bool", False, "whether a command names the tests that a change needs", "affected affected_by",
     lambda m: bool(m.get("affected") or m.get("affected_by")), "sampo check affected CMD", ()),
    ("checks.smoke", "bool", False, "whether a check opens the product as its user does before a close", "smoke",
     lambda m: bool(m["smoke"]) and "off" not in m["smoke"], "sampo smoke set", ()),
    ("checks.smoke_strict", "bool", False, "makes a smoke warning stop the close too", "smoke_strict", _is("smoke_strict"), "sampo smoke set strict on|off", ()),
    ("checks.stage_rules", "int", 0, "how many rules change who is asked at a stage of the work", "stage_rules", lambda m: len(m["stage_rules"] or ()),
     "sampo gate rules", ()),
    ("loop.on", "bool", False, "starts the next round of ideas when the queue is empty", "loop", _on("loop"), "sampo loop on|off", ()),
    ("loop.contract", "bool", False, "whether unattended work here stops at a set hour or spend", "contract", _bound, "sampo contract --until|--usd|--tokens", ()),
    ("loop.improve_every", "int", 0, "a self-improvement pass after this many closed tasks, 0 for never", "rsi_every",
     lambda m: int(m["rsi_every"] or 0), "sampo friction --every N", ()),
    ("tasks.relate", "bool", True, "finds the dependencies between new tasks once a day", "relate_off", _is("relate_off", False), "sampo relate --on", ()),
    ("tasks.library", "bool", True, "adds the stack cards that fit to a task's brief", "lib_inject", _is("lib_inject"), "sampo lib inject on|off", ()),
    ("tasks.steer_live", "bool", True, "writes a steer you type out as a queued task", "steer_live", _is("steer_live"), "sampo exam steer live on|off", ()),
    ("review.each_turn", "bool", False, "reviews the edits of each turn when it ends", "turn_review", _on("turn_review"), "sampo turnreview on|off", ()),
)
KNOBS = [Knob(key, kind, default, "%s (%s)" % (doc, verb), choices=choices, owner=True)  # T-11205: in an organization only an owner sets these
         for key, kind, default, doc, _, _, verb, choices in _ROWS]
PROJECT_ADAPTERS = {key: _Field(fields, pick, verb) for key, _, _, _, fields, pick, verb, _ in _ROWS}
