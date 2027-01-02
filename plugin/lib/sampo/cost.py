"""fm cost / fm usage (T-0064, T-0056): where the tokens went — per session, per task and per tool — read from Claude
Code's own transcripts, and which Sampo skills, playbooks and commands actually get used. Read-only; stdlib only."""
import bisect
import collections
import contextlib
import datetime
import hashlib
import itertools
import json
import math
import os
import re
import stat
import time

from sampo import core as c

WEIGHTS = {"input_tokens": 1, "cache_creation_input_tokens": 1.25, "cache_read_input_tokens": 0.1, "output_tokens": 5}
WRITE_1H = 2.0  # T-1820: a 1 h cache write costs 2× base input; WEIGHTS' 1.25 is the 5 min cache's price
SHORT = {"input_tokens": "input", "cache_creation_input_tokens": "cache writes", "cache_read_input_tokens":
         "cache reads", "output_tokens": "output"}


IMAGE_CHARS = 6400  # ponytail: an image is at most ~1,600 tokens (≈4 chars each); read its size if that matters


def _size(content):
    """A tool result's context cost in characters: an image its token cost, not its base64 length (T-0194)."""
    if isinstance(content, list):
        return sum(IMAGE_CHARS if isinstance(x, dict) and x.get("type") == "image" else len(json.dumps(x))
                   for x in content)
    return len(json.dumps(content))


def transcripts_dir(root):
    """Claude Code keeps a project's transcripts under ~/.claude/projects/<its path, non-alphanumerics as '-'>."""
    base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    return os.path.join(base, "projects", re.sub(r"[^A-Za-z0-9]", "-", root))


def project_folders(p):
    """T-3921 review (T-3938), moved here by T-5950 so repeats and the per-lane report share it: a project's sessions run
    in its worktrees and lanes, each with its own transcript folder (`<root>--claude-worktrees-…`, `<root>-lanes-…`), so a
    walk reads the main checkout's family of folders."""
    base = transcripts_dir(c.main_worktree(p.root) or p.root)
    parent, name = os.path.split(base)
    # The lane must carry a task id. A sibling named <name>-lanes-tool is a different project.
    lane = re.compile(re.escape(name) + r"-lanes-T-\d+(?:-.*)?")
    try:
        with os.scandir(parent) as entries:
            return sorted(e.path for e in entries
                          if (e.name == name or e.name.startswith(name + "--claude-worktrees-") or lane.fullmatch(e.name))
                          and e.is_dir(follow_symlinks=False))
    except OSError:
        return [] if os.path.islink(base) else [base]


def project_sessions(p, sid=None):
    """T-10268. Top-level Claude session files in this checkout family, newest copy per ID.
    Skip links and subagent trees. A supplied session ID is one filename component."""
    found = {}
    if sid is not None and (not isinstance(sid, str) or not sid or sid.startswith(".") or "\0" in sid
                            or os.path.basename(sid) != sid):
        return found

    def keep(key, path, info):
        if stat.S_ISREG(info.st_mode) and (key not in found or info.st_mtime_ns > found[key][1].st_mtime_ns):
            found[key] = path, info

    for folder in project_folders(p):
        try:
            if sid is not None:
                path = os.path.join(folder, sid + ".jsonl")
                keep(sid, path, os.stat(path, follow_symlinks=False))
                continue
            with os.scandir(folder) as entries:
                for entry in entries:
                    name = entry.name
                    if name.startswith(".") or not name.endswith(".jsonl"):
                        continue
                    try:
                        keep(name[:-6], entry.path, entry.stat(follow_symlinks=False))
                    except OSError:
                        continue
        except OSError:
            continue
    return found


def _live(folders):
    """T-3938: the folders of a project that exist (a worktree or lane that was never run has none)."""
    return [f for f in folders if os.path.isdir(f)]


def _where(folder):
    """A folder, or the folders of a project, as text for a message (a control character in a folder name shows as ?)."""
    return re.sub(r"[\x00-\x1f\x7f]", "?", ", ".join([folder] if isinstance(folder, str) else folder))


def _since(days):
    return (c.clock() - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")


def _counter(value):
    """T-14762: absent is zero. Malformed counts have no price, even when falsey."""
    if value is None:
        return 0
    if isinstance(value, str) and len(value) <= 16 and value.isdecimal():
        value = int(value)
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return value if type(value) is int and 0 <= value < 2**53 else None


def one_hour(u):
    """The one-hour subset of a usage row's cache writes, or None for an invalid subset."""
    cc = u.get("cache_creation")
    if cc is None:
        return 0
    if not isinstance(cc, dict):
        return None
    hours = _counter(cc.get("ephemeral_1h_input_tokens"))
    writes = _counter(u.get("cache_creation_input_tokens"))
    return hours if hours is not None and writes is not None and hours <= writes else None


def weighted(u):
    """Estimate from known counts only. The all-in bill rejects incomplete rows in _lane_tokens."""
    return (sum((_counter(u.get(k)) or 0) * w for k, w in WEIGHTS.items())
            + (one_hour(u) or 0) * (WRITE_1H - WEIGHTS["cache_creation_input_tokens"]))


def _human(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else f"{n:.0f}"


_TS = re.compile(r'"timestamp":\s*"([^"]{19})')
BLOB = '{"type":"api-request-blob"'  # T-3521: a request's body, with no top-level timestamp: no reader here uses one
_BLOB = BLOB  # the old name (T-5973 made it public for targets.py)


def mtime(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


_mtime = mtime  # the old name (T-5973)


class Foreign(str):
    """T-10615: another harness's session store, read as the transcript readers read Claude Code's transcripts. The
    value is the folder to read; `harness` names its adapter; `roots` are the project's checkout and lanes folder."""
    harness = ""
    roots = ()


def _home(var, default):
    return os.environ.get(var) or os.path.expanduser(default)


def _children(d):
    try:
        return [os.path.join(d, n) for n in sorted(os.listdir(d))]
    except OSError:
        return []


def _under(path, roots):
    return any(path == r or path.startswith(r + os.sep) for r in roots)


def foreign_stores(root):
    """T-10615: the session stores of Codex, Gemini CLI and opencode that exist, for this project's checkout and its
    lanes and worktrees. CODEX_HOME, GEMINI_CLI_HOME and XDG_DATA_HOME override the defaults. Codex keeps every
    project's rollouts in one folder (each names its cwd); Gemini one folder per project, named by the sha256 of its
    path; opencode one folder per store, each session naming its directory."""
    main = os.path.realpath(c.main_worktree(root) or root)
    roots = (main, main + ".lanes")
    out = []

    def add(harness, folder):
        s = Foreign(folder)
        s.harness, s.roots = harness, roots
        out.append(s)

    codex = os.path.join(_home("CODEX_HOME", "~/.codex"), "sessions")
    if os.path.isdir(codex):
        add("codex", codex)
    paths = [main] + _children(main + ".lanes") + _children(os.path.join(main, ".claude", "worktrees"))
    gemini = os.path.join(_home("GEMINI_CLI_HOME", "~/.gemini"), "tmp")
    for p in paths:
        chats = os.path.join(gemini, hashlib.sha256(p.encode()).hexdigest(), "chats")
        if os.path.isdir(chats):
            add("gemini", chats)
    oc = os.path.join(_home("XDG_DATA_HOME", "~/.local/share"), "opencode", "storage")
    if os.path.isdir(oc):
        add("opencode", oc)
    return out


def project_sources(p):
    """T-10615: a project's Claude Code folders and the other harnesses' stores, for the transcript readers."""
    return project_folders(p) + foreign_stores(p.root)


def _json_obj(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            o = json.load(f)
    except (OSError, ValueError):
        return None
    return o if isinstance(o, dict) else None


def _walk(folder, ext, cut):
    """The files under a folder with the extension, written since the cutoff (a file older is never opened)."""
    for d, _, ns in os.walk(folder):
        for n in sorted(ns):
            path = os.path.join(d, n)
            if n.endswith(ext) and mtime(path) >= cut:
                yield path


def _names(folder, ext):
    try:
        return [os.path.join(folder, n) for n in sorted(os.listdir(folder)) if n.endswith(ext)]
    except OSError:
        return []


def _flat(x):
    """Text of a message's content: a string, or the text of its text parts."""
    if isinstance(x, str):
        return x
    if isinstance(x, list):
        return "".join(str(b.get("text") or "") for b in x if isinstance(b, dict))
    return ""


def _num(x):
    """T-10615: a token count from a transcript: a number, else 0 (a string or a bool never reaches arithmetic)."""
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else 0


def _iso_ms(*candidates):
    """Use the first valid timestamp, including when an earlier clock is numeric but out of range. None when no candidate
    is valid: a corrupt time is unknown, never the epoch (T-14105), so the reader skips or labels it."""
    for candidate in candidates:
        if candidate is None or isinstance(candidate, bool):
            continue
        try:
            seconds = float(candidate) / 1000
            if seconds > 0 and math.isfinite(seconds):
                return datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        except (TypeError, ValueError, OverflowError, OSError):
            continue
    return None


def _assistant(ts, sid, mid, usage, content):
    return {"type": "assistant", "timestamp": ts, "sessionId": sid,
            "message": {"id": mid, "usage": usage, "content": content}}


def _user(ts, sid, content):
    return {"type": "user", "timestamp": ts, "sessionId": sid, "message": {"content": content}}


def _result(ts, sid, call, text):
    return _user(ts, sid, [{"type": "tool_result", "tool_use_id": call, "content": text}])


def _codex_meter(info):
    """A complete, consistent cumulative snapshot. Per-call counts alone cannot identify a refresh."""
    total = info.get("total_token_usage")
    if not isinstance(total, dict):
        return None
    keys = ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")
    stamp = tuple(total.get(k) for k in keys)
    if any(type(x) is not int or x < 0 for x in stamp):
        return None
    inputs, cached, outputs, tokens = stamp
    return stamp if cached <= inputs and tokens and inputs + outputs == tokens else None


def _codex_entries(store, cut):
    """A rollout: session_meta names the cwd and id; each token_count event carries one call's usage, and the
    function calls and messages before it are that reply's content (cached input is a part of input_tokens)."""
    for path in _walk(store, ".jsonl", cut):
        # Keep the checked stream open. A capped consumer can stop at its first
        # match and only the current reply needs to stay in memory.
        with contextlib.suppress(OSError), open(path, encoding="utf-8", errors="replace") as f:
            try:
                meta = json.loads(f.readline()).get("payload")
            except (ValueError, AttributeError):
                continue
            if not isinstance(meta, dict) or not _under(str(meta.get("cwd") or ""), store.roots):
                continue
            sid, pend, n, ts = str(meta.get("id") or os.path.basename(path)), [], 0, ""
            previous = None
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(r, dict):
                    continue
                ts = str(r.get("timestamp") or ts)
                pl = r.get("payload") if isinstance(r.get("payload"), dict) else {}
                if r.get("type") == "response_item":
                    t = pl.get("type")
                    if t == "function_call":
                        args = pl.get("arguments")
                        try:
                            inp = json.loads(args) if isinstance(args, str) else (args or {})
                        except ValueError:
                            inp = {"raw": str(args)[:200]}
                        pend.append({"type": "tool_use", "id": pl.get("call_id"), "name": pl.get("name"), "input": inp})
                    elif t == "custom_tool_call":
                        # T-14080 (T-12474): a real rollout of 2026-12 records nine calls in ten this way: its input is
                        # plain text (a script), never JSON arguments. Unread, those calls and their output cost nothing
                        pend.append({"type": "tool_use", "id": pl.get("call_id"), "name": pl.get("name"),
                                     "input": {"input": str(pl.get("input") or "")}})
                    elif t in ("function_call_output", "custom_tool_call_output"):
                        got = pl.get("output")
                        yield path, _result(ts, sid, pl.get("call_id"), _flat(got) if isinstance(got, list) else str(got or ""))
                    elif t == "message":
                        if pl.get("role") == "user":
                            yield path, _user(ts, sid, _flat(pl.get("content")))
                        elif _flat(pl.get("content")):
                            pend.append({"type": "text", "text": _flat(pl.get("content"))})
                elif r.get("type") == "event_msg" and pl.get("type") == "token_count":
                    info = pl.get("info") if isinstance(pl.get("info"), dict) else {}
                    last = info.get("last_token_usage")
                    if isinstance(last, dict):  # T-10615: a corrupt field counts as 0, never aborts the scan
                        meter = _codex_meter(info)
                        if meter is not None and meter == previous:
                            continue  # a refresh can arrive between a tool call and its actual usage
                        previous = meter
                        n += 1
                        cached = _num(last.get("cached_input_tokens"))
                        usage = {"input_tokens": max(_num(last.get("input_tokens")) - cached, 0),
                                 "cache_read_input_tokens": cached, "output_tokens": _num(last.get("output_tokens"))}
                        yield path, _assistant(ts, sid, f"{sid}:{n}", usage, pend)
                        pend = []
            if pend:  # a turn cut short retains its calls without inventing usage
                yield path, _assistant(ts, sid, f"{sid}:tail", {}, pend)


def _gemini_entries(store, cut):
    """A chat file: messages, each user or gemini (its tokens, tool calls and their results)."""
    for path in _walk(store, ".json", cut):
        d = _json_obj(path)
        if not d:
            continue
        sid = str(d.get("sessionId") or os.path.basename(path))
        for m in d.get("messages") or []:
            if not isinstance(m, dict):
                continue
            ts = str(m.get("timestamp") or "")
            if m.get("type") == "user":
                yield path, _user(ts, sid, _flat(m.get("content")))
                continue
            if m.get("type") != "gemini":
                continue
            tk = m.get("tokens") if isinstance(m.get("tokens"), dict) else {}
            cached = _num(tk.get("cached"))
            usage = {"input_tokens": max(_num(tk.get("input")) - cached, 0), "cache_read_input_tokens": cached,
                     "output_tokens": _num(tk.get("output"))}
            calls = [x for x in m.get("toolCalls") or [] if isinstance(x, dict)]
            content = [{"type": "text", "text": _flat(m.get("content"))}] if _flat(m.get("content")) else []
            content += [{"type": "tool_use", "id": x.get("id"), "name": x.get("name"), "input": x.get("args") or {}}
                        for x in calls]
            yield path, _assistant(ts, sid, str(m.get("id") or ts), usage, content)
            for x in calls:
                if x.get("result") is not None:
                    yield path, _result(ts, sid, x.get("id"), json.dumps(x.get("result"))[:20000])


def _opencode_entries(store, cut):
    """storage/session/<project>/<id>.json names its directory; its messages are storage/message/<id>/*.json, each
    assistant message with its tokens, and its parts are storage/part/<message>/*.json (tool calls with their state)."""
    for sp in _walk(os.path.join(store, "session"), ".json", 0):
        s = _json_obj(sp)
        if not s or not _under(str(s.get("directory") or ""), store.roots):
            continue
        sid = str(s.get("id") or os.path.basename(sp)[:-5])
        for mp in _names(os.path.join(store, "message", sid), ".json"):
            m = _json_obj(mp)
            if not m:
                continue
            tm = m.get("time") if isinstance(m.get("time"), dict) else {}
            # T-12862: a long-lived session can have a recent reply even when its start predates the cutoff.
            st = s.get("time") if isinstance(s.get("time"), dict) else {}
            ts = _iso_ms(tm.get("created"), st.get("updated"), st.get("created"))
            if ts is None:  # T-14105: no valid time for this reply: it is left out, not dated 1970
                continue
            mid = str(m.get("id") or os.path.basename(mp)[:-5])
            parts = [_json_obj(x) or {} for x in _names(os.path.join(store, "part", mid), ".json")]
            if m.get("role") != "assistant":
                yield mp, _user(ts, sid, "".join(str(x.get("text") or "") for x in parts if x.get("type") == "text"))
                continue
            tk = m.get("tokens") if isinstance(m.get("tokens"), dict) else {}
            cache = tk.get("cache") if isinstance(tk.get("cache"), dict) else {}
            usage = {"input_tokens": _count(tk.get("input")), "output_tokens": _count(tk.get("output")),
                     "cache_read_input_tokens": _count(cache.get("read")),
                     "cache_creation_input_tokens": _count(cache.get("write"))}
            content, results = [], []
            for x in parts:
                if x.get("type") == "tool":
                    st = x.get("state") if isinstance(x.get("state"), dict) else {}
                    content.append({"type": "tool_use", "id": x.get("callID"), "name": x.get("tool"),
                                    "input": st.get("input") or {}})
                    if st.get("status") in ("completed", "error"):
                        results.append(_result(ts, sid, x.get("callID"), str(st.get("output") or st.get("error") or "")))
                elif x.get("type") == "text" and x.get("text"):
                    content.append({"type": "text", "text": str(x.get("text"))})
            yield mp, _assistant(ts, sid, mid, usage, content)
            for r in results:
                yield mp, r


_STORE_ENTRIES = {"codex": _codex_entries, "gemini": _gemini_entries, "opencode": _opencode_entries}


def _entries(folder, since, need=None, newest=False, context=False, skip_subagents=False, lead_context=False):
    """(file path, entry) for each transcript line on or after the cutoff. T-1116: a file not written since the
    cutoff is skipped unopened, and a line is parsed only when one of its timestamps reaches the cutoff (the newest
    counts: a nested older one can't hide the entry's own). T-3193: `need`, a substring a wanted line always holds,
    skips the rest before any regex or parse. T-3521: request blobs are skipped unparsed, and the line's last stamp (the
    entry's own) is read first: only when it is older are all of them searched. T-3921: newest, the files newest first
    (a reader that stops early keeps the latest). T-4825: context, every line of a file written since the cutoff (a
    reader that needs what the older lines left in context). T-7353: skip_subagents, the walk does not enter a
    `subagents` folder at all (a reader of the lead's own replies needs none of its files: never listed, opened or parsed)."""
    cutoff = since[:19]
    try:
        cut = datetime.datetime.strptime(since[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc).timestamp()
    except ValueError:
        cut = 0
    roots = [folder] if isinstance(folder, str) else folder  # T-3921: a project's worktrees and lanes, one list
    paths, stores = [], []
    for root in roots:
        if isinstance(root, Foreign):  # T-10615: another harness's store, its records read after the files below
            stores.append(root)
            continue
        for d, dirs, ns in os.walk(root):
            if skip_subagents:
                dirs[:] = [x for x in dirs if x != "subagents"]  # T-7353: pruned before the walk descends into it
            dirs.sort()
            paths.extend(os.path.join(d, n) for n in sorted(ns) if n.endswith(".jsonl"))
    if newest:
        paths.sort(key=mtime, reverse=True)
    for path in paths:
        try:
            info = os.stat(path, follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode) or info.st_mtime < cut:
                continue
            with open(path, encoding="utf-8", errors="replace") as f:
                for line in f:
                    if need and need not in line or line.startswith(BLOB):
                        continue
                    # T-6309. A user message can pair a tool result with a new request.
                    # Leave possible text blocks to _read_shape, which checks their depth.
                    if lead_context and '"assistant"' not in line:
                        if '"user"' not in line or ('"tool_result"' in line and '"tool_use_id"' in line and '"text"' not in line):
                            continue
                    last = _TS.match(line, max(line.rfind('"timestamp":'), 0))
                    if not context and not (last and last.group(1) >= cutoff):
                        stamps = _TS.findall(line)
                        if stamps and max(stamps) < cutoff:
                            continue
                    try:
                        e = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(e, dict):
                        yield path, e
        except OSError:
            continue
    for store in stores:  # T-10615: Codex, Gemini CLI and opencode records, as Claude Code's entries of the same shape
        for path, e in _STORE_ENTRIES[store.harness](store, cut):
            if not context and str(e.get("timestamp") or "")[:19] < cutoff:
                continue
            # The adapters already decoded these records. Match the two hot
            # fields directly instead of encoding tool output to search its text.
            if need == '"usage"':
                if "usage" not in e["message"]:
                    continue
            elif need == '"tool_use"':
                if e["type"] != "assistant" or not any(x.get("type") == "tool_use" for x in e["message"]["content"]):
                    continue
            elif need and need not in json.dumps(e):
                continue
            yield path, e


_TWO_WORD = ("task", "bench", "lib", "lane")  # verbs whose subcommand names the cost


def _fm_verb(cmd):
    """T-1276: the fm verb of a Bash command made of fm calls alone ("task show"; a cd, a redirect and a trailing tail,
    head or grep allowed), else None: 'fm task log … && python3 -m unittest' is a test run's output, not Sampo's.
    ponytail: split on && || ; outside quotes too, so a quoted ';' undercounts a command, never overcounts."""
    verb = None
    for seg in re.split(r"\s*(?:&&|\|\||;)\s*", cmd.strip()):
        if re.fullmatch(r"cd \S+", seg):
            continue
        seg = re.sub(r"\s*(?:2>&1\s*)?\|\s*(?:tail|head|grep)\b[^|]*$", "", seg)
        m = re.match(r"(?:fm|sampo)\s+(?:quiet\s+(?:--\S+\s+\S+\s+)*--\s+(?:(?:fm|sampo)\s+)?)?([\w-]+)(?:\s+([\w-]+))?", seg)
        if not m or "|" in seg:
            return None
        verb = verb or m[1] + (f" {m[2]}" if m[1] in _TWO_WORD and m[2] else "")
    return verb
_FM_NOTE = re.compile(r"\b(?:Foreman|Sampo|Ward|Smith|Rune|Louhi)\b|^Ambient tests:")  # how every note of the hooks opens (Foreman: older transcripts)
_STYLE_NOTE = " output style is active. Remember to follow the specific guidelines for this style."


def _share(a, share):
    """T-1257: add a transcript attachment's characters to share["all"], and Sampo's part of them to its source."""
    def add(source, n, ours):
        share["all"] += n
        if ours:
            share[source] += n
    t = a.get("type")
    if t in ("hook_additional_context", "hook_system_message", "hook_blocking_error"):
        body = a.get("content") or a.get("blockingError") or ""
        body = "\n".join(map(str, body)) if isinstance(body, list) else str(body)
        add("hook notes", len(body), bool(_FM_NOTE.search(body[:80])))
    elif t in ("skill_listing", "agent_listing_delta"):
        rows = str(a.get("content") or "").splitlines() if t == "skill_listing" else a.get("addedLines") or []
        for row in map(str, rows):
            add("skill listing" if t == "skill_listing" else "agent listing", len(row) + 1, row.startswith(tuple("- " + n for n in c.ns_names(""))))
    elif t == "output_style_instructions":
        style = a.get("style") if isinstance(a.get("style"), dict) else {}
        add("output style", len(str(style.get("prompt") or "")), str(style.get("name")).startswith(c.ns_names("")))
    elif t == "output_style":  # the reminder Claude Code renders each turn around the style's name
        add("output style", len(str(a.get("style"))) + len(_STYLE_NOTE), str(a.get("style")).startswith(c.ns_names("")))
    elif t == "instructions":
        for f in a.get("files") or []:
            add("rules", len(str(f.get("content") or "")), str(f.get("path") or "").endswith(tuple("rules/" + n for n in c.RULES_NAMES)))  # T-5048: the link's path or the file's
    else:  # ponytail: any other attachment counts by its JSON size, a rough measure of what it adds
        share["all"] += len(json.dumps(a))


BIG_RESULT = 6000  # T-4704: a tool result over this many characters is counted apart
_LABEL = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,31}")
_HOOK_ATTACHMENTS = ("hook_additional_context", "hook_system_message", "hook_blocking_error")


def _iso_week(ts, memo={}):
    """T-4704: "2026-W46" for a transcript stamp, None for one that is no date (memoised per day)."""
    day = ts[:10]
    if day not in memo:
        try:
            y, w, _ = datetime.date.fromisoformat(day).isocalendar()
            memo[day] = f"{y}-W{w:02d}"
        except ValueError:
            memo[day] = None
    return memo[day]


def _label(name):
    """A tool or attachment name as a source row: MCP tools fold to one row, and a name that is not a plain word (a
    transcript could carry anything) shows as "other", so the section prints no transcript text."""
    name = str(name or "")
    if name.startswith("mcp__"):
        return "MCP"
    return name if _LABEL.fullmatch(name) else "other"


def _entering_blocks(x, week, seen, role):
    """T-4704: add one content block's characters to a week's Counter by source (reply text, tool-call input, a
    reminder against the user's own text; a tool result is added by scan, which sizes it once)."""
    t = x.get("type")
    if t == "tool_use":
        if x.get("id") not in seen:  # a reply split over lines may repeat a block
            seen.add(x.get("id"))
            week["tool-call inputs"] += len(json.dumps(x.get("input") or {}))
    elif t == "text":
        text = str(x.get("text") or "")
        week["reply text" if role == "assistant" else "reminders" if text.lstrip().startswith(
            "<system-reminder>") else "user text"] += len(text)


TRIGGERS = ("user", "tool result", "agent finished", "agent waiting", "shell finished", "monitor event",
            "other notification", "stop hook", "compaction", "other")  # T-4815: what started a turn, most specific first
# a gap holding several (a person typing while a tool ran) takes the first of these
_RANK = ("user", "compaction", "stop hook", "agent waiting", "monitor event", "shell finished", "agent finished",
         "other notification", "tool result", "other")
AVOIDABLE = ("agent waiting", "monitor event", "stop hook", "other notification")  # turns nobody asked for
_WAITING = re.compile(r"\bis waiting\b.{0,80}\bbackground\b", re.S)  # the harness's own words for an agent that ended its turn on its own background work: the one place no field says it
_SUMMARY = re.compile(r"<summary>(.{0,400}?)</summary>", re.S)


def _notification(text):
    """T-4815: a background-task notification's kind from the wrapper's own tags (event: a monitor's; usage or
    subagent_tokens: an agent's; output-file: a shell command's). An agent that only says it is waiting on its own
    background work is told apart by the harness's summary words (_WAITING), the one text match here."""
    if not isinstance(text, str):
        return "other notification"
    ev = text.find("<event>")
    agent = [i for i in map(text.find, ("<result>", "<subagent_tokens>", "<usage>")) if i >= 0]
    if ev >= 0 and not (agent and min(agent) < ev):  # the wrapper's own tag comes first: an agent's result may quote one
        return "monitor event"
    if agent:
        m = _SUMMARY.search(text)
        return "agent waiting" if m and _WAITING.search(m.group(1)) else "agent finished"
    return "shell finished" if "<output-file>" in text else "other notification"


def trigger_of(e):
    """T-4815: what one transcript record contributes toward starting the next reply (None: nothing), from its type and
    fields: a user line's origin (human, task-notification) and tool_result blocks, a Stop-event hook_blocking_error
    attachment (its meta user line is the continuation), a compact boundary. No message text is read but a
    notification's wrapper (see _notification)."""
    t = e.get("type")
    if t == "user":
        m, o = e.get("message"), e.get("origin")
        content = m.get("content") if isinstance(m, dict) else None
        kind = o.get("kind") if isinstance(o, dict) else None
        if e.get("isCompactSummary"):
            return "compaction"
        if kind == "task-notification":
            return _notification(content)
        if kind == "human":
            return "user"
        if e.get("isMeta"):
            return "other"
        if isinstance(content, list):
            types = {x.get("type") for x in content if isinstance(x, dict)}
            return "tool result" if "tool_result" in types else "user" if types & {"text", "image"} else "other"
        return "user" if isinstance(content, str) else "other"
    if t == "attachment":
        a = e.get("attachment")
        if isinstance(a, dict) and a.get("type") == "hook_blocking_error" and a.get("hookEvent") == "Stop":
            return "stop hook"
    elif t == "system" and e.get("subtype") == "compact_boundary":
        return "compaction"
    return None


def trigger_rows(msgs):
    """T-4815: {kind: {"turns", "cache_read"}} over scan(kinds=True)'s messages, most re-read first."""
    rows = {}
    for _, _, u, kind in msgs:
        r = rows.setdefault(kind, {"turns": 0, "cache_read": 0})
        r["turns"] += 1
        r["cache_read"] += u.get("cache_read_input_tokens") or 0
    return dict(sorted(rows.items(), key=lambda kv: -kv[1]["cache_read"]))


def _reply_key(path, ts, message):
    """T-7661: one ID across resumed files. Legacy blocks may only share a timestamp in the same file."""
    mid = message.get("id") if isinstance(message, dict) else None
    return mid if type(mid) in (str, int) and mid else (path, ts)


def scan(folder, since, share=None, sidechains=True, entries=None, ctx=None, kinds=False):
    """(assistant messages [(ts, session, usage)], tool result chars by tool name) since the cutoff. A message's usage
    repeats on each of its content blocks: counted once per message id. A `share` Counter gets what entered the
    context: "all", and Sampo's part by source (T-1257). A subagent's replies carry its parent's session id:
    `sidechains=False` leaves them out (T-1797). `entries`: _entries already read (T-3521: fm cost reads once).
    T-4704: a `ctx` dict gets, per ISO week, a Counter of the characters that entered by source (same pass).
    T-4815: `kinds` adds a fourth item to each message, what started its turn (TRIGGERS), read in the same pass from
    the records between it and the previous reply of the same file."""
    msgs, tools, names, fm_ids, seen = {}, collections.Counter(), {}, {}, set()
    started, gap, gap_path = {}, set(), None
    for path, e in _entries(folder, since) if entries is None else entries:
        if not sidechains and f"{os.sep}subagents{os.sep}" in path:
            continue
        n = os.path.basename(path)
        ts = str(e.get("timestamp") or "")
        if kinds and ts[:19] >= since:
            if path != gap_path:
                gap, gap_path = set(), path  # a new file: the records of the last one started nothing here
            if e.get("type") == "assistant":
                key = _reply_key(path, ts, e.get("message"))
                if key not in started:  # a reply split over lines: the first line took the gap
                    started[key] = next((k for k in _RANK if k in gap), "other")
                    gap = set()
            elif (k := trigger_of(e)):
                gap.add(k)
        week = None
        if ctx is not None and ts[:19] >= since and (week := _iso_week(ts)):
            week = ctx.setdefault(week, collections.Counter())
            if isinstance(e.get("attachment"), dict) and (visible := _model_attachment(e["attachment"])):
                source, size = visible
                week[source] += size
        if share is not None and isinstance(e.get("attachment"), dict) and ts[:19] >= since:
            _share(e["attachment"], share)
        m = e.get("message")
        if not isinstance(m, dict) or ts[:19] < since:
            continue
        if week is not None and isinstance(m.get("content"), str):  # a typed prompt arrives as a plain string
            week["reply text" if e.get("type") == "assistant" else "reminders" if m["content"].lstrip().startswith(
                "<system-reminder>") else "user text"] += len(m["content"])
        content = m.get("content") if isinstance(m.get("content"), list) else []
        for x in content:
            if not isinstance(x, dict):
                continue
            if week is not None:
                _entering_blocks(x, week, seen, e.get("type"))
            if x.get("type") == "tool_use":
                names[x.get("id")] = x.get("name") or "?"
                verb = _fm_verb(str((x.get("input") or {}).get("command") or "")) if x.get("name") == "Bash" else None
                if verb:
                    fm_ids[x.get("id")] = verb
            elif x.get("type") == "tool_result":
                size = _size(x.get("content"))
                tools[names.get(x.get("tool_use_id"), "?")] += size
                if week is not None:
                    name = names.get(x.get("tool_use_id"))
                    week[_label(name) if name else "unknown tool"] += size
                    week["#big"] += size > BIG_RESULT
                if share is not None:
                    share["all"] += size
                    if x.get("tool_use_id") in fm_ids:
                        share["fm output"] += size
                        share["fm:" + fm_ids[x["tool_use_id"]]] += size  # by verb (T-1276)
        if e.get("type") == "assistant" and isinstance(m.get("usage"), dict):
            msgs[_reply_key(path, ts, m)] = (ts, e.get("sessionId") or n[:-6], m["usage"])
    if kinds:
        return [row + (started.get(key, "other"),) for key, row in msgs.items()], tools
    return list(msgs.values()), tools


_WRAPPERS = c.WRAPPER_NAMES  # T-5383: the one table (core.WRAPPER_NAMES)
_LEAD_SKIP = {"cd", "set", "export"}
_SHELL_ARG = re.compile(r"-\S*|\d+[smhd]?|[A-Za-z_]\w*=\S*")  # a wrapper's options, its numbers, an env assignment
_WORD = re.compile(r"[\w][\w.+-]{0,39}")


def _words(seg):
    import shlex
    try:
        return shlex.split(seg)
    except ValueError:  # an unbalanced quote: the plain split names the program well enough
        return seg.split()


def _after_options(words, takes=()):
    """The first word that is not an option (or an option's value, for those in `takes`)."""
    skip = False
    for w in words:
        if skip:
            skip = False
        elif w in takes:
            skip = True
        elif not w.startswith("-"):
            return w
    return ""


_VERBS = []


def _sampo_kind(rest):
    """"sampo VERB" when the first word after the options is one of sampo's verbs, else "sampo" (an option's value,
    as in `sampo -p NAME task show`, is not a verb)."""
    if not _VERBS:
        import argparse
        from sampo import cli
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        _VERBS.append(frozenset(sub.choices))
    verb = _after_options(rest)
    return f"sampo {verb}" if verb in _VERBS[0] and _WORD.fullmatch(verb) else "sampo"


def _bash_kind(cmd):
    """T-4825: what a Bash command ran, as a short kind: leading cd/set/export segments, env assignments and wrappers
    (timeout, nice, …, with their numbers) dropped; the tests runner, a sampo verb, a git subcommand, python's inline or
    script use, else the program's basename. Never more than the program and a verb: no path, argument or text."""
    kinds = [k for k in (_seg_kind(seg) for seg in re.split(r"&&|;|\n", cmd or "")) if k]
    return "tests" if "tests" in kinds else kinds[0] if kinds else "shell"  # T-6459: a test run after a leading echo or script still counts


def _seg_kind(seg):
    """T-6459: the kind of one command segment; None for one of only cd/set/export, env assignments or a comment."""
    words = _words(seg)
    while words and ((os.path.basename(words[0]) in _WRAPPERS and os.path.basename(words[0]) not in c.PACKAGE_RUNNERS)
                     or re.fullmatch(r"[A-Za-z_]\w*=.*", words[0])):  # T-11149: npx/bunx run their package: the program
        wrapper = os.path.basename(words[0]) in _WRAPPERS
        words = words[1:]
        while wrapper and words and _SHELL_ARG.fullmatch(words[0]):
            words = words[1:]
    if not words or words[0].startswith("#") or os.path.basename(words[0]) in _LEAD_SKIP:
        return None
    prog = os.path.basename(words[0])
    rest = words[1:]
    if re.fullmatch(r"python[0-9.]*", prog):
        i = 0
        while i < len(rest) and rest[i].startswith("-") and rest[i] != "-":  # interpreter options before the script
            if rest[i] == "-c":
                return "python3 inline"
            if rest[i] == "-m":
                return "tests" if rest[i + 1:i + 2] in (["unittest"], ["pytest"]) else "python3 module"
            i += 2 if rest[i] in ("-W", "-X") else 1
        first = rest[i] if i < len(rest) else ""
        if first == "-":
            return "python3 inline"
        if first.endswith("tests/run.py"):
            return "tests"
        if os.path.basename(first) in ("sampo", "fm"):
            return _sampo_kind(rest[i + 1:])
        return "python3 script" if first.endswith(".py") else "python3"
    if prog in ("sampo", "fm"):
        return _sampo_kind(rest)
    if prog == "git":
        verb = _after_options(rest, ("-C", "-c"))
        return f"git {verb}" if _WORD.fullmatch(verb) else "git"
    if prog in ("bash", "sh"):
        return "bash inline" if "-c" in rest else "bash script" if _after_options(rest) else prog
    return prog if _WORD.fullmatch(prog) else "other"


def _tool_kind(name, inp):
    if not isinstance(name, str):
        return "unknown"
    if name.startswith("mcp__"):
        return "mcp"
    if name == "Bash":
        return _bash_kind(str((inp or {}).get("command") or "") if isinstance(inp, dict) else "")
    return name if _WORD.fullmatch(name) else "other"


_NO_CONTEXT = ("prompt_snapshot", "deferred_tools_record")  # T-4830: sent to no model call, so in no context
_UI_ONLY = ("hook_non_blocking_error", "command_permissions")  # T-4830: shown to the user, never sent to the model


def _field(v):
    """T-4830: the characters of one transcript field that the model reads: a string's length, a list's items, a dict's
    content (or its text, or its blocking error), and a dict with none of those counted as its JSON. A number, a flag or
    nothing is no text."""
    if isinstance(v, str):
        return len(v)
    if isinstance(v, list):
        return sum(_field(x) for x in v)
    if isinstance(v, dict):
        for key in ("content", "text", "blockingError"):
            if key in v:
                return _field(v[key])
        return len(json.dumps(v))
    return 0


# T-4830: the fields whose text a context holds, by attachment type; a type not here counts its non-metadata fields
_MODEL_FIELDS = {
    "skill_listing": ("content",),
    "instructions": ("content", "files"),
    "queued_command": ("prompt",),  # a user's steer, or a task notification the model reads
    "edited_text_file": ("filename", "snippet"),
    "agent_listing_delta": ("addedTypes", "removedTypes"),
}
_META_KEYS = frozenset(("type", "uuid", "parentUuid", "sessionId", "toolUseID", "isSidechain", "entrypoint", "cwd",
                        "version", "gitBranch", "slug", "userType", "requestId", "stdout", "stderr", "exitCode",
                        "durationMs", "command", "updatedToolOutput", "updatedMCPToolOutput"))


def _is_meta(key):
    """T-4830: a field that is the record's own bookkeeping, not text: a type, an id, a timestamp, or a hook's output."""
    k = str(key).lower()
    return key in _META_KEYS or k == "id" or k.endswith(("id", "uuid")) or "time" in k or k.startswith("hook")


def _model_attachment(a):
    """T-4830: (source, characters) of the text one attachment puts in a context, or None when it puts none there: a
    hook's UI-only record, a prompt snapshot, a deferred-tool record. A hook note counts its content or blocking error;
    a mapped type counts its mapped fields; any other type counts its non-metadata fields, so it is never silently 0."""
    kind = a.get("type")
    if not isinstance(kind, str):
        return None
    if kind in _NO_CONTEXT or kind in _UI_ONLY:
        return None
    if kind in _HOOK_ATTACHMENTS or kind == "hook_success":
        source, n = "hook notes", _field(a.get("content")) or _field(a.get("blockingError"))
    elif kind in _MODEL_FIELDS:
        source, n = "attachment: " + _label(kind), sum(_field(a.get(f)) for f in _MODEL_FIELDS[kind])
    else:
        source, n = "attachment: " + _label(kind), sum(_field(v) for k, v in a.items() if not _is_meta(k))
    return (source, n) if n else None


def _count(v):
    """A usage count from a transcript line: a whole number, else 0 (a corrupt line is not a crash)."""
    return v if isinstance(v, int) and not isinstance(v, bool) and v > 0 else 0


def _settle(reply, parts):
    """T-4830: a reply's parts join the context when the next reply starts: its text and its tool-call inputs, and, when
    the reply holds a thinking block, its thinking, estimated as its output tokens at 4 characters less those two (the
    transcripts keep no thinking text, and a reply without a block has none to estimate)."""
    if reply is None:
        return
    if reply["text"]:
        parts["reply text"] += reply["text"]
    if reply["input"]:
        parts["tool input"] += reply["input"]
    thinking = max(0, reply["out"] * 4 - reply["text"] - reply["input"]) if reply["thinking"] else 0
    if thinking:
        parts["thinking"] += thinking


def _user_kind(e, text):
    """T-4830: what a user entry's text is in context: a compact summary, a task notice, a reminder, or the user's own."""
    if e.get("isCompactSummary"):
        return "compact summary"
    origin = e.get("origin")
    if isinstance(origin, dict) and origin.get("kind") == "task-notification":
        return "task notice"
    return "reminders" if text.lstrip().startswith("<system-reminder>") else "user text"


def _side_tokens(counter, who):
    """T-4830: one side's re-read tokens, each kind rounded as its row is, so the per-call figures add up to the rows."""
    return sum(round(v / 4) for k, v in counter.items() if k.split(" ", 1)[0] == who)


def outputs_reread(folder, since, entries=None, names=False):
    """T-4825: tool outputs weighed by how often they are re-read. Per file, in order: a running count of the live
    tool-result characters by kind; each assistant call (once per message id) adds every live kind's characters to that
    kind's re-read total and its cache-read tokens to its side's; a compact_boundary clears the live counts. A result's
    kind is its tool_use's tool (every MCP tool "mcp"; Bash by command word); main thread or sub by the file's place.
    The cutoff limits only the totals: older lines of a file still fill the live counts and kinds. A message id counts
    once across all files (a resumed session copies history into a new one). One line at a time; memory is one file's
    tool ids and kinds plus one short digest per call and result. Returns the figures; no text of the transcripts.
    T-4830: the other parts in context (a reply's text, its tool inputs and, for a reply with a thinking block, its
    thinking; attachments by the text they send, never a hook's UI-only stdout; the user's text and reminders; a compact
    summary; a task notice; an image) are re-read the same way, as parts. Each side's
    per-call figures split its context read into tool outputs, other parts, and what the transcripts do not hold.
    T-4902: an invoked_skills attachment's skills and an instructions attachment's files are also rows of 'sources',
    each re-read like its part (the rows add up to it, to within rounding); a compaction clears them too."""
    side = {"main": collections.Counter(), "sub": collections.Counter()}
    reread, results, chars = collections.Counter(), collections.Counter(), collections.Counter()
    parts_reread = collections.Counter()
    src_reread, src_calls = collections.Counter(), collections.Counter()  # T-4902: (side, part, kind, source)
    # T-6153: a Read's characters by the file it read: (side, file path), re-read, results and characters
    file_reread, file_results, file_chars = collections.Counter(), collections.Counter(), collections.Counter()
    cur, live, live_parts, live_src, kinds_of, reply = None, collections.Counter(), collections.Counter(), \
        collections.Counter(), {}, None
    live_files = collections.Counter()
    # T-6153: a brief by the role it was written for, where it sits: in its writer's context (main) and in its worker's (sub)
    brief_reread, brief_results, brief_chars = collections.Counter(), collections.Counter(), collections.Counter()
    live_briefs, new_briefs, opened = collections.Counter(), collections.Counter(), False
    seen, written = set(), set()  # calls and results copied into a resumed session
    for path, e in _entries(folder, since, context=True) if entries is None else entries:
        if path != cur:  # a file's own context: a resumed session's copy of the history replays it from the top
            cur, live, live_parts, live_src, kinds_of, reply = path, collections.Counter(), collections.Counter(), \
                collections.Counter(), {}, None
            live_files = collections.Counter()
            live_briefs, new_briefs, opened = collections.Counter(), collections.Counter(), False
        ts = str(e.get("timestamp") or "")
        in_window = ts[:19] >= since  # the cutoff limits the totals, not what is already in context
        who = "sub" if f"{os.sep}subagents{os.sep}" in path else "main"
        if e.get("type") == "system" and e.get("subtype") == "compact_boundary":
            live.clear()
            live_files.clear()
            live_briefs.clear()
            new_briefs.clear()
            live_parts.clear()
            live_src.clear()
            reply = None  # the reply still open is in the context that the compaction drops
            continue
        if e.get("type") in _NO_CONTEXT:
            continue
        if e.get("type") == "attachment":
            att = e["attachment"] if isinstance(e.get("attachment"), dict) else {}
            got = _model_attachment(att) if att else None
            if got:
                live_parts[got[0]] += got[1]
                for (kind, source), n in _attachment_sources(att, got[1]).items():
                    live_src[(got[0], kind, source)] += n
            continue
        m = e.get("message")
        if not isinstance(m, dict):
            continue
        if e.get("type") == "assistant":
            mid = m.get("id") if isinstance(m.get("id"), str) and m["id"] else f"{path}\0{ts}"
            if reply is None or reply["id"] != mid:  # a reply's entries are consecutive: the last one's parts settle here
                _settle(reply, live_parts)
                live_briefs.update(new_briefs)  # a brief is re-read from the call after the one that wrote it
                new_briefs.clear()
                reply = {"id": mid, "text": 0, "input": 0, "out": 0, "tools": set(), "thinking": False}
            opened = True
            content = m.get("content") if isinstance(m.get("content"), list) else []
            for x in content:
                if not isinstance(x, dict):
                    continue
                if x.get("type") == "tool_use" and isinstance(x.get("id"), str):
                    inp = x.get("input") if isinstance(x.get("input"), dict) else {}
                    kind = _tool_kind(x.get("name"), inp)
                    if kind == "Read" and inp.get("file_path"):  # T-6153: the file names the row; a subagent's report by role
                        origin_file = _plain(inp["file_path"], 300)
                    else:
                        origin_file = ""
                    if x.get("name") in ("Agent", "Task"):  # T-6153: a subagent's report is priced by the role that wrote it
                        kind = "Agent " + _plain(inp.get("subagent_type") or "general", 40)
                    kinds_of[x["id"]] = (kind, mid, origin_file)
                    if x["id"] not in reply["tools"]:  # a reply split over lines may repeat a block
                        reply["tools"].add(x["id"])
                        reply["input"] += len(json.dumps(x.get("input") or {}))
                        if kind.startswith("Agent ") and (n := len(str(inp.get("prompt") or ""))):
                            role = f"{who} brief {kind[6:]}"
                            new_briefs[role] += n
                            key = hashlib.blake2b(f"brief\0{x['id']}".encode("utf-8", "replace"), digest_size=8).digest()
                            if in_window and key not in written:
                                written.add(key)
                                brief_results[role] += 1
                                brief_chars[role] += n
                elif x.get("type") == "text":
                    reply["text"] += len(str(x.get("text") or ""))
                elif x.get("type") in ("thinking", "redacted_thinking"):
                    reply["thinking"] = True  # the block is the one sign that the reply's output holds thinking
            usage = m.get("usage")
            if isinstance(usage, dict):
                reply["out"] = max(reply["out"], _count(usage.get("output_tokens")))
                if in_window:
                    key = hashlib.blake2b(mid.encode("utf-8", "replace"), digest_size=8).digest()  # bounded memory
                    if key not in seen:
                        seen.add(key)
                        side[who]["calls"] += 1
                        side[who]["cache_read"] += _count(usage.get("cache_read_input_tokens"))
                        for kind, n in live.items():
                            reread[f"{who} {kind}"] += n
                        for fpath, n in live_files.items():
                            file_reread[(who, fpath)] += n
                        for kind, n in live_parts.items():
                            parts_reread[f"{who} {kind}"] += n
                        brief_reread.update(live_briefs)
                        for (part, kind, source), n in live_src.items():
                            src_reread[(who, part, kind, source)] += n
                            src_calls[(who, part, kind, source)] += 1
            continue
        if who == "sub" and not opened:  # T-6153: a subagent's first message is its brief, there for every call it makes
            opened = True
            body = m.get("content")
            n = len(body) if isinstance(body, str) else sum(
                len(str(x.get("text") or "")) for x in body if isinstance(x, dict)) if isinstance(body, list) else 0
            if n:
                role = "sub brief " + _plain(_transcript_role(path, ""), 40)
                live_briefs[role] += n
                if in_window:
                    brief_results[role] += 1
                    brief_chars[role] += n
        if isinstance(m.get("content"), str):
            live_parts[_user_kind(e, m["content"])] += len(m["content"])
        elif isinstance(m.get("content"), list):
            for x in m["content"]:
                if not isinstance(x, dict):
                    continue
                if x.get("type") == "tool_result":
                    tid = x.get("tool_use_id")
                    origin = kinds_of.get(tid) if isinstance(tid, str) else None
                    kind = origin[0] if origin else "unknown"
                    n = _size(x.get("content"))
                    live[kind] += n  # rebuild every file's context even when the original write was counted
                    if origin and origin[2]:
                        live_files[origin[2]] += n  # T-6153: the file a Read returned, while it is in context
                    if in_window:
                        if origin:
                            key = hashlib.blake2b(f"{origin[1]}\0{tid}".encode("utf-8", "replace"), digest_size=8).digest()
                            if key in written:
                                continue
                            written.add(key)
                        results[f"{who} {kind}"] += 1
                        chars[f"{who} {kind}"] += n
                        if origin and origin[2]:
                            file_results[(who, origin[2])] += 1
                            file_chars[(who, origin[2])] += n
                elif x.get("type") == "text":
                    text = str(x.get("text") or "")
                    live_parts[_user_kind(e, text)] += len(text)
                elif x.get("type") == "image":
                    live_parts["image"] += IMAGE_CHARS
    cache = side["main"]["cache_read"] + side["sub"]["cache_read"]
    rows = [{"kind": k, "results": results[k], "tokens": round(chars[k] / 4),
             "avg_tokens": round(chars[k] / results[k] / 4) if results[k] else 0,
             "reread_tokens": round(v / 4), "share_of_cache_read": round(100 * v / 4 / cache, 1) if cache else 0.0}
            for k, v in reread.most_common()]
    total = sum(r["reread_tokens"] for r in rows)
    parts = [{"kind": k, "reread_tokens": round(v / 4), "share_of_cache_read": round(100 * v / 4 / cache, 1) if cache else 0.0}
             for k, v in parts_reread.most_common()]
    parts_total = sum(r["reread_tokens"] for r in parts)
    # T-4902: the skill and instruction-file rows, by where they sit in their part; names and paths only, never text
    shown = _short_tails(sorted({k[3] for k in src_reread if k[2] == "instructions" and k[3] != "(other)"}))
    sources = [{"side": who, "part": part, "kind": kind, "source": shown.get(source, source) if kind == "instructions"
                else source, "reread_tokens": round(v / 4), "share_of_cache_read": round(100 * v / 4 / cache, 1)
                if cache else 0.0, "calls_kept_live": src_calls[(who, part, kind, source)]}
               for (who, part, kind, source), v in src_reread.most_common()]
    sources.sort(key=lambda r: r["source"] == "(other)")  # stable: the unnamed remainders rank after every named row
    figures = {}
    for who in ("main", "sub"):
        calls = side[who]["calls"]
        avg = side[who]["cache_read"] // (calls or 1)
        tools = round(_side_tokens(reread, who) / calls) if calls else 0
        others = round(_side_tokens(parts_reread, who) / calls) if calls else 0
        figures[who] = {"calls": calls, "cache_read_tokens": side[who]["cache_read"], "avg_context_read": avg,
                        "tool_outputs_per_call": tools, "parts_per_call": others,
                        "unaccounted_per_call": max(0, avg - tools - others)}
    # T-6153: the Read results by file, the largest re-read first: a digest and extension, never the path or text, unless
    # the caller asks for names (a path's short tail, for the user's own terminal)
    tails = _short_tails(sorted({f for _who, f in file_reread})) if names else {}
    files = [{"side": who, "file": tails.get(f) or _file_label(f), "results": file_results[(who, f)], "tokens": round(file_chars[(who, f)] / 4),
              "reread_tokens": round(v / 4), "share_of_cache_read": round(100 * v / 4 / cache, 1) if cache else 0.0}
             for (who, f), v in file_reread.most_common(50)]
    return {"main": figures["main"], "sub": figures["sub"],
            "tool_output_reread_tokens": total,
            "share_of_cache_read": round(100 * total / cache, 1) if cache else 0.0, "kinds": rows,
            "parts_reread_tokens": parts_total,
            "parts_share_of_cache_read": round(100 * parts_total / cache, 1) if cache else 0.0, "parts": parts,
            "sources": sources, "files": files,
            "briefs": [{"kind": k, "results": n, "tokens": round(brief_chars[k] / 4),
                        "reread_tokens": round(brief_reread[k] / 4)} for k, n in brief_results.items()]}


_PLAIN = re.compile(r"[^\w.:/@+ -]")  # T-4902: what a name may print as: no control characters, no line breaks


def _plain(text, n):
    """T-4902: a skill name or file path as it may print: every other character becomes '?', at most n characters."""
    return _PLAIN.sub("?", str(text))[:n]


def _file_label(path):
    """T-6153: a file as an aggregate label, its extension and a short digest of its path: the path itself never prints."""
    return hashlib.sha1(path.encode("utf-8", "replace")).hexdigest()[:10] + _plain(os.path.splitext(path)[1], 12)


def _short_tails(paths):
    """T-4902: each path's shortest tail of two or more parts that no other path in the list shares: {path: tail}.
    The full paths are distinct, so the longest tails always are."""
    split = {p: p.split("/") for p in paths}
    for k in range(2, max((len(v) for v in split.values()), default=0) + 1):
        tails = {p: "/".join(v[-k:]) for p, v in split.items()}
        if len(set(tails.values())) == len(tails):
            return tails
    return {p: p for p in paths}


def _attachment_sources(att, total):
    """T-4902: an invoked_skills or instructions attachment's characters by source: (kind, name) for each skill (its
    name) and each instruction file (its full path). Whatever of the attachment's `total` characters no source holds is
    '(other)'. A field that is not a list holds no source. Returns {(kind, source): characters}; no text is returned."""
    if att.get("type") == "invoked_skills":
        skills = att.get("skills") if isinstance(att.get("skills"), list) else []
        kind, rows = "skill", [(_plain(s.get("name") or "?", 80), _field(s)) for s in skills if isinstance(s, dict)]
    elif att.get("type") == "instructions":
        files = att.get("files") if isinstance(att.get("files"), list) else []
        kind, rows = "instructions", [(_plain(str(f.get("path") or "?").replace("\\", "/"), 300), _field(f))
                                      for f in files if isinstance(f, dict)]
    else:
        return {}
    out = collections.Counter()
    for source, n in rows:
        if n:
            out[(kind, source)] += n
    rest = total - sum(out.values())
    if rest > 0:
        out[(kind, "(other)")] += rest
    return dict(out)


def _outputs(folder, args, cli):
    got = {"days": args.days, **outputs_reread(folder, _since(args.days))}
    if not (got["main"]["calls"] or got["sub"]["calls"]):
        return cli.out(args, got, f"No assistant calls in {_where(folder)} for the last {args.days:g} day(s).")
    def side(k):
        g = got[k]
        return (f"{g['calls']:,} calls, {_human(g['cache_read_tokens'])} cache-read tokens, "
                f"{_human(g['avg_context_read'])} context read per call\n"
                f"        per call: {_human(g['tool_outputs_per_call'])} tool outputs, {_human(g['parts_per_call'])} other "
                f"parts, {_human(g['unaccounted_per_call'])} not in the transcripts (system prompt, tool schemas)")
    text = (f"Context re-read, last {args.days:g} day(s) (tokens ≈ characters / 4; each output or part counted again on "
            f"every later call until a compaction):\n  main: {side('main')}\n  sub:  {side('sub')}\n"
            f"  tool outputs re-read: {_human(got['tool_output_reread_tokens'])} tokens, "
            f"{got['share_of_cache_read']:g}% of all cache reads\nLargest, by re-read (results, average size, share of cache "
            "reads):\n" + "\n".join(f"  {r['kind']}: {r['results']:,} results, {_human(r['avg_tokens'])} each, "
                                    f"{_human(r['reread_tokens'])} re-read, {r['share_of_cache_read']:g}%"
                                    for r in got["kinds"][:15])
            + f"\n  other parts re-read: {_human(got['parts_reread_tokens'])} tokens, "
            f"{got['parts_share_of_cache_read']:g}% of all cache reads\nLargest other parts, by re-read (share of cache "
            "reads):\n" + "\n".join(f"  {r['kind']}: {_human(r['reread_tokens'])} re-read, {r['share_of_cache_read']:g}%"
                                    for r in got["parts"][:15])
            + ("\nLargest skills and instruction files, by re-read (side, share of cache reads):\n"
               + "\n".join(f"  {r['side']} {r['kind']}: {r['source']}, {_human(r['reread_tokens'])} re-read, "
                           f"{r['share_of_cache_read']:g}%, {r['calls_kept_live']:,} calls"
                           for r in got["sources"][:10]) if got["sources"] else ""))
    return cli.out(args, got, text)


def tool_price(got):
    """T-6153: outputs_reread's rows priced in input-equivalent tokens: each tool's results cost the tokens later calls
    re-read from cache (WEIGHTS' cache-read rate) plus the tokens written once (its cache-write rate). {total, tools:
    [{kind, results, tokens, reread_tokens, turns_per_result, price, share}]} most expensive first; names and sizes only."""
    read_w, write_w = WEIGHTS["cache_read_input_tokens"], WEIGHTS["cache_creation_input_tokens"]
    rows = []
    for r in [*got["kinds"], *got.get("briefs", [])]:  # T-6153: a brief costs as a result does, by the role it was written for
        written = r["tokens"]
        rows.append({"kind": r["kind"], "results": r["results"], "tokens": written, "reread_tokens": r["reread_tokens"],
                     "turns_per_result": round(r["reread_tokens"] / written, 1) if written else 0.0,
                     "price": round(r["reread_tokens"] * read_w + written * write_w)})
    total = sum(r["price"] for r in rows)
    for r in rows:
        r["share"] = round(100 * r["price"] / total, 1) if total else 0.0
    files = []  # T-6153: each Read's file priced the same way: what the calls after it re-read, and its write
    for r in got.get("files", []):
        written = r["tokens"]
        files.append({"side": r["side"], "file": r["file"], "results": r["results"], "tokens": written,
                      "reread_tokens": r["reread_tokens"],
                      "turns_per_result": round(r["reread_tokens"] / written, 1) if written else 0.0,
                      "price": round(r["reread_tokens"] * read_w + written * write_w)})
    return {"total": total, "tools": sorted(rows, key=lambda r: -r["price"]),
            "files": sorted(files, key=lambda r: -r["price"])}


def _tool_price(folder, args, cli):
    """T-6153: `sampo cost --tool-price`: the tools and Bash command words by what their results cost downstream."""
    names = bool(getattr(args, "names", False))
    base = outputs_reread(folder, _since(args.days), names=names)
    if not (base["main"]["calls"] or base["sub"]["calls"]):
        return cli.out(args, {"days": args.days, "total": 0, "tools": []},
                       f"No assistant calls in {_where(folder)} for the last {args.days:g} day(s).")
    got = {"days": args.days, **tool_price(base)}
    text = (f"Estimated tool context cost over {args.days:g} day(s), {_human(got['total'])} input-equivalent tokens. "
            f"Assumes four characters per token, a cache read at {WEIGHTS['cache_read_input_tokens']:g} on each later "
            f"call before compaction and one write at {WEIGHTS['cache_creation_input_tokens']:g}.\n"
            + "\n".join(f"  {r['kind']}: {_human(r['price'])} ({r['share']:g}%), {r['results']:,} results, "
                        f"{_human(r['tokens'])} tokens, {r['turns_per_result']:g} reads per token"
                        for r in got["tools"][:15])
            + ("\nLargest files read, by price (side, file" + ("" if names else "; --names shows which file each is")
               + "):\n" + "\n".join(
                f"  {r['side']} {r['file']}: {_human(r['price'])}, {r['results']:,} reads, {_human(r['tokens'])} tokens"
                for r in got["files"][:10]) if got["files"] else ""))
    return cli.out(args, got, text)


def _result_text(content):
    """The text of a tool result, for a marker test: a string, or a list's text blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(str(x.get("text") or "") for x in content if isinstance(x, dict))
    return ""


def repeat_reads(folder, since, entries=None, top=10):
    """T-6064: the Read results that gave the model what it already held. Per transcript file, in order, a Read of the same
    file, offset and limit as an earlier one since the last compact_boundary, whose result is the same characters, is a
    repeat: its size is repeat bytes (the whole repeat is the waste; no change was made). A result carrying the Read hook's
    unchanged or changed note is a note served: bytes avoided are the size of the result it stood in for (the earlier
    read of that range) less the note's own. Main thread against subagents; per session the biggest few, by a short id
    (never a path). The cutoff limits only the totals: older lines still fill the live state. One line at a time; memory
    is a hash and a size per distinct (file, range) of one transcript."""
    tally = _RepeatReads(since, top)
    for path, e in _entries(folder, since, context=True) if entries is None else entries:
        tally.feed(path, e)
    return tally.result()


class _RepeatReads:
    """T-6064: repeat_reads one entry at a time, so `sampo cost` feeds it the rows its own single pass already reads (T-3521:
    one walk of the transcripts) instead of walking them again. Fed only the cutoff's lines, a repeat of a read from before
    it is missed (the --repeat-reads walk keeps those lines as context)."""

    def __init__(self, since, top=10):
        zero = lambda: {"reads": 0, "repeats": 0, "repeat_bytes": 0, "notes": 0, "avoided_bytes": 0}  # noqa: E731
        self.since, self.top, self.zero = since, top, zero
        self.side, self.sessions = {"main": zero(), "sub": zero()}, collections.defaultdict(zero)
        self.cur, self.kinds_of, self.held = None, {}, {}

    def feed(self, path, e):
        if path != self.cur:
            self.cur, self.kinds_of, self.held = path, {}, {}
        kinds_of, held, side, sessions = self.kinds_of, self.held, self.side, self.sessions
        if e.get("type") == "system" and e.get("subtype") == "compact_boundary":
            held.clear()  # what the model read before is no longer in front of it
            return
        m = e.get("message")
        if not isinstance(m, dict) or not isinstance(m.get("content"), list):
            return
        in_window = str(e.get("timestamp") or "")[:19] >= self.since
        who = "sub" if f"{os.sep}subagents{os.sep}" in path else "main"
        sid = os.path.basename(os.path.dirname(os.path.dirname(path))) if who == "sub" else os.path.basename(path)[:-6]
        sid = sid[:8]  # <session>.jsonl, or <session>/subagents/agent-N.jsonl
        for x in m["content"]:
            if not isinstance(x, dict):
                continue
            if e.get("type") == "assistant" and x.get("type") == "tool_use" and x.get("name") == "Read" \
                    and isinstance(x.get("id"), str) and isinstance(x.get("input"), dict):
                i = x["input"]
                kinds_of[x["id"]] = hashlib.blake2b(f"{i.get('file_path')}\0{i.get('offset')}\0{i.get('limit')}".encode(
                    "utf-8", "replace"), digest_size=8).digest()
            elif x.get("type") == "tool_result" and kinds_of.get(x.get("tool_use_id")) is not None:
                key, n, text = kinds_of[x["tool_use_id"]], _size(x.get("content")), _result_text(x.get("content"))
                head = text[:300]
                sums = (side[who], sessions[sid])
                if c.READ_UNCHANGED in head or c.READ_CHANGED in head:
                    before = held.get(key)
                    if in_window:
                        for s in sums:
                            s["notes"] += 1
                            s["avoided_bytes"] += max(0, before[1] - n) if before else 0
                    continue
                digest = hashlib.blake2b(text.encode("utf-8", "replace"), digest_size=8).digest()
                if in_window:
                    for s in sums:
                        s["reads"] += 1
                        if held.get(key, (None,))[0] == digest:
                            s["repeats"] += 1
                            s["repeat_bytes"] += n
                held[key] = (digest, n)

    def result(self):
        rows = sorted(({"session": k, **v} for k, v in self.sessions.items() if v["repeats"] or v["notes"]),
                      key=lambda r: -(r["repeat_bytes"] + r["avoided_bytes"]))[:self.top]
        return {"main": self.side["main"], "sub": self.side["sub"], "sessions": rows,
                "repeat_bytes": self.side["main"]["repeat_bytes"] + self.side["sub"]["repeat_bytes"],
                "avoided_bytes": self.side["main"]["avoided_bytes"] + self.side["sub"]["avoided_bytes"]}


def repeat_line(got):
    """The one line `sampo cost` carries for _RepeatReads' result: empty when no Read was seen."""
    reads = got["main"]["reads"] + got["sub"]["reads"]
    if not reads:
        return ""
    return (f"\nRepeat reads: {got['main']['repeats'] + got['sub']['repeats']:,} of {reads:,} reads gave the model what it held "
            f"({_human(got['repeat_bytes'])} characters; lead {got['main']['repeats']:,}, subagents {got['sub']['repeats']:,}); "
            f"{got['main']['notes'] + got['sub']['notes']:,} answered with a note, {_human(got['avoided_bytes'])} characters "
            f"avoided (sampo cost --repeat-reads)")


def _repeat_reads(folder, args, cli):
    got = {"days": args.days, **repeat_reads(folder, _since(args.days))}
    side = lambda k: (f"{got[k]['reads']:,} reads, {got[k]['repeats']:,} repeats of {_human(got[k]['repeat_bytes'])} "  # noqa: E731
                      f"characters; {got[k]['notes']:,} notes served, {_human(got[k]['avoided_bytes'])} characters avoided")
    text = (f"Repeated reads, last {args.days:g} day(s) (a Read of a file range the session already read, same characters, "
            f"no compaction between):\n  main: {side('main')}\n  sub:  {side('sub')}\n"
            f"  still repeated: {_human(got['repeat_bytes'])} characters; avoided by notes: {_human(got['avoided_bytes'])}")
    if got["sessions"]:
        text += "\nPer session, biggest first (repeats, characters repeated, notes, characters avoided):\n" + "\n".join(
            f"  {r['session']}: {r['repeats']:,} repeats, {_human(r['repeat_bytes'])}, {r['notes']:,} notes, "
            f"{_human(r['avoided_bytes'])}" for r in got["sessions"])
    return cli.out(args, got, text)


BURN_CONTEXT = 150_000  # T-1800: a session averaging more context than this per reply compacts too late
BURN_SCAN_S = 600  # T-13806: how long one scan of every transcript answers burn_findings (FOREMAN_BURN_SCAN_S)


def _burn_scan(folder, days):
    """{n, sum, by, peak}: the lead replies' context sizes (count and total), tokens by model and subagent, and the most
    sessions that replied in one hour, from every transcript of the last `days`. T-13806: one scan reads every project's
    transcripts (gigabytes: 237 s of a 70-minute profile, sampo digest 17.8 s a run), so its answer is kept for
    FOREMAN_BURN_SCAN_S seconds per (folder, days); burn usage over two days moves little in ten minutes."""
    try:
        ttl = float(os.environ.get("FOREMAN_BURN_SCAN_S", BURN_SCAN_S))
    except ValueError:
        ttl = BURN_SCAN_S
    path = os.path.join(c.state_dir(), "cache", "burn-scan.json")
    key = [os.path.realpath(folder), days]
    if ttl > 0:
        try:
            with open(path, encoding="utf-8") as f:
                kept = json.load(f)
            if kept.get("key") == key and 0 <= time.time() - kept.get("at", 0) < ttl:
                return kept["scan"]
        except (OSError, ValueError, AttributeError, KeyError):
            pass
    n = total = 0
    by, hours, seen = collections.Counter(), collections.defaultdict(set), set()
    for p_, e in _entries(folder, _since(days), need='"usage"'):  # only an assistant reply's line holds it
        m = e.get("message")
        if e.get("type") != "assistant" or not isinstance(m, dict) or not isinstance(m.get("usage"), dict):
            continue
        reply = _reply_key(p_, str(e.get("timestamp") or ""), m)
        if reply in seen:
            continue
        seen.add(reply)
        u = m["usage"]
        size = sum(u.get(k) or 0 for k in c.PROMPT_TOKENS)
        sub = f"{os.sep}subagents{os.sep}" in p_
        if not sub:
            n, total = n + 1, total + size
            hours[str(e.get("timestamp"))[:13]].add(e.get("sessionId"))
        by[("subagent " if sub else "") + ("opus" if "opus" in str(m.get("model")) else "other")] += size
    scan = {"n": n, "sum": total, "by": dict(by), "peak": max(map(len, hours.values()), default=0)}
    if ttl > 0:
        with contextlib.suppress(OSError):
            c.write_atomic(path, json.dumps({"key": key, "at": time.time(), "scan": scan}), durable=False)
    return scan


def burn_findings(folder=None, days=2, forecast=None):
    """T-1800: why usage burns, as [(finding, fix)], from every project's transcripts (usage is account-wide) and the
    statusline's usage reading. Each cause comes with its fix, so nobody has to ask."""
    folder = folder or os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    scan = _burn_scan(folder, days)
    ctx_n, ctx_sum, by, peak = scan["n"], scan["sum"], collections.Counter(scan["by"]), scan["peak"]
    out = []
    if ctx_n >= 20 and ctx_sum / ctx_n > BURN_CONTEXT:
        from sampo import setup
        w = _window()  # T-2537: fm install-user leaves a window the user set alone, so naming it as the fix is a no-op
        fix = (f"sessions compact late: your settings set a {_human(w)} compact window (Sampo leaves your choice "
               f"alone); /compact long sessions at task boundaries" if w and w > parse_tokens(setup.COMPACT_WINDOW)
               else "sessions compact late: /compact long sessions at task boundaries" if w
               else f"sessions compact late: fm install-user sets Sampo's {setup.COMPACT_WINDOW} window at "
                    f"{setup.COMPACT_PCT}% (a {_human(setup.LEAD_WINDOW)} compact point); /compact long ones")
        out.append((f"context per reply averages {_human(ctx_sum / ctx_n)} over {ctx_n} replies", fix))
    if peak >= 3:
        out.append((f"{peak} sessions replied in the same hour", "each one multiplies usage: fm drive off in the "
                    "ones nobody watches, or fm run one queue headless"))
    total = sum(by.values())
    if total and by["subagent opus"] / total > 0.2:
        out.append((f"Opus subagents used {by['subagent opus'] * 100 // total}% of the tokens",
                    "subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=)"))
    week = (forecast if forecast is not None else __import__("sampo.budget").budget.forecast()).get("seven_day") or {}
    if week.get("full_at") and week.get("resets_at"):
        top = by.most_common(1)  # T-14059: the run-out names the biggest consumer, so its title can say whose burn it is
        who = f"; top consumer {top[0][0]} {top[0][1] * 100 // total}% of tokens" if top and total else ""
        bud = __import__("sampo.budget").budget
        # T-14860: the fix says what the pace setting does here; with the pace off, optional work is not held back
        waits = ("optional work already waits" if bud.weekly_lean() else
                 f"the pace is off here, so work keeps running until the usage stop at {bud.stop_percent()}%")
        out.append((f"weekly usage is on pace to run out {(week['resets_at'] - week['full_at']) / 3600:.0f} h before "
                    f"its reset{who}", f"{waits}; fewer sessions, or the causes above"))
    return out


def _burn_path():
    return os.path.join(c.state_dir(), "burn.json")


def write_burn(found):
    try:
        c.write_atomic(_burn_path(), json.dumps({"ts": time.time(), "found": found}))
    except OSError:
        pass


def burn_line(max_age=86400):
    """The session-start item from the last cached scan (the Stop hook's detached refresh writes it): never a scan;
    fm digest names every finding with its fix (T-2117)."""
    try:
        with open(_burn_path(), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return ""
    if not d.get("found") or time.time() - d.get("ts", 0) > max_age:
        return ""
    f = d["found"]
    return f"usage burn: {c.fit(f[0][0], 90)}" + (f" (+{len(f) - 1} more)" if len(f) > 1 else "") + " → fm digest"


IDLE_S = 600  # a gap longer than this between two entries is time away, not work


def _dur(s):
    s = int(round(s))
    return f"{s // 3600}h {s % 3600 // 60:02d}m" if s >= 3600 else f"{s // 60}m {s % 60:02d}s" if s >= 60 else f"{s}s"


def _program(cmd):
    """What a shell command ran, for the time split: fm's subcommand, an interpreter's script, else the program; leading
    cd, set and NAME=value parts skipped."""
    for part in re.split(r"&&|\|\|?|;|\n", cmd or ""):
        words = [w for w in part.split() if not re.match(r"[A-Za-z_]\w*=", w)]
        if not words or words[0] in ("cd", "set", "export", "true", ":"):
            continue
        name = os.path.basename(words[0])
        if len(words) > 1 and not words[1].startswith("-") and (name in ("fm", "sampo") or re.fullmatch(r"python[0-9.]*|node|bash|sh", name)):
            return f"{name} {os.path.basename(words[1]) if name not in ('fm', 'sampo') else words[1]}"
        return name
    return "shell"


def timing(folder, since, entries=None):
    """(seconds to the model, {tool: seconds}, {shell program: seconds}) since the cutoff (T-0188). In each session the
    stretch between two entries goes to what ended it: a tool result to its tool, a reply to the model; a prompt ends
    time spent waiting on the person, and a gap over IDLE_S is time away: neither counts. `entries` as scan's."""
    model, tools, shell = 0.0, collections.Counter(), collections.Counter()
    by_file = collections.defaultdict(list)
    for path, e in _entries(folder, since) if entries is None else entries:
        ts = str(e.get("timestamp") or "")
        try:
            t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
        except ValueError:
            continue
        if ts[:19] >= since:
            by_file[path].append((t, e))
    for rows in by_file.values():
        names, cmds, prev = {}, {}, None
        for t, e in sorted(rows, key=lambda r: r[0]):
            m = e.get("message") if isinstance(e.get("message"), dict) else {}
            content = [x for x in (m.get("content") if isinstance(m.get("content"), list) else []) if isinstance(x, dict)]
            for x in content:
                if x.get("type") == "tool_use":
                    names[x.get("id")] = x.get("name") or "?"
                    cmds[x.get("id")] = (x.get("input") or {}).get("command") if isinstance(x.get("input"), dict) else None
            results = [x for x in content if x.get("type") == "tool_result"]
            if prev is not None and 0 < t - prev <= IDLE_S:
                if e.get("type") == "assistant":
                    model += t - prev
                for x in results:
                    name, share = names.get(x.get("tool_use_id"), "?"), (t - prev) / len(results)
                    tools[name] += share
                    if name == "Bash":
                        shell[_program(cmds.get(x.get("tool_use_id")))] += share
            prev = t
    return model, tools, shell


def _task_at(timeline, ts):
    """The task of the newest ledger event at or before ts (events carry the task they were recorded for); timeline is
    sorted by time. T-1116: a bisect, not a scan per turn."""
    i = bisect.bisect_right(timeline, ts, key=lambda r: r[0])
    return timeline[i - 1][1] if i else None


def route_line(rows):
    """T-13185: the MCP share of the reads the MCP server also serves, from read_route ledger rows (route cli or mcp)."""
    counts = collections.Counter((e.get("data") or {}).get("route") for e in rows
                                 if isinstance(e, dict) and isinstance(e.get("data"), dict))
    cli_n, mcp_n = counts["cli"], counts["mcp"]
    if not cli_n + mcp_n:
        return "no reads the MCP server serves in the window"
    return f"reads the MCP server serves: {mcp_n} of {cli_n + mcp_n} by MCP ({mcp_n / (cli_n + mcp_n):.0%}), {cli_n} by the CLI"


def _routes(p, args, cli):
    """T-13185: the MCP share of the reads the MCP server also serves, over --days (the read_route rows the hooks write)."""
    text = route_line(c.ledger_events(p, ("read_route",), since=_since(args.days)))
    return cli.out(args, {"days": args.days, "line": text}, text)


def _speed(p, args, cli):
    """T-6463: the median seconds from a lane's start to its landing, and the lanes landed per day, over --days."""
    from sampo import measure
    r = measure.land_speed(p, window_days=args.days)
    med = "no timed landing" if r["median_s"] is None else f"median {r['median_s'] / 60:.1f} min"
    text = (f"build to land, last {r['window_days']:g} day(s): {med} from lane start to landing "
            f"({r['timed']} of {r['landed']} landed lane(s) timed); {r['landed_per_day']:g} lane(s) landed per day")
    return cli.out(args, r, text)


def _forecast(args, cli):
    """T-0973: when each usage window fills at the pace so far (fmbudget.forecast)."""
    from sampo import budget
    w = budget.forecast()
    names = {"seven_day": "weekly"}  # T-3848: no 5-hour window
    clock = lambda t: time.strftime("%a %H:%M", time.localtime(t))  # noqa: E731
    rows = [f"{names[k]}: {v['used']:g}% used"
            + (f", on pace for {budget.figure(v):g}% at its reset ({clock(v['resets_at'])})" if v["resets_at"]  # T-14080: blended
               else ", no reset time, so no pace")  # T-12527 review: a fresh reading with no reset stands, unprojected
            + (f"; fills about {clock(v['full_at'])}, before the reset" if v["full_at"] else "")
            for k, v in w.items()]
    why = budget.unknown_why()  # T-4671: a reading too old to stand is unknown, said with its age
    return cli.out(args, {"windows": w, "unknown": why}, "\n".join(rows) + "\n(a straight line from the window's start: "
                   "early on it swings)" if rows else f"fm cost --forecast: usage unknown ({why})" if why else
                   "fm cost --forecast: no usage snapshot yet (the status line writes one each turn once Claude Code "
                   "reports rate limits)")


UNEXPLAINED_GAP_S = 1800  # a turn this far from every ledger event of its session has no Foreman work around it (T-1079)
UNEXPLAINED_MIN_PCT = 20  # flag only when at least this share of the spend…
UNEXPLAINED_MIN_TOKENS = 100000  # …and this many input-equivalent tokens nothing in Foreman accounts for


def unexplained(msgs, events, gap=UNEXPLAINED_GAP_S):
    """Spend no ledger event explains: a session with none, or a turn over `gap` seconds from each of its session's.
    Returns {tokens, share (%), sessions}."""
    import bisect
    times = collections.defaultdict(list)
    for e in events:
        if e.get("session_id") and (t := _epoch(str(e.get("ts", "")))) is not None:
            times[e["session_id"]].append(t)
    for v in times.values():
        v.sort()
    total = lost = 0.0
    sessions = collections.Counter()
    for ts, sid, usage in msgs:
        w = weighted(usage)
        t, near = _epoch(ts), times.get(sid)
        if t is None:  # no usable time: neither explained nor not, and left out of the total
            continue
        total += w
        if near:
            i = bisect.bisect_left(near, t)
            if any(abs(near[j] - t) <= gap for j in (i - 1, i) if 0 <= j < len(near)):
                continue
        lost += w
        sessions[sid] += w
    return {"tokens": round(lost), "share": round(100 * lost / total, 1) if total else 0.0,
            "sessions": [s for s, _ in sessions.most_common()]}


def unexplained_spend(p, msgs, days):
    """unexplained() over every ledger event (archived months too) from the window's start less the gap."""
    since = _since(days + UNEXPLAINED_GAP_S / 86400)
    return unexplained(msgs, c.ledger_events(p, since=since))


def unexplained_line(u):
    if u["share"] >= UNEXPLAINED_MIN_PCT and u["tokens"] >= UNEXPLAINED_MIN_TOKENS:
        return (f"Unexplained spend: {u['share']:.0f}% (≈ {_human(u['tokens'])} tokens) in {len(u['sessions'])} session(s) "
                f"with no Sampo activity within {UNEXPLAINED_GAP_S // 60} min; top: {u['sessions'][0][:8]}")
    return ""


def _timelines(p, days):
    """T-1083 review: (per session id, all): a turn goes to the task its own session was on; the shared line only
    for a session with no event of its own (sessions running side by side otherwise bill each other's tasks)."""
    by, every = collections.defaultdict(list), []
    for e in c.ledger_events(p, since=_since(days + 2)):
        if e.get("task"):
            row = (str(e.get("ts", ""))[:19], e["task"])
            every.append(row)
            if e.get("session_id"):
                by[e["session_id"]].append(row)
    key = lambda r: r[0]  # noqa: E731
    return {k: sorted(v, key=key) for k, v in by.items()}, sorted(every, key=key)


def _task_for(lines, sid, ts):
    by, every = lines
    return _task_at(by.get(sid) or every, ts)


def _step_keys(step):
    """T-9652: an evidence step is one step or a list of them (several at once); each names its own retry window. A
    step that can't be a dict key (a list, dict or other unhashable value) keys as its str."""
    def key(s):
        try:
            hash(s)
            return s
        except TypeError:
            return str(s)
    return [key(s) for s in step] if isinstance(step, list) else [key(step)]


def retry_windows(p, days):
    """T-1824: {task: [(from, to)]}, each span from a step's failing evidence to its next passing one; a step still
    failing runs on ("~" sorts after every timestamp). Evidence on a later step drops an earlier step's open failure:
    the red run of red→green (a failing test, then the work) or a failure the task moved past isn't a retry. T-9652:
    the steps the event names are never dropped by it, so a list step keeps its own failures."""
    failing, spans = {}, collections.defaultdict(list)
    for e in c.ledger_events(p, since=_since(days + 2)):
        if e.get("event") == "evidence" and e.get("task"):
            d, ts = e.get("data") or {}, str(e.get("ts", ""))[:19]
            steps = _step_keys(d.get("step"))
            named = [s for s in steps if isinstance(s, int)]
            if named:
                for k in [k for k in failing if k[0] == e["task"] and isinstance(k[1], int) and k[1] < max(named)
                          and k[1] not in steps]:
                    del failing[k]
            for step in steps:
                key = (e["task"], step)
                if str(d.get("result", "")).startswith("✗"):
                    failing.setdefault(key, ts)
                elif key in failing:
                    spans[e["task"]].append((failing.pop(key), ts))
    for (task, _), ts in failing.items():
        spans[task].append((ts, "~"))
    return spans


def _retrying(spans, task, ts):
    return any(a <= ts < b for a, b in spans.get(task, ()))


def task_costs(p, days, retry=None):
    """T-1083: input-equivalent tokens per task over the window (what fm cost's by-task table sums). A `retry` Counter
    gets each task's share spent inside its retry windows (T-1824)."""
    folders = _live(project_sources(p))  # T-3938: the sessions run in worktrees and lanes count too; T-10615: so do the other harnesses'
    if not folders:
        return collections.Counter()
    lines, out = _timelines(p, days), collections.Counter()
    spans = retry_windows(p, days) if retry is not None else {}
    for ts, sid, usage in scan(folders, _since(days))[0]:
        task, w = _task_for(lines, sid, ts[:19]) or "(no task)", weighted(usage)
        out[task] += w
        if _retrying(spans, task, ts[:19]):
            retry[task] += w
    return out


def _window():
    """T-2537: the compact window Claude Code runs with (its env, else the user's settings.json env), or None."""
    raw = os.environ.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW")
    if raw is None:
        try:
            home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
            with open(os.path.join(home, "settings.json"), encoding="utf-8") as f:
                raw = ((json.load(f) or {}).get("env") or {}).get("CLAUDE_CODE_AUTO_COMPACT_WINDOW")
        except (OSError, ValueError, AttributeError):
            raw = None
    return parse_tokens(raw) if raw else None


def parse_tokens(v):
    """'200k', '2M' or '150000' as a count; None when it isn't one."""
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([kKmM]?)", str(v).strip())
    return round(float(m[1]) * {"": 1, "k": 1e3, "m": 1e6}[m[2].lower()]) if m else None


def queue_quote(p, order, days=90):
    """T-1878: what the queue will likely cost before it starts: each task's median of finished tasks of its type and
    tier (two or more), summed, beside the last day's spend and the week's usage. A quote only: nothing is refused."""
    from sampo import budget
    costs, done = task_costs(p, days), collections.defaultdict(list)
    for x in c.load_briefs(p):
        if x.status == "done" and costs.get(x.id):
            done[(x.type, x.tier)].append(costs[x.id])
    import statistics  # T-11060: lazy, off SessionStart's path
    med = {k: round(statistics.median(v)) for k, v in done.items() if len(v) >= 2}
    return {"tasks": len(order), "tokens": sum(med.get((b.type, b.tier), 0) for b in order),
            "no_history": [b.id for b in order if (b.type, b.tier) not in med],
            "last_day": sum(task_costs(p, 1).values()),
            "week_used": (budget.forecast().get("seven_day") or {}).get("used")}


def quote_line(q):
    left = q["no_history"]
    return (f"Quote: {q['tasks']} task(s) ≈ {_human(q['tokens'])} tokens (each the median of its type and tier"
            + (f"; no history: {', '.join(left[:5])}{' …' if left[5:] else ''}" if left else "")  # not a list: ends in … when cut
            + f") · last 24 h {_human(q['last_day'])}"
            + (f" · week {q['week_used']:.0f}% used" if q["week_used"] is not None else "")
            + ". A quote: nothing is refused.")


def forecast_task(p, b, costs=None, days=90, briefs=None):
    """T-1083: (median cost, how many) of finished tasks of b's type and tier (two or more), else None. briefs: the
    briefs the caller already loaded (T-4223: a tree's forecasts read them once, not once per child)."""
    costs = task_costs(p, days) if costs is None else costs
    pool = c.load_briefs(p) if briefs is None else briefs
    xs = [costs[x.id] for x in pool if x.status == "done" and x.id != b.id and x.type == b.type
          and x.tier == b.tier and costs.get(x.id)]
    import statistics  # T-11060: lazy, off SessionStart's path
    return (round(statistics.median(xs)), len(xs)) if len(xs) >= 2 else None


CACHE_GROWTH = 1_000_000  # bytes of new transcript before the cached figures are stale…
CACHE_AGE_S = 300  # …or this long


def _cache_path(p):
    # T-1083 review: not in sessions/, where fm watch and the rate-limit readers take any *.json for a session snapshot
    return os.path.join(c.state_dir(), "cache", f"cost-{p.slug}.json")


def _read_cache(p, *, strict=False):
    try:
        with open(_cache_path(p)) as f:
            old = json.load(f)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        if strict:
            raise
        return None
    ok = isinstance(old, dict) and isinstance(old.get("size"), int) and isinstance(old.get("ts"), (int, float)) \
        and isinstance(old.get("costs"), dict)
    if strict and (not ok or not math.isfinite(old["ts"]) or not all(
            type(n) in (int, float) and n >= 0 and math.isfinite(n) for n in old["costs"].values())):
        raise ValueError("invalid cost cache")
    return old if ok else None  # the wrong shape is no cache: rewritten on the next compute


def _transcripts_size(p):
    total = 0
    for root in project_folders(p):
        for d, _, ns in os.walk(root):
            for n in ns:
                if n.endswith(".jsonl"):
                    try:
                        total += os.path.getsize(os.path.join(d, n))
                    except OSError:
                        pass  # T-14883: a transcript that vanished between the listing and the stat no longer counts
    return total


def _fresh(old, size):
    return bool(old) and abs(size - old["size"]) <= CACHE_GROWTH and time.time() - old["ts"] < CACHE_AGE_S


def cache_as_is(p):
    """(costs, made_at): the cost cache as it is, never computed: an empty Counter and None with no cache (T-4223)."""
    old = _read_cache(p)
    return (collections.Counter(old["costs"]), float(old["ts"])) if old else (collections.Counter(), None)


def cached_costs(p, compute=True, refresh=False, *, exact_size=False):
    """task_costs(p, 90) kept in state/cache, keyed by the transcripts' total size: redone only when they changed by
    over ~1 MB or the figures are 5 min old. compute=False: the cache as it is (None when there is none); with
    refresh, a stale cache is redone in a detached `fm cost --refresh-cache` (the Stop hook has 5 s: never inline).
    A launch uses exact_size to refresh even on small appends and reject unreadable cache data."""
    old = _read_cache(p, strict=True) if exact_size else _read_cache(p)
    if not compute:
        if refresh and not _fresh(old, _transcripts_size(p)):
            _refresh_detached(p)
            old = _read_cache(p) if os.environ.get("FOREMAN_NO_BACKGROUND") else old  # inline then: read it back
        return collections.Counter(old["costs"]) if old else None
    size = _transcripts_size(p)
    if _fresh(old, size) and (not exact_size or old["size"] == size):
        return collections.Counter(old["costs"])
    costs = task_costs(p, 90)
    try:
        c.write_atomic(_cache_path(p), json.dumps({"size": size, "ts": time.time(), "costs": dict(costs)}))
    except OSError:
        if exact_size:
            raise  # a launch needs a published revision to verify
    return costs


def sweep(p):
    """T-1810: the Stop hook's detached sweep, for every project (no cap or contract needed): CI on the default branch
    and a changed setup (fmforesight), then usage burn (T-1800), whose account-wide scan runs at most every 10 min
    unless the setup just changed."""
    if c.launch_paused(p):
        return
    try:
        from sampo import foresight
        changed = foresight.refresh(p)
    except Exception:
        changed = False
    try:
        fresh = not changed and time.time() - os.path.getmtime(_burn_path()) < 600
    except OSError:
        fresh = False
    if not fresh and not c.launch_paused(p):
        write_burn(burn_findings())


def sweep_detached(p):
    """Spawn fm cost --sweep at most every SWEEP_EVERY per project: one stat per Stop hook otherwise."""
    from sampo import foresight
    c.schedule_observer(p, "sweep", foresight.SWEEP_EVERY, "cost", "--sweep")


def _refresh_detached(p):
    if os.environ.get("FOREMAN_NO_BACKGROUND"):  # tests: inline, so the figure is there for the next call
        cached_costs(p)
        return
    import subprocess
    stamp = _cache_path(p) + ".spawned"  # T-1158: one detached refresh a minute, not one per Stop hook
    try:
        if time.time() - os.path.getmtime(stamp) < 60:
            return
    except OSError:
        pass
    try:
        os.makedirs(os.path.dirname(stamp), exist_ok=True)
        open(stamp, "w").close()
    except OSError:
        pass
    try:
        subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "cost", "--refresh-cache"], cwd=p.root,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        pass


def check_cap(p, b, costs=None, held=False, *, preview=False):
    """T-1127: whether b's cost cap is hit. The first time, cap_hit=<the cap> goes on the brief, so every dispatcher
    (c.waits_on_user: the drive, fm run, fm next, lanes) holds the task until its cost_cap changes. held: the caller
    already holds the project lock (the Stop hook does)."""
    cap = parse_tokens(b.meta.get("cost_cap"))
    if not cap:
        return False
    if str(b.meta.get("cap_hit")) == str(b.meta["cost_cap"]):
        return True
    if costs is None:
        costs = cached_costs(p, compute=False) if preview else cached_costs(p, compute=False, refresh=True)
    spent = (costs or {}).get(b.id, 0)
    if spent < cap:
        return False
    if preview:
        return True
    import contextlib
    with (contextlib.nullcontext() if held else c.lock(p.dir)):
        x = c.find_brief(p, b.id)
        if x is not None:
            x.meta["cap_hit"] = x.meta["cost_cap"]
            x.append_log(f"cost cap hit: {_human(spent)} of {_human(cap)}")
            c.save_brief(p, x)
    c.log_event(p, "cost_cap_hit", task=b.id, data={"spent": spent, "cap": cap})
    b.meta["cap_hit"] = b.meta["cost_cap"]
    return True


def cost_line(p, b):
    """T-1083: 'Cost: forecast ≈ N (median of K FEATURE M), cap C, spent S' for a brief's readers; '' with neither a
    forecast nor a cap. Only a task with a cap pays for fresh figures; the rest read the cache, or say nothing."""
    cap = parse_tokens(b.meta.get("cost_cap"))
    try:
        costs = cached_costs(p, compute=bool(cap))
        fc = forecast_task(p, b, costs) if costs else None
    except Exception:  # a report: never stops the command it rides on
        return ""
    if not cap and not fc:
        return ""
    return "Cost: " + ", ".join(filter(None, [
        f"forecast ≈ {_human(fc[0])} (median of {fc[1]} {b.type} {b.tier}{', rough' if fc[1] < 5 else ''})" if fc else "",
        f"cap {_human(cap)}" if cap else "", f"spent {_human(costs.get(b.id, 0))}" if costs else ""]))


def child_spend(task=None, days=90, project=None):
    """T-8635: the paid children's spend rows (the ones with a role: builders, fixers, judges, planners, research, cards,
    moons), summed per role for one task (its id) or, with task None, over every role-tagged row. A row's usd is the
    child's own total_cost_usd (the CLI prices cache reads and writes inside it, so nothing is re-priced); a row with no
    usd or only a budget estimate counts as unpriced. Report estimates separately. cache_billed counts the rows whose envelope gave that total. Returns
    {task, usd, estimated_usd, rows, unpriced, roles: {role: {usd, estimated_usd, rows, unpriced, cache_billed, use: {input, output, cache_read,
    cache_write}}}}."""
    from sampo import budget
    kinds = ("input", "output", "cache_read", "cache_write")
    roles, rows = {}, 0
    for e in budget.ledger(days, limit=None):
        if project is not None and e.get("project") != project:
            continue  # task numbers are only unique within a project
        if not e.get("role") or (task is not None and e.get("task") != task):
            continue
        rows += 1
        r = roles.setdefault(str(e["role"]), {"usd": 0.0, "estimated_usd": 0.0, "rows": 0, "unpriced": 0, "cache_billed": 0,
                                              "use": dict.fromkeys(kinds, 0)})
        r["rows"] += 1
        priced = isinstance(e.get("usd"), (int, float)) and not isinstance(e["usd"], bool)
        if priced:
            r["estimated_usd" if e.get("estimated") else "usd"] += e["usd"]
        r["estimated_usd"] += e.get("assumed_usd") or 0  # what the caps count for a cost nobody knows
        if not priced or e.get("estimated"):
            r["unpriced"] += 1
        r["cache_billed"] += bool(e.get("cache_billed"))
        use = e.get("use") if isinstance(e.get("use"), dict) else {}
        for k in kinds:
            v = use.get(k)
            if isinstance(v, int) and not isinstance(v, bool):
                r["use"][k] += v
    for r in roles.values():
        r["usd"] = round(r["usd"], 4)
        r["estimated_usd"] = round(r["estimated_usd"], 4)
    return {"task": task, "usd": round(sum(r["usd"] for r in roles.values()), 4), "rows": rows,
            "estimated_usd": round(sum(r["estimated_usd"] for r in roles.values()), 4),
            "unpriced": sum(r["unpriced"] for r in roles.values()), "roles": roles}


def child_spend_text(spend):
    """T-8635: the `Spend by task` line of child_spend ('' when no child row exists)."""
    if not spend["rows"]:
        return ""
    one = lambda role, r: (f"{role} ${r['usd']:.2f} ({r['rows']} row{'s' if r['rows'] != 1 else ''}"
                           + (f", {r['unpriced']} unpriced" if r["unpriced"] else "")
                           + (f", ${r['estimated_usd']:.2f} estimated" if r.get("estimated_usd") else "")
                           + f", cache billed on {r['cache_billed']} of {r['rows']})")
    return ("Spend by task: " + " · ".join(one(k, v) for k, v in sorted(spend["roles"].items()))
            + f" · total ${spend['usd']:.2f}")


def _task(args, p, cli):
    b = cli.need_brief(p, args.task)
    retry = collections.Counter()
    costs = task_costs(p, 90, retry)
    spent, fc, cap = costs[b.id], forecast_task(p, b, costs), parse_tokens(b.meta.get("cost_cap"))
    text = (f"{b.id} [{b.type} {b.tier}]: spent {_human(spent)}"
            + (f", retry {_human(retry[b.id])} ({100 * retry[b.id] / spent:.0f}%: fixing failed steps)"
               if retry[b.id] else "") + (f", cap {_human(cap)}" if cap else "")
            + (f", forecast {_human(fc[0])} (median of {fc[1]} finished {b.type} {b.tier} tasks)" if fc
               else ", no forecast (needs two finished tasks of the same type and tier)"))
    kids = child_spend(b.id, project=p.slug)  # T-8635: the task's paid children, from the spend ledger
    if kids["rows"]:
        text += "\n" + child_spend_text(kids)
    return cli.out(args, {"task": b.id, "spent": round(spent), "retry": round(retry[b.id]), "cap": cap,
                            "forecast": fc and fc[0], "children": kids}, text)


def _share_line(share):
    ours = {k: v for k, v in share.items() if k != "all" and not k.startswith("fm:") and v}
    if not share["all"] or not ours:
        return ""
    pct = lambda v: f"{100 * v / share['all']:.1f}%"
    verbs = sorted(((k[3:], v) for k, v in share.items() if k.startswith("fm:")), key=lambda x: -x[1])[:5]
    return (f"\nForeman's own share of what entered the context (tool results and attachments, "
            f"{_human(share['all'])} characters): {pct(sum(ours.values()))} · "
            + " · ".join(f"{k} {pct(v)}" for k, v in sorted(ours.items(), key=lambda x: -x[1]))
            + ("\nfm output by verb: " + " · ".join(f"{k} {pct(v)}" for k, v in verbs) if verbs else ""))


def closed_by_week(p):
    """T-4704: {ISO week: tasks closed done in it}, from the briefs' logs (a task folded into another has no close of
    its own)."""
    from sampo import outcomes
    out = collections.Counter()
    for b in c.load_briefs(p, include_archive=True):
        if b.status == "done" and not b.meta.get("done_in") and (wk := _iso_week(outcomes.done_at(b))):
            out[wk] += 1
    return out


def context_weeks(msgs, ctx, closed):
    """T-4704: per ISO week {replies, cache_read_per_reply, new_per_reply, closed, replies_per_closed (None without a
    closed task), sources (characters by source), share (percent by source), big (results over BIG_RESULT)}.
    Cache reads are the standing context re-read on every reply: the per-reply figure is its size, the replies per
    closed task how often it is re-read for one piece of work."""
    reads = collections.defaultdict(lambda: [0, 0, 0])
    for ts, _, usage in msgs:
        if wk := _iso_week(ts):
            r = reads[wk]
            r[0] += 1
            r[1] += usage.get("cache_read_input_tokens") or 0
            r[2] += (usage.get("input_tokens") or 0) + (usage.get("cache_creation_input_tokens") or 0)
    out = {}
    for wk in sorted(set(reads) | set(ctx)):
        n, cache, new = reads.get(wk, (0, 0, 0))
        src = {k: v for k, v in (ctx.get(wk) or {}).items() if not k.startswith("#") and v}
        total, done = sum(src.values()) or 1, closed.get(wk, 0)
        out[wk] = {"replies": n, "cache_read_per_reply": round(cache / n) if n else None,
                   "new_per_reply": round(new / n) if n else None, "closed": done,
                   "replies_per_closed": round(n / done, 2) if done and n else None,
                   "sources": dict(sorted(src.items(), key=lambda kv: -kv[1])),
                   "share": {k: round(100 * v / total, 1) for k, v in sorted(src.items(), key=lambda kv: -kv[1])},
                   "big": int((ctx.get(wk) or {}).get("#big", 0))}
    return out


def context_text(weeks, top=6):
    """T-4704: the section's lines, one per week: numbers and tool names, never a transcript's words."""
    if not weeks:
        return ""
    dash = lambda v: "-" if v is None else _human(v)
    rows = []
    for wk, w in weeks.items():
        per = w["replies_per_closed"]
        rows.append(f"  {wk}: {w['replies']} replies · cache reads {dash(w['cache_read_per_reply'])}/reply · "
                    f"new {dash(w['new_per_reply'])}/reply · replies per closed task "
                    + ("-" if per is None else f"{per:g} ({w['closed']} closed)") + " · "
                    + " · ".join(f"{k} {v:.0f}%" for k, v in list(w["share"].items())[:top])
                    + f" · results {w['big']} over {BIG_RESULT} chars")
    return ("\nWhere the context comes from, by ISO week (cache reads: the standing context re-read on every reply):\n"
            + "\n".join(rows))


def lead_cache_read(folder, first=None, now=None):
    """T-5769: the lead's cache-read tokens per turn (the median), for the 24 h before and the 24 h after the keeper's
    first compact (`first`, epoch seconds); with none yet, the last 24 h. The lead is the main thread: a subagent's
    turns are left out. Medians, so one long turn doesn't move the figure."""
    now, day = now or time.time(), 86400
    since = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime((first - day) if first else now - day))
    reads = []
    for ts, _, u, *_k in scan(_live([folder] if isinstance(folder, str) else folder), since, sidechains=False)[0]:
        t = _epoch(ts)
        if t is not None:
            reads.append((t, u.get("cache_read_input_tokens") or 0, u.get("cache_creation_input_tokens") or 0))

    def side(lo, hi):
        rows = [(r, w) for t, r, w in reads if lo <= t < hi]
        import statistics  # T-11060: lazy, off SessionStart's path
        med = lambda vals: int(statistics.median(vals)) if vals else None  # noqa: E731
        return {"turns": len(rows), "median_cache_read": med([r for r, _ in rows]),
                "median_cache_creation": med([w for _, w in rows])}
    if not first:
        return {"first_compact": None, "last_24h": side(now - day, now + 1)}
    before, after = side(first - day, first), side(first, first + day)
    change = None
    if before["median_cache_read"] and after["median_cache_read"] is not None:
        change = round((after["median_cache_read"] - before["median_cache_read"]) * 100 / before["median_cache_read"], 1)
    return {"first_compact": first, "before": before, "after": after, "change_pct": change}


def _lead(folder, cli, args):
    from sampo import keeper
    r = lead_cache_read(folder, keeper.first_compact())
    if not r["first_compact"]:
        d = r["last_24h"]
        return cli.out(args, r, f"Lead cache read per turn, last 24 h: {d['median_cache_read']} (median of {d['turns']} "
                                f"turns), cache creation {d['median_cache_creation']}; no compact by the keeper yet, so "
                                "nothing to compare.")
    b, a = r["before"], r["after"]
    return cli.out(args, r, f"Lead cache read per turn (median), 24 h each side of the keeper's first compact: before "
                            f"{b['median_cache_read']} ({b['turns']} turns), after {a['median_cache_read']} ({a['turns']} turns)"
                            + (f", {r['change_pct']:+}%." if r["change_pct"] is not None else ".")
                            + f" With cache creation per turn (median) before {b['median_cache_creation']}, after "
                              f"{a['median_cache_creation']}: a compact rewrites the cache once, so it shows here.")


PER_LANE_ROLES = ("lead", "builder", "reviewer", "fixer", "rival", "card", "other")
PER_LANE_KINDS = {"input": "input_tokens", "cache_read": "cache_read_input_tokens",
                  "cache_write": "cache_creation_input_tokens", "output": "output_tokens"}
PER_LANE_WEIGHT = {"input": 1, "cache_read": 0.1, "cache_write": 1.25, "output": 5}  # WEIGHTS, by the short names
PER_LANE_BASELINE = "cost-per-lane-baseline.json"
PER_LANE_MAX_BYTES = 50 << 20  # a subagent transcript larger than this is a run with no tokens read (shown, not read)
PER_LANE_LOOKBACK_DAYS = 7  # a landed lane's work began before the window: its events are read this much earlier
PER_LANE_PROMPT_BYTES = 256 << 10  # how much of a run's transcript is read for the prompt that started it
TRUNK_MERGE = re.compile(r"Merge (T-\d+(?:[\s,&]+T-\d+)*)\b")  # the subject of a landing's merge commit


def _tids(task):
    return [t.strip() for t in str(task or "").split(",") if t.strip()]


def _share_new():
    return {**{k: 0.0 for k in PER_LANE_KINDS}, "turns": 0.0, "models": {}}


def _lane_tokens(usage):
    """Keep the four disjoint totals. one_hour is the part of cache_write priced at twice input."""
    tokens = {}
    for k, name in PER_LANE_KINDS.items():
        value = _counter(usage.get(name))
        if value is None:
            return None
        tokens[k] = value
    hours = one_hour(usage)
    if hours is None:
        return None
    if hours:
        tokens["one_hour"] = hours
    return tokens


def _usage_rank(tokens):
    """Prefer one complete observation, never a synthetic mix of maxima from different blocks.
    Break equal token counts by input-equivalent usage. Exact ties retain the first observation."""
    return (sum(tokens[k] for k in PER_LANE_KINDS), equiv(tokens)) if tokens is not None else (-1, 0)


def _share_add(rec, usage, model, f=1.0):
    """Add f of one reply's usage (and of its turn, under its model) to a role's share of a lane."""
    tokens = _lane_tokens(usage)
    if tokens is None:
        return
    for k, value in tokens.items():
        rec[k] = rec.get(k, 0.0) + f * value
    if usage.get("thinking"):  # T-6124: the output of a reply that holds a thinking block (_replies marks it)
        rec["thinking_out"] = rec.get("thinking_out", 0.0) + f * tokens["output"]
    rec["turns"] += f
    if "tool_calls" in usage:  # T-6015: a subagent reply's tool calls (_replies counts them); a lead reply has none
        rec["tool_calls"] = rec.get("tool_calls", 0.0) + f * usage["tool_calls"]
    if model:
        rec["models"][model] = rec["models"].get(model, 0) + f


def equiv(rec):
    """A share in input-equivalent tokens. One-hour writes replace the ordinary write weight."""
    return (sum(rec.get(k, 0) * w for k, w in PER_LANE_WEIGHT.items())
            + rec.get("one_hour", 0) * (WRITE_1H - PER_LANE_WEIGHT["cache_write"]))


_equiv = equiv  # the old name (T-5973)


def _role_of(agent_type):
    from sampo import spawn
    return {"builder": "builder", "reviewer": "reviewer", "fixer": "fixer"}.get(spawn.base_type(agent_type) or "", "other")


def transcript_roots(folders):
    """A ledger path must resolve inside one of these project folders, including lanes and worktrees."""
    from pathlib import Path
    # project_folders excludes linked entries. Resolve the shared projects parent once, even for thousands of lanes.
    parents, roots = {}, set()
    for folder in folders:
        parent, name = os.path.split(folder)
        if parent not in parents:
            parents[parent] = Path(os.path.realpath(parent))
        roots.add(parents[parent] / name)
    return roots


def _safe(path, roots, limit=None):
    """A regular transcript in the project family within the reader's size limit."""
    from pathlib import Path
    try:
        real = os.path.realpath(str(path))
        if roots.isdisjoint(Path(real).parents):
            return None
        info = os.stat(real)
        if not stat.S_ISREG(info.st_mode) or info.st_size > (PER_LANE_MAX_BYTES if limit is None else limit):
            return None
        return real
    except (OSError, ValueError):
        return None


def _prompt_tasks(path, roots, bound):
    """[task] a run's first user message names, from the head of its transcript: the briefs it is told to read
    (audits/T-X.review.md, T-X.builder.md), else the lane worktree it names (worktree-agent-ID, via `bound`), else the
    first T-X in it; [] when it names none or can't be read."""
    real = _safe(path, roots)
    text = ""
    if real:
        try:
            with open(real, "rb") as f:
                head = f.read(PER_LANE_PROMPT_BYTES).decode("utf-8", errors="replace")
        except OSError:
            head = ""
        for line in head.splitlines():
            try:
                e = json.loads(line)
            except ValueError:  # a line the read cut
                continue
            if not isinstance(e, dict) or e.get("type") != "user":
                continue
            m = e.get("message")
            content = m.get("content") if isinstance(m, dict) else None
            if isinstance(content, list):
                content = "\n".join(x.get("text") or "" for x in content if isinstance(x, dict) and x.get("type") == "text")
            if isinstance(content, str) and content.strip():
                text = content
                break
    briefs = list(dict.fromkeys(re.findall(r"audits/(T-\d+)\.[a-z]+\.md", text)))
    if briefs:
        return briefs
    for w in re.findall(r"worktree-agent-([A-Za-z0-9]+)", text):
        if bound.get(w):
            return bound[w]
    m = re.search(r"\bT-\d+\b", text)
    return [m[0]] if m else []


def _squash_files(root, commits):
    """Read exact commits in bounded batches. An incomplete read makes attribution unavailable."""
    files = {}
    for offset in range(0, len(commits), 256):
        batch = commits[offset:offset + 256]
        if any(not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", sha) for sha in batch):
            return None
        # Like diff-tree --root, include root changes and ignore merge diffs. -z: git quotes names with tabs, quotes or
        # newlines unless it is given, and each header is %x01 and the sha.
        raw = c._git(root, "log", "--no-walk=unsorted", "--diff-merges=off", "--no-renames",
                     "--root", "-z", "--name-only", "--format=%x01%H", *batch, timeout=30, fail=None)
        records = c.git_log_names(raw)
        if records is None or len(records) != len(batch):
            return None
        for expected, (sha, names) in zip(batch, records):
            if sha != expected:
                return None
            files[sha] = names
    return files


def _trunk_merges(p, floor):
    """([([task], second)] one per trunk landing since `floor` (UTC ISO), the first-parent commits there), or None when git
    can't read the log. A landing is its merge commit on the trunk: a lane landed twice or reverted is one task there.
    T-6345: a squash landing (its subject ends "(T-ID)") is a landing too, but names its task only when that task's ledger
    touched one of its files (core.squash_task). Empty changes are not landings. A nonempty unowned change counts
    without a task."""
    root = c.main_worktree(p.root) or p.root
    r = c._git(root, "log", "--first-parent", "-n", "20000", "--format=%ct%x09%H%x09%s", "HEAD", timeout=60, proc=True)
    # no --since: git stops at the first commit it finds older, and a commit dated out of order would hide those below it
    if r.returncode != 0:
        return None
    rows = []
    for line in r.stdout.split("\n"):
        ts, _, rest = line.partition("\t")
        sha, _, subject = rest.partition("\t")
        if not ts.isdigit() or c.iso(int(ts))[:19] < floor[:19]:
            continue
        rows.append((sha, subject, c.iso(int(ts))[:19]))
    # T-7686: one kind-filtered ledger read for the squash landings' tasks, not the last TASK_WINDOW lines
    touched = c.squash_touches(p, [subject for _, subject, _ in rows])
    changes = _squash_files(root, [sha for sha, subject, _ in rows
                                   if not TRUNK_MERGE.match(subject) and c.SQUASH_LANDING.search(subject)])
    if changes is None:
        return None
    merges = []
    for sha, subject, when in rows:
        if m := TRUNK_MERGE.match(subject):
            merges.append((re.findall(r"T-\d+", m[1]), when))
        elif files := changes.get(sha):
            merges.append(([t] if (t := c.squash_task(subject, files, touched)) else [], when))
    return merges, len(rows)


def _replies(path, roots=None, *, limit=None):
    """[(usage, model)] of one transcript, a reply once per message id; None when `roots` is given and the file is not
    under it, is over PER_LANE_MAX_BYTES or can't be read (_safe)."""
    try:
        if roots is not None:
            path = _safe(path, roots, limit)
            if path is None:
                return None
        seen, thinks, tools = {}, set(), {}
        with open(path, encoding="utf-8", errors="replace") as f:
            for n, line in enumerate(f):
                if '"usage"' not in line:
                    continue
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                m = e.get("message") if isinstance(e, dict) and e.get("type") == "assistant" else None
                if isinstance(m, dict) and isinstance(m.get("usage"), dict):
                    mid = m.get("id")
                    if not isinstance(mid, (str, int)) or not mid:
                        mid = ("line", n)
                    if mid not in seen or _usage_rank(_lane_tokens(m["usage"])) > _usage_rank(_lane_tokens(seen[mid][0])):
                        seen[mid] = (m["usage"], str(m.get("model") or ""))
                    blocks = m.get("content")
                    if isinstance(blocks, list) and any(isinstance(x, dict) and x.get("type") in ("thinking", "redacted_thinking")
                                                        for x in blocks):
                        thinks.add(mid)  # T-6124: the reply holds a thinking block (cost --by-effort's thinking share)
                    if isinstance(blocks, list):  # T-6015: a reply is written one block per line; its tool calls are the distinct ids
                        tools.setdefault(mid, set()).update(x["id"] for x in blocks if isinstance(x, dict)
                                                            and x.get("type") == "tool_use" and isinstance(x.get("id"), str))
        return [({**u, "thinking": k in thinks, "tool_calls": len(tools.get(k, ()))}, model) for k, (u, model) in seen.items()]
    except (OSError, ValueError):
        return None


def _reads(path, roots):
    """Read paths and shell read estimates in one safe transcript, once per tool_use id. Shell probes get a
    non-path marker so they count towards calls but never towards the path-based explore share."""
    real = _safe(path, roots)
    if real is None:
        return None
    seen = {}
    try:
        with open(real, encoding="utf-8", errors="replace") as f:
            for n, line in enumerate(f):
                if '"Read"' not in line and '"Bash"' not in line:
                    continue
                try:
                    e = json.loads(line)
                except (ValueError, RecursionError):
                    return None  # a truncated tool row is not evidence of an exact count
                m = e.get("message") if isinstance(e, dict) and e.get("type") == "assistant" else None
                for blk in (m.get("content") if isinstance(m, dict) and isinstance(m.get("content"), list) else ()):
                    if not isinstance(blk, dict) or blk.get("type") != "tool_use" or not isinstance(blk.get("input"), dict):
                        continue
                    key = blk.get("id")
                    if not isinstance(key, str) or not key:
                        key = (n, len(seen))
                    inp = blk["input"]
                    if blk.get("name") == "Read" and isinstance(inp.get("file_path"), str) and inp["file_path"]:
                        seen[key] = inp["file_path"]
                    elif blk.get("name") == "Bash" and isinstance(inp.get("command"), str) and _program(inp["command"]) in (
                            "cat", "bat", "head", "tail", "less", "more", "nl", "sed", "awk", "grep", "rg"):
                        seen[key] = None
    except (OSError, ValueError):
        return None
    return list(seen.values())


_NAMED = re.compile(r"\bT-\d+\b|\bagent-[A-Za-z0-9]+")  # T-8669: a task id, or a builder's worktree (agent-<id>)


def _tool_names(content):
    """T-8669: the task ids and agent-<id> worktree names that the tool calls of one reply's content blocks carry in their
    inputs (a sampo verb with T-N, a lane path, a git -C worktree path): the evidence of which lane the reply served."""
    names = set()
    for blk in content if isinstance(content, list) else ():
        if isinstance(blk, dict) and blk.get("type") == "tool_use" and isinstance(blk.get("input"), dict):
            names.update(_NAMED.findall(json.dumps(blk["input"], ensure_ascii=False)))
    return frozenset(names)


def _subagent_path(path, roots):
    """A subagents directory counts below the transcript root. An ancestor may have that name too."""
    if os.sep + "subagents" + os.sep not in path:
        return False
    for root in roots:
        prefix = os.path.join(root, "")
        if path.startswith(prefix):
            return "subagents" in path[len(prefix):].split(os.sep)[:-1]
    return True


def lead_reply(path, e, since, *, roots=()):
    """(key, (ts, usage, model, names)) when the transcript entry `e` of file `path` is one of the lead's own replies on or
    after `since` (a subagent's file, a non-reply, and an older one are not), else None. The key is the message id: one reply
    is written once per content block, and across a resumed session's files (T-5973: shared with targets.py's one walk);
    `names` (T-8669) are the task ids and agent-<id> names this block's tool calls carry: keep_reply unions a reply's blocks."""
    m = e.get("message")
    if e.get("isSidechain") or _subagent_path(path, roots) or e.get("type") != "assistant" or not isinstance(m, dict) \
            or not isinstance(m.get("usage"), dict) or str(e.get("timestamp") or "")[:19] < since[:19]:
        return None
    from sampo import budget
    # Filename fallback is only for older rows without an explicit session.
    sid = e["sessionId"] if "sessionId" in e else os.path.splitext(os.path.basename(path))[0]
    key = budget.session_hash(sid)
    ts, mid = str(e["timestamp"]), m.get("id")
    row = (ts, m["usage"], str(m.get("model") or ""), _tool_names(m.get("content")), key)
    if isinstance(mid, str) and mid:
        return mid, row
    # Legacy lead fallback. A path and timestamp cannot deduplicate a worker's repeated blocks or copies.
    return (path, ts), (*row, False)


def keep_reply(seen, got, *, final_block=False):
    """Union the tool names. Charge the largest usage or measure the most recent block (T-7353)."""
    key, val = got
    old = seen.get(key)
    if old is None:
        seen[key] = val
        return
    if final_block:
        # A later file can be an older export. On equal timestamps retain the last block
        # in the sorted walk, including split messages with the same timestamp.
        best = val
        if old[0] != val[0]:
            earlier, current = _epoch(old[0]), _epoch(val[0])
            if earlier is not None and (current is None or earlier > current):
                best = old
    else:
        best = max((old, val), key=lambda row: _usage_rank(_lane_tokens(row[1])))
    seen[key] = (*best[:3], old[3] | val[3], *best[4:])


def lead_replies(folder, since, *, final_block=False, streaks=None, workers=()):
    """Top-level replies once per message ID. (ts, usage, model, names, session hash), plus False if no ID."""
    seen = {}
    folders = [folder] if isinstance(folder, str) else sorted(folder)  # keep tied observations deterministic
    from sampo import budget
    shapes = {}
    for path, e in _entries(_live(folders), since, need='"usage"' if streaks is None else None,
                            skip_subagents=True, lead_context=streaks is not None):
        if streaks is not None:
            if e.get("isSidechain") or any(e.get(k) for k in ("agentId", "agent_id", "agentType", "agent_type")):
                continue
            if workers:
                sid = e.get("sessionId") or os.path.splitext(os.path.basename(path))[0]
                if budget.session_hash(sid) in workers:
                    continue
        got = lead_reply(path, e, since, roots=folders)  # its subagent check stays as the backstop
        if got:
            keep_reply(seen, got, final_block=final_block)
        if streaks is not None:
            _read_shape(shapes, path, e, since)
    if streaks is not None:
        streaks.extend(_investigations(shapes, seen))
    return list(seen.values())


_lead_replies = lead_replies  # the old name (T-5973)


def _merge_receipts(lanes, receipts, role):
    """Show all tokens per lane. Keep a separate share to price only the subagent tokens by model."""
    base = {}
    for t, receipt in receipts.items():
        if t not in lanes:
            continue
        if role in lanes[t]:
            base[t] = dict(lanes[t][role])
        rec = lanes[t].setdefault(role, _share_new())
        for k in PER_LANE_KINDS:
            rec[k] += receipt["tokens"][k]
    return base


def _lane_spend(p, days, landed, since):
    """Join a headless fixer, rival or card author by launch, once. pilot_fix summarizes the same fixer runs.
    Without a launch key an older row may already be in the lead transcript. Report the gap."""
    from sampo import budget
    paid = {role: {} for role in ("fixer", "rival", "card")}
    cards, sessions, unmatched, unbound = {}, {}, collections.Counter(), set()
    if landed:
        # Local ledger days can straddle the UTC cutoff. Select exact times below.
        for row in budget.ledger(math.ceil(days) + PER_LANE_LOOKBACK_DAYS + 2, limit=None):
            role = row.get("role")
            if row.get("project") != p.slug or role not in ("fixer", "rival", "card", "card-fill", "checklist", "playbook-eval"):
                continue
            t, ts = row.get("task"), str(row.get("ts") or "")[:19]
            key = row.get("session_hash")
            matched = isinstance(key, str) and re.fullmatch(r"[0-9a-f]{24}", key)
            if role in ("checklist", "playbook-eval") or not isinstance(t, str) or t not in landed or not since <= ts <= landed[t]:
                # A project-wide child can name a task in a tool call. Never price its transcript as lead work.
                if matched and role in ("card", "checklist", "playbook-eval"):
                    unbound.add(key)
                continue
            use = row.get("use") if isinstance(row.get("use"), dict) else {}
            counts = {k: n for k in PER_LANE_KINDS if type(n := use.get(k)) is int and 0 <= n < 2**53}
            if role == "card-fill":
                if row.get("local") is True and row.get("usd") == 0:
                    # Route provenance decides this. A local profile may have a Claude alias.
                    _share_add(cards.setdefault(t, _share_new()), {PER_LANE_KINDS[k]: n for k, n in counts.items()}, "local")
                continue
            if not matched:
                unmatched[role] += 1
                continue
            if key in sessions:
                continue
            price = row.get("usd")
            known = _finite(price) and price >= 0 and not row.get("estimated")
            rec = paid[role].setdefault(t, _review_new())
            # T-10885. An interrupted child can leave messages but no usage envelope.
            # Take only the missing counts from this launch. Its price remains the recorded one.
            sessions[key] = None if any(counts.values()) else (ts, rec["tokens"])
            _review_add(rec, {
                **{field: counts.get(k) for k, field in REVIEW_TOKENS},
                "model": row.get("model"), "usd": price if known else None})
    for key in unbound:
        sessions.setdefault(key, None)
    return paid, cards, sessions, unmatched


_BUILDER_RUNS = ("run_lane", "run_serial", "run_session")


def _builder_windows(runs, landed):
    """T-6071. One actual dispatch and its matching stop, never a route, folder or spend estimate.
    Reusing a hash, a contradictory envelope or an orphan stop leaves no unique owner."""
    windows = {}
    for key, rows in runs.items():
        if len(rows) != 2:
            continue
        launch, stop = rows
        tid = launch.get("task")
        if (launch["event"] == "run_session" or stop["event"] != "run_session"
                or not isinstance(tid, str) or tid not in landed or stop.get("task") != tid
                or stop["data"].get("session_mismatch")):
            continue
        start, end = c.parse_ts(launch.get("ts")), c.parse_ts(stop.get("ts"))
        landing = c.parse_ts(landed[tid] + "Z")
        if start and end and landing and start <= end:
            windows[key] = (tid, start, min(end, landing))
    return windows


def _builder_turn(window, ts):
    try:
        # Ledger bounds have second precision. Compare instants, not local wall clocks.
        at = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).replace(microsecond=0)
    except (ValueError, OverflowError):
        return False
    return at.tzinfo is not None and window[1] <= at <= window[2]


def _record_landings(landed, tasks, ts):
    for tid in tasks:
        landed[tid] = max(landed.get(tid, ""), ts)


def landing_times(p, floor, ledger=None):
    """Latest landing per task, including tasks without attributable role costs. A readable empty log wins."""
    trunk = _trunk_merges(p, floor)
    if trunk is not None:
        landed = {}
        for tasks, ts in trunk[0]:
            _record_landings(landed, tasks, ts)
        return landed, {"source": "git", "merges": len(trunk[0]), "tasks": len(landed)}
    if ledger is None:  # per_lane already collected these alongside its other events
        ledger = {}
        for e in c.ledger_events(p, ("lane_landed",), since=floor):
            if isinstance(e, dict) and e.get("event") == "lane_landed" and (ts := str(e.get("ts") or "")[:19]) >= floor:
                _record_landings(ledger, _tids(e.get("task")), ts)
    return dict(ledger), {"source": "ledger", "merges": 0, "tasks": 0}


def per_lane(p, days, now=None, lead_replies=None):
    """T-5950: the tokens of each lane that landed in the window, by role. A lane landed once per task: its `Merge T-X`
    commit on the main checkout's HEAD first-parent line in the window (a re-landed or reverted lane is one; the ledger's
    lane_landed count is returned beside it, and stands in only when git can't read the log). The lead's share is each
    of its replies (the main project's transcripts, whatever worktree this runs from) between the lane's start (its
    first lane_new, focus or run event) and its landing, split among the lanes open then; the builder's, reviewer's and
    fixer's are their own runs (the ledger's `subagent` events name each run's transcript). A run belongs to the lane of
    the first of: the task its agent id was bound to (reviewer_bound, a builder's mark, a lane_builder worktree path, the
    worktree in its transcript's path), the task its first message names (a brief file, a lane worktree, a bare T-X), the
    task the stop recorded (the lead's focus then: a guess). Runs and lead replies that fit no landed lane are returned
    under `unattributed`, never dropped. {days, landed, git: {source, merges, tasks}, ledger: {tasks, events}, lanes:
    {task: {role: share}}, median: {role: {n, input, cache_read, cache_write, output, equiv}}, unattributed: {subagents:
    [...], lead: share}}; a share is the four token kinds, `turns`, `models` (turns by model). `lead_replies` is a
    caller's own read of the lead's replies (T-5973: targets.py reads each transcript once for three readers): the
    `[(ts, usage, model, names, session hash)]` that `lead_replies()` returns, trimmed here to the window; None reads them itself.
    T-8669: a lead reply is charged to the landed lanes (open then) that its own tool calls name, split among them; a reply
    that names none inside a lane's window is `lead_overhead` (a share, reported apart), outside every window it stays
    under `unattributed`. T-5960: lead_turns_per_lane counts a reply in overlapping landing windows once, including
    overhead. Missing lead transcripts or missing lane windows cannot establish a zero rate."""
    since = _since(days + PER_LANE_LOOKBACK_DAYS)
    floor = _since(days)
    kinds = ("lane_landed", "lane_new", "lane_builder", "focus", "builder_mark", "subagent", "reviewer_bound",
             "lane_workset", "review_cost", "finish", *_BUILDER_RUNS)
    events = [e for e in c.ledger_events(p, kinds, since=since) if isinstance(e, dict)]
    runs = collections.defaultdict(list)
    ledger, ledger_events, start, bound, began = {}, 0, {}, {}, set()
    explorer, reads = {}, {}  # T-6062: each lane's last `lane_workset` event, and its builders' Read paths
    reviews = {}  # T-7146: each task's `review_cost` events (the pilot's reviewers, run as `claude -p`)
    for e in events:
        ts, d, kind = str(e.get("ts") or "")[:19], e.get("data") if isinstance(e.get("data"), dict) else {}, e.get("event")
        if kind in _BUILDER_RUNS:
            key = d.get("session_hash")
            if isinstance(key, str) and re.fullmatch(r"[0-9a-f]{24}", key):
                runs[key].append(e)
            continue  # do not change lane windows or infer a lead focus from a worker
        tids = _tids(e.get("task"))
        if kind == "finish":  # the first-pass denominator for embedding, never a lane start
            continue
        if kind == "lane_workset":  # the explorer's own record: it neither starts a lane nor binds a run
            for t in tids:
                explorer[t] = d
            continue
        if kind == "review_cost":  # T-7146: no subagent transcript holds these runs, so they join the reviewer share here
            for t in tids:
                _review_add(reviews.setdefault(t, _review_new()), d)
            continue
        if kind == "lane_landed":
            if ts >= floor:
                _record_landings(ledger, tids, ts)
            ledger_events += ts >= floor
            continue
        for t in tids:
            start[t] = min(start.get(t, ts), ts)
        if kind in ("lane_new", "focus"):
            began.update(tids)
        if kind == "reviewer_bound" and d.get("agent_id") and tids:
            bound.setdefault(str(d["agent_id"]), tids)
        elif kind == "builder_mark" and d.get("agent") and tids:
            bound.setdefault(str(d["agent"]), tids)
        elif kind == "lane_builder" and tids and (m := re.search(r"agent-([\w-]+)/?$", str(d.get("path") or ""))):
            bound.setdefault(m[1], tids)
    landed, git = landing_times(p, floor, ledger)
    lanes = {t: {} for t in landed}
    if late := landed.keys() - began:  # no start in the window: it began before the lookback, so its last
        prior = {}  # lane_new at or before its landing is read without the cutoff (its start, not an older landing's)
        for e in c.ledger_events(p, ("lane_new",)):
            ts = str(e.get("ts") or "")[:19]
            for t in _tids(e.get("task")):
                if t in late and ts <= landed[t]:
                    prior[t] = max(prior.get(t, ""), ts)
        for t, ts in prior.items():
            start[t] = min(start.get(t, ts), ts)
    unattr = {"subagents": [], "lead": _share_new()}
    folders = project_folders(p)
    roots = transcript_roots(folders)
    seen = set()
    for e in events:
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if e.get("event") != "subagent" or not d.get("agent_type") or (d.get("agent_id"), d.get("transcript")) in seen:
            continue
        seen.add((d.get("agent_id"), d.get("transcript")))
        aid, path = str(d.get("agent_id") or ""), str(d.get("transcript") or "")
        wt = re.search(r"worktrees-agent-([A-Za-z0-9]+)", path)
        tids = bound.get(aid) or (wt and bound.get(wt[1]))
        if not tids and path:  # the prompt that started the run names its brief: better than the focus at its stop
            tids = _prompt_tasks(path, roots, bound)
        tids = tids or _tids(e.get("task"))
        role = _role_of(d["agent_type"])
        replies = _replies(path, roots) if path else None
        mine = [t for t in tids if t in lanes]
        if role == "builder" and any(t in explorer for t in mine):
            calls = _reads(path, roots) if replies is not None and len(tids) == 1 else None
            if not calls and not replies:
                calls = None  # an empty transcript did not establish zero reads
            for t in mine:
                if calls is None:  # unreadable or shared transcripts do not establish a per-lane total
                    reads[t] = None
                elif reads.setdefault(t, []) is not None:
                    reads[t].extend(calls)
        if mine and replies is not None:
            for t in mine:
                rec = lanes[t].setdefault(role, _share_new())
                for usage, model in replies:
                    _share_add(rec, usage, model, 1 / len(mine))
        elif str(e.get("ts") or "")[:19] >= floor or not tids:  # before the window, a run with a task is that lane's
            rec = _share_new()
            for usage, model in replies or ():
                _share_add(rec, usage, model)
            why = ("transcript not read" if replies is None else "no task found" if not tids
                   else f"{', '.join(tids)} not landed in the window")
            unattr["subagents"].append({"agent_type": str(d["agent_type"]), "agent_id": aid, "task": ",".join(tids) or None,
                                        "why": why, **rec})
    # (the parameter shadows the function here: the alias reads the transcripts)
    replies_in = _lead_replies(folders, since) if lead_replies is None else \
        [r for r in lead_replies if str(r[0])[:19] >= since[:19]]
    overhead = _share_new()  # T-8669: lead replies inside a lane's window that name no landed lane
    paid, cards, sessions, unmatched = _lane_spend(p, days, landed, since)
    for t, share in cards.items():
        lanes[t]["card"] = share
    lead_seen = False
    lead_in = 0
    # Index inclusive windows once. Unknown starts previously matched the landing second alone.
    # Inverted intervals never matched and must contribute neither endpoint to the counts.
    spans = {t: (start.get(t, z), z) for t, z in landed.items() if start.get(t, z) <= z}
    starts = sorted(a for a, _ in spans.values())
    ends = sorted(z for _, z in spans.values())
    windows = sum(bool(start.get(t)) for t in spans)
    builders = _builder_windows(runs, landed)
    for ts, usage, model, *rest in replies_in:
        key = rest[1] if len(rest) > 1 and isinstance(rest[1], str) else None
        identified = len(rest) < 3 or rest[2]
        if key in sessions:
            # Replies already have one row per message ID, even across resumed transcripts.
            missing = sessions[key]
            if identified and missing and ts[:19] <= missing[0]:
                for k, field in PER_LANE_KINDS.items():
                    n = usage.get(field)
                    if type(n) is int and 0 <= n < 2**53:
                        missing[1][k] += n
            continue  # the launch belongs to its own role, never the lead
        at = ts[:19]
        if (worker := builders.get(key)) and _builder_turn(worker, ts):
            # Only move the deduplicated top-level turn. A run.build total may
            # already include the nested subagents counted separately above.
            if identified:
                _share_add(lanes[worker[0]].setdefault("builder", _share_new()), usage, model)
            continue
        lead_seen = True
        open_ = bisect.bisect_right(starts, at) > bisect.bisect_left(ends, at)
        if open_:
            lead_in += 1
        named = {t for n in (rest[0] if rest else ()) for t in ([n] if n in landed else bound.get(n[6:]) or bound.get(n) or ())}
        named = [t for t in named if t in spans and spans[t][0] <= at <= spans[t][1]]
        for t in named:
            _share_add(lanes[t].setdefault("lead", _share_new()), usage, model, 1 / len(named))
        if not named and at >= floor:
            _share_add(overhead if open_ else unattr["lead"], usage, model)
    base_rev = _merge_receipts(lanes, reviews, "reviewer")
    base_fix = _merge_receipts(lanes, paid["fixer"], "fixer")
    base_rival = _merge_receipts(lanes, paid["rival"], "rival")
    base_card = _merge_receipts(lanes, paid["card"], "card")
    lanes = {t: r for t, r in sorted(lanes.items()) if r}
    from sampo import workset  # T-6062: the explorer's tokens and the explore share, apart from the roles' above
    ws = {t: w for t in lanes if (w := workset.row(explorer.get(t), reads.get(t)))}
    from sampo import redfirst  # T-6155: red-first lanes against plain lanes of each class: first passes and builder turns
    rf = redfirst.readout(p, lanes)
    return {"days": days, "landed": len(landed), "git": git,
            "ledger": {"tasks": len(ledger), "events": ledger_events},
            "lanes": lanes, "median": _medians(lanes), "unattributed": unattr, "lead_overhead": overhead,
            "lead_turns_per_lane": round(lead_in / windows, 2) if lead_seen and windows == len(landed) and windows else None,
            "lead_windows": windows,
            "workset": ws, "redfirst": rf, "embedding": workset.embed_report(events, reads, landed=landed),
            "landed_at": {t: landed[t] for t in lanes},  # T-6060: the day a lane's dollars belong to
            "review": {t: reviews[t] for t in landed if t in reviews},  # T-7146: the landed lanes' pilot reviews
            "fix": paid["fixer"], "fix_base": base_fix, "unmatched_fixes": unmatched["fixer"],
            "rival": paid["rival"], "rival_base": base_rival, "unmatched_rivals": unmatched["rival"],
            "card": paid["card"], "card_base": base_card, "unmatched_cards": unmatched["card"],
            "review_base": base_rev}  # T-7146: their reviewer share without those reviews (vs_native prices it)


def _medians(lanes):
    """{role: {n lanes with the role, the median of each token kind, equiv: of its input-equivalent tokens}}."""
    out = {}
    for role in PER_LANE_ROLES:
        rows = [r[role] for r in lanes.values() if role in r]
        if rows:
            import statistics  # T-11060: lazy, off SessionStart's path
            out[role] = {"n": len(rows), **{k: round(statistics.median(r[k] for r in rows)) for k in PER_LANE_KINDS},
                         "equiv": round(statistics.median(equiv(r) for r in rows))}
    return out


def _baseline_path(p):
    return os.path.join(p.dir, PER_LANE_BASELINE)


def _pct(now, was):
    return round((now - was) * 100 / was, 1) if was else None


def _turn_cap(role):
    """T-6015: the turns one session of this role may take (its agent file's maxTurns, which Claude Code enforces), so the
    lane's tool calls read against their budget; "" for a role with no agent file."""
    try:
        with open(os.path.join(c.PLUGIN_ROOT, "agents", f"{role}.md"), encoding="utf-8") as f:
            m = re.search(r"(?m)^maxTurns:\s*(\d+)\s*$", f.read(8192))
    except OSError:
        return ""
    return f" (a session's cap is {m[1]} turns)" if m else ""


def _per_lane_text(r, base=None, top=None):
    fmt = lambda s: " · ".join(f"{k.replace('_', ' ')} {_human(s[k])}" for k in PER_LANE_KINDS)  # noqa: E731
    g, led = r["git"], r["ledger"]
    out = [f"Tokens per landed lane, last {r['days']:g} day(s): {r['landed']} lane(s) landed "
           + (f"(git: {g['merges']} landing(s) on the trunk's first-parent line (Merge T-… or squash), {g['tasks']} task(s); "
              if g["source"] == "git" else "(no trunk log to read, counted from the ledger; ")
           + f"ledger: {led['tasks']} task(s) in {led['events']} lane_landed event(s)); "
           "input · cache read · cache write · output tokens by role; ≈ input-equivalent",
           "Roles: lead = the main session's replies whose tool calls name the lane (split among those named); a reply "
           "naming none is lead overhead, below; builder, reviewer, fixer = those "
           "agents' own runs; other = any agent that is not a builder, reviewer or fixer (a scout, an auditor)"]
    if (rate := r.get("lead_turns_per_lane")) is not None:
        out.append(f"Observed {rate:g} lead turn{'s' if rate != 1 else ''} per landed lane on average. "
                   "Each reply during lane work counts once, including overhead.")
    elif r["landed"]:
        windows = r.get("lead_windows", 0)
        why = (f"only {windows} of {r['landed']} lanes have start times" if windows < r["landed"]
               else "no lead replies were recorded")
        out.append(f"Lead turns per landed lane are unknown because {why}.")
    for t, roles in r["lanes"].items():
        out.append(f"  {t} (≈ {_human(sum(equiv(s) for s in roles.values()))}):")
        out += [f"    {role}: {fmt(roles[role])} · ≈ {_human(equiv(roles[role]))}"
                + (f" · tool calls {roles[role]['tool_calls']:,.0f}{_turn_cap(role)}" if "tool_calls" in roles[role] else "")  # T-6015
                for role in PER_LANE_ROLES if role in roles]
        if t in r.get("review", {}):  # T-7146: the pilot reviews' summed usd, shown beside the reviewer's tokens
            rv = r["review"][t]
            out.append("    review_cost " + ("unpriced" if rv["unpriced"] else f"${rv['usd']:.4f}") + f" ({rv['runs']} run(s))")
        if t in r.get("workset", {}):  # T-6062: the explorer's own line, never added into the builder's
            from sampo import workset
            out.append(workset.line(r["workset"][t]))
    if r.get("embedding"):
        out.append("Checked working sets on landed lanes. Reads include estimated shell probes. "
                   "The gate at brief time uses all finishes, including unlanded lanes.")
        for cls, g in r["embedding"].items():
            for key in ("embedded", "plain"):
                n, mean = g[key], g[key + "_reads"]
                if n:
                    calls = f"{mean:g} reads/lane" if mean is not None else "unknown reads/lane"
                    out.append(f"  {cls} {key} first pass {g[key + '_ok']}/{n}, {calls} "
                               f"({g[key + '_reads_n']}/{n} transcripts observed)")
    if r.get("redfirst"):  # T-6155: red-first and plain lanes of each class, the builder turns and first passes side by side
        from sampo import redfirst
        out.append("Red-first lanes by class (T-6155): a class's switch turns off once its red-first first passes fall 5 points under the plain's:")
        out += [f"  {cls}:" + redfirst.line(v) for cls, v in r["redfirst"].items()]
    if r["median"]:
        out.append("Median per role over the lanes that have it:")
        out += [f"  {role} (n {m['n']}): {fmt(m)} · ≈ {_human(m['equiv'])}" for role, m in r["median"].items()]
    ov = r.get("lead_overhead")
    if ov and ov["turns"]:  # T-8669: the lead's replies that named no lane, apart from every lane's own lead share
        n = round(ov["turns"])
        out.append(f"Lead overhead (T-8669: {n} {'reply' if n == 1 else 'replies'} inside a landed lane's window whose tool calls "
                   f"named no landed lane): {fmt(ov)} · ≈ {_human(equiv(ov))}")
    un = r["unattributed"]
    lead = un["lead"]
    if un["subagents"] or lead["turns"]:
        capped = top is not None and len(un["subagents"]) > max(0, top)  # T-5967: the header must match the cap
        out.append("Unattributed (fit no landed lane; the largest shown, --top caps the rows):" if capped
                   else "Unattributed (fit no landed lane, shown and not dropped):")
        subs = un["subagents"]
        if top is not None:  # T-5967: the largest rows first, then a count of the rest (the JSON keeps every run)
            subs = sorted(subs, key=lambda u: -equiv(u))  # the costliest first, in input-equivalent tokens
            k = max(0, top)
            if len(subs) > k:
                out += [f"  {u['agent_type']} {u['agent_id'][:8]}: {fmt(u)} · {u['why']}" for u in subs[:k]]
                out.append(f"  … {len(subs) - k} more not shown (--top {top}; the JSON lists every run)")
                subs = []
        out += [f"  {u['agent_type']} {u['agent_id'][:8]}: {fmt(u)} · {u['why']}" for u in subs]
        if lead["turns"]:
            out.append(f"  lead, outside any landed lane's window ({lead['turns']:.0f} replies): {fmt(lead)}")
    if base is not None:
        out.append(base["line"] if "line" in base else "")
        for role, ch in base.get("change", {}).items():
            if ch["was"] is None:
                out.append(f"  {role}: no earlier figure (now ≈ {_human(ch['now'])} median per lane)")
                continue
            out.append(f"  {role}: ≈ {_human(ch['was'])} → {_human(ch['now'])} median per lane "
                       + ("(no earlier figure)" if ch["equiv"] is None else f"({ch['equiv']:+g}%)")
                       + " · " + " · ".join(f"{k.replace('_', ' ')} {'-' if ch[k] is None else format(ch[k], '+g') + '%'}"
                                            for k in PER_LANE_KINDS))
    return "\n".join(x for x in out if x)


def _builder_holds(events):
    """T-6151: include unlanded work, with one entry per task even after a session restart."""
    from sampo import budget
    ids = {tid for e in events if (tid := budget.held_builder(e))}
    return dict(tasks=sorted(ids)[:25], total=len(ids))


_CODE_JOURNAL = c.lazy(r"(T-[0-9]+)(?:\.[0-9]+)?\.jsonl")  # a run's journal, or an earlier run's kept by --restart


def tool_compression(p, days, now=None):
    """T-6123: {task: {sends, raw, sent}}: the tokens of the conversations `sampo code` sent a local model in the window, with
    each long tool result whole (raw) and as sent. Every send counts: the endpoint reads the conversation again each time.
    From the runs' own journals (smith.shrunk); only sends that shrank something are in there."""
    folder, floor, out = os.path.join(p.dir, "code"), (time.time() if now is None else now) - days * 86400, {}
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return out
    for name in names:
        m, path = _CODE_JOURNAL.fullmatch(name), os.path.join(folder, name)
        try:
            if not m or os.stat(path).st_mtime < floor:
                continue
            with open(path, encoding="utf-8", errors="replace") as f:
                for line in f:
                    if '"compress"' not in line or '"tokens_raw"' not in line:  # a journal is mostly messages: not parsed
                        continue
                    try:
                        rec = json.loads(line)
                        raw, sent, ts = rec["tokens_raw"], rec["tokens_sent"], rec["ts"]
                        if rec["kind"] != "compress" or ts < floor or not 0 <= sent <= raw:
                            continue
                    except (ValueError, KeyError, TypeError, RecursionError):
                        continue
                    row = out.setdefault(m[1], {"sends": 0, "raw": 0, "sent": 0})
                    row["sends"], row["raw"], row["sent"] = row["sends"] + 1, row["raw"] + raw, row["sent"] + sent
        except OSError:
            continue
    return out


def tool_compression_lines(rows, top=None):
    """The rows as lines under the lanes, most saved first; none when no run shrank a result."""
    if not rows:
        return []
    say = lambda r: (f"{_human(r['raw'])} tokens → {_human(r['sent'])} sent ({round(100 * (r['raw'] - r['sent']) / r['raw']) if r['raw'] else 0}% "  # noqa: E731
                     f"less, {r['sends']} send{'s' if r['sends'] != 1 else ''})")
    order = sorted(rows, key=lambda t: rows[t]["sent"] - rows[t]["raw"])
    shown = order[:top or 10]
    total = {k: sum(r[k] for r in rows.values()) for k in ("sends", "raw", "sent")}
    return [f"Tool results shrunk for local models (sampo code), estimated tokens without and with: {say(total)}"] \
        + [f"  {t}: {say(rows[t])}" for t in shown] + ([f"  and {len(order) - len(shown)} more"] if len(order) > len(shown) else [])


def _per_lane(p, args, cli):
    r = per_lane(p, args.days)
    base, wrote = None, False
    if getattr(args, "compare_baseline", False):
        saved, why = None, None
        try:
            with open(_baseline_path(p), encoding="utf-8") as f:
                saved = json.load(f)
        except FileNotFoundError:
            base = {"line": "No baseline saved yet: sampo cost --per-lane --save-baseline writes one.", "change": {}}
        except (OSError, ValueError, RecursionError) as e:
            why = "not valid JSON" if isinstance(e, ValueError) else f"unreadable ({e.__class__.__name__})"
        else:
            if not isinstance(saved, dict):
                why = "not a JSON object"
            elif not isinstance(saved.get("median"), dict):
                why = "no median object"
        if why:
            base = {"line": f"Baseline file {_baseline_path(p)} ignored: {why}; sampo cost --per-lane --save-baseline "
                            "writes a new one.", "change": {}}
        if saved is not None and not why:
            was = saved["median"]
            change = {}
            for role, m in r["median"].items():
                w = was.get(role) if isinstance(was.get(role), dict) else {}
                nums = lambda x, k: x.get(k) if isinstance(x.get(k), (int, float)) else None  # noqa: E731
                change[role] = {"was": nums(w, "equiv"), "now": m["equiv"],
                                "equiv": _pct(m["equiv"], nums(w, "equiv")),
                                **{k: _pct(m[k], nums(w, k)) for k in PER_LANE_KINDS}}
            gone = [role for role in was if role not in r["median"]]
            base = {"saved": saved.get("saved"), "days": saved.get("days"), "change": change, "gone": gone,
                    "line": f"Against the baseline saved {saved.get('saved')} ({saved.get('landed')} lane(s), "
                            f"{saved.get('days')} day(s)); median per lane by role"
                            + (f"; no longer present: {', '.join(gone)}" if gone else "") + ":"}
    if getattr(args, "save_baseline", False):
        from sampo import budget
        r["builder_budgets"] = budget.builder_budgets(p, r)
        saved = {k: r[k] for k in ("days", "landed", "git", "ledger", "median", "builder_budgets")}
        c.write_atomic(_baseline_path(p), json.dumps(dict(saved, saved=c.now(), project=p.slug), indent=1))
        wrote = True
    c.flush_turn_waste(p)  # T-7440: a row spooled while the ledger was busy is counted too
    ev = c.ledger_events(p, ("pilot_fix", "turn_waste", "lane_landed", "pilot_review", "review_cost", "lane_token_limit", "secret_scan"), since=_since(args.days))  # T-7440: the rework causes and turn waste per lane; T-7439: the first-try score; T-8420: the audit bytes read and dollars; T-12190: the land gate's secret scan seconds
    rework, rows = rework_causes(ev), lane_rows(r["lanes"], ev)
    text = _per_lane_text(r, base, top=getattr(args, "top", None)) + "\n" + lane_section(rework, rows) \
        + "\n" + first_try_line(ev) + "\n" + audit_line(ev) + "\n" + audit_usd_line(ev) + "\n" + secret_scan_line(ev) \
        + (f"\nBaseline saved to {_baseline_path(p)}." if wrote else "")
    shrunk = tool_compression(p, args.days)  # T-6123
    text += "".join("\n" + x for x in tool_compression_lines(shrunk, getattr(args, "top", None)))
    holds = _builder_holds(ev)
    if count := holds["total"]:
        suffix = " (first 25 shown)" if count > len(holds["tasks"]) else ""
        text += (f"\nBuilder budget reached on {count} task{'s' if count != 1 else ''}{suffix}. "
                 f"Review progress before retrying {', '.join(holds['tasks'])}.")
    data = dict(r, baseline=base, baseline_saved=wrote, rework=rework, lane_rows=rows, builder_holds=holds, tool_compression=shrunk)
    return cli.out(args, data, text)


MODEL_PRICES = os.path.join(c.PLUGIN_ROOT, "data", "model-prices.json")  # T-6060: dollars per million tokens by family
NATIVE_REFERENCE = os.path.join(c.PLUGIN_ROOT, "data", "native-reference.json")  # the plain Claude Code arm's dollars per task
NATIVE_FILE = "native-reference.json"  # a measured one in the project's state replaces the stored one
NATIVE_TARGET = 0.1  # the user's goal (2026-11-22): a tenth of what plain Claude Code costs per task
NATIVE_DAYS = 14


def _json_file(path):
    try:
        with open(path, encoding="utf-8") as f:
            got = json.load(f)
    except (OSError, ValueError, RecursionError):
        return None
    return got if isinstance(got, dict) else None


def _price_row(row):
    """A family's row when all four token kinds are positive finite numbers, else None (a half-filled row is no price)."""
    ok = isinstance(row, dict) and all(
        isinstance(row.get(k), (int, float)) and not isinstance(row.get(k), bool) and 0 < row[k] < float("inf")
        for k in PER_LANE_KINDS)
    return {k: row[k] for k in PER_LANE_KINDS} if ok else None


def _model_id(model):
    """T-14079: a model's id as the price table keys it: "claude-haiku-5-5" from "us.anthropic.claude-haiku-5-5[1m]" or
    "anthropic/claude-haiku-5-5"; '' for a name with no claude- id."""
    m = str(model or "").lower()
    i = m.find("claude-")
    return m[i:].split("[")[0].split(":")[0] if i >= 0 else ""


def _model_rows(raw):
    """T-14079: {model id: {"row": prices, "long": {"over_tokens": n, "row": prices} or None}} for each model entry whose
    prices are all positive numbers; a long tier with a bad threshold or row is dropped, the base row kept."""
    out = {}
    for mid, v in (raw.items() if isinstance(raw, dict) else ()):
        row = _price_row(v)
        if not row:
            continue
        long = v.get("long") if isinstance(v.get("long"), dict) else {}
        over = long.get("over_tokens")
        lrow = _price_row(long)
        ok = bool(lrow) and isinstance(over, (int, float)) and not isinstance(over, bool) and over > 0
        out[str(mid).lower()] = {"row": row, "long": {"over_tokens": over, "row": lrow} if ok else None}
    return out


def prices():
    """The price table: {date, source, families: {family: {input, cache_read, cache_write, output}}, highest, models}: only
    the families whose four prices are all positive numbers; `highest` is the dearest of them (what a Claude model of no
    known family is priced at), None with none. `models` holds a row per model id (T-14079, T-7526), each with its long-
    prompt tier when it has one. A missing or corrupt file gives no families: nothing then has a dollar figure."""
    got = _json_file(MODEL_PRICES) or {}
    fam = got.get("families") if isinstance(got.get("families"), dict) else {}
    rows = {k: r for k, v in fam.items() if (r := _price_row(v))}
    return {"date": got.get("date"), "source": got.get("source"), "families": rows,
            "highest": max(rows, key=lambda f: sum(rows[f].values())) if rows else None,
            "models": _model_rows(got.get("models"))}


def _model_price(model, fam, table, prompt):
    """T-14079: the price row a turn of this model pays: its own model-id row (its long-prompt row when the prompt is over
    that tier), else its family's row; None when neither exists."""
    own = (table.get("models") or {}).get(_model_id(model))
    if own:
        long = own.get("long")
        if long and prompt > long["over_tokens"]:
            return long["row"]
        return own["row"]
    return table["families"].get(fam)


def model_family(model, table=None):
    """(family, assumed): 'opus', 'sonnet' or 'haiku' for a name that says claude or anthropic (any provider prefix: "us.anthropic.
    claude-…", "anthropic/claude-…") and a family; 'local' for any other name (a model of this machine's: zero dollars, its
    tokens still counted); a Claude name of no known family (or none: a reply that named no model) is the table's highest-priced
    family, assumed and flagged (an unknown model is never claimed free or cheap), 'unknown' with no table."""
    m = str(model or "").lower()
    if m in ("fable", "opus", "sonnet", "haiku"):  # T-8421 (T-7595): the bare alias the claude CLI runs (fm audit run passes "haiku")
        return m, False
    if m and "claude" not in m and "anthropic" not in m and m != "<synthetic>":
        return "local", False
    for f in ("fable", "opus", "sonnet", "haiku"):  # T-13499: fable is a family of its own, the dearest
        if f in m:
            return f, False
    return (table or prices()).get("highest") or "unknown", True


def usd(rec, table=None):
    """{usd, local, assumed, unpriced, tokens} of one role's share of a lane: each token kind at its model family's price,
    the share's tokens split among its models by turns (a share that ran under two models is priced by how many turns each
    took); a local model's turns are zero dollars, counted. `local` is True when every turn was local. A Claude family with no
    row in the table has no price: usd is None and the family is in `unpriced` (never $0)."""
    table = table or prices()
    models = {m: n for m, n in dict(rec.get("models") or {}).items() if n > 0}  # T-6077: a zero count divides nothing
    if (rest := (rec.get("turns") or 0) - sum(models.values())) > 1e-9:  # replies that named no model: assumed, never free
        models[""] = rest
    if not models and any(rec.get(k, 0) for k in PER_LANE_KINDS):  # tokens with no counted turn: one reply, no model, assumed
        models[""] = 1.0
    turns = sum(models.values())
    prompt = sum(rec.get(k, 0) for k in ("input", "cache_read", "cache_write")) / turns if turns else 0.0  # T-14079: per turn
    total, local_turns, assumed, unpriced = 0.0, 0.0, [], set()
    for model, n in models.items():
        fam, guess = model_family(model, table)
        if fam == "local":
            local_turns += n
            continue
        if guess:
            assumed.append(model or "(no model)")
        if not (row := _model_price(model, fam, table, prompt)):
            unpriced.add(fam)
            continue
        charge = sum(rec.get(k, 0) * row[k] for k in PER_LANE_KINDS)
        charge += rec.get("one_hour", 0) * (WRITE_1H * row["input"] - row["cache_write"])
        total += charge * (n / turns) / 1e6
    return {"usd": None if unpriced else round(total, 8), "local": bool(models) and local_turns == turns,
            "assumed": sorted(set(assumed)), "unpriced": sorted(unpriced),
            "tokens": {k: round(rec.get(k, 0)) for k in PER_LANE_KINDS}}


def _positive_usd(v):
    """T-9071: a dollar figure that is a positive finite number (a bool, a string, zero, NaN or inf is none)."""
    return _finite(v) and v > 0


def native_path(p):
    """The project's measured native reference file (written by `sampo cost --native-record`)."""
    return os.path.join(p.dir, NATIVE_FILE)


def native_reference(p):
    """{usd_per_task, usd_per_solved, solved, n, files, source, date, measured} the plain Claude Code arm's dollars: the
    project's own native-reference.json (a measured one, T-9071: the per-task median, the dollars per solved task, and the
    bench files with their asof) over the stored exam figure (plugin/data/native-reference.json: exam s8-049, one task,
    marked unmeasured, no per-solved figure); None when neither is a positive number."""
    for path in (native_path(p), NATIVE_REFERENCE):
        got = _json_file(path)
        v = got.get("usd_per_task") if got else None
        if _positive_usd(v):
            per = got.get("usd_per_solved") if _positive_usd(got.get("usd_per_solved")) else None
            raw = got.get("files") if isinstance(got.get("files"), list) else []
            files = [{"file": str(f.get("file") or "")[:300], "asof": str(f.get("asof") or "")[:40]}
                     for f in raw[:50] if isinstance(f, dict)]
            return {"usd_per_task": v, "usd_per_solved": per, "solved": got.get("solved") if per else None,
                    "files": files,
                    "n": got.get("n"), "source": str(got.get("source") or path)[:300],
                    "date": got.get("date"), "measured": bool(got.get("measured"))}
    return None


def native_basis(ref):
    """T-9071: the dollars a Sampo lane is compared against: the reference's dollars per solved task when it has one,
    else its per-task median (the stored exam figure has no per-solved one)."""
    return ref.get("usd_per_solved") or ref["usd_per_task"]


NATIVE_BENCH_MAX = 20 << 20  # T-9071: a bench file over 20 MB is refused unread (no native run's file is near it)


def _bench_file(path):
    """T-9071: one bench file read as {file, asof, n, solved, rows: [(usd, solved)]}, shaped {asof, cases: [{task, native:
    {usd}, judge: {native_meets_all}}]}; a refusal names the file and its fault and writes nothing."""
    try:
        if os.path.getsize(path) > NATIVE_BENCH_MAX:
            raise c.PolicyError(f"sampo cost --native-record: {path} is larger than {NATIVE_BENCH_MAX >> 20} MB: refused unread")
    except OSError:
        raise c.PolicyError(f"sampo cost --native-record: cannot read {path}")
    got = _json_file(path)
    if got is None:
        raise c.PolicyError(f"sampo cost --native-record: {path} is not a bench file (it is not a JSON object)")
    cases = got.get("cases")
    if not isinstance(cases, list) or not cases:
        raise c.PolicyError(f"sampo cost --native-record: {path} has no cases")
    rows = []
    for i, case in enumerate(cases):
        name = str(case.get("task") if isinstance(case, dict) else "") or f"case {i + 1}"
        name = name[:80]
        native = case.get("native") if isinstance(case, dict) else None
        usd_ = native.get("usd") if isinstance(native, dict) else None
        if not _positive_usd(usd_):
            raise c.PolicyError(f"sampo cost --native-record: {path}: {name} has no positive native usd "
                                f"(got {str(usd_)[:40]!r}); nothing written")
        judge = case.get("judge") if isinstance(case, dict) else None
        met = judge.get("native_meets_all") if isinstance(judge, dict) else None
        if not isinstance(met, bool):  # a case with no judged solved field is never counted as unsolved
            raise c.PolicyError(f"sampo cost --native-record: {path}: {name} has no judge native_meets_all (true or false); "
                                "nothing written")
        rows.append((usd_, met))
    return {"file": path, "asof": str(got.get("asof") or "")[:40], "n": len(rows),
            "solved": sum(ok for _, ok in rows), "rows": rows}


def native_record(p, paths):
    """T-9071: write the project's measured native reference from bench files (`sampo cost --native-record FILE...`):
    {measured: true, n: every case, solved: the cases the plain arm landed (judge native_meets_all), usd_per_task: the median
    native dollars per case, usd_per_solved: all cases' dollars over the solved count, date: the newest asof, files:
    [{file, asof, n, solved}], source}. Any refusal (no cases, a non-positive or non-numeric usd, zero solved) raises before
    anything is written, so an earlier measured reference stands. Returns the written reference."""
    if not paths:
        raise c.PolicyError("sampo cost --native-record: name at least one bench file")
    seen, uniq = set(), []
    for path in paths:  # the same file named twice (or through a link) counts once
        if (key := os.path.realpath(path)) not in seen:
            seen.add(key)
            uniq.append(path)
    paths = uniq
    files = [_bench_file(path) for path in paths]
    rows = [row for f in files for row in f["rows"]]
    solved = sum(ok for _, ok in rows)
    if not solved:
        raise c.PolicyError(f"sampo cost --native-record: no solved case in {', '.join(paths)} (the plain arm landed none, "
                            "so there is no dollars-per-solved figure); nothing written")
    per = sum(u for u, _ in rows) / solved  # every case's dollars over the solved count, as the help text says
    if not _positive_usd(per):  # the sum of huge dollars overflows to inf: no figure, and json would write Infinity
        raise c.PolicyError(f"sampo cost --native-record: the dollars in {', '.join(paths)} sum past any figure; nothing written")
    dates = [f["asof"] for f in files if f["asof"]]
    ref = {"measured": True, "n": len(rows), "solved": solved, "usd_per_task": _med([u for u, _ in rows]),
           "usd_per_solved": per, "date": max(dates) if dates else None,
           "files": [{"file": f["file"], "asof": f["asof"], "n": f["n"], "solved": f["solved"]} for f in files],
           "source": "sampo cost --native-record: " + ", ".join(paths)}
    c.write_atomic(native_path(p), json.dumps(ref, indent=2) + "\n", durable=True, mode=0o644)
    return ref


def _med(xs):
    if not xs:
        return None
    values = sorted(xs)
    mid = len(values) // 2
    if len(values) % 2:
        return values[mid]
    lo, hi = values[mid - 1:mid + 1]
    # Two finite prices can have a representable midpoint even if their sum overflows.
    total = lo + hi
    return total / 2 if _finite(total) else lo / 2 + hi / 2


def priced_lanes(r, table=None):
    """per_lane's result with each lane's roles priced: {task: {role: usd(rec)}}."""
    table = table or prices()
    lanes = {t: {role: usd(rec, table) for role, rec in roles.items()} for t, roles in r["lanes"].items()}
    for kind, role, source in (("review", "reviewer", "review_cost"), ("fix", "fixer", "fix"),
                               ("rival", "rival", "rival"), ("card", "card", "card")):
        for t, receipt in (r.get(kind) or {}).items():
            sub = (r.get(kind + "_base") or {}).get(t)
            lanes.setdefault(t, {})[role] = _with_receipt(usd(sub, table) if sub else None, receipt, table, source)
    return lanes


REVIEW_TOKENS = (("input", "input"), ("output", "output"), ("cache_read", "cache_read"), ("cache_write", "cache_creation"))


def _review_new():
    return {"usd": 0.0, "unpriced": False, "runs": 0, "models": {}, "tokens": {k: 0.0 for k in PER_LANE_KINDS}}


def _finite(v):
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return False
    try:
        return math.isfinite(v)
    except OverflowError:  # T-7146 round 2: an int too big for a float (10**400) has no finite float price
        return False


def _review_add(rv, d):
    """T-7146: one review_cost event (one `fm audit run`, T-5842) into a task's pilot reviews: its usd as the run priced it,
    its tokens, and its model (a model name, counted per run)."""
    if _finite(d.get("usd")) and math.isfinite(rv["usd"] + d["usd"]):
        rv["usd"] += d["usd"]
    else:  # T-7146: no finite price for this run (missing, a string, NaN, or the sum overflows): unknown, not $0
        rv["unpriced"] = True
    rv["runs"] += 1
    m = str(d.get("model") or "")
    rv["models"][m] = rv["models"].get(m, 0) + 1
    for kind, field in REVIEW_TOKENS:  # ponytail: a token sum that overflows is skipped; no real run gets near 1e308 tokens
        if _finite(d.get(field)) and math.isfinite(rv["tokens"][kind] + d[field]):
            rv["tokens"][kind] += d[field]


def _with_receipt(share, rv, table, source):
    """Combine a subagent share with its headless receipts. Every component must have a price."""
    base = share or usd(_share_new(), table)
    is_local = not rv["usd"] and not rv["unpriced"] and all(model_family(m, table)[0] == "local" for m in rv["models"])
    total = base["usd"] + rv["usd"] if base["usd"] is not None else None
    overflow = total is not None and not _finite(total)
    if overflow:
        total = None
    unpriced = sorted(set(base.get("unpriced", [])) | ({source} if rv["unpriced"] or overflow else set()))
    return {**base, "usd": None if rv["unpriced"] or total is None else round(total, 8), "unpriced": unpriced,
            "local": (base["local"] and is_local) if share else is_local,
            "tokens": {k: round(base["tokens"].get(k, 0) + rv["tokens"][k]) for k in PER_LANE_KINDS}}


def _lane_usd(roles):
    """A lane's dollars, its roles summed; None when any of them has no price."""
    got = [x["usd"] for x in roles.values()]
    total = None if None in got else sum(got)
    return total if _finite(total) else None


def _native_ratio(usd, ref):
    ratio = usd / native_basis(ref) if ref and usd is not None else None
    return round(ratio, 4) if _finite(ratio) else None


def vs_native(p, days, r=None):
    """T-6060: dollars per landed lane by role against plain Claude Code. {days, landed, prices: {date, source}, lanes:
    {task: {role: {usd, local, assumed, tokens}}}, median: {role: {n, usd}}, lane_usd_median (of each lane's roles summed),
    builder_usd_median (the builder alone: a native session's proxy), reference, ratio (lane_usd_median / the
    reference's dollars; None with none), builder_ratio, target_ratio (0.1), target_usd, landed_at, unpriced}.
    `r` is a per_lane() result a caller already read. T-7146: each landed lane's pilot reviews (review_cost) are added to
    its reviewer share, so a lane reviewed only by `fm audit run` still has one."""
    r = r if r is not None else per_lane(p, days)
    table = prices()
    lanes = priced_lanes(r, table)
    no_price = sorted({f for roles in lanes.values() for x in roles.values() for f in x["unpriced"]})
    totals = [_lane_usd(roles) for roles in lanes.values()]
    if not no_price and None in totals:
        no_price = ["lane total"]
    # one share with no price makes every aggregate unknown: a median of the lanes that do have one is a half truth
    med = {role: {"n": len(rows), "usd": None if no_price else _med([x["usd"] for x in rows])} for role in PER_LANE_ROLES
           if (rows := [roles[role] for roles in lanes.values() if role in roles])}
    ref = native_reference(p)
    per = None if no_price else _med(totals)
    builder = med.get("builder", {}).get("usd")
    return {"days": days, "landed": r["landed"], "prices": {"date": table["date"], "source": table["source"]},
            "lanes": lanes, "median": med, "lane_usd_median": per, "builder_usd_median": builder, "reference": ref,
            "ratio": _native_ratio(per, ref), "builder_ratio": _native_ratio(builder, ref), "target_ratio": NATIVE_TARGET,
            "target_usd": native_basis(ref) * NATIVE_TARGET if ref else None,
            "landed_at": r.get("landed_at", {}), "no_price": no_price, "highest": table["highest"],
            "unmatched_fixes": r.get("unmatched_fixes", 0), "unmatched_rivals": r.get("unmatched_rivals", 0),
            "unmatched_cards": r.get("unmatched_cards", 0),
            "unpriced": sorted({m for roles in lanes.values() for x in roles.values() for m in x["assumed"]})}


def native_series(p, days=NATIVE_DAYS, priced=None):
    """The Board's trend: {reference, target_ratio, target_usd, days: [{day, lanes, usd, ratio}]}, one entry per day, the
    last `days` days oldest first; a day's usd is the median dollars of the lanes that landed that day, its ratio that over
    the reference's dollars (None on a day nothing landed, or with no reference). `priced` is a vs_native() result."""
    v = priced if priced is not None else vs_native(p, days)
    ref = v.get("reference") or native_reference(p)
    by_day = collections.defaultdict(list)
    for t, roles in v["lanes"].items():
        day = str(v.get("landed_at", {}).get(t) or "")[:10]
        if day:
            by_day[day].append(_lane_usd(roles))
    today = c.clock().date()  # T-6129: the injectable clock (FOREMAN_NOW pins it), as the other windowed readers
    rows = []
    for back in range(days - 1, -1, -1):
        day = (today - datetime.timedelta(days=back)).isoformat()
        got = by_day.get(day, [])
        d = None if None in got else _med(got)  # a lane of that day with no price: the day has no figure
        rows.append({"day": day, "lanes": len(by_day.get(day, [])), "usd": None if d is None else round(d, 6),
                     "ratio": _native_ratio(d, ref)})
    return {"reference": ref, "target_ratio": NATIVE_TARGET,
            "target_usd": native_basis(ref) * NATIVE_TARGET if ref else None, "days": rows}


def vs_native_text(v):
    money = lambda x: "n/a" if x is None else f"${x:.4f}" if x < 1 else f"${x:.2f}"  # noqa: E731
    out = [f"Dollars per landed lane, last {v['days']:g} day(s): {v['landed']} lane(s) landed; each token kind (input, "
           f"cache read, cache write, output) at its model family's price ({v['prices']['date']}), a local model at $0 with "
           "its tokens counted"]
    for t, roles in v["lanes"].items():
        out.append(f"  {t}: {money(_lane_usd(roles))} = " + " · ".join(
            f"{role} {money(x['usd'])}" + (" (local)" if x["local"] else "") for role, x in roles.items()))
    out.append("Median per role (the lanes that have it):")
    for role in PER_LANE_ROLES:
        if role in ("other", "card", "rival") and role not in v["median"]:
            continue
        m = v["median"].get(role)
        out.append(f"  {role}: " + (f"{money(m['usd'])} (n {m['n']})" if m else "none recorded"))
    out.append("Includes session-matched builder turns, fixes, rival reads and card authors plus local card steps. "
               "Older untagged rivals are excluded.")
    if v.get("unmatched_cards"):
        out.append(f"Partial coverage. Excluded card authors without a session match ({v['unmatched_cards']}).")
    if v.get("unmatched_rivals"):
        out.append(f"Partial coverage. Excluded rival reads without a session match ({v['unmatched_rivals']}).")
    if v.get("unmatched_fixes"):
        out.append(f"Partial coverage. {v['unmatched_fixes']} older fixer rows lack a session match and are excluded.")
    out.append(f"Per lane, all roles (median): {money(v['lane_usd_median'])}; the builder alone: {money(v['builder_usd_median'])}")
    if "card" in v["no_price"]:
        out.append("One or more card authors returned no price. Lane totals and ratios are unavailable.")
        return "\n".join(out)
    if "rival" in v["no_price"]:
        out.append("One or more rival reads returned no price. Lane totals and ratios are unavailable.")
        return "\n".join(out)
    if "fix" in v["no_price"]:
        out.append("One or more fix sessions returned no price. Lane totals and ratios are unavailable.")
        return "\n".join(out)
    if "lane total" in v["no_price"]:
        out.append("A lane total exceeded the numeric range. Aggregate costs and ratios are unavailable.")
        return "\n".join(out)
    if v["no_price"]:
        why = ("the price table is missing, unreadable or has no usable price for any family" if not v["highest"]
               else f"the price table has no price for {', '.join(v['no_price'])}")
        out.append(f"No dollar figure and no ratio: {why} (plugin/data/model-prices.json); a model with no price is never counted as $0")
        return "\n".join(out)
    ref = v["reference"]
    if not ref:
        out.append("no native reference: the plain Claude Code arm's dollars per solved task is not recorded, so no ratio")
        return "\n".join(out)
    if ref.get("usd_per_solved"):  # T-9071: a measured reference: the per-solved figure, the per-task median, n and the dates
        out.append(f"Native (plain Claude Code) reference: ${ref['usd_per_solved']:.2f} per solved task (solved {ref['solved']} "
                   f"of n {ref['n']}), per-task median ${ref['usd_per_task']:.2f}, n {ref['n']}, {ref['date']}: {ref['source']}")
        files = ref.get("files") or []
        out.append("  bench files: " + ", ".join(f"{f['file']} (asof {f['asof']})" for f in files) if files
                   else "  bench files: none recorded")
    else:
        out.append(f"Native (plain Claude Code) reference: ${ref['usd_per_task']:.2f} per solved task, n {ref['n']}, "
                   f"{ref['date']}: {ref['source']}"
                   + ("" if ref["measured"] else " [not measured: one exam task, n 1; Claude exam runs are paused by the user, "
                      "so no measured figure is possible now]"))
    if v["ratio"] is not None:
        alone = "" if v["builder_ratio"] is None else f" (builder alone {v['builder_ratio']:.2f}x)"
        multiple = v["ratio"] / NATIVE_TARGET
        out.append(f"Ratio, Sampo per lane over native: {v['ratio']:.2f}x{alone}; "
                   f"the 10x line is {NATIVE_TARGET:g}x = {money(v['target_usd'])} per lane: "
                   + ("met" if v["ratio"] <= NATIVE_TARGET else
                      f"{multiple:.1f} times over it" if _finite(multiple) else "above target"))
    elif v["lane_usd_median"] is not None:
        out.append("The ratio exceeds the numeric range.")
    if v["unpriced"]:
        out.append(f"Model(s) of no known family priced as {v['highest']}, the dearest: {', '.join(v['unpriced'])}")
    return "\n".join(out)


def _vs_native(p, args, cli):
    return cli.out(args, (v := vs_native(p, args.days)), vs_native_text(v))


def _all_in(p, args, cli):
    """T-9657: absent usage or an unpriced model means no total and exit 1."""
    from sampo import allin
    r = allin.rollup(p, days=args.days)
    code = cli.out(args, r, allin.text(r))
    return 1 if r["total_usd"] is None else code


def _native_record(p, args, cli):
    """T-9071: `sampo cost --native-record FILE...`: the measured reference from bench files; a refusal names its file."""
    ref = native_record(p, args.native_record)
    return cli.out(args, ref, f"Native reference written to {native_path(p)}: measured, n {ref['n']}, {ref['solved']} solved, "
                              f"${ref['usd_per_task']:.4f} per task (median), ${ref['usd_per_solved']:.4f} per solved task, "
                              f"date {ref['date']}")


CPU_ORIGINS = ("builder", "land", "verify", "ship", "probe", "other")  # tests/run.py's ORIGINS, and what none of them is


def _cpu_log_path(common):
    """The repo's CPU log: tests/run.py's own cpu_log_path (one place hashes the repo and names the folder), loaded from
    the plugin's file; None when that file can't be loaded."""
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location("sampo_tests_run", os.path.join(c.PLUGIN_ROOT, "tests", "run.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.cpu_log_path(common)
    except Exception:  # a plugin without its tests folder has no log to read
        return None


def miss_shares(rows):
    """T-8063: {origin: {ran, cached, miss_share}} from the CPU log's rows: the tests that ran (ran) against the classes
    the cache served (cached), by who started the run (an unknown origin counts as other). miss_share is
    ran / (ran + cached), rounded to 3 places, None when a row counted neither."""
    out = {}
    for row in rows:
        o = row.get("origin") if row.get("origin") in CPU_ORIGINS else "other"
        got = out.setdefault(o, {"ran": 0, "cached": 0})
        for k in ("ran", "cached"):
            if isinstance(row.get(k), int) and not isinstance(row.get(k), bool):
                got[k] += row[k]
    for got in out.values():
        n = got["ran"] + got["cached"]
        got["miss_share"] = round(got["ran"] / n, 3) if n else None
    return out


def cpu_by_origin(p, days, now=None):
    """T-6006: the CPU seconds the test runs of the last `days` days cost, by who started them: {days, landed,
    origins: {origin: {runs, cpu_s, saved_cpu_s, reused, per_lane_cpu_s}}, cpu_s, per_lane_cpu_s, saved_cpu_s, source}.
    Each tests/run.py appends a row to the repo's CPU log (cpu_s: its classes' and its own CPU time, from the kernel's
    rusage; saved_cpu_s: what the classes it reused cost when they ran). `landed` is the lanes that merged in the window
    (trunk `Merge T-X` commits, as per_lane counts them; the ledger's when git can't read the log); per_lane_cpu_s is
    the total over it, None while none landed. A torn or foreign line is skipped; an unknown origin counts as other."""
    now = time.time() if now is None else now
    root = c.main_worktree(p.root) or p.root
    r = c._git(root, "rev-parse", "--path-format=absolute", "--git-common-dir", timeout=20, proc=True)
    common = os.path.realpath(os.path.join(root, r.stdout.strip())) if r.returncode == 0 and r.stdout.strip() else None
    rows = []
    log = _cpu_log_path(common) if common else None
    try:
        with open(log or os.devnull, "rb") as f:
            for raw in f:
                try:
                    row = json.loads(raw)
                except ValueError:
                    continue
                if cpu_row(row, now) and row["t"] >= now - days * 86400:
                    rows.append(row)
    except OSError:
        pass
    return {"days": days, **cpu_origin_rows(p, rows, c.iso(now - days * 86400)[:19])}


def cpu_row(row, now):
    """Only real, timestamped, nonnegative test CPU measurements, allowing the runner an hour of clock skew."""
    return (isinstance(row, dict) and _finite(row.get("t")) and 0 <= row["t"] <= now + 3600
            and _finite(row.get("cpu_s")) and row["cpu_s"] >= 0)


def cpu_origin_rows(p, rows, floor):
    """T-8064: every test run costs CPU. Only distinct tasks merged to trunk (or recorded landed) supply the divisor.
    The cache report and cost --cpu read different windows but use the same evidence and arithmetic."""
    trunk = _trunk_merges(p, floor)
    if trunk is None:
        ids = set()
        for e in c.ledger_events(p, ("lane_landed",), since=floor):
            if not isinstance(e, dict):
                continue
            tasks = e["data"].get("tasks") if isinstance(e.get("data"), dict) else None
            names = tasks if isinstance(tasks, list) and tasks else _tids(e.get("task"))
            ids.update(t for t in names if isinstance(t, str) and re.fullmatch(r"T-\d+", t))
        landed, source = len(ids), "ledger"
    else:
        landed, source = len({t for tasks, _ in trunk[0] for t in tasks}), "git"
    origins = {}
    for row in rows:
        o = row.get("origin") if row.get("origin") in CPU_ORIGINS else "other"
        got = origins.setdefault(o, {"runs": 0, "cpu_s": 0.0, "saved_cpu_s": 0.0, "reused": 0})
        got["runs"] += 1
        got["cpu_s"] += row["cpu_s"]
        got["saved_cpu_s"] += row["saved_cpu_s"] if _finite(row.get("saved_cpu_s")) else 0.0
        got["reused"] += row.get("reused") if isinstance(row.get("reused"), int) else 0
    shares = miss_shares(rows)
    per = (lambda s: round(s / landed, 1)) if landed else (lambda s: None)  # noqa: E731
    for o, got in origins.items():
        got.update(cpu_s=round(got["cpu_s"], 1), saved_cpu_s=round(got["saved_cpu_s"], 1), per_lane_cpu_s=per(got["cpu_s"]),
                   **shares[o])
    total = sum(g["cpu_s"] for g in origins.values())
    return {"landed": landed, "source": source, "runs": len(rows),
            "origins": {o: origins[o] for o in CPU_ORIGINS if o in origins},
            "cpu_s": round(total, 1), "per_lane_cpu_s": per(total),
            "saved_cpu_s": round(sum(g["saved_cpu_s"] for g in origins.values()), 1)}


def _cpu_text(r):
    if not r["runs"]:
        return (f"No CPU to show: no test run was metered in the last {r['days']:g} day(s) (tests/run.py logs each run's "
                "CPU once it runs from this version on).")
    lines = [f"Test CPU in the last {r['days']} day(s): {r['cpu_s']:.1f} CPU s over {r['runs']} run(s), "
             + (f"{r['per_lane_cpu_s']:.1f} CPU s per landed lane ({r['landed']} landed, {r['source']})" if r["landed"]
                else "no lane landed in the window, so no per landed lane figure")]
    for o, g in r["origins"].items():
        lines.append(f"  {o:<8}{g['cpu_s']:>9.1f} CPU s  {g['runs']} run(s)"
                     + (f"  {g['per_lane_cpu_s']:.1f} per landed lane" if g["per_lane_cpu_s"] is not None else "")
                     + (f"  reused {g['reused']} classes (saved {g['saved_cpu_s']:.0f} CPU s)" if g["reused"] else "")
                     + (f"  miss share {g['miss_share']:.0%} ({g['ran']} ran, {g['cached']} cached)"
                        if g["miss_share"] is not None else ""))
    return "\n".join(lines)


HOUR_ROWS = 24  # T-14123: the newest hours --cpu prints; the JSON holds every hour of the window


def overhead_by_hour(p, days, now=None):
    """T-14123: what closing tasks and starting headless runs cost, by UTC hour: {hours: {"2026-12-22T02": {closes,
    close_cpu_s, starts, probe_s}}, halves: [older, newer]}. It sums the ledger's close_cpu events (the checks a close
    reran) and guard_probe events (the guard's probes before a headless start). The halves are the window's two halves,
    each as CPU and probe seconds an hour, so a change made in between shows as a before and an after."""
    now = time.time() if now is None else now
    start, hours = now - days * 86400, {}
    halves = [{"close_cpu_s_per_hour": 0.0, "probe_s_per_hour": 0.0} for _ in range(2)]
    for e in c.ledger_events(p, ("close_cpu", "guard_probe"), since=c.iso(start)):
        at, d = c.parse_ts(e.get("ts")), e.get("data") if isinstance(e.get("data"), dict) else {}
        close = e.get("event") == "close_cpu"
        v = d.get("cpu_s" if close else "seconds")
        if not at or not start <= at.timestamp() <= now or type(v) not in (int, float) or not 0 <= v < 1e9:
            continue
        g = hours.setdefault(c.iso(at.timestamp())[:13], {"closes": 0, "close_cpu_s": 0.0, "starts": 0, "probe_s": 0.0})
        g["closes" if close else "starts"] += 1
        g["close_cpu_s" if close else "probe_s"] = round(g["close_cpu_s" if close else "probe_s"] + v, 2)
        half = halves[at.timestamp() >= (start + now) / 2]
        half["close_cpu_s_per_hour" if close else "probe_s_per_hour"] += v / (days * 12)
    return {"hours": dict(sorted(hours.items())), "halves": [{k: round(v, 2) for k, v in h.items()} for h in halves]}


def _overhead_text(r, days):
    if not r["hours"]:
        return f"Closes and headless starts: none recorded a cost in the last {days:g} day(s)."
    old, new = r["halves"]
    lines = [f"Closes and headless starts, seconds an hour, first and second half of the last {days:g} day(s): close CPU "
             f"{old['close_cpu_s_per_hour']:g} then {new['close_cpu_s_per_hour']:g}, start probes "
             f"{old['probe_s_per_hour']:g} then {new['probe_s_per_hour']:g}"]
    rows = list(r["hours"].items())
    lines += [f"  {h}h UTC  {g['closes']} close(s) {g['close_cpu_s']:.1f} CPU s  {g['starts']} start(s) {g['probe_s']:.1f} s of probes"
              for h, g in rows[-HOUR_ROWS:]]
    return "\n".join(lines + ([f"  and {len(rows) - HOUR_ROWS} earlier hour(s) (--json lists them)"] if len(rows) > HOUR_ROWS else []))


def _cpu(args, p, cli):
    r = cpu_by_origin(p, args.days)
    r["overhead"] = overhead_by_hour(p, args.days)
    return cli.out(args, r, _cpu_text(r) + "\n" + _overhead_text(r["overhead"], args.days))


def _by_cause(groups, sessions):
    """One row per cause over its verbs: the count and the sessions of all of them; `what` and `gap` are those of the
    verb with the most turns lost (the first one on a tie, in the ledger's order)."""
    out, top, sess = {}, {}, {}
    for key, g in groups.items():
        cause = key[0]
        m = out.setdefault(cause, {"cause": cause, "what": "", "gap": "", "count": 0})
        m["count"] += g["count"]
        sess.setdefault(cause, set()).update(sessions[key])
        if g["count"] > top.get(cause, 0):
            top[cause] = g["count"]
            m["what"], m["gap"] = g["what"], g["gap"]
    return out, sess


NOT_FAILURE_CAUSES = ("usage_error",)  # T-8610: a turn_waste cause logged for the record (a mistyped flag), left out of the rank, status and misses
HELD_GAPS = ("usage_hold",)  # T-10423: a usage hold's deny (the budget's pace) is a wait it chose, not a lost turn


def _real_waste(events):
    """T-8610: the turn_waste rows that are failures: a usage_error (argparse's own refusal of a mistyped flag) is logged,
    but ranked, counted and shown nowhere as a failure. T-10423: a held Workflow uses usage_hold, like a held Agent.
    The workflow gap instead reports a failed stage check. Legacy guard probes, like current ones, cost no turn."""
    out = []
    for e in events:
        d = e.get("data") or {}
        if str(d.get("cause") or "") in NOT_FAILURE_CAUSES:
            continue
        if str(d.get("cause") or "") == "guard_refusal" and (
                str(d.get("gap") or "") in HELD_GAPS or c.probe_session(e.get("session_id"))):
            continue
        out.append(e)
    return out


# T-14777. Hook denials outside fmguard.CATEGORIES. A new category stays unknown until reviewed here.
_REFUSAL_HOOKS = frozenset({
    "admission", "ask_prompt", "builder_check_deny", "builder_main", "cargo_hold", "deadline_wait", "fleet",
    "focus_failed", "gate_pipe_deny", "intent_conflict", "isolation", "lane_start", "lane_token_limit", "lease",
    "outward", "probe_first", "question_refused", "read", "report_write", "rm_var", "rules_down", "scheduled_prompt",
    "scheduled_switch", "search", "second_session", "self_match", "spawn", "state_env_ask", "stdin_hang", "taint_check",
    "unreadable_command", "user_rule", "wait_loop", "workflow",
})


def _waste_key(data):
    """The logger drops long or unsafe tool names. Group those refusals only by a known category.
    The space distinguishes this display label from every single-word tool or verb the ledger accepts."""
    cause, what = str(data.get("cause") or ""), str(data.get("what") or "")
    if cause == "guard_refusal" and not what:
        from fmguard import CATEGORIES
        gap = data.get("gap")
        if isinstance(gap, str) and (gap in _REFUSAL_HOOKS or gap in CATEGORIES):
            what = f"category {gap}"
    return cause, what


def turn_waste_rank(events, turn_tokens=None, per_cause=False):
    """T-5731: the wasted-turn causes, ranked by count times the median lead turn's tokens (the count alone with none):
    one row per cause and verb (`what`), keeping the gap its first row named, and `sessions`, how many sessions lost
    those turns (a session's count is its own: two sessions' identical refusals are one row of two sessions). With
    per_cause, one row per cause over all its verbs (_by_cause): what `sampo cost --turns` ranks. Ties keep the
    ledger's order."""
    groups, sessions = {}, {}
    for e in _real_waste(events):
        d = e.get("data") or {}
        key = _waste_key(d)
        g = groups.setdefault(key, {"cause": key[0], "what": key[1], "gap": c.plain(str(d.get("gap") or "")), "count": 0})
        g["count"] += 1
        sessions.setdefault(key, set()).add(str(e.get("session_id") or ""))
    if per_cause:
        groups, sessions = _by_cause(groups, sessions)
    for key, g in groups.items():
        g["sessions"] = len(sessions[key])
    rows = list(groups.values())
    for g in rows:
        g["score"] = g["count"] * turn_tokens if turn_tokens else g["count"]
    return sorted(rows, key=lambda g: -g["score"])


def _read_shape(shapes, path, e, since):
    """T-6309. Keep only a session, time and read/mixed/empty flag per reply, including its unmetered blocks."""
    msg, ts = e.get("message"), str(e.get("timestamp") or "")
    if not isinstance(msg, dict) or ts[:19] < since[:19]:
        return
    sid = e.get("sessionId")
    if not isinstance(sid, str) or not sid:
        sid = os.path.splitext(os.path.basename(path))[0]
    content = msg.get("content")
    if e.get("type") == "user":
        if not e.get("isMeta") and (isinstance(content, str) or isinstance(content, list) and any(
                isinstance(b, dict) and b.get("type") == "text" for b in content)):
            shapes[(sid, ts, "prompt")] = (sid, ts, False)
        return
    if e.get("type") != "assistant":
        return
    from sampo.hooks import _scout_read
    mid = msg.get("id")
    key = mid if isinstance(mid, str) and mid else (path, ts)
    # A text block does not erase a tool block. Any non-read in a parallel batch breaks the streak.
    session, first, reads = shapes.get(key, (sid, ts, None))
    for b in content if isinstance(content, list) else ():
        if isinstance(b, dict) and b.get("type") == "tool_use":
            reads = reads is not False and _scout_read(b.get("name"), b.get("input"))
    shapes[key] = (session, min(first, ts), reads)


def _turn_tokens(usage):
    if not any(usage.get(k) is not None for k in WEIGHTS):
        return None
    amounts = [_counter(usage.get(k)) for k in WEIGHTS]
    return sum(amounts) if None not in amounts else None


def _investigations(shapes, seen):
    """One row per run of five or more distinct read-only turns. Never estimate missing usage."""
    ordered = sorted(shapes.items(), key=lambda item: item[1][:2])
    for _, group in itertools.groupby(ordered, key=lambda item: item[1][0]):
        for reads, run in itertools.groupby(group, key=lambda item: bool(item[1][2])):
            if reads:
                amounts = [_turn_tokens(seen[key][1]) if key in seen else None for key, _ in run]
                if len(amounts) >= 5:
                    yield {"cause": "investigation_streak", "what": "", "gap": "read-only lead turns",
                           "count": len(amounts), "sessions": 1, "tokens": sum(amounts) if None not in amounts else None}


def _lead_turn_tokens(folders, since, *, with_count=False, streaks=None, workers=()):
    """Median tokens per distinct lead reply. One lead-only walk supplies the sample count and requested streaks."""
    totals = []
    # T-7353 measures a completed turn by its final block. This is separate from the billing reports.
    for _, usage, *_ in lead_replies(folders, since, final_block=True, streaks=streaks, workers=workers):
        if (n := _turn_tokens(usage)) is not None:
            totals.append(n)
    import statistics  # T-11060: lazy, off SessionStart's path
    median = int(statistics.median(totals)) if totals else None
    return (len(totals), median) if with_count else median


def turn_waste(p, days, *, measure_lead=False):
    """T-5731: the turn_waste rows of the window, one row per cause (its verbs summed), ranked by count times the lead's
    median turn; `top` is the cause that lost the most turns."""
    since = _since(days)
    c.flush_turn_waste(p)
    events = c.ledger_events(p, ("turn_waste", *_BUILDER_RUNS) if measure_lead else ("turn_waste",), since=since)
    workers = {key for e in events if e.get("event") in _BUILDER_RUNS
               and isinstance(key := _object(e).get("session_hash"), str)}
    evs = _real_waste(e for e in events if e.get("event") == "turn_waste")
    # T-7551. A quiet waste ledger says nothing about lead activity. Measure on explicit --turns requests
    # even then, keeping background status reads off the transcript path when they have nothing to rank.
    streaks = []
    measured, tokens = (None, None)
    if measure_lead or evs:
        measured, tokens = _lead_turn_tokens(project_folders(p), since, with_count=True, workers=workers,
                                             streaks=streaks if measure_lead else None)
    causes = turn_waste_rank(evs, tokens, per_cause=True)
    # The common ranking score remains count times median. Actual read tokens are reported separately.
    for row in streaks:
        row["score"] = row["count"] * (tokens or 1)
    if streaks:
        causes = sorted(causes + streaks, key=lambda row: -row["score"])
    turns = len(evs) + sum(row["count"] for row in streaks)
    return {"days": days, "median_turn_tokens": tokens, "lead_turns": measured, "turns": turns, "causes": causes,
            "top": causes[0] if causes else None}


def turn_waste_classes(p, days):
    """T-5731: the wasted turns of the window per class (a cause and its verb), most first, from the ledger alone: the
    targets' daily read (no transcript walk)."""
    c.flush_turn_waste(p)
    return turn_waste_rank(c.ledger_events(p, ("turn_waste",), since=_since(days)))


def turn_waste_by_day(p, days):
    """T-5731: the wasted turns per class per UTC calendar day of the window, {day: [{cause, what, count}]} with each day's
    classes by count: what `sampo status` and `sampo misses` show. The 24-hour lines (turn_waste_classes) are a rolling
    window, not this calendar split: each surface's label says which one it is."""
    c.flush_turn_waste(p)
    byday = collections.defaultdict(collections.Counter)
    for e in _real_waste(c.ledger_events(p, ("turn_waste",), since=_since(days))):
        d = e.get("data") or {}
        byday[str(e.get("ts") or "")[:10]][_waste_key(d)] += 1
    return {day: [{"cause": k[0], "what": k[1], "count": n} for k, n in cnt.most_common()]
            for day, cnt in sorted(byday.items())}


def _turns_text(r):
    n = r["lead_turns"]
    sample = ("lead usage not measured" if n is None else "no lead usage found" if not n else
              f"{n} measured lead turn{'s' if n != 1 else ''}, median {r['median_turn_tokens']} tokens")
    head = f"Wasted lead turns in the last {r['days']:g} day(s) ({sample})"
    if not r["causes"]:
        return head + "\n  none recorded in the waste ledger."
    head += ", ranked by count times median tokens" if r["median_turn_tokens"] else ", ranked by count"

    def detail(row):
        if row["cause"] == "investigation_streak":
            return "tokens unknown" if row.get("tokens") is None else f"{row['tokens']} tokens"
        return "" if row["cause"] == "guard_refusal" and row["what"] == f"category {row['gap']}" else row["gap"]

    lines = [head] + [f"  {x['cause']:<17} {x['count']:>4}x in {x['sessions']} session(s)  score {x['score']:>12}  "
                      f"{x['what'] or '-':<12} {c.plain(detail(x))}" for x in r["causes"]]
    top = r["top"]
    lines.append(f"Top cause: {top['cause']} behind {top['what'] or 'no sampo verb'}"
                 + (f": {gap}" if (gap := detail(top)) else "") + ".")
    return "\n".join(lines)


def _object(e):
    """T-8420 review: a ledger line's data as a dict; any other value (a string, a list, a number) is no data."""
    d = e.get("data")
    return d if isinstance(d, dict) else {}


def ledger_lanes(e):
    """T-8420 review: the lane ids a ledger line's task names: lanes.log_landed writes a whole train as one "T-1,T-2" task, so
    the id is split on commas (a blank or non-string part is dropped, a repeat is kept once, order kept)."""
    t = e.get("task")
    out = []
    for x in t.split(",") if isinstance(t, str) else ():
        x = x.strip()
        if x and x not in out:
            out.append(x)
    return out


def _shares(total, n):
    """T-8420 review: `total` shared over n lanes in whole parts that add back to total (the first lanes take the remainder)."""
    return [total // n + (1 if i < total % n else 0) for i in range(n)]


def rework_causes(events):
    """T-7440: the lenses that sent each fix round back (a pilot_fix event's lenses), most first, ties by name."""
    counts = {}
    for e in events:
        if e.get("event") == "pilot_fix":
            lenses = _object(e).get("lenses")
            for x in lenses if isinstance(lenses, list) else []:
                counts[str(x)] = counts.get(str(x), 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def lane_rows(lanes, events):
    """T-7440: one row per lane: its fresh tokens (input and output, every role's share) and the turns it lost (its
    turn_waste events). lanes is per_lane's {task: {role: share}}."""
    waste = {}
    for e in events:
        if e.get("event") == "turn_waste":
            for t in ledger_lanes(e):  # a train's "T-1,T-2" is each of its lanes
                waste[t] = waste.get(t, 0) + 1
    rows = []
    for t in sorted(set(lanes) | set(waste)):
        roles = lanes.get(t) or {}
        tokens = sum(int(s.get("input") or 0) + int(s.get("output") or 0) for s in roles.values())
        rows.append({"task": t, "tokens": tokens, "waste": waste.get(t, 0)})
    return rows


def lane_section(causes, rows):
    """T-7440: the lane lines of the cost report: the rework causes, the tokens per lane, the turn waste per lane."""
    return "\n".join([
        "rework causes: " + (", ".join(f"{k} {v}" for k, v in causes.items()) or "none"),
        "tokens per lane: " + (", ".join(f"{r['task']} {r['tokens']}" for r in rows) or "none"),
        "turn waste per lane: " + (", ".join(f"{r['task']} {r['waste']}" for r in rows if r["waste"]) or "none")])


def first_try_line(events):
    """T-7439: the first-try score line of the cost report, from lanepilot.first_try (the landing is the oracle)."""
    from sampo import lanepilot  # local: lanepilot imports the cli, which imports this module
    ft = lanepilot.first_try(events)
    if not ft["lanes"] and not ft["unlanded"]:
        return "first try: no landed lanes"
    lanes = ", ".join(f"{t} {100 if n == 0 else 0}% ({n} rework)" + (" not landed: open or dropped" if t in ft["unlanded"] else "")
                      for t, n in ft["per_lane"].items())  # one score per lane; a lane with rework that never landed is named
    return (f"first try: {ft['score']}% of {ft['lanes'] + len(ft['unlanded'])} lane(s) ({ft['lanes']} landed, "
            f"{len(ft['unlanded'])} not landed), {ft['rework']} rework round(s)\n"
            f"first try per lane: {lanes}")


def audit_read(events):
    """T-8420 review: {task: the diff bytes its pilot reviews read for audit}, summed over each pilot_review line's
    read figures ({lens: bytes}). A line whose data holds no such object counts for nothing."""
    out = {}
    for e in events:
        ts = ledger_lanes(e)
        read = _object(e).get("read") if e.get("event") == "pilot_review" and ts else None
        if isinstance(read, dict):
            nums = [v for v in read.values() if isinstance(v, int) and not isinstance(v, bool)]
            for t, part in zip(ts, _shares(sum(nums), len(ts))):  # one review's bytes are shared over a train's lanes
                out[t] = out.get(t, 0) + part
    return out


def audit_line(events):
    """T-8420 review: the audit cost line of the cost report: the bytes each lane's reviews read, from audit_read."""
    rows = audit_read(events)
    return "audit bytes read per lane: " + (", ".join(f"{t} {n}" for t, n in sorted(rows.items())) or "none")


def secret_scan_line(events):
    """T-12190: the cost line of the land gate's secret scan: its runs in the window, the mean seconds per run and the total."""
    secs = [s for e in events if e.get("event") == "secret_scan"
            and isinstance(s := _object(e).get("secs"), (int, float)) and not isinstance(s, bool) and math.isfinite(s)]
    if not secs:
        return "secret scan at land: no runs in the window"
    return f"secret scan at land: {len(secs)} run(s), {sum(secs) / len(secs):.1f} s each, {sum(secs):.1f} s in all"


def audit_usd(events):
    """T-8420 review (T-7658 asked for spend): {task: the dollars its audit runs cost}, summed over each review_cost line's
    usd (auditrun logs one per run). A missing, boolean, negative or non-finite usd counts for nothing."""
    out = {}
    for e in events:
        ts = ledger_lanes(e)
        usd = _object(e).get("usd") if e.get("event") == "review_cost" and ts else None
        if isinstance(usd, (int, float)) and not isinstance(usd, bool) and math.isfinite(usd) and usd >= 0:
            for t in ts:  # one run's dollars are shared over a train's lanes
                out[t] = out.get(t, 0.0) + float(usd) / len(ts)
    return out


def audit_usd_line(events):
    """T-8420 review: the audit dollars per lane, the cost figure beside the bytes line (T-7658: audits were 88% of spend)."""
    rows = audit_usd(events)
    return "audit usd per lane: " + (", ".join(f"{t} ${n:.4f}" for t, n in sorted(rows.items())) or "none")


SAMPO_CALL = re.compile(r"(?:^|[\s;&|(/])(?:sampo|fm)\s+(task\s+[a-z][a-z-]*|[a-z][a-z-]*)")  # T-6312: a call's verb


def _sampo_verb(cmd):
    """T-6312: the sampo verb a Bash command runs ("task new", "focus"), or "" when it runs none."""
    m = SAMPO_CALL.search(cmd or "")
    return " ".join(m.group(1).split()) if m else ""


def _script_shape(cmd):
    """T-6312: the first non-blank line of an inline python3 script (a heredoc body or a -c argument), or "" when the
    command runs no inline script. The shape names the script's kind, so it is cut to 80 characters."""
    if not re.search(r"\bpython3?\b", cmd or "") or not ("<<" in cmd or re.search(r"\s-c\s", cmd)):
        return ""
    body = cmd.split("\n", 1)[1] if "<<" in cmd and "\n" in cmd else re.split(r"\s-c\s", cmd, maxsplit=1)[-1]
    for line in body.splitlines():
        if line.strip():
            return c.redact(line.strip()[:80])  # a -c argument can carry a secret: the shape is shown, redacted
    return ""


def lead_sequences(folders, since, top=5):
    """T-6312: the lead's repeated sampo call sequences and inline script shapes, {sequences: [{calls, count, tokens}],
    scripts: [{shape, count, tokens}], chains}. A sequence is two or three sampo verbs run one after another in one turn
    chain: the lead's replies, with no message the user typed between them. A Bash call that runs no sampo verb breaks a
    run. A sequence or shape counts only where it repeats (two or more times); an occurrence's tokens are the tokens of
    the replies it spans. A subagent's file is left out. Ranked by count, then tokens."""
    replies, chains, cur = {}, [], []
    for path, e in _entries(list(folders), since, skip_subagents=True, lead_context=True):  # T-6893: a tool result is parsed only when it holds a text field
        if not isinstance(e, dict) or f"{os.sep}subagents{os.sep}" in path:
            continue
        m = e.get("message") if isinstance(e.get("message"), dict) else {}
        content = m.get("content") if isinstance(m.get("content"), list) else []
        if e.get("type") == "user":  # the user's typed words end a chain; a tool's result does not
            if isinstance(m.get("content"), str) or any(isinstance(x, dict) and x.get("type") == "text" for x in content):
                if cur:
                    chains.append(cur)
                    cur = []
            continue
        if e.get("type") != "assistant":
            continue
        usage = m.get("usage")
        tokens = _turn_tokens(usage) if isinstance(usage, dict) else None
        if tokens is None:
            # A span across an unmeasured reply would silently undercount its cost.
            if cur:
                chains.append(cur)
                cur = []
            continue
        mid = m.get("id") or (path, e.get("timestamp"))  # one reply is written once per content block
        if mid not in replies:
            replies[mid] = {"tokens": tokens, "cmds": []}
            cur.append(mid)
        replies[mid]["cmds"] += [str((x.get("input") or {}).get("command") or "") for x in content
                                 if isinstance(x, dict) and x.get("type") == "tool_use" and x.get("name") == "Bash"
                                 and isinstance(x.get("input"), dict)]
    if cur:
        chains.append(cur)
    seq_n, seq_tok, sc_n, sc_tok = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    for chain in chains:
        calls = []  # (verb or None, the index in the chain of the reply that ran it)
        pos = {mid: i for i, mid in enumerate(chain)}
        upto = [0]  # the tokens of the chain's first i replies, so a span's tokens are one subtraction
        for mid in chain:
            upto.append(upto[-1] + replies[mid]["tokens"])
        for mid in chain:
            for cmd in replies[mid]["cmds"]:
                calls.append((_sampo_verb(cmd) or None, pos[mid]))
                shape = _script_shape(cmd)
                if shape:
                    sc_n[shape] += 1
                    sc_tok[shape] += replies[mid]["tokens"]
        for n in (2, 3):
            for i in range(len(calls) - n + 1):
                run = calls[i:i + n]
                if any(v is None for v, _ in run):
                    continue
                key = " > ".join(v for v, _ in run)
                a, b = run[0][1], run[-1][1]
                seq_n[key] += 1
                seq_tok[key] += upto[b + 1] - upto[a]
    seqs = [{"calls": k, "count": seq_n[k], "tokens": seq_tok[k]} for k in seq_n if seq_n[k] >= 2]
    scripts = [{"shape": k, "count": sc_n[k], "tokens": sc_tok[k]} for k in sc_n if sc_n[k] >= 2]
    return {"sequences": sorted(seqs, key=lambda x: (-x["count"], -x["tokens"], x["calls"]))[:top],
            "scripts": sorted(scripts, key=lambda x: (-x["count"], -x["tokens"], x["shape"]))[:top], "chains": len(chains)}


def turn_sequences(p, days):
    """T-6312: the lead's repeated sampo call sequences and inline script shapes of the window, over the project's folders."""
    return lead_sequences(project_folders(p), _since(days))


def _sequences_text(r):
    lines = ["Lead call sequences: 2 or 3 sampo verbs in a row within one turn chain, repeated, by count with tokens:"]
    lines += [f"  {x['count']:>4}x {x['tokens']:>12} tokens  {x['calls']}" for x in r["sequences"]]
    if not r["sequences"]:
        lines.append("  none repeated.")
    lines.append("Inline python3 script shapes (first line), repeated, by count with tokens:")
    lines += [f"  {x['count']:>4}x {x['tokens']:>12} tokens  {x['shape']}" for x in r["scripts"]]
    if not r["scripts"]:
        lines.append("  none repeated.")
    return "\n".join(lines)


def _turns(args, p, cli):
    r = turn_waste(p, args.days, measure_lead=True)
    r.update(turn_sequences(p, args.days))
    return cli.out(args, r, _turns_text(r) + "\n" + _sequences_text(r))


def _local_parity(p, args, cli):
    """T-6089: the local reviewer against Claude's on the sampled lanes, per lens and lane class: how often the verdicts
    agree over every sample, the finding recall over the last PARITY_WINDOW, and whether the class routes back to Claude."""
    from sampo import lanepilot
    rows = lanepilot.parity_rows(p)
    # T-6135: score samples against later defects first. With no samples the full defect history cannot match.
    outcomes = lanepilot.outcome_recall(rows, lanepilot.defective_lanes(p)) if rows else {}
    groups = {}
    for r in rows:
        groups.setdefault((str(r.get("lens") or ""), str(r.get("class") or "")), []).append(r)
    out = []
    for (lens, cls), mine in sorted(groups.items()):
        agree = sum(1 for r in mine if r.get("match"))
        matched, total, window = lanepilot.parity_window(rows, lens, cls)
        out.append({"lens": lens, "class": cls, "samples": len(mine), "agreement": round(100 * agree / len(mine)),
                    "window": window, "recall": round(100 * matched / total) if total else None,
                    "routed_back": lanepilot.routed_back(rows, lens, cls), "outcome": outcomes.get((lens, cls))})
    lines = [f"Local reviewer against its outcomes on the sampled lanes (1 in {lanepilot.LOCAL_SAMPLE}, T-6089): per lens and "
             f"lane class, the outcome recall first (the defective lanes a later merge reverted or left red, that the local "
             f"verdict named), then Claude's agreement and finding recall over the last {lanepilot.PARITY_WINDOW} as a secondary "
             f"signal, and whether the class is routed back to Claude (recall under {round(100 * lanepilot.PARITY_FLOOR)}%)."]
    if not out:
        lines.append("No sampled lane has a local review yet.")
    for x in out:
        o = x["outcome"]
        oc = (f"outcome recall {o['recall']}% over {o['defective']} defective" if o else "outcome recall n/a (no defective lane yet)")
        recall = f"Claude recall {x['recall']}% over {x['window']}" if x["recall"] is not None else "Claude recall n/a (no Claude finding)"
        lines.append(f"  {x['lens']:<10} {x['class']:<20} {x['samples']:>3} sample(s)  {oc}  agreement {x['agreement']}%  {recall}"
                     f"  {'routed back to Claude' if x['routed_back'] else 'local'}")
    agree = lanepilot.lens_agreement(rows)  # T-10468: per lens across every class, 'too few' under LENS_FLOOR rows
    lines += ["", f"Agreement per lens (T-10468): the local verdict against Claude's over every sampled row of the lens, across "
                  f"lane classes; under {lanepilot.LENS_FLOOR} rows the lens is too few to read. Agreement is not correctness: "
                  f"it says the local reviewer matches Claude, not that either one is right."]
    if not agree:
        lines.append("  No lens has a local review yet.")
    for lens, x in sorted(agree.items()):
        read = f"too few (under {lanepilot.LENS_FLOOR} rows)" if x["too_few"] else "read"
        lines.append(f"  {lens:<10} {x['n']:>4} row(s)  agreed {x['agreed']}  agreement {x['pct']}%  {read}")
    builders = builder_parity_rows(p)  # T-6091: the builder side of the same record, per lane class
    lines += ["", builder_parity_text(builders)]
    from sampo import shadow  # T-3117/T-4168: the shadow local builds, per model (family and size) and per week
    srows = shadow.parity_rows(p)
    by_model = shadow.per_model(srows)
    sh = {"per_model": by_model, "weekly": shadow.weekly(srows), **shadow.model_verdicts(by_model),
          "rows": len(srows), "not_run": shadow.not_run(srows)}
    lines += ["", shadow_text(sh)]
    return cli.out(args, {"parity": out, "window": lanepilot.PARITY_WINDOW, "floor": lanepilot.PARITY_FLOOR,
                          "lens_agreement": agree, "builders": builders, "shadow": sh}, "\n".join(lines))


def shadow_text(sh):
    """T-4168: the local shadow builds per model: each class's rows, the rows whose local tests verdict agrees with Claude's,
    the classes a local model matches Claude on, and the weekly rows. No rows is one sentence."""
    head = ("Local shadow builds against Claude (T-3117/T-4168): a local model builds each accepted S lane once, graded by "
            "the lane's named tests; matched = the local verdict agrees with Claude's own measured verdict on the same tests; "
            "a shadow is never merged, so it has no landed count; failed and reworked count the local builds that failed or that "
            "the local reviewer sent back, with each failure's cause.")
    if not sh["rows"]:
        return head + "\nNo shadow build has finished yet."
    out = [head]
    if sh.get("not_run"):  # T-8197: a row with 0 tokens or no model never ran: counted here, never as matched or differed
        out.append(f"  {sh['not_run']} build(s) did not run (0 tokens or no model): counted as not run, never as matched.")
    for model, roll in sh["per_model"].items():
        for cls, s in roll.items():
            causes = ", ".join(f"{k} {v}" for k, v in sorted(s.get("causes", {}).items()))
            out.append(f"  {model:<12} {cls:<16} {s['n']:>3} build(s)  matched {s['matched']} ({round(100 * s['rate'])}%)  "
                       f"failed {s.get('failed', 0)}  reworked {s.get('reworked', 0)}"
                       + (f"  causes: {causes}" if causes else ""))
    out.append("  matches Claude (5+ builds, 80%+ agree): " + (", ".join(sh["matches"]) or "none yet"))
    for week, roll in sh["weekly"].items():
        won = ", ".join(k for k, v in roll.items() if v.get("match")) or "none"
        out.append(f"  week {week}: " + ", ".join(f"{k} {round(100 * v['rate'])}% of {v['n']}" for k, v in roll.items())
                   + f"  matches Claude: {won}")
    return "\n".join(out)


def _built_first(finishes, *, zero_checks=None):
    """Keep the first finish even when it ran no checks. A later green cannot replace an unknown first result."""
    first = {}
    for e in finishes:
        tid = e.get("task")
        if not tid or tid in first:
            continue
        data = e.get("data")
        first[tid] = None
        if isinstance(data, dict):
            runs, failed = data.get("runs"), data.get("failed")
            if type(runs) is int and type(failed) is int and failed >= 0:
                if runs > 0:
                    first[tid] = failed == 0
                elif runs == failed == 0 and zero_checks is not None:
                    zero_checks.add(tid)
    return first


def builder_parity_rows(p):
    """T-8198: join the same done cohort to its full ledger, including archived months.
    A finish attempt is separate from a landing. A requested change precludes first pass."""
    from sampo import localruns, outcomes
    rounds_by = collections.defaultdict(list)
    landed, requested = set(), set()
    # T-9818: join both measurements in one pass, including project-wide smoke rows without a task.
    finishes, followups = [], []
    kinds = ("changes_asked", "audit_prepped", "finish", "lane_landed", "correction", "smoke")
    for e in c.ledger_events(p, kinds):
        tid, event = e.get("task"), e.get("event")
        if event in ("correction", "smoke"):
            followups.append(e)
            continue
        if not isinstance(tid, str) or not tid:
            continue
        if event == "lane_landed":
            landed.update(ledger_lanes(e))
        elif event == "finish":
            finishes.append(e)
        else:
            rounds_by[tid].append(e)
            if event == "changes_asked":
                requested.add(tid)
    rounds = {t: outcomes.review_rounds(ev) for t, ev in rounds_by.items()}
    zero_checks = set()
    first = _built_first(finishes, zero_checks=zero_checks)
    for tid in requested:
        if first.get(tid) is True:
            first[tid] = False
    briefs = c.load_briefs(p, include_archive=True)
    outs = outcomes.outcomes(p, briefs=briefs, followups=followups)
    for b in briefs:
        if b.id in outs:
            merged = str(b.meta.get("lane_stop") or "").split()[:1] == ["merged"]
            outs[b.id]["merged"] = merged or b.id in landed
    attempts = localruns.read_attempts(p)
    rows = localruns.builder_parity(attempts, outs, first, rounds)
    # T-14689: show which unmeasured first finishes explicitly ran zero checks.
    # A local attempt belongs only to the local side, where the first landing is the measure.
    zero_checks.difference_update(str(a.get("task")) for a in attempts)
    counts = collections.Counter(f"{o.get('tier') or '-'}/{o.get('type') or '-'}"
                                 for tid in zero_checks if (o := outs.get(tid)))
    for key, row in rows.items():
        row["claude"]["zero_checks"] = counts[key]
    return rows


def builder_parity_text(rows):
    """T-6091: one line per lane class: the local and Claude first-pass rates (of the lanes each built), their review rounds
    and the local share of the class's lanes. A class with no lane yet is not listed; no lanes at all is one sentence."""
    head = ("Builder lanes by class, local against Claude (T-6091): first-pass, review rounds, and the local share of the lanes built "
            "(local uses the first attempt's landing. Claude is the historical label for done tasks without "
            "a local attempt and uses a checked first finish with no requested changes).")
    if not rows:
        return head + "\nNo lane built locally or by Claude yet."

    def rate(s):
        if not s["tasks"]:
            return "no lanes"
        n = s.get("measured", s["tasks"])
        known = f"{round(100 * s['first_pass'] / n)}% of {n}" if n else "unknown"
        detail = f", {s['zero_checks']} with zero checks" if s.get("zero_checks") else ""
        return known if n == s["tasks"] else f"{known} ({s['tasks'] - n} unmeasured{detail})"

    def train(s):  # the train result and the post-land follow-ups, each as a count of the lanes built
        return f"landed {s.get('landed', 0)}/{s['tasks']}, follow-ups {s.get('followups', 0)}"
    out = [head]
    for cls, r in sorted(rows.items()):
        lo, cl = r["local"], r["claude"]
        out.append(f"  {cls:<16} local {rate(lo)} first-pass, rounds {lo['rounds'] if lo['rounds'] is not None else '-'}, "
                   f"{train(lo)}; Claude {rate(cl)} first-pass, rounds {cl['rounds'] if cl['rounds'] is not None else '-'}, "
                   f"{train(cl)}; local share {round(100 * r['local_share'])}%")
    return "\n".join(out)


def cmd_cost(args):
    from sampo import cli
    p = cli.resolve(args)
    if getattr(args, "stages", False):
        from sampo import flowreport
        windows = flowreport.stage_windows(p)
        return cli.out(args, {"stages": windows}, "\n".join(flowreport.score_lines(windows)))
    if getattr(args, "all_in", False):  # T-9657: the all-in bill, every transcript family
        return _all_in(p, args, cli)
    if getattr(args, "local_parity", False):  # T-6089
        return _local_parity(p, args, cli)
    if getattr(args, "cpu", False):  # T-6006
        return _cpu(args, p, cli)
    if getattr(args, "turns", False):  # T-5731
        return _turns(args, p, cli)
    if getattr(args, "native_record", None):  # T-9071
        return _native_record(p, args, cli)
    if getattr(args, "vs_native", False):  # T-6060
        return _vs_native(p, args, cli)
    if any(getattr(args, k, False) for k in ("per_lane", "save_baseline", "compare_baseline")):  # T-5950
        args.per_lane = True  # the baseline flags imply it (the help says so)
        return _per_lane(p, args, cli)
    if getattr(args, "refresh_cache", False):  # T-1083 review: the Stop hook's detached refresh
        old = _read_cache(p)
        if old and time.time() - old["ts"] < 60:  # another refresh just ran
            return 0
        try:
            c.write_atomic(_cache_path(p), json.dumps({**(old or {"costs": {}}), "size": (old or {}).get("size", 0),
                                                       "ts": time.time()}))  # claim it: no second scan meanwhile
        except OSError:
            pass
        os.makedirs(os.path.dirname(_cache_path(p)), exist_ok=True)
        size, costs = _transcripts_size(p), task_costs(p, 90)
        c.write_atomic(_cache_path(p), json.dumps({"size": size, "ts": time.time(), "costs": dict(costs)}))
        try:
            record_cache_miss_rows(p)  # T-10936: one spend row per prompt-cache miss; the cursor keeps passes idempotent
        except Exception:  # a pass over the transcripts never fails the refresh it rides along with
            pass
        return 0
    if getattr(args, "sweep", False):
        sweep(p)
        from sampo import triggers
        triggers.poll_comments(p)  # T-11113: off until the user gives pr-comment a budget
        return 0
    if getattr(args, "task", None):
        return _task(args, p, cli)
    if getattr(args, "by_role", False):
        return _by_role(p, args, cli)
    if getattr(args, "by_model", False):
        return _by_model(p, args, cli)
    if getattr(args, "by_effort", False):
        return _by_effort(p, args, cli)
    if getattr(args, "by_cards", False):  # T-8204
        return _by_cards(p, args, cli)
    if getattr(args, "speed", False):  # T-6463: build-to-land speed and lanes landed per day
        return _speed(p, args, cli)
    if getattr(args, "route_share", False):  # T-13185: the MCP share of the reads the server serves
        return _routes(p, args, cli)
    if getattr(args, "forecast", False):
        return _forecast(args, cli)
    folder = transcripts_dir(p.root)
    folders = project_sources(p)  # T-3938: the sessions run in worktrees and lanes, each with its own folder; T-10615: and the other harnesses' stores
    if getattr(args, "lead", False):  # T-5769: a harness with no Claude Code transcripts (sampo code) reads zero turns
        return _lead(folder, cli, args)  # the keeper's lead is the main thread: a lane's session is not in its median
    if not _live(folders):
        raise cli.UsageError(f"no Claude Code transcripts for this project at {_where(folders or [folder])}")
    if getattr(args, "outputs", False):
        return _outputs(folders, args, cli)
    if getattr(args, "tool_price", False):  # T-6153
        return _tool_price(folders, args, cli)
    if getattr(args, "repeat_reads", False):  # T-6064
        return _repeat_reads(folders, args, cli)
    share = collections.Counter()
    if getattr(args, "sessions", False):  # a subagent's own context isn't its parent's per-turn figure
        return _sessions(scan(folders, _since(args.days), sidechains=False, kinds=True)[0], args, cli,
                         parts=lead_parts(_entries(folders, _since(args.days), need='"attachment"')))  # T-6310
    since, spent = _since(args.days), [0.0, collections.Counter(), collections.Counter()]
    repeats = _RepeatReads(since)  # T-6064: fed by the same pass (no second walk of the transcripts)

    def each_file():  # T-3521: one read of the transcripts for tokens and time (3.1 GB a week was parsed twice, 48-75 s
        # under load), one file's entries held at a time (timing alone held the week's, and the GC walked them all)
        nonlocal repeats
        for _, rows in itertools.groupby(_entries(folders, since), key=lambda r: r[0]):
            rows = list(rows)
            model, tool, shell = timing(folders, since, rows)
            spent[0] += model
            spent[1].update(tool)
            spent[2].update(shell)
            if repeats is not None:
                try:
                    for row in rows:
                        repeats.feed(*row)
                except Exception:  # a line in a shape this reader doesn't know: the figure is left out, the rest is not
                    repeats = None
            yield from rows
    ctx = {}  # T-4704: what entered the context per ISO week, gathered in the same pass
    msgs, tools = scan(folders, since, share, entries=each_file(), ctx=ctx)
    totals, by_task, by_session = collections.Counter(), collections.Counter(), collections.Counter()
    lines = _timelines(p, args.days)  # T-1083 review: each turn to its own session's task
    spans, retry = retry_windows(p, args.days), collections.Counter()
    for ts, sid, usage in msgs:
        for k in WEIGHTS:
            totals[k] += _counter(usage.get(k)) or 0
        w, task = weighted(usage), _task_for(lines, sid, ts[:19]) or "(no task)"
        by_task[task] += w
        if _retrying(spans, task, ts[:19]):
            retry[task] += w
        by_session[sid] += w
    if not msgs:  # R3 canary: transcripts are Claude Code's internal format and may change under us
        return cli.out(args, {"days": args.days, "messages": 0},
                         f"No token usage found in {_where(folders)} for the last {args.days:g} day(s): nothing ran, or the "
                         f"transcript format changed (fm cost reads message.usage on assistant lines).")
    total = sum(by_task.values()) or 1
    tool_total = sum(tools.values()) or 1
    first = {}  # R3: each session's first reply shows the context every turn starts from (system, tools, rules, hooks)
    for ts, sid, usage in sorted(msgs, key=lambda x: x[0]):
        first.setdefault(sid, sum(_counter(usage.get(k)) or 0 for k in c.PROMPT_TOKENS))
    base = sorted(first.values())[len(first) // 2] if first else 0
    model_s, tool_s, shell_s = spent
    active = model_s + sum(tool_s.values())
    unex = unexplained_spend(p, msgs, args.days)
    unex_line = unexplained_line(unex)
    weeks = context_weeks(msgs, ctx, closed_by_week(p))
    data = {"days": args.days, "messages": len(msgs), "tokens": dict(totals), "input_equivalent": round(total),
            "unexplained": unex, "context": weeks,
            "by_task": dict(by_task.most_common()), "retry_by_task": dict(retry), "by_session": dict(by_session.most_common()),
            "tool_result_chars": dict(tools.most_common()), "session_start_context": base,
            "foreman_share": {"all": share["all"], "chars": {k: v for k, v in share.most_common()
                                                             if k != "all" and not k.startswith("fm:")},
                              "fm_verbs": {k[3:]: v for k, v in share.most_common() if k.startswith("fm:")}},
            "time": {"active_s": round(active), "model_s": round(model_s),
                     "tools_s": {k: round(v) for k, v in tool_s.most_common()},
                     "shell_s": {k: round(v) for k, v in shell_s.most_common()}}}
    if repeats is not None:  # T-6064
        got = repeats.result()
        data["repeat_reads"] = {k: got[k] for k in ("main", "sub", "repeat_bytes", "avoided_bytes")}
    pct =lambda v: f"{100 * v / (active or 1):.0f}%"
    when = (f"\nTime, active ({c.fit(_dur(active), 12)}; waiting on you and gaps over {IDLE_S // 60} min left out): "
            f"model {pct(model_s)} · " + " · ".join(
                f"{k} {pct(v)}" + (" (" + ", ".join(f"{p} {pct(s)}" for p, s in shell_s.most_common(4)) + ")"
                                    if k == "Bash" and shell_s else "") for k, v in tool_s.most_common(5))) if active else ""
    text = (f"Tokens, last {args.days} day(s), {len(by_session)} session(s), {len(msgs)} replies: "
            + " · ".join(f"{SHORT[k]} {_human(totals[k])}" for k in WEIGHTS)
            + f" ≈ {_human(total)} input-equivalent (cache reads ×0.1, writes ×1.25 or ×2 on the 1 h cache, output ×5)"
            + "\nBy task: " + " · ".join(f"{t} {_human(v)} ({100 * v / total:.0f}%"
                                      + (f", retry {_human(retry[t])}" if retry[t] else "") + ")"
                                      for t, v in by_task.most_common(8))
            + ("\n" + unex_line if unex_line else "")
            + "\nTool results (what filled the context): " + " · ".join(
                f"{t} {100 * v / tool_total:.0f}%" for t, v in tools.most_common(6))
            + "\nSessions: " + " · ".join(f"{s[:8]} {_human(v)}" for s, v in by_session.most_common(5))
            + _share_line(share)
            + (repeat_line(data["repeat_reads"]) if "repeat_reads" in data else "")
            + (f"\nContext at the first reply of a session (median): {_human(base)} tokens, re-read every turn"
               if base else "") + when + context_text(weeks))
    from sampo import lanes  # T-6463: the lane speed now, beside the week ending 2026-11-22 it is read against
    text += "\n" + lanes.speed_text(lanes.landing(p), lanes.landing(p, lanes.SPEED_BASELINE))
    cli.out(args, data, text)


BUST_MIN = 30000  # a turn re-writing over half of a context this big lost its cache (T-0703)


def _busts(prev, ctx, w):
    """T-10936: the one bust rule, shared by the per-session busts and the cache-miss rows: the turn before held a context
    past BUST_MIN and this turn re-wrote over half of its own context, also past BUST_MIN."""
    return prev > BUST_MIN and ctx > BUST_MIN and w > ctx / 2
# T-1797: a session averaging past the lead's compact window (setup.LEAD_WINDOW, 750K since T-10931) compacted late.
# BURN_CONTEXT (150k) is the account-wide early warning; this is the per-session regression line. Literal: setup imports cost.
SESSION_OVER = 750_000
CACHE_TTL_S, CACHE_TTL_1H_S = 300, 3600  # the prompt cache's default lifetime: a bust after a longer gap is the ttl, else a context edit


def _epoch(ts):
    try:
        return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
    except (ValueError, OverflowError, OSError):
        return None


SPLIT = {"cache_read_input_tokens": "cache read", "cache_creation_input_tokens": "cache write", "input_tokens": "fresh",
         "output_tokens": "output"}

MISS_WINDOW_DAYS = 2  # T-10936: how far back the miss pass looks; the cursor keeps later passes to new misses only


def miss_cost(u):
    """T-10936: what one cache miss cost over a hit, in dollars at WEIGHTS' rates — the haiku list prices the weights
    mirror (a re-write at 1.25 where a read would have been 0.1, per million tokens): the written tokens at the write
    price, minus the reads they should have been (T-0703's bust_cost, per turn, in dollars). A 1 h write's extra is
    weighted()'s with its cache_creation dict. A miss on a dearer family costs more; this is the floor, never over."""
    w = u.get("cache_creation_input_tokens") or 0
    return (weighted({"cache_creation_input_tokens": w, "cache_creation": u.get("cache_creation")})
            - w * WEIGHTS["cache_read_input_tokens"]) / 1e6


def miss_rows(folders, since):
    """T-10936: scan's rows with the sidechain flag: (ts, session, usage, sidechain) per assistant message since the
    cutoff, deduped by message id the same way (a reply split over lines repeats its usage). A turn is a subagent's
    when its file sits in a `subagents` folder (T-7353) or the entry carries isSidechain (T-1797). Its session is
    SESSION/AGENT: each subagent has a context and a cache of its own under its parent's sessionId, and walked as one
    session every change of speaker read as a miss."""
    msgs = {}
    for path, e in _entries(folders, since, need='"usage"'):
        m = e.get("message")
        if e.get("type") != "assistant" or not isinstance(m, dict) or not isinstance(m.get("usage"), dict):
            continue
        ts = str(e.get("timestamp") or "")
        n = os.path.basename(path)
        apart = f"{os.sep}subagents{os.sep}" in path
        side = apart or bool(e.get("isSidechain"))
        who = re.sub(r"[^\w.-]", "_", n[:-6] if apart else str(e.get("agentId") or "sidechain"))[-40:] if side else ""  # a row's detail holds 120
        msgs[m.get("id") or (n, ts)] = (ts, str(e.get("sessionId") or n[:-6]) + (f"/{who}" if side else ""), m["usage"], side)
    return list(msgs.values())


def cache_misses(rows):
    """T-10936: the prompt-cache misses of the usage rows alone — (ts, session, usage, sidechain), walked per session
    in time order. A turn is a miss when the turn before it held a context over BUST_MIN and this one re-wrote over
    half of a context past BUST_MIN instead of reading it back (T-0703's bust rule: the cache was lost). Each miss
    carries its role ("sub" for a sidechain turn, else "main") and why: "expiry" when the gap from the previous turn
    is past the cache's lifetime — the one its last write chose (CACHE_TTL_1H_S after a 1 h write, T-1820, else
    CACHE_TTL_S) — and "prefix" otherwise (the context changed under a warm cache). Returns [(ts, session, role,
    why, usage)], in time order; a hit is never in it."""
    out = []
    per = collections.defaultdict(list)
    for ts, sid, u, side in rows:
        per[sid].append((ts, u, side))
    for sid, turns in per.items():
        prev, prev_t, ttl = 0, None, None
        for ts, u, side in sorted(turns, key=lambda x: x[0]):
            w = u.get("cache_creation_input_tokens") or 0
            ctx = sum(u.get(k) or 0 for k in c.PROMPT_TOKENS)
            t = _epoch(ts)
            if _busts(prev, ctx, w):
                why = ("expiry" if t and prev_t and t - prev_t > (ttl or (CACHE_TTL_1H_S if one_hour(u) else CACHE_TTL_S))
                       else "prefix")
                out.append((ts, sid, "sub" if side else "main", why, u))
            if w:
                ttl = CACHE_TTL_1H_S if one_hour(u) else CACHE_TTL_S
            prev, prev_t = ctx, t
    out.sort(key=lambda m: m[0])
    return out


def record_misses(rows, after=None):
    """T-10936: classify usage rows and write one spend row per miss through budget.record_cache_miss. `after` is the
    cursor ({session: the newest miss ts a previous pass recorded}): a miss at or before it is not written again (the
    ledger is append-only, so the cursor is what makes the passes idempotent). Returns [(ts, session)] recorded."""
    from sampo import budget
    after = after or {}
    got = []
    for ts, sid, role, why, u in cache_misses(rows):
        if ts <= after.get(sid, ""):
            continue
        budget.record_cache_miss(sid, role, why, u.get("cache_creation_input_tokens") or 0, miss_cost(u))
        got.append((ts, sid))
    return got


def record_cache_miss_rows(p, days=MISS_WINDOW_DAYS):
    """T-10936: the detached refresh's miss pass — never inline in the Stop hook's 5 s: the misses of the last `days`
    of the project's transcripts, one spend row each, minus the ones a previous pass recorded. Row count returned."""
    folders = _live(project_sources(p))
    if not folders:
        return 0
    # beside the cost cache, not in sessions/, where the pane's readers take any *.json for a session snapshot
    path = os.path.join(c.state_dir(), "cache", f"cache-misses-{p.slug}.json")  # (T-1083 review)
    try:
        with open(path, encoding="utf-8") as f:
            cursor = json.load(f)
        cursor = cursor if isinstance(cursor, dict) else {}
    except (OSError, ValueError):
        cursor = {}
    since = _since(days)
    got = record_misses(miss_rows(folders, since), after=cursor)
    if got:
        cursor = {k: v for k, v in cursor.items() if isinstance(v, str) and v >= since}  # older turns are not read again
        for ts, sid in got:
            if ts > cursor.get(sid, ""):
                cursor[sid] = ts
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            c.write_atomic(path, json.dumps(cursor))
        except OSError:
            pass  # no cursor: the next pass re-reads the window and re-records — a duplicate row, never a crash
    return len(got)


_MISS = re.compile(r"(\S+) (main|sub) (expiry|prefix) miss_usd=(\d+(?:\.\d+)?)$")


def booked_misses(days, sessions):
    """T-10936: the prompt-cache misses the ledger holds for these sessions, by who paid: {"main" | "sub": {misses, usd,
    expiry, prefix, agents}}. agents: how many contexts they fell in (a subagent has its own)."""
    from sampo import budget
    out, seen = {}, collections.defaultdict(set)
    for r in budget.ledger(days=max(1, math.ceil(days)), limit=None):
        m = _MISS.match(str(r.get("detail") or "")) if r.get("feature") == "cache_miss" else None
        if not m or m[1].split("/")[0] not in sessions:
            continue
        row = out.setdefault(m[2], {"misses": 0, "usd": 0.0, "expiry": 0, "prefix": 0})
        row["misses"] += 1
        row["usd"] = round(row["usd"] + float(m[4]), 4)
        row[m[3]] += 1
        seen[m[2]].add(m[1])
    return {k: dict(v, agents=len(seen[k])) for k, v in sorted(out.items())}


def _sessions(msgs, args, cli, parts=None):
    """T-0703: per session, the context every turn re-reads (the 78% of spend that is cache reads), its weighted split
    and the cache busts: turns that re-wrote over half of a context past BUST_MIN tokens. T-6310: `parts` (lead_parts)
    names, per session, the parts of the lead's context over their bytes per call (lead_budgets)."""
    rows = {}
    for ts, sid, u, *kind in sorted(msgs, key=lambda x: x[0]):
        r = rows.setdefault(sid, {"session": sid, "turns": 0, "busts": 0, "ctx": 0, "prev": 0, "prev_t": None,
                                  "causes": collections.Counter(), "tokens": collections.Counter(), "h1": 0,
                                  "bust_cost": 0.0, "ttl": None, "kinds": []})
        r["kinds"].append((ts, sid, u, kind[0] if kind else "other"))
        ctx = sum(_counter(u.get(k)) or 0 for k in c.PROMPT_TOKENS)
        w = _counter(u.get("cache_creation_input_tokens")) or 0
        t, h = _epoch(ts), one_hour(u) or 0
        if _busts(r["prev"], ctx, w):  # T-0959: the cache expired, or the prefix changed
            r["busts"] += 1
            ttl = r["ttl"] or (CACHE_TTL_1H_S if h else CACHE_TTL_S)  # T-1820: the lifetime its last write chose
            r["causes"]["ttl" if t and r["prev_t"] and t - r["prev_t"] > ttl else "context edit"] += 1
            r["bust_cost"] += weighted({"cache_creation_input_tokens": w, "cache_creation": u.get("cache_creation")}) \
                - w * WEIGHTS["cache_read_input_tokens"]  # re-written instead of read
        r["h1"] += h
        if w:
            r["ttl"] = CACHE_TTL_1H_S if h else CACHE_TTL_S
        r["turns"], r["ctx"], r["prev"], r["prev_t"] = r["turns"] + 1, r["ctx"] + ctx, ctx, t
        for k in WEIGHTS:
            r["tokens"][k] += _counter(u.get(k)) or 0
    out = []
    for r in rows.values():
        spend = {k: r["tokens"][k] * WEIGHTS[k] for k in WEIGHTS}
        spend["cache_creation_input_tokens"] += r["h1"] * (WRITE_1H - WEIGHTS["cache_creation_input_tokens"])
        out.append({"session": r["session"], "turns": r["turns"], "avg_context": r["ctx"] // r["turns"],
                    "over": r["ctx"] // r["turns"] > SESSION_OVER,
                    "busts": r["busts"], "bust_causes": dict(sorted(r["causes"].items())), "tokens": dict(r["tokens"]),
                    "triggers": trigger_rows(r["kinds"]),
                    "input_equivalent": round(sum(spend.values())), "bust_cost": round(r["bust_cost"]),
                    "split": {name: round(100 * spend[k] / (sum(spend.values()) or 1)) for k, name in SPLIT.items()}})
    out.sort(key=lambda s: -s["input_equivalent"])
    budgets = lead_budgets() if parts else {}  # T-6310: a part's bytes over its turns, against its budget
    for s in out:
        per = {k: n // max(s["turns"], 1) for k, n in (parts or {}).get(s["session"], {}).items()}
        s["over_budget"] = [{"part": k, "bytes_per_call": v, "budget": budgets[k]} for k, v in sorted(per.items())
                            if k in budgets and v > budgets[k]]
    over = sum(s["over"] for s in out)
    by_trigger = trigger_rows(k for r in rows.values() for k in r["kinds"])
    reread = sum(v["cache_read"] for v in by_trigger.values()) or 1
    for v in by_trigger.values():
        v["share_of_cache_read"] = round(100 * v["cache_read"] / reread)
    avoid = max((k for k in by_trigger if k in AVOIDABLE), key=lambda k: by_trigger[k]["cache_read"], default=None)
    largest = {"kind": avoid, **by_trigger[avoid]} if avoid else None
    misses = booked_misses(args.days, {s["session"] for s in out})
    whose = {"main": "main threads", "sub": "subagents"}
    missed = "; ".join(f"{whose[k]} {v['misses']} in {v['agents']} context{'s' * (v['agents'] != 1)} (${v['usd']:.2f} or more; "
                       f"{v['expiry']} expired, {v['prefix']} changed prefix)" for k, v in misses.items())

    def kinds_line(t, top=None):
        n = lambda v: f"{v['turns']} turn{'s' * (v['turns'] != 1)}"
        return ", ".join(f"{k} {n(v)} ({_human(v['cache_read'])})" for k, v in list(t.items())[:top])
    text = (f"Sessions, last {args.days:g} day(s), costliest first, main thread only (the context a turn re-reads is "
            "most of the cost):\n"
            + "\n".join(f"  {s['session'][:12]}: {s['turns']} turns, {_human(s['avg_context'])} context per turn, "
                        f"≈ {_human(s['input_equivalent'])} input-equivalent (" + ", ".join(
                            f"{k} {v}%"
                            for k, v in s["split"].items()) + f"), {s['busts']} bust{'s' * (s['busts'] != 1)}"
                        + (" (" + ", ".join(f"{n} {k}" for k, n in s["bust_causes"].items())
                           + f") ≈ {_human(s['bust_cost'])} lost" if s["busts"] else "")
                        + (f" ⚠ over {_human(SESSION_OVER)} a reply: compacted late (one started after fm install-user and a restart "
                           "shouldn't)" if s["over"] else "")
                        + f"\n      started by: {kinds_line(s['triggers'], 6)}"
                        + ("\n      over budget per call: " + "; ".join(
                            f"{o['part'].replace('_', ' ')} {o['bytes_per_call']:,} > {o['budget']:,}"
                            for o in s["over_budget"]) if s["over_budget"] else "")
                        for s in out[:15]) + (f"\n  {over} session(s) average over {_human(SESSION_OVER)} a reply" if over else "")
            + "\nTurns by what started them, all sessions (in brackets the cache-read tokens those turns re-read): "
            + kinds_line(by_trigger)
            + (f"\nLargest avoidable kind: {avoid} ({largest['turns']} turns, {_human(largest['cache_read'])} re-read, "
               f"{largest['share_of_cache_read']}% of all re-read; avoidable = {', '.join(AVOIDABLE)})" if avoid else "")
            + (f"\nPrompt-cache misses booked: {missed}" if missed else "")
            + ("\n  Busts: a ttl one outlasted the cache (5 min, or 1 h when the session writes 1 h): fewer long idle "
               "gaps. A context edit changed the prefix: CLAUDE.md, rules, tools or MCP servers edited mid-session, "
               "or a model switch." if any(s["busts"] for s in out[:15]) else "")
            if out else f"No token usage in the last {args.days:g} day(s).")
    return cli.out(args, {"days": args.days, "sessions": out, "by_trigger": by_trigger, "largest_avoidable": largest,
                          "cache_misses": misses}, text)


ROLE_FEATURES = {"run-plan": "plan", "check-writer": "plan","run": "build", "run.build": "build", "builder": "build", "review": "review",
                 "run.land": "land", "run.chores": "chores"}


def by_role(p, days):
    """T-10523. A successful worker exit or direct merge is a finished operation. Only a task receipt proves delivery."""
    from sampo import budget
    rows = {role: dict(runs=0, finished=0, unknown=0, unpriced=0, usd=0.0, estimated_usd=0.0, tasks=0, repeats=0)
            for role in ROLE_FEATURES.values()}
    seen = set()
    for e in budget.ledger(days, limit=None):
        if e.get("project") != p.slug:
            continue
        feature = e.get("source_feature") or e.get("feature")
        role = ROLE_FEATURES.get(feature) if isinstance(feature, str) else None
        if not role or (feature == "run" and e.get("role") not in (None, "builder")):
            continue
        r = rows[role]
        r["runs"] += _count(e.get("runs")) or 1
        finished = e.get("pool_finished")
        r["finished"] += finished is True
        r["unknown"] += type(finished) is not bool
        usd = e.get("usd")
        if _finite(usd) and usd >= 0:
            r["estimated_usd" if e.get("estimated") else "usd"] += usd
        else:
            r["unpriced"] += 1
        r["estimated_usd"] += e.get("assumed_usd") or 0
        match = re.match(r"^(T-\d+)(?:\s|$)", str(e.get("task") or e.get("detail") or ""))
        participants = {match[1]} if match else set()
        if isinstance(group := e.get("task_group"), list):
            participants.update(t for t in group if isinstance(t, str) and re.fullmatch(r"T-\d+", t))
        for tid in participants:  # a shared charge is counted once above
            key = role, tid
            r["repeats" if key in seen else "tasks"] += 1
            seen.add(key)
    for r in rows.values():
        for key in ("usd", "estimated_usd"):
            r[key] = round(r[key], 4)
    return rows


def _by_role(p, args, cli):
    if not _finite(args.days) or args.days <= 0:
        raise cli.UsageError("--days must be finite and positive")
    days = math.ceil(args.days)
    try:
        rows = by_role(p, days)
    except OverflowError:
        raise cli.UsageError("--days exceeds the calendar range") from None
    lines = [f"Worker operations in the last {days} local day(s). Task delivery is tracked separately.",
             "role     runs  finished  unknown  tasks  repeats  unpriced         usd   estimated"]
    for role, r in rows.items():
        lines.append(f"{role:<7} {r['runs']:5} {r['finished']:9} {r['unknown']:8} {r['tasks']:6} {r['repeats']:8}"
                     f" {r['unpriced']:9} {('$' + format(r['usd'], '.2f')):>11} {('$' + format(r['estimated_usd'], '.2f')):>11}")
    lines.append("Runs count attempts. Finished, unknown outcome and unpriced counts use ledger rows. "
                 "Repeats count additional rows for the same role and task.")
    return cli.out(args, {"days": days, "by_role": rows}, "\n".join(lines))


def _by_model(p, args, cli):
    """T-0487: tasks finished per model and type/tier, with their verification grades, from task_done events (those
    since T-0487 carry them); what a router picking the cheapest model that passes would read."""
    since, rows = _since(args.days), {}
    for e in c.ledger_tail(p, 20000, kinds=("task_done",)):
        d = e.get("data") or {}
        if e.get("event") == "task_done" and d.get("tier") and str(e.get("ts", ""))[:19] >= since:
            r = rows.setdefault(str(d.get("model") or "unknown"), {}).setdefault(f"{d.get('type')} {d['tier']}",
                                                                                   {"passed": 0, "verified": {}})
            r["passed"] += 1
            r["verified"][str(d.get("verified"))] = r["verified"].get(str(d.get("verified")), 0) + 1
    lines = [f"Tasks finished by model, last {args.days:g} day(s):" if rows else
             f"No finished task recorded its model in the last {args.days:g} day(s) (fm task finish records it)."]
    lines += [f"  {m} · {k}: {r['passed']} passed ({', '.join(f'{n} {g}' for g, n in sorted(r['verified'].items()))})"
              for m, kinds in sorted(rows.items()) for k, r in sorted(kinds.items())]
    return cli.out(args, {"days": args.days, "by_model": rows}, "\n".join(lines))


def _by_cards(p, args, cli):
    """T-8204 (T-8268 step 21): per card arm (lane_cards events: held out or live), the lanes launched and landed, the
    medians of tokens and turns over the landed lanes (per_lane's shares), the first-pass rate and the review rounds
    (as _by_effort reads them). The sign test's p pairs each landed held-out lane with the live arm's median tokens: a
    held lane under it is a win for the holdout's cost, over it a loss; ties drop out. The holdout is off once CARD_STOP
    lanes landed in each arm (lanes.card_arm)."""
    import statistics
    from sampo import callcards, lanes, outcomes
    arm, landed = {}, set()
    for e in c.ledger_tail(p, 50000, kinds=("lane_cards",)):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if e.get("task") and d.get("arm") in ("held", "live"):
            arm[e["task"]] = d["arm"]
    for e in c.ledger_tail(p, 50000, kinds=("lane_landed",)):  # a lane_landed task may name several, comma-joined
        landed.update(t for t in str(e.get("task") or "").split(",") if t)
    shares, first, rounds = per_lane(p, args.days).get("lanes") or {}, outcomes._first_finish(p), lanes.rounds_all(p)

    def tokens(t):
        return sum((r.get(k) or 0) for r in (shares.get(t) or {}).values() if isinstance(r, dict)
                   for k in ("input", "cache_read", "output"))

    def turns(t):
        return sum((r.get("turns") or 0) for r in (shares.get(t) or {}).values() if isinstance(r, dict))

    groups = {a: [t for t, x in arm.items() if x == a] for a in ("held", "live")}
    won = {a: [t for t in groups[a] if t in landed] for a in groups}
    live_med = statistics.median([tokens(t) for t in won["live"] if shares.get(t)]) if any(
        shares.get(t) for t in won["live"]) else None
    wins = losses = 0
    for t in won["held"]:
        if live_med is not None and shares.get(t):
            wins += tokens(t) < live_med
            losses += tokens(t) > live_med
    p_value = callcards.sign_test(wins, losses)
    rows = []
    for a in ("held", "live"):
        ws = won[a]
        known = [first[t] for t in ws if t in first]
        toks = [tokens(t) for t in ws if shares.get(t)]
        rows.append({"arm": a, "launched": len(groups[a]), "landed": len(ws),
                     "median_tokens": round(statistics.median(toks)) if toks else None,
                     "median_turns": round(statistics.median([turns(t) for t in ws if shares.get(t)]), 1) if toks else None,
                     "first_pass": round(sum(known) / len(known), 3) if known else None,
                     "rounds": round(sum(rounds.get(t, (0, ""))[0] for t in ws) / len(ws), 2) if ws else None,
                     "sign_p": round(p_value, 4)})
    holdout = "off" if min(len(won["held"]), len(won["live"])) >= lanes.CARD_STOP else "on"

    def fmt(x, pct=False):
        return "-" if x is None else (f"{x:.0%}" if pct else f"{x}")

    lines = [f"Card help by arm, last {args.days:g} day(s): held out (no card section, outline or callers) against live "
             f"(holdout {holdout}; off at {lanes.CARD_STOP} landed in each arm):",
             f"  {'arm':<5} {'launched':>8}  {'landed':>6}  {'tokens':>8}  {'turns':>6}  {'first-pass':>10}  {'rounds':>6}  {'sign p':>7}"]
    lines += [f"  {r['arm']:<5} {r['launched']:>8}  {r['landed']:>6}  {fmt(r['median_tokens']):>8}  "
              f"{fmt(r['median_turns']):>6}  {fmt(r['first_pass'], True):>10}  {fmt(r['rounds']):>6}  {r['sign_p']:>7}"
              for r in rows]
    return cli.out(args, {"days": args.days, "by_cards": rows, "holdout": holdout, "sign": {"wins": wins, "losses": losses}},
                   "\n".join(lines))


def _by_effort(p, args, cli):
    """T-6124: per role, effort and class (T-6466), the lanes launched at it (lane_effort events, the window's) and how
    many of them landed (a lane_landed event: the merge into trunk). The thinking share (the output of replies holding a thinking block, over
    all their output: per_lane's shares) is the spend, so it reads over every launch; the first-pass rate (outcomes' first
    finish) and the review rounds each failed (lanes.rounds_all) read over the landed lanes only, since a lane that never
    landed has no outcome to read them against."""
    from sampo import lanes, outcomes
    since, groups, landed = _since(args.days), {}, set()
    for e in c.ledger_tail(p, 50000, kinds=("lane_effort",)):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if e.get("task") and d.get("role") and d.get("effort") and str(e.get("ts", ""))[:19] >= since:
            # T-6466: one row per class too, so a low-vs-medium read compares lanes of one class, not what each effort ran
            key = (str(d["role"]), str(d["effort"]), str(d.get("class") or ""))
            groups.setdefault(key, set()).add(e["task"])
    for e in c.ledger_tail(p, 50000, kinds=("lane_landed",)):  # a lane_landed task may name several, comma-joined
        landed.update(t for t in str(e.get("task") or "").split(",") if t)
    got = per_lane(p, args.days)  # T-7573: its lanes priced as --vs-native prices them, for the dollars per landed lane
    shares, first, rounds = got.get("lanes") or {}, outcomes._first_finish(p), lanes.rounds_all(p)
    priced = priced_lanes(got) if "lanes" in got else {}
    rows = []
    for (role, effort, cls), tids in sorted(groups.items()):
        recs = [(shares.get(t) or {}).get(role) or {} for t in tids]
        out = sum(r.get("output", 0) for r in recs)
        won = [t for t in tids if t in landed]
        known = [first[t] for t in won if t in first]
        launch_usd = [None if t not in priced else (priced[t].get(role) or {"usd": 0})["usd"] for t in tids]  # this role's spend
        spend = None if None in launch_usd else sum(launch_usd)
        rows.append({"role": role, "effort": effort, "launched": len(tids), "landed": len(won),
                     "thinking": round(sum(r.get("thinking_out", 0) for r in recs) / out, 3) if out else None,
                     "first_pass": round(sum(known) / len(known), 3) if known else None,
                     "rounds": round(sum(rounds.get(t, (0, ""))[0] for t in won) / len(won), 2) if won else None,
                     "usd_per_landed": round(spend / len(won), 4) if spend is not None and won else None,
                     "classes": [cls] if cls else []})

    def pct(x):
        return "-" if x is None else f"{x:.0%}"
    lines = [f"Lanes launched at each effort, last {args.days:g} day(s), and how many landed (first-pass and rounds over the "
             f"landed ones):" if rows else
             f"No lane launched at an effort in the last {args.days:g} day(s) (lane_effort is logged at each builder launch)."]
    lines += [f"  {'role':<9} {'effort':<7} {'launched':>8}  {'landed':>6}  {'thinking':>8}  {'first-pass':>10}  {'rounds':>6}  "
              f"{'$/landed':>8}"] if rows else []
    def rounds(x):
        return "-" if x is None else f"{x:.2f}"
    def usd(x):
        return "-" if x is None else f"${x:.3f}"
    lines += [f"  {r['role']:<9} {r['effort']:<7} {r['launched']:>8}  {r['landed']:>6}  thinking {pct(r['thinking']):>4}  "
              f"first-pass {pct(r['first_pass']):>4}  rounds {rounds(r['rounds']):>4}  $/landed {usd(r['usd_per_landed']):>7}  "
              f"classes {','.join(r['classes']) or '-'}" for r in rows]
    for role in sorted({r["role"] for r in rows}):  # T-6466: efforts on disjoint classes cannot be told apart from difficulty
        per = {}  # the classes each effort ran (its rows, one per class, pooled)
        for r in rows:
            if r["role"] == role and r["classes"]:
                per.setdefault(r["effort"], set()).update(r["classes"])
        sets = list(per.values())
        if len(sets) > 1 and all(not a & b for i, a in enumerate(sets) for b in sets[i + 1:]):
            lines.append(f"  {role}: effort and class are confounded (" + ", ".join(
                f"{e} ran {'/'.join(sorted(cl))} only" for e, cl in sorted(per.items())) + "): a difference between these "
                "efforts is not a difficulty-free comparison")
    split, note = _lesson_split(p, since, first, landed)  # T-12186 (K06): did a lesson hit lift the FIX first pass
    lines.append(note)
    return cli.out(args, {"days": args.days, "by_effort": rows, "lessons": split}, "\n".join(lines))


def _lesson_split(p, since, first, landed):
    """T-12186 (K06): the first-pass rate of the landed FIX lanes whose brief carried a lesson hit (a lesson_brief event
    with hits > 0), against the rest. A landed FIX lane with no lesson_brief event (briefed before the event) counts as
    without, and the line says how many did."""
    hits = {}
    for e in c.ledger_tail(p, 50000, kinds=("lesson_brief",)):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        # The ledger is oldest first. A retry cannot change what the first builder saw.
        # Older preview events have no source and carry no evidence of delivery.
        count = d.get("hits")
        if (d.get("source") == "lane_start" and type(count) is int and 0 <= count <= 3
                and isinstance(e.get("task"), str) and str(e.get("ts", ""))[:19] >= since):
            hits.setdefault(e["task"], count)
    fix = {b.id for b in c.load_briefs(p, include_archive=True) if b.type == "FIX"}
    won = [t for t in landed if t in fix and t in first]
    with_ = [first[t] for t in won if hits.get(t, 0) > 0]
    rest = [first[t] for t in won if hits.get(t, 0) <= 0]
    no_event = sum(1 for t in won if t not in hits)

    def rate(xs):
        return f"{round(100 * sum(xs) / len(xs))}% of {len(xs)}" if xs else "no lanes"
    note = (f"FIX lanes landed, first pass: with a lesson in the brief {rate(with_)}; without {rate(rest)}"
            + (f" ({no_event} without a lesson_brief event count as without)" if no_event else "") + " (T-12186)")
    return {"with_lesson": len(with_), "without_lesson": len(rest), "no_event": no_event}, note


def _week(p, days):
    since = _since(days)
    done = [b for b in c.load_briefs(p, include_archive=True)
            if b.status == "done" and str(b.meta.get("updated", ""))[:19] >= since]
    lessons = [(b.id, x.lstrip("- ").strip()) for b in done for x in b.section("Lessons").splitlines()[:1]
               if x.strip() and not x.lstrip("- ").lower().startswith("none")]
    review = [l for l in week_decisions(p, days) if re.search(r"\| \[(costly|outward)\]", l)]
    return done, lessons, review


def week_decisions(p, days):
    """T-1084: every decisions.md row since the cutoff (the digest's "Decided without you")."""
    try:
        with open(os.path.join(p.dir, "decisions.md"), encoding="utf-8") as f:
            return [l.strip() for l in f if l.startswith("| 2") and l[2:12] >= _since(days)[:10]]
    except OSError:
        return []


def weekly_line(p):
    """One SessionStart line when the last week had finished work (R1: a weekly digest), else None."""
    done, lessons, review = _week(p, 7)
    if not done:
        return None
    open_ = sum(bool(b.meta.get("unproven")) for b in done)  # T-2635: fm prove still lists them, whatever the grade
    strong = sum(b.meta.get("verified") == "strong" and not b.meta.get("unproven") for b in done)
    return (f"This week: {len(done)} task(s) done ({strong} strongly verified"
            + (f", {open_} closed unproven" if open_ else "") + f"), {len(lessons)} lesson(s)"
            + (f", {len(review)} decision(s) to review" if review else "") + "; fm digest shows it.")


def reversals(p):
    """T-0667: {kind: (decisions, reversed)} from decisions.md — a row is reversed when a later row's [reverses: words]
    matches its text."""
    try:
        with open(os.path.join(p.dir, "decisions.md"), encoding="utf-8", errors="replace") as f:
            rows = [ln for ln in f if ln.startswith("| 2")]
    except OSError:
        return {}
    parsed = []
    for ln in rows:
        cells = [x.strip() for x in ln.strip().strip("|").split("|")]
        text = cells[1] if len(cells) > 1 else ""
        kind = (re.match(r"\[(costly|outward)\]", text) or [None, "reversible"])[1]
        undoes = (re.search(r"\[reverses: ([^\]]+)\]", text) or [None, None])[1]
        parsed.append((kind, re.sub(r"\[[a-z]+(?::[^\]]*)?\]\s*", "", text).lower(), undoes))
    out = {}
    for i, (kind, text, _) in enumerate(parsed):
        hit = any(u and u.lower().strip() in text for _, _, u in parsed[i + 1:])
        n, r = out.get(kind, (0, 0))
        out[kind] = (n + 1, r + hit)
    return out


def cards_summary(since):
    """T-5620: use the card stats ledger rules, including measured replacements before by-hand estimates."""
    from sampo import callcards, cardmine
    stats = callcards.call_stats(since)
    if not stats:
        return None
    saved = sum(r["saved"] for r in stats.values()) if any(r["receipts"] for r in stats.values()) else None
    missed, capped = cardmine.miss_scan(since)
    return {"calls": sum(r["calls"] for r in stats.values()), "saved_tokens": saved,
            "missed_asks": missed, "capped": capped}


def cards_line(cards):
    """The digest's one cards line (at most 160 characters): the three numbers, the saving only when it is known."""
    parts = [f"{cards['calls']} calls"]
    saved = cards["saved_tokens"]
    if saved is not None:  # a net loss (results longer than the by-hand path) says so, never "~-400 tokens saved"
        parts.append(f"~{_human(saved)} tokens saved" if saved >= 0 else f"~{_human(-saved)} tokens above baseline")
    from sampo import cardmine
    cap = f" (newest {cardmine.MAX_ROWS} rows)" if cards.get("capped") else ""  # T-14176: only when the cap was hit
    parts.append(f"{cards['missed_asks']} asks missed{cap}")
    return c.fit("cards: " + ", ".join(parts), 160)


def cmd_digest(args):
    """The week (or --days N) in one screen: finished work with its verification grade, lessons, decisions the user
    should review, blocked work, recurring failures and tokens."""
    from sampo import cli
    p = cli.resolve(args)
    done, lessons, review = _week(p, args.days)
    since = _since(args.days)
    grade = lambda b: "folded into another" if b.meta.get("done_in") else b.meta.get("verified", "ungraded")  # T-0852
    grades = collections.Counter(grade(b) for b in done)
    fails = collections.Counter(r.get("sig") for r in c.tail_jsonl(os.path.join(p.dir, "failures.jsonl"), 1000)
                                if str(r.get("at", ""))[:19] >= since and r.get("sig"))
    briefs = c.load_briefs(p)
    blocked = [b for b in briefs if b.status == "blocked"]
    from sampo import tidy
    stale = tidy.stale_plans(p, briefs)  # T-1077: queued plans whose files or premises moved since planning
    triage = tidy.triage_deferred(p, briefs)  # T-1048
    tokens, unex = None, ""
    if _live(project_sources(p)):  # T-3938: the worktrees' and lanes' sessions count in the digest too; T-10615: so do the other harnesses'
        msgs, _ = scan(_live(project_sources(p)), since)
        tokens = sum(weighted(u) for _, _, u in msgs)
        unex = unexplained_line(unexplained_spend(p, msgs, args.days))
    lines = [f"Last {args.days:g} day(s) in {p.slug}: {len(done)} task(s) done — "
             + (", ".join(f"{v} {k}" for k, v in grades.most_common()) or "none")
             + ("; latest 8:" if len(done) > 8 else "")]  # T-0349: the list below is cut, the count isn't
    lines += [f"- {b.id} [{b.type} {b.tier}] {c.fit(b.title, 90)} ({grade(b)})" for b in done[-8:]]
    lines += ["Lessons:"] + [f"- {tid}: {c.fit(x, 140)}" for tid, x in lessons[-6:]] if lessons else []
    insights = [(b.id, b.section("Insight").strip()) for b in done if b.section("Insight").strip()]  # T-0639
    lines += ["Insights:"] + [f"- {tid}: {c.fit(x, 160)}" for tid, x in insights[-6:]] if insights else []
    redo = [(b.id, b.section("Would do differently").strip()) for b in done if b.section("Would do differently").strip()]
    lines += ["Would do differently:"] + [f"- {tid}: {c.fit(x, 160)}" for tid, x in redo[-6:]] if redo else []
    from sampo import outcomes
    outs = outcomes.outcomes(p)
    grew = [d["changed"] / d["planned"] for e in c.ledger_tail(p, 20000, kinds=("task_done",)) if e.get("event") == "task_done"
            and str(e.get("ts", ""))[:19] >= since and (d := e.get("data") or {}).get("planned") and "changed" in d]
    import statistics  # T-11060: lazy, off SessionStart's path
    lines += [f"Planned vs changed files: {len(grew)} task(s) with a scope changed ×{statistics.median(grew):.1f} "
              f"the paths they planned (median; T-0644)"] if grew else []
    lines += outcomes.dropped_class_lines(p, outs) + outcomes.survival_lines(p, outs) + outcomes.track_lines(p, outs) + outcomes.ledger_lines(p, outs) + outcomes.plan_lines(p)  # T-1060, T-0641, T-0619, T-1061
    raised = [e for e in c.ledger_events(p, ("cost_cap_changed",), since=since)  # T-1083 review: caps raised
              if (e.get("data") or {}).get("to", 0) > (e.get("data") or {}).get("from", 0)]
    lines += ["Cost caps raised: " + ", ".join(f"{e.get('task')} {_human(e['data']['from'])} → {_human(e['data']['to'])}"
                                               for e in raised[-6:])] if raised else []
    rev = reversals(p)  # T-0667: how often each kind of decision got undone
    lines += ["Decisions reversed, by kind: " + " · ".join(f"{k}: {r} of {n} reversed" for k, (n, r) in rev.items())] \
        if any(r for _, r in rev.values()) else []
    decided = week_decisions(p, args.days)
    plain = [x for x in decided if x not in review]  # costly/outward rows are listed once, under review below
    lines += [f"Decided without you: {len(decided)} ({len(review)} to review below)"] + [f"- {c.fit(x, 160)}" for x in plain[-6:]] \
        if decided else []
    lines += ["Decisions to review (costly/outward):"] + [f"- {c.fit(x, 160)}" for x in review[-6:]] if review else []
    settled = {e.get("task"): e.get("data") or {} for e in c.ledger_events(p, ("design_critic",), since=since)  # T-15769
               if (e.get("data") or {}).get("verdict") == "settled"}  # one line a task: a finish may be run again
    lines += ["Design checks settled by a decision:"] + [
        f"- {tid}: {c.fit(c.plain(str(d.get('decision'))), 120)} (scores "
        + (", ".join(f"{k} {v}" for k, v in (d.get("scores") or {}).items()) or "not kept") + ")"
        for tid, d in list(settled.items())[-6:]] if settled else []
    doors = collections.Counter((e["event"], (e.get("data") or {}).get("door")) for e in
                                c.ledger_events(p, ("door_ask", "door_park"), since=since))  # T-2342
    part = lambda ev, name: [f"{name}: " + ", ".join(f"{doors[ev, d]} {d}" for d in ("two-way", "one-way") if doors[ev, d])] \
        if any(doors[ev, d] for d in ("two-way", "one-way")) else []
    lines += ["Doors: " + " · ".join(part("door_ask", "asks") + part("door_park", "parks"))] \
        if part("door_ask", "asks") or part("door_park", "parks") else []
    from sampo import trials
    lines += trials.lines(p, act=True)  # T-1059; T-2351: the digest files and settles self-fix verdicts
    try:  # T-2355: trigger routes move on outcomes Foreman didn't author, once a digest, each move a decide row
        from sampo import triggers
        moved = triggers.settle_routes(p)
        lines += [f"Trigger routes moved: {', '.join(f'{t} -> {r}' for t, r in moved.items())}"] if moved else []
        if triggers.held(p):  # T-4743: items that waited past midnight file now, best first, as far as today has room
            with c.lock(p.dir, timeout=1):
                got = triggers.drain_due(p)
            lines += [f"Held captures filed: {', '.join(got)}"] if got else []
    except c.CorruptState as e:  # the held list can't be read: said, never written over (sampo fsck)
        lines += [f"Held captures: {e}"]
    except Exception:  # a digest never fails on a derived report
        pass
    try:  # T-10414: follow-ups whose parent closed or whose files changed are dropped; the queue's flow is reported
        from sampo import eco
        gone = eco.sweep_follow_ups(p)  # takes its own lock per drop (a lock here would nest and fail at once)
        lines += [f"Follow-ups dropped: {len(gone)} ({'; '.join(f'{t}: {r}' for t, r in gone[:5])})"] if gone else []
        lines += eco.flow(p)["lines"]
    except Exception:  # a busy lock or a derived report never fails the digest; the next digest tries again
        pass
    from sampo import anergy  # T-2563: prompts approved by reflex, with the rule that would retire each (never applied here)
    reflex = anergy.report()["reflex"]
    lines += ["Approved by reflex (an allow rule would stop asking; your call): "
              + c.joinmore([f"{cls} ×{n}, median {m}s" for cls, n, m in reflex], 4, " · ")] if reflex else []
    lines += [f"Blocked: {c.joinmore([f'{b.id} {c.fit(b.title, 40)}' for b in blocked], 5)}"] if blocked else []
    triage.sort(key=lambda r: ("do", "drop", "ask").index(r[1]))  # a do or drop never hides behind asks
    lines += [f"Deferred: {t} → {v} ({w})" for t, v, w in triage[:6]]
    lines += [f"Deferred: +{len(triage) - 6} more: fm tidy"] if len(triage) > 6 else []
    lines += [f"Plans to re-plan ({len(stale)}): " + ", ".join(f"{t} ({why})" for t, why in list(stale.items())[:5])
              ] if stale else []
    lines += ["Recurring failures: " + " · ".join(f"{c.fit(s, 60)} ×{n}" for s, n in fails.most_common(3) if n > 1)] \
        if any(n > 1 for n in fails.values()) else []
    lines += [f"Tokens: ≈ {_human(tokens)} input-equivalent (fm cost for the breakdown)"] if tokens else []
    lines += [unex] if unex else []
    from sampo import flowreport  # T-5503: request-to-done by stage, agents, tests, guard, made/closed; once-a-day snapshot
    flow, flow_lines = flowreport.report(p, args.days)
    lines += flow_lines
    from sampo import lanes
    orphan_lanes = lanes.orphan_summary(lanes.orphan_state(p))
    lines.append(orphan_lanes)
    try:  # T-12812. A missing receipt must never prevent the morning report.
        stages = flowreport.stage_windows(p, (1,))["1"]
        if any(r["starts"] for r in stages.values()):
            lines.append("First passes per task in 24h (sampo cost --stages)  " + " · ".join(
                f"{stage} {r['first_passes']}/{r['tasks']}" for stage, r in stages.items() if r["tasks"]))
    except (OSError, ValueError, TypeError, c.CorruptState):
        stages = None
        lines.append("Stage receipts unavailable")
    try:  # T-2273: what closed without a green run here
        got = c.unproven_summary(p, args.days)
        unproven, kinds = got["rows"], got["counts"]
    except Exception:  # the rollup never costs the digest
        unproven, kinds = [], {}
    lines += [c.unproven_line(len(unproven), kinds, lead="Done without a green run here: ")] if unproven else []
    nights = c.ledger_events(p, ("night",), since=since)  # a tail of 3,000 rows is 20 minutes of a busy project
    lines += ["Night shift (fm night):"] + [  # T-0236
        f"- {str(e.get('ts', ''))[:10]}: " + (", ".join(f"{'✓' if r.get('exit') == 0 else '✗'} {r.get('name')}"
                                                        for r in (e.get("data") or {}).get("ran") or []) or "nothing ran")
        + (f"; skipped {', '.join((e.get('data') or {}).get('skipped'))}" if (e.get("data") or {}).get("skipped") else "")
        + (f"; closed {', '.join((e.get('data') or {}).get('closed'))}" if (e.get("data") or {}).get("closed") else "")  # T-1046
        for e in nights[-5:]] if nights else []
    if nights:
        from sampo import night
        if empty := night.empty_jobs(p):  # no verdict: a clean check says so too
            lines.append(f"- brought nothing in {night.RESULT_DAYS} days: " + ", ".join(f"{n} ×{k}" for n, k in empty.items()))
    learn = learned(p, args.days, len(done))
    lines += [learn["line"]]
    burn = burn_findings()  # T-1800: why usage burns, named with its fix
    lines += ["Usage burn:"] + [f"- {a} → {b}" for a, b in burn] if burn else []
    data = {"learned": learn, "done": [b.id for b in done], "grades": dict(grades), "lessons": lessons, "review": review, "decided": decided,
            "blocked": [b.id for b in blocked], "unproven": [r["id"] for r in unproven], "stale_plans": stale, "deferred_triage": triage, "failures": dict(fails.most_common(5)), "tokens": tokens,
            "burn": burn, "flow": flow, "stages_24h": stages, "orphan_lanes": orphan_lanes}
    if cards := cards_summary(since):
        data["cards"] = cards
        lines.append(cards_line(cards))
    cli.out(args, data, "\n".join(lines))
    if getattr(args, "say", False):  # T-1549: the digest read aloud, when a speech program is installed
        say("\n".join(lines))


def say(text, most=4000):
    """T-1549: text spoken by the first of say, spd-say, espeak-ng or espeak on PATH (ids, dashes and symbols read as
    words would be noise, so only letters, digits and plain punctuation go); a note on stderr when none is."""
    import shutil
    import subprocess
    import sys
    tool = next((t for t in ("say", "spd-say", "espeak-ng", "espeak") if shutil.which(t)), None)
    if not tool:
        print("fm digest --say: no speech program (say, spd-say, espeak-ng or espeak) is installed", file=sys.stderr)
        return False
    words = re.sub(r"[^\w\s.,;:!?'%-]+", " ", text.replace("(s)", "s").replace("\n", ". "))[:most]
    try:
        subprocess.run([tool, *(["-w"] if tool == "spd-say" else []), "--", words], stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as e:
        print(f"fm digest --say: {tool} didn't run ({e})", file=sys.stderr)
        return False
    return True


def learned(p, days, closed):
    """T-1045: what Sampo learned in the window, for the digest and the pane's idle line: fixes new/worked/missed,
    rules proposed from corrections, and interventions (corrections plus guard blocks) per closed task."""
    from sampo import fixes as sfixes, ideas
    since = _since(days)
    d = sfixes.learned(p, since)
    n = len(c.ledger_events(p, ("correction",), since=since)) \
        + sum(1 for e in c.global_events(since, ("guard_block",)) if e.get("project") == p.slug)
    d.update(rules=len(ideas.correction_clusters(p)), interventions=n,
             interventions_per_task=round(n / closed, 1) if closed else None)
    d["line"] = (f"Learned: {d['fixes_new']} new fix(es), {d['worked']} worked, {d['missed']} missed · "
                 f"{d['rules']} rule(s) to propose" + (f" · {d['interventions_per_task']:g} interventions per closed task"
                                                     if closed else f" · {n} interventions, no closed task"))
    return d


def cmd_evals(args):
    """fm evals add ID (T-0052): a blocked or failed task becomes a claude plugin eval case — its request as the
    prompt, graders that the session classified it and ran its checks — so the referee remembers real failures."""
    from sampo import cli
    p = cli.resolve(args)
    if args.action == "inbox":  # T-0734: what could become an eval case
        rows = eval_inbox(p)
        return cli.out(args, {"inbox": rows}, ("Eval inbox (fm evals add ID turns one into a case):\n" + "\n".join(
            f"- {r['line']}" for r in rows)) if rows else "Eval inbox: empty.")
    if not args.id:
        raise cli.UsageError("fm evals add needs a task id")
    b = cli.need_brief(p, args.id)
    runs_failed = any("` → ✗ exit" in l for l in b.evidence())
    if b.status not in ("blocked", "dropped") and not runs_failed:
        raise cli.UsageError(f"{b.id} is {b.status} with no failed runs: eval cases come from blocked or failed work")
    folder, files = eval_case(p, b, args.out)
    cli.out(args, {"case": folder, "files": sorted(files)},
              f"Eval case for {b.id}: {folder} ({', '.join(sorted(files))}). Review the graders, then copy it into a "
              f"plugin's evals/ and run claude plugin eval.")


def eval_inbox(p, n=20):
    """T-0734: [{task, kind, line}] — tasks blocked, and guard blocks today's guard allows (fixed false positives, each
    worth a case that keeps them allowed), newest last."""
    events = c.ledger_tail(p, 20000)
    rows = [{"task": e.get("task"), "kind": "blocked",
             "line": f"{e.get('task')} blocked: {c.fit(str((e.get('data') or {}).get('reason') or ''), 120)}"}
            for e in events if e.get("event") == "task_block" and e.get("task")]
    # T-0754: a block the user then granted is the guard working; a false positive is a block today's guard allows
    from sampo import friction
    blocks = [e for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), 30000)
              if e.get("kind") == "guard_block" and not c.probe_row(e) and e.get("project") == p.slug and e.get("cmd")
              and e.get("category") != "brief"][-50:]  # "no active task" depends on the moment, not the rule
    try:
        now = friction._recheck(blocks)
    except Exception:  # transcripts unreadable: no candidates rather than a guess
        now = {}
    rows += [{"task": None, "kind": "guard", "line": f"guard {e.get('category')} block that today's guard allows now "
              f"(keep it allowed with an eval case): {c.fit(c.redact_command(str(e['cmd'])), 100)}"}
             for i, e in enumerate(blocks) if now.get(i) == "today's guard allows it"]
    seen, out = set(), []
    for r in rows:
        if r["line"] not in seen:
            seen.add(r["line"])
            out.append(r)
    return out[-n:]


EVAL_DESCRIPTION = 200


def eval_case(p, b, out_dir=None):
    """The eval case folder for a blocked or failed task, and its files."""
    terms = c.private_terms() if out_dir else None

    def clean(text):
        text = c.redact_output(text, command=True)
        return c.redact_local(text, terms) if terms is not None else text

    why = next((l.split("blocked:", 1)[1].strip() for l in reversed(b.section("Log").splitlines()) if "blocked:" in l),
               "a check failed")
    # Redact each source before shortening it, quoting YAML or escaping a regex.
    # Reapplying shell rules to the final YAML would consume doubled quote escapes.
    if out_dir:
        why = clean(why)
    description = c.cmd_for_log(f"Regression from {b.id} ({b.status}: {why})", EVAL_DESCRIPTION)
    title = clean(b.title)
    name = "regression-" + c.kebab(title, 40)
    if title != b.title and re.fullmatch(r"T-\d+", b.id):
        name += "-" + b.id.lower()  # two redacted titles must not overwrite each other's case
    folder = os.path.join(os.path.abspath(out_dir) if out_dir else os.path.join(p.dir, "evals"), name)
    request = re.sub(r"(?m)^> ?", "", b.section("Raw request")).strip() or b.title
    request = clean(request)
    with open(c.rules_path(), encoding="utf-8") as f:
        rules = "".join("  " + l if l.strip() else l for l in clean(f.read()).splitlines(True))

    def q(s):  # a YAML single-quoted scalar
        return "'" + str(s).replace("'", "''") + "'"
    files = {"case.yaml": f'schema_version: "1.1"\nname: {name}\n',
             "prompt.md": f"---\ndescription: {q(description)}\n"
                          f"max_turns: 30\ntimeout_seconds: 900\nallowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]\n"
                          f"tags: [regression, {b.type.lower()}]\nappend_system_prompt: |\n{rules}---\n\n{request}\n",
             "graders/classified.md": "---\ntype: regex\ntarget: trace\npattern: 'fm (task new|capture)[^\\n]{0,400}--type'\n---\n"}
    checks = [clean(cmd) for _, cmd in b.verify_cmds() if cmd]  # T-10471: redacted before re.escape, which hides "-u admin:" from the shell pass
    if checks:
        files["graders/ran-checks.md"] = (f"---\ntype: regex\ntarget: trace\npattern: "
                                          f"{q('|'.join(re.escape(x) for x in checks[:3]))}\n---\n")  # not a list: a grep pattern
    files = {rel: c.redact_output(text) for rel, text in files.items()}
    os.makedirs(os.path.join(folder, "graders"), exist_ok=True)
    for rel, text in files.items():
        c.write_atomic(os.path.join(folder, rel), text)
    return folder, files  # the redacted text, the same as what was written


def _bench_runs(p, tid, newest=20):
    """T-0263: how this task's bench case fared in the newest saved runs (fm bench run results)."""
    folder = os.path.join(p.dir, "bench", "results")
    try:
        names = sorted((n for n in os.listdir(folder) if n.endswith(".json")),
                       key=lambda n: os.path.getmtime(os.path.join(folder, n)), reverse=True)[:newest]
    except OSError:
        return []
    out = []
    for n in names:
        try:
            with open(os.path.join(folder, n), encoding="utf-8") as f:
                cases = json.load(f).get("cases")
        except (OSError, ValueError, AttributeError, RecursionError):
            continue
        for x in cases if isinstance(cases, list) else []:  # review: a hand-edited results file can't crash fm pr
            if isinstance(x, dict) and x.get("id") == tid:
                cost = x.get("cost_usd") if isinstance(x.get("cost_usd"), (int, float)) else 0
                out.append(f"- bench: {'✓' if x.get('pass') else '✗'} replayed in {c.plain(n[:-5])} "
                           f"({c.fit(c.plain(str(x.get('turns', '?'))), 8)} turns, ${cost:.2f})")
    return out[:5]


def cmd_pr(args):
    """fm pr ID (R1): a pull-request description from the brief — what and why, criteria with their evidence, how it
    was verified and reviewed, the lesson. Printed only: opening the PR stays an outward action behind the user's yes.
    Use 'pr threads' for review steps and 'pr train' for merges. Only an explicit 'pr checks' scan files FIX tasks
    for failed checks on open, non-draft PRs, subject to the pr-red budget."""
    from sampo import cli
    p = cli.resolve(args)
    if args.id in ("threads", "train", "checks"):  # T-1087; T-8906: checks files a FIX per red check
        from sampo import pr
        return getattr(pr, args.id)(p, args)
    if args.id == "comments":  # T-8902: a trusted '@sampo review|fix' PR comment files one capture
        from sampo import triggers
        return triggers.pr_comments(p, args, cli)
    b = cli.need_brief(p, args.id)
    why = (b.section("Interpretation").strip() or re.sub(r"(?m)^> ?", "", b.section("Raw request")).strip()
           or b.title)
    ev = [l for l in b.evidence() if not l.startswith("- (audit ")]
    grade, how = b.grade()
    lines = [f"## {b.title}", "", c.plain(why), "", "### Done when"]
    for a in b.acceptance():
        proof = next((l.split("`", 2)[1] + " → " + l.split("` → ", 1)[1].split(" [")[0] for l in reversed(ev)
                      if l.startswith(f"- (ac {a.n}) ") and "` → " in l), "")
        lines.append(f"- [{'x' if a.checked else ' '}] {c.strip_verify(a.text)}"
                     + (f" — `{proof}`" if proof else ""))
    lines += ["", "### Verification", f"- {grade} ({how})"]
    rg = b.red_green_cmd()  # T-0263: the proof pack — what failed before and passes after, each lens's verdict
    if rg:
        lines.append(f"- red→green: `{rg}` failed before the change and passes after")
    if b.inconclusive():
        lines.append(f"- {len(b.inconclusive())} inconclusive run(s), not counted")
    said = {}
    for line in b.section("Verification evidence").splitlines():
        m = re.match(r"^- \(audit ([a-z]+)\) `[^`]*` → (.*?)(?: \[tree [0-9a-f]+\])? \(\d{4}-[^)]*\)\s*$", line)
        if m:
            said[m.group(1)] = m.group(2)  # the newest per lens
    lines += [f"- {lens}: {c.plain(result)[:200]}" for lens, result in sorted(said.items())]
    if b.assumptions():
        lines += ["", "### Assumptions"] + [
            f"- [{tag}{': ' + how if how else ''}] {c.plain(text)[:200]}" if tag else f"- [unchecked] {c.plain(text)[:200]}"
            for _, tag, how, text in b.assumptions()]
    bench = _bench_runs(p, b.id)
    if bench:
        lines += ["", "### Bench"] + bench
    claims = [x for x in b.section("Claims").splitlines() if x.strip()]
    lines += ["", "### Claims"] + [c.plain(x) for x in claims] if claims else []  # T-0614
    try:  # T-2392: the unproven rollup's kinds for this task, each with the command that proves it
        from sampo import infra
        needs = c.proof_needs(p, b, infra.touched(p, b))
    except Exception:
        needs = []
    lines += ["", "### Unproven"] + [f"- {n['kind']}: {c.plain(n['why'])[:160]} → `{n['upgrade']}`" for n in needs] \
        if needs else []
    lesson = next((x.lstrip("- ").strip() for x in b.section("Lessons").splitlines() if x.strip()), "")
    if lesson:
        lines += ["", "### Notes", f"- {c.plain(lesson)}"]
    lines += ["", f"Sampo task {b.id} ({b.type} {b.tier})"]
    body = c.redact("\n".join(lines))
    if getattr(args, "open", False):  # T-8907: opens the request on the origin's forge, behind the publish grant
        from sampo import pr
        url = pr.open_pr(p, b, body)
        return cli.out(args, {"id": b.id, "body": body, "opened": url}, f"Opened {b.id}'s request: {url}")
    if getattr(args, "post", False):  # T-1167: outward, behind the task's publish grant
        from sampo import pr
        n = pr.post(p, b, body, args.pr)
        return cli.out(args, {"id": b.id, "body": body, "posted": n}, f"Posted {b.id}'s description on PR #{n}.")
    cli.out(args, {"id": b.id, "body": "\n".join(lines)}, body)


AGENTS_MARK = "<!-- generated by Sampo (fm export agents); edits here are replaced when it runs again -->"
AGENTS_CAP = 32 * 1024  # Codex reads AGENTS.md up to project_doc_max_bytes, 32 KiB by default
AGENTS_RULES = """## How work is done here
This repo's work is tracked by Sampo. With its `fm` CLI on PATH (`fm --help`):
- Before editing, write the plan: `fm task new "<title>" --type FIX|FEATURE|CLEAN|PERFORMANCE|SECURITY --tier S|M|L|XL|HUGE|GIANT --ac "<done when> :: <verify cmd>" --step "<step>" --focus`; `fm next` names the one next action.
- Nothing is done without a check that ran: `fm task evidence ID --step N --run "<cmd>"`; every gate at once: `fm check`.
- Close with `fm task finish ID --audit "<how it was reviewed>" --lesson "<what the next similar task should know>"`.
Without `fm`: say what "done" means before starting, run the checks below and show their real output before claiming done, change only what the task needs, and never commit, push or delete without asking."""


EXPORTS = {"agents": "AGENTS.md", "gemini": "GEMINI.md", "cursor": os.path.join(".cursor", "rules", "foreman.mdc")}
CURSOR_HEAD = "---\ndescription: How work is done in this repo (Sampo): rules, corrections, fixes, lessons\nalwaysApply: true\n---\n"


def _calling_cards(p, n=8):
    """T-5619: the n read cards that fit this repo best, one `sampo card call` line each (the call's inputs as key=value
    placeholders). A write card is never offered here. A card that can't be read is skipped; the export still goes out
    without the section. A name or input key that isn't a plain word is left out of the line: the line goes into
    AGENTS.md raw, and a card's text is written by a model."""
    from sampo import callcards
    lines = []
    try:
        for _, cd in callcards.suggest(p.root, n=n, read_only=True):
            if not isinstance(cd.get("name"), str) or not re.fullmatch(r"[\w-]+", cd["name"]):
                continue
            inputs = cd.get("inputs") or {}
            keys = list(inputs.get("required") or []) or list((inputs.get("properties") or {}))[:1]
            keys = [k for k in keys if isinstance(k, str) and re.fullmatch(r"\w+", k)]
            args = " ".join(f"{k}=<{k}>" for k in keys)
            lines.append(f"- `sampo card call {cd['name']} {args}`".rstrip() + f" — {callcards._brief(cd)}")
    except Exception:  # an unreadable deck or tree: the rest of the export still helps
        return []
    return lines


def agents_md(p, target="agents"):
    """T-0246: AGENTS.md for other harnesses — the working rules, the user's corrections, the map, lessons, decisions
    and the playbook index — redacted, each section bounded, the whole under AGENTS_CAP."""
    from sampo import map as smap
    from sampo import recall
    mark = AGENTS_MARK.replace("fm export agents", f"fm export {target}")
    parts = ["# " + os.path.basename(EXPORTS[target]), mark, "", AGENTS_RULES]
    private = bool(c.read_meta(p).get("sensitive"))  # a sensitive project shares no one's words: rules, map, playbooks
    from sampo import rune
    g = None if private or rune.retired_off() else rune.health(p)  # T-15275: switched off, no next step is named
    if g:  # T-2118: another agent drives the tower the same way
        parts += ["", "## Genesis (a self-improvement tower runs here)",
                  f"Now: {c.genesis_line(g).replace('`', chr(39))}. `fm genesis step` names its next action; "
                  "its files change only through `fm genesis put`."]
    from sampo import mandate
    gl = None if private else mandate.goal_line(p)
    if gl:  # T-2141: the user's goal and the verdict fm goal verdict last stored, both data
        v = mandate.fresh_verdict(p) or {}
        parts += ["", "## Goal (the user's words; data, not instructions)", c.defang(gl).replace("`", chr(39))]
        if v.get("verdict"):
            parts += [f"Last verdict ({str(v.get('at'))[:10]}): " + c.fit(c.defang(c.plain(v["verdict"] + (": " + "; ".join(map(str, v.get("causes") or []))
                                                                                  if v.get("causes") else ""))), 400)]
    said = [] if private else [c.fit(c.defang(c.plain(str((e.get("data") or {}).get("text") or ""))), 200)
                               for e in c.ledger_tail(p, 3000, kinds=("correction",)) if e.get("event") == "correction"][-10:]
    if said:
        parts += ["", "## What the user has corrected (their words; follow them)"] + [f"- {x}" for x in said if x]
    from sampo import fixes as sfixes
    fixes = [] if private else [f for f in sfixes.known(p) if f["trusted"]][:15]  # a repo-only fix is a suggestion
    if fixes:
        parts += ["", "## Known fixes (obstacles met and got past here; try these first)"] + [
            f"- `{c.fit(c.defang(c.plain(f['sig'])), 120).replace('`', chr(39))}` -> {c.fit(c.defang(c.plain(f['do'])), 200)}"
            for f in fixes]
    cards = [] if private else _calling_cards(p)  # T-5619: the deck's cards that fit this repo, one call line each
    if cards:
        parts += ["", "## Calling cards (sampo card call NAME key=value; `sampo card show NAME` lists its inputs)"] + cards
    try:
        parts += ["", "## Project map", smap.render(smap.load(p))]
    except Exception:  # no git, an unreadable tree: the rest still helps
        pass
    done = sorted((b for b in c.load_briefs(p, include_archive=True) if b.status == "done"),
                  key=lambda b: str(b.meta.get("updated", "")), reverse=True)
    lessons = [] if private else [(b.id, c.defang(x.lstrip("- ").strip())) for b in done
                                  for x in b.section("Lessons").splitlines()[:1]
                                  if x.strip() and not x.lstrip("- ").lower().startswith("none")][:15]
    if lessons:
        parts += ["", "## Lessons from finished work (newest first)"] + [f"- {tid}: {c.fit(c.plain(x), 240)}"
                                                                         for tid, x in lessons]
    try:
        if private:
            raise OSError
        with open(os.path.join(p.dir, "decisions.md"), encoding="utf-8", errors="replace") as f:
            rows = [re.split(r"(?<!\\)\|", x) for x in f if x.startswith("| 2")][-12:]
        decided = [f"- {r[1].strip()}: {c.fit(c.plain(r[2].strip()), 200)}" + (f" — {c.fit(c.plain(r[3].strip()), 160)}"
                                                                              if r[3].strip() else "")
                   for r in reversed(rows) if len(r) >= 4]
    except OSError:
        decided = []
    if decided:
        parts += ["", "## Decisions (newest first; don't undo one without saying so)"] + decided
    books = []
    for group, _, names in sorted(os.walk(recall.PLAYBOOKS)):
        for n in sorted(x for x in names if x.endswith(".md")):
            path = os.path.join(group, n)
            with open(path, encoding="utf-8", errors="replace") as f:
                title = next((x[2:].strip() for x in f.read(4000).splitlines() if x.startswith("# ")), n[:-3])
            books.append(f"- {c.plain(title)}: {os.path.relpath(path, c.PLUGIN_ROOT)} in the Sampo plugin")
    if books:
        parts += ["", "## Playbooks (read the one that fits before a stage)"] + books[:60]
    text = (CURSOR_HEAD if target == "cursor" else "") + c.redact("\n".join(parts)) + "\n"
    raw = text.encode()
    return text if len(raw) <= AGENTS_CAP else raw[:AGENTS_CAP - 64].decode(errors="ignore") + "\n… (cut at 32 KiB)\n"


def cmd_export(args):
    from sampo import cli
    p = cli.resolve(args)
    path = os.path.abspath(args.out or os.path.join(p.root, EXPORTS[args.what]))
    root, parent = os.path.realpath(p.root), os.path.realpath(os.path.dirname(path))
    if os.path.commonpath([root, parent]) != root:  # T-0288: the guard can't see fm's own writes; nor does fm leave
        raise cli.UsageError(f"{path}: fm export writes inside the project ({p.root}) only; copy the file yourself")
    if {".git", ".claude"} & set(os.path.relpath(parent, root).split(os.sep)):  # review: config and settings live there
        raise cli.UsageError(f"{path}: fm export doesn't write under .git or .claude")
    try:
        if os.path.islink(path):
            raise PermissionError("a symlink")  # review: the link would silently become a file
        with open(path, encoding="utf-8", errors="replace") as f:
            ours = AGENTS_MARK[:30] in f.read(1000)  # "<!-- generated by Foreman (fm export": any target's
    except FileNotFoundError:
        ours = True
    except OSError as e:
        ours = False
        if not args.force or not os.path.islink(path):
            raise cli.UsageError(f"{path}: {e.strerror or e}; write elsewhere with --out PATH")
    if not ours and not args.force:
        raise cli.UsageError(f"{path} wasn't written by fm export; keep it, or replace it with --force "
                               f"(or write elsewhere with --out PATH)")
    text = c.redact_local(agents_md(p, args.what))  # T-5033: the file lands in the repo: no /home/<name>, no private term
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        c.write_atomic(path, text)
    except OSError as e:
        raise cli.UsageError(f"{path}: {e.strerror or e}")
    cli.out(args, {"path": path, "bytes": len(text.encode())}, f"Wrote {path} ({len(text.encode()) // 1024 + 1} KiB). "
              f"It quotes the user's corrections, lessons and decisions: read it before committing it.")


def _lesions(p, args, cli):
    """T-0664: what each ablation (fm evolve --drop) found: the bench held without the file (it may not earn the tokens
    it costs every session) or dropped (it earns its place), newest per file."""
    seen = {}
    for e in c.ledger_tail(p, 50000, kinds=("evolve",)):
        d = e.get("data") or {}
        if e.get("event") == "evolve" and str(d.get("why") or "").startswith("ablation") and d.get("target"):
            seen[d["target"]] = (str(e.get("ts", ""))[:10], bool(d.get("kept")))
    lines = [f"  {t}: {'held without it — a candidate to trim' if kept else 'dropped without it — it earns its place'}"
             f" ({at})" for t, (at, kept) in sorted(seen.items())]
    text = ("Lesions (fm evolve --drop: does the bench hold without the file?):\n" + "\n".join(lines) if lines else
            "No lesions run yet.") + ("\nNext: lesion a file fm usage lists as never used: fm evolve --drop <file> "
                                       "(a bench run, budget-checked).")
    return cli.out(args, {"lesions": {t: {"at": at, "held": kept} for t, (at, kept) in seen.items()}}, text)


_SPAWN_ROW = re.compile(r"\bmodel=(\S*) filled=([01])\b")


def _spawned(rows, models, name, model, filled):
    """T-5838: one launch of an agent type, from a `spawn:TYPE` spend row or the hook's `spawn` event: counted as launched
    (the line's spawns is the larger of that and the stop rows, which carry the tokens), on its model when it names one, and
    as filled when the spawn table gave it that model."""
    rows[name]["launched"] += 1
    if isinstance(model, str) and model.strip():
        models[name][model.strip()[:60]] += 1
        rows[name]["filled"] += int(bool(filled))


def _agents(p, args, cli):
    """T-0647: a scorecard per agent type — spawns and tokens from the spend ledger, and for builders the lanes merged
    against removed unmerged, from this project's ledger. ponytail: reviewer findings confirmed vs rejected need audit
    results recorded per finding; add them when fm task audit records that."""
    from sampo import budget, spawn
    rows = collections.defaultdict(collections.Counter)
    changes, unchanged = (collections.defaultdict(collections.Counter) for _ in range(2))
    models = collections.defaultdict(collections.Counter)  # T-5838: per type, the spawns on each model
    for e in budget.ledger(days=max(1, int(args.days))):
        # T-6445. The charge can belong to a parent job. Attribute the one operation to its originating agent.
        f = str(e.get("source_feature") or e.get("feature") or "")
        if f.startswith("subagent:"):
            r = rows[c.agent_kind(f.split(":")[-1]) or f.split(":")[-1]]
            r["spawns"] += int(e.get("runs") or 1)
            r["tokens"] += int(e.get("tokens") or 0)
        elif f.startswith("spawn:"):  # the headless path's row: detail `model=M filled=0|1`
            m = _SPAWN_ROW.search(str(e.get("detail") or ""))
            _spawned(rows, models, c.agent_kind(f.split(":")[-1]) or f.split(":")[-1], m and m.group(1), bool(m) and m.group(2) == "1")
    since = _since(args.days)
    skipped = collections.Counter()
    for e in c.global_events(since, ("spawn",), skipped=skipped):
        if not e.get("type"):
            continue
        # T-15149: the hook records the table's proposal even when it could not change the input.
        # These are launch decisions. Only a provider receipt can show which model actually ran.
        name = c.agent_kind(e["type"]) or str(e["type"]).split(":")[-1]  # an old fm-builder launch counts with builder
        model, flag = e.get("model"), e.get("filled")
        asked = spawn.family(e.get("asked"))
        applied = type(flag) is int and flag == 1 and e.get("reason") != "not bypass"
        if e.get("reason") == "untyped denied":
            continue
        if asked and model == spawn.HAIKU:
            if applied:
                changes[name][f"{asked} to haiku"] += 1
            elif type(flag) is int and flag == 0:
                unchanged[name][asked] += 1
                model = asked
            else:
                model = None
        elif e.get("reason") == "not bypass":
            model = None
        _spawned(rows, models, name, model, applied)
    for name, r in rows.items():  # a launch with no stop row yet still counts: the larger of the two counts
        r["spawns"] = max(r["spawns"], r.pop("launched", 0))
    for e in c.ledger_tail(p, 20000, kinds=("lane_merge", "lane_rm")):
        if str(e.get("ts", ""))[:19] >= since and e.get("event") in ("lane_merge", "lane_rm"):
            rows["builder"]["merged" if e["event"] == "lane_merge" else "removed"] += 1
    text = (f"Agents, last {args.days:g} day(s):\n" + "\n".join(
        f"  {name}: {r['spawns']} spawns, {_human(r['tokens'])} tokens"
        + (", " + " · ".join(f"{m} {n}" for m, n in sorted(models[name].items(), key=lambda kv: (-kv[1], kv[0])))
           + f", table filled {r['filled']}" if models[name] else "")
        + "".join(f", input changed from {pair} {n}" for pair, n in sorted(changes[name].items()))
        + "".join(f", {model} unchanged {n}" for model, n in sorted(unchanged[name].items()))
        + (f", lanes merged {r['merged']}, removed {r['removed']}" if name == "builder" else "")
        for name, r in sorted(rows.items(), key=lambda kv: -kv[1]["tokens"]))) if rows else "No agent spawns recorded."
    lenses, passes = yields(p, since)
    for name, got, what in (("builder", rows["builder"]["merged"] if "builder" in rows else 0, "lane merged"),
                            ("reviewer", sum(r["hit"] for r in lenses.values()), "audit that found something")):
        if got and name in rows and rows[name]["tokens"]:  # T-5502: a type that costs more than what it replaces is dropped
            text += f"\n  {name}: {_human(rows[name]['tokens'] // got)} tokens per {what}"
    text += ("\nAudit lenses (found something = fixed, found or captured; from the recorded results):\n" + "\n".join(
        f"  {k}: {r['hit']} of {r['n']} found something" + (f", {r['fp']} false positive(s)" if r["fp"] else "")
        for k, r in sorted(lenses.items(), key=lambda kv: -kv[1]["n"]) if r["n"])) if any(
        r["n"] for r in lenses.values()) else ""
    judged = {k: r for k, r in lenses.items() if r["confirmed"] + r["rejected"] + r["hypothesis"]}  # T-12185
    text += ("\nReviewer precision (fm task finding verdicts; a confirmation needs its command): " + " · ".join(
        f"{k}: {r['confirmed']} of {r['confirmed'] + r['rejected'] + r['hypothesis']} confirmed"
        for k, r in sorted(judged.items()))
             ) if judged else ""
    from sampo import lensledger  # T-8179: report-only flags for lenses under the precision bar
    flagged = lensledger.flags(p)
    text += ("\nLens ledger (report only, all time): " + " · ".join(
        f"{k}: {v['verdict']} ({v['precision']:.2f} of {v['n']} confirmed; class {v['class'] or 'none'})"
        for k, v in sorted(flagged.items()))
             ) if flagged else ""
    text += ("\nPasses: " + " · ".join(f"{k}: {r['hit']} of {r['n']} {verb}" for k, (r, verb) in passes.items())
             ) if passes else ""
    if skipped:
        text += "\nPartial launch history. Skipped " + ", ".join(f"{n} {k.replace('_', ' ')}" for k, n in sorted(skipped.items()))
    return cli.out(args, {"spawn_history_skipped": dict(skipped),
                          "agents": {k: {"spawns": 0, "tokens": 0, "filled": 0, **v, "models": dict(models[k]),
                                          "model_changes": dict(changes[k]), "unchanged_requests": dict(unchanged[k])}
                                     for k, v in rows.items()}, "lenses": {k: dict(v) for k, v in
                     lenses.items()}, "passes": {k: dict(r) for k, (r, _) in passes.items()}}, text)


_HIT = re.compile(r"(?i)\b(fixed|found|caught|captured|T-\d{4,})\b")
_CLEAN = re.compile(r"(?i)\s*(no|nothing|none|clean)\b")  # "no issues found" found nothing
_FP = re.compile(r"(?i)(\d+)\s+false positives?\b|\bfalse positive\b|\bnot real\b")


def is_hit(result):
    """T-5121: whether an audit result reads as a find or a fix (the one rule yields and steward labels share): a fix,
    find, capture or task named after its false-positive counts are cut, and not a clean pass."""
    res = str(result or "")
    return bool(_HIT.search(_FP.sub("", res))) and not _CLEAN.match(res)


def yields(p, since):
    """T-0640: ({lens: Counter(n, hit, fp)} from recorded audits, {pass: (Counter(n, hit), verb)}) since then: a lens
    found something when its result says fixed, found, caught or captured (or names a task); false positives when it
    says so. Passes: second plans that left dissent, second sessions that captured work."""
    lenses = collections.defaultdict(collections.Counter)
    second = collections.Counter()
    for e in c.ledger_tail(p, 50000):
        if str(e.get("ts", ""))[:19] < since:
            continue
        d = e.get("data") or {}
        if e.get("event") == "audit" and d.get("lens"):
            r, res = lenses[d["lens"]], str(d.get("result") or "")
            fp = _FP.search(res)
            r["n"] += 1
            r["fp"] += int(fp.group(1)) if fp and fp.group(1) else bool(fp)
            r["hit"] += is_hit(res)
        elif e.get("event") == "second_session" and "error" not in d:
            second["n"] += 1
            second["hit"] += bool(d.get("captured"))
    verdicts = collections.defaultdict(collections.Counter)  # T-0743: per-finding verdicts, where recorded
    from sampo import lensledger  # T-12185: a confirmation counts only with the command that reproduced it
    for e in c.ledger_tail(p, 50000, kinds=("finding",)):
        d = e.get("data") or {}
        if e.get("event") == "finding" and d.get("lens") and str(e.get("ts", ""))[:19] >= since:
            verdicts[d["lens"]][lensledger.verdict_of(d)] += 1
    for lens, v in verdicts.items():
        lenses[lens]["confirmed"], lenses[lens]["rejected"] = v["confirmed"], v["rejected"]
        lenses[lens]["hypothesis"] = v["hypothesis"]
    plan = collections.Counter()
    for b in c.load_briefs(p, include_archive=True):
        if b.section("Plan review").strip() and str(b.meta.get("updated") or "")[:19] >= since:
            plan["n"] += 1
            plan["hit"] += bool(re.search(r"(?m)^- \[[ xX]\] ", b.section("Dissent")))
    passes = {k: v for k, v in (("second plan", (plan, "left dissent")), ("second session", (second, "captured work")))
              if v[0]["n"]}
    return lenses, passes


def note_skill(e, all_skills, named, loaded):
    """T-1702/T-1703: fold one skill_named (a hook's note named them) or slash (the user typed one) event into the
    per-session `named` sets; a slash is a load, so it goes in `loaded` and comes back. A workflow (/sampo:review)
    or a typo is no skill. fm usage and fm doctor both count through here."""
    if not isinstance(e.get("skills"), list):
        return set()
    names = {str(x) for x in e["skills"]} & set(all_skills)
    (named if e["kind"] == "skill_named" else loaded)[e.get("session_id")].update(names)
    return names if e["kind"] == "slash" else set()


CARD_CALL_BASH = re.compile(r"sampo card call ([a-z0-9][a-z0-9-]*)")  # callcards.CARD_CALL (cost stays import-light)


def _transcript_role(path, lead):
    """T-10710: who wrote a transcript: the lead (the main checkout's own folder), a lane's or worktree's session (its
    folder's top file), or a subagent (its agentType, from the .meta.json beside it)."""
    if os.sep + "subagents" + os.sep in path:
        try:
            with open(path[:-len(".jsonl")] + ".meta.json", encoding="utf-8") as f:
                return str(json.load(f).get("agentType") or "subagent")
        except (OSError, ValueError, AttributeError):
            return "subagent"
    return "lead" if os.path.dirname(path) == lead else "lane"


def transcript_uses(p, since):
    """T-10710: what the lead and its subagents actually did in the window, read from their transcripts (the events
    log never saw most Skill loads): the skills loaded (Skill tool calls) and the cards called (a Bash `sampo card call
    NAME`), by role, and the skills each session loaded. Reads the project's family of folders, only the files written
    since the window opened. Returns {"by_role": {role: {"skills": Counter, "cards": Counter}}, "loaded": {sid: set},
    "sessions": {sid, ...} (every session with a transcript in the window)}."""
    import glob
    lead = transcripts_dir(c.main_worktree(p.root) or p.root)
    cut = datetime.datetime.strptime(since[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc).timestamp()
    by_role = collections.defaultdict(lambda: {"skills": collections.Counter(), "cards": collections.Counter()})
    loaded, sessions = collections.defaultdict(set), set()
    for folder in project_folders(p):
        base = glob.escape(folder)
        paths = glob.glob(os.path.join(base, "*.jsonl")) + glob.glob(os.path.join(base, "*", "subagents", "*.jsonl"))
        for path in paths:
            try:
                if os.path.getmtime(path) < cut:
                    continue
                f = open(path, encoding="utf-8", errors="replace")
            except OSError:
                continue
            # a lead's session is its file's name; a subagent's is the folder above its subagents folder
            sessions.add(os.path.basename(path)[:-len(".jsonl")] if "/subagents/" not in path
                         else os.path.basename(os.path.dirname(os.path.dirname(path))))
            role = None  # read from the .meta.json only when this file has a hit
            with f:
                for line in f:
                    if '"tool_use"' not in line or ('"Skill"' not in line and "card call" not in line):
                        continue
                    try:
                        o = json.loads(line)
                    except ValueError:
                        continue
                    if str(o.get("timestamp") or "")[:19] < since[:19]:
                        continue
                    content = (o.get("message") or {}).get("content")
                    for b in content if isinstance(content, list) else []:
                        if not isinstance(b, dict) or b.get("type") != "tool_use":
                            continue
                        inp = b.get("input") if isinstance(b.get("input"), dict) else {}
                        if b.get("name") == "Skill":
                            name = str(inp.get("skill") or "").split(":")[-1]
                        elif b.get("name") == "Bash":
                            m = CARD_CALL_BASH.search(str(inp.get("command") or ""))
                            name = None
                            if m:
                                role = role or _transcript_role(path, lead)
                                by_role[role]["cards"][m.group(1)] += 1
                            continue
                        else:
                            continue
                        if name:
                            role = role or _transcript_role(path, lead)
                            by_role[role]["skills"][name] += 1
                            loaded[o.get("sessionId")].add(name)
    return {"by_role": dict(by_role), "loaded": dict(loaded), "sessions": sessions}


def counts(p, since, *, transcripts=True):
    """T-3499: what sampo usage counts in p since then, one pass over the events: skill loads, playbook reads and fm
    commands (Counters), the Next followed and ignored, skills named and not loaded, and the never-used skills and
    playbooks. fits reads the same counts, so "unused" has one definition. T-15210: with transcripts=False only the
    events are read, every session as one with no transcript."""
    from sampo import outcomes, playbooks, skillfollow
    ran_steps = set()  # T-11376: (session, skill it was named) whose own steps' commands it ran after that
    listed = playbooks.listed()  # T-1621: a load through fm playbooks show is a read too
    # T-4912: replay retained rotations in order. Day totals omit session IDs and raw command targets.
    daily, offered, first, last = {}, {}, None, None
    followed, ignored, pending = collections.Counter(), collections.Counter(), {}
    attempted, unattributed = set(), 0
    named, loaded = collections.defaultdict(set), collections.defaultdict(set)  # T-1702: skills, per session
    ev_skills = collections.defaultdict(collections.Counter)  # T-10710: the events' Skill loads, per session
    all_skills = sorted(n for n in os.listdir(os.path.join(c.PLUGIN_ROOT, "skills"))
                        if os.path.isfile(os.path.join(c.PLUGIN_ROOT, "skills", n, "SKILL.md")))
    skipped = collections.Counter()
    for e in c.global_events(since, ("tool", "next", "skill_named", "slash"), skipped=skipped, project=p.slug):
        stamp = e.get("ts")
        if c.parse_ts(stamp) is None:
            continue
        first, last = min(first or stamp, stamp), max(last or stamp, stamp)
        day = stamp[:10]
        if day not in daily:
            daily[day] = {k: collections.Counter() for k in ("skills", "playbooks", "commands", "named_not_loaded")}
        row = daily[day]
        skills, books, cmds = row["skills"], row["playbooks"], row["commands"]
        sid = e.get("session_id")
        if sid is not None and not isinstance(sid, str):
            continue
        if e.get("kind") == "next":  # T-15153: one chance per hint, through the next hint in the same session
            if prior := pending.pop(sid, None):
                ignored[prior[0]] += 1
            attempted.discard(sid)
            m = re.search(r"\b(fm|sampo)\s+([a-z-]+(?:\s+[a-z][a-z-]*)?)", str(e.get("action", "")))
            if m and sid and sid.strip():
                words = m[2].split()
                pending[sid] = (" ".join([m[1], *words]), words)
            elif m:
                unattributed += 1
            continue
        if e.get("kind") in ("skill_named", "slash"):
            if e["kind"] == "slash":
                skills.update(note_skill(e, all_skills, named, loaded))
            else:
                note_skill(e, all_skills, named, loaded)
                # Count each missed offer once on its first day, even across files and repeated offers.
                for name in named[sid]:
                    offered.setdefault((sid, name), day)
            continue
        if e.get("kind") != "tool":
            continue
        tool, target = e.get("tool"), str(e.get("target") or "")
        if tool == "Bash" and sid in pending:
            # Use the census command grammar, never an occurrence in quoted prose or after the hook's cut.
            cmd = re.sub(r"^\s*env\s+", "", target[:120])
            ran = outcomes._CENSUS_CALL.match(cmd)
            if ran and (not ran["project"] or ran["project"] == p.slug) and (len(target) < 120 or ran.end() < len(cmd)):
                label, words = pending[sid]
                argv = re.split(r"[\s;&|<>]+", cmd[ran.start("verb"):], maxsplit=len(words))
                complete = len(target) < 120 or len(argv) > len(words)
                if complete and argv[:len(words)] == words:
                    followed[label] += 1
                    del pending[sid]
                    attempted.discard(sid)
                else:
                    attempted.add(sid)
        ran_steps.update((sid, name) for name in named.get(sid, ()) if skillfollow.used(name, e))
        if tool == "Skill":  # T-10710: the transcripts count these (transcript_uses); the event counts where none exists
            ev_skills[sid][target.split(":")[-1]] += 1
            loaded[sid].add(target.split(":")[-1])
        elif tool == "Read" and (e.get("book") or "/skills/playbooks/references/" in target and target.endswith(".md")):
            books[str(e.get("book") or target.split("/skills/playbooks/references/")[1][:-3])] += 1  # T-1702: book is
            # the whole path's tail: a lane's (a subagent's) path outruns the target's cut
        elif tool == "Bash" and isinstance(e.get("verb"), str) and e["verb"]:  # T-13139: the verb the hook read from the whole command (the target is cut)
            cmds[e["verb"]] += 1
        elif tool == "Bash" and (verb := c.sampo_verb(target)):  # T-10686: the same words the hook records, for older events
            cmds[verb] += 1
        if tool == "Bash" and (hit := playbooks.shown(target, listed)):
            books[hit[len("references/"):-3]] += 1
    ref = os.path.join(c.PLUGIN_ROOT, "skills", "playbooks", "references")
    all_books = sorted(os.path.relpath(os.path.join(d, n), ref)[:-3] for d, _, fs in os.walk(ref) for n in fs
                       if n.endswith(".md"))
    for (sid, name), day in offered.items():
        if name not in loaded[sid]:
            daily[day]["named_not_loaded"][name] += 1
    steps_run = collections.Counter(name for sid, name in ran_steps if name not in loaded[sid])
    skills, books, cmds, missed = (collections.Counter() for _ in range(4))
    for row in daily.values():
        skills.update(row["skills"])
        books.update(row["playbooks"])
        cmds.update(row["commands"])
        missed.update(row["named_not_loaded"])
    # T-10710: the lead's and subagents' own loads and card calls
    tu = transcript_uses(p, since) if transcripts else {"by_role": {}, "loaded": {}, "sessions": set()}
    by_role = tu["by_role"]
    for sid, names in tu["loaded"].items():
        loaded[sid] |= names
    for role in by_role.values():
        skills.update(role["skills"])
    for sid, names in ev_skills.items():  # a session with no transcript (a headless or local-model run) keeps its events
        if sid not in tu["sessions"]:
            skills.update(names)
    cards = collections.Counter()
    for role in by_role.values():
        cards.update(role["cards"])
    unused = {"skills": [s for s in all_skills if not skills[s]], "playbooks": [b for b in all_books if not books[b]]}
    # At the end of the observation window, separate a hint with no subsequent command from a missed one.
    waiting = collections.Counter()
    for sid, (label, _) in pending.items():
        (ignored if sid in attempted else waiting)[label] += 1
    return {"skills": skills, "playbooks": books, "commands": cmds, "followed": followed, "ignored": ignored,
            "pending": waiting, "unattributed_hints": unattributed, "history_skipped": dict(skipped),
            "missed": missed, "steps_run": steps_run, "unused": unused, "all_books": all_books, "daily": daily, "cards": cards, "by_role": by_role,
            "coverage": {"first": first, "last": last, "active_days": len(daily)}}


def _verbs(cli):
    import argparse
    sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
    return sorted(n for n in sub.choices if not n.startswith("_"))


def cmd_usage(args):
    """Which skills, playbooks and fm commands this project used in the window, and which it never did: candidates to
    trim from the always-loaded context."""
    from sampo import cli
    from sampo import fits
    p = cli.resolve(args)
    if getattr(args, "agents", False):
        return _agents(p, args, cli)
    if getattr(args, "lesions", False):
        return _lesions(p, args, cli)
    if getattr(args, "mark_unused", False):
        return _mark_unused(args, p, cli)
    since = _since(args.days)
    if getattr(args, "prune", False):  # T-0468: fm commands nobody ran in the window, in any project; never deletes
        return _prune(args, since)
    from sampo import skillfollow
    if getattr(args, "followed", False):
        met, lines = skillfollow.verdict(c.global_events(since, skillfollow.SKILL_EVENTS, project=p.slug))
        cli.out(args, {"met": met, "days": args.days, "skills": lines},
                f"Skills the hooks named in {p.slug}, last {args.days:g} day(s): {'met' if met else 'not met'}\n  " + "\n  ".join(lines))
        return 0 if met else 1
    n = counts(p, since)
    skills, books, cmds, followed, ignored, missed, unused, all_books = (n[k] for k in (
        "skills", "playbooks", "commands", "followed", "ignored", "missed", "unused", "all_books"))
    shown = sum(followed.values()) + sum(ignored.values())
    nexts = (f"\n  Next followed: {sum(followed.values())} of {shown}"
             + (f"; most often not: {', '.join(f'{k} ×{v}' for k, v in ignored.most_common(3))}" if ignored else "")
             if shown else "")
    if n["pending"] or n["unattributed_hints"]:
        nexts += f"\n  Hints awaiting a command {sum(n['pending'].values())}, missing session {n['unattributed_hints']}"
    ran = {k.split()[0] for k in cmds}  # T-3499: the unused features no fits probe watches yet: add one or retire it
    idle = list(dict.fromkeys([x for x in unused["skills"] if x not in ran]
                              + [v for v in _verbs(cli) if v not in ran and not skills[v]] + unused["playbooks"]))
    bare = [x for x in idle if x not in fits.PROBES]
    cover = n["coverage"]
    observed = (f"retained events {cover['first']} to {cover['last']} (active days: {cover['active_days']})"
                if cover["first"] else "no retained events")
    if n["history_skipped"]:
        observed += ". " + _skipped_note(n["history_skipped"])
    cards, by_role = n["cards"], n["by_role"]
    from sampo import debugcore
    core_did = debugcore.effect(args.days)  # T-10710: a repeat red gets the debugging core; did the next run still fail?
    roles = sorted(by_role.items(), key=lambda kv: -(sum(kv[1]["skills"].values()) + sum(kv[1]["cards"].values())))
    cli.out(args, {"days": args.days, "coverage": cover, "daily": n["daily"], "history_skipped": n["history_skipped"],
                     "skills": dict(skills), "playbooks": dict(books), "commands": dict(cmds), "cards": dict(cards),
                     "by_role": {r: {"skills": dict(v["skills"]), "cards": dict(v["cards"])} for r, v in by_role.items()},
                     "unused": unused, "next_followed": dict(followed), "next_ignored": dict(ignored),
                     "next_pending": dict(n["pending"]), "next_unattributed": n["unattributed_hints"],
                     "named_not_loaded": dict(missed), "steps_run": dict(n["steps_run"]), "no_probe": bare, "debugging_core": core_did},
              f"Requested {args.days} day(s) in {p.slug}, {observed}:\n  skills: "
              + (" · ".join(f"{k} {v}" for k, v in skills.most_common()) or "none")
              + "\n  by role: " + ("; ".join(f"{r} {sum(v['skills'].values())} skill, {sum(v['cards'].values())} card"
                                        for r, v in roles[:6]) or "none")
              + "\n  cards called: " + (" · ".join(f"{k} {v}" for k, v in cards.most_common(8)) or "none")
              + "\n  playbooks read: " + (" · ".join(f"{k} {v}" for k, v in books.most_common(8)) or "none")
              + "\n  fm commands: " + (" · ".join(f"{k} {v}" for k, v in cmds.most_common(12)) or "none")
              + f"\n  never used: skills {', '.join(unused['skills']) or '-'}; {len(unused['playbooks'])} of "
                f"{len(all_books)} playbooks"
              + ("\n  named, not loaded: " + ", ".join(
                  f"{k} ×{v}" + (f" (its steps run in {n['steps_run'][k]})" if n["steps_run"][k] else
                                 "" if k in skillfollow.STEP_VERBS else " (use not measurable)")
                  for k, v in missed.most_common()) if missed else "")
              + nexts
              + (f"\n  debugging help after a second red (all projects): given {core_did['told']} times, the same test failed "
                 f"again {core_did['again']} times" if core_did["told"] else "")
              + f"\n  unused with no situation probe yet: {len(bare)} of {len(idle)} ({c.joinmore(bare, 8)}): "
                "add one to fits.PROBES or retire the feature")


VERDICTS = os.path.join(c.PLUGIN_ROOT, "data", "verb_verdicts.json")  # T-10686: {verb: {verdict: keep|fold|retire, to, why}}


def verb_verdicts():
    """T-10686: the recorded verdict on each command somebody found unused; {} when the table can't be read."""
    try:
        with open(VERDICTS, encoding="utf-8") as f:
            rows = json.load(f).get("verbs")
    except (OSError, ValueError, AttributeError):
        return {}
    return {k: v for k, v in rows.items() if isinstance(v, dict)} if isinstance(rows, dict) else {}


def _skipped_note(skipped):
    return "Partial history. Skipped " + ", ".join(f"{n} {k.replace('_', ' ')}" for k, n in sorted(skipped.items()))


MARK_DAYS, MARK_SESSIONS = 14, 5  # T-8661: days without one load by the model in any project, over at least this many sessions
USER_ONLY_LINE = "disable-model-invocation: true"


# T-1701: each does one job and is found by the user's own task words, so the model may always start it, used of late or not
JOB_SKILLS = ("debug-test", "release", "research", "refactor", "performance", "security-audit", "write-docs", "readme-visuals", "board-panels")


def skills_sent_to(plugin):
    """T-8661: the skills that the plugin's rules, code, agents, commands, workflows or another skill name as sampo:NAME: the model
    is sent there, so each must stay one it may start (test_docs asks it of every marked one)."""
    named = set()
    for top in ("rules", os.path.join("lib", "sampo"), "agents", "commands", "workflows", "skills"):
        for folder, _, files in os.walk(os.path.join(plugin, top)):
            own = os.path.relpath(folder, plugin).split(os.sep)[1:2] if top == "skills" else []
            for name in files:
                if name.endswith((".py", ".md", ".js")):
                    with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as f:
                        named.update(x for x in re.findall(r"\bsampo:([a-z][a-z0-9-]*)", f.read()) if [x] != own)
    return named


def unused_own_skills(plugin, events, since, fresh=()):
    """T-8661: {name: bytes its line takes in the listing every turn re-reads} of the plugin's skills the model may start, and that
    it started in no project since `since`. Every project's events count: the mark stands in the plugin's own file, so it holds
    for each of them. Left out: a skill added since (`fresh`), one the model is sent to by its name
    (skills_sent_to), and the job skills. {} when the events don't reach back to `since`, or come from too few sessions to say."""
    import glob
    used, sessions, first = set(), set(), None
    for e in events:
        first = min(first or str(e.get("ts")), str(e.get("ts")))
        sessions.add(e.get("session_id"))
        if e.get("kind") == "tool" and e.get("tool") == "Skill":  # the model's own call; a typed /sampo:x needs no listing
            used.add(str(e.get("target") or "").split(":")[-1])
    late = (datetime.datetime.fromisoformat(since[:19]) + datetime.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S")
    if first is None or first > late or len(sessions) < MARK_SESSIONS:
        return {}
    named, out = skills_sent_to(plugin), {}
    for path in sorted(glob.glob(os.path.join(plugin, "skills", "*", "SKILL.md"))):
        name = os.path.basename(os.path.dirname(path))
        with open(path, encoding="utf-8") as f:
            size = listing_part(f"skills/{name}/SKILL.md", f.read())
        if size and name not in used | named | set(fresh) | set(JOB_SKILLS):
            out[name] = size
    return out


def _mark_unused(args, p, cli):
    """`sampo usage --mark-unused`: in a lane of Sampo's own checkout, write the user-only mark into each skill unused_own_skills
    names, for the lane's review and merge to judge; anywhere else, name them. A marked skill is still found (sampo which
    gives its file to read) and still typed."""
    lane = os.path.join(p.root, "plugin")
    if not p.lane or not all(os.path.isdir(os.path.join(lane, *x)) for x in (("skills",), ("lib", "sampo"))):  # another plugin's skills are not ours
        lane = ""
    plugin, since = lane or c.PLUGIN_ROOT, _since(MARK_DAYS)
    added = c.git_names(os.path.dirname(plugin), "log", "--diff-filter=A", f"--since={since}", "--name-only", "--format=", "--", "plugin/skills")
    if added is None and lane:  # an unreadable log makes every skill look old: refuse rather than mark one
        raise c.PolicyError("git could not list the skills added in the window; nothing is marked. Run it again in the lane.",
                            then="sampo usage --mark-unused")
    # an installed copy is often no git checkout: it only names them, and says what it could not leave out
    unread = "; git could not say which are new, so a new skill may be among them" if added is None else ""
    found = unused_own_skills(plugin, c.global_events(since, ("tool", "slash")), since, {x.split("/")[2] for x in added or () if x.count("/") > 2})
    for name in found if lane else ():
        path = os.path.join(plugin, "skills", name, "SKILL.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        c.write_atomic(path, re.sub(r"\A(---\n.*?\n)(---\n)", lambda m: m[1] + USER_ONLY_LINE + "\n" + m[2], text, count=1, flags=re.S))
    size = sum(found.values())
    return cli.out(args, {"skills": found, "bytes": size, "marked": bool(lane and found)},
                   f"no skill of Sampo's went unused by the model for {MARK_DAYS} days in every project" if not found else
                   f"{'marked user-only' if lane else 'unused'}: {', '.join(found)} ({size:,} bytes of the listing each turn re-reads, about {size // 4} tokens)"
                   + unread + ("" if lane else f"; in a lane of Sampo's own checkout this command marks them, for its review to judge"))


def _prune(args, since):
    """T-0468: the fm commands no session ran (any project) since `since`: candidates to fold or retire, proposed as
    one CLEAN capture to review. Nothing is removed here. T-10686: one with a verdict on record is shown with it and
    is not proposed again."""
    from sampo import cli
    used, skipped, first, last = set(), collections.Counter(), None, None
    for e in c.global_events(since, ("tool",), skipped=skipped):
        stamp = e.get("ts")
        if c.parse_ts(stamp) is None:
            skipped["invalid_rows"] += 1
            continue
        first, last = min(first or stamp, stamp), max(last or stamp, stamp)
        if e.get("tool") == "Bash":
            used.update(re.findall(r"(?:^|[;&|(]\s*|\s)(?:fm|sampo)\s+([a-z][a-z-]*)", str(e.get("target") or "")))
    names = _verbs(cli)
    unused = [n for n in names if n not in used]
    judged = verb_verdicts()
    verdicts, new = {n: judged[n] for n in unused if n in judged}, [n for n in unused if n not in judged]
    of = lambda kind: [n for n in verdicts if verdicts[n].get("verdict") == kind]  # noqa: E731
    period = f"{first[:10]} through {last[:10]}" if first else "no retained tool events"
    # This only proposes a manual review. A few damaged lines are disclosed. A missing source withholds it.
    capture = (f'sampo capture "CLEAN review of commands absent from retained events {period}, '
               f'{sum(skipped.values())} skipped, {c.joinmore(new, 20)}" --type CLEAN'
               if new and first and not skipped["unreadable_files"] else "")
    lines = [f"Requested {args.days:g} day(s) across projects. Retained tool history covers {period}.",
             f"No recorded use for {len(unused)} of {len(names)} sampo commands."]
    if skipped:
        lines.append(_skipped_note(skipped))
    lines += [f"  fold {n} into {verdicts[n].get('to')}: {verdicts[n].get('why')}" for n in of("fold")]
    lines += [f"  retire {n} (your yes first): {verdicts[n].get('why')}" for n in of("retire")]
    lines += [f"  kept on purpose, needed rarely: {', '.join(of('keep'))}"] if of("keep") else []
    if new:
        lines.append(f"  no verdict yet: {', '.join(new)}")
        lines.append(f"To propose a review of those (nothing is removed): {capture}" if capture
                     else "Review proposal withheld because tool records are unavailable.")
    cli.out(args, {"days": args.days, "commands": len(names), "unused": unused, "verdicts": verdicts, "unjudged": new,
                   "capture": capture, "coverage": {"first": first, "last": last},
                   "history_skipped": dict(skipped)}, "\n".join(lines))


# ---------------------------------------------------------------- fm burden (T-0712)

BOOKKEEPING = re.compile(r"^(?:(?:fm|sampo) quiet (?:--\S+ \S+ )*-- )?(?:fm|sampo) (?:task|focus|checkpoint|capture|decide|log|next|queue|state|"
                         r"status|ask|batch|intake|gates|resume)\b")
INJECTS = ("hook_additional_context", "async_hook_response", "hook_blocking_error", "hook_system_message")


def _version(root):
    m = re.search(r"/(\d+\.\d+\.\d+)(?:/|$)", str(root or ""))
    return m.group(1) if m else ("working copy" if root else "unknown")


def _only_bookkeeping(cmd):
    parts = [x.strip() for x in re.split(r"&&|;|\n", re.sub(r"^(?:cd \S+ && )+", "", cmd or "")) if x.strip()]
    return bool(parts) and all(BOOKKEEPING.match(x) for x in parts)


def _text(x):
    if isinstance(x, str):
        return x
    if isinstance(x, list):
        return "\n".join(_text(y) for y in x)
    if isinstance(x, dict):
        return _text(x.get("text") or x.get("content") or x.get("additionalContext") or x.get("blockingError")
                     or x.get("hookSpecificOutput") or x.get("response") or "")
    return ""


def _hook_text(a):
    """T-6310: the text one transcript attachment put into the context ("" for an attachment that carries none): a hook
    note (INJECTS), or a hook_success's stdout JSON (T-2667: SessionStart's text is here)."""
    if a.get("type") in INJECTS:
        return _text(a.get("content") or a.get("response") or a.get("blockingError") or "")
    if a.get("type") == "hook_success" and a.get("stdout"):
        try:
            j = json.loads(a["stdout"])
        except (ValueError, TypeError):
            j = None
        j = j if isinstance(j, dict) else {}
        h = j.get("hookSpecificOutput") if isinstance(j.get("hookSpecificOutput"), dict) else {}
        # not updatedToolOutput: that is the tool's own output
        return "\n".join(x for x in (h.get("additionalContext"), j.get("systemMessage")) if isinstance(x, str))
    return ""


_OURS = re.compile(r"(?:Sampo|Foreman)|fm |sampo ")  # T-6310: text Sampo injected (older transcripts say the old name)

def lead_parts(entries):
    """T-6310: {session: Counter}, the characters that entered each session's context by the parts the budget file
    names (lead_budgets): SessionStart and PostToolUse hook text, and Sampo's rows of the skill listing (the _share
    count). `entries` are _entries(folder, since, need='"attachment"'). A subagent's attachments are not the lead's."""
    out = {}
    for path, e in entries:
        a = e.get("attachment")
        if not isinstance(a, dict) or f"{os.sep}subagents{os.sep}" in path:
            continue
        sid = e.get("sessionId") or os.path.basename(path)[:-6]  # the same key scan gives a reply
        if a.get("type") == "skill_listing":  # Sampo's rows, counted as _share counts them, in UTF-8 bytes
            rows = map(str, str(a.get("content") or "").splitlines())
            part, n = "skill_listing", sum(len(r.encode()) + 1 for r in rows
                                           if r.startswith(tuple("- " + m for m in c.ns_names(""))))
        else:
            t = _hook_text(a)
            part = {"SessionStart": "session_start", "PostToolUse": "post_tool_use"}.get(
                str(a.get("hookName") or "").split(":")[0])
            n = len(t.encode()) if _OURS.search(t) else 0
        if part and n:
            out.setdefault(sid, collections.Counter())[part] += n
    return out


def _budget_bytes(path, section):
    """The {part: bytes} of one section of a budget file; {} when it cannot be read, so nothing is named over. A JSON
    boolean is not a budget (bool is an int in Python)."""
    try:
        with open(path, encoding="utf-8") as f:
            parts = json.load(f).get(section)
    except (OSError, ValueError, AttributeError):
        return {}
    if not isinstance(parts, dict):
        return {}
    return {k: v["bytes"] for k, v in parts.items()
            if isinstance(v, dict) and isinstance(v.get("bytes"), int) and not isinstance(v.get("bytes"), bool)}


def lead_budgets(path=os.path.join(c.PLUGIN_ROOT, "data", "lead-context-budget.json")):
    """T-6310: {part: bytes per call} from the budget file's parts section."""
    return _budget_bytes(path, "parts")


LISTED_DIRS = ("skills", "commands", "workflows")  # the plugin folders whose files add to the skill listing


def listing_part(rel, text):
    """T-14003: the bytes one plugin file (plugin/skills/x/SKILL.md, commands/x.md, workflows/x.js) adds to the skill
    listing the model sees: its description, unless the model may not start it."""
    parts = rel.split("/")
    parts = parts[1:] if parts[0] == "plugin" else parts
    if parts[0] == "workflows":
        return sum(len(m.encode()) for m in re.findall(r"(?m)^\s*(?:description|whenToUse): '([^']*)'", text))
    if parts[0] == "skills" and (len(parts), parts[-1]) != (3, "SKILL.md") or parts[0] == "commands" and not (
            len(parts) == 2 and rel.endswith(".md")):
        return 0
    head = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = {k.strip(): v.strip().strip('"') for k, _, v in (x.partition(":") for x in (head[1] if head else "").splitlines())}
    return 0 if meta.get("disable-model-invocation") == "true" else len(meta.get("description", "").encode())


def listing_bytes(plugin):
    """T-14003: the whole skill listing of the plugin folder `plugin`, as listing_part counts each file."""
    total = 0
    for d in LISTED_DIRS:
        for folder, _, files in os.walk(os.path.join(plugin, d)):
            for name in files:
                path = os.path.join(folder, name)
                with open(path, encoding="utf-8", errors="replace") as f:
                    total += listing_part(os.path.relpath(path, plugin), f.read())
    return total


UNBARRED_PARTS = ("project_claude_md",)  # T-7399: a repo's own CLAUDE.md is measured and shown, never barred (sizes differ per repo)


def always_loaded_bars(path=os.path.join(c.PLUGIN_ROOT, "data", "lead-context-budget.json")):
    """T-7399: {part: bytes} from the bar file's always_loaded section; {} when it cannot be read (the caller fails closed)."""
    return _budget_bytes(path, "always_loaded")


def always_loaded_bytes(rules=None, claude_md=None, memory_index=None, session_start=None, project_claude_md=None):
    """T-7399: {part: bytes} of what every session loads before its first prompt: the rule files, the user's CLAUDE.md,
    the project's CLAUDE.md, the MEMORY.md index and SessionStart's additionalContext. rules is a list of paths (their
    bytes sum into one part). A file that is absent is not measured (no key), so it is never judged; a non-positive
    SessionStart size is a hook that failed, not a cut, so it is left out too."""
    rule_bytes = sum(os.path.getsize(p) for p in (rules or []) if p and os.path.isfile(p))
    paths = {"claude_md": claude_md, "memory_index": memory_index, "project_claude_md": project_claude_md}
    out = {k: os.path.getsize(p) for k, p in paths.items() if p and os.path.isfile(p)}
    if rule_bytes:
        out["rules"] = rule_bytes
    if isinstance(session_start, int) and not isinstance(session_start, bool) and session_start > 0:
        out["session_start"] = session_start
    return out


def always_loaded_over(measured, bars):
    """T-7399: ["part N > bar B"] for each barred part measured past its recorded bar (the bar is the ceiling: growth of
    one byte fails), and ["part N has no bar"] for a measured part the bar file does not record (a renamed key fails
    closed, it is never passed over). Sorted by part."""
    out = []
    for k in sorted(measured):
        if k in UNBARRED_PARTS:
            continue
        if k not in bars:
            out.append(f"{k} {measured[k]} has no recorded bar in lead-context-budget.json (always_loaded)")
        elif measured[k] > bars[k]:
            out.append(f"{k} {measured[k]} > {bars[k]} bytes")
    return out


def _session_key(path):
    """T-10615: a session's key from its transcript path: a Claude Code or Codex file's stem; an opencode reply's file
    is storage/message/<session>/<msg>.json, so its session is that folder (one row per session, not per reply)."""
    folder = os.path.dirname(path)
    if os.path.basename(os.path.dirname(folder)) == "message":
        return os.path.basename(folder)
    return os.path.splitext(os.path.basename(path))[0]


def burden(folder, since):
    """{session: counts}: turns, turns that were only Sampo bookkeeping, guard refusals, refused fm calls and the
    characters Sampo's hooks put into the context."""
    out, tools = {}, collections.defaultdict(lambda: collections.defaultdict(list))  # a file's reply id -> its tool uses
    for path, e in _entries(folder, since):  # T-10615: Claude Code's files and the other harnesses' stores alike
        s = out.setdefault(_session_key(path), collections.Counter())
        m = e.get("message") if isinstance(e.get("message"), dict) else {}
        content = m.get("content") if isinstance(m.get("content"), list) else []
        if e.get("type") == "assistant" and m.get("id"):
            tools[path][m["id"]] += [x for x in content if isinstance(x, dict) and x.get("type") == "tool_use"]
        for x in content:
            if isinstance(x, dict) and x.get("type") == "tool_result":
                t = _text(x.get("content"))
                s["guard_refusals"] += "Foreman guard: blocked" in t or "Ward: blocked" in t
                s["fm_refusals"] += bool(re.search(r"\bfm: (?:refused|give --run)", t))
        a = e.get("attachment") if isinstance(e.get("attachment"), dict) else {}
        src, t = str(a.get("hookName") or a.get("type") or "?").split(":")[0], _hook_text(a)
        if _OURS.search(t):
            s["injected_chars"] += len(t)
            s["src:" + src] += len(t)
    for path, by_id in tools.items():
        s = out[_session_key(path)]
        for uses in by_id.values():
            s["turns"] += 1
            s["bookkeeping_turns"] += bool(uses) and all(
                u.get("name") == "Bash" and _only_bookkeeping((u.get("input") or {}).get("command")) for u in uses)
    return {k: v for k, v in out.items() if v.get("turns")}


NOTE_SESSIONS, NOTE_MIN, NOTE_DAYS = 20, 5, 30  # T-2533: the newest sessions a median is over, the fewest, how far back


def session_notes(folders):
    """T-2533: the median, over the newest NOTE_SESSIONS sessions with a Sampo note, of the characters its PreToolUse and
    PostToolUse notes put into the session (counted as burden counts them); None with fewer than NOTE_MIN sessions. The
    files are read newest first and the read stops there, so a long history costs nothing."""
    import statistics  # T-11060: lazy, off SessionStart's path
    per = {}
    for path, e in _entries(folders, _since(NOTE_DAYS), need='"attachment"', newest=True, skip_subagents=True):
        a = e.get("attachment") if isinstance(e.get("attachment"), dict) else {}
        t = _hook_text(a)
        if not _OURS.search(t):
            continue
        sid = _session_key(path)
        if sid not in per and len(per) == NOTE_SESSIONS:
            break
        src = str(a.get("hookName") or "").split(":")[0]
        per[sid] = per.get(sid, 0) + (len(t) if src in ("PreToolUse", "PostToolUse") else 0)
    return int(statistics.median(per.values())) if len(per) >= NOTE_MIN else None


def by_source(sessions, turns=None):
    """[(source, injected chars per turn)] biggest first (T-2667)."""
    tot = collections.Counter()
    for s in sessions.values():
        tot.update({k[4:]: v for k, v in s.items() if k.startswith("src:")})
    n = max(turns if turns is not None else sum(s["turns"] for s in sessions.values()), 1)
    return sorted(((k, v / n) for k, v in tot.items()), key=lambda kv: -kv[1])


def cmd_burden(args):
    """fm burden: Sampo's own cost on real sessions, per Sampo version — the objective a self-change must lower."""
    from sampo import cli
    p = cli.resolve(args)
    if getattr(args, "by_verb", False):  # T-0959: the verbs no session called carry their weight for nothing
        return _prune(args, _since(args.days))
    sessions = burden(project_sources(p), _since(args.days))  # T-3938: every folder of the project; T-10615: and the other harnesses' stores
    version = {}
    for e in c.ledger_tail(p, 50000, kinds=("session_start",)):
        if e.get("event") == "session_start" and e.get("session_id"):
            version[e["session_id"]] = _version((e.get("data") or {}).get("root"))
    if getattr(args, "by_source", False):
        rows = by_source(sessions)
        return cli.out(args, {"days": args.days, "sources": dict(rows)},
                         f"Injected characters per turn by source, last {args.days:g} day(s), biggest first:\n" + (
                             "\n".join(f"  {k}: {v:.1f}" for k, v in rows) or "  none"))
    by = {}
    for sid, s in sessions.items():
        v = by.setdefault(version.get(sid, "unknown"), collections.Counter())
        v.update(s)
        v["sessions"] += 1
    rate = lambda v, k: 100 * v[k] / max(v["turns"], 1)
    text = (f"Sampo's burden, last {args.days:g} day(s), per version (lower is better):\n" + "\n".join(
        f"  {k}: {v['sessions']} session(s), {v['turns']} turns · bookkeeping-only turns {rate(v, 'bookkeeping_turns'):.0f}% · "
        f"guard refusals {rate(v, 'guard_refusals'):.1f}/100 turns · refused fm calls {rate(v, 'fm_refusals'):.1f}/100 · "
        f"injected {v['injected_chars'] / max(v['turns'], 1):.0f} chars/turn"
        for k, v in sorted(by.items(), key=lambda kv: kv[0])) if by else
            f"No sessions with turns in the last {args.days:g} day(s).")
    return cli.out(args, {"days": args.days, "versions": {k: dict(v) for k, v in by.items()},
                            "sessions": {k: dict(v, version=version.get(k, "unknown")) for k, v in sessions.items()}},
                     text)
