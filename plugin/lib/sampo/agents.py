"""Sampo on other coding agents (T-0324). Codex, Gemini CLI and opencode run the hook Claude Code runs, as
`hook --agent X EVENT`: their payload is read into Claude Code's shape, fmhooks decides exactly as it does for Claude,
and the answer goes back in the agent's own format. `fm agents install X` wires those hooks, the `fm mcp` server and an
instructions block into the agent's user config; `uninstall` takes out exactly what install put in."""
import io
import glob
import json
import os
import re
import shlex
import sys
from contextlib import redirect_stderr, redirect_stdout, suppress

from sampo import core as c

PLUGIN = os.path.dirname(os.path.dirname(os.path.realpath(os.path.dirname(__file__))))
HOOK = os.path.join(PLUGIN, "hooks", "hook")
FM = os.path.join(PLUGIN, "bin", "fm")
NAMES = ("codex", "gemini", "opencode", "aider")
TOOL_EVENTS = {"PreToolUse", "BeforeTool"}

# The events each agent's config wires in, by its own name → Claude Code's. Gemini's AfterAgent is its Stop (T-10610): the
# answer stays in the history and the deny's reason goes to the model as the next prompt (see KEEP_GOING). Each host's own
# event list, its source and why an event is left out are in data/harness_parity.json under hook_hosts.
EVENTS = {
    # T-14071: a Codex permission request is recorded as an ask, and its subagent's start gets the profile digest
    "codex": {**{e: e for e in ("SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "Stop", "PermissionRequest",
                                "SubagentStop", "PreCompact", "SessionEnd", "Interrupt")},
              "SubagentStart": "SubagentStartContext"},
    "gemini": {"SessionStart": "SessionStart", "BeforeAgent": "UserPromptSubmit", "BeforeTool": "PreToolUse",
               "AfterTool": "PostToolUse", "AfterAgent": "Stop", "PreCompress": "PreCompact", "SessionEnd": "SessionEnd"},
    "opencode": {e: e for e in ("SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "PreCompact", "SessionEnd")},
    "aider": {},  # T-10612: no hook at all; its install is a conventions file and aider's config (see _apply_aider)
}
# T-10610: the fields of these events, in Claude Code's names already (Codex) or by Gemini's own (prompt_response, below).
# Without stop_hook_active and the last message a Stop could neither see that it had held the turn once nor read a claim.
TURN_FIELDS = ("stop_hook_active", "last_assistant_message", "agent_id", "agent_type", "trigger", "reason")
TURN_EVENTS = {"Stop", "SubagentStop", "SubagentStartContext", "PreCompact", "SessionEnd"}  # never a tool call: the guard reads what it read
NO_CONTEXT = {"Stop", "SubagentStop", "PreCompact", "SessionEnd", "Interrupt"}  # no host reads added context from these
KEEP_GOING = "Sampo keeps this turn going: "  # T-10610: Gemini hands a held turn's reason to BeforeAgent as a prompt; it is not the user's
SHELL = {"bash", "shell", "shell_command", "local_shell", "exec_command", "run_shell_command"}
WRITE = {"write", "write_file"}
EDIT = {"edit", "replace", "str_replace"}
PATCH = {"apply_patch", "patch"}
# A header as the loosest of the hosts' parsers takes it: Codex and opencode 2 trim the line first, opencode 1 needs no space
# after the colon. Any other line of *** might be a header to a parser that is looser still
_PATCH_FILE = re.compile(r"\*\*\*\s*(?:(?:(Add)|Update|Delete) File|Move to):(.*)", re.S)
_PATCH_OTHER = re.compile(r"\*\*\* (?:(?:Begin|End) Patch$|End of File$)")
_BLANK = "".join(x for x in map(chr, range(0x3001)) if x.isspace()) + "\ufeff"  # what Rust's trim or JavaScript's takes
_MACHINE = re.compile(r"[^/]+:[/~]")  # opencode: gpu:/x and gpu:~/x are files of the machine called gpu


# ---- the hook adapter ----

def _unread(agent, pl):
    """GR-1: why a call names no one command or file that the guard can judge, or "": judged as empty, it passed."""
    name, ti = (pl.get("tool"), pl.get("args")) if agent == "opencode" else (pl.get("tool_name"), pl.get("tool_input"))
    name, ti = str(name or "").lower(), ti if isinstance(ti, dict) else {}
    if agent == "opencode" and re.match(r"cd$|machine(?![a-z0-9])", name):
        # its machines flag: the session's folder moves, or is on another machine, and the plugin is still told the first one
        return f"Sampo's guard can't follow opencode's {name} tool: later paths would be judged in the wrong folder, so it was refused"
    if name in WRITE or name in EDIT or name == "multiedit":
        files = [ti[k] for k in ("file_path", "filePath", "path") if ti.get(k) is not None]
        if not files or not all(isinstance(x, str) and x.strip() for x in files):
            return f"Sampo's guard can't find which file this {name} call writes, so it was refused"
        if len(set(files)) > 1:
            return f"This {name} call names two files, so Sampo's guard refused it"
    names = [ti.get(k) for k in ("file_path", "filePath", "path", "workdir", "dir_path", "cwd")]
    if name in PATCH:
        _, files, odd = _patched(ti)
        names += [f for _, f in files]
        if not files or not all(f for _, f in files):
            return "Sampo's guard can't find which files this patch writes, so it was refused"
        if len(_patch_texts(ti)) > 1:
            return "This call holds two different patches, so Sampo's guard refused it"
        if re.match(r"\*\*\*\s*Environment ID", odd):  # Codex: where the patch is written, which may be another machine
            return "This patch names an environment (Environment ID), and Sampo's guard can judge files of this one only, so it was refused"
        if odd:
            return (f"Sampo's guard doesn't know this patch header, so it can't tell which files the patch writes, and refused it: {odd[:80]}"
                    " (a line of the file's own text? then choose a hunk without it)")
    if agent == "opencode" and any(isinstance(x, str) and _MACHINE.match(x.strip()) for x in names):
        return "This call names a file or folder on another machine (NAME:/path), which Sampo's guard can't judge, so it was refused"
    said = [ti[k] for k in ("command", "cmd") if ti.get(k) is not None]
    if name not in SHELL and len(said) < 2:  # two are two under any name: _calls takes such a tool for a shell
        return ""
    if not said or not all(isinstance(x, (str, list)) for x in said):
        return "Sampo's guard can't find the command in this shell call, so it was refused"
    return "This shell call names two commands (command and cmd), so Sampo's guard refused it" if said[1:] and said[0] != said[1] else ""


def _patch_texts(ti):
    """The different texts under the names a host gives a patch: more than one, and which it applies is not known."""
    raw = [ti[k] for k in ("command", "patchText", "patch", "input") if ti.get(k)]
    return list(dict.fromkeys("\n".join(map(str, x)) if isinstance(x, list) else str(x) for x in raw))


def _patched(ti):
    """(the patch's text, [(Write or Edit, file)] for each file its headers name, the first line of *** that is no header)."""
    text, files, odd = next(iter(_patch_texts(ti)), ""), [], ""
    for line in text.split("\n"):
        line = line.strip(_BLANK)
        if m := _PATCH_FILE.match(line):
            files.append(("Write" if m.group(1) else "Edit", m.group(2).strip(_BLANK)))
        elif line.startswith("***") and line[3:4].isspace() and not _PATCH_OTHER.match(line):
            odd = odd or line
    return text, files, odd


def _path(ti, cwd):
    p = str(ti.get("file_path") or ti.get("filePath") or ti.get("path") or "")
    return os.path.join(cwd, p) if p and not os.path.isabs(p) else p


def _calls(agent, pl, cwd):
    """The agent's tool call as Claude Code tool calls [(tool_name, tool_input, cwd)]: a shell command is Bash, a
    write or edit is Write/Edit with file_path, a patch is one Write or Edit per file it touches."""
    name, ti = (pl.get("tool"), pl.get("args")) if agent == "opencode" else (pl.get("tool_name"), pl.get("tool_input"))
    name, ti = str(name or ""), ti if isinstance(ti, dict) else {}
    n = name.lower()
    if n in SHELL:
        cmd = next((ti[k] for k in ("command", "cmd") if ti.get(k) is not None), "")  # as _unread counts them: a null is none
        cmd = shlex.join(map(str, cmd)) if isinstance(cmd, list) else str(cmd)
        wd = ti.get("workdir") or ti.get("dir_path") or ti.get("cwd")
        return [("Bash", {"command": cmd}, os.path.join(cwd, str(wd)) if wd else cwd)]
    if n in WRITE:
        return [("Write", {"file_path": _path(ti, cwd), "content": str(ti.get("content", ""))}, cwd)]
    if n in EDIT:
        return [("Edit", {"file_path": _path(ti, cwd), "old_string": str(ti.get("old_string", ti.get("oldString", ""))),
                          "new_string": str(ti.get("new_string", ti.get("newString", "")))}, cwd)]
    if n == "multiedit":
        return [("MultiEdit", {"file_path": _path(ti, cwd), "edits": ti.get("edits") or []}, cwd)]
    if n in PATCH:
        text, files, _ = _patched(ti)  # one that names no file was refused before it ran (_unread); after it, a write into its folder
        return [(t, {"file_path": _path({"path": f}, cwd), "content": text, "old_string": "", "new_string": text}, cwd)
                for t, f in files or [("Write", ".")]]
    if any(isinstance(ti.get(k), (str, list)) for k in ("command", "cmd")):  # a shell tool by a name not seen yet
        return _calls(agent, {"tool": "bash", "args": ti, "tool_name": "bash", "tool_input": ti}, cwd)
    return [(name, ti, cwd)]  # not a tool the guard looks at: fmhooks lets it through


def _run(event, payload):
    from sampo import hooks as shooks
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = shooks.run(event, json.dumps(payload))
    return code, out.getvalue(), err.getvalue()


def _parse(out):
    text = out.strip()
    for cand in (text, text.splitlines()[-1] if text else ""):
        try:
            o = json.loads(cand)
            if isinstance(o, dict):
                return o, None
        except ValueError:
            pass
    return {}, text or None  # plain text is context


def hook(agent, event, raw):
    try:
        return _hook(agent, event, raw)
    except Exception as e:  # an adapter crash is Python's exit 1, which Codex and Gemini let through: refuse instead
        if event not in TOOL_EVENTS:
            return 0
        try:
            from sampo import hooks as shooks
            shooks.log_error(event, f"fm agents ({agent}): {e!r}")
        except Exception:
            pass
        return _deny(agent, f"Ward internal error ({type(e).__name__}); the tool call was blocked "
                            f"(fail-closed)")


def _hook(agent, event, raw):
    tool = event in TOOL_EVENTS
    if not EVENTS.get(agent):
        print(f"Sampo: no hook adapter for agent {agent!r} (known: {', '.join(NAMES)}); "
              f"{'the tool call was refused' if tool else 'nothing ran'}", file=sys.stderr)
        return 2 if tool else 0
    ev = EVENTS[agent].get(event)
    try:
        pl = json.loads(raw) if raw.strip() else {}
    except ValueError:
        pl = None
    if ev is None or not isinstance(pl, dict):
        if tool:
            print("Sampo: unreadable tool event; the tool call was refused (fail-closed)", file=sys.stderr)
        return 2 if tool else 0
    cwd = str(pl.get("cwd") or os.getcwd())
    # Claude Code's transcript fields are left out: another agent's transcript isn't in Claude Code's format
    base = {k: pl[k] for k in ("session_id", "prompt", "source", "tool_response", "tool_name", "tool_input",
                               *(TURN_FIELDS if ev in TURN_EVENTS else ())) if k in pl}
    if agent == "gemini":
        if ev == "UserPromptSubmit" and str(pl.get("prompt") or "").startswith(KEEP_GOING):
            return 0
        if ev == "Stop":
            base["last_assistant_message"] = str(pl.get("prompt_response") or "")
    if ev == "Interrupt":  # Codex runs it only when the user interrupts a turn, and names no source
        base["source"] = "user"
    if agent == "opencode" and "output" in pl:
        base["tool_response"] = {"stdout": str(pl["output"] or "")}
    if ev == "PostToolUse":  # T-2378: no host has a failure event, so an after-tool event whose output shows a missing
        said = _said(base.get("tool_response"))  # tool is Claude Code's PostToolUseFailure: the same miss and note
        failed = _failed(agent, pl)  # T-10610: and so is one whose host says that the tool failed
        if failed:
            ev, base["error"] = "PostToolUseFailure", failed[-4000:]
        elif _MISS_HINT.search(said):
            from sampo import hooks as shooks  # only past the cheap check: most after-tool events never load it
            if shooks._MISSING.search(said[-4000:]):
                ev, base["error"] = "PostToolUseFailure", said[-4000:]
    base.update(hook_event_name=ev, cwd=cwd)
    if ev == "PreToolUse":
        _mark_ran(agent)
        if why := _unread(agent, pl):
            return _deny(agent, why)
    elif ev == "SessionStart":
        renew(agent)
    calls = _calls(agent, pl, cwd) if ev in ("PreToolUse", "PostToolUse", "PostToolUseFailure") else [None]
    for call in calls:
        payload = dict(base)
        if call:
            payload.update(tool_name=call[0], tool_input=call[1], cwd=call[2])
        code, out, err = _run(ev, payload)
        o, text = _parse(out)
        hs = o.get("hookSpecificOutput") or {}
        if ev == "PreToolUse" and (code == 2 or hs.get("permissionDecision") in ("deny", "ask")):
            reason = hs.get("permissionDecisionReason") or err.strip() or "Sampo's guard refused this tool call"
            if hs.get("permissionDecision") == "ask":
                reason += (f" ({agent} can't show Sampo's permission prompt: grant this from a Claude Code session "
                           f"in this project)")
            return _deny(agent, reason)
    ctx = hs.get("additionalContext") or text
    if ev == "PreToolUse" and len(calls) == 1 and (cmd := _rewritten(calls[0][1], hs)):
        ti = pl.get("args") if agent == "opencode" else pl.get("tool_input")
        old = agent == "opencode" and pl.get("applies_args") is not True  # an installed copy from before the plugin put args in
        if old or not isinstance(ti, dict) or not isinstance(ti.get("command"), str):
            # GR-1: the repair allows only the repaired command, and this call's shape (a list, `cmd`) has no place to put it
            return _deny(agent, f"Sampo's guard refused this command as it stands and lets this one run: {cmd}"
                         + ("\n(Sampo's opencode plugin here is an old copy: fm agents install opencode renews it)" if old else ""))
        return _rewrite(agent, event, cmd, ctx, o.get("systemMessage"))
    stop = o.get("reason") if o.get("decision") == "block" else (err.strip() if code == 2 and ev == "Stop" else None)
    return _answer(agent, event, ev, ctx, stop, code, err, msg=o.get("systemMessage"))


def _rewritten(judged, hs):
    """T-11468: the command Sampo wants run in place of the one asked for (the guard's own repair of a refused command), None
    when there is none. judged: the call's input as the guard read it."""
    new = hs.get("updatedInput")
    new = new.get("command") if isinstance(new, dict) and hs.get("permissionDecision") == "allow" else None
    return new if isinstance(new, str) and new != judged.get("command") else None


def _rewrite(agent, event, cmd, ctx, msg):
    """T-11468: each host's own way to change a tool call before it runs. Without it the host ran the command the guard had
    refused while the note said another had run. Codex: hookSpecificOutput.updatedInput with an allow; Gemini:
    hookSpecificOutput.tool_input, merged over the model's arguments (both hosts' hook references, read 2026-12-22);
    opencode: Sampo's plugin puts it into the call's args. The rest of a rewrite (a timeout) is Claude Code's own argument."""
    if agent == "opencode":
        print(json.dumps({"args": {"command": cmd}, **({"context": ctx} if ctx else {})}))
        return 0
    if agent == "codex":
        hso = {"hookEventName": event, "permissionDecision": "allow", "updatedInput": {"command": cmd}}
        out = {"hookSpecificOutput": {**hso, "additionalContext": ctx} if ctx else hso}
    else:  # Gemini reads no context before a tool runs, so its user is told
        out, msg = {"hookSpecificOutput": {"hookEventName": event, "tool_input": {"command": cmd}}}, msg or ctx
    if msg:
        out["systemMessage"] = msg
    print(json.dumps(out))
    return 0


_MISS_HINT = re.compile(r"not found|No module named|Cannot find module")


def _said(r):
    """A host's tool response as text: a string, or a dict's stdout, stderr, output and error."""
    if isinstance(r, str):
        return r
    return "\n".join(str(r[k]) for k in ("stdout", "stderr", "output", "error") if isinstance(r.get(k), str)) \
        if isinstance(r, dict) else ""


def _deny(agent, reason):
    if agent == "codex":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": reason}}))
    else:
        print(json.dumps({"decision": "deny", "reason": reason} if agent == "gemini" else {"deny": reason}))
    print(reason, file=sys.stderr)
    return 2


SYSTEM_MESSAGE_HOSTS = ("codex", "gemini")  # T-11468: both docs list a top-level systemMessage shown to the user


def _failed(agent, pl):
    """T-10610: a failed tool's error by the host's own field, or "": Gemini's tool_response.error, and the error Sampo's
    opencode plugin sends. Codex documents none: its hook reads only the output."""
    r = pl.get("tool_response")
    e = pl.get("error") if agent == "opencode" else r.get("error") if agent == "gemini" and isinstance(r, dict) else None
    if isinstance(e, dict):
        e = e.get("message") or json.dumps(e)
    return str(e) if e else ""


def _answer(agent, event, ev, ctx, stop, code, err, msg=None):
    if agent == "opencode":
        if ctx:
            print(json.dumps({"context": ctx}))
        return 0
    # One JSON object carries everything the host gets: the block or the context, and the message shown to the user
    out = {}
    if stop and agent == "gemini":  # AfterAgent's word for it; the reason is the model's next prompt
        out.update(decision="deny", reason=KEEP_GOING + stop)
    elif stop:  # a block is "keep going, here's why"
        out.update(decision="block", reason=stop)
    elif ctx and ev not in NO_CONTEXT and not (agent == "gemini" and ev == "PreToolUse"):  # Gemini reads no context before a tool runs
        out["hookSpecificOutput"] = {"hookEventName": event, "additionalContext": ctx}
    if msg and agent in SYSTEM_MESSAGE_HOSTS:
        out["systemMessage"] = msg
    if out:  # sessionTitle and terminalSequence have no field on either host (T-11468); a rewritten command: _rewrite
        print(json.dumps(out))
    if stop:
        return 0
    if code == 2:
        print(err.strip(), file=sys.stderr)
        return 2
    return 0


# ---- fm agents install / uninstall / list ----

PLUGIN_MARK = "written by `fm agents install opencode`"
MD_START, MD_END = "<!-- >>> sampo (fm agents install; fm agents uninstall removes it) -->", "<!-- <<< sampo -->"
TOML_START, TOML_END = "# >>> sampo (fm agents install codex; fm agents uninstall codex removes it)", "# <<< sampo"


def _older(s):
    """T-2946: the marker an install wrote before the rename (it said foreman); read and removed, never written."""
    return s.replace(">>> sampo", ">>> foreman").replace("<<< sampo", "<<< foreman")


def _config_dirs():
    home = os.path.expanduser("~")
    return {"codex": os.environ.get("CODEX_HOME") or os.path.join(home, ".codex"),
            "gemini": os.path.join(home, ".gemini"),
            "opencode": os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config"), "opencode"),
            "aider": home}  # aider's config is ~/.aider.conf.yml, read from the home folder


def _files(agent):
    d = _config_dirs()[agent]
    if agent == "aider":
        return {"conf": os.path.join(d, ".aider.conf.yml"), "rules": os.path.join(d, ".aider", "CONVENTIONS.md")}
    if agent == "codex":
        return {"hooks": os.path.join(d, "hooks.json"), "mcp": os.path.join(d, "config.toml"),
                "rules": os.path.join(d, "AGENTS.md")}
    if agent == "gemini":
        s = os.path.join(d, "settings.json")
        return {"hooks": s, "mcp": s, "rules": os.path.join(d, "GEMINI.md")}
    return {"plugin": os.path.join(d, "plugins", "sampo.ts"), "mcp": os.path.join(d, "opencode.json"),
            "rules": os.path.join(d, "AGENTS.md"),
            "before": os.path.join(d, "plugins", "foreman.ts")}  # T-5295: the name an install before the rename wrote


def _read(path, newline=None):
    if os.path.lexists(path) and not os.path.isfile(path):  # T-11155: open() on a FIFO waits for a writer for ever
        raise ValueError(f"{path} is not a regular file; left it alone")
    try:
        with open(path, encoding="utf-8", newline=newline) as f:
            return f.read()
    except FileNotFoundError:
        return None


def _on_disk(path):
    """A file's bytes, or None when there is no plain file there (_read then says what is)."""
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        return None


def _config_text(path, strict=True):
    """T-14071: a host's config file (Codex's config.toml or AGENTS.md) read as UTF-8. A file that is not is a refusal
    that names it, raised before anything is written (strict); a status read takes it as empty (not strict)."""
    try:
        return _read(path)
    except UnicodeDecodeError:
        if not strict:
            return ""
        raise ValueError(f"{path} is not UTF-8 text; left it alone") from None


def _form_text(path):
    """A file in a host's form folder: None when absent, "" when it is a folder or not UTF-8 text, so Sampo never takes
    over or removes what the user keeps there (T-10611)."""
    if os.path.lexists(path) and not os.path.isfile(path):
        return ""
    try:
        return _read(path, newline="")  # as it is on disk: a form is compared byte for byte
    except UnicodeDecodeError:
        return ""


def _load_json(path):
    text = _read(path)
    if text is None or not text.strip():
        return {}
    try:
        o = json.loads(text)
    except ValueError as e:
        raise ValueError(f"{path} isn't plain JSON ({e.msg}, line {e.lineno}); left it alone — add Sampo to it by "
                         f"hand or remove the comments first")
    if not isinstance(o, dict):
        raise ValueError(f"{path} isn't a JSON object; left it alone")
    return o


def _save(path, text):
    """Write, or remove a file that's now empty (one install created holds nothing of the user's)."""
    if not text.strip() or text.strip() == "{}":
        if os.path.exists(path):
            os.remove(path)
        return
    path = os.path.realpath(path)  # a dotfile symlinked from a dotfiles repo stays a symlink
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.write_atomic(path, text)


def _hook_cmd(agent, event):
    return f"{shlex.quote(HOOK)} --agent {agent} {event}"


def _ours(agent, h):
    cmd = h.get("command") if isinstance(h, dict) else None
    return isinstance(cmd, str) and "hooks/hook" in cmd and f"--agent {agent} " in cmd


def _strip_hooks(cfg, agent):
    hooks = cfg.get("hooks")
    if not isinstance(hooks, dict):
        return
    for ev in list(hooks):
        groups = []
        for g in hooks[ev] if isinstance(hooks[ev], list) else []:
            if isinstance(g, dict) and isinstance(g.get("hooks"), list):
                keep = [h for h in g["hooks"] if not _ours(agent, h)]
                if not keep:
                    continue
                g = dict(g, hooks=keep)
            groups.append(g)
        if groups or not isinstance(hooks[ev], list):
            hooks[ev] = groups if isinstance(hooks[ev], list) else hooks[ev]
        else:
            del hooks[ev]
    if not hooks:
        del cfg["hooks"]


def _add_hooks(cfg, agent):
    hooks = cfg.setdefault("hooks", {})
    for ev in EVENTS[agent]:
        h = {"type": "command", "command": _hook_cmd(agent, ev)}
        if agent == "gemini":
            h.update(name="foreman", timeout=30000)
        elif ev == "Interrupt":
            h["timeout"] = 3  # Codex's own limit for this event; its default is one second
        else:
            h["timeout"] = 30
        hooks.setdefault(ev, []).append({"hooks": [h]})  # no matcher: every tool goes past the guard


def _block(text, start, end, body):
    """text with Sampo's marked block removed (body None) or replaced/appended (body str)."""
    # the separator install added goes with the block; text the user put after it keeps a line break before it
    for s, e in ((start, end), (_older(start), _older(end))):
        text = re.sub(r"(\n?)" + re.escape(s) + r".*?" + re.escape(e) + r"\n?",
                      lambda m: "\n" if m.group(1) and m.end() < len(m.string) else "", text or "", flags=re.S)
    if body is None:
        return text
    sep = "" if not text else "\n" if text.endswith("\n") else "\n\n"
    return f"{text}{sep}{start}\n{body}\n{end}\n"


def rules_text(aider=False):
    # T-10612: aider has no MCP server and nothing refuses a command, so its copy drops both claims (AIDER_CANNOT says why)
    server = "" if aider else "; the `fm` MCP server has the same state"
    refused = "- " if aider else "- A refused command says why and how it is granted; never work around the guard. "
    nobrief = "- Every edit needs a brief: " if aider else "- No brief, edits refused: "  # aider refuses nothing (AIDER_CANNOT)
    return (f"## Sampo\n"
            f"Sampo keeps the work here disciplined. Its CLI is `fm` ({FM}){server}.\n"
            f"{nobrief}`fm task new \"<t>\" --type T --tier S|M --ac \"<done> :: <cmd>\" "
            f"--step \"<s>\" --focus`; M: 2 readings, 3+ fails-if options, Choice N (NN%) (`fm outcomes --judgment`).\n"  # T-2344
            f"- Follow `fm next`: the one next required action and how to do it; what starts by itself: "
            f"`fm triggers`, `fm night --tick`.\n"  # T-2364
            f"- Nothing is done without fresh evidence (a model's answer advises, a run decides): run each verify, then "
            f"`fm task finish ID --audit \"<how>\"`; `fm prove --rollup` lists what no run proved.\n"  # T-2395
            f"{refused}A missing tool: "
            f"`fm which X`; an install waits for the user: `fm ask ID plugin --later`.\n"  # T-2378: #5 on every host
            f"- The full rules: {c.rules_path(PLUGIN)}")  # T-5048


STANDING = ("Focus lock", "Evidence and state", "Precedence")  # T-10767: the sections every host's session works by


def standing_rules():
    """T-10767: the STANDING sections as rules/sampo.md has them, for AGENTS.md and GEMINI.md: Claude Code loads that file
    itself, another host reads only its own. Not the whole file (6 KB in every session); the rest is a path away."""
    try:
        with open(c.rules_path(PLUGIN), encoding="utf-8") as f:
            parts = re.split(r"(?m)^(?=## )", f.read())
    except (OSError, UnicodeDecodeError):
        return ""
    return "\n\n".join(x.strip() for x in parts if x[3:].startswith(STANDING))


def host_rules():
    """The block `sampo agents install` writes in a host's rules file: the short rules, then the standing sections."""
    return "\n\n".join(x for x in (rules_text(), standing_rules()) if x)


def _opencode_plugin():
    with open(os.path.join(PLUGIN, "integrations", "opencode", "sampo.ts"), encoding="utf-8") as f:
        return f.read().replace("__HOOK__", json.dumps(HOOK))


def _given(kind, src):
    """The names install has given the form of a source, today's first. By any other name it is a copy the user made."""
    stem = os.path.basename(os.path.dirname(src)) if kind == "skill" else os.path.splitext(os.path.basename(src))[0]
    return (c.HOST_ROLE + stem, stem) if kind == "agent" else (stem,)  # T-5501: no namespace there, so the name says whose it is


def _old_name(folder, f):
    """T-5501: fm-X.md beside X.md is the role's old name: a link to it, or its copy where links can't be made."""
    return os.path.islink(os.path.join(folder, f)) or f.startswith("fm-") and os.path.isfile(os.path.join(folder, f[3:]))


def _sources():
    """[(kind, name, path)] for each skill (plugin/skills/NAME/SKILL.md), command (plugin/commands/NAME.md) and subagent
    role (plugin/agents/NAME.md)."""
    out, skills, cmds = [], os.path.join(PLUGIN, "skills"), os.path.join(PLUGIN, "commands")
    for d in sorted(os.listdir(skills)) if os.path.isdir(skills) else []:
        if os.path.isfile(os.path.join(skills, d, "SKILL.md")):
            out.append(("skill", d, os.path.join(skills, d, "SKILL.md")))
    for f in sorted(os.listdir(cmds)) if os.path.isdir(cmds) else []:
        if f.endswith(".md"):
            out.append(("command", f[:-3], os.path.join(cmds, f)))
    clash = sorted({n for k, n, _ in out if k == "skill"} & {n for k, n, _ in out if k == "command"})
    if clash:  # T-11153: Gemini and opencode keep both in one folder keyed by name; one would overwrite the other
        raise ValueError(f"a skill and a command are both named {', '.join(clash)}: rename one (the hosts key both by name)")
    roles = os.path.join(PLUGIN, "agents")
    for f in sorted(os.listdir(roles)) if os.path.isdir(roles) else []:
        if f.endswith(".md") and not _old_name(roles, f):
            out.append(("agent", _given("agent", f)[0], os.path.join(roles, f)))
    return out


def _form_mark(agent):
    return f"written by `fm agents install {agent}` from the plugin's source; edit the source, not this file"


def _owned(text, agent):
    """True only when a line is the exact marker install writes, so a user's notes that quote the phrase are never taken over (T-10611)."""
    mark = _form_mark(agent)
    return any(line in (f"# {mark}", f"<!-- {mark} -->") for line in text.splitlines())


def _form(agent, kind, name, src, desc, as_skill):
    """(its path in the host's folder, its text) of one form (_forms). as_skill: a Codex skill, not a prompt."""
    mark = _form_mark(agent)
    if kind == "agent":  # a subagent role: the host's own agent file, whose body reads the role's source (T-10611)
        role = f"Read `{src}` and follow it: that file is your role; the caller's message is the task."
        if agent == "codex":
            return os.path.join("agents", f"{name}.toml"), (
                f"# {mark}\nname = {json.dumps(name)}\ndescription = {json.dumps(desc, ensure_ascii=False)}\n"
                f"developer_instructions = {json.dumps(role, ensure_ascii=False)}\n")
        mode = "mode: subagent\n" if agent == "opencode" else ""
        return os.path.join("agents", f"{name}.md"), (
            f"---\nname: {name}\ndescription: {json.dumps(desc, ensure_ascii=False)}\n{mode}---\n<!-- {mark} -->\n{role}\n")
    refs = " (its references sit beside it)" if kind == "skill" else ""
    args = "{{args}}" if agent == "gemini" else "$ARGUMENTS"
    body = f"Read `{src}` and follow it{refs}. Arguments: {args}"
    if agent == "gemini":
        return os.path.join("commands", f"{name}.toml"), (f"# {mark}\ndescription = {json.dumps(desc, ensure_ascii=False)}\n"
                                                          f"prompt = {json.dumps(body, ensure_ascii=False)}\n")
    head = f"name: {name}\n" if agent == "codex" and as_skill else ""
    text = f"---\n{head}description: {json.dumps(desc, ensure_ascii=False)}\n---\n<!-- {mark} -->\n{body}\n"
    if agent == "opencode":
        return os.path.join("commands", f"{name}.md"), text
    return (os.path.join("skills", name, "SKILL.md") if as_skill else os.path.join("prompts", f"{name}.md")), text


def _forms(agent):
    """{path: text}: the host's own file for each skill, command and subagent role (T-10611). Each form points at the plugin's
    source file rather than copying it, so the host reads what the plugin reads and no copy goes stale. Codex: skills/
    NAME/SKILL.md, prompts/NAME.md and agents/NAME.toml; Gemini: commands/NAME.toml and agents/NAME.md; opencode:
    commands/NAME.md and agents/NAME.md."""
    from sampo import doctor  # the one frontmatter reader (large, so loaded here, not at import)
    from sampo.plugins import _unquote  # the one quote stripper (T-13941; plugins is large, so loaded here too)
    d, out = _config_dirs()[agent], {}
    for kind, name, src in _sources():
        meta = doctor._frontmatter(src) or {}
        # a skill its author marked user-only is a Codex prompt, not a skill: Codex's model would invoke a skill on its own (T-10611)
        as_skill = kind == "skill" and not (agent == "codex" and meta.get("disable-model-invocation") == "true")
        rel, text = _form(agent, kind, name, src, _unquote(meta.get("description") or name), as_skill)
        out[os.path.join(d, rel)] = text
    return out


def _sha(text):
    return c.sha256(text.encode("utf-8", "surrogateescape")).hexdigest()


def _reads(text):
    """(kind, path) of the source a form names, or (None, None)."""
    found = re.findall(r"Read `([^`]+)` and follow it", text)
    if not found:
        return None, None
    src = found[-1]
    folder = os.path.basename(os.path.dirname(src))
    return "skill" if os.path.basename(src) == "SKILL.md" else "agent" if folder == "agents" else "command", src


def _now_at(kind, src, sources):
    """Where the source at src is today: src itself, what its link points at, the same file of this plugin's folder, or a
    role without the prefix it had (T-5501). None when Sampo has no such source any more."""
    tail = src.split(os.sep)[-3 if kind == "skill" else -2:]
    names = [src, os.path.realpath(src), os.path.join(PLUGIN, *tail)]
    if kind == "agent":
        names.append(os.path.join(PLUGIN, "agents", tail[-1].removeprefix("fm-")))
    return next((x for x in names if x in sources), None)


def _past_descriptions():
    """Every description a source of this plugin has had, from its checkout's history: one read of a second or so, and only
    for a form of before the record (_written). None of them without a history: such a form then counts as the user's."""
    from sampo.plugins import _unquote
    log = c._git(PLUGIN, "log", "--no-ext-diff", "--no-textconv", "--no-renames", "--format=", "-p", "-U0", "-G^description:",
                 "--", "agents", "commands", "skills/*/SKILL.md", timeout=20)
    return {_unquote(line[len("+description:"):].strip()) for line in log.splitlines() if line.startswith("+description:")}


def _written(agent):
    """{path: sha256 of the text Sampo wrote there}; "" for a file it has seen and not written: the user's, or one they removed."""
    try:
        got = json.loads(_read(_state(agent + ".written.json")) or "{}")
    except ValueError:
        got = {}
    return {k: v for k, v in got.items() if isinstance(v, str)} if isinstance(got, dict) else {}


def _record(agent, rec):
    path = _state(agent + ".written.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.write_atomic(path, json.dumps(rec, indent=0, sort_keys=True) + "\n")


def _linked(agent, path):
    """The form is a link, or lies in a folder that is one: a write would land outside the host's folder."""
    d = _config_dirs()[agent]
    return os.path.realpath(path) != os.path.join(os.path.realpath(d), os.path.relpath(path, d))


def _plan(agent, past=True):
    """The forms on one host, sorted by whose they are. A form is Sampo's own only while it is byte for byte what Sampo wrote:
    its hash is on record, or, for an install of before the record, it is what this version writes under that name (past:
    or an earlier one did, by the descriptions in the checkout's history). Any other keeps what the user put in, such as a
    limit on a role's tools, and is never written or removed. Returns a dict:
      forms    {path: text} this version makes;  rec  the record;  known  Sampo wrote forms here since the record began
      own      [path] of those forms that are Sampo's own on disk
      strays   {path: today's form of its source, or None}: Sampo's own, of a source that was renamed or removed
      text     {path: what is on disk} for own and strays
      kept     [{path, reads, now, form, gone}]: marked files that are the user's; form: the one Sampo would write for it, when
               the name is Sampo's (None for the user's copy under a name of its own); gone: what it reads holds no role
      held     forms not there and not to be written: a role the user changed, under its older name, stands for each
      dropped  forms not there whose role the user removed under its older name
      unseen   forms not there that are neither, nor on record: new ones"""
    from sampo import doctor
    d, forms, rec = _config_dirs()[agent], _forms(agent), _written(agent)
    patterns = {"codex": [("skills", "*", "SKILL.md"), ("prompts", "*.md"), ("agents", "*.toml")],
                "gemini": [("commands", "*.toml"), ("agents", "*.md")],
                "opencode": [("commands", "*.md"), ("agents", "*.md")]}[agent]
    sources, seen, missing = {src for _, _, src in _sources()}, [], set()
    out = {"forms": forms, "rec": rec, "known": any(v and k.startswith(d + os.sep) for k, v in rec.items()),
           "own": [], "strays": {}, "text": {}, "kept": [], "held": set(), "dropped": set()}

    def form_of(src):
        return next((p for p, t in forms.items() if f"Read `{src}` and" in t), None)

    def role_of(path):  # by the file's name alone
        return _now_at("agent", os.path.join(PLUGIN, "agents", _stem(path) + ".md"), sources)

    def shipped(path, kind, src, text):
        said = re.search(r'^description(?: =|:) (".*")$', text, re.M)
        with suppress(ValueError, AttributeError):  # no such line, or not as install writes it
            desc, name = json.loads(said.group(1)), _stem(path)
            as_skill = os.path.basename(path) == "SKILL.md"
            if name in _given(kind, src) and _form(agent, kind, name, src, desc, as_skill) == (os.path.relpath(path, d), text):
                meta = doctor._frontmatter(src) or {}
                if desc == _unquoted(meta.get("description") or name):
                    return True
                if past:
                    seen[:] = seen or [_past_descriptions()]
                    return desc in seen[0]
        return False

    for path in sorted({*forms, *(p for pat in patterns for p in glob.glob(os.path.join(glob.escape(d), *pat)))}):
        text = _form_text(path)
        if text is None:
            missing.add(path)
            continue
        if not _owned(text, agent) and (path in forms or path not in rec):  # on record: a role's older name, whose marker the user took out
            continue
        kind, src = _reads(text)
        now = src and _now_at(kind, src, sources) or (role_of(path) if path in rec and _is_role(path) else None)
        form = form_of(now)
        if text == forms.get(path) or rec.get(path) == _sha(text) or src and not rec.get(path) and shipped(path, kind, src, text):
            out["text"][path] = text
            if path in forms:
                out["own"].append(path)
            else:
                out["strays"][path] = form
            continue
        sampos = path in forms or path in rec or bool(src) and _stem(path) in _given(kind, src)
        out["kept"].append({"path": path, "reads": src, "now": now, "form": (form or "") if sampos else None,
                            "gone": bool(src) and not doctor._frontmatter(src)})
        if sampos and path not in forms and _is_role(path):
            out["held"] |= {form} if form else set(filter(_is_role, forms))
    for path in rec:
        if path.startswith(d + os.sep) and path not in forms and _is_role(path) and not os.path.lexists(path):
            out["dropped"].add(form_of(role_of(path)))
    out["held"] &= missing
    out["dropped"] &= missing - set(out["strays"].values())
    out["unseen"] = missing - set(rec) - out["held"] - out["dropped"]
    return out


def _is_role(path):
    return os.path.basename(os.path.dirname(path)) == "agents"


def _replaced(plan, path, held):
    """Whether a stray may go: False for a role while its new form is held, so that a role never goes with nothing in its place."""
    form = plan["strays"][path]
    return form not in held if form or not _is_role(path) else not any(map(_is_role, held))


def _stem(path):
    """The name a form's path gives it."""
    return os.path.basename(os.path.dirname(path) if os.path.basename(path) == "SKILL.md" else os.path.splitext(path)[0])


def _unquoted(text):
    from sampo.plugins import _unquote
    return _unquote(text)


# T-10612: aider has no hook and no MCP, so its install is two files. The conventions file (~/.aider/CONVENTIONS.md) is
# loaded on every start by aider's read: key; the config block sets aider's lint and test commands (lint runs after an
# edit has landed: feedback, never a block; test runs only on /test) and git-commit-verify, so a commit runs the repo's
# own pre-commit hook (Sampo writes none).
AIDER_START = "# >>> sampo (fm agents install aider; fm agents uninstall aider removes it)"
AIDER_END = "# <<< sampo"
AIDER_CANNOT = ("What aider cannot enforce (T-10612): nothing runs before a command or a write, so no tool call is "
                "refused; the lint command runs after an edit has landed and the test command only on /test; there is "
                "no MCP, so the verbs are shell commands; Sampo writes no git hook into a repo, so a commit is guarded "
                "only by a pre-commit hook the repo already has.")


def _apply_aider(on):
    f, notes = _files("aider"), []
    conf, rules = _read(f["conf"]) or "", _read(f["rules"]) or ""
    user = _block(conf, AIDER_START, AIDER_END, None)  # the user's own keys, without Sampo's block
    # aider appends each edited file's name to lint-cmd; `fm check --affected` takes no file, so sh drops that argument
    lint = f"sh -c {shlex.quote(shlex.quote(FM) + ' check --affected')} sh"
    lines = []
    for key, val in (("read", f"[{json.dumps(f['rules'])}]"), ("lint-cmd", json.dumps(lint)), ("auto-lint", "true"),
                     ("test-cmd", json.dumps(lint)), ("git-commit-verify", "true")):
        if re.search(rf"^{re.escape(key)}\s*:", user, re.M):
            if key == "read" and on:  # aider keeps one read: value, so the conventions file is not loaded
                notes.append(f"{f['conf']} already sets read:, so aider will not load {f['rules']}: add that path to it")
            elif on:
                notes.append(f"{f['conf']} already sets {key}: kept; aider uses that value")
        else:
            lines.append(f"{key}: {val}")
    body = "\n".join(lines) or "# every key above is already set in your own config; Sampo adds none"
    new_conf = _block(conf, AIDER_START, AIDER_END, body if on else None)
    new_rules = _block(rules, MD_START, MD_END, f"{rules_text(aider=True)}\n\n{AIDER_CANNOT}" if on else None)
    changed = []
    for path, old, new in ((f["conf"], conf, new_conf), (f["rules"], rules, new_rules)):
        if new != old:
            _save(path, new)
            changed.append(path)
    return changed, notes


def _status_aider():
    f = _files("aider")
    conf = _read(f["conf"]) or ""
    have = [n for n, ok in (("config", AIDER_START in conf), ("conventions", MD_START in (_read(f["rules"]) or ""))) if ok]
    # T-10612: aider loads the conventions file only through its read: key, and a later read: line wins (YAML keeps the last)
    reads = re.findall(r"^read\s*:.*$", conf, re.M)
    loaded = bool(reads) and f["rules"] in reads[-1]
    if have and not loaded:
        have.append("conventions not loaded (your read: key)")
    return {"agent": "aider", "installed": have == ["config", "conventions"] and loaded, "detail": ", ".join(have) or None,
            "config": _config_dirs()["aider"]}


def apply(agent, on=True):
    """Install (on) or uninstall Sampo's wiring for one agent. Returns (changed paths, notes)."""
    if agent not in NAMES:
        raise ValueError(f"unknown agent {agent!r} (known: {', '.join(NAMES)})")
    if agent == "aider":
        return _apply_aider(on)
    try:
        with c.lock(_state(""), timeout=10):  # a host's session may be renewing its files (renew)
            return _apply(agent, on)
    except c.LockTimeout as e:
        raise ValueError(f"another process is writing Sampo's files for {agent} ({e}): try again") from None


def _apply(agent, on):
    f, notes, planned = _files(agent), [], {}
    seen = {path: _on_disk(path) for path in f.values()}  # before they are read below: each write looks again
    if agent in ("codex", "gemini"):
        cfg = _load_json(f["hooks"])
        _strip_hooks(cfg, agent)
        if on:
            _add_hooks(cfg, agent)
        planned[f["hooks"]] = cfg
    if agent == "codex":
        toml = _config_text(f["mcp"]) or ""
        own = _block(toml, TOML_START, TOML_END, None)
        body = f"[mcp_servers.fm]\ncommand = {json.dumps(FM)}\nargs = [\"mcp\"]"
        if on and re.search(r"^\s*\[mcp_servers\.fm\]", own, re.M):
            notes.append(f"{f['mcp']} already has an [mcp_servers.fm] of its own; kept it")
            body = None
        if on and _hooks_off(own):
            notes.append(f"{f['mcp']} turns hooks off ([features] hooks = false): the guard won't run until it's removed")
        planned[f["mcp"]] = _block(toml, TOML_START, TOML_END, body if on else None)
    else:
        cfg = planned.get(f["mcp"]) if f["mcp"] in planned else _load_json(f["mcp"])
        key, entry = ("mcpServers", {"command": FM, "args": ["mcp"]}) if agent == "gemini" else \
            ("mcp", {"type": "local", "command": [FM, "mcp"], "enabled": True})
        servers = cfg.get(key) if isinstance(cfg.get(key), dict) else {}
        if on and servers.get("fm") not in (None, entry):
            notes.append(f"{f['mcp']} already has an \"fm\" MCP server of its own; kept it")
        elif on:
            cfg[key] = dict(servers, fm=entry)
        elif servers.get("fm") == entry:
            servers.pop("fm")
            if servers:
                cfg[key] = servers
            else:
                cfg.pop(key, None)
        planned[f["mcp"]] = cfg
    if agent == "opencode":
        cur = _read(f["plugin"])
        if cur is not None and PLUGIN_MARK not in cur:
            if on:
                raise ValueError(f"{f['plugin']} is a plugin of your own, not Sampo's; left it alone")
        else:
            planned[f["plugin"]] = _opencode_plugin() if on else ""
        if PLUGIN_MARK in (_read(f["before"]) or ""):  # written after the new one: the guard is never without a plugin
            planned[f["before"]] = ""
    planned[f["rules"]] = _block(_config_text(f["rules"]), MD_START, MD_END, host_rules() if on else None)
    plan = _plan(agent)
    forms, rec = plan["forms"], {k: v for k, v in plan["rec"].items() if not k.startswith(_config_dirs()[agent] + os.sep)}
    changed_by_user = {k["path"] for k in plan["kept"]}
    for path, text in forms.items():  # uninstall removes only the files install wrote: each carries its marker line (T-10611)
        cur = _form_text(path)
        if cur is not None and not _owned(cur, agent):
            if on:
                notes.append(f"{path} is a file of your own; left it alone")
        elif path not in changed_by_user and not (on and path in plan["held"]):
            planned[path] = text if on else ""
            if on:
                rec[path] = _sha(text)
    for k in plan["kept"]:
        if k["form"] is None:
            continue  # a copy under a name of the user's own
        if on:
            rec[k["path"]] = ""
            notes.append(_kept_line(k) or f"{k['path']} holds a change of yours; left it alone (for Sampo's own text delete it and install again)")
        else:
            notes.append(f"{k['path']} holds a change of yours; left it there")
    strays = [p for p in plan["strays"] if not on or _replaced(plan, p, plan["held"])]
    for path in strays:
        planned[path] = ""
        notes.append(f"{path} was Sampo's form of a skill, command or role its source no longer makes; removed it")
    changed = []
    for path, val in planned.items():  # every file read and checked before any is written
        text = json.dumps(val, indent=2, ensure_ascii=False) + "\n" if isinstance(val, dict) else val
        if text != (_read(path) or "") and not (_read(path) is None and text.strip() in ("", "{}")):
            if path not in seen and _form_text(path) != plan["text"].get(path):  # changed since _plan read it: the user's now
                rec.pop(path, None)
                notes.append(f"{path} changed while Sampo was at work; left it alone")
                continue
            if path in seen and _on_disk(path) != seen[path]:
                raise ValueError(f"{path} changed while Sampo was at work, so it was left alone: run the command again")
            _save(path, text)
            changed.append(path)
    skill_forms = {os.path.normpath(x) for x in (*forms, *strays)}
    for path in changed:  # a Codex skill's folder that install made and uninstall emptied goes too (T-11155: a form's alone)
        folder = os.path.dirname(path)
        if (os.path.normpath(path) in skill_forms and not os.path.exists(path)
                and os.path.basename(os.path.dirname(folder)) == "skills"):
            try:
                os.rmdir(folder)
            except OSError:
                pass
    if rec != plan["rec"]:
        _record(agent, rec)
    with suppress(OSError):
        os.remove(_state(agent + ".forms"))  # the next session looks at the forms again (renew)
    return changed, notes


def renew(agent, force=False):
    """The forms (skills, commands, roles) an install wrote, made again when Sampo's own files have moved on. A role file only
    names its source, and on these hosts the source's text is all that keeps a reviewer from editing, so a renamed source
    would leave a role with no text (T-5501). Runs as a host's session starts and, with force, in `sampo update`. Writes and
    removes only what is byte for byte Sampo's own (_plan) and reads from this very plugin folder: a file the user changed,
    a link and a form they removed stay as they are. Never the hooks: Codex skips a changed hook until the user trusts it
    again. Returns the changed paths; never raises."""
    if agent == "aider":
        return []
    try:
        stamp = _state(agent + ".forms")
        now = c.sha256(json.dumps([(p, os.stat(p).st_mtime_ns) for p in (os.path.realpath(__file__), *(s for _, _, s in _sources()))])
                       .encode()).hexdigest()
        if not force and _read(stamp) == now:  # about a hundred stats: the forms themselves are read after a change only
            return []
        with c.lock(_state(""), timeout=2):  # two sessions of a host start at once
            done = _renew(agent, force)
            c.write_atomic(stamp, now)
        return done
    except c.LockTimeout:
        return []  # the other one does it; the stamp is not written, so the next start looks again
    except Exception as e:
        try:
            from sampo import hooks as shooks
            shooks.log_error("SessionStart", f"fm agents renew ({agent}): {e!r}")
        except Exception:
            pass
        return []


def _renew(agent, past):
    plan = _plan(agent, past)
    forms, own, strays, text, unseen = (plan[k] for k in ("forms", "own", "strays", "text", "unseen"))
    rec = dict(plan["rec"])
    here = {p for p in (*own, *strays) if f"Read `{PLUGIN}{os.sep}" in text[p]}
    if not here:  # another copy's, or none
        return []
    if plan["known"]:
        fresh = unseen  # Sampo has not made it here before: new, or in the place of a stray
    else:  # an install of before the record: a form that is not there may be one the user removed, so only what replaces a stray
        fresh = unseen & set(strays.values())
        if any(_is_role(p) and form is None for p, form in strays.items()):
            fresh |= set(filter(_is_role, unseen))
    new = {p: forms[p] for p in (*sorted(fresh), *(p for p in own if p in here and text[p] != forms[p])) if not _linked(agent, p)}
    held = plan["held"] | fresh - set(new)
    gone = [p for p in strays if p in here and _replaced(plan, p, held) and not _linked(agent, p)]
    done = []
    for path in (*new, *gone):  # the new ones first: no moment without a role
        if _form_text(path) != text.get(path):
            continue  # changed since it was read
        _save(path, new.get(path, ""))
        done.append(path)
        if path in gone:
            rec.pop(path, None)
            if os.path.basename(path) == "SKILL.md":
                with suppress(OSError):  # a file of the user's in that folder keeps it
                    os.rmdir(os.path.dirname(path))
    for path in own:
        if path in here:
            rec[path] = _sha(text[path])
    rec.update({p: _sha(new[p]) for p in done if p in new})
    rec.update(dict.fromkeys((k["path"] for k in plan["kept"] if k["form"] is not None), ""))
    rec.update(dict.fromkeys(plan["dropped"], ""))
    if not plan["known"]:
        rec.update(dict.fromkeys(unseen - fresh, ""))
    if rec != plan["rec"]:
        _record(agent, rec)
    return sorted(done)


def renew_all():
    return [p for a in NAMES for p in renew(a, force=True)]


def _kept_line(k):
    """What to say of a file that is the user's: its source moved or is gone, or a new role is not written because of it; or ""."""
    role = k["form"] is not None and _is_role(k["path"])
    beside = f", so Sampo adds no {os.path.basename(k['form'])} beside it" if role and k["form"] and k["form"] != k["path"] else ""
    if k["gone"] and not k["now"]:
        return f"{k['path']} holds your own text and reads {k['reads']}, which is gone" + (
            ": Sampo adds no new role until you remove it or change the path" if role else "")
    if k["reads"] and k["now"] not in (None, k["reads"]) and (k["gone"] or k["reads"].startswith(PLUGIN + os.sep)):  # else another Sampo's
        return f"{k['path']} holds your own text and reads {k['reads']}, now {k['now']}: change the path in it{beside}"
    return f"{k['path']} holds your own text{beside}" if beside else ""


def _state(name):
    return os.path.join(c.state_dir(), "agent-hosts", name)


def _mtime(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


def _wired_file(agent):
    f = _files(agent)
    return f.get("hooks") or f["plugin"]


def _mark_ran(agent):
    """The guard ran in this host since its wiring last changed: two stats a call, one write a change."""
    try:
        mark = _state(agent + ".ran")
        if _mtime(mark) <= _mtime(_wired_file(agent)):
            os.makedirs(os.path.dirname(mark), exist_ok=True)
            c.write_atomic(mark, "")
    except Exception:  # what `agents list` says, never the guard's business
        pass


def _hooks_off(toml):
    return re.search(r"^\s*(?:codex_)?hooks\s*=\s*false", toml or "", re.M) is not None


def _used_since(agent, when):
    """Codex was used after `when`: its prompt history or a day's folder of sessions is younger."""
    d = _config_dirs()[agent]
    return any(_mtime(p) > when for p in (os.path.join(d, "history.jsonl"),
                                          *glob.glob(os.path.join(glob.escape(d), "sessions", "*", "*", "*"))))


def warnings(row):
    """What a status row says of a guard that does not run there, or of an install that is not this version's: sentences."""
    a, out = row["agent"], []
    if row.get("stale"):  # T-11152
        out.append(f"{', '.join(row['stale'])} is gone, so its form points at nothing: reinstall with fm agents install {a}")
    if row.get("old"):
        out.append(f"what is installed is not this version's: reinstall with fm agents install {a}")
    if row.get("off"):
        out.append("its config.toml turns hooks off (hooks = false): the guard does not run there")
    elif a == "codex" and row["installed"] and not row.get("ran") and not row.get("stale"):
        out.append("the guard has not run there since its hooks last changed" + (", though Codex was used" if row.get("used") else "")
                   + ": Codex skips a hook until you trust it, so open /hooks in Codex once")
    out += [k["said"] for k in row.get("kept") or () if k["gone"] and k["said"]]  # nothing there but a path: a role without its limits
    return out


def remarks(row):
    """What `agents list` adds, which is no warning: the files Sampo leaves to the user, and why."""
    out = [k["said"] for k in row.get("kept") or () if k["said"] and not k["gone"]]
    if mine := [k["path"] for k in row.get("kept") or () if not k["said"]]:
        out.append(f"left alone, for the text is not Sampo's: {', '.join(mine)}")
    if row.get("links"):
        out.append(f"not renewed by itself, for it is a link or in a linked folder: {', '.join(row['links'])} "
                   f"(fm agents install {row['agent']} writes through it)")
    return out


def _gone_sources(commands):
    """T-11152: the absolute program paths the owned hook commands name that no longer exist (sorted, unique). A plugin
    folder that moved or was removed leaves these forms pointing at nothing until `fm agents install` rewrites them."""
    gone = set()
    for cmd in commands:
        try:
            first = shlex.split(cmd)[0]
        except (ValueError, IndexError, TypeError):
            continue
        if os.path.isabs(first) and not os.path.exists(first):
            gone.add(first)
    return sorted(gone)


def status(agent):
    if agent == "aider":
        return _status_aider()
    f, have, stale, old = _files(agent), [], [], False
    if agent == "opencode":
        at = f["before"] if not os.path.exists(f["plugin"]) and PLUGIN_MARK in (_read(f["before"]) or "") else f["plugin"]
        if os.path.exists(at):
            have.append("plugin")
            text = _read(at) or ""
            old = PLUGIN_MARK in text and (at == f["before"] or text != _opencode_plugin())  # GR-1: a copy, so an update of Sampo doesn't reach it
    else:
        try:
            hooks = _load_json(f["hooks"]).get("hooks") or {}
        except ValueError:
            hooks = {}
        owned = [h.get("command") for gs in hooks.values() if isinstance(gs, list) for g in gs if isinstance(g, dict)
                 for h in g.get("hooks") or [] if _ours(agent, h)]
        if owned:
            have.append("hooks")
            stale = _gone_sources(owned)  # T-11152: a form whose plugin folder moved names a path that is gone
            old = not stale and not {_hook_cmd(agent, ev) for ev in EVENTS[agent]} <= set(owned)  # T-10610: wired before an event was
    if json.dumps(FM) in (_config_text(f["mcp"], strict=False) or ""):
        have.append("MCP")
    text = _config_text(f["rules"], strict=False) or ""
    if any(m in text for m in (MD_START, _older(MD_START))):  # T-10767: the block is a copy, so its age is said
        have.append("rules" if host_rules() in text else f"rules (an older copy; sampo agents install {agent} renews it)")
    on = ("plugin" if agent == "opencode" else "hooks") in have
    kept, links = [], []
    if on:  # T-5501: a role whose source was renamed, or any form of another version
        plan = _plan(agent)
        moved = {p for p in plan["strays"] if _replaced(plan, p, plan["held"])} | (plan["unseen"] if plan["known"] else set())
        moved |= {p for p in plan["own"] if plan["text"][p] != plan["forms"][p]}
        old, links = old or bool(moved), sorted(p for p in moved if _linked(agent, p))
        kept = [dict(k, said=_kept_line(k)) for k in plan["kept"] if k["path"] in plan["forms"] or _kept_line(k)]
    codex, wired = on and agent == "codex", _mtime(_wired_file(agent))
    return {"agent": agent, "installed": on, "detail": ", ".join(have) or None,
            "config": _config_dirs()[agent], "stale": stale, "old": old, "kept": kept, "links": links,
            "off": codex and _hooks_off(_config_text(f["mcp"], strict=False)),
            "ran": on and _mtime(_state(agent + ".ran")) > wired, "used": codex and _used_since(agent, wired)}


ROLES = {"SessionStart": "context", "UserPromptSubmit": "context", "PreToolUse": "blocks (guard)",
         "PostToolUse": "records", "Stop": "keeps working (drive, done-gate)",
         # T-10610: the other events hooks.json wires, so matrix() answers for every one
         "PostToolUseFailure": "records, known fixes", "PreCompact": "checkpoint", "SessionEnd": "releases the checkout",
         "SubagentStart": "context", "SubagentStop": "records its report", "Interrupt": "holds the drive",
         "PermissionRequest": "records", "TaskCompleted": "blocks (evidence)", "Notification": "terminal alert",
         "MessageDisplay": "masks secrets on screen", "PreModelSwitch": "records", "PostModelSwitch": "records",
         "PreSkillShellCommand": "blocks (guard)"}
CLAUDE_EVENTS = tuple(ROLES)
CORE_EVENTS = CLAUDE_EVENTS[:5]  # what `fm agents list` spells out; the rest are one line of names


def matrix():
    """T-0442: per harness, what each of Claude Code's hook events does there, from EVENTS: the guard blocks, the drive
    keeps the session working, the rest is context or records; "absent" where the harness has no such hook."""
    out = {"claude": {e: ROLES[e] for e in CLAUDE_EVENTS}}
    for a in NAMES:
        mapped = {"SubagentStart" if e == "SubagentStartContext" else e for e in EVENTS[a].values()}
        if "PostToolUse" in mapped:  # the adapter tells a failed or missing tool apart itself (_failed, _MISS_HINT)
            mapped.add("PostToolUseFailure")
        out[a] = {e: ROLES[e] if e in mapped else "absent" for e in CLAUDE_EVENTS}
    return out


def cmd_agents(args):
    from sampo import cli
    try:
        if args.action == "list":
            rows, m = [status(a) for a in NAMES], matrix()
            return cli.out(args, {"v": 1, "agents": rows, "matrix": m}, "\n".join(
                f"{r['agent']:9} {('not wired' if not r['installed'] else 'advice only' if r['agent'] == 'aider' else 'wired'):10} "
                f"{r['detail'] or ''}"
                + "".join(f"\n  warn: {w}" for w in warnings(r)) + "".join(f"\n  note: {w}" for w in remarks(r)) for r in rows)
                + "\n\nWhat each harness enforces (T-0442; an ask is a deny outside Claude Code):\n" + "\n".join(
                f"{a:9} " + "; ".join(f"{e}: {row[e]}" for e in CORE_EVENTS)
                + "".join(f"\n{'':10}{word}: {', '.join(names)}" for word, names in (
                    ("also", [e for e in CLAUDE_EVENTS[5:] if row[e] != "absent"]),
                    ("no hook for", [e for e in CLAUDE_EVENTS[5:] if row[e] == "absent"])) if names)
                for a, row in m.items()))
        if not args.agent:
            raise ValueError(f"fm agents {args.action} needs an agent: {', '.join(NAMES)}")
        on = args.action == "install"
        changed, notes = apply(args.agent, on)
        if on and args.agent == "aider":  # T-10612: no hook, so the guard is advice there, and the install says so
            notes = notes + ["aider has no hook: nothing blocks a tool call there; the rules are advice, the lint "
                             "command runs after an edit and the test command only on /test"]
        elif on:  # say what isn't proven yet (T-0335–T-0337 wait on live CLIs)
            if matrix()[args.agent]["Stop"] == "absent":
                notes = [*notes, f"Sampo has no Stop hook for {args.agent}. The drive-on and done-gate checks "
                                 "do not run at turn end."]
        if on and args.agent != "aider":  # T-10612 review: aider has no hook, so it is not built to a hook format
            notes = notes + [f"built to {args.agent}'s documented hook format, not yet verified against a live "
                             f"{args.agent}: check a refused command there before relying on the guard"]
        if on and args.agent == "codex" and any(x.endswith("hooks.json") for x in changed):  # T-10610: its docs, "Review and trust hooks"
            notes = notes + ["Codex skips a new or changed hook, the guard's too, until you trust it: open /hooks in Codex once"]
        if on and args.agent == "codex":
            notes = notes + ["text typed into a shell that is already open (write_stdin) does not pass the guard again: Codex runs no hook for it"]
        if on and args.agent == "opencode":
            notes = notes + ["needs opencode 1.4.0 or newer, opencode 2 included: an older one can't load this plugin",
                             "opencode's cd and machine tools are refused: they move the session where the guard can't follow"]
        verb = "wired into" if on else "taken out of"
        text = "\n".join([f"Sampo {verb} {args.agent}" + (f": {', '.join(changed)}" if changed else
                                                            " (nothing to change)")] + [f"note: {n}" for n in notes])
        return cli.out(args, dict(status(args.agent), changed=changed, notes=notes), text)
    except (ValueError, OSError) as e:
        raise cli.UsageError(str(e))
