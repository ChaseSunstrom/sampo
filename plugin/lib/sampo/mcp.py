"""fm mcp (T-0245): Sampo's memory and state as read-only MCP tools over stdio — JSON-RPC 2.0, one message a line,
stdlib only — so other agents and clients can read the project's state, next action, recall, research notes and
briefs. Each tool runs the matching read-only fm command (the CLI stays the one implementation), except do (T-3923),
which runs a registered one-call routine's verbs, card_find and card_call (T-5603), which serve read cards only, and card_show (T-5132), which reads one card's definition by name without running it; everything sent is
redacted; a sensitive project serves nothing. T-5885: the plugin manifest (plugin/.claude-plugin/plugin.json,
mcpServers.sampo) registers it, so a Claude Code session and its builders get the tools (deferred: only the names
cost context) with no step from the user; `sensitive on` makes it serve nothing for a project, and
`claude mcp`/the plugin's own disable switches it off for good.
T-0946: plus the stack library (lib_suggest, lib_search, lib_show) and the read-only instruments (outline, sym,
impact, why, fail on given text, logs, data, trace), whose path inputs must resolve inside the project; every value
is length-capped and never starts with '-'; each call has a timeout. `fm mcp new` scaffolds a server for any CLI;
`fm mcp register` prints the line that adds one to a harness.
T-13168 (K-395506): batch runs up to 8 of these read calls in one call, each answered under its own label, in order.
T-13192: the lead's write verbs (WRITES) are written and switched off (HOOK_MARKS): nothing here writes."""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

from sampo import core as c
from sampo import instr
from sampo.base import deniedfiles

VERSION = "2025-06-18"  # what initialize answers a client that names none
MODERN = "2026-07-28"  # stateless: no initialize, no ping
SUPPORTED = (MODERN, VERSION)
META_VERSION = "io.modelcontextprotocol/protocolVersion"
_TEXT = {"type": "object", "properties": {}, "additionalProperties": False}
PATH_CAP, QUERY_CAP, TEXT_CAP = 1000, 500, 200_000
SECTIONS = ["verify", "test", "do", "avoid", "review"]
BATCH_MAX, BATCH_SECTION, BATCH_TOTAL = 8, 12_000, 24_000  # K-395506: entries per batch; characters kept per entry, at most in all
BATCH_REFUSED = ("do", "decide", "batch", "connector_call", "tree")  # a connector's call leaves the machine; do runs routines that change state, decide books a ledger event, tree starts paid work, batch never nests
# a routine runs the checkout's own code (a mod's tests), and this server stands outside the sandbox a worker's Bash is in
TREE_STARTS = ("run", "resume", "stop")  # T-15274: what starts or ends paid work; the other actions only read
DO_IN_BASH = "an unattended worker runs a routine with the Bash tool (sampo do NAME), where it stays in the worker's sandbox"


def _obj(required=(), **props):
    return {"type": "object", "properties": props, "required": list(required), "additionalProperties": False}


def _around(args):
    """The --around count of out (T-6128): a whole number from 0 to 20, as the verb's argument."""
    v = args.get("around")
    if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 20:
        raise _Bad("around: a whole number from 0 to 20")
    return str(v)


def _str(desc, cap=PATH_CAP, **more):
    return {"type": "string", "description": desc, "maxLength": cap, **more}


def _instr(name):
    """An instrument's input schema, from fminstr's registry, with each value capped."""
    s = instr.schema(name)
    for v in s["properties"].values():
        v["maxLength"] = PATH_CAP
    return s


def _say(name):
    cap, summary, _ = instr.TOOLS[name]
    return f"{summary[0].upper()}{summary[1:]} (at most {cap} lines; paths inside the project only)."


_FAIL = dict(_instr("fail"), properties={"text": _str("the test runner's failure output", TEXT_CAP)}, required=["text"])
TOOLS = [
    ("state", "The project's Sampo state: active task, queue, inbox, blocked work.", _TEXT, lambda a, p: ["state"]),
    ("next", "The one next required action and its procedure.", _TEXT, lambda a, p: ["next"]),
    ("profile", "The user's standing preferences (their machine-local profile, also the sampo://profile resource): how "
     "they want work done, read before acting.", _TEXT, None),  # T-3672
    ("recall", "Past work, decisions, lessons and research related to a question.",
     {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
     lambda a, p: ["recall", _need(a, "query", r"[^\x00-][^\x00]{0,499}")]),  # review: no leading -, so never a flag
    ("research_list", "The names of the project's saved research notes, newest first.", _TEXT, None),
    ("research_read", "One saved research note by name (from research_list).",
     {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}, None),
    ("task_show", "A task's brief: request, interpretation, criteria, steps, evidence and log.",
     {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]},
     lambda a, p: ["task", "show", _need(a, "id", r"T-[0-9]{4,}")]),
    ("checks", "The project's last gate run (fm check): each command, its exit and time.", _TEXT, None),
    ("find", "Likely defects in the project or a folder in it, worst first: untested public code, imports no manifest "
     "declares, SQL built from a parameter, docs naming code that doesn't exist, secrets. Each is unproven until a "
     "failing test shows it; nothing in the tree runs.", _obj(path=_str("a folder inside the project (default: its root)")),
     lambda a, p: ["find", os.path.join(".", _inside(p, a, "path")) if a.get("path") else ".", "--rank"]),  # ./: never a flag
    # T-0946: the stack library
    ("lib_suggest", "Stack-library cards that fit this project's languages, frameworks and tools.", _TEXT,
     lambda a, p: ["lib", "suggest"]),
    ("lib_search", "Stack-library cards and installed plugins' skills matching topic words.",
     _obj(["query"], query=_str("topic words", QUERY_CAP)), lambda a, p: ["lib", "search", _val(a, "query", QUERY_CAP)]),
    ("lib_show", "One stack-library card (from lib_search or lib_suggest), or only some of its sections.",
     _obj(["name"], name=_str("a card name, or plugin:skill", 200), section=_str("only this section", 20, enum=SECTIONS)),
     lambda a, p: ["lib", "show", _val(a, "name", 200)] + (["--section", _val(a, "section", 20, SECTIONS)]
                                                           if "section" in a else [])),
    # T-0946: the read-only instruments, paths confined to the project
    ("outline", "A file's definitions with line ranges.",
     _obj(["path"], path=_str("a file in the project"),
          grep=_str("optional regex (case-sensitive) the definitions' printed labels must match, e.g. def NAME (T-4923)",
                    QUERY_CAP)),
     lambda a, p: ["outline", _inside(p, a, "path")] + (["--grep", _val(a, "grep", QUERY_CAP)] if "grep" in a else [])),
    ("impact", "Likely tests and dependents of a path.", _obj(["path"], path=_str("a path in the project")),
     lambda a, p: ["impact", _inside(p, a, "path")]),
    ("why", "The commits and Sampo tasks behind FILE[:LINE], with their lessons.",
     _obj(["target"], target=_str("FILE or FILE:LINE in the project")),
     lambda a, p: ["why", _inside(p, a, "target", r"(.*?)(?::\d+)?")]),
    ("sym", _say("sym"), _instr("sym"), lambda a, p: ["sym", _inside(p, a, "target", r"(.*):[^:/]+")]),
    ("fail", _say("fail").replace("paths inside the project only", "from the given text"), _FAIL, None),
    ("logs", _say("logs"), _instr("logs"),
     lambda a, p: ["logs", _inside(p, a, "file")] + (["--since-good", _inside(p, a, "since_good")]
                                                     if "since_good" in a else [])),
    ("data", _say("data"), _instr("data"), lambda a, p: ["data", _inside(p, a, "file")]),
    ("trace", _say("trace"), dict(_instr("trace"), required=["file"]),  # no stdin here: the file is required
     lambda a, p: ["trace", _inside(p, a, "file")]),
    # T-6128: a saved Bash output's part, by the ID its compact note names (sampo out); read-only, this session's only
    ("out", "A part of a saved full output by its compact ID (the note names it): grep hits with context, or a line "
     "range (sampo out). Reads only; this session's saved outputs.",
     _obj(["id"], id=_str("the compact output's ID, 12 hex digits, from its note", 12),
          grep=_str("a regex: its matching lines, with context", 200), lines=_str("an inclusive line range, A-B", 17),
          around={"type": "integer", "minimum": 0, "maximum": 20, "description": "context lines per side with grep (default 2)"}),
     lambda a, p: ["out", _need(a, "id", r"[0-9a-f]{12}")] + (["--grep", _val(a, "grep", 200)] if "grep" in a else [])
     + (["--lines", _need(a, "lines", r"[0-9]{1,8}-[0-9]{1,8}")] if "lines" in a else [])
     + (["--around", _around(a)] if "around" in a else [])),
    ("exam_scorecard", "Genesis' done gate for the user (fm exam scorecard): each gen-0 §2 capability's state on its "
     "held-out exam, the top gaps, and how many Haiku smoke lines it left out.", _TEXT,
     lambda a, p: ["exam", "scorecard"]),
    ("genesis_status", "The Genesis tower's status (fm genesis status): which generation it's on, its files, coverage, "
     "the next action (none while switched off), the last exam result.", _TEXT, lambda a, p: ["genesis", "status"]),  # T-2201
    ("triggers", "Each trigger that files tasks (T-2276): fired, done, dropped, open, precision, route; the builder "
     "lanes recovering and the self-fix trials (T-2364), as JSON. Read-only.", _TEXT,
     lambda a, p: ["triggers", "--json"]),
    ("goal", "The standing goal (T-2141): its text, items with their state, the one progress line, and the verdict "
     "fm goal verdict last stored. Reads meta and briefs only; it runs no check.", _TEXT, None),
    ("calibration", "Judgment's track record (T-2344): stated-confidence buckets per kind, the Brier beside the base rate's, "
     "the research and race bars, races run and how often the first choice lost, tasks parked at a one-way door. "
     "Read-only: it settles nothing and moves no bar (fm outcomes --judgment does).", _TEXT, None),
    ("which", "What already does a piece of work (fm which, T-2378): past fixes, project tools, MCP servers, binaries, "
     "skills, playbooks, fm commands, stack cards and plugins that hold its words, each shelf's best first. Read-only: "
     "it logs no search receipt.", _obj(["task"], task=_str("the work, in words", cap=300)), None),
    ("proof", "Done tasks no run here proved, by kind (fm prove --rollup, T-2395): typed, red, ui, docs, perf, claimed, meaning "
     "and the rest, each row's needs with the command that closes it. Read before calling work verified.", _TEXT,
     lambda a, p: ["prove", "--rollup", "--json"]),
    ("grants", "Install grants queued for the user (T-2374): per open task, what is asked and why, the miss behind it, "
     "what was searched, the fallback, and what a yes unblocks. Read-only: a grant is the user's to answer.", _TEXT, None),
    ("decide", "One choice among 2 to 12 by Sampo's model layer (T-2489): local backends before cloud, the first "
     "answer whose probability clears 0.8, as {choice, probability, backend, cleared, tried}; booked as mcp-KIND for "
     "calibration. It advises; it gates nothing.",
     _obj(["kind", "prompt", "choices"], kind=_str("what is decided, e.g. intake-type", cap=40),
          prompt=_str("the question", cap=4000),
          choices={"type": "array", "items": {"type": "string", "maxLength": 80}, "minItems": 2, "maxItems": 12}), None),
    # T-15274: a TREE in one call; run and stop are paid work, so _call refuses them to an unattended worker
    ("tree", "A TREE over this project: action run (words: what the user wants of it, in their words) starts a detached, "
     "paid (at most $40), read-only job that splits the project into pieces, audits and checks each and writes one plan, and "
     "answers its id at once; resume goes on from the same tree's folder with no words (T-15275); status, plan, wishes, stop "
     "(id; none: the newest) and list follow it (sampo tree).",
     _obj(["action"], action=_str("run, resume, status, plan, wishes, stop or list", cap=8),
          words=_str("run: what the tree is for", cap=4000),
          id=_str("resume, status, plan, wishes, stop: the tree's id, e.g. tree-1a2b3c", cap=20)), lambda a, p: _tree_argv(a)),
    # T-3923: one call runs a routine (plugin/macros, sampo do NAME): the same five lines the CLI prints; the name must be
    # a registered routine's, so a client sends no verb of its own
    ("do", "Run a Sampo one-call routine (sampo do NAME; `sampo do --list` names them): its steps run in order and it "
     "answers the five lines sampo do prints. The one tool here that changes state, by the routine's verbs.",
     _obj(["name"], name=_str("the routine's name, e.g. sweep-lanes", cap=40)),
     lambda a, p: ["do", _need(a, "name", r"[a-z][a-z0-9-]{0,39}")]),
    # T-5603: a session finds a read card and runs it in one native call (the card's whole deck is never listed here)
    ("card_find", "The calling cards that fit a task in words, read cards only: at most 3 lines, 'name: purpose' each. "
     "A look: nothing is filed. Ask it first when a task may have a card, before a shell-out to sampo card list.",
     _obj(["text"], text=_str("the task in words, e.g. who calls parse", QUERY_CAP)), None),
    # T-5132: a client reads one card's definition by name (write cards too: reading runs nothing)
    ("card_show", "One calling card's definition by name (card_find names them): its purpose, inputs, and whether it "
     "reads or writes files. Shows a write card too; runs nothing.",
     _obj(["name"], name=_str("a card's name, e.g. py-outline", 41)), None),
    # T-14484: the one tool loaded upfront (ALWAYS_LOAD), so its text names the cards that replace a multi-call search,
    # each with its input keys, as Smith's cards_note teaches a local model; card_find names the rest by task
    ("card_call", "Run a read calling card by name, its inputs as one object; answers what sampo card call prints. One "
     "call replaces a multi-step search: tests-for files=[paths] or symbols=[names] (the tests and exact run commands "
     "that cover a file or name); def-body path= name= (a whole function, method or class by name); py-callers name= "
     "(every definition, call, import and reference of a Python name; 21 to 23 s); py-outline path= (a file's imports, "
     "classes and functions with signatures and lines); read-ranges files=[paths] ranges=[path:from-to] (numbered "
     "ranges of several files at once). Use worktree-relative paths. For read-ranges, pass inputs "
     '{"files":["app.py"],"ranges":["app.py:1-3"]}. For code-slice, pass inputs '
     '{"path":"app.py","ranges":[{"start":1,"end":2}]}. Use card_show for the full schema and card_find for more '
     "cards. Refuses a card that writes files.",
     _obj(["name"], name=_str("a read card's name, e.g. py-outline", 41),
          inputs={"type": "object", "description": "the card's inputs, by its schema (key: value)"}), None),
    ("batch", "Several read calls in one call (K-395506): calls is 1 to 8 {name, arguments} objects, each run as its own "
     "tool would run and answered under its own label, in order; a failing entry doesn't stop the rest. Refuses do, "
     "decide and batch itself, and writes nothing. Each entry keeps its own timeout, within a budget for the whole call.",
     _obj(["calls"], calls={"type": "array", "minItems": 1, "maxItems": BATCH_MAX, "items": {
         "type": "object", "properties": {"name": _str("a tool's name", 40), "arguments": {"type": "object"}},
         "required": ["name"], "additionalProperties": False}}), None),
    # T-10541: a task's connector. The caller names no task: it is the active task of the checkout this server serves
    ("connector_call", "Run one action of a connector for the active task of the checkout this server serves, whoever calls: a "
     "subagent that shares the lead's server uses the lead's task and its rights, so one that builds in a lane does not call "
     "this. That task's brief must name the connector and the action on its connectors line (sampo connect use), and the "
     "connector's own rules still apply: a call may be held until a person says yes. Answers the result as JSON.",
     _obj(["connector", "action"], connector=_str("the connector's name (sampo connect list)", 64),
          action=_str("one of its actions", 64), args={"type": "object", "description": "the action's arguments"}), None),
]
MAX_LINE = 1_000_000

# T-13192: the lead's write verbs. Each is a row: its name, what it does, its schema and the argv its CLI verb takes.
# THEY ARE OFF, whatever the switch says. The hook knows who calls (the lead, a builder, a model) and what the user allowed,
# this process does not; and hook_sees reads only that the plugin's hook covers their names, not that a hook judged this very
# call. This server can be registered under another name, in a harness without the hook, or started from a shell. So first the
# hook has to leave a mark for each call it let through, good once, which _write_verb takes; then HOOK_MARKS may say so.
# With it: SAMPO_MCP_WRITES=1 and hook_sees; the hook judges the call as the shell command it stands for (shell_form), and
# this server asks the guard once more (_write_verb).
HOOK_MARKS = False
WRITES_ENV = "SAMPO_MCP_WRITES"
WRITE_TIMEOUT = 3600  # seconds: a finish or an evidence run holds a test suite, and one cut halfway leaves a half-run check
TOOL_PREFIX = "mcp__plugin_sampo_sampo__"  # how Claude Code names this server's tools to a hook
_LINE, _TID = r"[^\x00\n-][^\x00\n]{0,3999}", r"T-[0-9]{4,}"  # a free argument never starts with -, so it is never a flag


def _opt(args, key, flag, pattern=r"[^\x00]{1,4000}"):
    """["--flag=value"] for an argument given, [] for one left out: one word, so its value is never read as a flag."""
    return [f"{flag}={_need(args, key, pattern)}"] if args.get(key) is not None else []


def _opts(args, key, flag, most=20):
    v = args.get(key)
    if v is None:
        return []
    if not isinstance(v, list) or len(v) > most or any(not isinstance(x, str) or not x or "\x00" in x or len(x) > 4000 for x in v):
        raise _Bad(f"{key}: a list of up to {most} texts")
    return [f"{flag}={x}" for x in v]


def _num(args, key, flag):
    v = args.get(key)
    if v is None:
        return []
    if not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= 999:
        raise _Bad(f"{key}: a whole number from 1 to 999")
    return [f"{flag}={v}"]


def _set_argv(a, p):
    """task set: plain keys only. A grant and an approval are the user's to give, never a tool argument."""
    pairs = a.get("values")
    if not isinstance(pairs, dict) or not 1 <= len(pairs) <= 20:
        raise _Bad("values: an object of 1 to 20 key: text pairs")
    out = ["task", "set", _need(a, "id", _TID)]
    for k, v in pairs.items():
        if not re.fullmatch(r"[a-z][a-z_]{0,39}[+-]?", k) or not isinstance(v, str) or "\x00" in v or len(v) > 4000:
            raise _Bad("values: each key is a brief's field, each value a text")
        if k.rstrip("+-") in ("allow", "approved"):
            raise _Bad(f"{k.rstrip('+-')} is the user's to give: sampo ask {a['id']} CATEGORY")
        out.append(f"{k}={v}")
    return out + _opt(a, "log", "--log")


def _ac_argv(a, p):
    act = _need(a, "action", r"add|check|edit")
    out = ["task", "ac", _need(a, "id", _TID), act]
    if act == "add":
        out.append(_need(a, "text", _LINE))
    elif not _num(a, "n", "n"):
        raise _Bad("n: the criterion's number, needed to check or edit one")
    else:
        out += [str(a["n"]), *(_opt(a, "text", "--text") if act == "edit" else [])]
    return out + _opt(a, "verify", "--verify") + _opt(a, "why", "--why")


_ID = _str("the task, e.g. T-0123", 12)
_LIST = {"type": "array", "items": {"type": "string", "maxLength": 4000}, "maxItems": 20}
WRITES = [
    ("task_new", "Write: a new task with its criteria and steps (sampo task new).",
     _obj(["title", "type", "tier"], title=_str("what to do", 4000), type=_str("FIX, FEATURE, CLEAN, …", 20),
          tier=_str("S, M or L", 2), ac=dict(_LIST, description="criteria, each 'TEXT :: CMD'"),
          step=dict(_LIST, description="steps, in order"), scope=dict(_LIST, description="the files it may change"),
          focus={"type": "boolean", "description": "work on it now"}),
     lambda a, p: ["task", "new", _need(a, "title", _LINE), *_opt(a, "type", "--type", r"[A-Za-z]{2,20}"), *_opt(a, "tier", "--tier", r"[SMLsml]"),
                   *_opts(a, "ac", "--ac"), *_opts(a, "step", "--step"), *_opts(a, "scope", "--scope"),
                   *(["--focus"] if a.get("focus") is True else [])]),
    ("task_log", "Write: a note, steer or decision into a task's log (sampo task log).",
     _obj(["id", "text"], id=_ID, text=_str("the note, one line", 4000)),
     lambda a, p: ["task", "log", _need(a, "id", _TID), _need(a, "text", _LINE)]),
    ("task_set", "Write: a task's fields (sampo task set). Not allow or approved: those are the user's to give.",
     _obj(["id", "values"], id=_ID, values={"type": "object", "description": "field: text, e.g. {\"priority\": \"urgent\"}"},
          log=_str("why, kept in the log", 4000)), _set_argv),
    ("task_ac", "Write: add, check or edit one acceptance criterion (sampo task ac).",
     _obj(["id", "action"], id=_ID, action={"type": "string", "enum": ["add", "check", "edit"]},
          n={"type": "integer", "description": "check, edit: the criterion's number"}, text=_str("add, edit: its text", 4000),
          verify=_str("the command that checks it", 4000), why=_str("edit: why the plan changes", 4000)), _ac_argv),
    ("task_evidence", "Write: run a check and record its result on a step or a criterion (sampo task evidence --run).",
     _obj(["id", "run"], id=_ID, run=_str("the command to run", 4000), step={"type": "integer"}, ac={"type": "integer"}),
     lambda a, p: ["task", "evidence", _need(a, "id", _TID), *_num(a, "step", "--step"), *_num(a, "ac", "--ac"), *_opt(a, "run", "--run")]),
    ("task_finish", "Write: the one-call close: checks, audits, docs, done (sampo task finish).",
     _obj(["id", "audit"], id=_ID, audit=_str("how the audits were done", 4000), run=_str("the check for steps without one", 4000),
          lens=dict(_LIST, description="M or L: '<lens>: <result>' per audit lens"), dry={"type": "boolean", "description": "only list what it would refuse"}),
     lambda a, p: ["task", "finish", _need(a, "id", _TID), *_opt(a, "audit", "--audit"), *_opt(a, "run", "--run"), *_opts(a, "lens", "--lens"),
                   *(["--dry"] if a.get("dry") is True else [])]),
    ("capture", "Write: a request or finding into the inbox (sampo capture).",
     _obj(["text"], text=_str("the request, in its own words", 4000), type=_str("FIX, FEATURE, …", 20),
          source={"type": "string", "enum": ["user", "discovered", "followup"]}),
     lambda a, p: ["capture", _need(a, "text", r"[^\x00-][^\x00]{0,3999}"), *_opt(a, "type", "--type", r"[A-Za-z]{2,20}"),
                   *_opt(a, "source", "--source", r"user|discovered|followup")]),
    ("intake", "Write: a block of tagged requests (FIX: …, FEATURE: …) into tasks (sampo intake).",
     _obj(["text"], text=_str("the block", TEXT_CAP)), lambda a, p: ["intake", _need(a, "text", r"[^\x00-][^\x00]{0,199999}")]),
    ("lane", "Write: one lane action on a task: brief, pilot, merge, recover or fixes (sampo lane ACTION ID).",
     _obj(["action", "id"], action={"type": "string", "enum": ["brief", "pilot", "merge", "recover", "fixes"]}, id=_ID),
     lambda a, p: ["lane", _need(a, "action", r"brief|pilot|merge|recover|fixes"), _need(a, "id", _TID)]),
]


def shell_form(name, args):
    """The shell command a write tool's call stands for, for the hook to judge as it judges a typed one: None for a tool
    that is no write. A call this server would refuse for its arguments stands for the bare verb."""
    if name == "tree":  # T-15274: run, resume and stop are judged as typed; status, plan and list are reads
        if not isinstance(args, dict) or args.get("action") not in TREE_STARTS:
            return None
        try:
            return shlex.join(["sampo", *_tree_argv(args)])
        except _Bad:
            return f"sampo tree {args['action']}"
    row = next((t for t in WRITES if t[0] == name), None)
    if row is None:
        return None
    try:
        return shlex.join(["sampo", *_write_argv(row, args, None)])
    except _Bad:
        return shlex.join(["sampo", *name.split("_")])


def _write_argv(row, args, p):
    if not isinstance(args, dict) or set(args) - set(row[2]["properties"]):
        raise _Bad(f"arguments: an object with only {', '.join(row[2]['properties'])}")
    return row[3](args, p)


def hook_sees(path=None):
    """Whether the plugin's PreToolUse hook is asked about every write tool and reads it as its shell form
    (hooks.mcp_write_as_bash): without that no caller is known, so no write is served."""
    from sampo import hooks
    try:
        with open(path or os.path.join(c.PLUGIN_ROOT, "hooks", "hooks.json"), encoding="utf-8") as f:
            rows = [str(m.get("matcher") or "") for m in json.load(f)["hooks"]["PreToolUse"]]
        return callable(getattr(hooks, "mcp_write_as_bash", None)) and all(
            any(re.fullmatch(m, TOOL_PREFIX + t[0]) for m in rows if m) for t in WRITES)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, re.error):
        return False


def writes():
    """The write tools served now. None yet: see HOOK_MARKS. After it, none unless the switch is on and the hook covers them."""
    return WRITES if HOOK_MARKS and c.env_get(WRITES_ENV) == "1" and hook_sees() else []


def _write_verb(p, row, args):
    """(text, is_error) of a write tool: the guard's own check on the command it stands for, then the CLI verb, whose whole
    answer and exit come back."""
    from sampo import cli
    argv = _write_argv(row, args, p)
    try:
        cli.guard_stored(p, c.active_brief(c.load_briefs(p), p.lane), shlex.join(["sampo", *argv]))
    except c.PolicyError as e:
        return str(e), True
    r = subprocess.run([sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), *argv], cwd=p.root, input="",
                       capture_output=True, text=True, errors="replace", timeout=WRITE_TIMEOUT)
    text = "\n".join(x.rstrip() for x in (r.stdout, r.stderr) if x.strip())
    return (text or "(no output)") + (f"\n[exit {r.returncode}]" if r.returncode else ""), bool(r.returncode)


# T-14484: Claude Code defers an MCP tool (its name only, the schema on a ToolSearch) unless its tools/list entry
# carries this _meta key (v2.1.285+). card_call alone is loaded upfront, so a session and its subagents hold the card
# tool as Smith hands a local model its own; every other tool stays deferred, costing no context until asked for.
ALWAYS_LOAD_KEY = "anthropic/alwaysLoad"
ALWAYS_LOAD = frozenset({"card_call"})


class _Bad(Exception):
    pass


def _val(args, key, cap, choices=None):
    """A string argument: present, at most cap characters, never an option (no leading '-'), no NUL."""
    v = args.get(key)
    if not isinstance(v, str) or not v:
        raise _Bad(f"{key}: expected a string")
    if len(v) > cap:
        raise _Bad(f"{key}: over {cap} characters")
    if v.startswith("-") or "\x00" in v:
        raise _Bad(f"{key}: may not start with '-' or hold a NUL")
    if choices and v not in choices:
        raise _Bad(f"{key}: one of {', '.join(choices)}")
    return v


def _tree_argv(args):
    """T-15274: the tree tool's verb. The words go after '--' and may not start with '-'; an id is only a tree's."""
    action = _need(args, "action", r"run|resume|status|plan|wishes|stop|list")
    if action == "run":
        return ["tree", "run", "--", _val(args, "words", 4000)]
    from sampo import treerun  # its own rule for an id: a second one here could drift
    return ["tree", action] + ([_need(args, "id", treerun.ID.pattern)] if "id" in args else [])


def _inside(p, args, key, shape=r"(.*)"):
    """A path argument (group 1 of shape) that resolves, links followed, inside the project's root."""
    v = _val(args, key, PATH_CAP)
    m = re.fullmatch(shape, v, re.S)
    if not m:
        raise _Bad(f"{key}: expected PATH:NAME, got {c.fit(c.plain(v), 80)}")
    root = os.path.realpath(p.root)
    real = os.path.realpath(os.path.join(root, m.group(1))) if m and m.group(1) else ""
    if not real or os.path.commonpath([root, real]) != root:
        raise _Bad(f"{key}: {c.fit(c.plain(v), 80)} is outside the project; only paths under its root are served")
    if _SECRET.search(os.path.relpath(real, root)):
        raise _Bad(f"{key}: {c.fit(c.plain(v), 80)} looks like a secret (.env, keys, credentials, .git): never served")
    return v


_SECRET = deniedfiles.SECRET  # T-15274: one list, with the reviewers' and the tree's, but for their databases (the data tool)


def _need(args, key, pattern):
    v = args.get(key) if isinstance(args, dict) else None
    if not isinstance(v, str) or not re.fullmatch(pattern, v):
        raise _Bad(f"{key}: expected {pattern}")
    return v


def _timeout():
    try:
        return float(os.environ.get("FOREMAN_MCP_TIMEOUT") or 120)
    except ValueError:
        return 120.0


def _fm(p, argv, stdin="", ok=(0,), out_first=False, origin=None):
    # T-0946: stdin is given (empty by default), so a tool never reads the server's own message stream
    env = dict(os.environ, FOREMAN_NO_BACKGROUND="1")
    if origin:
        # T-14509: the child's call rows say who made the call; a process that already names a valid origin (a bench arm)
        # keeps its own name, since callcards.origin_of reads that first; an invalid name is ignored there, so not here
        from sampo import callcards
        if not any(os.environ.get(k, "").strip() in callcards.ORIGINS for k in ("SAMPO_CARD_ORIGIN", "FOREMAN_CARD_ORIGIN")):
            env["SAMPO_CARD_ORIGIN"] = origin
    if argv[:1] == ["do"]:  # T-3923: a routine's `lane land --bg` starts its land, as it does by hand
        env.pop("FOREMAN_NO_BACKGROUND", None)
    r = subprocess.run([sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "fm"), *argv], cwd=p.root, input=stdin,
                       capture_output=True, text=True, errors="replace", timeout=_timeout(), env=env)
    # an allowed non-zero exit (fm find's 1, findings) with nothing on stdout is a crash's traceback, not an answer
    bad = r.returncode not in ok or (r.returncode != 0 and not r.stdout.strip())
    # T-5603 review: out_first for a child that prints its answer, errors included, on stdout (fm card call does)
    return (((r.stdout or r.stderr) if out_first else (r.stderr or r.stdout)) if bad else r.stdout), bad


def _clean(v):
    """T-5132: card text shown as card_find shows it: no control or bidi characters, each string capped."""
    if isinstance(v, str):
        return c.fit(c.plain(v), 2000)
    if isinstance(v, dict):
        return {k: _clean(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_clean(x) for x in v]
    return v


def _no_card(name, found):
    """T-5132: an unknown card name is refused naming the nearest card (the CLI's did-you-mean)."""
    from sampo import callcards
    near = callcards._near(name, found)
    return (f"no card is named {name}" + (f": did you mean {near}?" if near else "") +
            ": card_find names the cards that fit a task")


def _read_card(p, name, found=None):
    """(card, None) for a read card, else (None, why): the check card_find and card_call share (T-5603)."""
    from sampo import callcards
    found = callcards.cards(p.root)[0] if found is None else found
    cd = found.get(name)
    if cd is None:
        return None, _no_card(name, found)
    if not cd["read"]:
        return None, f"{name} writes files: card_call runs read cards only (fm card call runs it in a shell)"
    return cd, None


def _batch(p, args):
    """(text, is_error) for batch (K-395506): every entry is checked before any runs; then each runs through _call,
    in order, under its own label; no entry starts after twice one call's timeout; each answer is cut to its share of
    BATCH_TOTAL; the call errs only if every entry did."""
    calls = args.get("calls")
    if not isinstance(calls, list) or not 1 <= len(calls) <= BATCH_MAX:
        return f"calls: 1 to {BATCH_MAX} entries, each {{name, arguments}}", True
    names = {t[0] for t in TOOLS}
    for i, e in enumerate(calls, 1):
        if not isinstance(e, dict) or set(e) - {"name", "arguments"} or not isinstance(e.get("name"), str) \
                or not isinstance(e.get("arguments", {}), dict):
            return f"calls[{i}]: an object with a name and optional arguments (an object)", True
        if e["name"] in BATCH_REFUSED:
            return f"calls[{i}]: {e['name']} is not served in batch (it changes state, or nests)", True
        if e["name"] not in names:
            return f"calls[{i}]: no such tool: {c.fit(c.plain(e['name']), 60)}", True
    start, sections, failed = time.monotonic(), [], 0
    for i, e in enumerate(calls, 1):
        if time.monotonic() - start > 2 * _timeout():
            text, err = "not run: the batch passed its time budget; call it alone", True
        else:
            text, err = _call(p, e["name"], e.get("arguments", {}))
        cap = min(BATCH_SECTION, BATCH_TOTAL // len(calls))
        if len(text) > cap:
            text = text[:cap] + f"\n… cut at {cap} characters: call {e['name']} alone for all of it"
        sections.append(f"[{i}] {e['name']}{' (error)' if err else ''}\n{text}")
        failed += bool(err)
    return "\n\n".join(sections), failed == len(calls)


def _call(p, name, args):
    """(text, is_error) for one tool call."""
    if c.read_meta(p).get("sensitive"):
        return "sensitive project: fm mcp serves nothing from it", True
    if row := next((t for t in writes() if t[0] == name), None):  # T-13192
        try:
            return _write_verb(p, row, args)
        except _Bad as e:
            return str(e), True
        except subprocess.TimeoutExpired as e:
            return f"timed out after {e.timeout:g} s", True
        except (OSError, subprocess.SubprocessError) as e:
            return f"{type(e).__name__}: {e}", True
    tool = next((t for t in TOOLS if t[0] == name), None)
    if not tool:
        return f"no such tool: {c.fit(c.plain(str(name)), 60)}", True
    if not isinstance(args, dict) or set(args) - set(tool[2]["properties"]):
        return f"arguments: an object with only {', '.join(tool[2]['properties']) or 'no keys'}", True
    if name == "do" and c.unattended_worker():
        return DO_IN_BASH, True
    if name == "tree" and args.get("action") in TREE_STARTS and c.unattended_worker():
        return "an unattended worker starts no tree: the session that launched it does (sampo tree run)", True
    if name == "connector_call":  # T-10541
        from sampo.connectors import taskuse
        given = args.get("args", {})
        if not isinstance(given, dict) or len(json.dumps(given)) > TEXT_CAP:
            return "args: an object of the action's arguments", True
        res = taskuse.call(p, None, str(args.get("connector")), str(args.get("action")), given)
        return json.dumps(res.to_json(), ensure_ascii=False), res.status in ("failed", "denied")
    try:
        folder = os.path.join(p.dir, "research")
        if name == "research_list":
            names = sorted((n for n in os.listdir(folder) if n.endswith(".md")) if os.path.isdir(folder) else [],
                           key=lambda n: os.path.getmtime(os.path.join(folder, n)), reverse=True)
            return "\n".join(n[:-3] for n in names[:200]) or "(no research notes)", False  # not a list: text for a model, not a screen
        if name == "research_read":
            note = _need(args, "name", r"[A-Za-z0-9][A-Za-z0-9._-]{0,120}")
            path = os.path.join(folder, note + ".md")
            if not os.path.isfile(path) or os.path.dirname(os.path.realpath(path)) != os.path.realpath(folder):
                return f"no research note named {note}", True
            with open(path, encoding="utf-8", errors="replace") as f:
                return f.read(200_000), False
        if name == "profile":  # T-3672
            from sampo import profile
            return profile.full() or profile.withheld() or "(no profile: sampo profile rebuild builds one)", False
        if name == "checks":  # review: the request's "check results", read from the ledger in-process
            run = next((e for e in reversed(c.ledger_tail(p, 5000, kinds=("check_run",))) if e.get("event") == "check_run"), None)
            if not run:
                return "(fm check hasn't run in this project)", False
            rows = (run.get("data") or {}).get("results") or []
            return "\n".join([f"fm check at {run.get('ts')}:"] + [
                f"{'✓' if r.get('exit') == 0 else '✗'} {r.get('cmd')} (exit {r.get('exit')}, {r.get('s')} s)"
                for r in rows if isinstance(r, dict)]), False
        if name == "goal":  # T-2141: the stored verdict as it stands; fm goal verdict is what refreshes it
            from sampo import mandate
            m = mandate.get(p)
            if m:
                by = {b.id: b for b in c.load_briefs(p, include_archive=True)}
                m["items"] = [dict(it, state=mandate.item_state(it, by)) for it in m.get("items") or []]
            return json.dumps({"goal": m, "line": mandate.goal_line(p), "verdict": mandate.fresh_verdict(p, m)},
                              ensure_ascii=False), False
        if name == "decide":  # T-2489: a sensitive project never gets here (refused above), so cloud is allowed
            from sampo import models
            kind, prompt, choices = _need(args, "kind", r"[a-z][a-z0-9-]{0,39}"), args.get("prompt"), args.get("choices")
            if not isinstance(prompt, str) or not 0 < len(prompt) <= 4000:
                return "prompt: the question, 1 to 4000 characters", True
            if (not isinstance(choices, list) or not 2 <= len(choices) <= 12
                    or not all(isinstance(x, str) and 0 < len(x) <= 80 for x in choices)):
                return "choices: 2 to 12 strings, each 1 to 80 characters", True
            got = models.decide("mcp-" + kind, prompt, choices, p=p)
            if not got:
                return "no backend answered (fm doctor's model backends line lists them)", True
            return json.dumps({k: got.get(k) for k in ("choice", "probability", "backend", "cleared", "tried")},
                              ensure_ascii=False), False
        if name == "which":  # T-2378: the shelves searched in-process, so no tool_search receipt lands on a task
            from sampo import which
            task = args.get("task")
            if not isinstance(task, str) or not which.words(task):
                return "task: the work in words, e.g. render a chart from a CSV", True
            failed = []
            got = which.search(task, p, failed)
            return json.dumps({"task": task, **{k: [{x: r.get(x, "") for x in ("name", "load", "summary", "source", "grant")}
                                                    for r in v[:5]] for k, v in got.items()}, "skipped": failed},
                              ensure_ascii=False, default=str), False
        if name == "grants":  # T-2378: the queue as fm todo shows it, without the command (the user's to run)
            from sampo import grants
            briefs = c.load_briefs(p)
            return json.dumps([{"task": b.id, "text": grants.text(d), "unblocks": grants.unblocks(p, b, briefs)}
                               for b, d in grants.ranked(p, briefs)], ensure_ascii=False), False
        if name == "calibration":  # T-2344: fm outcomes --judgment's JSON without its writes
            from sampo import outcomes
            return json.dumps(outcomes.snapshot(p), ensure_ascii=False), False
        if name == "card_find":  # T-5603: callcards.rank is a look (pick would file a request on every miss); 3 read fits
            from sampo import callcards
            text = args.get("text")
            if not isinstance(text, str) or not text.strip() or len(text) > QUERY_CAP:
                return f"text: the task in words, 1 to {QUERY_CAP} characters", True
            found = callcards.cards(p.root)[0]
            fit = [cd for s, cd in callcards.rank(text, k=1000, root=p.root)
                   if s >= callcards.LEXICAL_FLOOR and _read_card(p, cd["name"], found)[0]][:3]
            if not fit:
                return "no read card fits this: carry on with plain tools", False
            joined = "\n".join(f"{cd['name']}: {c.fit(c.plain(cd.get('purpose', '')), 80)}" for cd in fit)
            return joined.encode()[:600].decode("utf-8", "ignore"), False  # T-5603 review: 600 bytes, not characters
        if name == "card_show":  # T-5132: the definition as fm card show prints it, minus the digest; nothing runs
            from sampo import callcards
            card = _need(args, "name", callcards.NAME.pattern)
            found = callcards.cards(p.root)[0]
            cd = found.get(card)
            if cd is None:
                return _no_card(card, found), True
            return json.dumps(_clean({k: v for k, v in cd.items() if k != "digest"}), ensure_ascii=False, default=str), False
        if name == "card_call":  # T-5603: mcp is read-only, so only a read card runs here, checked again by the child (--read-only)
            from sampo import callcards
            card = _need(args, "name", callcards.NAME.pattern)
            _, why = _read_card(p, card)
            if why:
                return why, True
            inputs = args.get("inputs", {})
            payload = json.dumps(inputs, ensure_ascii=False) if isinstance(inputs, dict) else ""
            if not payload or len(payload) > 4000:
                return "inputs: an object of the card's inputs, at most 4000 characters", True
            return _fm(p, ["card", "call", card, "--inputs", payload, "--root", p.root, "--read-only"], out_first=True,
                       origin="mcp")
        if name == "batch":  # K-395506: its entries run through this same function, after every entry is checked
            return _batch(p, args)
        if name == "fail":
            text = args.get("text")
            if not isinstance(text, str) or not text.strip() or len(text) > TEXT_CAP:
                return f"text: the failure output, 1 to {TEXT_CAP} characters", True
            return _fm(p, ["fail"], text)
        if name == "exam_scorecard":  # T-2172: exit 1 means not every capability passes yet, an answer
            return _fm(p, tool[3](args, p), ok=(0, 1))
        if name == "find":  # T-2127: exit 1 means findings, an answer; the 200 worst are plenty for one turn
            argv = tool[3](args, p)
            text, err = _fm(p, argv, ok=(0, 1))
            rows = text.splitlines()
            more = f"… {len(rows) - 201} more: fm find {argv[1]} --rank --json lists all"
            return "\n".join(rows[:201] + [more] * (len(rows) > 201)), err
        return _fm(p, tool[3](args, p))
    except _Bad as e:
        return str(e), True
    except subprocess.TimeoutExpired as e:
        return f"timed out after {e.timeout:g} s", True
    except (OSError, subprocess.SubprocessError) as e:
        return f"{type(e).__name__}: {c.fit(str(e), 200)}", True


PROFILE_URI = "sampo://profile"


def _answer(p, msg):
    """The response to one message, or None for a notification."""
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return {"jsonrpc": "2.0", "id": msg.get("id") if isinstance(msg, dict) else None,
                "error": {"code": -32600, "message": "Invalid Request"}}
    method, mid, params = msg["method"], msg.get("id"), msg.get("params") or {}
    if "id" not in msg:  # notifications (initialized, cancelled): nothing to say
        return None
    meta = params.get("_meta") if isinstance(params, dict) else None
    ver = meta.get(META_VERSION) if isinstance(meta, dict) else None
    if ver is not None and ver not in SUPPORTED:  # 2026-07-28: every request names its version
        return {"jsonrpc": "2.0", "id": mid, "error": {
            "code": -32022, "message": "Unsupported protocol version",
            "data": {"supported": list(SUPPORTED), "requested": c.fit(str(ver), 40)}}}
    modern = ver == MODERN
    info = {"capabilities": {"tools": {"listChanged": False}, "resources": {}}}
    sinfo = {"name": "foreman", "version": "1"}
    if method == "initialize":
        asked = params.get("protocolVersion")
        result = {"protocolVersion": asked if asked in SUPPORTED and asked != MODERN else VERSION, **info, "serverInfo": sinfo}
    elif method == "server/discover":
        result = {"supportedVersions": list(SUPPORTED), **info}
        if modern:
            result["_meta"] = {"io.modelcontextprotocol/serverInfo": sinfo}
        else:
            result["serverInfo"] = sinfo
    elif method == "ping" and not modern:  # removed in 2026-07-28; 2025-06-18 clients may send any _meta
        result = {}
    elif method in ("resources/list", "resources/read"):  # T-3672: the profile, as a resource too
        from sampo import profile
        text = "" if c.read_meta(p).get("sensitive") else profile.full()
        if method == "resources/list":
            result = {"resources": [{"uri": PROFILE_URI, "name": "The user's profile", "mimeType": "text/markdown",
                                     "description": "The user's standing preferences (machine-local)"}] if text else []}
        elif params.get("uri") != PROFILE_URI or not text:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32002, "message": "Resource not found"}}
        else:
            result = {"contents": [{"uri": PROFILE_URI, "mimeType": "text/markdown", "text": c.redact(text)}]}
    elif method == "tools/list":
        sensitive = c.read_meta(p).get("sensitive")
        result = {"tools": [] if sensitive else [{"name": n, "description": d, "inputSchema": s,
                                                  **({"_meta": {ALWAYS_LOAD_KEY: True}} if n in ALWAYS_LOAD else {})}
                                                 for n, d, s, _ in [*TOOLS, *writes()]]}
    elif method == "tools/call":
        text, err = _call(p, params.get("name"), params.get("arguments") or {})
        result = {"content": [{"type": "text", "text": c.redact(text)}], "isError": err}
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    if modern:  # resultType is required on all 2026-07-28 results; ttlMs 0 and the default scope: never cached
        result["resultType"] = "complete"
        if method in ("tools/list", "server/discover"):
            result["ttlMs"] = 0
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def cmd_mcp(args):
    from sampo import cli
    if args.action == "new":
        return cmd_new(args)
    if args.action == "register":
        return cmd_register(args)
    if args.words:
        raise cli.UsageError("fm mcp takes no words: fm mcp (serve) · fm mcp new NAME --wrap 'CMD' · "
                               "fm mcp register claude [DIR]")
    p = cli.resolve(args)
    while True:
        line = sys.stdin.readline(MAX_LINE)
        if not line:
            break
        if len(line) >= MAX_LINE and not line.endswith("\n"):  # review: a line too long is refused, never held
            while (rest := sys.stdin.readline(MAX_LINE)) and not rest.endswith("\n"):
                pass
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {
                "code": -32600, "message": f"Invalid Request: a message over {MAX_LINE} bytes"}}) + "\n")
            sys.stdout.flush()
            continue
        if not line.strip():
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            out = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            try:
                out = _answer(p, msg)
            except Exception as e:  # one bad request never ends the server
                out = {"jsonrpc": "2.0", "id": msg.get("id") if isinstance(msg, dict) else None,
                       "error": {"code": -32603, "message": f"Internal error: {type(e).__name__}"}}
        if out is not None:
            sys.stdout.write(json.dumps(out) + "\n")
            sys.stdout.flush()


# ---------------------------------------------------------------- fm mcp new / register (T-0946)
_SHELL = re.compile(r"[|;&<>$`\\\n\x00]")
# Commands a generated server never wraps, whatever its arguments: they delete, escalate or run arbitrary code
_NEVER = {"rm", "rmdir", "unlink", "shred", "dd", "truncate", "sudo", "su", "doas", "sh", "bash", "zsh", "dash", "ksh",
          "fish", "csh", "tcsh", "eval", "exec", "xargs", "env", "nohup", "kill", "killall", "pkill", "chmod", "chown",
          "reboot", "shutdown", "halt"}
# Interpreters and runners whose first free argument is code (a program, an expression, a host to run on): wrapped
# only with that argument fixed in --wrap (python3 tools/report.py, awk -f prog.awk), never bare or ending in an option
_CODE = {"python", "python2", "python3", "node", "nodejs", "deno", "bun", "perl", "ruby", "php", "lua", "luajit", "tclsh",
         "wish", "Rscript", "julia", "osascript", "pwsh", "powershell", "awk", "gawk", "mawk", "nawk", "sed", "gsed",
         "make", "gmake", "ssh", "busybox", "toybox", "nc", "ncat", "socat", "expect", "jq", "yq", "gdb", "vim", "vi",
         "nvim", "emacs", "ed", "ex", "watch", "timeout", "nice", "ionice", "time", "strace", "ltrace", "chroot",
         "unshare", "nsenter", "flock", "setsid", "stdbuf"}
# Dispatchers whose free arguments could pick a destructive subcommand: they need --sub
_DISPATCH = {"git", "npm", "pnpm", "yarn", "pip", "pip3", "uv", "cargo", "docker", "podman", "kubectl", "gh", "brew",
             "apt", "apt-get", "dnf", "pacman", "systemctl"}
_GIT_READ = {"status", "log", "diff", "show", "blame", "grep", "ls-files", "ls-tree", "rev-parse", "shortlog",
             "describe", "cat-file"}
TEMPLATE = os.path.join(c.PLUGIN_ROOT, "templates", "mcp-server")


def _refusal(argv, ctx):
    """Why a generated server can't run argv (plus caller arguments), or None."""
    import fmguard
    exe = os.path.basename(argv[0])
    if exe in _NEVER or exe.startswith("mkfs"):
        return f"{exe} deletes, escalates or runs arbitrary code"
    if exe in _CODE and (len(argv) < 2 or argv[-1].startswith("-")):
        return (f"{exe}'s next argument is code it runs: fix the script in --wrap (e.g. --wrap '{exe} tools/x') so a "
                "caller only adds plain values")
    if exe == "git" and len(argv) > 1 and argv[1] not in _GIT_READ:
        return f"git {argv[1]} isn't one of git's read-only subcommands ({', '.join(sorted(_GIT_READ))})"
    found = fmguard.check_bash(shlex.join(argv), ctx)
    return "the guard flags it: " + "; ".join(f"{cat}: {d}" for cat, d in found) if found else None


def cmd_new(args):
    from sampo import cli
    import fmguard
    name = (args.words or [""])[0]
    if len(args.words) != 1 or not re.fullmatch(r"[a-z][a-z0-9_-]{0,39}", name):
        raise cli.UsageError("fm mcp new NAME --wrap 'CMD' [--sub a,b] [--dir DIR] [--force]: NAME is lowercase "
                               "letters, digits, - and _")
    if not args.wrap or _SHELL.search(args.wrap):
        raise cli.UsageError("--wrap 'CMD': a command as plain words; a generated server runs argv, never a shell, "
                               "so no pipes, ;, &, redirections, $ or backquotes")
    try:
        wrap = shlex.split(args.wrap)
    except ValueError as e:
        raise cli.UsageError(f"--wrap: {e}")
    if wrap and "/" in wrap[0]:  # a relative ./tool would break once a harness starts the server from elsewhere
        wrap[0] = os.path.abspath(wrap[0])
    subs = list(dict.fromkeys(s.strip() for s in (args.sub or "").split(",") if s.strip()))
    bad = [s for s in subs if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,40}", s)]
    if not wrap or bad:
        raise cli.UsageError(f"--sub: plain subcommand names, comma-separated (not {', '.join(bad)})" if bad
                               else "--wrap needs a command")
    if not subs and os.path.basename(wrap[0]) in _DISPATCH and len(wrap) == 1:
        raise cli.UsageError(f"{wrap[0]} alone would let a caller pick any subcommand: name them with --sub "
                               f"(e.g. --sub status,log)")
    home = os.path.expanduser("~")
    ctx = fmguard.Ctx(cwd=os.getcwd(), project_root=fmguard.project_root_for(os.getcwd(), home), home=home,
                      foreman_home=c.foreman_home(), state_dir=c.state_dir(), state_fallbacks=c.state_fallbacks())
    for argv in [wrap + [s] for s in subs] or [wrap]:
        why = _refusal(argv, ctx)
        if why:
            raise cli.UsageError(f"refused: {shlex.join(argv)}: {why}. A generated MCP server never wraps a "
                                   "destructive command")
    d = os.path.abspath(args.dir or name)
    files = ["server.py", "test_server.py"]
    if os.path.exists(d) and (not os.path.isdir(d) or os.listdir(d) and not args.force):
        raise cli.UsageError(f"{d} isn't an empty folder; fm mcp new writes {' and '.join(files)} there "
                               "(--force writes them anyway, replacing those two)")
    os.makedirs(d, exist_ok=True)
    desc = (f"Runs `{shlex.join(wrap)}{' SUB' if subs else ''} ARGS…` (argv only, never a shell; each argument a "
            "plain value, never an option).")
    fill = {'"__NAME__"': json.dumps(name), '["__WRAP__"]': json.dumps(wrap), '["__SUBS__"]': json.dumps(subs),
            '"__DESCRIPTION__"': json.dumps(desc)}
    for f in files:
        with open(os.path.join(TEMPLATE, f), encoding="utf-8") as src:
            text = src.read()
        for k, v in fill.items():
            text = text.replace(k, v, 1)
        c.write_atomic(os.path.join(d, f), text)
    os.chmod(os.path.join(d, "server.py"), 0o755)
    from sampo import toolproof  # T-2372: the active task must prove this server before it closes
    toolproof.built(name, os.path.join(d, "server.py"), os.path.join(d, "test_server.py"), kind="mcp")
    print(f"Wrote a stdlib MCP server for `{shlex.join(wrap)}`" + (f" (subcommands: {', '.join(subs)})" if subs else "")
          + ":\n" + "\n".join(f"  {os.path.join(d, f)}" for f in files)
          + f"\nTest it: python3 {shlex.quote(os.path.join(d, 'test_server.py'))}"
          + f"\nRegister it: fm mcp register claude {shlex.quote(d)}")


def cmd_register(args):
    from sampo import cli
    harness, rest = (args.words or [""])[0], (args.words or [])[1:]
    if harness == "desktop" and not rest:  # T-2232: Claude Desktop starts servers with no shell PATH and no project
        p = cli.resolve(args)            # folder, so the stanza names fm by path and the project with -p
        fm = shutil.which("fm") or os.path.join(c.PLUGIN_ROOT, "bin", "fm")
        stanza = {"mcpServers": {"foreman": {"command": os.path.abspath(fm), "args": ["mcp", "-p", p.slug]}}}
        return print("Add this to Claude Desktop's claude_desktop_config.json (merge into an existing mcpServers), "
                     "then restart Desktop:\n" + json.dumps(stanza, indent=2))
    if harness not in ("claude", "codex", "gemini") or len(rest) > 1:
        raise cli.UsageError("fm mcp register claude|codex|gemini|desktop [DIR]: DIR is a folder fm mcp new wrote "
                               "(default: Sampo's own server)")
    name, cmd = "foreman", ["fm", "mcp"]
    if rest:
        server = os.path.join(os.path.abspath(rest[0]), "server.py")
        if not os.path.isfile(server):
            raise cli.UsageError(f"no server.py in {rest[0]} (fm mcp new writes one)")
        with open(server, encoding="utf-8", errors="replace") as f:
            m = re.search(r'^NAME = "([a-z][a-z0-9_-]{0,39})"$', f.read(), re.M)
        name, cmd = (m.group(1) if m else os.path.basename(os.path.dirname(server))), ["python3", server]
    if harness == "claude":  # the form in Claude Code's MCP docs: claude mcp add NAME -- COMMAND [ARGS…]
        print(f"claude mcp add {shlex.quote(name)} -- {shlex.join(cmd)}")
        try:  # T-2374: adding the server is the user's grant to give: queue it on the active task, grant nothing
            from sampo import grants
            p = cli.resolve(args, create=False)
            act = c.active_brief(c.load_briefs(p), p.lane)
            if act and grants.queue(p, act.id, ["plugin"], f"register the {name} MCP server with Claude Code",
                                      what=f"mcp:{name}", session=os.environ.get("CLAUDE_SESSION_ID"))[0] == "queued":
                print(f"Plugin request for mcp:{name} queued for the user on {act.id} (fm todo).")
        except cli.UsageError:
            pass
        return
    # T-0946: only formats confirmed in the harness's current docs are printed; none is confirmed here yet
    print(f"No {harness} registration format is confirmed against {harness}'s current docs, so none is printed: check "
          f"its MCP docs and register this stdio server as {name!r}, command: {shlex.join(cmd)}"
          + ("" if rest else f"\n(fm agents install {harness} already wires Sampo's own server into its config.)"))
