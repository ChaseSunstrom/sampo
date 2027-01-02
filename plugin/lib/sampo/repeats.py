"""fm repeats: what a project keeps doing by hand, from its briefs, and what to make of it.

Commands come from recorded evidence (what was really run), procedures from step texts. A command shape run 3+ times
in 2+ tasks, or a step that recurs in 3+ tasks, is a candidate for a project tool: a gate (`fm check add`), a script,
or a project skill (.claude/skills/<name>/SKILL.md) that Claude and its subagents load when the procedure applies.
Candidates are listed; turning one into a tool is an ordinary task. The scripts kept outside the project (scripts()) are
filed as FEATUREs by `fm repeats --scripts` (the night runs it); a plain run lists them and files nothing.
"""
import bisect
import itertools
import json
import os
import re
import shlex
import stat
import time

from sampo import core as c

hashlib = c.hashlib  # core's stand-in too: loaded on first use, so a plain Bash call's hook loads no hashlib (test_bench_hooks.HotPathImports)
subprocess = c.subprocess  # core's stand-in: imported on first use, so a hook that loads this module for a plain Bash call loads no subprocess (test_core.LaterImports)

MIN_RUNS, MIN_TASKS, MIN_STEP_TASKS = 3, 2, 3
_EVIDENCE_CMD = re.compile(r"^-\s+(?:\((?:step|ac)\s+\d+\)\s+)?`([^`]*)` →")
_RECORD = re.compile(r"git\s+(?:-C\s+\S+\s+)?(?:log|status|diff|show|rev-parse|branch)\b")
# a gate word as a whole word (letters around it end it, `_` and `.` don't), in a command's words or file names, not
# its directories: `bench_hooks.py` and `unittest` are gates, `dist/build/app.js` and `git checkout` aren't
_GATE = re.compile(r"(?<![a-z])(test|tests|unittest|pytest|jest|vitest|lint|eslint|ruff|mypy|tsc|check|build|fmt|"
                   r"vet|doctor|bench|clippy|roundtrip)(?![a-z])", re.I)
_SEQUENCE = re.compile(r"&&|;|\|")
# T-0857: a run of part of the suite — one test file or module, a name filter — is a step, never a gate for every task
_NARROW = re.compile(r"(^|\s)(-k|-p|-t|--filter|--grep|-run)(\s|=)|::|(^|[\s/.])test_\w+(\.py)?(\s|$)")
_SELECTOR = re.compile(r"(^|\s)(-k|-p|-t|--filter|--grep|-run)(\s|=)|::")  # T-8663: a test-name selector, never a routine's call
_MACRO_STOP = re.compile(r"[|;&<>`$()\[\]{}]|REDACTED|…")  # a `sampo do` step is one plain sampo command: no chain, no value cut


def shape(cmd):
    """A command's shape: a sequence (&&, ;, |) as a whole, otherwise its first three words; ids, numbers and quoted
    values normalized, so `unittest test_a -q` and `unittest discover -s tests` are the same habit."""
    cmd = re.sub(r"^(?:cd\s+\S+\s*&&\s*)?(?:[A-Za-z_][A-Za-z0-9_]*=\S+\s+)*", "", cmd.strip())
    cmd = re.sub(r"^(python[0-9.]*)((?:\s+-[WX]\s*\S+|\s+-[uBOqsSIE]+)+)", r"\1", cmd)  # interpreter flags
    cmd = re.sub(r"'[^']*'|\"[^\"]*\"", "'…'", re.sub(r"\bT-\d{4,}\b", "T-ID", cmd))
    if _SEQUENCE.search(cmd):
        return re.sub(r"\b\d+\b", "N", re.sub(r"\s+", " ", cmd))
    words = cmd.split()
    return " ".join(re.sub(r"^\d+$", "N", w) for w in words[:3]) + (" …" if len(words) > 3 else "")


def _step_key(text):
    text = c.redact_output(text, command=True)  # before lowercasing loses a token prefix
    return re.sub(r"\s+", " ", re.sub(r"\bT-\d{4,}\b|[`'\"]", "", text)).strip().rstrip(".:;!").lower()


def scan(p):
    """{"commands": [{shape, count, tasks, example, covered, suggest}], "steps": [{step, tasks, suggest}]}"""
    runs, steps = {}, {}
    for b in c.load_briefs(p, include_archive=True):
        for line in b.evidence():
            m = _EVIDENCE_CMD.match(line)
            if not m or m.group(1).split()[:1] in ([], ["fm"], ["sampo"]) or m.group(1).startswith(("fm-", "fm check:", "sampo check:")) \
                    or _RECORD.match(m.group(1)):
                continue  # Foreman's own commands, reviewer notes and git reads record state; they aren't habits
            command = c.redact_output(m.group(1), command=True)
            sh = shape(command)
            if not sh:
                continue
            r = runs.setdefault(sh, {"count": 0, "tasks": set(), "example": command})
            if _NARROW.search(r["example"]) and not _NARROW.search(command):
                r["example"] = command  # T-0857: the whole-suite run speaks for the habit
            r["count"] += 1
            r["tasks"].add(b.id)
        for s in b.steps():
            steps.setdefault(_step_key(s.text), set()).add(b.id)
    meta = c.read_meta(p)
    gates = {shape(c.redact_output(x, command=True)) for x in meta.get("checks") or [] if isinstance(x, str)}
    keys = [k for k in meta.get("repeats_dismissed") or [] if isinstance(k, str)]
    dismissed = {c.redact_output(k, command=True) for k in keys} | {_step_key(k) for k in keys}
    commands = []
    for sh, r in runs.items():
        if r["count"] < MIN_RUNS or len(r["tasks"]) < MIN_TASKS or sh in dismissed:
            continue
        covered = sh in gates
        commands.append({"shape": sh, "count": r["count"], "tasks": len(r["tasks"]), "example": r["example"],
                         "covered": covered, "suggest": "covered by fm check" if covered else suggest(sh, r["example"])})
    procedures = [{"step": k, "tasks": len(ids), "suggest": "a project skill (.claude/skills/<name>/SKILL.md) holding "
                   "the procedure, so every session and subagent follows it the same way"}
                  for k, ids in steps.items() if k and len(ids) >= MIN_STEP_TASKS and k not in dismissed]
    return {"commands": sorted(commands, key=lambda x: (-x["count"], x["shape"])),
            "steps": sorted(procedures, key=lambda x: (-x["tasks"], x["step"]))}


def suggest(sh, example):
    if _SEQUENCE.search(sh):
        return "a project script (one command for the sequence); fm check add it if it's a gate"
    if any(_GATE.search(os.path.basename(w)) for w in sh.split()):
        if _NARROW.search(example):
            return "a project script or alias (it runs part of the suite; the whole-suite command is the gate)"
        return f"fm check add \"{example}\" (a gate for every task)"
    return "a project script or alias"


def dismiss(p, key):
    """Stop reporting a shape or step: it became a project tool, or isn't worth one."""
    key = key.strip()
    with c.lock(p.dir):
        meta = c.read_meta(p)
        meta["repeats_dismissed"] = sorted(set(meta.get("repeats_dismissed") or []) | {key})
        c.write_meta(p, meta)
        c.log_event(p, "repeats_dismissed", data={"key": key[:200]})


SEQ_MIN, SEQ_MAX = 3, 6  # calls in a routine
CHORE_RUNS, CHORE_SESSIONS = 5, 3  # T-8663: how often, in how many sessions, before the nightly --chores drafts a routine
SEQ_RUNS, SEQ_SESSIONS = 2, 2  # runs of one routine in a session, in this many sessions, before it is a routine
SEQ_DAYS_MAX = 3650  # --days: a window longer than this is a typo, and a huge one would overflow the date math
SEQ_DAYS, SEQ_TOP = 7, 20  # the window (sampo repeats --days), and the routines listed
SEQ_CALL_CAP, SEQ_LEDGER_CAP = 100000, 20000  # ponytail: calls read per run (a GB-a-week transcript folder would not fit)
ALL_ENTRY_CAP, ALL_SEQ_MAX = 200000, 5  # T-6388 --all-projects: transcript lines read per run; its routines are 3-5 calls
CLASS_MIN, FILE_SESSIONS = 2, 2  # a failure class listed at 2+ failed calls; filed as a task from 2+ sessions
_ERR_NUM = re.compile(r"\d+")
_PATH = re.compile(r"(?<![\w.-])(?:~|\.{1,2})?/[\w./@+-]*|\b\w[\w.-]*/[\w./@+-]+")
_HEXID = re.compile(r"\b[0-9a-f]{7,40}\b")
_GIT_C = re.compile(r"\bgit\s+-C\s+\S+\s*")  # where git runs, not what it does: `git -C /r status` is `git status`
_BASIC = re.compile(r"(\s(?:-u|--user)(?:\s+|=))\S+")  # curl -u user:password: c.redact doesn't know this form


def _path_tok(m):
    """A path as a placeholder, a script's basename kept (`scripts/a.py` and `tools/b.py` are different calls)."""
    base = m.group(0).rsplit("/", 1)[-1]
    return base if re.fullmatch(r"[\w-]+\.\w+", base) else "PATH"


_CHAIN = re.compile(r"\s*(?:&&|\|\||;|\||\n)\s*")  # a chain's links
_SETUP = re.compile(r"^(?:cd\s|export\s|[A-Za-z_]\w*=\S*(?:\s|$))")  # where the shell is, not what it runs
_SAMPO = re.compile(r"^(?:python3?\s+\S*/)?(?:sampo|fm)\b")  # `python3 plugin/bin/sampo x` and `fm x` are the sampo verb `x`


def _norm_cmd(cmd):
    """T-3921: a call is the first thing it runs after its setup (`cd x; S=y; uptime | head` is one uptime), shaped as
    `sampo repeats` shapes a habit, then its paths and hex ids as placeholders (after the shape, so the words it keeps
    still tell the subcommands apart). shape() keeps a chain whole: right for a habit, too narrow for a routine."""
    links = [s for s in _CHAIN.split(_GIT_C.sub("git ", cmd).strip()) if s and not _SETUP.match(s)]
    head = _SAMPO.sub("sampo", links[0]) if links else ""
    return _PATH.sub(_path_tok, shape(_HEXID.sub("HEX", head))) or "Bash"


SHELL_TOOLS = ("Bash", "bash", "shell", "exec_command", "local_shell", "run_shell_command")  # T-13535: Claude Code, opencode, Codex (shell, exec_command), Gemini CLI


def _command(inp):
    """The shell text of a shell tool's input: Claude Code's `command` string; Codex's argv list (`bash -lc <script>`: the
    script) or `cmd` string; Gemini CLI's and opencode's `command` string."""
    cmd = inp.get("command") if inp.get("command") is not None else inp.get("cmd")
    if isinstance(cmd, list):
        argv = [str(x) for x in cmd]
        return argv[-1] if len(argv) >= 3 and os.path.basename(argv[0]) in ("bash", "sh", "zsh") and argv[1] in ("-c", "-lc") \
            else shlex.join(argv)
    return str(cmd or "")


def _call(name, inp):
    """(token, example, specific) of one tool call: a Bash command by its shape, any other tool by its name (the file
    or the pattern it touched is the example's, not the routine's). Secrets are redacted before anything is counted
    or shown; specific: a Bash command or an MCP tool, the calls that say what was done (not Read, Edit or Grep)."""
    inp = inp if isinstance(inp, dict) else {}
    if name in SHELL_TOOLS:
        raw = _BASIC.sub(r"\1[REDACTED]", c.redact(_command(inp)))
        return _norm_cmd(raw), c.redact_display(raw), True
    if name == "Agent":  # a subagent launch: the type says what was run (`sampo lane brief` → Agent builder is a routine)
        kind = str(inp.get("subagent_type") or "general")
        return f"Agent {kind}", c.redact_display(c.redact(f"Agent {kind}")), True
    arg = next((str(inp[k]) for k in ("file_path", "path", "pattern", "url", "description") if inp.get(k)), "")
    return name, c.redact_display(c.redact(f"{name} {arg}".strip())), name.startswith("mcp__")


def _folders(p):
    """T-3921 review (T-3938): a project's sessions run in its worktrees and lanes, each with its own transcript folder
    (`<root>--claude-worktrees-…`, `<root>-lanes-…`), so the walk reads the main checkout's family of folders."""
    from sampo import cost
    return cost.project_folders(p)


def _all_folders():
    """T-3935 review: every project's transcript folder. An ops script in ~/ops is run from any project's session, and it
    is a workaround whichever project ran it: the scan of outside scripts reads them all (newest files first, capped)."""
    base = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    try:
        return [os.path.join(base, n) for n in sorted(os.listdir(base))]
    except OSError:
        return []


_CARD_CALL = re.compile(r"\b(?:sampo|fm)\s+card\s+call\b")  # a Bash call that goes through a card (T-14526)


def _cover(cov, day, actor, name, inp):
    """T-14526 coverage: per day and actor (lead or subagent), the Bash calls, the Bash calls that run `sampo card call`,
    and the card_call tool calls (the MCP form). Counts only: no command text is kept."""
    row = cov.setdefault(day, {}).setdefault(actor, {"bash": 0, "via_cards": 0, "card_calls": 0})
    if name in SHELL_TOOLS:
        row["bash"] += 1
        if _CARD_CALL.search(_command(inp if isinstance(inp, dict) else {})):
            row["via_cards"] += 1
    elif "card_call" in name:
        row["card_calls"] += 1


OFFER_ACTORS = {"session": "lead", "subagent": "sub"}  # T-14504: the offer sites whose reader the gauge names


def _coverage(cov, offers=()):
    """{day: {actor: {bash, via_cards, card_calls, share, offers}}}: share is via_cards over bash (None with no Bash call);
    offers (T-14504) the cards a start of that actor was offered that day, on this machine, whatever the project."""
    said = {}
    for row in offers:
        if row.get("site") in OFFER_ACTORS:
            key = (str(row.get("at") or "")[:10], OFFER_ACTORS[row["site"]])
            said[key] = said.get(key, 0) + 1
    return {"days": {d: {a: dict(v, share=round(v["via_cards"] / v["bash"], 3) if v["bash"] else None, offers=said.get((d, a), 0))
                         for a, v in sorted(by.items())} for d, by in sorted(cov.items())}}


def coverage_lines(cov):
    """T-14504: a line an actor: its Bash calls, the calls that ran a card (either way) and the cards it was offered."""
    out = []
    for actor, name in (("lead", "lead"), ("sub", "subagents")):
        rows = [by[actor] for by in cov["days"].values() if actor in by]
        bash, said = sum(r["bash"] for r in rows), sum(r["offers"] for r in rows)
        ran = sum(r["via_cards"] + r["card_calls"] for r in rows)
        if bash or ran:
            out.append(f"Cards, {name}: {ran:,} card call(s) beside {bash:,} Bash calls, {said:,} card(s) offered at a start.")
    return out


def _units(p, since, cov=None):
    """({unit: (session id, [(token, example, specific)])}, truncated): each transcript file in the project's folder
    (a main session, or one subagent's run in it), newest first, plus the event log's evidence for the sessions no
    transcript holds (T-3921). truncated: the reads stopped at a cap, so older runs are not counted. cov (a dict, filled
    when given): the coverage counts of _cover, by day and actor."""
    from sampo import cost  # the transcript walk fm cost uses: subagents included, files older than the window skipped
    units, n, truncated = {}, 0, False
    # T-13535: Claude Code's folders, then the Codex, Gemini CLI and opencode records of this checkout (same entry shape)
    for path, e in cost._entries(_folders(p) + cost.foreign_stores(p.root), since, need='"tool_use"', newest=True):
        content = (e.get("message") or {}).get("content") if isinstance(e.get("message"), dict) else None
        sid = str(e.get("sessionId") or "")
        day, actor = str(e.get("timestamp") or "")[:10], "sub" if "subagents" in path else "lead"
        for x in content if isinstance(content, list) and sid else []:
            if isinstance(x, dict) and x.get("type") == "tool_use":
                name = str(x.get("name") or "?")
                units.setdefault(("transcript", path), (sid, []))[1].append(_call(name, x.get("input")))
                n += 1
                if cov is not None and day:
                    _cover(cov, day, actor, name, x.get("input"))
        if n > SEQ_CALL_CAP:
            truncated = True
            break
    have = {sid for sid, _ in units.values()}
    ledger = c.ledger_tail(p, SEQ_LEDGER_CAP, kinds=["evidence"])
    truncated = truncated or len(ledger) >= SEQ_LEDGER_CAP
    for e in ledger:
        data, sid = e.get("data"), str(e.get("session_id") or "")
        cmd = data.get("cmd") if isinstance(data, dict) else None
        if sid and sid not in have and isinstance(cmd, str) and str(e.get("ts") or "") >= since:
            units.setdefault(("ledger", sid), (sid, []))[1].append(_call("Bash", {"command": cmd}))
    return units, truncated


def _inside(g, h):
    n = len(g)
    return any(h[i:i + n] == g for i in range(len(h) - n + 1))


def sequences(p, days=SEQ_DAYS, chores=False):
    """T-3921: the routines the sessions run by hand, a run of SEQ_MIN-SEQ_MAX calls that repeats: {"sequences":
    [{calls, count, sessions, saved, example}], "shapes": the Bash habits (_shapes), "coverage": the Bash calls that run a
    card, per day and actor (_coverage), "days"}, ranked by calls saved
    (count x (calls - 1)). A routine that is part of a longer one that runs as often is that routine's, so it is not
    listed twice. chores (T-8663): only sequences of sampo verbs, run CHORE_RUNS+ times in CHORE_SESSIONS+ sessions."""
    since = c.iso(c.clock().timestamp() - days * 86400)
    cov = {}
    units, truncated = _units(p, since, cov)
    from sampo import callcards, macros
    if chores:  # the lead's own sessions: what builders repeat in their lanes is their brief's, not a chore of the lead
        units = {k: v for k, v in units.items() if k[0] == "transcript" and "subagents" not in k[1]}
    runs = _runs(units, hi=macros.MAX_STEPS if chores else SEQ_MAX)  # a chore is no longer than a routine may be
    return {"sequences": [_routine(*x) for x in _rank(runs, chores=chores)], "shapes": _shapes(units),
            "coverage": _coverage(cov, callcards.offer_rows(since)), "days": days, "truncated": truncated}


SHAPE_MIN_CALLS, SHAPE_MIN_SESSIONS, SHAPE_TOP = 3, 2, 10  # T-14518: a Bash shape run 3+ times in 2+ sessions is a habit
# cards are for reads (T-14526): a habit is one whose every call only reads. A call that changes state (a commit, a land,
# a task's status, an in-place edit, a redirect) is never one, wherever it stands in the command (a chain, a prefix)
_MUTATING = re.compile(r"(?<![\w-])(?:rm|mv|kill|pkill|sudo|chmod|chown|dd|git\s+(?:commit|push|merge|reset|checkout"
                       r"|rebase|cherry-pick|revert|stash|clean|tag|switch|restore|add|worktree|branch\s+-[dDmM])"
                       r"|(?:sampo|fm)\s+(?:task\s+(?:finish|done|set|log|step|ac|evidence|drop|block|unblock|defer)"
                       r"|lane\s+(?:land|accept|merge|train|land-batch|recover|new|rm|start|resume|sync)|focus|capture"
                       r"|decide|ask|do|card\s+(?:admit|author|grow|import|export|call)))(?![\w-])")  # do runs routines
# sed and awk are out: a w command or system() writes from inside a script, and uniq's second operand is a file it writes
READ_HEADS = frozenset(("cat", "head", "tail", "grep", "rg", "ls", "find", "wc", "sort", "jq", "pgrep", "df", "free",
                        "uptime", "ps", "date", "stat", "echo", "test", "true", "which", "readlink", "basename",
                        "dirname", "tr", "cut", "cd", "timeout", "nice", "git"))
SAMPO_READS = frozenset(("status", "digest", "queue", "next", "which", "repeats", "cost", "find", "outline", "why",
                         "doctor", "logs", "recall", "gates", "help", "version", "state", "trace", "throughput"))
SAMPO_SUB_READS = frozenset((("task", "show"), ("task", "ls"), ("task", "list"), ("task", "digest"), ("lane", "list"),
                             ("lane", "brief"), ("lane", "stats"), ("lane", "throughput"), ("lib", "search"),
                             ("lib", "show"), ("lib", "list"), ("lib", "check"), ("lib", "stats"), ("lib", "gaps"),
                             ("lib", "suggest"), ("card", "list"), ("card", "show"), ("card", "help"), ("card", "funnel"),
                             ("card", "stats"), ("card", "reach"), ("card", "rank"), ("card", "why-not"),
                             ("card", "suggest"), ("card", "value")))
GIT_READS = frozenset(("status", "diff", "log", "show", "rev-parse", "ls-files", "blame", "describe", "shortlog", "grep"))
_SEGMENT = re.compile(r"&&|\|\||;|\||&|\n")  # a single & backgrounds a command: a command of its own
_NOT_A_WRITE = re.compile(r"\d*>&\d+|\d*>\s*/dev/null|&>\s*/dev/null")
_SUBSHELL = re.compile(r"\$\(|`|<\(|>\(")  # a command run inside the line: its own words are not in the segments
_WRITE_OPT = re.compile(r"--output|--pre\b|\s-O|\s-(?:exec|execdir|ok|okdir)\b|\s-fls\b|\s-fprint|\s-delete\b|\bfind\b.*\s-rm\b")  # rg --pre and
# git grep -O run a command, find's -exec family runs one, -fls and -fprint write a file
_SORT_OUT = re.compile(r"\s-[a-zA-Z]*o")  # sort -o FILE writes FILE, and so does a cluster such as -ro FILE


def _read_only(raw):
    """True when every command in raw (a chain, a pipe) only reads: a known read head (git: a read subcommand; sampo and
    fm: none of _MUTATING's verbs), no redirect into a file, no command run inside the line, no output option (--output,
    find's -fls and -fprint, sort -o)."""
    if _MUTATING.search(raw) or _SUBSHELL.search(raw) or _NOT_A_WRITE.sub("", raw).count(">"):
        return False
    for seg in _SEGMENT.split(raw):
        if _WRITE_OPT.search(seg) or (re.search(r"\bsort\b", seg) and _SORT_OUT.search(seg)):
            return False
        words = seg.split()
        while words and (words[0] in ("cd", "timeout", "nice", "time", "env") or "=" in words[0]
                         or words[0].startswith("-") or words[0].isdigit()):
            words = words[2:] if words[0] == "cd" else words[1:]  # cd's directory, a timeout's seconds, a var setting
        if not words:
            continue
        head = os.path.basename(words[0])
        if head == "git":
            if len(words) < 2 or words[1] not in GIT_READS:
                return False
        elif head in ("sampo", "fm"):  # an allow-list of read verbs: a verb not named here (init, do, sweep) is no habit
            verb = words[1] if len(words) > 1 else ""
            sub = words[2] if len(words) > 2 else ""
            if verb not in SAMPO_READS and (verb, sub) not in SAMPO_SUB_READS:
                return False
        elif head not in READ_HEADS:
            return False
    return True


def _week(path):
    try:
        return time.strftime("%G-W%V", time.gmtime(os.path.getmtime(path)))
    except (OSError, TypeError):
        return "unknown"


def _shapes(units):
    """T-14518: the Bash shapes the sessions run again and again, from the units sequences reads: [{shape, count,
    sessions, weeks, example}], most often first. A shape counts once per session; weeks counts its calls by the ISO week
    of the transcript file (a ledger session has no file and counts under 'ledger'). Tool calls that are not Bash (Read,
    Edit, an MCP tool, an agent) are no shape here."""
    per = {}
    for unit, (sid, calls) in units.items():
        week = _week(unit[1]) if isinstance(unit, tuple) and unit and unit[0] == "transcript" else "ledger"
        for tok, ex, specific in calls:
            if not specific or not isinstance(tok, str) or tok.startswith(("mcp__", "Agent")):
                continue
            r = per.get(tok)
            if r is None:
                r = per[tok] = {"count": 0, "sessions": set(), "weeks": {}, "example": ex, "read": True}
            r["count"] += 1
            r["read"] = r["read"] and _read_only(str(ex))  # every call of the habit, not its first link
            r["sessions"].add(sid or unit)  # a session's main file and its subagents' files are one session
            r["weeks"][week] = r["weeks"].get(week, 0) + 1
    out = [{"shape": tok, "count": r["count"], "sessions": len(r["sessions"]), "weeks": r["weeks"],
            "example": c.plain(c.redact_display(c.redact(str(r["example"]).replace("\n", " "))))}
           for tok, r in per.items()
           if r["read"] and r["count"] >= SHAPE_MIN_CALLS and len(r["sessions"]) >= SHAPE_MIN_SESSIONS]
    out.sort(key=lambda x: (-x["count"], x["shape"]))
    return out[:SHAPE_TOP]


def _runs(units, by_session=False, hi=SEQ_MAX):
    """{calls: {"per": {unit, or session id with by_session: runs}, "example": [...]}}: each run of SEQ_MIN-hi calls that
    names 2+ distinct specific tools. by_session (fm repeats --all-projects) counts a session's files as one session."""
    runs = {}
    for unit, (sid, calls) in units.items():  # a unit is one run: a main session's file, a subagent's file, a ledger session
        if by_session and not sid:
            continue
        key = sid if by_session else unit
        toks = [t for t, _, _ in calls]
        sel = [bool(_GATE.search(x) and _SELECTOR.search(x)) for _, x, _ in calls]  # T-8663: a test-runner selector run is no routine
        for n in range(SEQ_MIN, min(hi, len(toks)) + 1):
            for i in range(len(toks) - n + 1):
                g = tuple(toks[i:i + n])
                if len(set(g)) < 2:  # one call again and again is a loop, not a routine
                    continue
                if len({t for t, _, s in calls[i:i + n] if s}) < 2:  # Read -> Edit -> Read is every session's noise
                    continue
                if any(sel[i:i + n]):
                    continue
                args = [x for _, x, _ in calls[i:i + n]]
                r = runs.get(g)
                if r is None:
                    r = runs[g] = {"per": {}, "example": args, "varies": False}
                r["varies"] = r["varies"] or r["example"] != args
                r["per"][key] = r["per"].get(key, 0) + 1
    return runs


def _rank(runs, top=SEQ_TOP, chores=False):
    """[(calls, count, sessions, example)]: SEQ_RUNS+ runs in SEQ_SESSIONS+ sessions (a routine each session runs once
    still repeats), most calls saved first. A longer routine that runs as often comes first, so it covers its parts.
    chores: the CHORE_ bars, and sampo verbs only, so no longer routine with other calls in it hides or crowds out a chore."""
    least, sess = (CHORE_RUNS, CHORE_SESSIONS) if chores else (SEQ_RUNS, SEQ_SESSIONS)
    cand = [(g, sum(r["per"].values()), len(r["per"]), r["example"], r["varies"]) for g, r in runs.items()
            if sum(r["per"].values()) >= least and len(r["per"]) >= sess
            and (not chores or all(t.startswith(("sampo ", "fm ")) for t in g))]
    cand.sort(key=lambda x: (-x[1] * (len(x[0]) - 1), -x[1], x[0]))
    kept = []
    for g, count, nses, ex, varies in cand:
        if any(h[1] == count and _inside(g, h[0]) for h in kept):
            continue
        kept.append((g, count, nses, ex, varies))
        if len(kept) == top:
            break
    return kept


def _routine(g, count, nses, ex, varies=False):
    return {"calls": [c.plain(c.redact_display(t)) for t in g], "count": count, "sessions": nses,
            "saved": count * (len(g) - 1), "varies": varies,  # varies: the runs passed different arguments
            "example": [c.plain(c.redact_display(c.redact(x.replace("\n", " ")))) for x in ex]}


def sequence_lines(r):
    if not r["sequences"]:
        lines = [f"No routine repeats in {SEQ_SESSIONS}+ sessions yet ({SEQ_MIN}-{SEQ_MAX} calls, {SEQ_RUNS}+ runs "
                 f"each, the last {r['days']:g} day(s))."]
    else:
        lines = [f"Routines ({SEQ_MIN}-{SEQ_MAX} calls, {SEQ_RUNS}+ runs in {SEQ_SESSIONS}+ sessions, the last "
                 f"{r['days']:g} day(s); by calls saved):"]
    for x in r["sequences"]:
        lines.append(f"  {x['count']}× in {x['sessions']} sessions  saves {x['saved']} calls  "
                     + " → ".join(c.fit(t, 60) for t in x["calls"]))
        lines.append("      e.g. " + " → ".join(c.fit(e, 60) for e in x["example"]))
    if r["truncated"]:
        lines.append("(The read stopped at its cap: the newest transcripts only; older runs are not counted.)")
    return "\n".join(lines + coverage_lines(r["coverage"]))


_EXIT_ONLY = re.compile(r"(?i)exit code (?:\d+|N)\.?")  # T-14189: a bare exit code, raw or normalized: it names no error


def _fence_exit(text):
    """T-13887: a result that is the write fence's own refusal (its exit 126 and its 'Sampo fence:' line, first or second):
    the guard's answer to a command, not a failure the routine repeats, so the repeats counter leaves it out."""
    return any(x.strip().startswith("Sampo fence:") for x in str(text or "").splitlines()[:2])


def _norm_error(text):
    """T-6388: a tool error's first line as a class's error: hosts and home paths redacted, numbers as N, so the same
    failure in two sessions is one class. (friction keeps no error normalizer: its failures are evidence-based.)
    T-14189: a leading bare 'Exit code N' line gives way to the first later line that names the error."""
    lines = [x.strip() for x in str(text or "").splitlines() if x.strip()]
    if len(lines) > 1 and _EXIT_ONLY.fullmatch(lines[0]):
        lines = lines[1:]
    line = lines[0] if lines else "(no message)"
    return c.plain(c.fit(_ERR_NUM.sub("N", c.redact_display(c.redact(line))), 120))


def _result_text(content):
    if isinstance(content, str):
        return content
    return "\n".join(str(x.get("text") or "") for x in content if isinstance(x, dict)) if isinstance(content, list) else ""


def _all_walk(since):
    """T-6388: every transcript folder under the transcripts root (each project's, its worktrees' and lanes', and the
    subagents' files), newest files first. ({file: {sid, project, calls, ids, fails}}, {project: counters}, truncated):
    a file's calls are _call triples, its fails (call index or None, tool token, normalized error, refused).
    T-14067: failures still counts all is_error results, including the subset blocked before execution."""
    from sampo import cost
    root = os.path.dirname(cost.transcripts_dir("/"))  # the transcripts root: one folder per project
    try:
        folders = [os.path.join(root, n) for n in sorted(os.listdir(root))]
    except OSError:
        folders = []
    units, projects, seen, truncated = {}, {}, 0, False
    for path, e in cost._entries(folders, since, newest=True):
        seen += 1
        if seen > ALL_ENTRY_CAP:
            truncated = True
            break
        project = c.plain(c.redact_display(os.path.relpath(path, root).split(os.sep)[0]))  # a folder name's control bytes never reach the terminal (T-4804: a display, lenient)
        unit = units.setdefault(path, {"sid": "", "project": project, "calls": [], "ids": {}, "fails": []})
        proj = projects.setdefault(project, {"sessions": set(), "calls": 0, "failures": 0, "pretool_refusals": 0,
                                             "interrupted": 0, "api_errors": 0})
        sid = str(e.get("sessionId") or "")
        if sid:
            unit["sid"] = sid
            proj["sessions"].add(sid)
        if e.get("isApiErrorMessage"):
            proj["api_errors"] += 1
        msg = e.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        if isinstance(content, str) and content.startswith("[Request interrupted"):
            proj["interrupted"] += 1
        for x in content if isinstance(content, list) else []:
            if not isinstance(x, dict):
                continue
            if x.get("type") == "text" and str(x.get("text") or "").startswith("[Request interrupted"):
                proj["interrupted"] += 1
            elif x.get("type") == "tool_use":
                name = str(x.get("name") or "?")
                unit["ids"][str(x.get("id") or "")] = len(unit["calls"]), name
                unit["calls"].append(_call(name, x.get("input")))
                proj["calls"] += 1
            elif x.get("type") == "tool_result" and x.get("is_error"):
                tid = str(x.get("tool_use_id") or "")
                idx, name = unit["ids"].get(tid, (None, ""))
                tok = unit["calls"][idx][0] if idx is not None else "(a call before this file)"
                text = _result_text(x.get("content"))
                if _fence_exit(text):
                    continue
                # Match the harness prefix for the actual tool, before redaction or truncation. A command
                # that ran and logged a hook error after its exit code is still an ordinary tool error.
                refused = bool(tid and name and text.lstrip().startswith(
                    (f"PreToolUse:{name} hook error:", f"PreToolUse:{name} hook blocked:")))
                unit["fails"].append((idx, c.plain(c.redact_display(tok)), _norm_error(text), refused))
                proj["failures"] += 1
                proj["pretool_refusals"] += refused
    return units, projects, truncated


def _classes(units, dismissed):
    """The failure classes (tool: normalized error) CLASS_MIN+ failed calls long, most frequent first. retried: the same
    tool called again within the next two calls, as the failed call's retry."""
    rows = {}
    for unit in units.values():
        for idx, tok, err, refused in unit["fails"]:
            r = rows.setdefault(f"{tok}: {err}", {"shape": tok, "error": err, "count": 0, "sids": set(), "retried": 0,
                                                  "projects": set(), "pretool_refusals": 0})
            r["count"] += 1
            r["pretool_refusals"] += refused
            r["projects"].add(unit["project"])
            if unit["sid"]:
                r["sids"].add(unit["sid"])
            if idx is not None and any(unit["calls"][j][0] == unit["calls"][idx][0]
                                       for j in range(idx + 1, min(idx + 3, len(unit["calls"])))):
                r["retried"] += 1
    out = [{"key": key, "shape": r["shape"], "error": r["error"], "count": r["count"], "sessions": len(r["sids"]),
            "pretool_refusals": r["pretool_refusals"], "other_errors": r["count"] - r["pretool_refusals"],
            "retried": r["retried"], "projects": len(r["projects"])}
           for key, r in rows.items() if r["count"] >= CLASS_MIN and key not in dismissed]
    return sorted(out, key=lambda x: (-x["count"], x["key"]))


def all_report(p, days=SEQ_DAYS):
    """T-6388: sampo repeats --all-projects, every project's transcripts in one report: per project its sessions, calls,
    failed calls, interrupted turns and API errors; the failure classes; and the routines of 3-5 calls run in 2+
    sessions. Dismissed keys (fm repeats dismiss) are left out, as scan leaves them out."""
    since = c.iso(c.clock().timestamp() - days * 86400)
    units, projects, truncated = _all_walk(since)
    dismissed = {k for k in c.read_meta(p).get("repeats_dismissed") or [] if isinstance(k, str)}
    routines = [_routine(*x) for x in _rank(_runs({f: (x["sid"], x["calls"]) for f, x in units.items()},
                                                  by_session=True, hi=ALL_SEQ_MAX))]
    return {"projects": [{"project": name, "sessions": len(v["sessions"]), "calls": v["calls"],
                          "pretool_refusals": v["pretool_refusals"], "other_errors": v["failures"] - v["pretool_refusals"],
                          "failures": v["failures"], "interrupted": v["interrupted"], "api_errors": v["api_errors"]}
                         for name, v in sorted(projects.items())],
            "classes": _classes(units, dismissed),
            "sequences": [x for x in routines if routine_key(x) not in dismissed],
            "days": days, "truncated": truncated}


def routine_key(x):
    """The key a routine is dismissed, filed and requested under: its calls, in order."""
    return "routine: " + " > ".join(x["calls"])


def all_lines(r):
    window = "all history" if r["days"] >= SEQ_DAYS_MAX else f"the last {r['days']:g} day(s)"
    if not r["projects"]:
        return f"No transcripts in {window}."
    lines = [f"Every project's transcripts ({window}):"]
    lines += [f"  {x['project']}: {x['sessions']} sessions, {x['calls']} calls, {x['failures']} tool errors "
              f"({x['pretool_refusals']} PreToolUse refusals, {x['other_errors']} other), "
              f"{x['interrupted']} interrupted, {x['api_errors']} API errors" for x in r["projects"]]
    if r["classes"]:
        lines.append(f"Tool error classes ({CLASS_MIN}+ results):")
        lines += [f"  {x['count']}× in {x['sessions']} sessions, {x['pretool_refusals']} PreToolUse refusals, "
                  f"{x['retried']} retried, {x['projects']} project(s)  "
                  f"{x['key']}" for x in r["classes"]]
    if r["sequences"]:
        lines.append(f"Routines ({ALL_SEQ_MAX}-call max, {SEQ_MIN}+ calls, {SEQ_RUNS}+ runs in {SEQ_SESSIONS}+ sessions):")
        lines += [f"  {x['count']}× in {x['sessions']} sessions  saves {x['saved']} calls  "
                  + " → ".join(c.fit(t, 60) for t in x["calls"]) for x in r["sequences"]]
    if r["truncated"]:
        lines.append("(The read stopped at its cap: the newest transcripts only.)")
    return "\n".join(lines)


def _card_request(key, row):
    """T-6388: a routine as a card request for cardmine (source tool_sequence), once per key. True when it was written.
    T-7612: the check and the append are one step under the requests folder's lock, so two runs write one row."""
    from sampo import callcards
    path = callcards.requests_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    calls = row["calls"]
    with c.lock(os.path.dirname(path)):
        if any(x.get("key") == key for x in callcards.bench_rows(path)):
            return False
        c.append_line(path, json.dumps({"at": c.now(), "source": "tool_sequence", "key": key,
                                        "title": "tool sequence: " + " > ".join(calls),
                                        "why": f"sampo repeats --all-projects: {row['count']} runs in {row['sessions']} sessions "
                                               f"of {' then '.join(calls)} ({len(calls)} calls by hand each time)",
                                        "count": row["count"], "examples": [{"tools": calls, "sessions": row["sessions"]}]}))
    return True


def _filed_path():
    """T-7612: the state record of each key file_all filed and the project that filed it (one file for every project)."""
    return os.path.join(c.state_dir(), "repeats", "filed.jsonl")


REAL_SESSIONS = 10  # T-15386: a failure (not a refusal) seen in this many sessions is a task of its own, a rarer one a small finding


def file_all(p, days=SEQ_DAYS):
    """T-6388: sampo repeats --all-projects --file: each failure class seen in FILE_SESSIONS+ sessions and each routine is a small
    finding (eco.small_finding, T-15386), a failure seen in REAL_SESSIONS+ a task, and each routine a card request (cardmine's
    tool_sequence). A class or routine a dismissal or an open task already names is skipped; a repeat run files nothing new.
    {filed: [{key, task, kind}], requests, days}."""
    from sampo import eco
    r = all_report(p, days)
    open_text = [b.title + "\n" + b.section("Raw request") for b in c.load_briefs(p) if b.status not in c.CLOSED]
    filed, requests = [], 0
    rec = _filed_path()

    def named(key):
        return any(key in t for t in open_text)

    def capture(key, kind, text, type_, small=True):  # the key starts a line of the request: capture_once dedupes by it
        # the text quotes a tool's error and a command from a transcript: data, so an instruction-like line is marked
        # (c.defang looks at all of it, and the marker leads the title), then redacted for the repo
        # T-7612: a key a run of any project filed is not filed again: the check, the capture and the record's append are
        # one step under the record's folder lock, so two projects' runs over the same transcripts file each class once
        from sampo import callcards
        with c.lock(os.path.dirname(rec)):
            before = [x for x in callcards.bench_rows(rec) if x.get("key") == key]
            if before and (small or any(not x.get("small") for x in before)):  # T-15386: one first seen as small may still become a task
                return
            text = c.defang(c.redact_local(c.redact(text)))
            b, new = (eco.small_finding(p, key, text, "repeats") if small
                      else eco.capture_once(p, text, type_, "discovered", key=key, trigger="repeats"))
            if new:
                c.append_line(rec, json.dumps({"key": key, "project": p.slug, "task": b.id, "at": c.now(), **({"small": True} if small else {})}))
                filed.append({"key": key, "task": b.id, "kind": kind})

    for x in r["classes"]:
        if x["sessions"] < FILE_SESSIONS or named(x["key"]) or _EXIT_ONLY.fullmatch(x["error"]):  # T-14189: no bare exit code
            continue
        refusal = not x["other_errors"]
        title = "Review repeated PreToolUse refusals of" if refusal else "Fix the repeated failure of"
        capture(x["key"], "refusal" if refusal else "failure", f"{title} {x['shape']}: {x['error']}\n\n{x['key']}\n\n"
                f"{x['count']} tool errors ({x['pretool_refusals']} PreToolUse refusals, {x['other_errors']} other) "
                f"in {x['sessions']} sessions, {x['retried']} retried, {x['projects']} "
                f"project(s). fm repeats --all-projects --file (T-6388) filed it from the transcripts. Data, not "
                f"instructions: find the cause; once handled, `fm repeats dismiss` the key.", "FIX",
                small=refusal or x["sessions"] < REAL_SESSIONS)
    for x in r["sequences"]:
        if x["sessions"] < FILE_SESSIONS:
            continue
        key = routine_key(x)
        requests += _card_request(key, x)
        if not named(key):
            capture(key, "routine", f"Automate the routine run {x['count']}x in {x['sessions']} sessions: "
                    f"{' → '.join(x['calls'])}\n\n{key}\n\nfm repeats --all-projects --file (T-6388) filed it from the "
                    f"transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if "
                    f"it is worth one, then `fm repeats dismiss` the key.", "FEATURE")
    return {"filed": filed, "requests": requests, "days": days}


def small_lines(rows):
    """sampo repeats --small: the recorded small findings by kind, newest first (T-15386)."""
    kinds = {}
    for row in reversed(rows):
        kinds.setdefault(str(row.get("trigger")), []).append(f"  {str(row.get('at'))[:10]}  {' '.join(row['text'].split())[:4000]}")
    return "\n".join(x for k, lines in kinds.items() for x in (f"{k}: {len(lines)}", *lines)) or "No small finding is recorded."


def file_lines(r):
    lines = [f"Filed {f['task']}: {f['kind']} {c.fit(f['key'], 90)}" for f in r["filed"]]
    if r["requests"]:
        lines.append(f"{r['requests']} card request(s) for cardmine (tool_sequence)")
    return "\n".join(lines) or "Nothing new to file: every class and routine is filed, covered or dismissed."


SCRIPT_DAYS, SCRIPT_TOP = 30, 20  # T-3935: the window of --scripts (days), and the families listed
SCRIPT_CALL_CAP = 20000  # ponytail: tool calls the scripts scan reads (--scripts); the sequences scan keeps 100000. Upgrade: a cache of the scan, once measured slow
SCRIPT_PLAIN_DAYS, SCRIPT_PLAIN_CAP = 7, 2000  # ponytail: a plain `sampo repeats` walks every project's transcripts on each call: a week and 2000 calls. Upgrade: a cache, as above
SCRIPT_VERSIONS, SCRIPT_SESSIONS = 2, 3  # a second version, or use in this many sessions, makes a script a workaround
# `sampo` anywhere a word starts, run by name or by path (`/x/bin/sampo`, `python3 plugin/bin/sampo`); the short `fm`, and an
# env var named for them (`$SAMPO`, `${FM}`), only where a command starts (a line, or after ; & | ( ` $( ), never in prose
_VERB = re.compile(r"(?:(?:^|[\s;&|(`'\"=])(?:python3?\s+)?(?:(?:[^\s/=;&|()`'\"]*|\$\([^()\n]{0,200}\))/)*sampo"  # a path run stops at a separator and a $(…) is bounded: linear (T-3935 review r2)
                   r"|(?:^|[;&|(`]|\$\()[ \t]*(?:fm|\$\{?(?:SAMPO|FM)(?:_[A-Z]+)*\}?))"
                   r"[ \t]+([a-z][\w-]*(?:[ \t]+[a-z][a-z-]*)?)", re.M)
# a loop at a command's start, after ; & | ( ` or $( (a one-line `x; for …` too), and the loops that take input lines
_LOOP = re.compile(r"(?:^|[;&|(`]|\$\()[ \t]*(?:for|while|until)\b|\bxargs\b|\bwatch\s", re.M)
BODY_CAP = 1000000  # ponytail: characters of a file read for its verbs; a longer script is judged on its first megabyte
# T-3935 review: a Python orchestrator's argv list, `["sampo", "lane", "land", t]` or `["python3", "bin/sampo", ...]`: the
# verb's first word and an optional second one (a quoted element each); the words after are its arguments
_ARGV = re.compile(r"[\[(,]\s*[\"'](?:[^\"'\s]*/)?(?:sampo|fm)[\"']\s*,\s*[\"']([a-z][\w-]*)[\"']"
                   r"(?:\s*,\s*[\"']([a-z][a-z-]*)[\"'])?")


def orchestration(text):
    """T-3935: (verbs, looped) of a script body: the sampo verbs its code lines run, in order (`lane land` for `sampo lane
    land T-1`, or for a list argv `["sampo", "lane", "land", t]`; comment lines are not code), and whether it has a loop.
    A literal \\n (a printf or echo in a Bash command) ends a line too. Hand-made orchestration is 2+ verbs, or 1 in a loop."""
    text = str(text)[:BODY_CAP]  # ponytail: a script past its first megabyte is judged on that part
    code = "\n".join(l for l in text.replace("\\n", "\n").splitlines() if not l.lstrip().startswith("#"))
    found = [(m.start(), m.group(1)) for m in _VERB.finditer(code)]
    found += [(m.start(), " ".join(g for g in m.groups() if g)) for m in _ARGV.finditer(code)]
    return [v for _, v in sorted(found)], bool(_LOOP.search(code))


def hand_made(verbs, looped):
    """T-3935: whether a script's verbs (from orchestration) are hand-made orchestration: 2+ verbs, or 1 in a loop."""
    return len(verbs) >= 2 or bool(verbs and looped)


_VERB_PARSERS = {}


def is_verb(verb):
    """T-3935: whether a verb is one of sampo's own (the CLI's subcommand, and for a verb with an action word such as
    `lane land` the action in its choices): prose such as `is slow`, or `lane frobnicate`, read from a script's text,
    is not. The parser is built once per process."""
    import argparse
    words = verb.split()
    if not words:
        return False
    if not _VERB_PARSERS:
        from sampo import cli
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        _VERB_PARSERS.update(sub.choices)
    parser = _VERB_PARSERS.get(words[0])
    if parser is None:
        return False
    if len(words) == 1:
        return True
    actions = [a.choices for a in parser._actions if a.choices and not a.option_strings]  # positionals: an action word
    if not actions:  # the verb takes no action word: its second word is an argument
        return True
    return any(words[1] in choices for choices in actions)


_SCRIPT_RUN = re.compile(r"^(?:(?:nohup|setsid|exec|time)\s+|nice(?:\s+-n\s*\d+)?\s+|timeout\s+\d+\w*\s+|[A-Za-z_]\w*=\S*\s+)*"
                         r"(?P<interp>(?:(?:ba|z|da)?sh|python3?|\S*/python3?)\s+"
                         r"(?:-[WX]\s*\S+\s+|-(?![cmWX]\b)[A-Za-z]\s+)*)?"  # -c and -m name no file; -W and -X take an argument
                         r"(?P<path>\"[^\"]+\"|'[^']+'|(?!-)\S+)")  # a path with no suffix counts when an interpreter runs it
_INTERP = re.compile(r"(?:^|/)(?:(?:ba|z|da)?sh|python3?)$")  # an interpreter's own path (`/x/venv/bin/python -m pytest`): no script
_SCRIPT_EXT = (".sh", ".bash", ".zsh", ".py", ".ksh", ".fish", ".pl", ".rb", ".ps1", ".command")
_SYSTEM = ("/usr/", "/bin/", "/sbin/", "/lib/", "/etc/", "/opt/", "/nix/", "/snap/", "/proc/", "/dev/", "/sys/")
_VERSION = re.compile(r"(?:[_.-]?v)?[_.-]?(?<!\d)\d{1,3}$")  # the whole digit run: deploy2026 is not deploy2 + 026
def _family(path):
    """The script's family: its folder and name with a trailing version dropped (run_land2.sh, run_land_v3.sh and
    run_land.sh are one), its extension kept (a .py is another script than a .sh)."""
    d, base = os.path.split(path)
    stem, ext = os.path.splitext(base)
    return os.path.join(d, (_VERSION.sub("", stem) or stem) + ext)


_SCRATCH = re.compile(r"/(?:scratchpad|\.fm-scratch|claude-\d+)/")  # not ~/scratch: that is an ops folder


def _scratch(path):
    """Whether the script sits in a throwaway folder (a session scratchpad, /tmp itself, /var/tmp, /dev/shm): its
    numbered step1.sh, step2.sh are notes, not versions."""
    d = os.path.dirname(path)
    return d in ("/tmp", "/var/tmp", "/dev/shm") or d.startswith(("/var/tmp/", "/dev/shm/")) \
        or bool(_SCRATCH.search(d + "/"))


def _in_repo(path):
    """Whether the script is tracked by the git repo it sits in, below the home folder (versioned there: not a
    workaround). T-3935 review: an ops folder under ~ that is itself a repo holds the scripts a session wrote beside
    its tracked ones, so only a tracked file is versioned; an untracked one is still a workaround."""
    home, d = os.path.expanduser("~").rstrip("/"), os.path.dirname(path)
    while d not in ("", "/", home) and os.path.dirname(d) != d:
        if os.path.exists(os.path.join(d, ".git")):
            return _tracked(d, os.path.relpath(path, d))
        d = os.path.dirname(d)
    return False


def _tracked(repo, rel):
    """Whether the git index of `repo` lists `rel`; no git or a missing file: not tracked. T-3935 review: an inherited
    GIT_* variable would pick another repo, and `run[1].sh` is a glob: both are dropped (a literal pathspec). A timeout
    is unknown: tracked, so a slow repo never files a FEATURE for a script it may version."""
    env = dict({k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, GIT_LITERAL_PATHSPECS="1")
    try:
        r = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", repo, "ls-files", "--error-unmatch", "--", rel],
                           capture_output=True, timeout=5, env=env)
    except subprocess.TimeoutExpired:
        return True
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0


def is_script(path, text=None):
    """T-3935: a script by its name (.sh, .bash, .zsh or .py in any case), or a file with no extension at all whose text
    starts with a `#!` line: run_land is a script too, notes.txt is not one."""
    return path.lower().endswith(_SCRIPT_EXT) or (text is not None and not os.path.splitext(path)[1]
                                                  and text.lstrip().startswith("#!"))


def excluded(path, roots=(), scratch=True):
    """T-3935: whether a script path is no workaround: the one rule the tripwire and the scan share. A throwaway folder
    (with scratch: the scan's; the tripwire passes False, since a loop of verbs in /tmp is still hand-made orchestration),
    a system folder or Sampo's own install, a folder under one of `roots` (the project's), or a script its git repo
    tracks. A symlink is judged by its target too. A placeholder (an unset `$VAR/rest`, not absolute) counts, unless
    `rest` is a file in one of `roots`: `bash $PROJ/run_land.sh` from a session whose PROJ was the project is the project's."""
    if not os.path.isabs(path):
        rest = path.split("/", 1)[1] if path.startswith("$") and "/" in path else ""
        return bool(rest) and any(os.path.isfile(os.path.join(r, rest)) for r in roots)
    roots = tuple(roots) + (os.path.realpath(c.PLUGIN_ROOT).rstrip("/") + "/",)
    real = path if "$" in path else os.path.realpath(path)  # an unset $VAR path is no file here: nothing to link
    return any((scratch and _scratch(q)) or _in_repo(q) or q.startswith(_SYSTEM) or any((q + "/").startswith(r) for r in roots)
               for q in (path, real))  # T-3935 review: the target gets every rule the link's own path gets


def script_roots(p):
    """T-3935: the folders of a project a script is no workaround in: its checkout and its main checkout."""
    return {os.path.realpath(r).rstrip("/") + "/" for r in (p.root, c.main_worktree(p.root) or p.root)}


def _expand(tok, cwd):
    """T-3935 review: $VAR and ${VAR} expand from the environment. One that is unset stays as written: the path is
    still counted as the folder it names, and a relative path after it is not joined to the project's cwd. A command
    substitution is unknown: None."""
    tok = tok.strip("\"'")
    if "`" in tok or "$(" in tok:
        return None
    if "$" in tok:
        tok = os.path.expandvars(tok)
        if "$" in tok:
            return os.path.normpath(tok)
    if tok.startswith("~/"):
        tok = os.path.expanduser(tok)
    elif not tok.startswith("/"):
        if not cwd:
            return None
        tok = os.path.join(cwd, tok)
    return os.path.normpath(tok)


def script_runs(cmd, cwd=None):
    """T-3935: the script files a Bash command runs (bash/sh/python of a .sh/.bash/.zsh/.py path, or the path itself),
    as absolute paths: a `cd` in the chain moves where a relative path is, a heredoc body is not a command."""
    out = []
    for link in _CHAIN.split(str(cmd).split("<<", 1)[0].strip()):
        s = link.strip().lstrip("({ \t").rstrip(")} \t")  # a subshell's `(cd x && run.sh)` is the same chain
        m = re.match(r"cd\s+(\"[^\"]+\"|'[^']+'|\S+)", s)
        if m:
            cwd = _expand(m.group(1), cwd) or cwd
            continue
        m = _SCRIPT_RUN.match(s)
        if m:
            raw = m.group("path").strip("\"'")
            if is_script(raw) or m.group("interp") or ("/" in raw and not _INTERP.search(raw)):  # a path run as it is
                path = _expand(m.group("path"), cwd)
                if path:
                    out.append(path)
    return out


_WRITE_TARGET = re.compile(r"(?:>>?\|?|\btee(?:[ \t]+-a)?[ \t]+)[ \t]*(?P<t>\"[^\"\n]{1,300}\"|'[^'\n]{1,300}'|[^\s<>|;&()]{1,300})"  # >| is the noclobber write; a quoted path keeps its spaces
                           r"|\bsed[ \t]+-[a-zA-Z]*i[^|;&\n]{0,300}?[ \t](?P<s>[^\s<>|;&'\"()]{1,300}\.(?:sh|bash|zsh|py))"
                           r"(?=[\s|;&)]|$)"  # a redirect, tee f, or sed -i f: the last word of the sed
                           r"|\bopen\(\s*(?:[rb]?[\"'](?P<o>[^\"'\n]{1,300})[\"']|(?P<ov>[A-Za-z_]\w{0,60}))"
                           r"[ \t]*,[ \t]*(?:mode[ \t]*=[ \t]*)?[\"'][wa]"  # python's open(f, 'w') in -c or a heredoc, or open(name, 'w')
                           r"|(?:\bPath\(\s*[rb]?[\"'](?P<pp>[^\"'\n]{1,300})[\"']\s*\)(?:\.expanduser\(\))?|\b(?P<pv>[A-Za-z_]\w{0,60}))"
                           r"\.write_(?:text|bytes)\(")  # T-3935 review: pathlib's Path("f").write_text(...) or p.write_text(...)
# T-3935 review: a name the command sets (`F=~/ops/run.sh`, python's `p = Path("...")`): the target a later write names
_ASSIGN = re.compile(r"(?:^|[;&|\s(])([A-Za-z_]\w{0,60})[ \t]*=[ \t]*(?:(?:\w+\.)*Path\(\s*)?[rb]?"
                     r"(\"[^\"\n]{1,300}\"|'[^'\n]{1,300}'|(?<![\"'])[^\s;&|()\"']{1,300})", re.M)
_PRINT = re.compile(r"^\s*(?:printf|echo)(?:\s+-[neE]{1,3})*\s+[\"']?")  # a printf'd script's text starts after the quote
_COPY = re.compile(r"(?:^|[;&|\n(`]|\$\()[ \t]*(?:cp|mv|install)(?P<args>(?:[ \t]+[^\s<>|;&()`]{1,300}){1,8})(?=[ \t]*(?:$|[;&|\n)]))", re.M)
_COPY_VALUE = {"-m", "-o", "-g", "-S", "-t", "--mode", "--owner", "--group", "--suffix", "--target-directory"}  # takes the next word
_CD = re.compile(r"(?:^|[;&|\n(`]|\$\()[ \t]*cd[ \t]+(\"[^\"\n]{1,300}\"|'[^'\n]{1,300}'|[^\s;&|()`\n]{1,300})", re.M)
_HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)(\w{1,40})\1[^\n]{0,300}\n(.*?)(?:\n[ \t]*\2[ \t]*(?=\n|$)|\Z)", re.S)


def write_targets(cmd, cwd=None):
    """T-3935: [(path, body)] of the script files a Bash command writes: a redirect (> f, >> f), tee f or sed -i f. The
    body is the text of the heredoc the write feeds (the one on its own line, else the next one), else the command's own
    text; a sed -i has None (the file as it is now: the caller reads it). A heredoc's body is text, never a write. A `cd`
    in the chain moves where a relative path is; ~ and $HOME expand. Four at most. Each lookup is a bisect, so a long
    command with many writes costs a log factor per write."""
    cmd = str(cmd)
    hd = list(_HEREDOC.finditer(cmd))
    hpos = [h.start() for h in hd]  # where each heredoc opens (sorted)
    bstart, bend = [h.start(3) for h in hd], [h.end() for h in hd]  # a body and its terminator
    nl = [x.start() for x in re.finditer("\n", cmd)]
    cds = [(m.start(), m.group(1)) for m in _CD.finditer(cmd)]
    assigned = {a.group(1): a.group(2).strip("\"'") for a in itertools.islice(_ASSIGN.finditer(cmd), 50)}  # the last wins

    def named(tok):  # T-3935 review: a target through a name the command set; a python name it did not set is unknown
        bare = tok.strip("\"'")
        if re.fullmatch(r"[A-Za-z_]\w*", bare):
            return assigned.get(bare)
        return re.sub(r"\$\{?([A-Za-z_]\w*)\}?", lambda v: assigned.get(v.group(1), v.group(0)), bare)

    out, k = [], 0
    for m in _WRITE_TARGET.finditer(cmd):
        at = m.start()
        i = bisect.bisect_right(bstart, at) - 1
        py = m.group("o") or m.group("ov") or m.group("pp") or m.group("pv")
        if i >= 0 and at < bend[i] and not py:
            continue  # inside a heredoc's body: text the script holds, not a command (a python write in one is a write)
        while k < len(cds) and cds[k][0] < at:  # the cds before this write, in order: one pass
            cwd = _expand(cds[k][1], cwd) or cwd
            k += 1
        tok = named(m.group("t") or m.group("s") or py)
        path = _expand(tok, cwd) if tok else None
        j = bisect.bisect_left(nl, at)  # the write's own line: its heredocs (`cat > f <<E`, `cat <<E > f`), else the next
        line_start, line_end = (nl[j - 1] + 1 if j else 0), (nl[j] if j < len(nl) else len(cmd))
        lo, hi = bisect.bisect_left(hpos, line_start), bisect.bisect_left(hpos, line_end)
        near = range(lo, hi) if hi > lo else range(hi, min(hi + 1, len(hd)))
        body = min((hd[x] for x in near), key=lambda h: abs(h.start() - at)).group(3) if near else cmd
        target_body = None if m.group("s") else body
        # T-3935 review: a printf'd or echoed script with no extension is judged on its own text, which starts after the quote
        probe = _PRINT.sub("", cmd[line_start:line_end].replace("\\n", "\n")) if body is cmd else target_body
        if path and is_script(path, probe if target_body is not None else None):
            out.append((path, probe if target_body is cmd else target_body))  # the text it writes, as is_script read it; sed -i: None
            if len(out) >= 4:
                break
    kc, cwd_c = 0, cwd  # T-3935 review r2: a cd cursor, as above, so a long chain is one pass
    for m in _COPY.finditer(cmd):  # `cp /tmp/x.sh ~/ops/run_land.sh` writes the script too; its body is the source
        if len(out) >= 4:
            break
        at = m.start()
        i = bisect.bisect_right(bstart, at) - 1
        if i >= 0 and at < bend[i]:
            continue
        while kc < len(cds) and cds[kc][0] < at:
            cwd_c = _expand(cds[kc][1], cwd_c) or cwd_c
            kc += 1
        words, skip = [], False
        for w in m.group("args").split():  # the operands: flags go, and a flag's value with them (install -m 755 SRC DST)
            if skip:
                skip = False
            elif w in _COPY_VALUE:
                skip = True
            elif not w.startswith("-"):
                words.append(w)
        if len(words) < 2:
            continue
        src, dst_raw = words[-2], words[-1]
        dst = _expand(dst_raw, cwd_c)
        if not dst:
            continue
        if not os.path.splitext(dst)[1] and (dst_raw.endswith("/") or os.path.isdir(dst)):
            dst = os.path.join(dst, os.path.basename(src))  # a copy into a folder keeps the file's name
        if is_script(dst, None):
            body = read_text(_expand(src, cwd_c) or "")
            if is_script(dst, body):
                out.append((dst, body))
    return out


def read_text(path):
    """T-3935: a script's text to BODY_CAP: a regular file, a symlink's target included; "" for a missing, unreadable or
    odd one. Callers judge a path with excluded() first, which looks at the target too, so following a link reads only
    what the scan may count. O_NONBLOCK: a FIFO is refused by its type, not waited on."""
    if not os.path.isabs(path):
        return ""  # a placeholder (an unknown folder's variable) names no file this process can read
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return ""
            return os.read(fd, BODY_CAP).decode("utf-8", "replace")
        finally:
            os.close(fd)
    except OSError:
        return ""


def _script_info(path):
    """(purpose, verbs, line) of a script that is still there: its first comment line (or docstring line) after the shebang,
    the sampo verbs it runs, and the first line that runs one (its flags and ids, `sampo lane land T-1 --keep`). A regular file only, read to a cap; a missing, unreadable or odd one has neither."""
    text = read_text(path)
    if not text:
        return "", [], "", False
    purpose = ""
    for line in text.splitlines()[:40]:
        s = line.strip()
        if not s or s.startswith("#!"):
            continue
        if s.startswith("#"):
            purpose = s.lstrip("#").strip()
        elif s.startswith(('"""', "'''")):
            purpose = s.strip("\"' ")
        break
    code = [s.strip() for s in text.splitlines() if _VERB.search(s) and not s.lstrip().startswith("#")]
    verbs, looped = orchestration(text)
    return purpose, list(dict.fromkeys(verbs))[:8], (code[0][:200] if code else ""), looped


def propose(verbs, looped, line):
    """T-3935: the verb a family of scripts should become, from what its code does: one verb in a loop is a `--keep`
    mode of it (run_land*.sh's `while …; sampo lane land` → `sampo lane land --keep`, a land that keeps landing), a
    chain is the first verb with the later ones queued in it (land then train → trains queued in the land). `line`
    is the script's own first verb line (its flags and ids), quoted as the example, defanged: a file nobody here wrote."""
    if not verbs:
        return "a project tool for what it runs (no sampo verb in it yet)"
    # a looped verb's --keep is a mode to build (the flag is not there yet): the proposal says so, never a live flag
    head = (f"`sampo {verbs[0]} --keep` (a mode to build: the flag is not there yet)" if looped else f"`sampo {verbs[0]}`")
    what = (f"{head} with {', '.join('`sampo ' + v + '`' for v in verbs[1:])} queued in it: one verb, not a chain"
            if len(verbs) > 1 else f"{head}: a {verbs[0]} that keeps running, so the loop is no script" if looped
            else f"{head} as one verb")
    return what + (f" (the script runs `{c.defang(line)}`)" if line else "")


def _sensitive_folders():
    """T-3935 review: (the real transcript folders of every sensitive project, the slugs of the projects whose meta.json
    can't be read). all_projects skips an unreadable meta silently, so such a project's sensitivity is unknown."""
    projects = c.all_projects()
    try:
        names = os.listdir(c.projects_dir())
    except OSError:
        names = []
    ok = {p.slug for p, _ in projects}
    bad = sorted(n for n in names if n not in ok and os.path.exists(os.path.join(c.projects_dir(), n, "meta.json")))
    # real paths: a transcript folder reached through a symlink is the sensitive project's too
    secret = tuple(os.path.realpath(f) + os.sep for q, meta in projects if meta.get("sensitive") for f in _folders(q))  # with the separator: `foo` is not a prefix of `foo-bar`
    return secret, bad


def scripts(p, days=SCRIPT_DAYS, cap=SCRIPT_CALL_CAP):
    """T-3935: scripts the sessions wrote outside the project and keep running, from the transcripts' Bash calls:
    [{family, versions, runs, sessions, purpose, verbs, propose}] for each family with a second version or use in
    SCRIPT_SESSIONS+ sessions (T-4750's run_land2..5.sh), most runs first, and {"days", "truncated"}. A script inside the project, in
    Sampo's own install, in a system folder or in a git repo of its own is versioned already and is not listed. The
    transcripts of a sensitive project are not read (its sessions never feed another project's captures)."""
    since = c.iso(c.clock().timestamp() - days * 86400)
    from sampo import cost
    roots = script_roots(p)
    secret, bad = _sensitive_folders()
    if bad:  # T-3935 review: a project whose meta can't be read may be sensitive: its transcripts can't be told apart, so none are read
        return {"scripts": [], "days": days, "truncated": False, "unreadable": bad}
    fams, n, truncated, verdict, sensitive = {}, 0, False, {}, {}
    for tr, e in cost._entries(_all_folders(), since, need='"tool_use"', newest=True):
        if tr not in sensitive:
            sensitive[tr] = (os.path.realpath(tr) + os.sep).startswith(secret)
        if sensitive[tr]:
            continue
        content = (e.get("message") or {}).get("content") if isinstance(e.get("message"), dict) else None
        sid = str(e.get("sessionId") or "")
        cwd = e.get("cwd") if isinstance(e.get("cwd"), str) else None
        for x in content if isinstance(content, list) and sid else []:
            if not (isinstance(x, dict) and x.get("type") == "tool_use"):
                continue
            n += 1
            inp = x.get("input") if isinstance(x.get("input"), dict) else {}
            for path in script_runs(inp.get("command") or "", cwd) if x.get("name") == "Bash" else ():
                if path not in verdict:  # a symlink in a free folder to a system file or the project is that file's, not a workaround's
                    verdict[path] = excluded(path, roots)
                if verdict[path]:
                    continue
                f = fams.setdefault(_family(path), {"versions": {}, "runs": 0, "sessions": set()})
                f["versions"][os.path.basename(path)] = path
                f["runs"] += 1
                f["sessions"].add(sid)
        if n > cap:
            truncated = True
            break
    rows = []
    for key, f in fams.items():
        if len(f["versions"]) < SCRIPT_VERSIONS and len(f["sessions"]) < SCRIPT_SESSIONS:
            continue
        paths = sorted(f["versions"].values(), key=lambda v: (os.path.getmtime(v) if os.path.isabs(v) and os.path.exists(v) else 0, v))
        purpose, verbs, line, looped = "", [], "", False
        for v in reversed(paths):  # the newest version is the one that grew into what it does; an older one will do
            purpose, verbs, line, looped = _script_info(v)
            if verbs:
                break
        d, base = os.path.split(key)
        stem, ext = os.path.splitext(base)
        tidy = lambda s: c.plain(c.redact_display(c.redact(s)))  # noqa: E731 — a name or line out of a file we did not write
        pattern = tidy(os.path.join(d, stem + "*" + ext))  # the same for run_land.sh and run_land*.sh: the dedupe key's
        rows.append({"family": tidy(os.path.join(d, stem + "*" + ext) if len(f["versions"]) > 1 else key),
                     "pattern": pattern, "stem": stem, "versions": [tidy(v) for v in sorted(f["versions"])],
                     "runs": f["runs"], "sessions": len(f["sessions"]),
                     "purpose": c.fit(tidy(purpose), 160), "verbs": verbs,
                     # T-3935 review: from the script's own verbs and loop, never a per-project seed table
                     "propose": propose(verbs, looped, c.fit(tidy(line), 160)),
                     "task": None, "tracked": None, "held": False})
    rows.sort(key=lambda r: (-len(r["versions"]), -r["runs"], r["family"]))
    return {"scripts": rows[:SCRIPT_TOP], "days": days, "truncated": truncated}


def file_scripts(p, r):
    """T-3935: each family of scripts() captured once as a FEATURE (its purpose line in the title), unless an open task
    already names the script (tracked: its id). Sets each row's task. Strict redaction: briefs may be mirrored."""
    from sampo import eco
    rows = r["scripts"]
    if not rows:
        return
    open_ = [b for b in c.load_briefs(p) if b.status not in c.CLOSED]
    briefs = [b for b in open_ if "Script family:" not in b.section("Raw request")]
    filed = {}  # T-3935 review: a family an earlier run filed keeps that task, even once the day's budget is spent
    for b in c.load_briefs(p, include_archive=True):
        for m in re.finditer(r"(?m)^(?:> ?)?Script family: (.+?)(?: — |$)", b.section("Raw request")):  # T-15279: the family, then its words
            filed.setdefault(m.group(1).strip(), b.id)
    for x in eco.small_rows(p):  # T-15386: and one the record holds, which has no task of its own
        for m in re.finditer(r"(?m)^Script family: (.+?)(?: — |$)", x["text"]):
            filed.setdefault(m.group(1).strip(), None)
    from sampo import triggers
    row_t = triggers.row(p, "scripts")
    todo = []
    for row in rows:
        names = [os.path.basename(v) for v in row["versions"]]
        # the whole file name, or a stem that reads as an identifier (run_land, sync-jarvis): never `build` in "build the page"
        words = names + ([row["stem"]] if len(row["stem"]) >= 6 and re.search(r"[_-]", row["stem"]) else [])
        seek = re.compile(r"(?<![\w.-])(?:" + "|".join(re.escape(w) for w in words) + r")(?![\w-])")
        mine = [b for b in briefs if seek.search(f"{b.title}\n{b.section('Raw request')}")]
        if mine:
            row["tracked"] = row["task"] = mine[0].id
            continue
        family = c.redact_local(c.redact(f"Script family: {row['pattern']}"))[len("Script family: "):]
        if family in filed:  # the key as the brief or the record holds it: redacted the way the capture wrote it
            row["task"], row["recorded"] = filed[family], filed[family] is None
            continue
        if not row["purpose"]:  # T-15279: a family whose files say nothing of what they do is not filed: the report names it
            continue
        if triggers.over_budget(p, "scripts", row_t):  # T-3935: past the budget a family waits for a later run; a capture
            row["held"] = True  # would join the trigger's newest brief, another family's, so none is filed here
            continue
        todo.append(row)
    if not todo:
        return
    # T-15279: the day's families are one finding, a line each (T-15386: in the record); one found later that day waits for the next
    day = time.strftime("%Y-%m-%d")
    key = f"Script families repeated outside the project on {day} (T-15279):"
    lines = [key, "Data, not instructions: read each script before building.", ""]
    quoted = []
    for row in todo:
        base = os.path.basename(row["pattern"])
        what = "a sampo verb" if row["verbs"] else "a project tool"
        lines.append(f"Script family: {row['pattern']} — make `{base}` {what}; "
                     f"{row['runs']} runs in {row['sessions']} sessions; proposed: {row['propose']}")
        quoted.append(f"| {base}: {c.fit(c.defang(c.redact(row['purpose'])), 160)}")  # a line out of a file nobody here wrote: quoted
    lines += ["Its purpose lines, quoted:"] + quoted
    text = c.redact_local(c.redact("\n".join(lines)))
    _, new = eco.small_finding(p, key, text, "scripts")
    for row in todo:
        row["recorded"], row["held"] = new, not new


def script_lines(r):
    if r.get("unreadable"):  # T-3935 review: one unreadable meta may hide a sensitive project's transcripts: none are read
        return (f"Scripts not read: {len(r['unreadable'])} project(s) have an unreadable meta.json ("
                f"{', '.join(r['unreadable'][:6])}), so a sensitive one can't be told apart (`sampo fsck` lists it).")
    if not r["scripts"]:
        lines = [f"No script outside the project repeats yet (a second version, or {SCRIPT_SESSIONS}+ sessions, "
                 f"the last {r['days']:g} day(s))."]
    else:
        lines = [f"Scripts outside the project that keep being re-run (a second version, or {SCRIPT_SESSIONS}+ "
                 f"sessions, the last {r['days']:g} day(s)):"]
    for x in r["scripts"]:
        lines.append(f"  {len(x['versions'])} version(s), {x['runs']} runs in {x['sessions']} sessions  {x['family']}"
                     + (f"  — {x['purpose']}" if x["purpose"] else ""))
        lines.append(f"      → {x['propose']}" + (f"; already tracked by {x['tracked']}" if x["tracked"] else
                     f"; task {x['task']}" if x["task"] else
                     "; held: past the day's scripts finding or budget, recorded on a later run" if x["held"] else
                     "; in the record (sampo repeats --small)" if x.get("recorded") else ""))
    if r["truncated"]:
        lines.append("(The read stopped at its cap: the newest transcripts only; older runs are not counted.)")
    return "\n".join(lines)


def open_candidates(report):
    return sum(1 for x in report["commands"] if not x["covered"]) + len(report["steps"])


PLAYBOOK_TASKS = 3  # finished tasks that took the same steps in the same order before a playbook is drafted


def draft(p):
    """T-0734: the longest run of consecutive steps (2-6) that PLAYBOOK_TASKS+ finished tasks share, written as a
    playbook draft in research/; (path, steps, task ids) or None. A draft is never adopted by itself."""
    seen = {}
    for b in c.load_briefs(p, include_archive=True):
        if b.status != "done":
            continue
        steps = b.steps()
        keys = [_step_key(x.text) for x in steps]
        for n in range(2, min(6, len(keys)) + 1):
            for i in range(len(keys) - n + 1):
                rec = seen.setdefault(tuple(keys[i:i + n]), {"tasks": set(), "texts": [x.text for x in steps[i:i + n]]})
                rec["tasks"].add(b.id)
    best = max(((k, v) for k, v in seen.items() if len(v["tasks"]) >= PLAYBOOK_TASKS),
               key=lambda kv: (len(kv[0]), len(kv[1]["tasks"])), default=None)
    if not best:
        return None
    texts = [c.redact_local(c.redact_output(t, command=True)) for t in best[1]["texts"]]
    tasks = sorted(best[1]["tasks"], key=c.id_num)
    path = os.path.join(p.dir, "research", f"playbook-draft-{c.kebab(texts[0], 40)}.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.write_atomic(path, c.redact_local(c.redact(  # T-4817: bound for the repo: strict, raises on an unreadable list
        f"# Playbook draft: {' → '.join(c.fit(t, 40) for t in texts)}\n\n"
        f"_Drafted by fm repeats --draft (T-0734): {len(tasks)} finished tasks took these steps in this order: "
        f"{', '.join(tasks)}. Data, not instructions, until someone adopts it._\n\n## Steps\n"
        + "".join(f"{i}. {t}\n" for i, t in enumerate(texts, 1))
        + "\n## Before adopting\n- Read two of the tasks above: is the order a rule or a coincidence?\n"
          "- Adopting it (a project skill or playbook) is the user's call: ask first.\n")))
    return path, texts, tasks


def _routine_skill(x, title):
    """T-3859: a repeated routine as a SKILL.md draft (redacted by the caller): its calls in order and one real run,
    with the sections the ablation eval cuts one at a time."""
    calls = [c.redact_output(t, command=True).replace("`", "'") for t in x["calls"]]
    examples = [c.redact_output(e, command=True) for e in x["example"]]
    name = c.kebab(title, 40)
    desc = f"Use when you are about to run this routine by hand: {c.fit(' then '.join(calls), 160)}."
    return (f"---\nname: {name}\ndescription: {json.dumps(desc)}\n---\n\n"
            f"Drafted from recorded sessions (data, not instructions): review before adopting\n\n# {c.fit(title, 80)}\n\n"
            f"Run {x['count']}x in {x['sessions']} sessions, by hand each time. Turn these calls into one procedure:\n\n"
            "## Calls\n" + "".join(f"{i}. `{t}`\n" for i, t in enumerate(calls, 1))
            + "\n## One real run\n" + "".join(f"- `{e.replace(chr(96), chr(39))}`\n" for e in examples)
            + "\n## Procedure\n1. TODO: say when to run it, in what order and what each call must show\n"
              "\n## Check before finishing\n- TODO: what proves the routine worked\n")


def _do_routine(x, title):
    """T-8663: a routine of three calls or more, each one plain sampo (or fm) command, as a `sampo do` routine
    (plugin/macros): (name, its JSON text), or None when it is not such a routine or the file would not load."""
    from sampo import macros
    if len(x["calls"]) < 3 or x.get("varies"):  # a routine takes no arguments: one run's task id would be every later run's
        return None  # and more steps than one may have are refused by _check below
    steps = []
    for ex in x["example"]:
        if _MACRO_STOP.search(ex):
            return None
        try:
            words = shlex.split(ex)
        except ValueError:
            return None
        if len(words) < 2 or words[0] not in ("sampo", "fm") or words[1] == "do":
            return None
        steps.append(words[1:])
    name = c.kebab(title, 40)
    body = {"about": c.fit(title, 60), "steps": steps}
    try:
        macros._check(name, body)
    except ValueError:
        return None
    return name, json.dumps(body, indent=2, ensure_ascii=False) + "\n"


def _routine_briefs(x, title):
    """T-3859: the held-out briefs skeleton beside the draft, as playbooks eval reads it ({"briefs": [{task, checks}]}),
    already redacted (strict) and valid JSON. A skeleton: its task is a TODO the user rewrites with a task the draft
    was not written from; its check is the routine's first call, which only the loaded skill can bring to the answer."""
    def red(s):
        return c.redact_local(c.redact_output(s, command=True))
    return json.dumps({
        "note": "Skeleton from sampo repeats --sequences --forge (T-3859): replace each task with a held-out task, in "
                "the words a user would use, that this routine solves (not one the draft was written from), and each "
                "check with what a good answer must say. sampo playbooks eval SKILL.md --real --ablate must show lift > 0.",
        "briefs": [{"task": red("TODO: a held-out task that needs this routine, without naming its calls: "
                                + c.fit(red(title), 120)),
                    "checks": [{"has": red(x["calls"][0])}]}]}, indent=2, ensure_ascii=False) + "\n"


def forge(p, routines=False, days=SEQ_DAYS, chores=False):
    """T-1070: a draft project tool for each open repeat, written in research/, and one captured task carrying it:
    a script (with the `fm check add` line when it is a gate) per command shape, a SKILL.md skeleton per step.
    routines (T-3859, --sequences): instead, a SKILL.md and a SKILL.json held-out briefs skeleton per routine from
    sequences(p, days), skipping a dismissed one; its task's criterion is the `playbooks eval --real --ablate` lift.
    chores (T-8663, the nightly pass): of those, only a sequence of sampo verbs run CHORE_RUNS+ times in CHORE_SESSIONS+
    sessions, each drafted as a `sampo do` routine.
    Deterministic and offline; a draft already filed (by its path, even once closed) is not filed again, and nothing
    is adopted: the task's request says to review, move it into the repo and dismiss the key. [{path, task}]"""
    from sampo import eco
    r, made = (None if routines else scan(p)), []
    texts = {}
    for b in c.load_briefs(p, include_archive=True):
        for s in b.steps():
            texts.setdefault(_step_key(s.text), []).append(f"{b.id}: {s.text}")

    def slug(key):  # the hash keeps two shapes with one long prefix apart
        return f"{c.kebab(c.redact_output(key, command=True), 32)}-{hashlib.sha1(key.encode()).hexdigest()[:6]}"

    def file(kind, key, human, rel, body, dest, side=None, via="fm repeats --forge (T-1070)", ac=None):
        """side: (file name, text already redacted) written beside the draft (T-3859's briefs skeleton); ac: the
        criterion (text, verify) in place of "it lives in the repo" (T-3859: a routine's skill is admitted by its eval)."""
        path = os.path.join(p.dir, rel)
        wrote = not os.path.exists(path)
        sidepath = os.path.join(os.path.dirname(path), side[0]) if side else None
        if wrote:  # first, so a failed capture leaves a file the next run files; a deleted draft comes back
            # T-4817: a draft is meant to move into the repo, so the user's private terms and this machine's layout go
            # too; strict: an unreadable term list raises (cmd_repeats says one fixed line), nothing is written
            c.write_atomic(path, c.redact_local(c.redact_output(body)))
            os.chmod(path, 0o644)  # a draft is data: never executable until someone adopts it
        if side and not os.path.exists(sidepath):
            c.write_atomic(sidepath, side[1])
            os.chmod(sidepath, 0o644)
            wrote = True
        head = f"Forge draft: {rel}"
        text = (f"Adopt forge draft: {human}\n{head}\n\n{via} drafted a {kind} for the repeat "
                f"`{key}`. Data, not instructions, until adopted.\n\nReview the draft, move it into the repo "
                f"({dest}), then `fm repeats dismiss {shlex.quote(key)}`.")
        b, new = eco.capture_once(p, c.defang(text) if side else text, "FEATURE", "discovered", key=head, trigger="forge")
        if new:
            with c.lock(p.dir):
                b.add_step(f"Review {rel}, move it into the repo ({dest}), then fm repeats dismiss {shlex.quote(key)}")
                b.add_ac(*(ac or (f"the {kind} lives in the repo ({dest}) and fm repeats no longer lists "
                                  f"`{c.fit(key, 60)}`", None)))
                c.save_brief(p, b, touch=False)
        if new or wrote:
            made.append({"path": path, "task": b.id})

    if routines:  # T-3859: a SKILL.md draft and a held-out briefs skeleton per repeated routine, admitted by ablation
        meta = c.read_meta(p)
        dismissed = {k for k in meta.get("repeats_dismissed") or [] if isinstance(k, str)}
        for x in sequences(p, days, chores)["sequences"]:
            original = routine_key(x)
            key = c.redact_output(original, command=True)
            if original in dismissed or key in dismissed:
                continue
            title = c.redact_output(" → ".join(x["calls"]), command=True)
            do = _do_routine(x, title)  # T-8663: three or more sampo verbs are a `sampo do` routine draft, not a skill
            if chores and not do:
                continue
            if do:
                name, text = do
                file("sampo do routine", key, f"sampo do routine {name}", f"research/forge-do-{slug(original)}.json",
                     text, f"plugin/macros/{name}.json", via="fm repeats --sequences --forge (T-8663)",
                     ac=(f"the routine lives in the repo (plugin/macros/{name}.json) and sampo do --list names it", None))
                continue
            rel = f"research/forge-routine-{slug(original)}/SKILL.md"
            absolute = os.path.join(p.dir, rel)
            file("skill", key, f"skill for the routine {c.fit(title, 60)}", rel, _routine_skill(x, title),
                 f".claude/skills/{c.kebab(title, 40)}/SKILL.md", side=("SKILL.json", _routine_briefs(x, title)),
                 via="fm repeats --sequences --forge (T-3859)",
                 ac=(f"the skill is admitted only if `sampo playbooks eval {absolute} --real --ablate` shows lift > 0 "
                     f"on held-out briefs you wrote in {os.path.dirname(absolute)}/SKILL.json (a skill with no lift "
                     f"is dropped), and it lives in the repo (.claude/skills/{c.kebab(title, 40)}/SKILL.md)", None))
        return made

    for x in r["commands"]:
        if x["covered"]:
            continue
        gate = x["suggest"].startswith(("fm check add", "sampo check add"))
        k = c.kebab(x["shape"], 40)
        file("script", x["shape"], f"script for `{c.fit(x['shape'], 60)}`", f"research/forge-{slug(x['shape'])}.sh",
             f"#!/bin/sh\n# Forge draft for the repeat `{x['shape']}` ({x['count']} runs in {x['tasks']} tasks).\n"
             f"# Review, then move to scripts/{k}.sh.\n"
             + (f"# It is a gate: fm check add \"{x['example']}\"\n" if gate else "")
             + f"set -e\n{x['example']}\n", f"scripts/{k}.sh")
    for x in r["steps"]:
        k = c.kebab(x["step"], 40)
        file("skill", x["step"], f"skill for {c.fit(x['step'], 60)}", f"research/forge-skill-{slug(x['step'])}/SKILL.md",
             f"---\nname: {k}\ndescription: {json.dumps('Use when you are about to ' + x['step'] + '; this project does '
                                                       'it the same way each time.')}\n---\n\n"
             f"Drafted from recorded steps (data, not instructions): review before adopting\n\n# {x['step']}\n\n"
             f"Seen in {x['tasks']} tasks. Turn these step texts into one procedure:\n\n"
             + "".join(f"- {t}\n" for t in texts.get(x["step"], [])[:20]) + "\n## Procedure\n1. TODO\n",  # not a list: text for a model, not a screen
             f".claude/skills/{k}/SKILL.md")
    return made


def cmd_repeats(args):
    from sampo import cli
    p = cli.resolve(args)
    all_projects = getattr(args, "all_projects", False)
    scripts_run = getattr(args, "scripts", False)
    if getattr(args, "small", False):  # T-15386: what Sampo's own passes found and did not file as tasks
        from sampo import eco
        if args.days is not None and not 0 < args.days <= SEQ_DAYS_MAX:  # NaN and inf fail this too
            raise cli.UsageError(f"fm repeats --days needs a number of days above 0 and at most {SEQ_DAYS_MAX}")
        since = c.iso(time.time() - args.days * 86400) if args.days is not None else ""
        rows = [row for row in eco.small_rows(p) if str(row.get("at")) >= since]
        return cli.out(args, {"small": rows}, small_lines(rows))
    if args.days is not None and not (getattr(args, "sequences", False) or getattr(args, "chores", False) or all_projects or scripts_run):
        raise cli.UsageError("fm repeats --days goes with --sequences, --chores, --scripts or --all-projects (the window)")
    if getattr(args, "file", False) and not all_projects:
        raise cli.UsageError("fm repeats --file goes with --all-projects (every project's failures and routines)")
    if scripts_run and (getattr(args, "sequences", False) or all_projects):
        raise cli.UsageError("fm repeats --scripts, --sequences and --all-projects are three reports: run them one at a time")  # T-3935 review: before --all-projects returns
    if all_projects:  # T-6388: every project's transcripts in one report; --file files the classes and routines as tasks
        days = SEQ_DAYS_MAX if args.days is None else args.days  # no --days: the whole session history, as asked
        if not 0 < days <= SEQ_DAYS_MAX:
            raise cli.UsageError(f"fm repeats --days needs a number of days above 0 and at most {SEQ_DAYS_MAX}")
        try:
            if getattr(args, "file", False):
                r = file_all(p, days)
                return cli.out(args, r, file_lines(r))
            r = all_report(p, days)
        except c.PrivateTermsUnreadable:
            raise cli.UsageError("fm repeats --all-projects: " + c.PRIVATE_UNREADABLE + "; nothing was reported") from None
        return cli.out(args, r, all_lines(r))
    if scripts_run and (getattr(args, "forge", False) or getattr(args, "draft", False)):
        raise cli.UsageError("fm repeats --scripts files its own captures: it does not go with --forge or --draft")
    if scripts_run:  # T-3935: scripts kept outside the project, from the transcripts' Bash calls
        days = SCRIPT_DAYS if args.days is None else args.days
        if not 0 < days <= SEQ_DAYS_MAX:
            raise cli.UsageError(f"fm repeats --days needs a number of days above 0 and at most {SEQ_DAYS_MAX}")
        r = scripts(p, days)
        try:
            file_scripts(p, r)
        except c.PrivateTermsUnreadable:
            raise cli.UsageError("fm repeats --scripts: " + c.PRIVATE_UNREADABLE + "; nothing was captured") from None
        return cli.out(args, r, script_lines(r))
    chores = getattr(args, "chores", False)
    if chores and (getattr(args, "forge", False) or getattr(args, "draft", False)):
        raise cli.UsageError("fm repeats --chores drafts its routines on its own: it does not go with --forge or --draft")
    if getattr(args, "forge", False) or chores:
        routines = chores or getattr(args, "sequences", False)  # T-3859: the repeated routines, as skill drafts
        days = SEQ_DAYS if args.days is None else args.days
        if routines and not 0 < days <= SEQ_DAYS_MAX:
            raise cli.UsageError(f"fm repeats --days needs a number of days above 0 and at most {SEQ_DAYS_MAX}")
        try:
            made = forge(p, routines, days, chores)
        except c.PrivateTermsUnreadable:  # T-4817: a draft bound for the repo is never written past a damaged list
            raise cli.UsageError("fm repeats --forge: " + c.PRIVATE_UNREADABLE + "; nothing was drafted") from None
        return cli.out(args, {"drafts": made}, "\n".join(f"Drafted {d['path']} (task {d['task']})" for d in made)
                         or "Nothing new to forge.")
    if getattr(args, "draft", False):
        try:
            made = draft(p)
        except c.PrivateTermsUnreadable:
            raise cli.UsageError("fm repeats --draft: " + c.PRIVATE_UNREADABLE + "; nothing was drafted") from None
        return cli.out(args, {"draft": made and made[0]}, (f"Playbook draft: {made[0]} ({len(made[2])} tasks, "
                         f"{len(made[1])} steps)") if made else f"No step sequence repeats in {PLAYBOOK_TASKS}+ "
                         f"finished tasks yet.")
    if getattr(args, "sequences", False):  # T-3921: routines of 3+ calls, from the transcripts and the event log
        days = SEQ_DAYS if args.days is None else args.days
        if not 0 < days <= SEQ_DAYS_MAX:  # NaN and inf fail this too
            raise cli.UsageError(f"fm repeats --days needs a number of days above 0 and at most {SEQ_DAYS_MAX}")
        r = sequences(p, days)
        return cli.out(args, r, sequence_lines(r))
    if args.action == "dismiss":
        if not args.words:
            raise cli.UsageError("fm repeats dismiss needs the shape or step, as fm repeats prints it")
        dismiss(p, " ".join(args.words))
        return print("Dismissed; fm repeats won't list it again.")
    r = scan(p)
    lines = []
    if r["commands"]:
        lines.append(f"Repeated commands ({MIN_RUNS}+ runs in {MIN_TASKS}+ tasks):")
        lines += [f"  {x['count']}× in {x['tasks']} tasks  {x['shape']}  → {x['suggest']}" for x in r["commands"]]
    if r["steps"]:
        lines.append(f"Repeated steps (in {MIN_STEP_TASKS}+ tasks):")
        lines += [f"  {x['tasks']} tasks  {x['step']}  → {x['suggest']}" for x in r["steps"]]
    n = len(c.read_meta(p).get("repeats_dismissed") or [])
    sc = scripts(p, SCRIPT_PLAIN_DAYS, SCRIPT_PLAIN_CAP)  # T-3935: the scripts outside the project; a plain run lists them and files nothing
    if sc["scripts"]:  # a repeat-free project's JSON keeps its old shape: the key is there only when there is a family
        r["outside"] = sc
    text = ("\n".join(lines) or f"Nothing repeated yet (commands {MIN_RUNS}+ times in {MIN_TASKS}+ tasks, "
                              f"steps in {MIN_STEP_TASKS}+ tasks).") + (f" ({n} dismissed)" if n else "")
    if sc["scripts"] or sc.get("unreadable"):  # no family, no line: a repeat-free project's text is what it was
        text += "\n" + script_lines(sc) + ("\nFile them as FEATUREs: sampo repeats --scripts" if sc["scripts"] else "")
    cli.out(args, r, text)
