"""T-5835 (part 1 of T-5768): the spawn table, one place for every path that starts an agent. TABLE says which model each
agent type runs on; `fill` gives a spawn that named no model its type's, and an untyped or general-purpose one haiku (opus
only when the ledger grants it, T-6308, T-6147); `lookup_refusal` says no to a lookup sent to a general agent (a typed Haiku
scout does it cheaper). Small and with no hook payload, so the Claude Code Agent hook, the headless `claude -p` builders
and the cost view import this one module, not the hook's. Its only I/O is one read of plugin/agents/*.md frontmatter per
process (the single source for Sampo's own agents); the table holds the built-ins. SAMPO_SPAWN_TABLE=off turns both rules
off. A model advises, so nothing here gates a close or a merge: the worst a wrong row does is a dearer or slower spawn."""
import os
import re

from sampo import core as c

# Built-in agent types (Claude Code's own, with no agent file) -> the model they run on. Sampo's own agent types are not
# here: their `model:` frontmatter in plugin/agents/*.md is the one source (agent_models), so a file and this module can't
# drift. Sonnet is the floor for an agent that writes or judges; Haiku is for a lookup that returns file:line hits.
TABLE = {"Explore": "haiku", "claude-code-guide": "haiku", "Plan": "haiku"}  # T-6101: haiku is the default everywhere
AGENTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(os.path.dirname(__file__)))), "agents")
_agents = None  # {agent type: model} read from AGENTS_DIR once per process (reset() drops it)
NAMESPACES = c.NAMESPACES  # the plugin's names, the current first: a reader takes every one (never spelled here)
GENERAL = "general-purpose"  # the type of a spawn that names none
SCOUT = "scout"
PROMPT_MAX = 300  # chars: a longer prompt carries context, so it is a task, not a lookup
OFF = c.OFF_WORDS

_OPENER = re.compile(r"^\s*(where|which|find|locate|search for|grep|what (file|files|function|functions|module|modules|line"
                     r"|class|classes)|who (calls|uses|defines|reads|writes))\b", re.I)
# A word anywhere that makes the ask a change or a study: a prompt that finds AND fixes, or finds out why, is no lookup.
_NOT_LOOKUP = re.compile(r"\b(implement\w*|write|fix\w*|refactor\w*|add|create|build|change|edit|rename|remove|delete|update"
                         r"|migrate|patch|design|investigate|explain|why|how|analy[sz]e\w*|review\w*|research|compare|debug"
                         r"|should|plan|summari[sz]e|audit|run|tests?|execute|verify|check|bug|cause|fix)\b", re.I)
NOT_LOOKUP_WORDS = "run, test, fix or verify"  # what the refusal tells a caller to say: the words that mark a non-lookup


def enabled():
    """False when SAMPO_SPAWN_TABLE is off (off, 0, false, no); on when unset or anything else. Importing sampo moves
    SAMPO_X to FOREMAN_X in the process's environment (core.mirror_env), so a hook process finds the switch under the
    FOREMAN_ name: both are read, the SAMPO_ one first (T-5837)."""
    v = os.environ.get("SAMPO_SPAWN_TABLE", os.environ.get("FOREMAN_SPAWN_TABLE", ""))
    return v.strip().lower() not in OFF


# str.strip()'s characters (Python's str.isspace set, spelt out as escapes so no invisible character sits in the source: no
# regex, since a backtracking pattern is quadratic on a long run of blanks) plus U+FEFF, the byte-order mark that JS's trim
# drops and Python's strip keeps. test_spawn checks this set against str.isspace.
_BLANK = ("\t\n\x0b\x0c\r\x1c\x1d\x1e\x1f \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009"
          "\u200a\u2028\u2029\u202f\u205f\u3000\ufeff")


def _strip(s):
    return s.strip(_BLANK)


def base_type(subagent_type):
    """The type without a sampo: or foreman: namespace, or None when it isn't a non-empty string. Another plugin's
    namespace stays (`some:thing`), so it matches no row."""
    if not isinstance(subagent_type, str):
        return None
    t = _strip(subagent_type)
    head, sep, rest = t.partition(":")
    return c.agent_kind(t) or (rest if sep and head in NAMESPACES else t)


def _frontmatter(text):
    """(name, model) from the frontmatter block of an agent file's text; None for each the block lacks."""
    lines = text.split("\n")
    name = model = None
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            key, _, val = line.partition(":")
            val = val.strip().strip("\"'")
            if key == "name" and val:
                name = val
            elif key == "model" and val:
                model = val
    return name, model


def _load(directory):
    """{agent type: model} for each *.md in the folder with a frontmatter `model:` line (its `name:`, else the file's
    stem, is the type); {} when the folder is missing, unreadable or None. A file that can't be read is skipped."""
    found = {}
    try:
        names = sorted(os.listdir(directory)) if directory else []
    except (OSError, TypeError, ValueError):
        return found
    for f in names:
        if not f.endswith(".md"):
            continue
        try:
            with open(os.path.join(directory, f), encoding="utf-8", errors="replace") as fh:
                name, model = _frontmatter(fh.read(4096))
        except (OSError, ValueError):
            continue
        if model:
            found[name or f[:-3]] = model
    return found


def agent_models():
    """Sampo's own agent types and their models, read from plugin/agents/*.md frontmatter on the first call and kept for the
    process: the only I/O here, so a call after the first costs a dict lookup."""
    global _agents
    if _agents is None:
        _agents = _load(AGENTS_DIR)
    return _agents


def reset():
    """Forget the agent files read, so the next call reads them again (a test, or a long process after an update)."""
    global _agents
    _agents = None


def model_for(subagent_type):
    """The model for an agent type (a namespaced name reads as its base): the agent file's `model:` for a Sampo agent, the
    table's for a built-in type; None for a type neither has."""
    t = base_type(subagent_type)
    if not t:
        return None
    return agent_models().get(t) or TABLE.get(t)


def brief_task(prompt):
    """T-6147: the task id a launch prompt names as its brief's, or None. Never raises."""
    m = BRIEF_TASK.search(prompt) if isinstance(prompt, str) else None
    return m.group(1) if m else None


def fill(tool_input, grants=()):
    """tool_input of an Agent call with its model filled from the table when it names none. Returns a new dict, or the
    very input (the same object) when nothing changes: an explicit model stands, a type the table lacks, a malformed input,
    or the table off. An untyped or general-purpose spawn gets untyped_model (T-6308, T-6147: grants). Never raises and
    never changes its input."""
    if not isinstance(tool_input, dict) or not enabled():
        return tool_input
    model = untyped_model(tool_input, grants)
    if not model and not names_model(tool_input.get("model")):
        model = model_for(tool_input.get("subagent_type"))
    return {**tool_input, "model": model} if model else tool_input


HAIKU = "haiku"  # T-6101: the default model; a sonnet or opus launch is rewritten to it in the haiku mode
# T-6147: the task whose brief a builder's launch prompt names ("the brief of task T-N", lanes.agent_prompt). The model a
# lane's launch may keep is the ledger's model_grant rows for that task, never a word in the prompt or in the task's text.
BRIEF_TASK = re.compile(r"the brief of task (T-\d+)\b")


def names_model(model):
    """T-6308: whether an Agent call's model field names one: a non-empty string. A missing, empty or non-string model names
    none (a non-string one would otherwise pass unchanged, untyped or not), so the table fills it. `inherit` and a blank-looking
    string name one for a typed launch; an untyped one that says so names none (session_model)."""
    return isinstance(model, str) and model != ""


def session_model(model):
    """T-7129: whether a model field says no more than "the session's own": `inherit` or a blank-looking string. An untyped
    launch that carries one runs on the session's Opus like one that names none, so untyped_model fills or denies both; a
    launch that means Opus says opus."""
    return isinstance(model, str) and _strip(model).lower() in ("", "inherit")


def untyped_type(subagent_type):
    """T-6308: whether an Agent call's type names no Sampo or built-in type, so it would run on the session's model: none,
    blank or general-purpose in any case, or the same under a sampo: or foreman: namespace in any case. A non-string type
    is malformed, not untyped: it stays as it came (the contract of fill and lookup_refusal), like any malformed input."""
    if subagent_type is None:
        return True
    if not isinstance(subagent_type, str):
        return False
    # base_type's own namespace split, on the lowered type; the name after the colon is stripped too (a space there is blank)
    return _strip(base_type(subagent_type.lower()) or "") in ("", GENERAL)


def untyped_model(tool_input, grants=()):
    """T-6308: the model an untyped or general-purpose Agent launch that names none gets (it would otherwise inherit the
    session's Opus): opus when the ledger grants opus for the task its brief names (T-6147: grants, the model families of
    its model_grant rows), else haiku. None for any other launch: a typed one, one that names a model, a malformed input or
    the table off. Never raises."""
    if not isinstance(tool_input, dict) or not enabled() or not untyped_type(tool_input.get("subagent_type")):
        return None
    if names_model(tool_input.get("model")) and not session_model(tool_input.get("model")):
        return None
    return "opus" if "opus" in grants else HAIKU


def untyped_fix(model):
    """T-6308: the one-line refusal for an untyped launch outside bypassPermissions (the hook denies it, so the call does
    not run on Opus), naming the model to add to the call. The session's model is Opus in most sessions, not all."""
    why = " (opus needs a ledger grant for the task its brief names, T-6147)" if model == "opus" else ""
    return (f"Sampo: this Agent launch names no type or model, so it would run on the session's model (Opus in most "
            f"sessions). Add model: \"{model}\" to the call{why}, or name a sampo:* agent type.")


def family(model):
    """T-6101: "sonnet" or "opus" for a model name that says one (any case, a full ID like claude-opus-4-1 too), else ""."""
    name = model.strip().lower() if isinstance(model, str) else ""
    return "sonnet" if "sonnet" in name else "opus" if "opus" in name else ""


def haiku(tool_input, mode, grants=()):
    """T-6101: tool_input with its model rewritten to haiku when it asks for sonnet or opus in the haiku mode (the project's
    `sampo models default`, haiku unless it says route). T-6147: a sonnet or opus launch stays as asked only when grants
    (the model families the ledger's model_grant rows give its task) names its family; the prompt's stamps grant nothing.
    Any other model, the route mode, the table off or a malformed input returns the very input. Never raises. A model
    advises: a dearer one is never refused here."""
    if not isinstance(tool_input, dict) or mode != "haiku" or not enabled():
        return tool_input
    fam = family(tool_input.get("model"))
    if not fam or fam in grants:
        return tool_input
    return {**tool_input, "model": HAIKU}


def lookup_refusal(tool_input):
    """The refusal text for an Agent call that is an untyped or general-purpose spawn whose prompt is a lookup (where is,
    which files, find), naming the typed scout to call instead; None for a typed agent, a build or research prompt, a
    long prompt, a malformed input or the table off. Never raises."""
    if not isinstance(tool_input, dict) or not enabled():
        return None
    t = tool_input.get("subagent_type")
    if not untyped_type(t):
        return None
    prompt = tool_input.get("prompt")
    if not isinstance(prompt, str) or len(prompt) > PROMPT_MAX or not _OPENER.search(prompt) or _NOT_LOOKUP.search(prompt):
        return None
    return (f"That is a lookup, and a general agent runs it on the session's model. Call the scout instead: "
            f"Agent(subagent_type=\"sampo:{SCOUT}\"), or search directly with Grep and Glob. "
            f"If it is more than a lookup, say {NOT_LOOKUP_WORDS} in the prompt.")


def stale_note(name, pid=None):
    """T-6016: what to do when role NAME's file changed after the Claude Code process `pid` (default: the one this runs
    under) began, else None. That process gives an agent the text, the tools and the model it read when it began. Said
    once per change to a process, since nothing tells Sampo of a reload. A hint: it never raises."""
    import json
    try:
        from sampo import bus, live
        changed = int(os.path.getmtime(os.path.join(AGENTS_DIR, f"{name}.md")))
        pid = pid or bus.claude_pid()
        began = live._started(pid) if pid else None
        if not began or changed <= began:
            return None
        path = os.path.join(c.state_dir(), "agents-told.json")
        try:
            with open(path, encoding="utf-8") as f:
                told = json.load(f)
        except (OSError, ValueError):
            told = {}
        # one row per process that still runs; two writers at once can only say it twice
        told = {k: v for k, v in (told if isinstance(told, dict) else {}).items() if isinstance(v, dict) and k.isdigit() and live._started(int(k))}
        mine = told.setdefault(str(pid), {})
        if mine.get(name) == [int(began), changed]:
            return None
        mine[name] = [int(began), changed]
        c.write_atomic(path, json.dumps(told))
        return (f"{name}'s role file changed after this Claude Code session began, so an agent launched here gets the old "
                "text, tools and model until /reload-plugins runs")
    except Exception:
        return None


def stale_line(name):
    """stale_note as a line of its own under a printed launch, else ""."""
    note = stale_note(name)
    return f"\nnote: {note}" if note else ""
