"""T-10535 (c7 of T-10492): an MCP server is a connector. An `mcp` connector runs one stdio MCP server from its configured
`command` (split into arguments, never run through a shell), lists the server's tools as its actions, and runs one of them
through its kind's call (gateway.call runs that bounded in a child; a direct Connector.call does not). A tool's access is its `access.TOOL` config key (read, act or send); a tool with no key is act, the
safe default. The server gets only PATH, LANG and HOME plus the connector's declared secrets as environment. Each session has
one deadline (`timeout` seconds, default 30) shared by every step: a server that has not answered by then is killed with its
whole process group and the call is refused by name. A call starts its server and stops it again; the tool list is kept for
five minutes."""
import hashlib
import json
import os
import select
import shlex
import signal
import subprocess
import time

from sampo import core, killsafe
from sampo.connectors import registry
from sampo.connectors.registry import Action, ConnectorError

PROTOCOL = "2024-11-05"
DEFAULT_TIMEOUT = 30.0
MAX_TIMEOUT = 600.0
MAX_TOOLS = 200
MAX_LINE = 1_000_000  # bytes of one server line; a longer one stops the server, it is never buffered further
MAX_TEXT = 20_000  # characters of a tool's text kept in the result
CACHE_SECONDS = 300
PASS_ENV = ("PATH", "LANG", "HOME")
_TOOLS = {}  # the connector's config as JSON -> (monotonic time listed, {tool: Action})
FAIL_SECONDS = 60  # T-13960: a server whose listing failed is not started again for this long: its failure is named instead
_FAILED = {}  # the connector's config as JSON -> (monotonic time of the failure, the failure's text)


class _Timeout(ConnectorError):
    """The server did not answer by the session's deadline; the session stops it."""


def forget() -> None:
    """Drop the cached tool lists (tests, or a server whose tools changed)."""
    _TOOLS.clear()
    _FAILED.clear()


def _disk(key: str) -> str:
    """T-14078: the cache file of one config, named by a hash of its key: no config value (a secret, a path) names it."""
    return os.path.join(core.state_dir(), "mcp-tools", hashlib.sha256(key.encode("utf-8")).hexdigest() + ".json")


def _disk_load(key: str):
    """T-14078: the tool list this config's server gave within CACHE_SECONDS, read from disk, so a new process that calls
    a tool starts the server once and not again to list it. None when there is none, or it is stale or unreadable."""
    try:
        with open(_disk(key), encoding="utf-8") as f:
            rec = json.load(f)
        if 0 <= time.time() - float(rec["at"]) < CACHE_SECONDS:
            return [(str(n), tuple(str(p) for p in ps)) for n, ps in rec["tools"]]
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return None


def _disk_save(key: str, listed) -> None:
    """T-14078: keep the listing (tool names and argument names, never the config) for the next process."""
    try:
        os.makedirs(os.path.dirname(_disk(key)), exist_ok=True)
        core.write_atomic(_disk(key), json.dumps({"at": time.time(), "tools": [[n, list(ps)] for n, ps in listed]}),
                          durable=False)
    except OSError:
        pass  # a cache the next listing rebuilds: nothing to report


def _disk_drop(key: str) -> None:
    """T-14078: a server that refuses a tool may have changed its tools: its listing is read again, not kept."""
    _TOOLS.pop(key, None)
    try:
        os.remove(_disk(key))
    except OSError:
        pass


def _timeout(cfg: dict) -> float:
    raw = cfg.get("timeout", DEFAULT_TIMEOUT)
    try:
        t = float(raw)
    except (TypeError, ValueError):
        t = float("nan")
    if not 0 < t <= MAX_TIMEOUT:  # NaN fails this comparison too
        raise ConnectorError(f"an mcp connector's timeout is a number of seconds above 0 and up to {MAX_TIMEOUT:g}, "
                             f"not {registry._shown(raw)}")
    return t


def _argv(cfg: dict) -> list[str]:
    command = cfg.get("command")
    if not isinstance(command, str) or not command.strip():
        raise ConnectorError("an mcp connector needs a command: the program and arguments that start its server")
    try:
        argv = shlex.split(command)
    except ValueError:
        raise ConnectorError("an mcp connector's command doesn't split into arguments (check its quotes)") from None
    if not argv:
        raise ConnectorError("an mcp connector needs a command: the program and arguments that start its server")
    return argv


class _Session:
    """One server process with one deadline. Leaving the block, however it ends, kills the server's whole process group and
    reaps the server, so no call leaves a server or a child of one running. A child that starts its own session (setsid)
    leaves that group and is not reached by this kill."""

    def __init__(self, cfg: dict, env: dict, timeout: float, cwd: str | None = None):
        argv = _argv(cfg)
        child_env = {k: os.environ[k] for k in PASS_ENV if k in os.environ}
        child_env.update(env)
        try:
            self.proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                         env=child_env, start_new_session=True, cwd=cwd)
        except OSError:  # the program's name is the only part of the command a refusal shows
            raise ConnectorError(f"the MCP server command {argv[0]!r} can't start (is it installed?)") from None
        self.timeout = timeout
        self.deadline = time.monotonic() + timeout
        self.buf = b""
        self.last_id = 0

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.stop()
        return False

    def stop(self):
        try:  # before the reap: the leader is still unreaped, so its process group id cannot be reused
            killsafe.killpg(self.proc.pid, signal.SIGKILL)  # the one kill guard: only a group this process started
        except OSError:  # the group is already gone
            pass
        self.proc.wait()
        for f in (self.proc.stdin, self.proc.stdout):
            try:
                f.close()
            except OSError:
                pass

    def handshake(self):
        self.request("initialize", {"protocolVersion": PROTOCOL, "capabilities": {},
                                    "clientInfo": {"name": "sampo", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def request(self, method, params):
        self.last_id += 1
        rid = self.last_id
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        while True:
            msg = self.recv()
            if msg.get("id") != rid or ("result" not in msg and "error" not in msg):
                continue  # a notification or a stale reply
            if "error" in msg:
                err = msg["error"]
                detail = err.get("message") if isinstance(err, dict) else err
                raise ConnectorError(f"the MCP server refused {method}: {str(detail)[:200]}")
            if not isinstance(msg.get("result"), dict):
                raise ConnectorError(f"the MCP server answered {method} without a result object")
            return msg["result"]

    def send(self, obj):
        """Write one request line within the deadline: a server that stops reading its input (a full pipe) is stopped at
        the timeout, not waited on forever."""
        data = memoryview((json.dumps(obj) + "\n").encode("utf-8"))
        fd = self.proc.stdin.fileno()
        try:
            os.set_blocking(fd, False)
            while data:
                left = self.deadline - time.monotonic()
                if left <= 0 or not select.select([], [fd], [], left)[1]:
                    raise _Timeout(f"timed out: the MCP server did not read its input within {self.timeout:g}s, "
                                   "so it was stopped")
                try:
                    data = data[os.write(fd, data):]
                except BlockingIOError:
                    continue
        except OSError:  # the server exited and its input pipe is closed
            raise ConnectorError("the MCP server closed its input before the call finished") from None

    def recv(self):
        fd = self.proc.stdout.fileno()
        while True:
            nl = self.buf.find(b"\n")
            if nl >= 0:
                line, self.buf = self.buf[:nl], self.buf[nl + 1:]
                try:
                    msg = json.loads(line.decode("utf-8"))  # a line that is not JSON (a log line) is skipped
                except ValueError:
                    continue
                if isinstance(msg, dict):
                    return msg
                continue
            left = self.deadline - time.monotonic()
            if left <= 0 or not select.select([fd], [], [], left)[0]:
                raise _Timeout(f"timed out: the MCP server did not answer within {self.timeout:g}s, so it was stopped")
            chunk = os.read(fd, 65536)
            if not chunk:
                raise ConnectorError("the MCP server exited before it answered")
            self.buf += chunk
            if len(self.buf) > MAX_LINE:
                raise ConnectorError(f"the MCP server sent a line over {MAX_LINE} bytes, so it was stopped")


def _listed(cfg: dict, env: dict, timeout: float) -> list[tuple[str, tuple]]:
    """(name, params) for each tool the server lists whose name is a plain action name; the others can't be called."""
    with _Session(cfg, env, timeout) as s:
        s.handshake()
        res = s.request("tools/list", {})
    tools = res.get("tools")
    if not isinstance(tools, list):
        raise ConnectorError("the MCP server listed its tools without a list")
    out = []
    for t in tools[:MAX_TOOLS]:
        name = t.get("name") if isinstance(t, dict) else None
        if not isinstance(name, str) or not registry.NAME.fullmatch(name):
            continue
        schema = t.get("inputSchema")
        props = schema.get("properties") if isinstance(schema, dict) else None
        params = tuple(sorted(k for k in props if isinstance(k, str))) if isinstance(props, dict) else ()
        out.append((name, params))
    return out


class Mcp(registry.Kind):
    """An MCP server over stdio. Its actions are its tools, listed per connector and classed by its config."""
    name = "mcp"
    actions = {}
    dynamic = True

    def declared_action(self, cfg, action):
        if registry.NAME.fullmatch(action):
            return Action(str(cfg.get(f"access.{action}", "act")))
        return None

    def actions_for(self, cfg: dict, env: dict) -> dict[str, Action]:
        key = json.dumps(cfg, sort_keys=True, default=str)
        hit = _TOOLS.get(key)
        if hit is not None and time.monotonic() - hit[0] < CACHE_SECONDS:
            return dict(hit[1])
        listed = _disk_load(key)  # T-14078: a listing another process made within the window: the server is not started
        if listed is None:
            failed = _FAILED.get(key)
            if failed is not None and time.monotonic() - failed[0] < FAIL_SECONDS:
                raise ConnectorError(failed[1])  # T-13960: the same failure, named, without starting the server again
            try:
                listed = _listed(cfg, env, _timeout(cfg))
            except ConnectorError as e:
                _FAILED[key] = (time.monotonic(), str(e))
                raise
            _FAILED.pop(key, None)
            _disk_save(key, listed)
        acts = {name: Action(self.declared_action(cfg, name).access, params) for name, params in listed}
        _TOOLS[key] = (time.monotonic(), acts)
        return dict(acts)

    def call(self, action: str, args: dict, cfg: dict, env: dict) -> dict:
        key = json.dumps(cfg, sort_keys=True, default=str)
        with _Session(cfg, env, _timeout(cfg)) as s:
            s.handshake()
            try:
                res = s.request("tools/call", {"name": action, "arguments": dict(args)})
            except ConnectorError:
                _disk_drop(key)  # T-14078: the server refused the call, so its kept listing is no longer trusted
                raise
        content = res.get("content") if isinstance(res.get("content"), list) else []
        texts = [b["text"] for b in content if isinstance(b, dict) and b.get("type") == "text"
                 and isinstance(b.get("text"), str)]
        return {"ok": not bool(res.get("isError")), "tool": action, "text": "\n".join(texts)[:MAX_TEXT]}


registry.register(Mcp())
