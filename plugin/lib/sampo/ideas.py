"""fm ideas: tool-less brainstorm children, one per lens, run in parallel (skills/brainstorm).

A Claude Code subagent can't have zero tools (an empty `tools:` list means every tool), so each lens runs as a
fresh `claude -p` session with no built-in tools and no MCP servers, in a scratch directory outside any project.
"""
import collections
import contextlib
import glob
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
from collections import Counter

from sampo import accounts  # T-6403: the pool's account for each child, and the fail-over on a usage limit
from sampo import budget
from sampo import core as c
from sampo import killsafe
from sampo import recall

LENSES = ["user value", "unspoken needs", "delight", "capability map", "approaches", "reliability", "performance",
          "security and safety", "simplicity", "bold bets", "beautiful UI and motion", "every device and surface",
          "agents of agents", "privacy and local-first", "reframe", "flip assumptions", "oblique provocation",
          "devil's idea", "worst-bugs persona"]
# T-0627/T-0628: what a lens whose name isn't enough asks for
LENS_NOTES = {
    "reframe": "restate the problem three different ways (as the user's goal, as a constraint to remove, as a question "
               "nobody asked) and give the ideas each framing opens",
    "flip assumptions": "list the assumptions the request rests on, flip each one, and give the ideas that only exist "
                        "once it's false",
    "oblique provocation": "take one past lesson or failure from the pack as a provocation and follow it somewhere "
                           "unexpected",
    "devil's idea": "propose what a rival who wanted this project to win would ship that its owner would never dare to",
    "worst-bugs persona": "be the user who hits the worst bugs: what breaks, confuses or loses work, and what would "
                          "have prevented it",
    # T-2672: exhaustive requests: one idea per cell of surfaces x actors x failure modes
    "grid": "list the request's surfaces (from the pack's surfaces line, or the project's entry points) and its actors "
            "(the user, the agent, other agents, an unattended run), cross them with failure modes (missing, wrong, "
            "slow, unsafe, unclear), and give one idea per cell that matters, naming the cell; say which cells you "
            "left empty and why",
    # T-2076: added when earlier brainstorms missed asks the user then had to make
    "blind spots": "the pack lists asks the user had to make that no earlier brainstorm predicted: for each, name the "
                   "question a brainstorm should have asked to catch it, ask that question of the whole project now, and "
                   "give the ideas it surfaces (what else in that class is still missing)",
}
# T-0605: the capability axes a complete catalogue covers; thin ones are named for the next round
AXES = ["user value", "reliability", "performance", "security", "privacy", "ui", "devices", "agents", "simplicity",
        "developer experience", "observability", "docs", "delight"]
PACK_WORDS = 2000
# T-3903: a Kalevala tower's ideas run (FOREMAN_SPEND_AS is set by its job) is capped on rounds, lenses and dollars: the
# 2026-11-08 tower fanned out 8 Sonnet lens sessions a round with no cap of its own. The dollar cap is the user's $1000
# per run (T-3903's words): a round starts only while the run's recorded spend is under it.
TOWER_ROUNDS, TOWER_LENSES, TOWER_USD = 4, 4, 1000.0
USER_WORDS_HEADING = "## The user's own words"  # the block user_voice writes (mission's pack and a plain pack both carry one)
TOWER_TAG = "kalevala"  # the FOREMAN_SPEND_AS value Kalevala's tower job sets (kalevala.FEATURE; no import: a cycle)
PR_SET_PDEATHSIG = 1  # prctl(2) option: the signal the kernel sends a child when the process that forked it dies
DIE_WITH_PARENT_ENV = "SAMPO_DIE_WITH_PARENT"  # T-5910: set in a child's env, every child it starts dies with it (_popen)
USAGE_LIMIT_WHY = "usage limit"  # T-6742: the why of a child that ended on the account's usage limit (a capped lane waits)
# T-0099: unspoken needs and delight by default (the user wanted what they can't put into words, and more creative ideas)
# T-0375: fm mission adds the UI, device, agent and privacy lenses when the project has those surfaces
# T-0364: capability map (everything a complete version has) and approaches (every way to solve it): breadth
DEFAULT_LENSES = ["user value", "unspoken needs", "delight", "capability map", "approaches", "reliability", "simplicity",
                  "bold bets"]
PROMPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(os.path.dirname(__file__)))),
                      "skills", "brainstorm", "references", "ideas-prompt.md")
# No built-in tools, no MCP servers, and no user settings (so other plugins' hooks and prompts don't bias the lens).
NO_TOOLS = ["--setting-sources", "project,local", "--tools", "", "--strict-mcp-config",
            "--mcp-config", json.dumps({"mcpServers": {}})]


WARM = 10  # T-1265: seconds the first lens runs alone, so the rest read the pack from the prompt cache it wrote


_CANARY = re.compile(r"canary:\s*(.+?)\s+found\b")


def canary_spread(text):
    """T-2686: (term, count, total) when one canary term covers over half of a catalogue's 10+ canary lines, else
    None. Such a term ('def main') shows the search ran, not that the idea's phrasing could find a built neighbour."""
    terms = [m.group(1).strip("`'\" ") for m in _CANARY.finditer(text)]
    top = Counter(terms).most_common(1)
    return (top[0][0], top[0][1], len(terms)) if len(terms) >= 10 and top[0][1] * 2 > len(terms) else None


def child_cmd(model, system, system_file=None, *, project=None, among=1, est=None):
    """The prompt goes in on stdin and a big system text in a file (system_file): packs can exceed the per-argument
    size limit. among: how many children start together, which share what the command's cap has left. est: what this one is
    expected to cost (budget.share)."""
    c.refuse_if_paused(c.launch_target(project))
    return ["claude", *READ_ONLY_FLAGS, "-p", "--model", model, *_PROMPT_OPTIONS,
            f"{budget.share(among, est):g}",  # T-0776: a hard stop at the per-command cap
            *(["--append-system-prompt-file", system_file] if system_file else ["--append-system-prompt", system])]


def _usage_envelope(so):
    """Read the complete JSON or the same result line that budget.result priced."""
    try:
        return json.loads(so)
    except (ValueError, TypeError):
        row = budget._envelope(so, prefer_result=True) if isinstance(so, str) else {}
        return row if "result" in row else {}


def _cache_tokens(so):
    """(read, written) prompt-cache tokens from a child receipt."""
    use = budget.child_use(_usage_envelope(so))
    return use["cache_read"], use["cache_write"]


def _tail(s, n):
    """The end of a child's output (claude puts its error last), on one safe line."""
    s = c.plain(" ".join((s or "").split()))
    return s if len(s) <= n else "…" + s[1 - n:]


READ_ONLY_FLAGS = ("--disable-slash-commands",)  # T-5706 round 6: no skill or slash command from any folder (an --add-dir lane's too)


_PROMPT_OPTIONS = ["--no-session-persistence", "--output-format", "json", *NO_TOOLS, "--max-budget-usd"]


def _prompt_env(argv, env):
    """T-8386: detach only child_cmd's exact tool-free launches in private scratch.
    Generic workers, sessions and any added options keep all confinement markers."""
    flags = [*READ_ONLY_FLAGS, "-p", "--model"]
    start = len(flags) + 1
    if (env.get("CLAUDE_CODE_SAFE_MODE") != "1" or len(argv) != start + len(_PROMPT_OPTIONS) + 4
            or argv[0] != "claude" or argv[1:start] != flags or argv[start + 1:-3] != _PROMPT_OPTIONS
            or argv[-2] not in ("--append-system-prompt", "--append-system-prompt-file")
            or any(not isinstance(s, str) or s.startswith("-") for s in (argv[start], argv[-3], argv[-1]))):
        return env
    child = env.copy()
    for name in (*c.BUILDER_MARKS, "FOREMAN_DRIVE_TASK"):
        child.pop(name, None)
        child.pop(name.replace("FOREMAN_", "SAMPO_", 1), None)
    return child


CLAUDE_STUB_ENV = "FOREMAN_PILOT_CLAUDE"  # pilotsig.CLAUDE_ENV: a test's stand-in for claude, one file under the state dir


def _is_claude(word):
    """Whether one argv word names the claude program: a path whose last part is `claude`, or the file FOREMAN_PILOT_CLAUDE
    names (pilotsig.claude_cmd's output, a stub of any name, compared by real path)."""
    word = str(word)
    if os.path.basename(word) == "claude":
        return True
    stub = os.environ.get(CLAUDE_STUB_ENV)
    return bool(stub) and os.path.realpath(word) == os.path.realpath(stub)


def claude_at(argv):
    """The index of the claude program in a launch argv, or None when it is not one: argv[0], or the word after an `env`
    wrapper (`env claude ...`, `/usr/bin/env -i FOO=1 claude ...`: its options and NAME=value words are skipped). Anything
    else (a shell line, a runner that merely names claude later in its words) is not found: it is not a direct launch."""
    words = [str(a) for a in argv]
    if not words:
        return None
    i = 0
    if os.path.basename(words[0]) == "env":
        i = 1
        while i < len(words) and (words[i].startswith("-") or "=" in words[i].split(os.sep)[0]):
            i += 2 if words[i] in ("-u", "--unset", "-C", "--chdir", "-S") else 1
    return i if i < len(words) and _is_claude(words[i]) else None


def harden(argv):
    """argv with READ_ONLY_FLAGS after the claude program's name when it is a claude launch (claude_at: bare, by path,
    behind `env`, or the stub claude_cmd names) and lacks them: whatever built a read-only child's argv, the launcher adds
    what keeps a lane's skills and commands out. Any other argv is returned as is."""
    argv = list(argv)
    at = claude_at(argv)
    if at is not None:
        argv[at + 1:at + 1] = [f for f in READ_ONLY_FLAGS if f not in argv]
    return argv


MEMORY_ENV = "CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD"  # T-5706 round 4: makes claude load CLAUDE.md from --add-dir


# T-5706 round 6: what Claude Code loads from the cwd and every parent of it: memory, rules, settings, skills, commands,
# agents and output styles (all under .claude), and MCP servers
MEMORY_NAMES = ("CLAUDE.md", "CLAUDE.local.md", ".claude", ".mcp.json")


def _ours(st):
    """True for a path we own that no one else can write (an lstat result, never a link)."""
    import stat
    return st.st_uid == os.getuid() and not stat.S_ISLNK(st.st_mode) and not st.st_mode & 0o022


def _unsafe_ancestor(path, st_of=os.lstat):
    """T-5706 round 6: the first folder from path up to / that someone other than us could have swapped after we checked it,
    as a path, else ''. path itself must be ours; each parent ours or root's. A folder that group or others can write
    (a sticky /tmp too), another user's, a link or one we cannot read is unsafe: fail closed. st_of is os.lstat (a test's
    stand-in for a tree it cannot own)."""
    import stat
    d, first = os.path.realpath(path), True
    while True:
        try:
            st = st_of(d)
        except OSError:
            return d
        owner_ok = st.st_uid == os.getuid()
        if not first and not owner_ok:
            from sampo import fence
            try:
                helper = fence.helper() if st.st_uid == 65534 else None
            except ImportError:  # a plugin without plugin/fence (an incomplete install, a copy): nothing vouches for the folder
                helper = None
            owner_ok = st.st_uid == 0 or (helper is not None and helper.root_parent(d, st))
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode) or not owner_ok or st.st_mode & 0o022:
            return d
        up = os.path.dirname(d)
        if up == d:
            return ""
        d, first = up, False


def _child_cache(home):
    cache = os.environ.get("XDG_CACHE_HOME", "")
    base = cache if os.path.isabs(cache) else os.path.join(home, ".cache")
    return os.path.join(os.path.realpath(base), "sampo", "children")


def safe_root():
    """T-5706 round 6: the folder fresh child folders are made in: XDG_RUNTIME_DIR when it is absolute, ours, and nothing
    from it up to / can be written by group or others or belongs to another user, else the XDG cache's sampo/children (0700)
    on the same terms. Never /tmp: anyone who can write a parent can plant a CLAUDE.md that every child under it reads, or
    swap a folder after the check. OSError when neither qualifies."""
    run, tried = os.environ.get("XDG_RUNTIME_DIR") or "", []
    root = _child_cache(os.path.expanduser("~"))
    for d in (run if os.path.isabs(run) else "", root):
        if not d:
            continue
        try:
            if d == root:
                # Check the existing chain before creating anything at a caller-supplied cache path.
                parent = d
                while not os.path.lexists(parent) and os.path.dirname(parent) != parent:
                    parent = os.path.dirname(parent)
                bad = parent if os.path.realpath(parent) != parent else _unsafe_ancestor(parent)
                if bad:
                    tried.append(bad)
                    continue
                os.makedirs(d, mode=0o700, exist_ok=True)
            bad = "" if _ours(os.lstat(d)) else d
            bad = bad or _unsafe_ancestor(d)
        except OSError:
            bad = d
        if not bad:
            return os.path.realpath(d)
        tried.append(bad)
    raise OSError(f"no folder of ours to run children in ({', '.join(tried)} can be written by someone else or is not ours)")


def config_dir_problem(env=None):
    """T-5706 round 6: CLAUDE_CONFIG_DIR when it is set and is not a folder of ours with a safe chain above it (the child
    would read its settings, hooks and credentials), else ''. Unset is the user's own ~/.claude: no problem. env: the
    environment the child will get (default: this process's)."""
    d = (env if env is not None else os.environ).get("CLAUDE_CONFIG_DIR") or ""
    if not d:
        return ""
    try:
        return d if not os.path.isabs(d) or not _ours(os.lstat(d)) or _unsafe_ancestor(d) else ""
    except OSError:
        return d


def _memory_in_chain(cwd):
    """The first CLAUDE.md, CLAUDE.local.md, .claude/ or .mcp.json in cwd or a parent of it that we did not make (not ours,
    or one others can write), as a path, else ''. Claude Code reads them from every parent of its cwd. The user's own
    ~/.claude and CLAUDE.md (theirs, mode 0644 or tighter) pass."""
    d = os.path.realpath(cwd)
    while True:
        for name in MEMORY_NAMES:
            try:
                st = os.lstat(os.path.join(d, name))
            except OSError:
                continue
            if not _ours(st):  # a link, another user's, or one others can write: anyone could have planted its text
                return os.path.join(d, name)
        up = os.path.dirname(d)
        if up == d:
            return ""
        d = up


def fresh_cwd(feature):
    """T-5706 rounds 5 and 6: a context manager for one headless run's cwd: a new 0700 folder made under safe_root, removed
    when the run ends. OSError (nothing started) when there is no safe root or the folder or a parent of it holds
    configuration we did not make."""
    import contextlib
    import shutil

    @contextlib.contextmanager
    def made():
        d = tempfile.mkdtemp(prefix=f"fm-{feature}-", dir=safe_root())
        try:
            os.chmod(d, 0o700)
            bad = _memory_in_chain(d)
            if bad:
                raise OSError(f"{bad} would load as configuration in a child's folder: refusing to start (remove it)")
            yield d
        finally:
            shutil.rmtree(d, ignore_errors=True)
    return made()


def _encoded(cwd):
    """T-6350: the name Claude Code gives a cwd's transcript folder: every character but a letter or digit made a dash
    (/run/user/1000/fm-pilot-ab_c -> -run-user-1000-fm-pilot-ab-c)."""
    return re.sub(r"[^A-Za-z0-9]", "-", cwd)


def _session_folder(cwd):
    """T-6350: the folder under the config dir's projects that holds a session's transcript for this cwd."""
    from sampo import claude
    return os.path.join(claude.config_dir(), "projects", _encoded(cwd))


def drop_transcript(scratch):
    """T-6350: the transcript folder a headless run left for its scratch cwd, removed when the run has ended and its output
    is read. A link or anything that is not a folder is left alone."""
    d = _session_folder(scratch)
    try:
        if stat.S_ISDIR(os.lstat(d).st_mode):
            shutil.rmtree(d, ignore_errors=True)
    except OSError:  # no folder: the run left none (or it is already gone)
        pass


def _pilot_prefixes():
    """T-6350: the encoded names every pilot scratch folder starts with: under each root a pilot's fresh_cwd may use."""
    roots = [_child_cache(os.path.expanduser("~"))]
    run = os.environ.get("XDG_RUNTIME_DIR") or ""
    if os.path.isabs(run):
        roots.append(run)
    return tuple(_encoded(os.path.join(os.path.realpath(r), "fm-pilot-")) for r in roots)


def prune_pilot_transcripts(max_age=86400):
    """T-6350: the pilot runs' transcript folders older than max_age (by mtime) removed: a run that is still going writes
    its folder, so a stale one belongs to a run that has ended. Only folders named for a pilot scratch cwd are touched,
    never a link. The count removed."""
    from sampo import claude
    projects = os.path.join(claude.config_dir(), "projects")
    try:
        names = os.listdir(projects)
    except OSError:
        return 0
    prefixes, now, n = _pilot_prefixes(), time.time(), 0
    for name in names:
        if not name.startswith(prefixes):
            continue
        d = os.path.join(projects, name)
        try:
            st = os.lstat(d)
        except OSError:
            continue
        if stat.S_ISDIR(st.st_mode) and now - st.st_mtime >= max_age:
            shutil.rmtree(d, ignore_errors=True)
            n += 1
    return n


# T-8173. Enumerate the transport and account fields rather than trusting entire provider prefixes.
_CHILD_KEYS = frozenset("""
    PATH HOME USER LOGNAME SHELL TERM TMPDIR TMP TEMP LANG LANGUAGE LC_ALL LC_CTYPE TZ
    CLAUDE_CONFIG_DIR CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL
    ANTHROPIC_MODEL ANTHROPIC_DEFAULT_HAIKU_MODEL ANTHROPIC_DEFAULT_SONNET_MODEL ANTHROPIC_DEFAULT_OPUS_MODEL
    HTTP_PROXY HTTPS_PROXY ALL_PROXY NO_PROXY http_proxy https_proxy all_proxy no_proxy
    SSL_CERT_FILE SSL_CERT_DIR NODE_EXTRA_CA_CERTS
""".split())
# T-8173: Sampo's own routing pins. A strict child needs them (cli reads FOREMAN_PROJECT; the verb logs by its id), so they
# are carried with the value the caller set, never dropped. Anything a caller sets after the filter (the pilot's lane,
# headless and task pins) still wins, as before. Session ids stay dropped: core says they are never a child's own.
# FOREMAN_SPEND_NIGHT (budget.NIGHT_ENV): what a strict child books for a night still counts against that night's limit.
_SAMPO_PINS = frozenset("FOREMAN_PROJECT FOREMAN_CALLS FOREMAN_VERB_ID SAMPO_VERB_ID FOREMAN_SPEND_NIGHT".split())
_DROPPED_TOLD = set()  # the names this process has said a child runs without


def _child_audit(names, dropped, enforce):
    """Keep a bounded snapshot of names only: dropped, those that really went, and drop, those the strict form would drop. What went
    is also said once in this process's log. An audit error never disables filtering."""
    if not names:
        return
    plain = lambda ks: sorted(k for k in ks if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,127}", k))[:256]  # noqa: E731
    if new := [k for k in plain(dropped) if k not in _DROPPED_TOLD] if not enforce else []:
        _DROPPED_TOLD.update(new)
        print(f"sampo: the headless claude runs without {', '.join(new[:12])}{' and others' if len(new) > 12 else ''}, which read as secrets. "
              "SAMPO_CHILD_ENV_ALLOWLIST=0 keeps them, for a project whose checks need one", file=sys.stderr)
    try:
        path = os.path.join(c.state_dir(), "child-env.json")
        row = {"mode": "enforce" if enforce else "audit", "dropped": plain(dropped), "drop": plain(names), "unnamed": len(names) - len(plain(names))}
        c.write_atomic(path, json.dumps(row) + "\n", durable=False, mode=0o600)
    except (OSError, c.LockTimeout):
        pass


def _cloud_models(env):
    """Whether the child's models come from a cloud account, by the switch in env or in the settings its claude reads: the user's own
    and the machine's. A project's settings are not asked: a lane can write them."""
    seen = [env]
    for path in (os.path.join(env.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "settings.json"),
                 "/etc/claude-code/managed-settings.json"):
        try:
            with open(path, encoding="utf-8-sig") as f:
                got = json.loads(f.read(1 << 20))
            seen.append(got["env"] if isinstance(got["env"], dict) else {})
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            continue
    return any(str(x.get(f"CLAUDE_CODE_USE_{name}") or "0").lower() not in ("0", "false") for x in seen
               for name in ("BEDROCK", "MANTLE", "VERTEX", "FOUNDRY"))


_COUNTS = frozenset("MAX MIN NUM NO COUNT LIMIT BUDGET CAP QUOTA PER TOTAL INPUT OUTPUT THINKING CONTEXT PROMPT COMPLETION".split())


def _token_count(name, value):
    """Whether a variable is a number of tokens and no token. All three must say so: a word that counts (TOKENS beside one of _COUNTS,
    or TOKEN right before a limit), no other secret word in the name, and a number as the value. A name alone is never enough
    (MAX_TOKENS=ghp_…), nor is a number (MFA_TOKEN=123456, API_TOKENS=12345678)."""
    parts = name.upper().split("_")
    counts = "TOKENS" in parts and not _COUNTS.isdisjoint(parts) or any(
        a == "TOKEN" and b in ("BUDGET", "LIMIT", "COUNT", "CAP", "MAX", "QUOTA") for a, b in zip(parts, parts[1:]))
    return bool(counts and re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,3})?[kKmM]?", str(value))
                and not c.secret_name("_".join(x for x in parts if x not in ("TOKEN", "TOKENS"))))


def _leaks(name, value, cloud):
    """T-8173: whether a headless child has no use for this variable and its value reads as a secret: a token, a key or a password by
    its name (core.secret_name), or a door to an agent that holds one. Its claude's own login and transport stay, a cloud's too
    where the models come from that cloud (_cloud_models), and so do the path of Sampo's own key file and a number of tokens
    (_token_count)."""
    from sampo import sandbox
    if name.startswith("CLAUDE_CODE_MESSAGING_"):
        return True  # the parent session's own line: its token and its socket
    if name in _CHILD_KEYS or name in ("SAMPO_SECRETS", "FOREMAN_SECRETS") or not (c.secret_name(name) or name in sandbox.AGENT_VARS):
        return False
    if _token_count(name, value):
        return False
    if name.startswith(("ANTHROPIC_", "CLAUDE_CODE_")):
        return False
    return not (cloud and name.startswith(("AWS_", "GOOGLE_", "GCLOUD_", "CLOUD_ML_", "VERTEX_", "AZURE_")))


_URL_LOGIN = re.compile(  # a login or a password inside an address: DATABASE_URL, https://TOKEN@host, ?password=
    r"[A-Z][A-Z0-9+.-]*://(?:[^/?#\s]*@|[^/?#@\s:]*:[^?#\s]*@|\S*[?&](?:password|passwd|pwd|token|secret|api_?key)=)", re.I)


def _child_filter(env, read_only=False):
    """T-8173: a headless child gets none of the parent's secrets (_leaks). SAMPO_CHILD_ENV_ALLOWLIST=1 rebuilds env in place from
    the fixed names alone; =0 leaves it as it was, for a project whose checks need a secret of the environment. The names the
    strict form would drop are written down either way. A read-only child runs no checks, so an address with a password goes too."""
    set_to = [x.get(k) for x in (env, os.environ) for k in ("SAMPO_CHILD_ENV_ALLOWLIST", "FOREMAN_CHILD_ENV_ALLOWLIST")]
    enforce = "1" in set_to
    keep = {k: v for k, v in env.items() if k in _CHILD_KEYS or k in _SAMPO_PINS}
    # Preserve restrictions only in their restrictive direction. Session, lane and task pins come from the caller.
    for k in ("SAMPO_LOCAL_ONLY", "FOREMAN_LOCAL_ONLY", "FOREMAN_NO_BACKGROUND", "SAMPO_NO_BACKGROUND",
              "SAMPO_NO_NET", "FOREMAN_NO_NET", "SAMPO_NO_LOCAL_MODELS", "FOREMAN_NO_LOCAL_MODELS",
              "PYTHONDONTWRITEBYTECODE", "CLAUDE_CODE_DISABLE_1M_CONTEXT", *c.CLAUDE_WORKER_ENV):
        if env.get(k) == "1" or (k.endswith("_NO_LOCAL_MODELS") and env.get(k)):
            keep[k] = "1"
    if enforce:
        keep["FOREMAN_CHILD_ENV_ALLOWLIST"] = "1"
        # Preserve the effective state boundary in a relocated installation. Never take
        # a state path from the proposed child environment or fall back to the real user.
        if any(os.environ.get(k) for k in ("FOREMAN_STATE", "FOREMAN_HOME")):
            keep["FOREMAN_STATE"] = c.state_dir()
    # pilotsig._env prepends the trusted library to an inherited PYTHONPATH. Never pass the inherited tail.
    lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if lib in env.get("PYTHONPATH", "").split(os.pathsep):
        keep["PYTHONPATH"] = lib
    strict = {k for k, v in env.items() if k not in keep or keep[k] != v}
    cloud = not enforce and _cloud_models(env)
    gone = strict if enforce else {
        k for k, v in env.items() if _leaks(k, v, cloud) or read_only and k not in _CHILD_KEYS and _URL_LOGIN.match(str(v))} if "0" not in set_to else set()
    _child_audit(strict, gone, enforce)
    if enforce:
        env.clear()
        env.update(keep)
    else:
        for k in gone:
            del env[k]


def sanitize_env(env, read_only=True):
    """env with what a lane or a model could use to steer a headless claude removed: the switch that loads CLAUDE.md from
    an --add-dir folder (any CLAUDE_CODE_*ADDITIONAL_DIRECTORIES* name). A read-only child also gets the switches that turn
    off CLAUDE.md loading and customizations altogether (Claude Code 2.1.330: CLAUDE_CODE_DISABLE_CLAUDE_MDS,
    CLAUDE_CODE_SAFE_MODE; a claude that does not know them ignores them)."""
    _child_filter(env, read_only)
    for k in [k for k in env if k.startswith("CLAUDE_CODE_") and "ADDITIONAL_DIRECTORIES" in k]:
        del env[k]
    if read_only:
        env["CLAUDE_CODE_DISABLE_CLAUDE_MDS"] = "1"
        env["CLAUDE_CODE_SAFE_MODE"] = "1"
    from sampo import breaker
    return breaker.child_context(env)


def child_env(read_only=True):
    """A headless child's environment: Sampo's own, with FOREMAN_NO_BACKGROUND (it starts no background reviews of its own)
    and sanitize_env. PYTHONDONTWRITEBYTECODE is set too (T-6194: a reviewer that runs Python plants no .pyc in the lane).
    OSError when CLAUDE_CONFIG_DIR names a folder that is not ours to trust (config_dir_problem)."""
    env = dict(os.environ, FOREMAN_NO_BACKGROUND="1", PYTHONDONTWRITEBYTECODE="1", **accounts.env_for())
    bad = config_dir_problem(env)
    if bad:
        raise OSError(f"CLAUDE_CONFIG_DIR {bad} can be written by someone else or is not ours: refusing to start")
    env.update(c.CLAUDE_WORKER_ENV)
    return sanitize_env(env, read_only)


def _registry(pid=""):
    return os.path.join(c.state_dir(), "children", str(pid))


PROC = "/proc"  # T-1249: tests point it at a missing folder to run the ps path macOS takes


def _ps(pid, field):
    """ps's FIELD for a live pid, where there's no /proc (macOS, BSD); FileNotFoundError when it's gone, as /proc's."""
    try:
        out = subprocess.run(["ps", "-o", f"{field}=", "-p", str(pid)], capture_output=True, text=True,
                             timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        out = ""
    if not out:
        raise FileNotFoundError(f"no process {pid}")
    return out


def _starttime(pid):
    """When the pid started: with the pid, one process ever. Clock ticks since boot (/proc/<pid>/stat field 22), or
    where there's no /proc, ps's start time with its spaces closed up (the registry line splits on them)."""
    if os.path.isdir(PROC):
        with open(f"{PROC}/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[19]
    return "".join(_ps(pid, "lstart").split())


def _cmdline(pid):
    """A live pid's arguments as bytes (/proc/<pid>/cmdline, else ps: split on spaces, enough to find a flag)."""
    if os.path.isdir(PROC):
        with open(f"{PROC}/{pid}/cmdline", "rb") as f:
            return f.read().split(b"\0")
    return os.fsencode(_ps(pid, "command")).split()  # after the name, which may hold spaces and parentheses


def _die_with_parent():
    """T-3903: a preexec for a child that dies with the process that started it (prctl PR_SET_PDEATHSIG), so a stopped
    round loop or a killed tower session leaves no lens session running with parent 1. None where prctl isn't there.
    The libc handle is loaded here, before the fork: the preexec runs in the child and only makes the one call. The
    signal follows the forking thread. T-8112: a parent that died before the call sent no signal, so the child looks at
    its parent once the call is made and ends when that is no longer the one that forked it. A call the kernel refuses
    leaves the child to the children registry (SessionStart's sweep), as on a system without prctl."""
    if not sys.platform.startswith("linux"):
        return None
    try:
        import ctypes
        prctl = ctypes.CDLL(None, use_errno=True).prctl
    except (OSError, AttributeError, ImportError):
        return None

    parent = os.getpid()

    def pre():
        prctl(PR_SET_PDEATHSIG, signal.SIGKILL)
        if os.getppid() != parent:
            os._exit(1)
    return pre


def die_mark_preexec(pre=None):
    """T-5910: the preexec for a child started from a run a wrapper marked (SAMPO_DIE_WITH_PARENT): it also gets
    PR_SET_PDEATHSIG, so it dies with this process, SIGKILL included, chained after pre (its own preexec, if any).
    Returns pre unchanged when the run is not marked or there is no prctl."""
    dwp = _die_with_parent() if c.env_get(DIE_WITH_PARENT_ENV) else None
    if dwp is None:
        return pre
    if pre is None:
        return dwp

    def both():
        pre()
        dwp()
    return both


def local_only_child(env=None):
    """A restriction imposed on either the launcher or the child survives an environment replacement."""
    return c.env_get("SAMPO_LOCAL_ONLY") == "1" or any(
        (env or {}).get(name) == "1" for name in ("SAMPO_LOCAL_ONLY", "FOREMAN_LOCAL_ONLY"))


def _local_lane_command(argv):
    """Of the callers sharing _popen, only lanes._local_code can run without a model CLI.
    Reconstruct its pinned --model command so neither a worker nor extra options can ride along."""
    from sampo import lanes
    if not isinstance(argv, (tuple, list)) or list(argv[:2]) != [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo")]:
        return False
    try:
        _, action, tid, _, model, *rest = argv[2:]
        deadline = int(rest[-1])
    except (ValueError, IndexError, TypeError):
        return False
    return list(argv[2:]) == lanes.local_argv(model, tid, deadline, resume=action == "--resume")[1:]


def _popen(argv, timeout, die_with_parent=False, **kw):
    """T-1044: a child in its own process group, so a timeout kills its grandchildren too, registered in
    state/children/<pid> (its start time, when, its timeout) so a SessionStart sweeps it if this run dies first.
    T-3903: a tower's lens child (die_with_parent) also dies with this process (_die_with_parent); every other caller
    (a fix or judge session, a plain ideas run) keeps running as before."""
    if local_only_child(kw.get("env")):
        from sampo import models
        if kw.get("shell") or kw.get("executable") is not None or not _local_lane_command(argv) or models.local_off():
            raise OSError("local-only mode requires an enabled local lane model")
        if kw.get("env") is not None:
            kw["env"] = dict(kw["env"], FOREMAN_LOCAL_ONLY="1")
    if c.env_get(DIE_WITH_PARENT_ENV):  # T-5910: a run a wrapper marked (a local builder) passes the mark on:
        die_with_parent = True          # this child dies with its parent too (env_get: mirror_env renames the name)
    pre = kw.pop("preexec", None)  # T-6237: a bound run's kernel bound (pilotsig.confine), set in the child before exec
    if pre is not None and die_with_parent:  # two preexec hooks would need one; no caller wants both, so neither is dropped
        raise ValueError("a preexec and die_with_parent can't be set together")
    pr = subprocess.Popen(argv, start_new_session=True,
                          preexec_fn=_die_with_parent() if die_with_parent else pre, **kw)
    # T-10938: a die-with-parent child also records its wrapper's pid: without PDEATHSIG (macOS) the sweep kills it once
    # that wrapper is gone, rather than only dropping its entry
    wrapper = f" {os.getpid()}" if die_with_parent else ""
    try:
        c.write_atomic(_registry(pr.pid), f"{_starttime(pr.pid)} {time.time():.0f} {timeout:.0f}{wrapper}")
    except (OSError, IndexError):  # no state folder, or ps couldn't see it: unregistered, still reaped on a timeout
        pass
    return pr


def _forget(pr):
    try:
        os.remove(_registry(pr.pid))
    except OSError:
        pass


def _reap(pr):
    """T-1044: the child's whole process group killed (never only the leader: a grandchild holding the pipes hung the
    runner and outlived it). Drain or close the readers. Keep the registration until the child has exited."""
    if pr.returncode is None:  # once it's been waited for, its pid may be another process's by now
        c.kill_group(pr)
    try:
        pr.communicate(timeout=5)
    except subprocess.TimeoutExpired:  # a grandchild that left the group (setsid) holds the pipes: not ours to wait on
        # The leader may have died while an escaped writer still holds the far end.
        # Discard only this parent's readers and keep a live child registered for the sweep.
        for stream in (pr.stdout, pr.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass
        try:
            pr.wait(timeout=1)
        except subprocess.TimeoutExpired:
            return
    _forget(pr)


def _strays(pgid, start, *, live_only=False):
    """T-1044: a dead leader's group still has a member it started: a process in the session and group the leader made
    (start_new_session: both ids are its pid), started no earlier than it. Linux never reuses a pid while a group holds
    it; only a later session leader that took the pid could make such a group, and a sweep can't tell that one apart."""
    try:
        os.killpg(pgid, 0)  # no such group (the usual case: the helper finished) costs one call, not a /proc scan (~30 ms)
    except OSError:
        return False
    if not os.path.isdir(PROC):  # T-1249: no /proc to read members' start times; a live group still holding the dead
        return True  # leader's pid as its id is the one it made (POSIX doesn't reuse a pid a group still holds)
    for d in os.listdir(PROC):
        if d.isdigit():
            try:
                with open(f"{PROC}/{d}/stat", errors="replace") as f:
                    st = f.read().rsplit(")", 1)[1].split()
            except (OSError, IndexError):
                continue
            if len(st) < 20 or (live_only and st[0] in {"Z", "X"}):
                continue  # a zombie cannot write to the checkout
            if st[2] == st[3] == str(pgid) and int(st[19]) >= int(start):
                return True
    return False


def _gone(pid):
    """T-10938: no process holds this pid now. A pid below 2 is never gone: kill(0) and kill(-n) signal groups.
    Ponytail: a zombie wrapper still counts as alive, so its child waits for a later sweep. Upgrade: check the state."""
    if pid < 2:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except (OSError, OverflowError):  # alive, and not ours to signal
        return False
    return False


ORPHAN_WAITER_AGE_S = 2 * 3600  # T-13147: a wait loop this old whose session is gone is no wait anyone reads
# Only a pure wait is killed: after a cd, an export or a source, one `until` whose tests only read, a sleep, done. An `until
# npm start; do sleep 2; done` keeps a server up, so it and a line that does anything more are left alone
_SHELL_WORD = r"(?:'[^'\n]*'|\"[^\"`$\n]*\"|[^\s;&|`$()<>'\"])+"
_READ_TEST = (r"(?:!\s+)?(?:(?:[efr]?grep|pgrep|test|kill\s+-0)\s|\[\[?\s)(?:'[^'\n]*'|\"[^\"`(\n]*\"|[^;&|`()<>'\"\n])*"
              r"(?:\s*(?:\d?>\s*/dev/null|2>&1))*")
_PURE_WAIT = c.lazy(rf"\s*(?:(?:cd\s+{_SHELL_WORD}|export\s+\w+={_SHELL_WORD}|(?:source|\.)\s+{_SHELL_WORD}(?:\s+2>\s*/dev/null)?(?:\s*\|\|\s*true)?)"
                    rf"\s*(?:;|&&|\n)\s*)*until\s+{_READ_TEST}(?:\s*(?:&&|\|\|)\s*{_READ_TEST})*\s*[;\n]\s*do\s+sleep\s+[\d.]+[smh]?"
                    r"\s*[;\n]\s*done\s*;?\s*")
_HARNESS_HEAD = c.lazy(r"\s*source\s+\S*/shell-snapshots/snapshot-\S+\.sh\s")  # how Claude Code starts a Bash call's shell
_HARNESS_CALL = c.lazy(r"(?<![\w-])'?eval'?\s+((?:'[^']*'|\\'|\"'\")+)(?=\s*(?:<\s*/dev/null)?(?:\s*&&\s*pwd\s+-P\s*>\|\s*\S+)?\s*$)")
_WAITER_SESSION = c.lazy(r"FOREMAN_SESSION_ID=([0-9a-fA-F-]{8,})")
_SHELLS = ("bash", "sh", "dash", "zsh")


def _proc_text(pid, name):
    with open(os.path.join(PROC, str(pid), name), "rb") as f:
        return f.read()


def _status(pid):
    """/proc/<pid>/status as {field: value}: Name, Uid (real, effective, saved, fs) and the rest."""
    out = {}
    for ln in _proc_text(pid, "status").decode("utf-8", "replace").splitlines():
        key, _, val = ln.partition(":")
        out[key] = val.strip()
    return out


def _session_live(sid):
    """T-13147: whether a claude process this session recorded (bus's sessions/by-pid map, the one _by_pid reads) is still
    the one that began at its start time. A missing map raises: the caller reads that as alive."""
    from sampo import bus
    d = os.path.join(c.state_dir(), "sessions", "by-pid")
    for n in os.listdir(d):
        try:
            with open(os.path.join(d, n)) as f:
                rec = json.load(f)
        except (OSError, ValueError):
            continue
        if rec.get("sid") == sid and (not rec.get("start") or bus.proc_alive(int(n), str(rec["start"]))):
            return True  # a record with no start time can't be told dead: it reads as alive
    return False


def _pure_wait(argv):
    """Whether a shell's argv runs one wait loop and nothing else (_PURE_WAIT), as typed or as Claude Code's Bash call wraps it."""
    if len(argv) != 3 or argv[1] not in ("-c", "-lc"):
        return False
    text = argv[2]
    if _HARNESS_HEAD.match(text):
        call = _HARNESS_CALL.search(text)
        text = "".join(shlex.split(call.group(1))) if call else ""
    return bool(_PURE_WAIT.fullmatch(text))


def _reapable_waiter(pid, now=None):
    """T-13147: True when pid is a harness wait loop that nothing is left to read. All of: a shell that leads its own
    process group (the group killed is its own, never a parent's); whose parent is the systemd user manager (the harness
    parent that started it ended, so it was reparented); at least ORPHAN_WAITER_AGE_S old; a command line that is one
    `until <a test that only reads>; do sleep N; done` and nothing else (_pure_wait); its cwd or a path it names under a lane (.lanes) or a .fm-scratch
    folder; and the session it names (FOREMAN_SESSION_ID in its command line, else in its environment: a session exports
    it through CLAUDE_ENV_FILE) with no live claude process. Fails closed: any field that can't be read, or no session
    id, reads as False."""
    try:
        now = time.time() if now is None else now
        with open(os.path.join(PROC, str(pid), "stat")) as f:
            fields = f.read().rsplit(")", 1)[1].split()
        ppid, pgrp, start_ticks = int(fields[1]), int(fields[2]), int(fields[19])
        if ppid <= 1 or pgrp != pid or pgrp == os.getpgrp() or _status(pid).get("Name") not in _SHELLS:
            return False  # T-13147 review: only a wait loop that leads its own group is judged: its group is what gets killed
        parent = _status(ppid)
        if parent.get("Name") != "systemd" or parent.get("Uid", "").split()[:1] != [str(os.getuid())]:
            return False
        if b"--user" not in _proc_text(ppid, "cmdline"):
            return False
        argv = [a.decode("utf-8", "replace") for a in _proc_text(pid, "cmdline").split(b"\0") if a]
        cmd = " ".join(argv)
        if not _pure_wait(argv):
            return False
        with open(os.path.join(PROC, "uptime")) as f:
            boot = now - float(f.read().split()[0])  # the wall clock the boot began at, as uptime reads it now
        if now - (boot + start_ticks / os.sysconf("SC_CLK_TCK")) < ORPHAN_WAITER_AGE_S:
            return False
        paths = [os.readlink(os.path.join(PROC, str(pid), "cwd"))] + re.findall(r"(?<!\S)(/[^\s'\"|;&<>]+)", cmd)
        if not any(".lanes" + os.sep in p + os.sep or "/.fm-scratch" in p for p in paths):
            return False
        m = _WAITER_SESSION.search(cmd) or _WAITER_SESSION.search(
            _proc_text(pid, "environ").replace(b"\0", b" ").decode("utf-8", "replace"))
        return bool(m) and not _session_live(m.group(1))
    except (OSError, ValueError, IndexError, AttributeError):  # an unreadable field: not ours to kill
        return False


def _wait_start_epoch(pid, now):
    """T-13147: the wall-clock second a live pid started, from its start ticks and the boot time now reads."""
    with open(os.path.join(PROC, "uptime")) as f:
        boot = now - float(f.read().split()[0])
    with open(os.path.join(PROC, str(pid), "stat")) as f:
        ticks = int(f.read().rsplit(")", 1)[1].split()[19])
    return boot + ticks / os.sysconf("SC_CLK_TCK")


def _reap_waiters(now=None, out=None):
    """T-13147: kill the process group of each reapable wait loop (_reapable_waiter), one record per reap appended to
    out (pid, pgid, age_s, lane, cwd, command), and one line without the last two to logs/reaped.jsonl. The start time is read before the predicate judges the pid, and again just before the
    kill: a pid reused in between is left alone. Returns the count of reaps."""
    now = time.time() if now is None else now
    n = 0
    try:
        names = os.listdir(PROC)
    except OSError:  # no process table (macOS): the ps path has no wait loops to read here
        return 0
    for name in names:
        if not name.isdigit():
            continue
        pid = int(name)
        try:
            start = _starttime(pid)
        except (OSError, ValueError, IndexError):
            continue
        if not _reapable_waiter(pid, now):
            continue
        try:
            if _starttime(pid) != start:  # reused while the predicate read it: another process, not judged
                continue
            fields = _proc_text(pid, "stat").decode().rsplit(")", 1)[1].split()
            cmd = " ".join(a.decode("utf-8", "replace") for a in _proc_text(pid, "cmdline").split(b"\0") if a)
            age = now - _wait_start_epoch(pid, now)
            cwd = os.path.realpath(os.readlink(os.path.join(PROC, str(pid), "cwd")))
            if killsafe.killpg_other(int(fields[2]), signal.SIGKILL):
                n += 1
                lane = re.search(r"\.lanes/([^/\s'\"]+)", cwd + "/ " + cmd)
                row = {"pid": pid, "pgid": int(fields[2]), "age_s": int(age), "lane": lane.group(1) if lane else ""}
                with contextlib.suppress(OSError):  # at once and for every kill, whatever project (or none) is starting
                    c.append_line(os.path.join(c.state_dir(), "logs", "reaped.jsonl"), json.dumps({"ts": c.now(), **row}), nofollow=True)
                if out is not None:
                    out.append({**row, "cwd": cwd, "command": c.cmd_for_log(cmd, 200)})
        except (OSError, ValueError, IndexError):
            continue
    return n


def sweep_orphans(max_age=1800, waiters=None):
    """T-1044: the helpers a dead run left behind, killed with their process groups: the count. An entry older than
    max_age (or its own timeout) whose pid is still the same process (its start time) running a helper (its command
    line) is killed, and so is the group of a leader that's gone while a member it started holds the group (_strays);
    T-10938: a die-with-parent child whose recorded wrapper is gone is killed at once, its start time its only check.
    A reused or foreign pid, or an empty group, only loses its entry; a fresh one is left to its run.
    T-13147: first the wait loops no session is left to read (_reapable_waiter, _reap_waiters); each reap's record is
    appended to waiters when given, and counts in the return value too."""
    n = _reap_waiters(out=waiters)
    try:
        names = os.listdir(_registry())
    except OSError:
        return n
    for name in names:
        if name.startswith("."):  # a write_atomic temp file mid-write
            continue
        path = _registry(name)
        try:
            with open(path) as f:
                start, at, timeout, *wrapper = f.read().split()
            orphan = bool(wrapper) and _gone(int(wrapper[0]))
            if not orphan and time.time() - float(at) < max(max_age, float(timeout) + 60):
                continue  # its run may still be waiting on it
            pid = int(name)
            if pid == os.getpgrp():  # this sweep runs in that group (a hook the dead helper started): killing it would end
                continue  # the sweep and the entries after it; the entry stays for a sweep from outside the group
            try:
                if orphan:  # its wrapper is gone: a helper's command line isn't what marks this child, its start time is
                    ours = _starttime(pid) == start
                else:
                    ours = b"--no-session-persistence" in _cmdline(pid) and _starttime(pid) == start
            except FileNotFoundError:  # Only our Popen registry can attest to an absent leader.
                if _strays(pid, start) and killsafe.killpg(pid, signal.SIGKILL):
                    n += 1
            else:
                if ours and killsafe.killpg_other(pid, signal.SIGKILL):
                    n += 1
        except (OSError, ValueError, IndexError):  # gone, garbled or not ours to kill: the entry goes
            pass
        try:
            os.remove(path)
        except OSError:
            pass
    return n


class ModelMismatch(ValueError):
    """The recorded answer came from a different model family."""


CHILD_USD = 0.5  # one run_children child whose cost is unknown and whose argv has no --max-budget-usd, until the ledger has a mean
_DELIBERATIONS = {"second-rival", "assume-cold-read", "ideas", "genesis-read"}


def run_child(feature, system, prompt, model, timeout, project=None, detail="", fallback=0.05, run_cap=None,
              die_with_parent=False, task=None, role=None, login_warnings=None):
    """T-0295: one tool-less child, budget-checked, run in a scratch folder and recorded: its text. ValueError when
    it can't run, fails or says nothing. T-3903: a tower's children check run_cap (its own dollars) and die with it."""
    if c.env_get("SAMPO_LOCAL_ONLY") == "1":
        raise ValueError("local-only mode forbids a Claude child")
    try:
        budget.check(feature, budget.estimate(feature, 1, fallback), run_cap=run_cap)
    except budget.BudgetError as e:
        raise ValueError(str(e))
    import contextlib
    with contextlib.ExitStack() as stack:
        try:
            est = budget.estimate(feature, 1, fallback)
            operation = stack.enter_context(budget.admit(feature, project, est, cap=budget.share(1, est)))
        except budget.BudgetError as e:
            raise ValueError(str(e))
        try:  # T-5706 round 6: a fresh private folder per child (never a shared one or /tmp) and a sanitized env
            cwd, env = stack.enter_context(fresh_cwd(feature)), child_env()
        except OSError as e:
            raise ValueError(f"the {feature} child didn't run: {e}")
        try:
            argv = budget.limited(harden(child_cmd(model, system, project=project, est=est)), operation.cap)
            pr = _popen(argv, timeout, die_with_parent=die_with_parent, cwd=cwd, text=True,
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=_prompt_env(argv, env))
        except OSError as e:
            raise ValueError(f"the {feature} child didn't run: {e} (is `claude` on PATH and logged in?)")
        try:
            so, se = pr.communicate(prompt, timeout=timeout)
        except BaseException as e:  # a timeout or ^C: the whole group goes (subprocess.run killed only the leader)
            _reap(pr)
            why = "timed out" if isinstance(e, subprocess.TimeoutExpired) else "stopped"
            budget.record(feature, None, project=project, detail=f"{detail} ({why}: cost unknown)".strip(),
                          child=budget.child_fields("", task, role, model),  # T-8635: one unpriced row, as run_children's
                          assumed=budget.assume(None, feature, fallback, argv))
            if isinstance(e, subprocess.TimeoutExpired):  # never str(e): it holds the argv, the whole system prompt
                raise ValueError(f"the {feature} child timed out after {timeout} s (is `claude` logged in?)")
            raise
        _forget(pr)
        text, usd = budget.result(so)  # booked before the caps' reservation ends
        receipt = budget.child_fields(so, task, role, model, check_model=feature in _DELIBERATIONS)
        budget.record(feature, usd, project=project, detail=detail, child=receipt, assumed=budget.assume(usd, feature, fallback, argv))
    if login_warnings is not None and (warning := budget.login_warning(so)):
        login_warnings.add(warning)
    if why := receipt.get("model_mismatch"):
        raise ModelMismatch(why)  # already charged, never return the wrong model's answer or retry here
    if pr.returncode or not (text or "").strip():
        raise ValueError(f"nothing came back (exit {pr.returncode}: {_tail(se or so, 160)})")
    return text


_GLOB_MAGIC = re.compile(r"[*?\[{]")


def _glob_reach(pattern, folder):
    """T-7730: the folder a Glob pattern searches: the pattern joined to its folder (an absolute one as is), cut at its first
    wildcard (to the folder holding a part the wildcard sits in), with its ".." resolved; "" when no folder is known."""
    if not isinstance(pattern, str) or not pattern:
        return ""
    full = pattern if os.path.isabs(pattern) else (os.path.join(folder, pattern) if folder else "")
    m = _GLOB_MAGIC.search(full)
    if m:
        head = full[:m.start()]
        full = head if head.endswith(os.sep) else os.path.dirname(head)
    return os.path.normpath(full) if full else ""


def _denial(x):
    """T-7730: one permission_denials entry as {tool, path, also?}: the file or folder it named ("" when it named none), and
    each other one it reached (a Grep's file_path beside its path, a Glob's pattern joined to its folder), so a denial is
    judged by every place it would have read."""
    if not isinstance(x, dict):
        return {"tool": "", "path": ""}
    ti = x.get("tool_input") if isinstance(x.get("tool_input"), dict) else {}
    tool = str(x.get("tool_name") or "")[:40]
    paths = [v for v in (ti.get("file_path"), ti.get("path"), ti.get("notebook_path")) if isinstance(v, str) and v]
    if tool == "Glob":
        paths.append(_glob_reach(ti.get("pattern"), ti.get("path") if isinstance(ti.get("path"), str) else ""))
    paths = list(dict.fromkeys(v for v in paths if v))[:4]
    out = {"tool": tool, "path": paths[0][:300] if paths else ""}
    if len(paths) > 1:
        out["also"] = [v[:300] for v in paths[1:]]
    if any(len(v) > 300 for v in paths):
        out["cut"] = True  # its tail is unknown, so it is never judged harmless
    return out


def _usage_row(so, usd):
    """T-5842: {usd, input, output, cache_read, cache_creation} from claude -p's json; zeros where it says nothing (an
    older claude, plain text, a timeout), usd None when it gave no cost. T-7418: denied, the tool calls the harness refused
    (permission_denials), so a reviewer whose reads were refused is known from its envelope, not its words."""
    d = _usage_envelope(so)
    use = budget.child_use(d)
    row = {"input": use["input"], "output": use["output"], "cache_read": use["cache_read"],
           "cache_creation": use["cache_write"]}
    # T-14249: output_tokens can span many turns. Only an explicit stop reason is evidence of a limit.
    reason = d.get("stop_reason") if isinstance(d, dict) else None
    if reason in ("max_tokens", "end_turn", "stop_sequence"):
        row["cut"] = reason == "max_tokens"
    try:  # T-8938: the usage total sums every response of the run; the largest single response is what an output cap cuts
        its = ((d.get("usage") or {}).get("iterations") if isinstance(d, dict) else None) or []
        row["iter_out_max"] = max((int(x.get("output_tokens") or 0) for x in its if isinstance(x, dict)), default=0)
    except (ValueError, TypeError, AttributeError):
        row["iter_out_max"] = 0
    try:
        got = d.get("permission_denials") if isinstance(d, dict) else None
        # T-7730: a list counts its entries; any other truthy value is a denial of unknown shape, counted once (never zero)
        row["denied"] = len(got) if isinstance(got, list) else int(bool(got))
        # T-7730: and what each was (the first 20, paths to 300 characters), so a denial is judged by what it would have read
        row["denials"] = [_denial(x) for x in (got if isinstance(got, list) else [])[:20]]
    except (TypeError, AttributeError):
        row["denied"], row["denials"] = 0, []
    try:
        quote = float(usd) if usd is not None and not isinstance(usd, bool) else None
    except (TypeError, ValueError, OverflowError):
        quote = None
    row["usd"] = quote if quote is not None and 0 <= quote < float("inf") else None
    return row


def run_children(jobs, timeout, feature, warm=0, cache=None, usage=None, extra_env=None, die_with_parent=False,
                 task=None, role=None, project=None, task_group=(), codex_review=False, each=CHILD_USD):
    """T-0295: [(argv, stdin, detail)] run in parallel in one scratch folder under one deadline, each recorded:
    [(text or None, error)]; both set is a partial answer (T-0959). OSError when one can't start (the started ones are
    stopped). Always a fresh private folder (T-5706 round 6: no caller names a cwd), the hardened argv and a sanitized env. warm (T-1265): the first runs alone until it
    ends or `warm` s pass, so what the jobs share is in the prompt cache for the rest; cache: a dict the prompt-cache
    tokens read and written are added to; usage (T-5842): a list that gets one _usage_row per job, in job order. each: what one
    is taken to cost until the ledger has a mean. A budget that refuses them starts none: each answers with the refusal."""
    project_owner = c.launch_target(project)
    c.refuse_if_paused(project_owner)
    if jobs and local_only_child(extra_env):
        raise OSError("local-only mode forbids model CLI children")

    def fields(output, requested=None):
        child = budget.child_fields(output, task, role, requested, check_model=requested is not None)
        if codex_review:
            child["model"] = "codex"
        if task_group and not task:
            child["task_group"] = list(task_group)  # one charge, never copied onto each participant
        return child

    import contextlib
    booked = set()  # the children whose cost is in the ledger

    def book(i, usd, text, child):
        """Child i's one row. An unknown cost stays unknown in it, and its caps count what was assumed (budget.assume)."""
        booked.add(i)
        # Codex quotes no dollars: it is paid by a plan of its own, and no cap here is in its money.
        budget.record(feature, usd, project=project, detail=text, child=child,
                      assumed=None if codex_review else budget.assume(usd, feature, each, jobs[i][0]))

    with contextlib.ExitStack() as stack:
        procs, started, held, stopped = [], False, [], []  # stopped (T-0831): each child cut short, by its reason
        if jobs and not codex_review:
            try:
                caps = [budget.argv_cap(argv) for argv, *_ in jobs]
                most = None if None in caps else sum(caps)
                operation = stack.enter_context(budget.admit(feature, project, budget.estimate(feature, len(jobs), each), cap=most))
                if most is not None and operation.cap < most:  # each its part of what the contract has left
                    jobs = [(budget.limited(argv, usd * operation.cap / most), *rest) for usd, (argv, *rest) in zip(caps, jobs)]
            except budget.BudgetError as e:
                if usage is not None:
                    usage += [_usage_row("", None) for _ in jobs]
                return [(None, str(e)) for _ in jobs]
        try:
            cwd = stack.enter_context(fresh_cwd(feature))
            if codex_review:
                from sampo import session, smith
                env = sanitize_env(dict(smith.worker_env(start=True), FOREMAN_NO_BACKGROUND="1"))
            else:
                env = child_env()
            env.update(extra_env or {})  # T-7145: a caller's per-child settings (the reviewers' output cap)
            for i, (argv, stdin, detail) in enumerate(jobs):
                if i == 1 and warm > 0:
                    try:
                        procs[0][0].wait(timeout=warm)
                    except subprocess.TimeoutExpired:
                        pass
                # A synchronous pipe write can block before communicate gets its timeout, or raise
                # BrokenPipeError on an early child exit and abort every sibling. Give each process
                # a private, already populated stdin. The child inherits its own descriptor.
                with tempfile.TemporaryFile(mode="w+", encoding="utf-8", dir=cwd) as prompt:
                    prompt.write(stdin)
                    prompt.seek(0)
                    c.refuse_if_paused(project_owner)
                    command = harden(argv)
                    pr = _popen(command, timeout, die_with_parent=die_with_parent, cwd=cwd, text=True,
                                stdin=prompt, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=_prompt_env(command, env))
                    procs.append((pr, detail))
                # Only child_cmd's model option, before any system text. Jobs can request different models.
                requested = None
                if not codex_review and feature in _DELIBERATIONS and (at := claude_at(command)) is not None:
                    pos = at + 1 + len(READ_ONLY_FLAGS)
                    if command[pos:pos + 2] == ["-p", "--model"] and len(command) > pos + 2:
                        requested = command[pos + 2]
                held.append(("--json-schema" in argv, requested))  # per job, in job order
            started, deadline, out = True, time.time() + timeout, []
            for i, ((pr, detail), (schema, requested)) in enumerate(zip(procs, held)):
                try:
                    so, se = pr.communicate(timeout=max(1, deadline - time.time()))
                    _forget(pr)
                    # T-0227: the text, and what it cost. T-6084: a child given --json-schema answers in structured_output only
                    if codex_review:
                        text, tokens = session.codex_review_result(so)
                        # Keep the existing usage and ledger paths. A stream has no dollar quote.
                        so, usd = json.dumps({"usage": tokens}), None
                    else:
                        text, usd = budget.result(so, schema=schema)
                    receipt = fields(so, requested)
                    if stop := _stop_of(so):  # T-0831: the receipt says why a child was cut short
                        receipt["stop"] = stop
                        stopped.append(stop)
                    book(i, usd, detail, receipt)
                    if usage is not None:
                        usage.append(_usage_row(so, usd))
                    if cache is not None:
                        read, written = _cache_tokens(so)
                        cache["read"], cache["written"] = cache.get("read", 0) + read, cache.get("written", 0) + written
                    limited = not codex_review and accounts.usage_limited(so, se, pr.returncode)
                    if limited and env.get("CLAUDE_CONFIG_DIR"):
                        try:
                            accounts.fail_over_dir(env["CLAUDE_CONFIG_DIR"])  # T-6403: its account is out; the next start picks another
                        except (TimeoutError, OSError):  # the pool lock is busy or the state folder is full: this child's verdict is kept, the next start re-reads the pool
                            pass
                    if why := receipt.get("model_mismatch"):
                        out.append((None, why))  # unlike a partial answer, the text must never reach the round
                        continue
                    why = (f"codex reviewer exited {pr.returncode} without a usable complete turn" if codex_review else
                           f"{USAGE_LIMIT_WHY}: exit {pr.returncode}: {_tail(se or so, 200)}" if limited else  # T-6742
                           f"exit {pr.returncode}: {_tail(se or so, 200)}")
                    # T-0959: text and an error is a partial answer (it printed, then failed): kept, flagged
                    out.append((text, None) if pr.returncode == 0 and text.strip() else
                               (text, why) if text.strip() else (None, why))  # both set: partial
                except subprocess.TimeoutExpired:
                    _reap(pr)
                    stopped.append("timeout")  # T-0831
                    book(i, None, f"{detail} (timed out: cost unknown)" if detail else "timed out: cost unknown",
                         dict(fields(""), stop="timeout"))
                    if usage is not None:
                        usage.append(_usage_row("", None))
                    out.append((None, f"timed out after {timeout}s"))
        except BaseException as e:  # T-1044: a child that can't start, or ^C: every group still running goes (each has
            for pr, _ in procs:  # its own session, so the terminal's ^C no longer reaches them)
                if pr.returncode is None:
                    _reap(pr)
            for i, (_, detail) in enumerate(procs):
                if i not in booked:  # it ran and nobody will read its result line
                    with contextlib.suppress(OSError):
                        book(i, None, f"{detail} (stopped: cost unknown)".strip(), dict(fields(""), stop="stopped"))
            if isinstance(e, OSError) and not started:
                name = "codex" if codex_review else "claude"
                raise OSError(f"can't start {name}: {e} (is it on PATH and logged in?)")
            raise
    if stopped:  # T-0831: one line counting the children cut short, of all the children this batch ran
        kinds = ", ".join(f"{k} {stopped.count(k)}" for k in dict.fromkeys(stopped))
        print(f"sampo: {feature}: {len(stopped)} of {len(jobs)} children stopped short ({kinds}); a timed-out child's "
              f"answer is lost, the others keep what they printed", file=sys.stderr)
    return out


def _stop_of(so):
    """T-0831: why a `claude -p --output-format json` child stopped short, from its result's subtype: max budget,
    max turns or another error; None when it ended normally or the output is not that envelope."""
    for line in reversed((so or "").strip().splitlines()):
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict) and "subtype" in data:
            sub = str(data["subtype"] or "")
            return {"error_max_budget_usd": "max budget", "error_max_turns": "max turns"}.get(
                sub, "error" if sub.startswith("error") else None)
    return None


def system_text(system, pack):
    """T-1265: the brainstorm prompt and the pack, the system text every lens of a round shares, so Claude Code's
    cached system prompt carries the pack once (T-0267 put it first in each message, where no sibling could reuse it)."""
    return f"{system}\n\nContext pack:\n{pack}"


def lens_prompt(lens):
    """The message: the lens alone, after the shared system text."""
    note = f" — {LENS_NOTES[lens]}" if lens in LENS_NOTES else ""
    return f"Lens: {lens}{note}\n\nReturn 10-15 ideas in the required format, at least 3 of them wild."


# T-14005: added to a lens's prompt when its first answer had no idea line in the required format
FORMAT_AGAIN = ("\n\nYour last reply had no ideas in the required format. Reply again in that format only: one idea per "
                "bullet, its title in **bold**, the fields after an em dash, and no preamble.")


def user_voice(p, n=20):
    """The user's own recent words for the pack: their captured requests and their corrections (T-0099). What they
    keep asking for, and push back on, is where the unspoken needs are."""
    asks = [b for b in c.load_briefs(p) if b.meta.get("source") == "user"]
    asks.sort(key=lambda b: b.meta.get("created") or "")
    lines = [f"- asked: {c.fit(c.plain(b.section('Raw request').strip().lstrip('> ') or b.title), 200)}"
             for b in asks[-n:]]
    lines += [f"- pushed back: {c.fit(c.plain((e.get('data') or {}).get('text', '')), 200)}"
              for e in c.ledger_tail(p, 3000, kinds=("correction",)) if e.get("event") == "correction"][-n // 2:]
    t = taste(p, n // 4, rates=False)  # T-0112: what they turned down, and why, and how they steered work in flight
    lines += [f"- dropped: {d['title']} — {d['why']}" for d in t["dropped"] if d["why"]]
    lines += [f"- steered: {s}" for s in t["steered"]]
    seen, once = set(), []  # T-1549: each quote once, however many tasks or corrections repeat it
    for line in lines:
        key = " ".join(re.findall(r"\w+", line.split(": ", 1)[-1].lower()))
        if key and key not in seen:
            seen.add(key)
            once.append(line)
    lines = once
    return (f"\n\n{USER_WORDS_HEADING} (data; recent requests, corrections, drops and steers — infer what they'd want "
            "next)\n" + "\n".join(lines)) if lines else ""


HOUSEKEEPING = re.compile(r"(?i)\s*(folded into|done in|fixed (inline )?in|duplicate|merged into|superseded|covered by)\b")


def taste(p, n=8, ledger=None, rates=True):
    """T-0112: what the user's choices say about their taste: their requests that were finished (kept), work dropped
    and the reason given, and their steers and corrections, newest last (briefs, archive included, and the ledger)."""
    briefs = sorted(c.load_briefs(p, include_archive=True), key=lambda b: b.meta.get("created") or "")
    fit = lambda s, w: c.fit(c.plain(str(s or "")).strip(), w)

    def why(b):
        return next((fit(ln.split("dropped:", 1)[1], 160) for ln in reversed(b.section("Log").splitlines())
                     if "dropped:" in ln), "")
    ledger = _ledger(p, ledger)
    notes = [str((e.get("data") or {}).get("text") or "") for e in ledger if e.get("event") == "note"]
    return {"kept": [{"id": b.id, "type": b.type, "title": fit(b.title, 90)} for b in briefs
                     if b.status == "done" and b.meta.get("source") == "user"][-n:],
            "dropped": [{"id": b.id, "title": fit(b.title, 90), "why": why(b)} for b in briefs if b.status == "dropped"
                        and not HOUSEKEEPING.match(why(b))][-n:],  # merged or done elsewhere says nothing of taste
            "steered": [fit(t[len("steer:"):], 200) for t in notes if t.startswith("steer:")][-n:],
            "corrected": [fit((e.get("data") or {}).get("text"), 200) for e in ledger if e.get("event") == "correction"][-n:],
            "lenses": lens_rates(p, briefs) if rates else {}}


def lens_rates(p, briefs):
    """T-0607: per brainstorm lens, how many of its ideas became tasks that were built, dropped or are still open — an
    idea matches a brief whose title holds most of its words."""
    rates, briefs, having = {}, list(briefs), {}
    for i, b in enumerate(briefs):  # T-0829: word -> the briefs whose title has it, so an idea is not read against every title
        for word in _words(b.title):
            having.setdefault(word, []).append(i)
    for path in glob.glob(os.path.join(p.dir, "research", "brainstorm-*", "ideas.json")):
        try:
            with open(path, encoding="utf-8") as f:
                lenses = json.load(f).get("lenses") or {}
        except (OSError, ValueError):
            continue
        for lens, titles in lenses.items():
            r = rates.setdefault(lens, {"ideas": 0, "built": 0, "dropped": 0, "open": 0})
            for t in titles:
                r["ideas"] += 1
                w = _words(t)
                shared = collections.Counter(i for word in w for i in having.get(word, ()))
                first = min((i for i, n in shared.items() if n / len(w) >= 0.6), default=None)
                if first is not None:
                    b = briefs[first]
                    r["built" if b.status == "done" else "dropped" if b.status == "dropped" else "open"] += 1
    return rates


LENS_MIN = 40  # T-0829: past ideas a lens needs before its rate says anything
LENS_DRY = 1 / 3  # under this share of the default lenses' median rate a lens has gone dry


def scaled_lenses(p, lenses, rates=None):
    """T-0829: the default lenses of a run by what their past ideas became (lens_rates): (the lenses to run, best rate of
    ideas built or still open first, so a run capped at a few lenses keeps the best; the dry ones left out, each with its
    figures). A dry lens is left out only when the newest brainstorm ran it, so it is tried again every second run, and
    at least two in three lenses stay. A lens with under LENS_MIN past ideas ranks at the median. No history: unchanged."""
    if rates is None:
        rates = lens_rates(p, c.load_briefs(p, include_archive=True))
    share = {x: (r["built"] + r["open"]) / r["ideas"] for x in lenses if (r := rates.get(x)) and r["ideas"] >= LENS_MIN}
    if not share:
        return list(lenses), []
    middle = sorted(share.values())[len(share) // 2]
    order = sorted(lenses, key=lambda x: -share.get(x, middle))
    past = _brainstorms(p)
    last = (past[-1][1].get("lenses") or {}) if past else {}
    dry = [x for x in reversed(order) if x in share and share[x] < middle * LENS_DRY and x in last][:len(lenses) // 3]
    return [x for x in order if x not in dry], [
        f"{x} ({rates[x]['built'] + rates[x]['open']} of {rates[x]['ideas']} past ideas built or open)" for x in dry]


def _content(title):
    return {w[:5] for w in _WORD.findall(str(title).lower()) if w not in recall._STOP}


def _brainstorms(p):
    """T-2076: every saved brainstorm's ideas.json as (created, data), oldest first; one without a date sorts first."""
    out = []
    for path in glob.glob(os.path.join(p.dir, "research", "brainstorm-*", "ideas.json")):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            out.append((str(data.get("created") or ""), data))
    return sorted(out, key=lambda x: x[0])


def misses(p, n=8):
    """T-2076: the asks the user had to make that no brainstorm predicted, newest last, as (id, title): a request they
    captured after the first brainstorm whose words no earlier idea title shares half of (at least two). Each is a
    question the brainstorms never asked; learned from the data, so no list of areas goes stale."""
    runs = _brainstorms(p)
    if not runs:
        return []
    index, made = {}, []  # content word -> idea numbers; idea number -> its brainstorm's date
    for created, data in runs:
        for titles in (data.get("lenses") or {}).values():
            for t in titles if isinstance(titles, list) else ():
                for w in _content(t):
                    index.setdefault(w, []).append(len(made))
                made.append(created)
    out = []
    for b in sorted(c.load_briefs(p, include_archive=True), key=lambda b: str(b.meta.get("created") or "")):
        when, words = str(b.meta.get("created") or ""), _content(b.title)
        if b.meta.get("source") != "user" or when <= runs[0][0] or not words:
            continue
        hits = Counter(i for w in words for i in index.get(w, ()) if made[i] < when)
        if max(hits.values(), default=0) < max(min(2, len(words)), (len(words) + 1) // 2):
            out.append((b.id, c.fit(c.plain(b.title).strip(), 120)))
    return out[-n:]


def questions(p, n=8):
    """T-2076: the questions earlier brainstorms said the next one should ask, newest last, each once."""
    seen = {}
    for _, data in _brainstorms(p):
        for q in data.get("questions") or []:
            q = c.fit(c.plain(str(q)).strip(), 200)
            seen.pop(q.lower(), None)
            if q:
                seen[q.lower()] = q
    return list(seen.values())[-n:]


# T-0439: a no the user keeps steering with becomes a veto to propose; their other steers and finished requests say
# which option they'd pick
TASTE_REPEATS = 3
_NO = re.compile(r"(?i)\b(?:no|not|never|don['’]?t|do not|stop|avoid|without)\b")
_STEER_STOP = {"keep", "prefer", "instead", "rather", "should", "shouldn", "want", "avoid", "never", "don", "not",
               "stop", "more", "less", "only", "please", "let", "lets", "like", "better", "steer"}


def _key_words(text):
    return list(dict.fromkeys(w for w in re.findall(r"[a-z0-9]{3,}", (text or "").lower())
                              if w not in c._VETO_STOP and w not in _STEER_STOP))


_TYPES = (("safety", "force|delete|secret|push|destroy|rm|reset"), ("scope", "only|also|outside|just|scope"),
          ("style", "format|name|naming|comment|lint|style|camelcase|snake"))


def classify(text):
    """T-1063: what a steer's shape words are about: safety, scope, style, else a wrong approach (whole words, no model)."""
    return next((k for k, rx in _TYPES if re.search(rf"(?i)\b(?:{rx})s?\b", text or "")), "wrong approach")


# a word the steer names as a command: anchored to the command, not to prose that says the word
_TOKENS = {"push": r"\bgit\s+(?:-\S+\s+)*push\b", "commit": r"\bgit\s+(?:-\S+\s+)*commit\b",
           "reset": r"\bgit\s+(?:-\S+\s+)*reset\b", "rebase": r"\bgit\s+(?:-\S+\s+)*rebase\b",
           "force": r"(?:\s--force(?:-with-lease)?\b|\s-f\b)", "rm": r"(?:^|[;&|]\s*)rm\b"}


def _pattern(words):
    return "(?i)^" + "".join(rf"(?=[\s\S]*{_TOKENS.get(x) or rf'(?<![\w-]){re.escape(x)}\b'})" for x in words)


def compile_rule(p, x, block=False):
    """T-1063: the rule a proposal compiles to: a warn on bash (a block only on the user's --block); two shape words at
    least, so one common word never makes a rule."""
    if len(x["words"]) < 2:
        raise ValueError(f"'{' '.join(x['words'])}' is one word: too loose to compile; fm taste adopt makes a veto instead")
    return c.add_rule(p, _pattern(x["words"]), "bash", "block" if block else "warn", f"{x['type']} steer: {x['said']}")


def _stem(w):
    # ponytail: -s/-es/-ing/-ed only ("mocks", "mocking" → "mock", "branches" → "branch"); a real stemmer if clusters miss
    s = re.sub(r"(?:ing|ed|(?:(?<=ss)|(?<=[xz])|(?<=[cs]h))es|(?<![su])s)$", "", w)
    return s if len(s) >= 3 else w


def _covered(p):
    """Stemmed word sets a recorded veto or a declined proposal covers (T-1042: steer words are kept unstemmed, a
    correction cluster's stemmed, so both sides compare as stems)."""
    return [{_stem(w) for w in ws} for ws in [v["words"] for v in c.vetoes(p)] + (c.read_meta(p).get("taste_declined") or [])]


def _ledger(p, ledger):
    return c.ledger_tail(p, 3000) if ledger is None else ledger


def proposals(p, ledger=None):
    """[{words, count, said}]: key words shared by TASTE_REPEATS or more steers that say no, as vetoes to propose; none
    a recorded veto or a declined proposal already covers (its words a subset of the shape)."""
    notes = [str((e.get("data") or {}).get("text") or "") for e in _ledger(p, ledger) if e.get("event") == "note"]
    sets = [(s, _key_words(s)) for s in (t[len("steer:"):].strip() for t in notes if t.startswith("steer:")) if _NO.search(s)]
    covered = _covered(p)
    out, seen = [], set()
    for w in dict.fromkeys(x for _, ws in sets for x in ws):
        group = [(s, ws) for s, ws in sets if w in ws]
        shape = [x for x in group[-1][1] if all(x in ws for _, ws in group)][:3]
        standing = any(c.STANDING_STEER.search(x) for x, _ in group)  # T-0601: said as a rule, once is enough
        if (len(group) < TASTE_REPEATS and not standing) or tuple(sorted(shape)) in seen \
                or any(h <= {_stem(x) for x in shape} for h in covered) \
                or any(r["pattern"] == _pattern(shape) for r in c.rules(p)):  # T-1063: compiled already
            continue
        seen.add(tuple(sorted(shape)))
        said = c.fit(c.plain(group[-1][0]), 160)
        out.append({"words": shape, "count": len(group), "said": said, "type": classify(" ".join(shape))})
    return out


CORRECTION_REPEATS = 2
_CORRECTION_STOP = {"nope", "wrong", "said", "meant", "why", "did", "what", "didn", "doesn", "wasn", "isn", "don", "won",
                    "can", "already", "think", "would", "because"}  # how a correction is said, not what it's about


def correction_clusters(p, ledger=None):
    """T-1042: [{words, count, said, suggest}]: key words (stemmed) shared by CORRECTION_REPEATS or more of the user's
    corrections, each one the user rarely says otherwise (in at most a tenth of their prompts), with a ready fm rule
    add line; none a recorded veto, a rule or a declined proposal already covers."""
    ledger = _ledger(p, ledger)
    stems = lambda t: list(dict.fromkeys(s for s in (_stem(w) for w in _key_words(t) if w not in _CORRECTION_STOP)
                                         if s not in c._VETO_STOP))
    sets = [(t, stems(t)) for t in (str((e.get("data") or {}).get("text") or "") for e in ledger
                                     if e.get("event") == "correction")]
    prompts = [stems(str((e.get("data") or {}).get("text") or "")) for e in ledger if e.get("event") == "prompt"]
    df, covered = Counter(x for ps in prompts for x in ps), _covered(p)
    out, seen = [], set()
    for w in dict.fromkeys(x for _, ws in sets for x in ws):
        group = [(s, ws) for s, ws in sets if w in ws]
        shape = [x for x in group[-1][1] if all(x in ws for _, ws in group)
                 and df[x] <= max(len(group), len(prompts) // 10)][:3]  # a word they say all the time ties nothing
        if len(group) < CORRECTION_REPEATS or not shape or tuple(sorted(shape)) in seen \
                or any(h <= set(shape) for h in covered) \
                or any(c.rule_hits(p, on, " ".join(shape)) for on in ("bash", "path")):
            continue
        seen.add(tuple(sorted(shape)))
        said = c.fit(c.plain(group[-1][0]), 160)
        pattern = "(?i)^" + "".join(rf"(?=[\s\S]*\b{re.escape(x)})" for x in shape)  # as fm rule add --from-veto
        out.append({"words": shape, "count": len(group), "said": said, "type": classify(" ".join(shape)),
                    "suggest": f"fm rule add {shlex.quote(pattern)} --warn --why {shlex.quote(c.redact(said))}"})  # T-6074: redacted, then quoted
    return out


def norm_ask(q):
    return re.sub(r"[\W_]+", " ", q.lower()).strip()


def ask_key(q, options):
    return norm_ask(q) + "|" + "|".join(sorted(norm_ask(o) for o in options or []))


def precedent(p, q, options=None):
    """T-1064: (answer, n) when at least 2 earlier user answers (--answer is the user's alone: the guard) to this ask
    (same normalized question and options) agree and none differ, the answer is one of the options, and the proxy's
    own record is good; else None. The record: two overruled proxies, or over 20% once 3 exist, stops it."""
    key, answers, proxied, overruled = ask_key(q, options), [], 0, 0
    if not norm_ask(q):
        return None
    kinds = ("ask_answered", "proxy_answer", "proxy_overruled")
    for e in c.ledger_events(p, kinds, since=c.iso(time.time() - 180 * 86400)):
        d = e.get("data") or {}
        if e.get("event") == "ask_answered" and d.get("q") == key:
            answers.append(d.get("a"))
        proxied += e.get("event") == "proxy_answer"
        overruled += e.get("event") == "proxy_overruled"
    if len(answers) < 2 or len(set(answers)) != 1 or (options and answers[0] not in options):
        return None
    if overruled >= 2 or (proxied >= 3 and overruled / proxied > 0.2):
        return None
    return answers[0], len(answers)


def taste_default(p, options):
    """(option, why): the option the user's record favours — none a recorded veto covers (unless every one is), then the
    most key words shared with their finished requests and their steers that aren't a no; a tie keeps the caller's order."""
    vetoed = {o: c.veto_hits(p, o) for o in options}
    free = [o for o in options if not vetoed[o]] or list(options)
    t = taste(p, 50, rates=False)
    liked = {w for s in [k["title"] for k in t["kept"]] + [s for s in t["steered"] if not _NO.search(s)]
             for w in _key_words(s)}
    best = max(free, key=lambda o: sum(w in liked for w in _key_words(o)))
    why = ["avoids the veto " + "; ".join(f"\"{vetoed[o][0]['said']}\"" for o in options if o not in free)] \
        if len(free) < len(options) else [f"every option hits a veto (\"{vetoed[options[0]][0]['said']}\"): the "
                                          f"least bad by your record"] if options and all(vetoed.values()) else []
    hits = [w for w in _key_words(best) if w in liked]
    why += [f"like your steers and finished requests ({', '.join(hits)})"] if hits else []
    return best, ("taste record: " + "; ".join(why)) if why else "no signal in your taste record: the first option"


OVERWRITE_DAYS = 14


def overwrites(p, days=90):
    """T-0655: [(file, agent task, user's commit subject, sha)]: a commit without a Foreman-Task trailer (the user's)
    that changed a file an agent commit changed within OVERWRITE_DAYS before — taste learned from the rework."""
    r = c._git(p.root, "log", f"--since={days}.days", "--no-renames", "-z", "--format=%x01%H%x09%ct%x09%B", "--name-only",
               timeout=60, proc=True)
    # a repo with no commit yet has no log (git's exit 128 says so); any other failure is unreadable
    raw = r.stdout if r.returncode == 0 else "" if "does not have any commits" in r.stderr else None
    log = c.git_log_names(raw)
    if log is None:  # unreadable: refuse, or the caller would print "no rework" for a log it never read
        raise c.PolicyError("taste: git could not list the commits for the rework check. Retry.")
    last, out = {}, []
    for header, names in reversed(log):
        sha, _, rest = header.partition("\t")
        ts, _, body = rest.partition("\t")
        task = (c.task_trailers(body) or [None])[0]
        for f in names:
            if task:
                last[f] = (task, int(ts or 0))
            elif f in last and int(ts or 0) - last[f][1] <= OVERWRITE_DAYS * 86400:
                out.append((f, last.pop(f)[0], c.fit(c.plain(body.strip().splitlines()[0] if body.strip() else ""), 100),
                            sha[:10]))
    return out


def cmd_taste(args):
    from sampo import cli
    p = cli.resolve(args)
    if getattr(args, "overwrites", False):
        rows = overwrites(p)
        return cli.out(args, {"overwrites": [{"file": f, "task": t, "subject": s, "sha": h} for f, t, s, h in rows]},
                         ("Your rework of an agent's change (taste to learn from):\n" + "\n".join(
                             f"  {f} after {t}: {s} ({h})" for f, t, s, h in rows[-args.n * 2:])) if rows else
                         "No commit of yours reworked an agent's file within two weeks of it.")
    ledger = c.ledger_tail(p, 3000)
    props, corr = proposals(p, ledger), correction_clusters(p, ledger)
    if args.action:  # the user's one yes (or no), asked through AskUserQuestion: vetoes only add caution
        # T-1042: a bare adopt or decline takes the steer proposals; a correction cluster only by its N (numbered on)
        pick = props if args.which is None else (props + corr)[args.which - 1:args.which] if args.which > 0 else []
        if args.action == "compile" and not args.which:  # T-1063: one rule, named; never every proposal at once
            raise cli.UsageError("fm taste compile N: name the proposal (fm taste lists them)")
        if args.block and (args.action != "compile" or any("suggest" in x for x in pick)):
            raise cli.UsageError("--block is for fm taste compile N on a steer proposal; a correction compiles to a warn")
        if not pick:
            raise cli.UsageError(f"no proposal {args.which or ''} to {args.action}; fm taste lists them".replace("  ", " ")
                                   + (" (a correction is taken by its number)" if corr and args.which is None else ""))
        if args.action == "compile":  # T-1063: the steer's type decides the rule; the proposal is then covered by it
            try:
                compile_rule(p, pick[0], args.block)
            except ValueError as e:
                raise cli.UsageError(str(e))
            n = len(c.rules(p))
            kind = "block" if args.block else "warn"
            done = f"{kind} rule {n} added (fm rule rm {n} is yours to run)"
        elif args.action == "adopt":
            for x in pick:
                how = "corrected" if "suggest" in x else "steered"
                c.add_veto(p, f"{x['said']} ({how} {x['count']} times)", words=x["words"])
        else:
            with c.lock(p.dir):
                meta = c.read_meta(p)
                meta["taste_declined"] = ((meta.get("taste_declined") or []) + [x["words"] for x in pick])[-c.VETOES_KEEP:]
                c.write_meta(p, meta)
        c.log_event(p, "steer_compiled" if args.action == "compile" else f"taste_{args.action}",
                    data={"words": [x["words"] for x in pick]}, session=c.session_id())
        return cli.out(args, {"action": args.action, "proposals": pick},
                         done if args.action == "compile" else f"{'Adopted' if args.action == 'adopt' else 'Declined'}: "
                         + "; ".join(f"never {' '.join(x['words'])}" for x in pick) + ".")
    t = dict(taste(p, args.n, ledger), proposed=props, corrections=corr)
    lines = ["Kept (your requests, finished): " + ("; ".join(f"{k['id']} {k['title']}" for k in t["kept"]) or "none yet")]
    for head, rows in (("Dropped", [f"{d['id']} {d['title']}" + (f" — {d['why']}" if d["why"] else "") for d in t["dropped"]]),
                       ("Steered", t["steered"]), ("Corrected", t["corrected"])):
        lines += [f"{head}:"] + [f"  {r}" for r in rows] if rows else []
    if t["lenses"]:  # T-0607: which lenses' ideas the user keeps
        lines += ["Brainstorm lenses (ideas that became tasks):"] + [
            f"  {k}: {r['built']}/{r['ideas']} built, {r['dropped']} dropped, {r['open']} open"
            for k, r in sorted(t["lenses"].items(), key=lambda kv: -kv[1]["built"] / max(kv[1]["ideas"], 1))]
    if props:
        lines += ["Proposed vetoes (a no you keep steering with):"]
        lines += [f"  {i}. never {' '.join(x['words'])} — steered {x['count']} times, last: {x['said']}"
                  for i, x in enumerate(props, 1)]
        lines += [c.ask_or_decide(p, "Ask the user once (one AskUserQuestion, adopt first): ",
                                  "Decide once, no question (adopt first): ")
                  + "yes → fm taste adopt (all) or fm taste adopt N; no → fm taste decline N."]
    if corr:  # T-1042
        lines += ["Corrections met twice (a rule to propose):"]
        lines += [f"  {i}. {' '.join(x['words'])} — corrected {x['count']} times, last: {x['said']}\n     {x['suggest']}"
                  for i, x in enumerate(corr, len(props) + 1)]
        lines += [c.ask_or_decide(p, "Ask the user once (one AskUserQuestion, the rule first): ",
                                  "Decide once, no question (the rule first): ")
                  + "yes → run its fm rule add line; no → fm taste decline N."]
    cli.out(args, t, "\n".join(lines))


# T-7078: numbered replies share the bullet format. Unmarked bold text needs
# the idea's em dash too, so a heading or a next question alone cannot pass.
_IDEA = r"(?m)^[ \t]*(?:(?:[-*]|\d+[.)])[ \t]*|(?=\*\*[^*\n]+\*\*[ \t]+—))\*\*(.+?)\*\*"
_TITLE = re.compile(_IDEA)
_CATEGORY = re.compile(_IDEA + r".*?category:?[ \t]*([\w][\w &/-]{0,30})[ \t]*$")
_QUESTION = re.compile(r"(?mi)^[\s*_>-]*Next question[*_]*:[*_]*\s*(.+?)\s*$")  # T-2076: one for the next brainstorm
NEAR = re.compile(r" — near T-\d+ \(done\).*$")
_WORD = re.compile(r"[a-z0-9]{3,}")


def _words(title):
    return {w[:5] for w in _WORD.findall(title.lower())}


IDEA_SECTIONS = re.compile(r"(?m)^## (?:Round \d+|Deepened: .*|Cross-bred)\s*$")


def seen_titles(text):
    """T-1056: the idea titles of an ideas.md, read only from its idea sections (Round, Deepened, Cross-bred): the
    per-lens, coverage and kill bullets below them are tallies, not ideas."""
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            on = bool(IDEA_SECTIONS.match(line))
        elif on and line.startswith("- "):
            out.append(NEAR.sub("", line[2:]).strip())
    return out


def _is_new(title, seen):
    """Not a near-repeat of an idea already on the list (most of its words shared)."""
    w = _words(title)
    return bool(w) and all(len(w & s) / len(w | s) < 0.6 for s in seen)


def deepen_pack(pack, category, titles):
    return (pack + f"\n\n## Category to build off: {category}\nIdeas in it so far:\n" + "\n".join(f"- {t}" for t in titles)
            + "\n\nYes-and: grow each into something bigger, combine them, and add the natural next ideas inside this "
              "category (don't repeat the list).")


def later_round_pack(pack, titles, n, thin=()):
    return (pack + (f"\n\nThin so far (fill these first): {', '.join(thin)}" if thin else "")  # T-3315: before the list
            + "\n\n## Ideas so far (don't repeat these; go past them)\n" + "\n".join(f"- {t}" for t in titles)
            + f"\n\nRound {n}: propose only NEW ideas: gaps nobody covered, second-order improvements on the ideas "
              f"above, combinations worth more together, and what a genuinely fully featured version would still lack.")


def coverage(results):
    """T-0605: ({category: ideas}, the axes with at most one idea)."""
    of, cats = {}, {}
    for r in results:  # distinct ideas: a later round repeating one doesn't count twice
        of.update(r.get("categories", {}))
    for cat in of.values():
        cats[cat] = cats.get(cat, 0) + 1
    thin = [a for a in AXES if sum(n for cat, n in cats.items() if a in cat or cat in a) <= 1]
    return cats, thin


def gaps(results):
    """T-3315: {ideas: the distinct categorized ideas, thin: the axes with at most one idea}, from coverage()."""
    cats, thin = coverage(results)
    return {"ideas": sum(cats.values()), "thin": thin}


FALSIFY = ("You kill ideas fast. For each numbered idea, give the quickest observation or experiment that would show "
           "it isn't worth building. Output only lines `N: <one line>`.")


def _child(args, p, system, prompt, detail, feature="ideas"):
    """T-2910: one brainstorm child's text: --model local goes through moonscale's routing (the first usable own or
    loopback generative profile, else Haiku; a sensitive project never leaves loopback) and books the answering model
    in args.booked; any other model runs `claude -p`."""
    c.refuse_if_paused(p)
    if args.model != "local":
        tower = getattr(args, "tower", False)  # T-3903: a tower's children spend under its own cap and die with it
        return run_child(feature, system, prompt, args.model, args.timeout, project=p.slug, detail=detail,
                         run_cap=TOWER_USD if tower else None, die_with_parent=tower)
    from sampo import moonscale  # lazy: moonscale imports this module at the top
    paid = sum(1 for b in list(args.booked) if moonscale._paid(b["model"]))  # T-2952: the Haiku children so far count to the cap
    route = {"writer": "local"} if c.env_get("SAMPO_LOCAL_ONLY") == "1" else {}
    text, model = moonscale._ask(p, system, prompt, feature=feature, paid=paid, timeout=args.timeout, **route)
    args.booked.append({"detail": detail, "model": model})  # list.append is atomic: the round's threads share it
    return text


def _local_round(lenses, pack, system, args, reminder=""):
    """T-2910: [(text or None, error)] for a round's lenses, one thread per slot of the profile that answers first."""
    from concurrent.futures import ThreadPoolExecutor
    from sampo import moonscale
    p, sys_text = args.proj, system_text(system, pack)
    prof = moonscale._local(bool(c.read_meta(p).get("sensitive")))

    def one(lens):
        try:
            return _child(args, p, sys_text, lens_prompt(lens) + reminder, lens), None
        except ValueError as e:  # a budget refusal, a sensitive project with no loopback model, an empty answer
            return None, str(e)
    # no local profile: Haiku answers, and a claude child has no slots, so one worker per lens
    with ThreadPoolExecutor(max(1, min(len(lenses), moonscale.models.parallel_width(prof) if prof else len(lenses)))) as ex:
        return list(ex.map(one, lenses))


def _falsify(titles, args, p):
    prompt = "KILL IT FAST\n" + "\n".join(f"{i}: {t}" for i, t in enumerate(titles[:60], 1))
    text = _child(args, p, FALSIFY, prompt, "falsify")
    found = {int(m.group(1)): c.fit(c.plain(m.group(2)), 200) for m in re.finditer(r"(?m)^\s*(\d+):\s*(.+)$", text)}
    return {titles[i - 1]: f for i, f in found.items() if 0 < i <= min(len(titles), 60)}


def _crossbreed(titles, system, args, p):
    prompt = ("CROSS-BREED: combine the strongest of these ideas into 3-6 new ideas worth more together, in the "
              "required format.\n" + "\n".join(f"- {t}" for t in titles[:30]))  # not a list: titles for a model prompt
    text = _child(args, p, system, prompt, "crossbreed")
    return [c.plain(t).strip() for t in _TITLE.findall(c.redact(text))]


def _run_round(lenses, pack, system, args, out_dir, prefix, cli, cache=None):
    results = []
    try:
        warm = float(os.environ.get("FOREMAN_IDEAS_WARM") or WARM)
        with tempfile.TemporaryDirectory() as d:  # T-1265: one system text for the round, read by every lens child
            path = os.path.join(d, "system.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(system_text(system, pack))
            def ask(which, reminder="", first_warm=0):  # the lenses' children; a reminder is added to each prompt
                if args.model == "local":
                    return _local_round(which, pack, system, args, reminder)
                return run_children(
                    [(child_cmd(args.model, None, path, project=args.proj, among=len(which)), lens_prompt(lens) + reminder, lens)
                     for lens in which],
                    args.timeout, "ideas", each=0.06, warm=first_warm, cache=cache, project=args.proj.slug, role="ideas",
                    die_with_parent=getattr(args, "tower", False))  # T-3903: a tower's lens sessions die with this run
            answers = list(ask(lenses, first_warm=warm))
            # T-14005: a lens that answered without any idea line gets one more try, with the format restated
            again = [i for i, (out, _) in enumerate(answers)
                     if out is not None and not _TITLE.search(c.redact(out.strip()))]
            if again and args.model != "local":  # as each round's children are checked: what the first try cost counts
                try:
                    budget.check("ideas", budget.estimate("ideas", len(again), 0.06),
                                 run_cap=TOWER_USD if getattr(args, "tower", False) else None)
                except budget.BudgetError as e:
                    print(f"sampo: {len(again)} lens(es) answered with no idea line and are not asked again: {e}", file=sys.stderr)
                    again = []
            if again:
                for i, answer in zip(again, ask([lenses[i] for i in again], FORMAT_AGAIN)):
                    answers[i] = answer
    except OSError as e:
        raise cli.UsageError(str(e))
    for i, (lens, (out, why)) in enumerate(zip(lenses, answers), 1):
        ok, why = out is not None, why or ""
        partial = ok and bool(why)
        slug = re.sub(r"[^a-z0-9]+", "-", lens.lower()).strip("-") or "lens"
        path = os.path.join(out_dir, f"{prefix}{i:02d}-{slug}.md")
        text = c.redact(out.strip()) if ok else ""
        if ok and not _TITLE.search(text):  # an answer that isn't ideas (a refusal, a question) is a failed lens
            ok, partial, why = False, False, (f"{why}; " if why else "") + f"no ideas in the required format: {c.fit(c.plain(text), 150)}"
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# Brainstorm — lens: {lens}\n\n" + (f"PARTIAL ({why})\n\n" if partial else "")
                    + (text if ok else f"FAILED: {why}" + (f"\n\n{text}" if text else "")) + "\n")  # T-14005: all of it
        results.append({"lens": lens, "file": path, "ok": ok, "partial": partial, "error": why,
                        "titles": [c.plain(t).strip() for t in _TITLE.findall(text)],
                        "categories": {c.plain(t).strip(): cat.strip().lower() for t, cat in _CATEGORY.findall(text)},
                        "questions": [q for q in (c.fit(c.plain(x).strip(), 200) for x in _QUESTION.findall(text)) if q][:2]})
    return results


def cmd_ideas(args):
    """One round of lenses, or a super brainstorm (--rounds N): each later round sees every idea so far and is asked
    only for new ones; it stops when a round adds fewer than --dry new ideas (T-0071)."""
    from sampo import cli
    p = cli.resolve(args)
    c.refuse_if_paused(p)
    if args.pack == "-":
        pack = sys.stdin.read()
    else:
        with open(args.pack, encoding="utf-8") as source:
            pack = source.read()
    args.proj, args.booked = p, []  # T-2910: --model local: the project, and the model that answered each child
    pack_sha = hashlib.sha256(pack.encode()).hexdigest()  # T-0959: the pack as given, for the manifest
    voice = user_voice(p)
    # T-2249: fm mission's pack carries it already (its own trimmed block, so match the heading, not the text)
    pack += "" if not voice.strip() or USER_WORDS_HEADING in pack else voice
    missed, left = misses(p), questions(p)  # T-2076: what earlier brainstorms failed to predict, and asked to ask next
    if missed:
        pack += ("\n\n## What earlier brainstorms missed (asks the user had to make that no idea predicted; data)\n"
                 + "\n".join(f"- {i}: {t}" for i, t in missed))
    if left:
        pack += "\n\n## Questions earlier brainstorms left (answer them through your lens)\n" + "\n".join(f"- {q}" for q in left)
    lenses, rested = list(dict.fromkeys(args.lens or DEFAULT_LENSES + ["blind spots"] * bool(missed))), []
    if not args.lens:  # T-0829: the best-yielding lenses first, one gone dry left out this run
        lenses, rested = scaled_lenses(p, lenses)
        if rested:
            print(f"sampo: this run leaves out the lenses that went dry: {'; '.join(rested)}", file=sys.stderr)
    if "oblique provocation" in lenses:  # T-0628: its provocations are the project's own lessons
        from sampo import lessonscore  # T-14996: a 'none:' placeholder is no lesson
        lessons = [x for b in sorted(c.load_briefs(p), key=lambda b: b.meta.get("updated") or "")
                   for x in lessonscore.lesson_lines(b)][-8:]
        if lessons:
            pack += "\n\n## Past lessons (provocations for the oblique lens)\n" + "\n".join(
                f"- {c.fit(c.plain(x), 200)}" for x in lessons)
    deepen = max(0, getattr(args, "deepen", 0) or 0)
    pace = budget.degrade(p) if deepen else None
    if pace:  # T-0449: optional rounds go first; the caps below still refuse what's over one
        print(f"sampo: optional work is dropped ({pace}): --deepen dropped (0 rounds); the lenses still run",
              file=sys.stderr)
        deepen = 0
    # T-8111: an inherited accounting tag can only tighten limits.
    tower = os.environ.get("FOREMAN_SPEND_AS") == TOWER_TAG
    if tower:
        limits, high = budget.effective()
        tower_usd = min(limits["run"], TOWER_USD / 2 if high else TOWER_USD)
    args.tower = tower  # the lens round reads it (_run_round: its children die with this run)
    if tower:
        capped = (min(max(1, args.rounds), TOWER_ROUNDS), lenses[:TOWER_LENSES], min(deepen, TOWER_LENSES))
        if capped != (max(1, args.rounds), lenses, deepen):
            print(f"sampo: a tower's ideas run is capped at {TOWER_ROUNDS} rounds, {TOWER_LENSES} lenses and "
                  f"${tower_usd:g}; running {capped[0]} rounds, {len(capped[1])} lenses, --deepen {capped[2]}",
                  file=sys.stderr)
        args.rounds, lenses, deepen = capped
    runs = len(lenses) * max(1, args.rounds) + deepen
    est = budget.estimate("ideas", runs, 0.06)
    try:
        budget.check("ideas", est, "fewer --lens, --rounds or --deepen",
                     run_cap=TOWER_USD if tower else None)  # T-8111: additional ceiling only
    except budget.BudgetError as e:
        raise cli.UsageError(str(e))
    with open(PROMPT, encoding="utf-8") as f:
        system = f.read()
    out_dir = os.path.join(p.dir, "research", "brainstorm-" + time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "status.json"), "w", encoding="utf-8") as f:  # T-0124: the dashboard's progress
        json.dump({"lenses": lenses, "rounds": max(1, args.rounds), "started": c.now()}, f)
    if len(pack.split()) > PACK_WORDS:
        print(f"sampo: warning: the pack is {len(pack.split())} words; every lens and round pays for it (aim for "
              f"≤ {PACK_WORDS})", file=sys.stderr)
    results, titles, seen, by_round, rounds, lens_yield = [], [], [], [], 0, dict.fromkeys(lenses, 0)
    if getattr(args, "seen_latest", None):  # T-2559: the newest earlier runs that left an ideas.md, this one excluded
        runs = sorted(glob.glob(os.path.join(p.dir, "research", "brainstorm-*", "ideas.md")), reverse=True)
        args.seen = (args.seen or []) + [x for x in runs if os.path.dirname(x) != out_dir][:max(0, args.seen_latest)]
    for path in args.seen or []:  # earlier brainstorms' ideas.md: don't repeat them, go past them (recursion)
        try:
            with open(path, encoding="utf-8") as f:
                old = seen_titles(f.read())
        except OSError as e:
            raise cli.UsageError(f"can't read --seen {path}: {e.strerror}")
        for t in old:
            if _is_new(t, seen):
                seen.append(_words(t))
                titles.append(t)
    known = len(titles)
    live, dropped_log = list(lenses), [f"this run: {x}" for x in rested]  # T-0829: the lenses a round runs; a default lens can sit a round out
    cache = {}  # T-1265: prompt-cache tokens read and written, every child of the run
    for n in range(1, max(1, args.rounds) + 1):
        if tower and n > 1 and budget.RUN["usd"] >= tower_usd:  # T-3903: a round never starts past the tower's dollars
            print(f"sampo: a tower's ideas run stops after round {n - 1}: ${budget.RUN['usd']:.2f} spent, "
                  f"its cap is ${tower_usd:g}", file=sys.stderr)
            break
        if n > 1:  # T-8099: a round's children are checked before it starts, so the spend of the rounds before counts
            try:
                budget.check("ideas", budget.estimate("ideas", len(live), 0.06), "fewer --lens or --rounds",
                             run_cap=TOWER_USD if tower else None)
            except budget.BudgetError as e:
                print(f"sampo: the ideas run stops before round {n}, keeping the ideas so far: {e}", file=sys.stderr)
                break
        rounds = n
        prefix = f"r{n}-" if args.rounds > 1 else ""
        got = _run_round(live, pack if not titles else later_round_pack(pack, titles, n, gaps(results)["thin"]),
                         system, args, out_dir, prefix, cli, cache)
        results += [dict(r, round=n) for r in got]
        new, lens_new = [], {}
        for r in got:
            for t in r["titles"]:
                if _is_new(t, seen):
                    seen.append(_words(t))
                    new.append(t)
                    lens_yield[r["lens"]] += 1
                    lens_new[r["lens"]] = lens_new.get(r["lens"], 0) + 1
        titles += new
        by_round.append(new)
        if n > 1 and len(new) < args.dry:
            break
        # T-0829: a default lens that finished this round and added no idea sits the next one out. A failed lens and a
        # lens named with --lens always run; at least two lenses stay.
        last = n >= max(1, args.rounds)  # no next round to sit out
        sit_out = [] if args.lens or last else [r["lens"] for r in got if r["ok"] and not lens_new.get(r["lens"])]
        sit_out = sit_out[:max(0, len(lenses) - 2)]
        live = [x for x in lenses if x not in sit_out]  # one round only: who sat out this one is back in the next
        if sit_out:
            dropped_log += [f"round {n + 1}: {x}" for x in sit_out]
            print(f"sampo: round {n + 1} skips the lenses that added no idea in round {n}: {', '.join(sit_out)}",
                  file=sys.stderr)
    deepened = {}
    if deepen and not (tower and budget.RUN["usd"] >= tower_usd):  # T-0099: build off the biggest categories, one yes-and child each
        cats = {}
        for r in results:
            for t, cat in r.get("categories", {}).items():
                cats.setdefault(cat, []).append(t)
        top = sorted(cats, key=lambda k: -len(cats[k]))[:deepen]
        got = []
        for cat in top:  # one child per category, each with its own pack
            try:  # T-8099: each deepen child is checked before it starts, as the rounds are
                budget.check("ideas", budget.estimate("ideas", 1, 0.06), "fewer --deepen", run_cap=TOWER_USD if tower else None)
            except budget.BudgetError as e:
                print(f"sampo: the deepen pass stops before {cat}, keeping the ideas so far: {e}", file=sys.stderr)
                break
            got += [dict(r, round=rounds + 1, category=cat) for r in
                    _run_round([f"deepen: {cat}"], deepen_pack(pack, cat, cats[cat]), system, args, out_dir,
                               f"deep-{len(got) + 1}-", cli, cache)]
        results += got
        for r in got:
            new = [t for t in r["titles"] if _is_new(t, seen)]
            for t in new:
                seen.append(_words(t))
            titles += new
            deepened[r["category"]] = new
    kills, bred = {}, []
    try:
        over = tower and budget.RUN["usd"] >= tower_usd  # T-3903: the optional passes never start past the tower's dollars
        if over and (getattr(args, "falsify", False) or getattr(args, "crossbreed", False)):
            print("sampo: a tower's ideas run skips --falsify and --crossbreed: its dollars are spent", file=sys.stderr)
        kills = _falsify(titles[known:], args, p) if getattr(args, "falsify", False) and titles[known:] and not over else {}
        bred = [t for t in (_crossbreed(titles[known:], system, args, p) if getattr(args, "crossbreed", False)
                            and titles[known:] and not over else []) if _is_new(t, seen)]
    except ValueError as e:  # an optional pass that fails leaves the catalogue as it is
        print(f"sampo: {e}", file=sys.stderr)
    titles += bred
    cats, thin = coverage(results)
    near = recall.nearest_done(p, titles[known:])  # T-0208: what may already be built, before grounding
    item = lambda t: f"- {t}" + (f" — near {near[t][0]} (done): {c.fit(near[t][1], 60)}" if t in near else "") + "\n"
    with open(os.path.join(out_dir, "ideas.md"), "w", encoding="utf-8") as f:
        f.write("# Ideas by round (deduplicated titles; details in the lens files; \"near T-…\" names a finished task "
                "that shares most of an idea's words)\n"
                + f"Ideas: {len(titles) - known} distinct (the bullets under Round, Deepened and Cross-bred; the tallies "
                  f"below are counts, not ideas)\n"
                + "".join(f"\n## Round {i}\n" + "".join(map(item, ts)) for i, ts in enumerate(by_round, 1))
                + "".join(f"\n## Deepened: {cat}\n" + "".join(map(item, ts)) for cat, ts in deepened.items())
                + "".join(f"\n## Cross-bred\n" + "".join(map(item, bred)) for _ in [0] if bred)
                + "\n## New ideas per lens\n" + "".join(f"- {k}: {v}\n" for k, v in lens_yield.items())
                + "\n## Coverage (ideas per category)\n" + "".join(f"- {k} {v}\n" for k, v in
                                                                   sorted(cats.items(), key=lambda kv: -kv[1]))
                + f"Thin (0-1 ideas): {', '.join(thin) or 'none'}\n"
                + ("\n## Kill it fast (the quickest test that would show it isn't worth building)\n"
                   + "".join(f"- {t} — {k}\n" for t, k in kills.items()) if kills else ""))
    with open(os.path.join(out_dir, "ideas.json"), "w", encoding="utf-8") as f:  # T-0607: for fm taste's keep rates
        json.dump({"lenses": {r["lens"]: r["titles"] for r in results if r["ok"]}, "crossbred": bred,
                   "kills": kills, "created": c.now(),
                   "questions": list(dict.fromkeys(q for r in results if r["ok"] for q in r.get("questions", [])))}, f)
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as f:  # T-0959: what made this run
        json.dump({"pack_sha256": pack_sha, "model": args.model, "lenses": lenses, "seen": args.seen or [],
                   "dropped": dropped_log,
                   "rounds": rounds, "created": c.now(), **({"cache": cache} if any(cache.values()) else {}),
                   **({"children": args.booked} if args.model == "local" else {})}, f)
    haiku = sum(b["model"] == "haiku" for b in args.booked)
    failed = [f"{r['lens']} (round {r['round']})" for r in results if not r["ok"]]
    with c.lock(p.dir):
        c.log_event(p, "ideas", data={"dir": out_dir, "lenses": lenses, "rounds": rounds, "ideas": len(titles) - known,
                                      "failed": failed}, session=cli.session())
    cli.out(args, {"dir": out_dir, "rounds": rounds, "ideas": len(titles) - known, "results": results, "yield": lens_yield, "booked": args.booked},
              f"Brainstorm ideas in {out_dir} ({len(titles) - known} new distinct over {rounds} round(s); index: ideas.md):\n"
              + "\n".join(f"  {('part' if r['partial'] else 'ok  ') if r['ok'] else 'FAIL'}{'r' + str(r['round']) + ' ' if args.rounds > 1 else ''}"
                          f"{r['lens']}: {r['file'] if r['ok'] else r['error']}" for r in results)
              + (f"\n  dry after round {rounds}: it added {len(by_round[-1])} new" if rounds < args.rounds else "")
              + f"\n  thin axes (0-1 ideas): {', '.join(gaps(results)['thin']) or 'none'}"  # T-3315
              + (f"\n  no local model answered {haiku} of {len(args.booked)} children: Haiku did (--model local)" if haiku else "")
              + (f"\n  prompt cache: {cache['read']} tokens read, {cache['written']} written" if any(cache.values()) else ""))
    if failed:
        raise cli.UsageError(f"brainstorm lens(es) failed: {', '.join(failed)} (the others are saved)")


ORACLE = """You write the test oracle for one software change from its specification alone: you never see the code,
so your examples can't mirror an implementation. Describe observable behaviour only (inputs, outputs, files, exit
codes, messages), never internal APIs or names you'd have to guess.
Reply in exactly this shape:
## Examples
- GIVEN <state> WHEN <action> THEN <observable result>
(5-12 lines: the main path, edge cases, errors and the criteria's own checks; for each criterion, a negative twin:
a near-miss input or state that must NOT pass, so a check that accepts anything is caught)
## Ambiguities
- <question> — <the readings, and how the tests would differ>
(or a single line "- none")
## Misreadings
- <the worst plausible misreading of the request> — <one question or probe at intake that would catch it>
(1-3 lines, worst first)"""


def cmd_oracle(args):
    """T-0226: behaviour examples and ambiguities for a task from its request, interpretation and criteria only (a
    tool-less child in a scratch folder: no code, no repo), saved in the brief's Oracle section before tests are written."""
    from sampo import cli
    p = cli.resolve(args)
    c.refuse_if_paused(p)
    b = cli.need_brief(p, args.id)
    spec = "\n\n".join(f"## {name}\n{b.section(name).strip()}" for name in
                        ("Raw request", "Interpretation", "Acceptance criteria", "Non-goals") if b.section(name).strip())
    spec = f"Task: {b.title} ({b.type})\n\n{spec or b.title}\n"
    try:
        args.proj, args.booked = p, []
        text_out = _child(args, p, ORACLE, spec, b.id, feature="oracle")
    except ValueError as e:
        raise cli.UsageError(str(e))
    parts = {k: [] for k in ("Examples", "Ambiguities", "Misreadings")}
    head = None
    for line in text_out.splitlines():
        m = re.match(r"#+\s*(Examples|Ambiguities|Misreadings)\b", line.strip(), re.I)
        if m:
            head = m.group(1).capitalize()
        elif head and line.strip().startswith("- "):
            parts[head].append(c.fit(c.defang(c.redact(line.strip()[2:].strip())), 300))
    examples = parts["Examples"]
    ambiguities = [x for x in parts["Ambiguities"] if x.lower().strip(". ") != "none"]
    if not examples:
        raise cli.UsageError(f"no examples came back ({c.fit(c.plain(text_out), 160)})")
    text = ("Examples from the request alone, before the code was read (write tests from these):\n"
            + "".join(f"- {x}\n" for x in examples)
            + ("Ambiguities (decide each with fm decide, or ask, before the tests):\n" + "".join(f"- {x}\n" for x in ambiguities)
               if ambiguities else "Ambiguities: none found.\n")
            + ("Misreadings (the worst plausible ones; probe each at intake, T-0621):\n"
               + "".join(f"- {x}\n" for x in parts["Misreadings"]) if parts["Misreadings"] else ""))
    cli.mutate(p, b.id, lambda br: br.set_section("Oracle", text), "oracle",
                 {"examples": len(examples), "ambiguities": len(ambiguities)})
    cli.out(args, {"examples": examples, "ambiguities": ambiguities},
              f"{b.id}: oracle saved — {len(examples)} example(s), {len(ambiguities)} ambiguit"
              f"{'y' if len(ambiguities) == 1 else 'ies'}\n" + text)


GROUND_AFTER_H = 1.0  # T-6004: a session that is still grounding its own brainstorm is left this long


def _slate(text):
    """The idea titles of an ideas.md, in order, each once, without the "near T-…" mark the run put behind them."""
    body = text.split("## New ideas per lens")[0]
    return list(dict.fromkeys(re.sub(r" — near T-\d+ \(done\): .*$", "", ln[2:]).strip()
                              for ln in body.splitlines() if ln.startswith("- ")))


def ground_due(p):
    """T-6004: watch.brainstorm's facts when the newest brainstorm is finished, GROUND_AFTER_H old and not grounded, else None."""
    from sampo import watch
    bs = watch.brainstorm(p)
    return bs if bs and not bs["running"] and not bs.get("grounded", True) and bs["age_h"] >= GROUND_AFTER_H else None


def ground(p):
    """T-6004: a first grounding of the newest finished brainstorm nobody grounded, by itself and with no model: each idea
    beside the finished task that shares most of its words, else the open task, else the sampo verb whose help holds them. One
    research note, brainstorm-…-grounded.md, so the ideas stop waiting for somebody to ask. Returns {name, ideas, built,
    open, verb, new, path}, or None when there is nothing to ground. It is a lead for whoever reads the code, and says so."""
    from sampo import which
    bs = ground_due(p)
    if not bs:
        return None
    root = os.path.join(p.dir, "research")
    with open(os.path.join(root, bs["name"], "ideas.md"), encoding="utf-8") as f:
        titles = _slate(f.read())
    if not titles:
        return None
    briefs = c.load_briefs(p, include_archive=True)
    done, open_ = recall.nearest_done(p, titles, briefs), recall.nearest_done(p, titles, briefs, statuses=c.OPEN)
    verbs, rows = which.commands(), {"built": [], "open": [], "verb": [], "new": []}
    for t in titles:
        said = c.fit(c.defang(c.redact(c.plain(t))), 160)
        if hit := done.get(t):
            rows["built"].append(f"- {said}: near {hit[0]} (done), {c.fit(c.plain(hit[1]), 80)}")
        elif hit := open_.get(t):
            rows["open"].append(f"- {said}: near {hit[0]} (open), {c.fit(c.plain(hit[1]), 80)}")
        elif hit := next(iter(which.rank(t, {"commands": verbs}).get("commands") or []), None):
            rows["verb"].append(f"- {said}: near `sampo {hit['name']}`, {c.fit(hit['summary'], 80)}")
        else:
            rows["new"].append(f"- {said}")
    heads = {"new": "Nothing like it found", "verb": "A sampo verb may do part of it", "open": "An open task may cover it",
             "built": "A finished task may have built it"}
    n = {k: len(v) for k, v in rows.items()}
    text = (f"# {bs['name']} grounded by the night: {n['new']} of {len(titles)} idea(s) match nothing built or planned\n\n"
            "Matched by words alone against this project's tasks and sampo's verbs: no code was read. A match is a lead to check, "
            "and no match is no proof that an idea is new.\n"
            + "".join(f"\n## {heads[k]} ({n[k]})\n" + "\n".join(rows[k]) + "\n" for k in heads if rows[k]))
    path = os.path.join(p.dir, "research", f"{bs['name']}-grounded.md")
    text = c.redact_local(text)  # a synced project keeps its research beside the repo
    c.write_atomic(path, text)
    c.log_event(p, "research", data={"name": os.path.basename(path)[:-3], "chars": len(text), "noticed": []})
    return {"name": bs["name"], "ideas": len(titles), "path": path, **n}
