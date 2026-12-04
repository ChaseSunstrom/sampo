"""T-5835 (part 1 of T-5768): the spawn table, one place for every path that starts an agent. TABLE says which model each
agent type runs on; `fill` gives a spawn that named no model its type's, and an untyped or general-purpose one haiku (opus
with a purpose: ui or design stamp, T-6308); `lookup_refusal` says no to a lookup sent to a general agent (a typed Haiku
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
SCOUT = "fm-scout"
PROMPT_MAX = 300  # chars: a longer prompt carries context, so it is a task, not a lookup
OFF = ("off", "0", "false", "no")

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
_BLANK = ("\t\n\x0b\x0c\r\x1c\x1d\x1e\x1f \x85\xa0            "
          "    　﻿")


def _strip(s):
    return s.strip(_BLANK)


def base_type(subagent_type):
    """The type without a sampo: or foreman: namespace, or None when it isn't a non-empty string. Another plugin's
    namespace stays (`some:thing`), so it matches no row."""
    if not isinstance(subagent_type, str):
        return None
    t = _strip(subagent_type)
    head, sep, rest = t.partition(":")
    return rest if sep and head in NAMESPACES else t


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


def fill(tool_input):
    """tool_input of an Agent call with its model filled from the table when it names none. Returns a new dict, or the
    very input (the same object) when nothing changes: an explicit model stands, a type the table lacks, a malformed input,
    or the table off. An untyped or general-purpose spawn gets untyped_model (T-6308). Never raises and never changes its
    input."""
    if not isinstance(tool_input, dict) or not enabled():
        return tool_input
    if names_model(tool_input.get("model")):
        return tool_input
    model = untyped_model(tool_input) or model_for(tool_input.get("subagent_type"))
    return {**tool_input, "model": model} if model else tool_input


HAIKU = "haiku"  # T-6101: the default model; a sonnet or opus launch is rewritten to it in the haiku mode
ESCALATED = re.compile(r"escalated:\s*sonnet\b", re.I)  # the stamp a brief writes for a sonnet builder after two failed rounds
PURPOSE = re.compile(r"purpose:\s*\"?(ui|design|panels)\b", re.I)  # the stamp for an opus builder on an art or UI brief
LARGE_PURPOSE = re.compile(r"purpose:\s*\"?(security|cross-cutting)\b", re.I)  # T-10304: the stamp for an opus L builder


def names_model(model):
    """T-6308: whether an Agent call's model field names one: a non-empty string. A missing, empty or non-string model names
    none (a non-string one would otherwise pass unchanged, untyped or not), so the table fills it. `inherit` and a blank-looking
    string name one, as they always did."""
    return isinstance(model, str) and model != ""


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


def untyped_model(tool_input):
    """T-6308: the model an untyped or general-purpose Agent launch that names none gets (it would otherwise inherit the
    session's Opus): opus with a purpose: ui or design stamp in its prompt, else haiku. None for any other launch: a typed
    one, one that names a model, a malformed input or the table off. Never raises."""
    if not isinstance(tool_input, dict) or not enabled() or names_model(tool_input.get("model")):
        return None
    if not untyped_type(tool_input.get("subagent_type")):
        return None
    prompt = tool_input.get("prompt") if isinstance(tool_input.get("prompt"), str) else ""
    return "opus" if PURPOSE.search(prompt) else HAIKU


def untyped_fix(model):
    """T-6308: the one-line refusal for an untyped launch outside bypassPermissions (the hook denies it, so the call does
    not run on Opus), naming the model to add to the call. The session's model is Opus in most sessions, not all."""
    why = " (its prompt has a purpose: ui or design stamp)" if model == "opus" else ""
    return (f"Sampo: this Agent launch names no type or model, so it would run on the session's model (Opus in most "
            f"sessions). Add model: \"{model}\" to the call{why}, or name a sampo:fm-* agent type.")


def family(model):
    """T-6101: "sonnet" or "opus" for a model name that says one (any case, a full ID like claude-opus-4-1 too), else ""."""
    name = model.strip().lower() if isinstance(model, str) else ""
    return "sonnet" if "sonnet" in name else "opus" if "opus" in name else ""


def haiku(tool_input, mode):
    """T-6101: tool_input with its model rewritten to haiku when it asks for sonnet or opus in the haiku mode (the project's
    `sampo models default`, haiku unless it says route). A sonnet launch whose prompt carries the escalated stamp and an
    opus launch whose prompt carries an art or UI purpose stay as asked. Any other model, the route mode, the table off or a
    malformed input returns the very input. Never raises. A model advises: a dearer one is never refused here."""
    if not isinstance(tool_input, dict) or mode != "haiku" or not enabled():
        return tool_input
    fam = family(tool_input.get("model"))
    if not fam:
        return tool_input
    prompt = tool_input.get("prompt") if isinstance(tool_input.get("prompt"), str) else ""
    opus_stamp = PURPOSE.search(prompt) or LARGE_PURPOSE.search(prompt)  # T-10304: an L's security or cross-cutting stamp too
    if (fam == "sonnet" and ESCALATED.search(prompt)) or (fam == "opus" and opus_stamp):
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
