"""T-13242: whether the run-time write fence (plugin/fence) works on this machine. The hook rewrites a command only when it
does; sampo doctor names it when it doesn't. The bubblewrap probe runs once per boot and its result is kept in the state
cache (cache/write-fence.json, keyed by boot and bwrap's path), so the hook path reads a file, not a process. Where no
bwrap or no user namespaces exist (macOS, containers), the answer is "off" with its reason and nothing is rewritten."""
import json
import os
import re
import sys

from sampo import core as c
from sampo.base.text import FIND_RUNS, QUOTED_ESCAPES, SHELL_NAMES


def helper():
    """plugin/fence/fence.py, imported by path: the one probe the shim's helper and the hook share."""
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))), "fence")
    if d not in sys.path:
        sys.path.insert(0, d)
    import fence
    return fence


def boot_id():
    try:
        with open("/proc/sys/kernel/random/boot_id", encoding="ascii") as f:
            return f.read().strip() or "unknown"
    except OSError:
        return "unknown"


def cache_path(state):
    return os.path.join(state, "cache", "write-fence.json")


def status(state_dir=None):
    """(on, why, fresh): fresh is True when this call ran the probe, False when it read the cache for this boot."""
    state = state_dir or c.state_dir()
    h = helper()
    bwrap = h.find_bwrap()
    boot = boot_id()
    path = cache_path(state)
    try:
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError):
        rec = None
    if isinstance(rec, dict) and rec.get("boot") == boot and rec.get("bwrap") == bwrap and isinstance(rec.get("on"), bool):
        return rec["on"], str(rec.get("why") or ""), False
    on = bool(bwrap) and h.probe(bwrap)
    why = "ok" if on else h.why_off(bwrap)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8", opener=c.nofollow) as f:
            json.dump({"boot": boot, "bwrap": bwrap, "on": on, "why": why}, f)
        os.replace(tmp, path)
    except OSError:
        pass  # an unwritable state folder: the next call probes again (the answer stays right)
    return on, why, True


# ---------------------------------------------------------------- where a command line starts an interpreter (T-6374, T-14716)
# The shim folder first on PATH catches an interpreter by its bare name. One named by its path, or behind a PATH or an env that the
# line sets, is caught here: the words are read as bash reads them, and `<fence>/at/run` goes in front of the one that starts it.
NAMES = r"(?:python[0-9.]*|pypy[0-9.]*|perl[0-9.]*|node|nodejs|ruby[0-9.]*|py|php[0-9.]*|lua[0-9.]*|luajit|bunx?|deno)"
_NAME = c.lazy(NAMES)
_OP = c.lazy(r"&>>?|<<<|<<-?|<>|>>|>\||[<>]&?")
_ASSIGN = c.lazy(r"([A-Za-z_]\w*)(?:\[[^\]]*\])?\+?=(.*)", re.S)
_VALUE = c.lazy(r"\$(?:(\w+)|\{(\w+)\})")
_AMOUNT = c.lazy(r"[0-9.]+[smhd]?")
_SAFE = c.lazy(r"[\w./+-]+")
_BARE, _INSIDE = c.lazy(r"[^ \t\n;&|()<>\\'\"$`]+"), c.lazy(r"[^\"\\$`]+")  # what a word holds as it stands, bare and in "..."
_PROSE, _DEFINES = c.lazy(r"[^\\$`]+"), c.lazy(r"\([ \t]*\)")
_KEYWORDS = frozenset(("then", "do", "else", "elif", "if", "while", "until", "!", "{", "}"))
# programs that run the program named after their options, with the option letters that take a value of their own
_RUNNERS = {"env": "uC", "timeout": "sk", "nice": "n", "ionice": "cnp", "nohup": "", "setsid": "", "stdbuf": "oie", "exec": "a",
            "command": "", "builtin": "", "time": "fo", "xargs": "IEnPLsda"}
_SHELLS = frozenset(SHELL_NAMES)
_ROOM = frozenset(("cd", "echo", "true", "pwd", "sleep", "date", "head", "tail", "cat", "grep", "wc", "ls"))


class _Odd(ValueError):
    """Text this reader does not follow. The whole command is then left as it is: a word is never put in on a guess."""


class _Lines(list):
    """The commands read so far; filled: the shell fills something in beside their words (a redirection's file, a heredoc's text), or
    the line defines a function."""
    filled = False


class _Word:
    """A word of a command: its place, its text with the quotes gone, whether the shell fills any of it in, and the place of the
    text inside when it is one quoted string."""
    __slots__ = ("at", "value", "fixed", "inner")

    def __init__(self, at, value, fixed, inner):
        self.at, self.value, self.fixed, self.inner = at, value, fixed, inner


def _dollar(t, i, end, out):
    """(the index after the expansion at i, its text)."""
    if t.startswith("$((", i):
        j = t.find("))", i, end)
        if j < 0 or "(" in t[i + 3:j] or "`" in t[i:j]:
            raise _Odd("arithmetic")
        return j + 2, t[i:j + 2]
    if t.startswith("$(", i):
        return _read(t, i + 2, end, ")", out), "$()"
    if t.startswith("${", i):
        j = t.find("}", i, end)
        if j < 0 or re.search(r"[$`'\"({\\]", t[i + 2:j]):
            raise _Odd("expansion")
        return j + 1, t[i:j + 1]
    m = re.compile(r"\$(?:\w+|[@*#?$!-])?").match(t, i, end)
    return m.end(), m.group()


def _tick(t, i, end, out):
    j = t.find("`", i + 1, end)
    if j < 0 or "\\" in t[i:j]:
        raise _Odd("backquotes")
    _read(t, i + 1, j, None, out)
    return j + 1


def _word(t, i, end, out):
    """(the _Word at i, the index after it)."""
    at, value, fixed, inner = i, "", True, None
    while i < end:
        ch = t[i]
        if t.startswith(("<(", ">("), i):
            i, value, fixed = _read(t, i + 2, end, ")", out), value + "<()", False
        elif ch in " \t\n;&|()<>":
            break
        elif ch == "\\":
            value, i = value + ("" if t[i + 1:i + 2] == "\n" else t[i + 1:i + 2]), i + 2
        elif ch == "'" or t.startswith("$'", i):
            start = i + (ch == "$") + 1
            j = start
            while j < end and t[j] != "'":
                j += 2 if ch == "$" and t[j] == "\\" else 1
            if j >= end:
                raise _Odd("quote")
            if ch == "'" and i == at:
                inner = (start, j)
            value, i, fixed = value + t[start:j], j + 1, fixed and (ch == "'" or "\\" not in t[start:j])
        elif ch == '"' or t.startswith('$"', i):
            start = j = i + (ch == "$") + 1
            simple = True
            while j < end and t[j] != '"':
                if t[j] == "\\":
                    value, j, simple = value + (t[j + 1:j + 2] if t[j + 1:j + 2] in QUOTED_ESCAPES else "" if t[j + 1:j + 2] == "\n" else t[j:j + 2]), j + 2, False
                elif t[j] == "$":
                    k, text = _dollar(t, j, end, out)
                    value, j, fixed = value + text, k, False
                elif t[j] == "`":
                    j, value, fixed = _tick(t, j, end, out), value + "``", False
                else:
                    m = _INSIDE.match(t, j, end)
                    value, j = value + m.group(), m.end()
            if j >= end:
                raise _Odd("quote")
            if ch == '"' and i == at and simple:
                inner = (start, j)
            i = j + 1
        elif ch == "$":
            k, text = _dollar(t, i, end, out)
            value, i, fixed = value + text, k, False
        elif ch == "`":
            i, value, fixed = _tick(t, i, end, out), value + "``", False
        else:
            m = _BARE.match(t, i, end)
            value, i = value + m.group(), m.end()
        if inner and inner[1] + 1 != i:
            inner = None  # more than the one quoted string
    if i > end:
        raise _Odd("escape at the end")
    return _Word(at, value, fixed, inner), i


def _body(t, i, end, out):
    """The $( ) and backquotes in a heredoc's text, which bash runs when the end word has no quote. Text that is not followed there
    costs only itself: the rest of the line is read as before."""
    known = len(out)
    try:
        while i < end:
            if t[i] == "\\":
                i += 2
            elif t[i] == "$":
                i, out.filled = _dollar(t, i, end, out)[0], True
            elif t[i] == "`":
                i, out.filled = _tick(t, i, end, out), True
            else:
                i = _PROSE.match(t, i, end).end()
    except _Odd:
        del out[known:]
        out.filled = True


def _read(t, i, end, close, out):
    """Add each simple command of t[i:end] to out, as its words, up to the `close` character. The index after it."""
    words, docs, target = [], [], None

    def done():
        if words:
            if words[0].value in ("case", "[[", "select", "coproc"):
                raise _Odd("a form whose words are not read here")
            out.append(list(words))
            words.clear()
    while i < end:
        ch = t[i]
        if ch in " \t":
            i += 1
        elif t.startswith("\\\n", i):
            i += 2
        elif ch == "\n":
            done()
            i, target = i + 1, None
            for word, dash, runs in docs:  # the text of a heredoc is no command line
                top = i
                while True:
                    at, j = i, t.find("\n", i, end)
                    line = t[i:end if j < 0 else j]
                    i = end if j < 0 else j + 1
                    if (line.lstrip("\t") if dash else line) == word:
                        break
                    if i >= end:
                        raise _Odd("heredoc")
                if runs:
                    _body(t, top, at, out)
            docs = []
        elif ch == "#":
            j = t.find("\n", i, end)
            i = end if j < 0 else j
        elif ch == close:
            done()
            if docs:
                raise _Odd("heredoc")
            return i + 1
        elif not t.startswith(("<(", ">("), i) and (m := _OP.match(t, i, end)):
            i, target = m.end(), m.group()
        elif ch in ";&|":
            if t.startswith(";;", i):
                raise _Odd("case")
            done()
            i, target = i + 1, None
        elif ch == "(" and words and (m := _DEFINES.match(t, i, end)):
            words.clear()  # name() makes a function of that name, and starts nothing. A later call of the name is not the program
            i, out.filled = m.end(), True
        elif ch == "(":
            if t.startswith("((", i) or i and t[i - 1] not in " \t\n;&|(" and not t.startswith("()", i):
                raise _Odd("arithmetic or an array")
            done()
            i = _read(t, i + 1, end, ")", out)
        elif ch == ")":
            raise _Odd("a bracket")
        else:
            w, i = _word(t, i, end, out)
            if target:
                out.filled = out.filled or not w.fixed
                if target.startswith("<<") and target != "<<<":
                    if not w.fixed:
                        raise _Odd("heredoc")
                    docs.append((w.value, target.endswith("-"), t[w.at:i] == w.value))  # a quote in the end word: bash fills nothing in
                target = None
            elif not (w.value.isdigit() and i < end and t[i] in "<>"):  # 2> is a descriptor, no word
                words.append(w)
    if close or docs:
        raise _Odd("no end")
    done()
    return i


def _starts(words):
    """The places in one command's words where a program is named to run: its first, or the one a runner such as env or timeout is
    given, and each after find's -exec."""
    out, i = [], 0
    while i < len(words):
        v = words[i].value
        name = v.rpartition("/")[2]
        if v in _KEYWORDS or _ASSIGN.fullmatch(v):
            i += 1
            continue
        out.append(i)
        if name not in _RUNNERS:
            break
        i += 1
        while i < len(words):
            v = words[i].value
            if v == "--":
                i += 1
                break
            if v.startswith("-") and len(v) > 1:
                if name == "command" and re.search("[vV]", v) or name == "env" and re.match(r"-\w*S|--split", v):
                    return out  # it only looks the name up, or takes a line of its own to split
                i += 2 if not v.startswith("--") and v[-1] in _RUNNERS[name] else 1
            elif _ASSIGN.fullmatch(v) or _AMOUNT.fullmatch(v) or v == "-":
                i += 1
            else:
                break
    if out and words[out[-1]].value.rpartition("/")[2] == "find":
        out += [k + 1 for k, w in enumerate(words[:-1]) if w.value in FIND_RUNS]
    return out


def commands(text):
    """The simple commands of a shell text, each as its words, those inside $( ) and ` ` too; None when it is not followed."""
    out = _Lines()
    try:
        _read(text, 0, len(text), None, out)
    except (_Odd, RecursionError):
        return None
    return out


def _spots(text, start, end, always, known, linked, deep=0):
    """The places in text[start:end] where the runner goes in: before each interpreter the shim folder would not catch."""
    lines, spots = _Lines(), []
    _read(text, start, end, None, lines)
    for words in lines:
        for w in words:
            if m := _ASSIGN.fullmatch(w.value):
                known[m[1]] = m[2]
    values = [w.value for words in lines for w in words]
    always = always or any(v.startswith(("PATH=", "PATH+=", "LD_")) and "=" in v for v in values) or any(
        words[k].value.rpartition("/")[2] in (".", "source", "env") for words in lines for k in _starts(words))
    for words in lines:
        for k in _starts(words):
            w = words[k]
            m = _VALUE.fullmatch(w.value)
            value = known.get(m[1] or m[2], "") if m and not w.fixed else w.value
            name = value.rpartition("/")[2]
            if name in _SHELLS or name == "eval":
                at = next((n for n in range(k + 1, len(words)) if re.fullmatch(r"-\w*c\w*", words[n].value)), len(words))
                for inside in words[k + 1:] if name == "eval" else words[at + 1:at + 2]:
                    if inside.inner and deep < 4:
                        spots += _spots(text, *inside.inner, always, dict(known), linked, deep + 1)
            elif _NAME.fullmatch(name) and (always or "/" in value or name not in linked):
                spots.append(w.at)
    return spots


def reach(text, plugin, config=""):
    """T-6374: text with `<plugin>/fence/at/run` before each interpreter that the shim folder on PATH would not catch: one named by
    its path, one behind a PATH, a loader variable or an env of the line, and a name the folder has no link for. None when nothing
    was put in or the text is not followed: what an outside program is told to start stays unseen here. config: the session's
    CLAUDE_CONFIG_DIR, whose login stays hidden when the line drops the variable."""
    folder = os.path.join(plugin, "fence")
    run = os.path.join(folder, "at", "run")
    if config and os.path.isabs(config) and _SAFE.fullmatch(config):
        run += f" --config={config}"
    if not _SAFE.fullmatch(folder):  # it goes inside quoted text too, where it cannot be quoted again
        return None
    try:
        linked = frozenset(n for n in os.listdir(folder) if _NAME.fullmatch(n))
        spots = sorted(set(_spots(text, 0, len(text), False, {}, linked)), reverse=True)
    except (_Odd, RecursionError, OSError):
        return None
    for at in spots:
        text = f"{text[:at]}{run} {text[at:]}"
    return text if spots else None


def plain_cli(text):
    """T-14716: whether the whole text is plain calls of the Sampo CLI, alone or beside a few small programs that start nothing
    (cd, tail, grep ...): every word written out, no variable set and nothing else run. Then nothing in it can change what the CLI
    is started with, so the CLI may run in the environment it was called from."""
    lines = commands(text)
    if not lines or lines.filled or any(not w.fixed for words in lines for w in words):
        return False
    first = [words[0].value for words in lines]
    return any(v in ("sampo", "fm") for v in first) and all(v in ("sampo", "fm") or v in _ROOM for v in first)
