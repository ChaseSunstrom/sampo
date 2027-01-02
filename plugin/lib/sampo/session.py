"""fm session (T-0323): coding-agent sessions on this device, for any supported agent, started detached so they outlive
the caller (the desktop app, an ssh pipe). A runner per session runs each turn through the agent's headless streaming
mode (claude -p stream-json, codex exec --json, gemini -p stream-json (legacy: Antigravity `agy` replaced it for individual
users on 2026-06-18), opencode run --format json, agy -p, cursor-agent -p stream-json), resumes by the
agent's own session id, and normalises its lines into one event stream:

  state/agent-sessions/<id>/meta.json      agent, cwd, status (starting|running|idle|stopped|died), turns, ids
  state/agent-sessions/<id>/events.jsonl   {ts, turn, kind: user|init|text|tool|tool_result|result|error|status|raw, …}
  state/agent-sessions/<id>/raw.log        the agent's own stdout and stderr
  state/agent-sessions/<id>/pending/       messages waiting for the next turn

One runner at a time holds run.lock; `send` queues a message and starts a runner, which exits at once if another holds
the lock (that one picks the message up before it lets go). The claude normaliser is checked against a real session;
codex, gemini, opencode, agy and cursor follow their docs (none was installed to run here), and lines they add later stay "raw"."""
import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import time

from sampo import breaker
from sampo import core as c
from sampo import killsafe

AGENTS = ("claude", "codex", "gemini", "opencode", "agy", "cursor")  # gemini is legacy (T-3347): Code Assist Enterprise/API keys only
BINARY = {"cursor": "cursor-agent"}  # the executable where it differs from the agent's name
FM_BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(os.path.dirname(__file__)))), "bin", "fm")
_ID = re.compile(r"^[0-9]{8}-[0-9]{6}-[0-9a-f]{4}$")
_NESTED = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SSE_PORT", "FOREMAN_SESSION_ID", "FOREMAN_DRIVE_TASK")


def root():
    return os.path.join(c.state_dir(), "agent-sessions")


def _dir(sid):
    if not _ID.fullmatch(str(sid or "")):  # ids arrive from the CLI and the app (maybe over ssh): never a path
        raise ValueError(f"not a session id: {sid}")
    return os.path.join(root(), sid)


def read_meta(sid):
    try:
        with open(os.path.join(_dir(sid), "meta.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        raise ValueError(f"no session {sid}")


def write_meta(sid, meta):
    c.write_atomic(os.path.join(_dir(sid), "meta.json"), json.dumps(meta))


def _set(sid, **kw):
    meta = read_meta(sid)
    meta.update(kw, updated=c.now())
    write_meta(sid, meta)
    return meta


def _emit(sid, turn, ev):
    row = {"ts": c.now(), "turn": turn, **{k: v for k, v in ev.items() if v is not None}}
    c.append_line(os.path.join(_dir(sid), "events.jsonl"), json.dumps(row) + "\n")


# ---------------------------------------------------------------- agents: argv and normalisers

_AMBIENT = object()


def argv(agent, prompt, resume, model, extra, *, project=_AMBIENT):
    # _target has already resolved a detached checkout. None means unregistered,
    # not a request to resolve the runner's unrelated working directory.
    c.refuse_if_paused(c.launch_target() if project is _AMBIENT else project)
    prompt = " " + prompt if prompt.startswith("-") else prompt  # never read as an option
    resume = resume if resume and not str(resume).startswith("-") else None  # nor a resume id
    if agent == "claude":
        return (["claude", "-p", prompt, "--output-format", "stream-json", "--verbose"]
                + (["--resume", resume] if resume else []) + (["--model", model] if model else []) + list(extra))
    if agent == "codex":  # Use the explicit workspace scope on both new and resumed jobs.
        return (["codex", "exec", "--json", "--sandbox", "workspace-write"] + (["--model", model] if model else []) + list(extra)
                + (["resume", resume] if resume else []) + [prompt])
    if agent == "gemini":
        return (["gemini", "-p", prompt, "--output-format", "stream-json"] + (["--resume", resume] if resume else [])
                + (["--model", model] if model else []) + list(extra))
    if agent == "opencode":
        return (["opencode", "run", "--format", "json"] + (["--session", resume] if resume else [])
                + (["--model", model] if model else []) + list(extra) + [prompt])
    if agent == "cursor":  # T-3347: cursor-agent; auth is CURSOR_API_KEY. No --force here: like claude's permission flags, the caller grants it in `extra`
        return (["cursor-agent", "-p", prompt, "--output-format", "stream-json"]
                + (["--resume", resume] if resume else []) + (["--model", model] if model else []) + list(extra))
    if agent == "agy":  # T-3347: Antigravity CLI (docs only); the resume flag is a guess until a real install shows it
        return (["agy", "-p", prompt, "--output-format", "stream-json"] + (["--resume", resume] if resume else [])
                + (["--model", model] if model else []) + list(extra))
    raise ValueError(f"unknown agent {agent} (one of {', '.join(AGENTS)})")


def codex_review_argv(*, project=None):
    """A single review in a scratch folder. The frozen input is on stdin and no tool is needed."""
    c.refuse_if_paused(c.launch_target(project))
    disabled = ("shell_tool", "unified_exec", "plugins", "hooks", "multi_agent")
    return ["codex", "exec", "--json", "--sandbox", "read-only", "--ephemeral", "--ignore-user-config",
            "--ignore-rules", "--skip-git-repo-check", "-c", 'web_search="disabled"',
            *(arg for feature in disabled for arg in ("--disable", feature)), "-"]


def codex_review_result(stdout):
    """Read the final message of one completed turn. Never treat a partial answer as a verdict."""
    message, state, usage = "", {}, None
    for line in stdout.splitlines():
        if not line.strip():
            continue
        if usage is not None:
            return "", {}
        try:
            obj = json.loads(line)
        except (ValueError, RecursionError):
            return "", {}
        if not isinstance(obj, dict):
            return "", {}
        for event in normalise("codex", obj, state):
            if event["kind"] == "text":
                message = event["text"]
            elif event["kind"] == "result" and event.get("ok"):
                usage = event.get("usage") or {}
            elif event["kind"] != "init":
                return "", {}  # includes failed turns, errors, tools and unexpected event shapes
    if not isinstance(usage, dict):
        return "", {}

    def count(key):
        n = usage.get(key)
        return n if type(n) is int and 0 <= n < 2**63 else 0

    total = count("input_tokens")
    cached = min(total, count("cached_input_tokens"))
    return message, {"input_tokens": total - cached, "cache_read_input_tokens": cached,
                     "output_tokens": count("output_tokens")}


def _detail(x):
    if isinstance(x, dict):
        for k in ("command", "file_path", "path", "filePath", "pattern", "query", "url", "description"):
            if isinstance(x.get(k), str) and x[k]:
                return x[k][:300]
        return json.dumps(x, ensure_ascii=False)[:300]
    return str(x or "")[:300]


def _text(x):
    if isinstance(x, list):
        return "\n".join(_text(b) for b in x)
    if isinstance(x, dict):
        return str(x.get("text") or x.get("content") or "")
    return str(x or "")


def _ev(kind, **kw):
    return dict(kind=kind, **kw)


def normalise(agent, obj, st):
    """One agent output line (a parsed JSON object; None at the end of the turn) as events. `st` is per-turn state.
    A line of a shape the normaliser doesn't expect is kept raw: it never stops the runner."""
    try:
        return {"claude": _claude, "codex": _codex, "gemini": _gemini, "opencode": _opencode,
                "cursor": _cursor, "agy": _agy}[agent](obj, st)
    except (AttributeError, TypeError, KeyError, ValueError):
        return _raw(obj) if obj is not None else []


def _raw(obj):
    return [_ev("raw", text=json.dumps(obj, ensure_ascii=False)[:500])]


def _claude(o, st):
    if o is None:
        return []
    t = o.get("type")
    if t == "system":  # hook runs, panes, thinking-token counts: claude's own housekeeping
        return [_ev("init", agent_session=o.get("session_id"), model=o.get("model"))] if o.get("subtype") == "init" else []
    if t == "rate_limit_event":
        return []
    if t in ("assistant", "user"):
        out = []
        for b in (o.get("message") or {}).get("content") or []:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "text" and t == "assistant":
                out.append(_ev("text", text=b.get("text") or ""))
            elif b.get("type") == "tool_use":
                out.append(_ev("tool", tool=b.get("name"), detail=_detail(b.get("input")), id=b.get("id")))
            elif b.get("type") == "tool_result":
                out.append(_ev("tool_result", id=b.get("tool_use_id"), ok=not b.get("is_error"),
                               text=_text(b.get("content"))[-2000:]))
        return out
    if t == "result":  # T-8695: the subtype (error_max_turns, error_during_execution) is kept: it says why the run stopped
        return [_ev("result", ok=not o.get("is_error") and o.get("subtype", "success") == "success",
                    text=str(o.get("result") or "")[:4000], cost_usd=o.get("total_cost_usd"),
                    agent_session=o.get("session_id"), subtype=o.get("subtype"))]
    return _raw(o)


# T-8695: why a run stopped, from the last result subtype of its stream and its exit status (Popen's negative signal, or a
# shell's 128+N for a signal N up to 64: claude's own exit statuses are small). None when it ended on its own terms (no
# subtype or success, a clean or plain error exit): the lane's git state names that stop (no_report, uncommitted).
# T-10932, the decision per permission mode on Claude Code's opt-out, CLAUDE_CODE_DISABLE_UNCHECKED_ACTIONS_ERROR=1: Sampo
# sets it in none.
#   auto (the user's --permission-mode auto or defaultMode): no. The run went on without an action its classifier could not
#     judge, so a clean exit would pass unfinished work off as done. The exit is kept and named unchecked_action.
#   acceptEdits, dontAsk, bypassPermissions, plan, default: no. No classifier judges their actions, so this error does not
#     arise and the opt-out would change nothing, except hide it if a later version raised it there too.
_UNCHECKED_TEXT = re.compile(r"\bauto[ _-]mode (?:could not|couldn't|was unable to|failed to) (?:check|verify) "
                             r"(?:an?|the|one or more|some|all) actions?\b", re.I)


def unchecked_action(subtype, text=""):
    """T-10932: an explicit unchecked-action subtype or the auto-mode wording in the failed result's text. A generic
    exit 1 is ambiguous, so it is not one of these."""
    return bool(re.fullmatch(r"(?:error_)?unchecked_actions?", str(subtype or ""), re.I) or _UNCHECKED_TEXT.search(text or ""))


def run_cause(subtype, returncode=None, text=None):
    if subtype == "error_max_turns":
        return "turn_limit"
    if returncode is not None and (returncode < 0 or 128 < returncode <= 128 + 64):
        return "killed"
    if subtype == "error_during_execution":
        return "api_error"
    if returncode == 127:  # T-8837: the shell in front of it found no such program
        return "no_command"
    if returncode == 1 and unchecked_action(subtype, text):
        return "unchecked_action"
    return None


def _codex(o, st):
    if o is None:
        return []
    t, item = o.get("type"), o.get("item") or {}
    it, iid = item.get("type"), item.get("id")
    started = st.setdefault("started", set())
    if t == "thread.started":
        return [_ev("init", agent_session=o.get("thread_id"))]
    if t in ("turn.started", "item.updated"):
        return []
    if t == "turn.completed":
        return [_ev("result", ok=True, usage=o.get("usage"))]
    if t == "turn.failed":
        return [_ev("result", ok=False, text=str((o.get("error") or {}).get("message") or "turn failed"))]
    if t == "error":
        return [_ev("error", text=str(o.get("message") or ""))]

    def call():
        if it == "command_execution":
            return _ev("tool", tool="Bash", detail=str(item.get("command") or "")[:300], id=iid)
        if it == "file_change":
            return _ev("tool", tool="Edit", id=iid,
                       detail=", ".join(str(ch.get("path")) for ch in item.get("changes") or [] if isinstance(ch, dict))[:300])  # not a list: a detail cut at 300 characters
        if it == "mcp_tool_call":
            return _ev("tool", tool=f"{item.get('server')}.{item.get('tool')}", detail=_detail(item.get("arguments")), id=iid)
        if it == "web_search":
            return _ev("tool", tool="WebSearch", detail=str(item.get("query") or "")[:300], id=iid)
        return None
    if t == "item.started":
        ev = call()
        if ev:
            started.add(iid)
        return [ev] if ev else []
    if t == "item.completed":
        if it == "agent_message":
            return [_ev("text", text=str(item.get("text") or ""))]
        if it == "error":
            return [_ev("error", text=str(item.get("message") or ""))]
        ev = call()
        if not ev:
            return []
        ok = item.get("exit_code") == 0 if it == "command_execution" else item.get("status") == "completed"
        res = _ev("tool_result", id=iid, ok=ok, text=str(item.get("aggregated_output") or "")[-2000:])
        return [res] if iid in started else [ev, res]
    return _raw(o)


def _gemini(o, st):
    def flush():
        buf, st["buf"] = st.get("buf"), ""
        return [_ev("text", text=buf)] if buf else []
    if o is None:
        return flush()
    t = o.get("type")
    if t == "init":
        return [_ev("init", agent_session=o.get("session_id"), model=o.get("model"))]
    if t == "message":
        if o.get("role") != "assistant":
            return []
        if o.get("delta"):
            st["buf"] = (st.get("buf") or "") + str(o.get("content") or "")
            return []
        return flush() + [_ev("text", text=str(o.get("content") or ""))]
    if t == "tool_use":
        return flush() + [_ev("tool", tool=o.get("tool_name"), detail=_detail(o.get("parameters")), id=o.get("tool_id"))]
    if t == "tool_result":
        err = o.get("error")
        return [_ev("tool_result", id=o.get("tool_id"), ok=o.get("status") == "success",
                    text=str(o.get("output") or (err.get("message") if isinstance(err, dict) else err) or "")[-2000:])]
    if t == "error":
        return flush() + [_ev("error", text=str(o.get("message") or ""))]
    if t == "result":
        return flush() + [_ev("result", ok=o.get("status") == "success")]
    return _raw(o)


def _cursor(o, st):  # cursor-agent stream-json; shapes from its docs, unverified against a real binary
    if o is None:
        return []
    t = o.get("type")
    if t == "system":
        return [_ev("init", agent_session=o.get("session_id"), model=o.get("model"))] if o.get("subtype") == "init" else []
    if t == "user":
        return []
    if t == "assistant":
        return [_ev("text", text=b.get("text") or "") for b in (o.get("message") or {}).get("content") or []
                if isinstance(b, dict) and b.get("type") == "text"]
    if t == "tool_call":
        name, body = next(iter((o.get("tool_call") or {}).items()), (None, {}))  # {"readToolCall": {"args", "result"}}
        if o.get("subtype") == "started":
            return [_ev("tool", tool=re.sub(r"ToolCall$", "", name or ""), detail=_detail(body.get("args")), id=o.get("call_id"))]
        res = body.get("result") or {}
        return [_ev("tool_result", id=o.get("call_id"), ok="success" in res,
                    text=_text(res.get("success") or res.get("error") or "")[-2000:])]
    if t == "result":
        return [_ev("result", ok=not o.get("is_error") and o.get("subtype", "success") == "success",
                    text=str(o.get("result") or "")[:4000], agent_session=o.get("session_id"))]
    return _raw(o)


def _agy(o, st):  # agy's JSON envelope {conversation_id, status, response, usage}; per-event types are not documented: raw
    if o is None:
        return []
    if "status" in o and "conversation_id" in o:
        return [_ev("init", agent_session=o.get("conversation_id")), _ev("text", text=str(o.get("response") or "")),
                _ev("result", ok=o.get("status") == "success", usage=o.get("usage"))]
    return _raw(o)


def _opencode(o, st):
    if o is None:
        return []
    out = []
    if o.get("sessionID") and not st.get("sid"):
        st["sid"] = o["sessionID"]
        out.append(_ev("init", agent_session=o["sessionID"]))
    t, part = o.get("type"), o.get("part") or {}
    if t == "text":
        return out + [_ev("text", text=str(part.get("text") or ""))]
    if t == "tool_use":
        state = part.get("state") or {}
        out.append(_ev("tool", tool=part.get("tool"), detail=_detail(state.get("input")), id=part.get("callID")))
        if state.get("status") in ("completed", "error"):
            out.append(_ev("tool_result", id=part.get("callID"), ok=state.get("status") == "completed",
                           text=str(state.get("output") or state.get("error") or "")[-2000:]))
        return out
    if t == "error":
        e = o.get("error") or {}
        return out + [_ev("error", text=str((e.get("data") or {}).get("message") or e.get("message") or e.get("name")
                                            or "error"))]
    if t in ("step_start", "step_finish"):
        return out
    return out + _raw(o)


# ---------------------------------------------------------------- the runner

def _lock(f):
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _pending(sid):
    d = os.path.join(_dir(sid), "pending")
    try:
        return sorted(n for n in os.listdir(d) if n.endswith(".txt"))
    except FileNotFoundError:
        return []


def _peek(sid):
    """The runner lock protects this head until admission. A refused launch leaves it in place."""
    for name in _pending(sid):
        path = os.path.join(_dir(sid), "pending", name)
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            return path, text
        except OSError:
            continue
    return None


def _queue(sid, text):
    d = os.path.join(_dir(sid), "pending")
    os.makedirs(d, exist_ok=True)
    c.write_atomic(os.path.join(d, f"{time.time_ns()}-{os.getpid()}.txt"), text)


def _child_env(agent=None):
    env = {k: v for k, v in os.environ.items() if k not in _NESTED}
    if agent == "claude":
        env.update(c.CLAUDE_WORKER_ENV)
    return breaker.child_context(env)  # T-14151: a routed local model router is not a 1M-context model


def _spawn(sid, cwd):
    with open(os.path.join(_dir(sid), "raw.log"), "a", encoding="utf-8") as log:
        subprocess.Popen([sys.executable, FM_BIN, "session", "_run", sid], cwd=cwd, stdin=subprocess.DEVNULL,
                         stdout=log, stderr=log, start_new_session=True, close_fds=True, env=_child_env())


def _target(meta):
    """Check both a saved session's owner and the checkout its next turn will actually use."""
    p = c.find_project(meta["cwd"])
    saved = meta.get("project")
    if saved and (not p or p.slug != saved):
        c.refuse_if_paused(saved)
    c.refuse_if_paused(p)
    return p


def run(sid):
    """The detached runner: one turn per queued message until none is left."""
    with open(os.path.join(_dir(sid), "run.lock"), "a", opener=c.lock_opener) as lock:
        return _drain(sid, lock)


def _drain(sid, lock):
    if not _lock(lock):
        return 0  # another runner has it, and takes this message before it lets go
    last = None  # T-14146: the last turn's (turn, returncode, cause); the session's one exit event carries it
    while True:
        if os.path.exists(os.path.join(_dir(sid), "stopped")):
            return _exit(sid, last)  # fm session stop came first; a send clears the marker
        try:
            _target(read_meta(sid))
        except c.PolicyError:
            _set(sid, status="stopped", pid=None)
            return _exit(sid, last)
        item = _peek(sid)
        if item is None:
            _set(sid, status="idle", pid=None)
            fcntl.flock(lock, fcntl.LOCK_UN)
            if _pending(sid) and _lock(lock):  # a message that arrived while we were letting go
                continue
            return _exit(sid, last)
        path, prompt = item
        try:
            last = _turn(sid, prompt, pending=path) or last
        except c.PolicyError:
            _set(sid, status="stopped", pid=None)
            return _exit(sid, last)


def _exit(sid, last):
    """T-14146: the one exit event of a drain, after its last turn: when the queue empties or the session stops."""
    turn, rc, cause = last or (0, None, None)
    _emit(sid, turn, _ev("exit", returncode=rc, cause=cause))
    return 0


def _turn(sid, prompt, *, pending=None):
    meta = read_meta(sid)
    agent, extra = meta["agent"], meta.get("extra") or []
    command = argv(agent, prompt, meta.get("agent_session"), meta.get("model"), extra, project=_target(meta))
    if pending is not None:
        try:
            os.remove(pending)
        except FileNotFoundError:
            return  # an explicit stop cleared the queue
    n = meta["turns"] + 1
    meta = _set(sid, status="running", pid=os.getpid(), pid_start=c.proc_ticks(os.getpid()), turns=n)
    if os.path.exists(os.path.join(_dir(sid), "stopped")):  # a stop that raced the take
        _set(sid, status="stopped", pid=None)
        return
    _emit(sid, n, _ev("user", text=prompt))
    with open(os.path.join(_dir(sid), "raw.log"), "a", encoding="utf-8", errors="replace") as log:
        try:
            if agent == "claude":
                from sampo import plugins
                try:
                    command += plugins.restrict_repo_settings(meta["cwd"], extra)
                except c.PolicyError as e:
                    _emit(sid, n, _ev("error", text=str(e)))
                    _emit(sid, n, _ev("result", ok=False, text=str(e)))
                    return
            proc = subprocess.Popen(command, cwd=meta["cwd"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=log, encoding="utf-8", errors="replace", env=_child_env(agent))
        except OSError as e:
            _emit(sid, n, _ev("error", text=f"can't start {agent}: {e}"))
            _emit(sid, n, _ev("result", ok=False, text=f"{agent} is not installed or not on PATH"))
            return
        st, got, sub, fail_text = {}, False, None, None
        try:
            for line in proc.stdout:
                log.write(line)
                log.flush()
                try:
                    obj = json.loads(line)
                    evs = normalise(agent, obj, st) if isinstance(obj, dict) else _raw(obj)
                except ValueError:
                    evs = [_ev("raw", text=line.strip()[:500])] if line.strip() else []
                for ev in evs:
                    if ev.get("agent_session") and ev["agent_session"] != meta.get("agent_session"):
                        meta = _set(sid, agent_session=ev["agent_session"])
                    got = got or ev["kind"] == "result"
                    if ev["kind"] == "result":
                        sub = ev.get("subtype") or sub
                        if ev.get("ok") is False:  # T-10932: an unchecked action is named in the failed result's text
                            fail_text = ev.get("text") or ""
                    _emit(sid, n, ev)
            for ev in normalise(agent, None, st):
                _emit(sid, n, ev)
        except BaseException:
            proc.kill()  # the runner is going down: never leave the agent writing to a pipe nobody reads
            raise
        rc = proc.wait()
    # T-8695: the exit status and why the run stopped (run_cause), on the run's own events: a killed run has no result
    if not got:  # the result first, then exit, as on a run that wrote its own result (T-8697 review)
        _emit(sid, n, _ev("result", ok=rc == 0, text=f"{agent} exited {rc}" + (": " + _tail_log(sid) if rc else "")))
    return n, rc, run_cause(sub, rc, fail_text)  # T-14146: the exit event is _drain's, once per session


def _tail_log(sid, n=300):
    try:
        with open(os.path.join(_dir(sid), "raw.log"), encoding="utf-8", errors="replace") as f:
            return " ".join(f.read()[-n:].split())
    except OSError:
        return ""


# ---------------------------------------------------------------- commands

def _alive(pid, sid, started=None):
    """The session's runner is alive: pid answers, and (where /proc exists) it is this session's runner, not a reuse.
    `started`: what core.proc_ticks said when its turn began, compared with what it says now (ticks, or ps's epoch seconds
    where there is no /proc: never killsafe's own reading, which is ticks only). A start neither side can tell decides nothing."""
    if not killsafe.alive(pid):
        return False
    now = c.proc_ticks(pid) if started else 0
    if now and now != started:
        return False
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            return sid.encode() in f.read()
    except OSError:  # no /proc (macOS): ask ps, and never claim a pid we can't place
        try:
            r = subprocess.run(["ps", "-o", "command=", "-p", str(pid)], capture_output=True, text=True, timeout=5)
            return sid in r.stdout
        except (OSError, subprocess.SubprocessError):
            return False


def start(agent, cwd, prompt, model=None, extra=(), title=None, resume=None):
    if agent not in AGENTS:
        raise ValueError(f"unknown agent {agent} (one of {', '.join(AGENTS)})")
    cwd = os.path.realpath(cwd or os.getcwd())
    if not os.path.isdir(cwd):
        raise ValueError(f"no folder {cwd}")
    if not (prompt or "").strip():
        raise ValueError("a session starts with a message")
    p = c.find_project(cwd)
    c.refuse_if_paused(p)
    import secrets  # here, as shutil below: every Stop in a terminal pane loads this module for record_stop (T-14694)
    sid = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
    os.makedirs(_dir(sid))
    meta = {"v": 1, "id": sid, "agent": agent, "cwd": cwd, "project": p.slug if p else None,
            "title": c.fit(title or prompt.strip().splitlines()[0], 80), "model": model, "extra": list(extra),
            "created": c.now(), "updated": c.now(), "status": "starting", "turns": 0, "pid": None,
            "agent_session": resume if resume and not str(resume).startswith("-") else None}  # T-0328: continue one
    write_meta(sid, meta)
    _queue(sid, prompt)
    _spawn(sid, cwd)
    return meta


def send(sid, text):
    meta = read_meta(sid)
    _target(meta)
    if not (text or "").strip():
        raise ValueError("nothing to send")
    try:
        os.remove(os.path.join(_dir(sid), "stopped"))  # a message resumes a stopped session
    except FileNotFoundError:
        pass
    _queue(sid, text)
    _spawn(sid, meta["cwd"])  # the runner owns meta.json from here: no write that could lose its agent_session
    return meta


def stop(sid, own_group=False):
    # T-1789: the marker first, then the pid. A runner sets its pid before it looks for the marker, so it either sees
    # the marker and ends its turn, or set its pid before this reads it and is killed below; read first, a runner
    # starting in between was neither, ran on, and its writes put the status back to running.
    c.write_atomic(os.path.join(_dir(sid), "stopped"), c.now())  # a runner that hasn't started its turn yet sees this
    meta = read_meta(sid)
    for name in _pending(sid):
        try:
            os.remove(os.path.join(_dir(sid), "pending", name))
        except OSError:
            pass
    pid = meta.get("pid")
    if _alive(pid, sid, meta.get("pid_start")):
        # T-1821: own_group is set only by fm pause --now for the session its own process group runs in, stopped last
        # after its record: killsafe.killpg_other refuses our own group, so that one call takes killpg_self
        send = killsafe.killpg_self if own_group else killsafe.killpg_other
        try:
            # the runner leads its own group: the agent and its tools go with it. T-6184: the runner is another process
            # (fm pause --now, or a serve unit's), so it is a kill_other: _alive checked its cmdline names this session
            send(pid, signal.SIGTERM)
            end = time.time() + 3
            while time.time() < end and _group(pid):
                time.sleep(0.05)
            if _group(pid):
                send(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    meta = _set(sid, status="stopped", pid=None)
    _emit(sid, meta["turns"], _ev("status", text="stopped"))
    return meta


def _group(pgid):
    try:
        os.killpg(pgid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


def _status(meta):
    if meta.get("status") in ("starting", "running") and not _alive(meta.get("pid"), meta.get("id", ""), meta.get("pid_start")):
        age = c.age_days(meta.get("updated")) or 0
        return meta["status"] if meta["status"] == "starting" and age * 86400 < 10 else "died"
    return meta.get("status")


def sessions():
    out = []
    try:
        names = os.listdir(root())
    except FileNotFoundError:
        return out
    for sid in names:
        try:
            meta = read_meta(sid)
        except ValueError:
            continue
        meta["status"] = _status(meta)
        last = c.tail_jsonl(os.path.join(_dir(sid), "events.jsonl"), 1)
        if last:
            meta["last"] = {k: last[-1].get(k) for k in ("ts", "kind", "tool", "ok")} | {
                "text": c.fit(str(last[-1].get("text") or last[-1].get("detail") or ""), 160)}
        out.append(meta)
    return sorted(out, key=lambda m: m.get("updated") or "", reverse=True)


def _watch_paths(_v):
    paths = [root()]
    for sid in sorted(os.listdir(root())) if os.path.isdir(root()) else []:
        d = os.path.join(root(), sid)
        paths += [os.path.join(d, "meta.json"), os.path.join(d, "events.jsonl")]
    return paths


def remove(sid):
    meta = read_meta(sid)
    if _alive(meta.get("pid"), sid, meta.get("pid_start")):
        raise ValueError(f"session {sid} is running: stop it first")
    import shutil
    shutil.rmtree(_dir(sid))


def agents():
    import shutil
    out = []
    for a in AGENTS:
        path = shutil.which(BINARY.get(a, a))
        version = None
        if path:
            try:
                r = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=5)
                version = (r.stdout or r.stderr).strip().splitlines()[0][:80] if (r.stdout or r.stderr).strip() else None
            except (OSError, subprocess.SubprocessError):
                pass
        out.append({"agent": a, "installed": bool(path), "path": path, "version": version})
    return out


def tail(sid, start=0, follow=False, interval=0.3):
    path = os.path.join(_dir(sid), "events.jsonl")
    read_meta(sid)
    n, buf = 0, ""
    try:
        with open(path, "a+", encoding="utf-8") as f:
            f.seek(0)
            while True:
                chunk = f.read()
                if chunk:
                    buf += chunk
                    *lines, buf = buf.split("\n")
                    for line in lines:
                        if n >= start and line.strip():
                            print(line, flush=follow)
                        n += 1
                if not follow:
                    return
                time.sleep(interval)
    except FileNotFoundError:
        raise ValueError(f"session {sid} was removed")
    except (BrokenPipeError, KeyboardInterrupt):
        try:
            sys.stdout = open(os.devnull, "w")
        except OSError:
            pass


SHARE_CSS = ("body{font:15px/1.5 system-ui,sans-serif;max-width:52rem;margin:2rem auto;padding:0 1rem;color:#1d1d1f;"
             "background:#fbfbfa}h1{font-size:1.4rem}h2{font-size:1rem;margin-top:1.6rem;border-bottom:1px solid #ddd}"
             "pre{white-space:pre-wrap;background:#f0efec;padding:.6rem;border-radius:6px}"
             ".banner{background:#fff4d6;border:1px solid #e6cc7a;padding:.5rem .7rem;border-radius:6px}"
             "@media(prefers-color-scheme:dark){body{background:#17171a;color:#e8e8ea}pre{background:#24242a}"
             ".banner{background:#3a3220;border-color:#7a6430}h2{border-color:#444}}")
SHARE_SECTIONS = ("Raw request", "Interpretation", "Acceptance criteria", "Steps", "Verification evidence", "Log")


def share_page(p, b, out=None):
    """T-8909: one task's story (request, interpretation, criteria, steps, evidence, log, the diffstat of its commit)
    as one escaped, read-only page on this machine. Nothing is uploaded. The task text is scanned for the user's
    private terms first: a hit, or an unreadable term list, refuses with the count only and writes nothing. Then the
    page is redacted (home folder, addresses) and written to out (default: the state folder's shares/ID.html)."""
    import html as _html
    from sampo import cli
    parts = [b.title] + [b.section(n) for n in SHARE_SECTIONS]
    try:
        terms = c.private_terms()
    except c.PrivateTermsUnreadable as e:
        raise cli.UsageError(str(e)) from None
    raw = "\n".join(parts)
    hits = sum(len(rx.findall(raw)) for rx, _ in c._private_res(tuple(terms))) if terms else 0
    if hits:
        raise cli.UsageError(f"sampo session share refused: the task text holds {hits} private-term "
                             f"hit{'s' if hits != 1 else ''}; no page was written")
    stat = ""  # the task's commits: its base to the tip its lane recorded (accepted, reviewed or stopped)
    base = str(b.meta.get("base") or "").strip()
    tip = next((str(b.meta.get(k) or "").strip() for k in ("accepted_tip", "reviewed_tip", "lane_stop_tip")
                if re.fullmatch(r"[0-9a-f]{40}", str(b.meta.get(k) or "").strip())), "")
    if re.fullmatch(r"[0-9a-f]{40}", base) and tip:
        try:
            r = subprocess.run(c.git_argv(p.root, "diff", "--shortstat", base, tip), capture_output=True, text=True,
                               timeout=30)
            stat = r.stdout.strip() if r.returncode == 0 else ""
        except (OSError, subprocess.SubprocessError):  # a missing git or a stall: the page says so, never a traceback
            stat = ""
    meta = " · ".join(str(b.meta.get(k) or "-") for k in ("type", "tier", "status"))
    body = [f"<h1>{_html.escape(b.title)}</h1>",
            f"<p class=\"banner\">Read-only, private: written to this machine only; nothing was uploaded. {_html.escape(meta)}</p>"]
    for n in SHARE_SECTIONS:
        text = b.section(n).strip()
        if n == "Raw request" or text:
            body.append(f"<h2>{_html.escape(n)}</h2><pre>{_html.escape(text)}</pre>")
    body.append(f"<h2>Changes</h2><pre>{_html.escape(stat or 'not recorded')}</pre>")
    doc = ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
           "<meta name=\"robots\" content=\"noindex,nofollow\">"
           f"<title>{_html.escape(b.title)}</title><style>{SHARE_CSS}</style></head><body>"
           + "".join(body) + "</body></html>\n")
    path = os.path.abspath(os.path.expanduser(out or os.path.join(c.state_dir(), "shares", f"{b.id}.html")))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc = doc.replace(p.root, "<project>") if p.root else doc  # the project's own folder, as the page's paths read
    c.write_atomic(path, c.redact_local(doc, terms), mode=0o600)
    return path


def _queue_run(p):
    """T-11390. A live queue or single-task runner needs both the lock and a current PID with start ticks."""
    try:
        if c.lock_held(os.path.join(p.dir, "run.lock")):  # T-13936: the same probe as serve and hooks
            from sampo import serve
            st = serve._run_state(p)
            if st and (st.get("queue_start") or st.get("run_start")):
                return st
    except OSError:
        pass
    return None


def _capacity(st):
    slots, free = st.get("slots"), st.get("free")
    if type(slots) is int and type(free) is int and 0 <= free <= slots and slots > 0:
        return min(free, max(0, st["cap"] - st["finished"] - st["live"])), slots
    return 0, None


def runner_line(p):
    """Only task IDs and observed occupancy. A quiet project spends no session context on this."""
    return _activity_line(p, _queue_run(p))


def _activity_line(p, st):
    parts = []
    if st:
        free, slots = _capacity(st)
        tasks = st.get("tasks")
        ids = [t for t in tasks if isinstance(t, str) and re.fullmatch(r"T-[0-9]{1,9}", t)] if isinstance(tasks, list) else []
        text = f"runner {free}/{slots} free" if slots else "runner active"
        parts.append(text + (" " + c.joinmore(ids, 6, " ") if ids else ""))
    if os.path.isdir(os.path.join(p.dir, "lanebeat")):
        from sampo import recover
        pilots = sorted(tid for tid, beat in recover.beats(p).items()
                        if len(tid) <= 11 and type(beat.get("pid")) is int and 1 < beat["pid"] < 2**31
                        and type(beat.get("ticks")) is int and beat["ticks"] > 0
                        and c.proc_ticks(beat["pid"]) == beat["ticks"])
        if pilots:
            parts.append(f"pilot {len(pilots)} " + c.joinmore(pilots, 6, " "))
    return " · ".join(parts)


def runner_route(p, b, by_id, autonomy):
    """An advisory Next hint for the lead. Only the live writer can actually admit a task."""
    if p.lane or b.status != "planned" or not b.meta.get("scope") or os.environ.get("FOREMAN_WORKER_OF"):
        return None
    st = _queue_run(p)
    if not st or not st.get("queue_start") or not _capacity(st)[0]:
        return None
    from sampo import serve
    if (b.tier not in serve.LANE_TIERS or serve._held(p) or serve._measured(p)
            or not serve._requestable(b, by_id) or serve._on_trunk(p, b) or serve._lane_gaps(p, b, autonomy)
            or any(not isinstance(st.get(k), list) or b.id in st[k] for k in ("tasks", "excluded", "skipped"))):
        return None
    meta = c.read_meta(p)
    if (serve._requested_task(meta, st["pid"]) not in (None, b.id)
            or c.waits_on_user(b, c.pending_tasks(meta), autonomy, p.root)
            or b.meta.get("cost_cap") and str(b.meta.get("cap_hit")) == str(b.meta["cost_cap"])):
        return None
    return (f"Leave {b.id} queued for the running Sampo worker pool ({_activity_line(p, st)}). "
            "Avoid a duplicate helper. The runner checks admission before launch.")


def runner_next(p, action):
    """T-11390: a Next line that routes no task (no free slot, no scoped planned task) still names a working runner or pilot,
    so a session knows their state. A quiet project keeps the line as it is."""
    line = _activity_line(p, _queue_run(p))
    return f"{action} ({line})" if line else action


def cmd_session(args):
    from sampo import cli
    a, rest = args.action, list(args.rest or [])

    def need(k):
        if len(rest) < k:
            raise cli.UsageError(f"fm session {a} needs {'an id' if k == 1 else 'an id and a message'}")
        return rest
    try:
        if a == "_run":
            return run(need(1)[0])
        if a in ("start", "send") and getattr(args, "project", None):
            c.refuse_if_paused(cli.resolve(args, create=False))
        if a == "start":
            if not rest:
                raise cli.UsageError("fm session start needs a message")
            m = start(args.agent, args.cwd, " ".join(rest), args.model, args.arg, args.title)
            return cli.out(args, m, f"{m['id']} started: {m['agent']} in {m['cwd']}")
        if a == "send":
            sid, *text = need(2)
            m = send(sid, " ".join(text))
            return cli.out(args, m, f"{sid}: sent")
        if a == "stop":
            m = stop(need(1)[0])
            return cli.out(args, m, f"{m['id']} stopped")
        if a == "share":  # T-8909: one task's page, private: a term hit refuses (share_page)
            sid = need(1)[0]
            p = cli.resolve(args, create=False)  # -p and the cwd, as every verb
            b = cli.need_brief(p, sid)
            path = share_page(p, b, getattr(args, "share_out", None))
            return cli.out(args, {"v": 1, "id": b.id, "path": path}, path)
        if a == "rm":
            remove(need(1)[0])
            return cli.out(args, {"removed": rest[0]}, f"{rest[0]} removed")
        if a == "tail":
            return tail(need(1)[0], args.from_line, args.follow, args.interval)
        if a == "agents":
            rows = agents()
            return cli.out(args, {"v": 1, "agents": rows}, "\n".join(
                f"{r['agent']:9} {r['version'] or ('installed' if r['installed'] else '-')}" for r in rows))
        if args.follow:  # the desktop app's live list: a new line whenever a session starts, moves or ends
            from sampo import watch
            return watch._follow(lambda: {"v": 1, "sessions": sessions()}, _watch_paths, args.interval)
        rows = sessions()
        return cli.out(args, {"v": 1, "sessions": rows}, "\n".join(
            f"{r['id']}  {r['agent']:8} {r['status']:8} {r['title']}  ({r['cwd']})" for r in rows) or "no sessions")
    except ValueError as e:
        raise cli.UsageError(str(e))


# T-5453, T-5460. Interactive Claude Code is a different owner from a headless 'sampo session' runner.
_REFRESH_ID = re.compile(r"[A-Za-z0-9_-]{1,80}")
_REFRESH_MODEL = "claude-opus-5-6"
_REFRESH_SHOWN = re.compile(  # how a status line names that model: "Opus 5.6", "claude-opus-5-6", "Opus 5.6 (1M context)"
    r"(?:claude[ -])?opus[ -]%s[.-]%s(?: \(.*\))?" % tuple(_REFRESH_MODEL.rsplit("-", 2)[1:]), re.I)
_REFRESH_MAX_S = 300


def _refresh_path(sid, suffix):
    return os.path.join(c.state_dir(), "sessions", sid + "." + suffix)


def record_stop(pl, stopped):
    """A Stop without an explicit empty engine background list withdraws the previous idle proof."""
    from sampo import bus
    sid, pane = pl.get("session_id"), os.environ.get("TMUX_PANE")
    if not isinstance(sid, str) or not _REFRESH_ID.fullmatch(sid):
        return
    rec = {}
    if stopped and pl.get("background_tasks") == [] and (owner := bus.claude_proc()):
        rec = {"owner": owner, "pane": pane, "at": time.time()}
    path = _refresh_path(sid, "stopped")
    if rec or os.path.isfile(path):
        c.write_atomic(path, json.dumps(rec), mode=0o600)


def _refresh_record(sid, suffix):
    try:
        with open(_refresh_path(sid, suffix), encoding="utf8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _installed_update(version):
    """Corroborate the footer against the native install's versioned executable. Never execute a PATH candidate."""
    import shutil
    path = shutil.which("claude")
    if not path:
        return False
    target = os.path.realpath(path)
    latest = os.path.basename(target)
    if os.path.basename(os.path.dirname(target)) != "versions":
        return False
    if not all(isinstance(v, str) and re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,8}){2}", v) for v in (latest, version)):
        return False
    return tuple(map(int, latest.split("."))) > tuple(map(int, version.split(".")))


def _refresh_plan(p, snap):
    from sampo import apiretry, bus, hooks, tmuxpane
    sid, pane = snap["session_id"], snap.get("tmux_pane")
    ts, cwd = c.parse_ts(snap.get("ts")), snap.get("cwd")
    now = time.time()
    if (not tmuxpane.valid(pane) or not ts or not 0 <= now - ts.timestamp() <= _REFRESH_MAX_S
            or not isinstance(cwd, str) or not os.path.isabs(cwd)
            or os.path.realpath(cwd) != os.path.realpath(p.root) or snap.get("project") != p.slug or p.lane):
        return None, "no fresh local project snapshot"
    if c.consent_overridden() or c.panicked() or c.read_meta(p).get("paused") or c.active_brief_fast(p):
        return None, "project paused, active or untrusted"
    owner = f"{bus.host_id()}|{snap.get('claude_pid')}|{snap.get('claude_start')}"
    stop = _refresh_record(sid, "stopped") or {}
    at = stop.get("at")
    turn = hooks._read_gate(p)["drive"].get(sid, {}).get("turn_at")
    if (stop.get("owner") != owner or stop.get("pane") != pane or type(at) not in (int, float)
            or type(turn) not in (int, float) or not 0 < turn <= at or not 0 <= now - at <= _REFRESH_MAX_S):
        return None, "no recent idle Stop from this owner"
    if hooks._running(sid, owner=None) or hooks._tools_ran(sid, at):  # T-14547: a helper's job would be cut off too
        return None, "work started or running"
    if (bus._snapshot(sid) != snap or apiretry._pane_claimed_elsewhere(sid, pane, snap["ts"]) or
            [s for s in bus.live() if s.get("tmux_pane") == pane] != [snap]):
        return None, "pane ownership changed or ambiguous"
    prev = _refresh_record(sid, "refresh")
    if prev is None:
        return None, "unreadable delivery record"
    if prev.get("owner") == owner and prev.get("pane") == pane:
        if (prev.get("state") != "sent" or prev.get("command") == "/restart"
                or str(prev.get("ts") or "") >= snap["ts"]):
            return None, "verify the previous request before continuing"
    else:
        prev = {}
    ready, why = tmuxpane.ready(pane, snap, selected=True)
    if not ready:
        return None, tmuxpane.plain(why)
    screen = tmuxpane.screen(pane)
    if not screen or re.search(r"background|\b[1-9]\d* (?:agents?|tasks?|shells?)\b|enter to confirm", screen, re.I):
        return None, "background work, dialog or unreadable pane"
    if "update installed" in screen.lower():
        if not _installed_update(snap.get("version")):
            return None, "cannot verify a newer installed version"
        line = "/restart"
    elif not _REFRESH_SHOWN.fullmatch(str(snap.get("model"))):
        line = "/model " + _REFRESH_MODEL
    else:
        effort = "xhigh" if os.path.realpath(p.root) == os.path.realpath(c.foreman_home()) else "high"
        line = "/effort " + effort
    if prev.get("command") == line:
        return None, "already sent to this owner, check the result in Claude Code"
    return {"command": line, "owner": owner, "pane": pane, "ts": snap["ts"]}, ""


def refresh(p, sid=None, apply=False):
    """At most one literal command, to one explicitly selected local session. A send isn't proof of application."""
    from sampo import bus, tmuxpane
    if (sid is not None and not _REFRESH_ID.fullmatch(sid)) or (apply and not sid):
        raise ValueError("select exactly one session with --session SID to apply")
    rows = []
    for snap in bus.live():
        name = snap.get("session_id")
        if (snap.get("project") != p.slug or (sid and name != sid) or not isinstance(name, str)
                or not _REFRESH_ID.fullmatch(name)):
            continue
        rec, why = _refresh_plan(p, snap)
        row = {"session": name, "action": "skipped", "why": why}
        rows.append(row)
        if not rec:
            continue
        row["command"] = rec["command"]
        if not apply:
            row["action"] = "preview"
            continue
        lock = c.lock_hold(_refresh_path(name, "refresh.lock"), blocking=False)
        if not lock:
            row["why"] = "refresh busy"
            break
        with lock:
            if _refresh_plan(p, snap)[0] != rec:
                row["why"] = "session changed before delivery"
                break
            path = _refresh_path(name, "refresh")
            # A crash or failed Enter can leave typed text. Never blindly resend an uncertain request.
            previous = _refresh_record(name, "refresh")
            c.write_atomic(path, json.dumps(dict(rec, state="pending")), mode=0o600)
            if bus._snapshot(name) != snap or not tmuxpane.ready(rec["pane"], snap, selected=True)[0]:
                c.write_atomic(path, json.dumps(previous), mode=0o600)
                row["why"] = "owner or input changed"
                break
            if tmuxpane.send(rec["pane"], rec["command"], selected=True):
                c.write_atomic(path, json.dumps(dict(rec, state="sent")), mode=0o600)
                row["action"] = "sent"
            else:
                row["why"] = "delivery uncertain, check the pane"
        break
    return rows


def cmd_sessions(args):
    from sampo import cli
    try:
        rows = refresh(cli.resolve(args, create=False), args.session, args.apply)
    except ValueError as e:
        raise cli.UsageError(str(e))
    cli.out(args, {"sessions": rows}, "\n".join(
        f"{r['session']}  {r['action']}  {r['why'] or r['command']}" for r in rows) or "no matching local sessions")
    return int(args.apply and not any(r["action"] == "sent" for r in rows))
