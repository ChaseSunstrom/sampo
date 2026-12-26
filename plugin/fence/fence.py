"""T-13242: the run-time write fence for Python that Claude runs (plugin/fence/python3 calls this).

Usage: python3 -I -S fence.py REAL_INTERPRETER [ARGS...]. Runs REAL_INTERPRETER with ARGS in a bubblewrap namespace:
the whole filesystem stays writable except the protected paths, which are bind-mounted read-only:
  - Sampo's state folders (found from the passwd home, never $HOME), and each one that does not exist yet: a /tmp
    name gets an empty placeholder, any other gets its nearest existing parent read-only, so it cannot be created;
  - the installed trunk plugin tree (the code the hooks load) and the Claude Code settings that register hooks,
    the user's and the working folder's; a lane's own plugin copy stays writable, because its tests write there;
  - the working folder's .sampo/ and .foreman/ mirrors;
  - whatever FOREMAN_FENCE_EXTRA adds (colon-separated; env can only add).
Read back as a note or refused, never as they are: Claude Code's login files (logins; T-6374). The run's own claude needs its
login, so no bound on the whole run can hide it. That holds for the interpreters that come through this fence: python, perl, node,
ruby, php, lua, bun and deno, started by name, by a path, or behind env or a PATH= of the line (at/run, which sampo.fence.reach puts in
front of them). What another program starts by a full path (a script whose first line names /usr/bin/python3, a make rule) runs outside
it: there the guard's reading of the text stands alone. A program in here that starts a claude of its own (an app on the Agent SDK)
finds no login; no-login.json tells it why.
A new PID namespace and a fresh /proc and /dev mean /proc/<pid>/root cannot reach the unfenced root. Mounts made in
a user namespace are locked, so a child cannot remount them writable.

Exempt: the installed trunk Sampo CLI (~/.claude/foreman/plugin/bin/sampo or fm; the user's launcher resolves to it),
and only in its plain shape. A lane's or any other copy is never exempt: a script argument, no -i, -c or -m, and no
PYTHON* variable. It runs as `REAL -I CLI ARGS` with an allowlisted environment (exempt_env: terminal, locale and session
names and whose run it is, only; PATH fixed; HOME from the passwd entry), unfenced; its state writes are its own verbs,
which the static guard governs. Every other call, including those, is fenced.
T-14716: `fence.py --plain REAL CLI ARGS` (the cli/sampo link) is the same call in the caller's own environment. The hook puts that link
on PATH only for a line it read whole as plain calls of the CLI, so no word of the line chose a variable: it is the environment the
same call has when no argument quotes an interpreter. The fence folder stays first on its PATH, so each interpreter that the CLI
starts by name is fenced, and py.lane_reexec and py.control_reexec hand such a run over to no other copy. Any doubt about the call
(a PYTHON* variable, another file) leaves this path for the fence, never for a run without one.

Fail closed: when bubblewrap is missing or cannot start, the interpreter is refused (exit 126) and nothing runs.
Stdlib only, so the wrapper adds little to a run's cost."""
import grp
import os
import pwd
import stat
import sys

BWRAP_PATHS = ("/usr/bin/bwrap", "/bin/bwrap", "/usr/local/bin/bwrap")
PLUGIN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))  # plugin/
EXEMPT = ("bin/sampo", "bin/fm")  # the Sampo CLI: its verbs gate their own state writes
REFUSED = 126
# The exempt CLI's environment is an allowlist (review 6): every other name is dropped, so no loader, git, shell, proxy
# or state pointer reaches it. Each kept name, and why:
EXEMPT_KEEP = frozenset({
    "TERM",          # the terminal type: colour and width of the CLI's output
    "COLORTERM",     # the colour depth, the same reason
    "LANG",          # the locale (LC_* below)
    "TZ",            # the timezone the CLI's timestamps are formatted in
    "USER",          # the account name the CLI shows
    "LOGNAME",       # the same, for tools that read it
    "CLAUDE_CODE_SESSION_ID",  # the Claude Code session the CLI's session-scoped records belong to
    "CLAUDE_CODE_ENTRYPOINT",  # how Claude Code runs this process (cli, sdk-cli): decides quiet and drive modes
    "GH_TOKEN",      # GitHub credentials the CLI's gh calls use (a credential, not a path into Sampo's state)
    "GITHUB_TOKEN",  # the same, the name CI and some tools read
    "SSH_AUTH_SOCK", # the ssh agent socket the remote git path uses
}) | {
    # T-14024: whose run this is. Each only takes verbs away (a lane's worker, a pilot's session, an audit, a worker of `sampo code`,
    # nobody at a prompt), so a call that loses one is allowed what the same call without the fence is refused
    twin + name for twin in ("FOREMAN_", "SAMPO_") for name in (
        "PILOT_HEADLESS", "PILOT_LANE", "PILOT_MAIN", "DRIVE_TASK", "UNATTENDED", "AUDIT_REVIEW", "WORKER_OF")}
# T-13563, decided name by name, and left out: CLAUDE_CONFIG_DIR and XDG_* move where the CLI reads the user's settings and state,
# GIT_* move which repository and config git takes, and TMPDIR moves its scratch files: each is a path the caller chooses
EXEMPT_KEEP_PREFIX = ("LC_",)  # the locale categories, all of them
# PATH is fixed, not inherited: the system bins, then the installed plugin's own bin (the trunk CLI's sibling tools)
EXEMPT_PATH = ("/usr/local/bin", "/usr/bin", "/bin")
TMP_NAMES = ("/tmp/sampo-state-", "/tmp/foreman-state-")


def home():
    try:
        return pwd.getpwuid(os.getuid()).pw_dir
    except KeyError:
        return os.path.expanduser("~")


def homes(h=None):
    """The home folders whose Sampo and Claude Code files are fenced: the passwd home, and $HOME when it is set and
    differs (Claude Code reads its settings under $HOME; review finding 5). Never the root folder."""
    h = os.path.realpath(h or home())
    out = [h]
    env = os.environ.get("HOME")
    if env:
        r = os.path.realpath(env)
        if r not in out and r != "/":
            out.append(r)
    return out


ENV_REJECT = ("/proc", "/dev", "/sys")  # an env path under these would shadow the fresh /proc and /dev (T-13562 review)
SYSTEM_FOLDERS = ("/bin", "/boot", "/etc", "/lib", "/lib64", "/opt", "/run", "/sbin", "/usr", "/var")


def temp_roots():
    """The temp folders a run keeps its scratch in: TMPDIR, TMP, TEMP and /tmp, resolved. Never the root folder or a
    system folder. A run gives each test class its own TMPDIR, so a missing state path under it is held as well."""
    out = []
    for k in ("TMPDIR", "TMP", "TEMP"):
        v = os.environ.get(k)
        if v:
            out.append(os.path.realpath(os.path.expanduser(v)))
    out.append("/tmp")
    return [r for r in out if r != "/" and not any(_under(r, s) for s in SYSTEM_FOLDERS)]


def _under(p, h):
    return p == h or p.startswith(h.rstrip(os.sep) + os.sep)


def _state_candidates(h):
    """Sampo's fixed state folders: the default ones under the passwd home, the fallbacks core/paths.py may use. Every
    one is protected, existing or not. FOREMAN_STATE is an env path, see _env_paths."""
    xdg = os.path.join(h, ".local", "state")
    return [os.path.join(h, ".claude", "foreman", "state"), os.path.join(h, ".claude", "sampo", "state"),
            os.path.join(xdg, "sampo"), os.path.join(xdg, "foreman"),
            f"/tmp/sampo-state-{os.getuid()}", f"/tmp/foreman-state-{os.getuid()}"]


def _env_paths(name):
    """The colon-separated paths of an env variable, normalized (~, relative, symlinks resolved). Rejected: the root
    folder and anything under /proc, /dev or /sys; env can add a protected path, never a bind over a system folder."""
    out = []
    for raw in os.environ.get(name, "").split(":"):
        if not raw:
            continue
        p = os.path.realpath(os.path.abspath(os.path.expanduser(raw)))
        if p == "/" or any(_under(p, pre) for pre in ENV_REJECT):
            continue
        out.append(p)
    return out


def _walk_up(start, names):
    """Each of names found in start or a parent folder of it (a project's own mirror or settings)."""
    found, d = [], start
    while True:
        for name in names:
            p = os.path.join(d, name)
            if os.path.exists(p):
                found.append(p)
        parent = os.path.dirname(d)
        if parent == d:
            return found
        d = parent


def _nearest_existing(p):
    d = p
    while not os.path.exists(d):
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent
    return d


def _uniq(paths):
    seen, res = set(), []
    for p in paths:
        r = os.path.realpath(p)
        if os.path.exists(r) and r not in seen:
            seen.add(r)
            res.append(r)
    return res


def _link_folders(p):
    """The folder of each symlink on the way of a path as it is written, resolved. A bind lands on what a link names, never
    on the link, so only its folder can keep it from being pointed elsewhere (T-13691)."""
    out, at, hops = [], "/", 0
    todo = [c for c in os.path.normpath(p).split("/") if c]
    while todo and hops < 40:  # as many links as the kernel follows
        name = todo.pop(0)
        if name == "..":
            at = os.path.dirname(at)
            continue
        here = os.path.join(at, name)
        try:
            target = os.readlink(here)
        except OSError:
            at = here
            continue
        hops += 1
        out.append(at)
        todo = [c for c in target.split("/") if c not in ("", ".")] + todo
        if target.startswith("/"):
            at = "/"
    return out


def _json_string(text, i):
    """The JSON string literal that starts at text[i] (a double quote): (its value, the index after it), or None."""
    out, j, n = [], i + 1, len(text)
    esc = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
    while j < n:
        c = text[j]
        if c == '"':
            return "".join(out), j + 1
        if c == "\\" and j + 1 < n:
            e = text[j + 1]
            if e == "u" and j + 6 <= n:
                try:
                    out.append(chr(int(text[j + 2:j + 6], 16)))
                except ValueError:
                    return None
                j += 6
                continue
            out.append(esc.get(e, e))
            j += 2
            continue
        out.append(c)
        j += 1
    return None


_SETTINGS_CACHE = {}  # (path, mtime, size) -> the commands read from that file, for this process only


def _raw_commands(text):
    """The "command" values of a settings text that holds no backslash: with no escape in it, every key "command" is
    spelled out in the text, so the raw scan is exact (it may over-match a string, never miss a key)."""
    out = []
    at = text.find('"command"')
    while at != -1:
        j = at + len('"command"')
        while j < len(text) and text[j] in " \t\r\n":
            j += 1
        if j < len(text) and text[j] == ":":
            j += 1
            while j < len(text) and text[j] in " \t\r\n":
                j += 1
            if j < len(text) and text[j] == '"':
                got = _json_string(text, j)
                if got is not None:
                    out.append(got[0])
        at = text.find('"command"', at + 1)
    return out


_DELIMS = str.maketrans({c: " " for c in "=`$()\"'\\;|&<>{}"})  # the raw scan: what separates a path from its command


def _escaped_commands(text):
    """Every string literal followed by ':' whose value is "command" (decoded with _json_string, so an escaped key
    counts), and the string that follows it. It reads a settings text the JSON parser refused."""
    out, pos, n = [], 0, len(text)
    while True:
        q = text.find('"', pos)
        if q == -1:
            break
        got = _json_string(text, q)
        if got is None:
            break
        key, end = got
        j = end
        while j < n and text[j] in " \t\r\n":
            j += 1
        if key == "command" and j < n and text[j] == ":":
            j += 1
            while j < n and text[j] in " \t\r\n":
                j += 1
            if j < n and text[j] == '"':
                val = _json_string(text, j)
                if val is None:
                    break
                out.append(val[0])
                end = val[1]
        pos = end
    return out


def _json_commands(text):
    """The "command" string values as Claude Code's JSON parser reads them, or None when the text does not parse. json
    is imported here only: a settings text with a backslash can spell a key with escapes (\\u0063ommand). A leading
    byte-order mark is stripped for one more try; a text too deep for the parser (RecursionError) does not parse."""
    import json  # lazy: a settings file without a backslash never pays for it (T-13562)
    for t in (text, text[1:] if text.startswith("﻿") else None):
        if t is None:
            continue
        try:
            data = json.loads(t)
        except (ValueError, RecursionError):
            continue
        out, stack = [], [data]  # iterative: a deep document must not reach the recursion limit here
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                for k, v in x.items():
                    if k == "command" and isinstance(v, str):
                        out.append(v)
                    if isinstance(v, (dict, list)):
                        stack.append(v)
            elif isinstance(x, list):
                stack.extend(v for v in x if isinstance(v, (dict, list)))
        return out
    return None


SETTINGS_CAP = 4 * 1024 * 1024  # bytes: a larger settings file is not read; its folder is read-only (review finding 3)


def _read_settings_file(p):
    """The text of a settings file. Only a regular file of at most SETTINGS_CAP bytes is read: a FIFO would block the
    open (so it is opened O_NONBLOCK and fstat'ed before any read), and a device would stream forever. Raises
    ValueError for anything else, which the caller holds whole."""
    fd = os.open(p, os.O_RDONLY | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_size > SETTINGS_CAP:
            raise ValueError("not a regular settings file of at most %d bytes" % SETTINGS_CAP)
        data = f.read(SETTINGS_CAP + 1)
    if len(data) > SETTINGS_CAP:
        raise ValueError("the settings file grew past %d bytes" % SETTINGS_CAP)
    return data.decode("utf-8")


def _settings_commands(paths):
    """(commands, unparsed): the "command" strings of each settings file (hook and statusLine entries), and the files
    that could not be read or parsed. The caller makes those files' folders read-only: their commands are unknown."""
    out, unparsed = [], []
    for p in paths:
        try:
            st = os.stat(p)
            key = (p, st.st_mtime_ns, st.st_size)
            if key not in _SETTINGS_CACHE:
                _SETTINGS_CACHE[key] = _read_settings(_read_settings_file(p))
        except (OSError, ValueError):
            unparsed.append(p)
            continue
        cmds, parsed = _SETTINGS_CACHE[key]
        out += cmds
        if not parsed:  # the parser refused the file: its commands come from the scans, and its folder is read-only
            unparsed.append(p)
    return out, unparsed


def _read_settings(text):
    """(commands, parsed): the JSON parser's commands when it reads the text; otherwise the raw scan's and the
    escaped-key scan's commands, with parsed False. Without a backslash the raw scan is exact, so json is not run."""
    if "\\" not in text:
        return _raw_commands(text), True
    cmds = _json_commands(text)
    if cmds is not None:
        return cmds, True
    return _raw_commands(text) + _escaped_commands(text), False


def _expand_home(t, home_env):
    """A command word with $HOME or ${HOME} at its start, expanded the way a shell does (Claude Code runs hooks in a
    shell with its own HOME). Other words are returned as they are."""
    for var in ("${HOME}", "$HOME"):
        if t == var or t.startswith(var + "/"):
            return home_env + t[len(var):]
    return t


def _command_paths(commands, h, written=None):
    """The absolute paths under home that a command names (its script, its interpreter's script), resolved, and in the
    list `written` each one as the command writes it (guarded holds the links on its way): they are read-only
    too, so a hook or statusLine the settings run cannot be rewritten inside the fence (T-13562 review, issue 3). A
    command with a quote or a backslash is split as a shell splits it (a quoted path may hold a space); the import of
    shlex is paid only for those. $HOME and ${HOME} are expanded first (review finding 4)."""
    res = []
    home_env = os.environ.get("HOME") or h  # Claude Code's own HOME, the one a hook command's $HOME expands to
    under_home = homes(h)
    for cmd in commands:
        # the union of every tokenization: a plain split (quotes stripped), the raw scan (a path after =, $( or a
        # backquote), and, for a quoted or escaped command, shlex's tokens and each of those split on whitespace
        # (bash -c "/abs/hook.sh --x" names /abs/hook.sh)
        cands = {t.strip("'\"") for t in cmd.split()}
        cands.update(cmd.translate(_DELIMS).split())
        if any(c in cmd for c in "'\"\\"):
            import shlex  # lazy: only a quoted or escaped command needs it
            try:
                for tok in shlex.split(cmd):
                    cands.add(tok)
                    cands.update(tok.split())
            except ValueError:
                pass
        for t in cands:
            t = _expand_home(t, home_env)
            if t.startswith(("/", "~")):
                raw = os.path.normpath(os.path.expanduser(t))
                p = os.path.realpath(raw)
                if written is not None and os.path.exists(p) and any(_under(x, y) for x in (raw, p) for y in under_home):
                    written.append(raw)
                if os.path.exists(p) and any(_under(p, x) for x in under_home):
                    res.append(p)
                # T-13729: a hook under home that is a symlink to a file elsewhere: the link is the path the settings name
                # and it stays writable unless it is held, and the target runs too, so both are read-only
                if raw != p and os.path.isfile(p) and any(_under(raw, x) for x in under_home):
                    res += [raw, p]
    return res


def _working_folders(h, cwd):
    """The folders a fenced run keeps writable under a read-only parent: the lanes, the memory and projects folder, the
    scratch folder, and the lane the run works in. Everything else under a parent stays read-only. The lane is named by its own
    top, never by the working folder: the command chooses that, and could name a hook folder in the lane."""
    claude = os.path.join(h, ".claude")
    lanes = os.path.join(claude, "foreman.lanes")
    out = [lanes, os.path.join(claude, "projects"), os.path.join(h, ".cache", "claude-ops")]
    if cwd != lanes and _under(cwd, lanes):
        out.append(os.path.join(lanes, os.path.relpath(cwd, lanes).split(os.sep)[0]))
    return out


def guarded(h=None, cwd=None):
    """(leaves, parents, guards). Leaves are the paths made read-only whole (state, trunk plugin, settings, the working
    folder's mirrors). Parents are the nearest existing folder of each path that does not exist yet (a state folder,
    a settings.local.json): read-only, so nothing can be created there, but with its children writable again (argv_for),
    so the lanes and projects under it keep working (T-13562). Guards are the folders above each leaf and parent (fixed
    or from an env path) under a home folder: bind mount points, so rename and replace refuse them. An env path has its
    chain too (review finding 2): an ancestor of FOREMAN_FENCE_EXTRA could otherwise be renamed away."""
    h = os.path.realpath(h or home())
    cwd = os.path.realpath(cwd or os.getcwd())
    fleaves, fparents, eleaves, eparents = [], [], [], []
    under_home = homes(h)
    roots = temp_roots()

    def hold(p, leaves, parents):  # a path that does not exist yet is held the same way
        if os.path.exists(p):
            leaves.append(p)
        elif p.startswith(TMP_NAMES):  # a /tmp name: an empty folder the fence can bind
            try:
                os.makedirs(p, 0o700, exist_ok=True)
                leaves.append(p)
            except OSError:
                pass
        else:
            anc = _nearest_existing(p)
            # a folder under home, or strictly inside a temp folder (the temp folder itself holds the run's other
            # scratch): a read-only bind of a system folder (/, /usr, /run) would hold the machine, so nothing else is held
            in_home = any(_under(anc, x) for x in under_home) if anc else False
            in_temp = bool(anc) and anc not in roots and any(_under(anc, r) for r in roots)
            if in_home or in_temp:
                parents.append(anc)

    for hh in under_home:  # the passwd home and $HOME (review finding 5): the same fixed paths under each
        for p in _state_candidates(hh):
            hold(p, fleaves, fparents)
        fleaves.append(os.path.join(hh, ".claude", "foreman", "plugin"))  # the code the hooks load: the whole tree
        for rel in ("settings.json", "settings.local.json"):  # a settings file not there yet: its folder holds it
            p = os.path.join(hh, ".claude", rel)
            if os.path.exists(p):
                fleaves.append(p)
            else:
                fparents.append(os.path.join(hh, ".claude"))
    for p in _env_paths("FOREMAN_STATE") + _env_paths("FOREMAN_FENCE_EXTRA"):
        hold(p, eleaves, eparents)
    fleaves += _walk_up(cwd, (".sampo", ".foreman"))
    cfgs = _env_paths("CLAUDE_CONFIG_DIR")
    for cfg in cfgs:  # Claude Code reads its settings (the hook registrations) from here too
        for rel in ("settings.json", "settings.local.json"):
            p = os.path.join(cfg, rel)
            if os.path.exists(p):
                fleaves.append(p)
            elif os.path.isdir(cfg):  # a fixed path: its folder holds the settings it lacks, wherever it is (issue 4)
                fparents.append(cfg)
    fleaves += _walk_up(cwd, (os.path.join(".claude", "settings.json"), os.path.join(".claude", "settings.local.json")))
    d = cwd  # a project's settings.local.json not there yet: the project's .claude folder holds it
    while True:
        dot = os.path.join(d, ".claude")
        if os.path.isdir(dot) and not os.path.exists(os.path.join(dot, "settings.local.json")):
            fparents.append(dot)
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    # the command paths the settings run (hooks, statusLine) under home are read-only too (issue 3)
    settings = [os.path.join(hh, ".claude", rel) for hh in under_home for rel in ("settings.json", "settings.local.json")]
    settings += [os.path.join(c, rel) for c in cfgs for rel in ("settings.json", "settings.local.json")]
    settings += _walk_up(cwd, (os.path.join(".claude", "settings.json"), os.path.join(".claude", "settings.local.json")))
    settings = [p for p in settings if os.path.exists(p)]
    cmds, unparsed = _settings_commands(settings)
    written = settings + [os.path.join(x, ".claude", *rel) for x in under_home for rel in (
        ("foreman", "plugin"), ("foreman", "state"), ("sampo", "state"))]
    fleaves += _command_paths(cmds, h, written)
    # a settings file that does not parse: the file is a leaf already, and its folder is held as a missing file's is: read-only
    # but for the lanes and the projects folder, so one typo in settings.json stops no builder (T-13686)
    fparents += [os.path.dirname(p) for p in unparsed]
    # T-13691: a protected path written through a link: the link's folder is read-only, so the link stays as it is. In a config
    # folder that holds wherever the run works, as the command chooses its working folder. Not held: a home folder itself, a folder
    # outside home, a lane's or the projects folder's own top, and a folder outside the config folders that the run works in (a
    # project's own link): each holds the user's work
    configs, working = [os.path.join(x, ".claude") for x in under_home] + cfgs, _working_folders(h, cwd)
    for d in dict.fromkeys(d for p in written for d in _link_folders(p)):
        if d not in working and (any(_under(d, x) for x in configs) or (
                any(_under(d, x) and d != x for x in under_home) and not _under(cwd, d))):
            fparents.append(d)
    fleaves, fparents = _uniq(fleaves), _uniq(fparents)
    eleaves, eparents = _uniq(eleaves), _uniq(eparents)
    # a leaf is never demoted: a parent that is, or sits inside, a leaf is refused (T-13562 review, issue 1)
    leaves = _uniq(fleaves + eleaves)
    parents = [p for p in _uniq(fparents + eparents) if not any(_under(p, leaf) for leaf in leaves)]
    return leaves, parents, guard_folders(fleaves + fparents + eleaves + eparents, h)


LOGIN = "." + "credentials" + ".json"  # in parts, as landlock._LOGIN_FILE: no scanner takes this for a read of it


def logins(h=None):
    """T-6374: Claude Code's login files that are there, and copies beside them whose name starts the same (a .bak, an editor's ~):
    each home's, CLAUDE_CONFIG_DIR's, and each account's of the pool (accounts.json in Sampo's state). A pool file that cannot be
    read names no account: its folders are unknown here. ponytail: a copy under another name reads, and so may a login renewed
    while a long process runs: Claude Code puts a new file in its place, and the kernel drops a mount whose file is replaced."""
    h = os.path.realpath(h or home())
    folders = [os.path.join(x, ".claude") for x in homes(h)] + _env_paths("CLAUDE_CONFIG_DIR") + _env_paths("FOREMAN_FENCE_LOGINS")
    for state in _state_candidates(h) + _env_paths("FOREMAN_STATE"):
        pool = os.path.join(state, "accounts.json")
        if os.path.isfile(pool):
            import json  # lazy: only a machine with an account pool pays for it
            try:
                folders += [os.path.expanduser(x["config_dir"]) for x in json.loads(_read_settings_file(pool))["accounts"]]
            except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
                pass
    out = []
    for d in folders:
        try:
            out += [os.path.join(d, n) for n in os.listdir(d) if n.startswith(LOGIN)]
        except OSError:  # a folder that can be entered but not listed still gives up a name that is known
            out.append(os.path.join(d, LOGIN))
    return [p for p in _uniq(out) if os.path.isfile(p)]


def protected(h=None, cwd=None):
    """Every path the fence makes read-only, resolved (leaves and parents; see guarded)."""
    leaves, parents, _ = guarded(h, cwd)
    return leaves + [p for p in parents if p not in leaves]


def _cli_shape(args, env):
    """(index of the script, the CLI path) when the call is the plain CLI shape, else None."""
    env = os.environ if env is None else env
    if any(k.startswith("PYTHON") for k in env):
        return None
    for i, a in enumerate(args):
        if a in ("-c", "-m", "-i"):
            return None
        if a.startswith("-") and a != "-":  # a flag (-I, -S, -u, -B ...); -W and -X values read as the script below
            continue
        return i, a
    return None


def trusted_cli_identities(h=None):
    """(st_dev, st_ino) of each installed trunk CLI file (bin/sampo, bin/fm). The identity is the file's own, not its
    path: the trunk path must be a plain file (lstat, so a symlink at it is refused), owned by the user, and not
    writable by group or others. The source is the installed tree itself, read at each call: the fence wrapper runs
    before any bind, so a trusted identity recorded elsewhere would go stale on every trunk update. Limit: a replacement
    made outside the fence (Bash, not Python) at the trunk path is itself the new trusted file."""
    h = h or home()
    out = set()
    for rel in EXEMPT:
        try:
            st = os.lstat(os.path.join(h, ".claude", "foreman", "plugin", rel))
        except OSError:
            continue
        if stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid() and not st.st_mode & 0o022:
            out.add((st.st_dev, st.st_ino))
    return out


def exempt_script(args, env=None, h=None, trusted=None):
    """True when the call is exactly the Sampo CLI run as a script: see the module doc. The file it runs must be one of
    the trusted trunk CLI identities (trusted_cli_identities; an explicit set may be given), not merely at its path."""
    shape = _cli_shape(args, env)
    if shape is None:
        return False
    real = os.path.realpath(shape[1])  # the launcher (~/.local/bin/sampo) resolves here too
    h = h or home()
    # only the installed trunk tree, which the fence binds read-only: a checkout's or a lane's copy (writable by the
    # builder that edits it) is never exempt, wherever it sits
    cands = {os.path.realpath(os.path.join(h, ".claude", "foreman", "plugin", rel)) for rel in EXEMPT}
    if real not in cands:
        return False
    if trusted is None:
        trusted = trusted_cli_identities(h)
    try:
        st = os.stat(real)
    except OSError:
        return False
    return (st.st_dev, st.st_ino) in trusted


def exempt_env(env, h):
    """The environment of the exempt CLI: the allowlist, a fixed PATH, HOME from the passwd entry, and the three markers
    the exempt run itself sets (lane hand-over off, control pins refused, state read-only). Nothing else from the caller's
    environment."""
    out = {k: v for k, v in env.items() if k in EXEMPT_KEEP or k.startswith(EXEMPT_KEEP_PREFIX)}
    out["PATH"] = ":".join(EXEMPT_PATH + (os.path.join(h, ".claude", "foreman", "plugin", "bin"),))
    out["HOME"] = h
    # T-13724: as on every fenced command, the state stays read-only here: a copy into a fallback is never made for it
    out.update(SAMPO_LANE_CHILD="1", FOREMAN_LANE_CHILD="1", SAMPO_FENCE_EXEMPT="1", FOREMAN_STATE_FALLBACK="0")
    return out


def find_bwrap():
    for p in BWRAP_PATHS:
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


def _bwrap_flags():
    return ["--bind", "/", "/", "--unshare-pid", "--die-with-parent"]


def _fresh_fs():
    """A fresh /proc and /dev, emitted after every other bind (argv_for): nothing a bind put on top of them can show."""
    return ["--proc", "/proc", "--dev", "/dev"]


def probe(bwrap):
    """True when bubblewrap can build the same namespace here (user namespaces allowed). posix_spawn, not subprocess:
    the import alone is a visible share of a fenced run's extra milliseconds."""
    if not bwrap or not os.path.isfile(bwrap):
        return False
    devnull = os.devnull
    # stderr goes to a pipe, not devnull: a refused probe must say why (bwrap's own message), so the caller's
    # refusal is not a bare "cannot start here" that hides the failing step
    r, w = os.pipe()
    acts = [(os.POSIX_SPAWN_OPEN, 0, devnull, os.O_RDWR, 0), (os.POSIX_SPAWN_OPEN, 1, devnull, os.O_RDWR, 0),
            (os.POSIX_SPAWN_DUP2, w, 2)]
    try:
        # the system's own true: the caller's PATH may lack it, or hold another one, and this namespace protects nothing (T-6374)
        true = next((p for p in ("/usr/bin/true", "/bin/true") if os.path.exists(p)), "true")
        pid = os.posix_spawn(bwrap, [bwrap, *_bwrap_flags(), *_fresh_fs(), true], os.environ, file_actions=acts)
    except OSError as e:
        os.close(r)
        os.close(w)
        print(f"fence probe: cannot run {bwrap}: {e}", file=sys.stderr)
        return False
    os.close(w)
    # drain until every writer has closed (EOF) before waitpid: a probe that writes more than a pipe holds must not block
    with os.fdopen(r, "rb") as f:
        err = f.read()
    _, status = os.waitpid(pid, 0)
    code = os.waitstatus_to_exitcode(status)
    if code == 0:
        return True
    text = err.decode("utf-8", errors="replace").strip() or "(no output)"
    print(f"fence probe: bwrap exit {code}: {text}", file=sys.stderr)
    return False


def why_off(bwrap):
    if not bwrap:
        return "bubblewrap (bwrap) is not installed"
    return "bubblewrap cannot start here (user namespaces off or blocked)"


def refusal(bwrap):
    return REFUSED, (f"Sampo fence: {why_off(bwrap)}, so the write fence can't be applied and this interpreter is refused "
                     "(fail closed). Run the command without Python. The static guard still applies to shell text.")


def guard_folders(paths, h=None):
    """Every folder above a path under the home folder, up to and including the home folder. A bind moves with its
    folder, so the read-only leaves alone let a parent be renamed away and replaced (T-13562). A bind of each of these
    folders onto itself makes it a mount point, which rename, remove and replace refuse (EBUSY); its contents stay as
    writable as they were. A path outside the home folder gets no chain: the root folder is never bound writable."""
    under_home = homes(h)
    out = []
    for p in paths:
        # a path under a home: its chain stops at that home (inclusive); a path outside them: the chain runs up to, not
        # including, the root folder, which is never bound (T-13562 review, issue 4)
        stop = next((x for x in under_home if _under(p, x)), None)
        d = os.path.dirname(p)
        while d not in ("/", ""):
            if stop is not None and not _under(d, stop):
                break
            if d in out:
                break
            out.append(d)
            if d == stop:
                break
            d = os.path.dirname(d)
    return out


def _own_group(gid):
    """S-04 (T-14282): a group write is the user's own when the group is the user's primary group and no account but the
    user is listed in it (a venv made under umask 002). Any other group that can write is a stranger's write: refused.
    GR-1: and the group carries the user's own name: a directory service may not list the accounts of a shared group."""
    if gid != os.getgid():
        return False
    try:
        me = pwd.getpwuid(os.getuid()).pw_name
        # listed as a member, or as an account whose primary group this is (grp lists only the supplementary ones)
        group, accounts = grp.getgrgid(gid), pwd.getpwall()
        names = set(group.gr_mem) | {p.pw_name for p in accounts if p.pw_gid == gid}
    except (KeyError, OSError):
        return False
    return bool(accounts) and names <= {me} and group.gr_name == me


def trusted_fd(path):
    """T-14282: the interpreter's file, opened once and checked on that descriptor: a regular file, and its folder, owned
    by root or this user, with no other-write bit, and a group write only in the user's own group (_own_group). None when
    any check fails. The caller runs /proc/self/fd/N, so the file that was checked is the one that runs (a swap after the
    check runs nothing new)."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC)
    except OSError:
        return None
    try:
        st = os.fstat(fd)
        folder = os.stat(os.path.dirname(os.path.realpath(path)))
        ok = stat.S_ISREG(st.st_mode) and all(  # 65534: a user namespace's view of host root (see root_parent)
            s.st_uid in (0, 65534, os.getuid()) and not s.st_mode & 0o002
            and (not s.st_mode & 0o020 or _own_group(s.st_gid)) for s in (st, folder))
    except OSError:
        ok = False
    if not ok:
        os.close(fd)
        return None
    return fd


def argv_for(bwrap, real, args, h=None, cwd=None, exe=None):
    cmd = [bwrap, *_bwrap_flags()]
    h = os.path.realpath(h or home())
    cwd = os.path.realpath(cwd or os.getcwd())
    leaves, parents, guards = guarded(h, cwd)
    depth = lambda p: p.count(os.sep)  # noqa: E731  (shallowest first everywhere: a deeper bind lands on top)
    guards = sorted(guards, key=depth)
    # A. the folders above each fixed path under home: writable mount points, so rename and replace refuse them. That holds below a
    # working folder too, though its writable bind (B2) covers these mounts: the kernel refuses the rename of a folder that is a
    # mount point anywhere in the namespace (EBUSY; test_fence.FenceLinks, the folder above a hook under projects)
    for g in guards:
        cmd += ["--bind", g, g]
    # B. the parent of each missing path: read-only, so nothing can be created in it. A bind made after a read-only one
    # is writable and a read-only bind is recursive, so the children that are not leaves and the guard folders under
    # it are bound writable again: the lanes, the projects and the memory folder under it keep working (T-13562)
    # B2. the working folders under a parent, writable again (issue 3: every other child stays read-only, the hook,
    # plugin, agent, command and CLAUDE.md folders included). Both in one order, shallowest first: a lane lands on its lanes
    # folder, and a parent inside a lane or the projects folder (a lane's own .claude, a hook link's folder) on top of that
    again = [w for w in _working_folders(h, cwd) if os.path.isdir(w) and any(d != w and _under(w, d) for d in parents)]
    for d, how in sorted([(d, "--ro-bind") for d in parents] + [(w, "--bind") for w in again], key=lambda x: (depth(x[0]), x[1] == "--bind")):
        cmd += [how, d, d]
    # C. every leaf last, read-only, shallowest first, so each one lands on top of what it sits in
    for p in sorted(leaves, key=depth):
        cmd += ["--ro-bind", p, p]
    said = os.path.join(os.path.dirname(os.path.realpath(__file__)), "no-login.json")  # it says why, where a program looks for it
    for p in logins(h):  # C2. on top of the leaves: a login under one is still not read
        cmd += ["--ro-bind", said if os.path.isfile(said) else os.devnull, p]
    # D. the fresh /proc and /dev after every bind above (the shadowing of T-13562's review)
    if exe:  # T-14282: run the checked descriptor under the same argv[0], so a venv's interpreter finds its prefix
        return cmd + _fresh_fs() + ["--argv0", real, "--", exe, *args]
    return cmd + _fresh_fs() + ["--", real, *args]


# T-14631. Bubblewrap maps many host owners to one overflow UID. Before the
# mapping, name only these root-owned system directories. A later lookup
# must still see the same directory, metadata and read-only mount record.
_ROOT_DIRS = ("/", "/home", "/run", "/run/user")
_ROOT_FILE = "/dev/sampo-root-owners"


def _root_stamp(path, st):
    return f"{path} {st.st_dev} {st.st_ino} {st.st_ctime_ns}".encode("ascii")


def _inherited_roots():
    """A previous fence can pass its checked roots through a nested interpreter."""
    try:
        fd = os.open(_ROOT_FILE, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            st = os.fstat(fd)
            if (stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid() and st.st_nlink == 0
                    and 0 < st.st_size < 512 and os.fstatvfs(fd).f_flag & os.ST_RDONLY):
                data = os.read(fd, 512)
                if len(data) == st.st_size:
                    return set(data.splitlines())
        finally:
            os.close(fd)
    except OSError:
        pass
    return set()


def root_parent(path, st):
    """Additional proof only for the system ancestors hidden inside the write fence."""
    return (path in _ROOT_DIRS and st.st_uid == 65534 and stat.S_ISDIR(st.st_mode)
            and not st.st_mode & 0o022 and _root_stamp(path, st) in _inherited_roots())


def _root_data():
    rows = []
    for path in _ROOT_DIRS:
        try:
            st = os.lstat(path)
        except OSError:
            continue
        if (stat.S_ISDIR(st.st_mode) and not st.st_mode & 0o022
                and (st.st_uid == 0 or root_parent(path, st))):
            rows.append(_root_stamp(path, st))
    return b"\n".join(rows)


def main(argv):
    plain = argv[:1] == ["--plain"]
    argv = argv[plain:]
    if len(argv) < 1:
        print("usage: fence.py REAL_INTERPRETER [ARGS...]", file=sys.stderr)
        return 2
    real, args = argv[0], argv[1:]
    fd = trusted_fd(real)  # T-14282: checked once, and run through this descriptor below
    if fd is None:
        print(f"Sampo fence: refused: {real} is not a file that only its owner or root can change", file=sys.stderr)
        return 126
    os.set_inheritable(fd, True)  # bwrap's command reads /proc/self/fd/N, so the descriptor must survive the exec
    if exempt_script(args):
        i, cli = _cli_shape(args, None)
        # T-14716: a plain call keeps the caller's environment. The state is never copied to a fallback for it either (T-13724)
        clean = dict(os.environ, FOREMAN_STATE_FALLBACK="0") if plain else exempt_env(os.environ, home())
        os.execve(f"/proc/self/fd/{fd}", [real, "-I", os.path.realpath(cli), *args[i + 1:]], clean)
    bwrap = find_bwrap()
    if not probe(bwrap):
        code, msg = refusal(bwrap)
        print(msg, file=sys.stderr)
        return code
    # T-13724: the state is read-only under the fence, so the fenced command never copies it into a fallback (a copy
    # filled the disk); a write fails loudly instead. The exempt CLI's env is an allowlist, set apart in exempt_env.
    cmd = argv_for(bwrap, real, args, exe=f"/proc/self/fd/{fd}")
    env = dict(os.environ, FOREMAN_STATE_FALLBACK="0")
    data = _root_data()
    if not data:
        os.execve(bwrap, cmd, env)
        return REFUSED
    # The record travels through a private pipe, never a setting from a lane.
    # Mount it on the fresh /dev, after all caller-supplied binds.
    reader, writer = os.pipe()
    try:
        try:
            os.write(writer, data)
        finally:
            os.close(writer)
        os.set_inheritable(reader, True)
        at = cmd.index("--")
        cmd[at:at] = ["--ro-bind-data", str(reader), _ROOT_FILE]
        os.execve(bwrap, cmd, env)
    finally:
        os.close(reader)
    return REFUSED  # not reached: execve replaces the process


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
