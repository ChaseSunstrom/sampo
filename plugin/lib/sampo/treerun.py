"""sampo tree (T-15274): one call runs a TREE over a project: the user's wishes, categories from three views, every piece
split until a small model can read it, a critic for what is missing, one audit per piece, a second reader per category, one
plan. A node's answer is kept by its whole prompt, so a stopped or budget-held run goes on where it was and changed words or
files are read anew. Everything only reads the project.

The same file runs on another machine (--host): copied there over ssh with its prompts and the argv this machine would use,
it starts that machine's own claude. So the top imports the standard library only; Sampo's modules are imported where the
run is this machine's.

The fm shim plugin/lib/fmtreerun.py keeps the fm import path working."""
import contextlib
import fcntl
import glob
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time

PROMPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "tree")
AT_ONCE, DEPTH, PIECES, TIMEOUT = 4, 4, 120, 2700
DEFAULT_USD = 40  # the most a tree costs unless --max-usd says otherwise
HOLD_S = 86400  # a tree on another machine holds its unbooked --max-usd against the day's cap this long at most
PART_FILES, PART_CHARS = 30, 6000  # request files read, and characters of each; what is left out is named in the plan
MODELS = {"wishes": "haiku", "view": "sonnet", "join": "sonnet", "split": "haiku", "gaps": "sonnet", "audit": "haiku",
          "check": "sonnet", "plan": "opus", "reader": "sonnet"}
# what one node is taken to cost before it ran, by the first real run (a split 0.004, an audit 0.016 and at most 0.064,
# a check 0.35 and at most 0.45, a view 0.26 to 0.42); the plan never ran there, so it is taken high
USD = {"wishes": 0.05, "view": 0.45, "join": 0.3, "split": 0.02, "gaps": 0.45, "audit": 0.06, "check": 0.4, "plan": 1.5,
       "reader": 0.4}
LIVE_AHEAD = 20  # T-15275: a branch holding this folder's commit with at least this many more commits is the live line
AUTO_TRIES = 5  # T-15275: the most times a tree goes on by itself before it waits for sampo tree resume
AUTO_LEFT = 2.0  # T-15593: the least left of the day for that: a check round and the plan (USD), or it stops again at once
NAMED_DAYS = 7  # T-15593: how long a session start names a tree that waits for the user (stopped by them, or failed pieces)
LIMIT_TRIES = 35  # T-15593: the most stops in a row with no model answer before a tree waits for the user; over a week of waits
LIMIT_WAIT, LIMIT_WAIT_MAX = 900, 6 * 3600  # T-15593: the wait when no reset time is known: doubled each such stop up to the second
LIMIT_FAR = 8 * 86400  # T-15593: a reset further off than this is not believed (a week is the longest usage window)
SKIP_OLD, SKIP_LOOKED = 7 * 86400, 100  # T-15593: how far behind in time a passed-by branch is still named; the refs looked at
COMPARED = ("view", "join", "gaps", "split", "audit", "check")  # T-15593: the kinds agreed() can judge against Claude's
LOCAL_MIN = 3  # T-15275: a kind runs on a local model only after compare saw this many of its nodes answered as Claude did
LOCAL_AGREE = 0.6  # the least mean agreement with Claude's answers that passes a kind for its local model
CITED = re.compile(r"[\w./-]+\.(?:py|md|js|ts|tsx|jsx|kt|swift|java|go|rs|rb|sh|json|ya?ml|toml|html|css)\b")
SMALL = 4  # categories of a small tree: their checks and the plan are kept back from the start
# the least --max-usd that reads a small tree to its plan
LEAST = math.ceil(3 * USD["wishes"] + 3 * USD["view"] + USD["join"] + USD["gaps"]
                  + SMALL * (USD["split"] + USD["audit"] + USD["check"]) + USD["plan"])
ID = re.compile(r"tree-[0-9a-f]{6}(-\d+)?")
HOST = re.compile(r"((?:[A-Za-z0-9_][\w.-]*@)?[A-Za-z0-9_][\w.-]*):(.+)", re.ASCII)  # no leading '-': never an ssh option
SYSTEM = ("You are one node of a TREE over a project. You have Read, Grep and Glob, and you change nothing. "
          "Answer only in the form your job asks for.")
ENDED = ("done", "stopped", "failed")
STOPPED = "stopped by sampo tree stop"
OTHERS = "Read every one of these, none left out: "  # the about of the piece that names all past a number
REQUESTS = ("GOAL*.md", "REQUEST*.md", "request*.md", "WISHES*.md")  # at the top of the project, and every .md under requests/
WALKED = 20_000  # files and folders looked at in a requests folder, at most
# what redact() takes out where Sampo's own redaction is not there (the other machine)
TOKENS = (r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)",
          r"\b(?:sk-[\w-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|glpat-[\w-]{16,}|xox[abprs]-[\w-]{10,}|hf_[A-Za-z0-9]{30,}"
          r"|npm_[A-Za-z0-9]{30,}|(?:AKIA|ASIA)[0-9A-Z]{16}|AIza[\w-]{30,}|eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,})")
AFTER = (r"(?i)(\b(?:bearer|basic)[ \t]+)[\w.~+/=-]{16,}",  # first: 'Authorization:' alone would take only the word Bearer
         r"(?i)([\w.-]*(?:passw(?:or)?d|passwd|secret|token|api[_-]?key|access[_-]?key|private[_-]?key|credential|authorization)"
         r"[\w.-]*[\"']?[ \t]*[:=][ \t]*)(?:\"[^\"\n]*\"|'[^'\n]*'|[^\s,;\"']+)",  # key=value with a secret's name
         r"(://[^/\s:@]+:)[^@\s/]+(?=@)")
# what ssh runs to put the files there: they come on stdin, so no word of them is ever a part of a command line
BOOT = """import json, os, subprocess, sys
d = os.path.join(os.path.expanduser('~'), '.cache', 'sampo-tree', sys.argv[1])
os.makedirs(d, 0o700, exist_ok=True)
os.makedirs(os.path.join(d, 'prompts'), exist_ok=True)
for name, text in json.load(sys.stdin).items():
    with open(os.path.join(d, name), 'w', encoding='utf-8') as f:
        f.write(text)
sys.exit(subprocess.call([sys.executable, '-I', os.path.join(d, 'treerun.py'), d, 'start']))
"""


class Stop(Exception):
    """The run can't go on now (budget, pause, usage limit): no node is marked failed, and the same words go on later."""


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def nofollow(path, flags):
    """An opener for a name that can be guessed: a link planted there is refused. core has the same, but this file also runs alone."""
    return os.open(path, flags | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)


def write(path, text):
    tmp = f"{path}.{os.getpid()}"
    with open(tmp, "w", encoding="utf-8", opener=nofollow) as f:
        f.write(text)
    os.replace(tmp, path)


def load(path):
    try:
        got = json.loads(read(path) or "{}")
    except ValueError:
        return {}
    return got if isinstance(got, dict) else {}


def rows(text):
    out = []
    for line in text.splitlines():
        line = line.strip().rstrip(",")
        if line.startswith("{") and line.endswith("}"):
            with contextlib.suppress(ValueError, RecursionError):
                out.append(json.loads(line))
    return out


def named(text):
    """[(name, about)] of the rows that name a piece: one line each, no ' / ' (it separates the levels). Only the same name
    in full is one piece: two that agree in their first 80 characters stay two."""
    full = {}
    for x in rows(text):
        name = " ".join(str(x.get("name") or "").replace("/", " / ").split()).replace(" / ", " or ")
        if name:
            about = " ".join(str(x.get("about") or "").split())[:600]
            full[name] = about if name not in full or about in full[name] else f"{full[name]}; {about}"
    return [(name if len(name) <= 80 else f"{name[:72]} ~{hashlib.sha256(name.encode()).hexdigest()[:6]}", about)
            for name, about in full.items()]


def capped(pieces, most):
    """At most `most` of them, and when there are more, one piece more that names every one of the rest: none is dropped."""
    if len(pieces) <= most:
        return pieces
    name = "the others"
    while any(a == name for a, _ in pieces[:most]):
        name += " +"
    return [*pieces[:most], (name, OTHERS + "; ".join(f"{a}: {b}" for a, b in pieces[most:]))]


def file_name(kind, label, prompt):
    """One file per node and prompt: the label says which, the hash of all it was asked whether the answer still holds."""
    slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")[:50] or "x"
    return f"{kind}-{slug}-{hashlib.sha256(f'{label}{chr(0)}{prompt}'.encode()).hexdigest()[:12]}.md"


def data(name, text):
    """What a person or a model wrote, as a block it cannot close or open another of."""
    return f"<data {name}>\n" + re.sub(r"(?i)<(?=/?data)", r"<\\", text) + "\n</data>"


VALID = {"wishes": str.strip, "view": named, "join": named, "check": rows,
         "split": lambda t: any(x.get("leaf") is True or x.get("name") for x in rows(t)),
         "gaps": lambda t: any(x.get("complete") or x.get("name") for x in rows(t)),
         "audit": lambda t: any(x.get("title") or x.get("none") for x in rows(t)),
         "plan": lambda t: len(t.strip()) >= 200,
         "reader": lambda t: any(x.get("wish") or x.get("none") for x in rows(t))}


def redact(text):
    """Private keys, tokens of well-known shapes and the values behind a secret's name, taken out: the standard library only."""
    for pattern in TOKENS:
        text = re.sub(pattern, "[redacted]", text)
    for pattern in AFTER:
        text = re.sub(pattern, r"\1[redacted]", text)
    return text


def markdown(folder):
    """(the .md files under folder, whether WALKED cut the look short). No link is followed: two that lead up again made a walk
    without end. What a dot hides stays hidden."""
    out, looked = [], 0
    for at, dirs, names in os.walk(folder.rstrip(os.sep)) if not os.path.islink(folder.rstrip(os.sep)) else ():
        dirs[:] = sorted(x for x in dirs if not x.startswith("."))
        for name in [*sorted(names), *dirs]:  # the files of a folder before the folders in it
            looked += 1
            if looked > WALKED:
                return out, True
            if name.endswith(".md") and name in names and not name.startswith("."):
                out.append(os.path.join(at, name))
    return out, False


def sources(cfg):
    """(files read {name: hash}, the user's messages, the texts of the files, what was left out) for the wishes: what the
    asking machine's Sampo sent along, and the request files of the project where it runs. No link is followed and no file
    with a secret's name is opened. On the other machine, a file of ~/requests counts only when it names the project."""
    root = os.path.realpath(cfg.get("asks_root") or cfg["root"])  # T-15593: the checkout's, not a snapshot's: a request may be in no commit
    secret = re.compile(cfg["secrets"], re.I)
    files, texts, part = {}, [], []
    seen = [(root, path) for x in REQUESTS for path in glob.glob(os.path.join(glob.escape(root), x))]
    for base, folder in [(root, "requests")] + ([(os.path.realpath(os.path.expanduser("~/requests")), "")] if cfg.get("remote") else []):
        got, cut = markdown(os.path.join(base, folder))
        seen += [(base, path) for path in got]
        if cut:
            part.append(f"{folder or '~/requests'} (over {WALKED} files and folders: the rest not looked at)")
    found = {}
    for base, path in seen:
        # a link, or anything under one, has a real path other than its name
        if os.path.realpath(path) == path and os.path.isfile(path) and not secret.search(os.path.relpath(path, base)):
            found[path] = base
    project = re.compile(rf"(?i)(?<![^\W_]){re.escape(os.path.basename(root))}(?![^\W_])")
    for path in sorted(found, key=lambda x: (-os.path.getmtime(x), x)):
        base, full = found[path], read(path)
        name = os.path.relpath(path, base)
        if base != root:
            if not (project.search(name) or project.search(full)):
                continue
            name = os.path.join("~/requests", name)
        files[name] = hashlib.sha256(full.encode()).hexdigest()
        if len(texts) >= PART_FILES:
            part.append(f"{name} (not read)")
            continue
        if cfg.get("remote"):
            clean = redact(full)
        else:
            from sampo import core as c
            clean = c.redact(full)
        if len(clean) > PART_CHARS:
            part.append(f"{name} (first {PART_CHARS} of {len(full)} characters)")
        texts.append(f"## {name}\n{clean[:PART_CHARS]}")
    return files, [x for x in cfg.get("voice", "").splitlines() if x.strip()], texts, part


def thirds(items):
    """The items in at most three parts of about one size."""
    size, parts, part = sum(map(len, items)) // 3 + 1, [], ""
    for item in items:
        part += item + "\n"
        if len(part) >= size and len(parts) < 2:
            parts.append(part)
            part = ""
    return parts + [part] if part.strip() else parts


def git_env():
    """The environment of this file's own git calls, as core._git's: a GIT_DIR left by a hook must not name another repository.
    (core._git itself is not there on the other machine, where this file runs alone.) Nothing is fetched: a missing object of a
    partial clone would start the transport its remote names, a program of the config's choice with ext:: (T-16054). "none" is no
    transport's name, and this variable beats every protocol.<name>.allow of a config."""
    return {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "none"}


def git_argv(root, *args):
    """A git command line in root that starts no program the repository's own config names for it (core.HARDEN_GIT, for the
    commands this file runs: they read commits and blobs, so no filter and no diff program comes into it; git_env shuts the transports)."""
    off = ("core.fsmonitor=false", "core.hooksPath=/dev/null", "core.alternateRefsCommand=", "core.sshCommand=false",
           "log.showSignature=false", "safe.bareRepository=explicit")
    return ["git", *(x for key in off for x in ("-c", key)), "-C", root, *args]


def git(root, *args):
    """stdout of one git command in root, or None when it fails (not a repository, no such commit)."""
    try:
        r = subprocess.run(git_argv(root, *args), capture_output=True, text=True, errors="replace", timeout=60, env=git_env())
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def in_repo(root):
    """Whether a folder at or above root holds a .git: a git that fails there is a failure, not a folder without one."""
    at = os.path.realpath(root)
    while not os.path.lexists(os.path.join(at, ".git")):
        if os.path.dirname(at) == at:
            return False
        at = os.path.dirname(at)
    return True


def line_here(root):
    """{branch, commit} of the checkout at root as it is: what a plan made now is made from."""
    commit = (git(root, "rev-parse", "--verify", "-q", "HEAD") or "").strip()
    branch = (git(root, "symbolic-ref", "--short", "-q", "HEAD") or "").strip()
    return {"branch": branch, "commit": commit[:12], "ahead": 0} if commit else {}


def live_line(root):
    """T-15275: the live line of work for the checkout at root: the branch that holds its commit with the most commits
    more (at least one). {branch, commit, ahead} or None. A branch that does not hold this commit is another line. OSError
    where git can't list the branches: that is no answer, and never the answer that there is none."""
    head = (git(root, "rev-parse", "--verify", "-q", "HEAD") or "").strip()
    if not head:
        return None
    best, names = None, git(root, "for-each-ref", "--format=%(refname:short)", "--contains", head, "refs/heads")
    if names is None:
        raise OSError("git could not list the branches that hold this commit")
    for name in names.split():
        count = (git(root, "rev-list", "--count", f"{head}..{name}") or "").strip()
        tip = (git(root, "rev-parse", "--verify", "-q", name) or "").strip()
        if count.isdigit() and int(count) > 0 and tip and (best is None or int(count) > best["ahead"]):
            best = {"branch": name, "commit": tip[:12], "ahead": int(count)}
    return best


def skipped_line(root, base):
    """T-15593: live_line reads only a local branch that holds the checkout's commit. The branch it passes by although it may
    be the live work: a local or remote-tracking one with LIVE_AHEAD commits or more that base (what is read) lacks, a shared
    history, and a newest commit at most SKIP_OLD older than base's. {branch, ahead} or None; only ever said, never read."""
    when = (git(root, "log", "-1", "--format=%ct", base) or "").strip()
    refs = git(root, "for-each-ref", "--sort=-committerdate", f"--count={SKIP_LOOKED}",
               "--format=%(committerdate:unix)%09%(symref)%09%(refname)", "refs/heads", "refs/remotes")
    if not when.isdigit() or refs is None:
        return None
    best = None
    for line in refs.splitlines():
        at, symref, ref = line.split("\t", 2)
        if not at.isdigit() or int(at) < int(when) - SKIP_OLD:
            break
        count = (git(root, "rev-list", "--count", f"{base}..{ref}") or "").strip()
        if not symref and count.isdigit() and int(count) >= LIVE_AHEAD and (best is None or int(count) > best["ahead"]) \
                and git(root, "merge-base", base, ref) is not None:
            best = {"branch": re.sub(r"^refs/(heads|remotes)/", "", ref), "ahead": int(count)}
    return best


def not_read(skip):
    return (f"Not read: branch {skip['branch']} has {skip['ahead']} commits that what is read lacks. A tree reads only a local "
            "branch that holds this folder's commit; if that branch is the live work, switch to it first.")


def snapshot(root, rev, dest):
    """The files of commit rev (committed content only) written into dest, links left out: read, never checked out. They are
    written beside it and put in its place whole, so nothing of an earlier try stays. OSError when git does not give them all.
    T-16054: blob by blob, not by git archive, which starts the filter programs that the repository's config names; so what a
    filter would make of a file is not read (an LFS file is its pointer). Of a folder in a repository, that folder alone."""
    part = dest + ".part"
    for old in (part, dest):
        shutil.rmtree(old, ignore_errors=True)
    os.makedirs(part, 0o700)
    try:
        listed = subprocess.run(git_argv(root, "ls-tree", "-r", "-z", rev), stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, env=git_env(), timeout=120, check=True).stdout
        if not listed:
            raise ValueError("the commit holds no file here")  # the folder is not in it: nothing would be read, and paid for
        with subprocess.Popen(git_argv(root, "cat-file", "--batch"), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, env=git_env()) as proc:
            for row in listed.split(b"\0"):
                head, _, name = row.partition(b"\t")
                mode, kind, blob = head.split() if name else (b"", b"", b"")
                steps = name.split(b"/")
                if kind != b"blob" or mode == b"120000" or {b"", b".", b".."} & set(steps) or b".git" in [x.lower() for x in steps]:
                    continue  # a link, a submodule, or a name no checkout would make
                proc.stdin.write(blob + b"\n")
                proc.stdin.flush()
                size = int(proc.stdout.readline().split()[2])
                path = os.path.join(os.fsencode(part), name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as f:  # two names that differ in case alone are one file on some disks: the last one stays
                    while size > 0:
                        chunk = proc.stdout.read(min(size, 1 << 20))
                        if not chunk:
                            raise OSError("git ended in the middle of a file")
                        f.write(chunk)
                        size -= len(chunk)
                proc.stdout.read(1)  # the line end behind it
                if mode == b"100755":
                    os.chmod(path, 0o755)
    except (OSError, ValueError, IndexError, subprocess.SubprocessError) as e:
        shutil.rmtree(part, ignore_errors=True)
        raise OSError(f"git could not give all files of commit {rev} (a partial clone's missing ones are not fetched)") from e
    os.rename(part, dest)


def drop_snapshots(base, keep=""):
    """T-15593: the unpacked commits of project trees that do not run are removed, all but keep's: each is a whole copy of the
    project, and a tree that goes on unpacks its commit again (read_line)."""
    for src in glob.glob(os.path.join(glob.escape(base), "*", "src*")):
        folder = os.path.dirname(src)
        if folder != keep and ID.fullmatch(os.path.basename(folder)) and not locked(folder):
            shutil.rmtree(src, ignore_errors=True)


LOCAL_SCHEMA = {"type": "object", "properties": {"answer": {"type": "string"}}, "required": ["answer"]}


def local_answer(prompt, project):
    """T-15275: one answer from a model on this machine, as the node's text: ValueError when none answers. No paid model is
    called. The answer comes in one JSON field, so a node's own lines (JSON, or prose) pass through unchanged."""
    from sampo import callcards
    got = callcards._ask({"output": LOCAL_SCHEMA, "max_tokens": 2048},
                         prompt + '\n\nReply with one JSON object {"answer": "<your whole answer, exactly as asked>"} and nothing else.',
                         project=project)
    text = str(got.get("text") or "")
    try:
        doc = json.loads(text)
    except ValueError:
        return text
    return str(doc.get("answer") or "") if isinstance(doc, dict) else text


def retry_at(why, reply, barren):
    """T-15593: when a tree that stopped with `why` may go on by itself, as an epoch; 0 for at once. A usage limit waits for
    the reset: at once while another account of the pool is free, else the soonest of what the reply names and the pool's
    lockouts, else the full window of the statusline's reading. With none of these, and for any other stop that brought no
    model answer, the wait doubles with each such stop in a row (barren)."""
    limited = why.startswith("usage limit")
    if not limited and not barren:
        return 0
    now = time.time()
    grown = now + min(LIMIT_WAIT * 2 ** min(max(barren - 1, 0), 9), LIMIT_WAIT_MAX)
    if not limited:
        return grown
    from sampo import accounts, budget, smith
    try:
        pool = accounts._usable()
        ledger = (accounts._ledger() or {}) if pool else {}
        ends = [accounts._until(ledger.get(r["name"])) for r in pool]
        if ends and min(ends) <= now and barren <= 1:  # twice in a row: the free one is not what the children get
            return 0
        known = [t for t in [smith._reset_at(reply, now), *ends] if t and t > now]
        if not known and not pool:
            full = [w["resets_at"] for w in budget.forecast(now).values() if w["used"] >= 100 and w.get("resets_at")]
            known = [max(full)] if full else []  # one account has to clear every full window
    except Exception:  # a bad ledger or snapshot costs the exact time, never the record of the stop
        return grown
    at = min(known, default=0)
    return at + 60 if now < at <= now + LIMIT_FAR else grown  # a minute past the reset, so it has happened there too


def not_yet(state):
    """T-15593: the time a stopped tree waits for (state.json's not_before) while it is still to come, else 0."""
    at = state.get("not_before")
    return at if isinstance(at, (int, float)) and 0 < at - time.time() <= LIMIT_FAR + 60 else 0


def clock(at):
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(at))


def user_cap(cfg):
    """T-15593: the most the user typed for this tree with --max-usd (run or resume), else None: no automatic start goes past
    it, and a running tree takes a lower one typed after it started."""
    return cfg.get("user_cap") or (cfg.get("max_usd") if cfg.get("max_usd_set") else None)


def keep_cap(path, typed):
    """T-15593: a cap the user typed is theirs from then on, however the call that brought it ends. cap_at tells a running
    tree that one was typed since it started."""
    with holding():
        write(path, json.dumps(dict(load(path), user_cap=typed, max_usd_set=True, cap_at=time.time())))


def one_line(text, most=200):
    """T-15593: text from a child's stderr or another machine, fit to stand in a line a model reads: secrets out, text that
    reads as an instruction marked, both before the cut (half a token has no shape to know it by)."""
    from sampo import core as c
    line = c.defang(c.redact(c.plain(" ".join(str(text).split()))))
    return line if len(line) <= most else line[:most - 1] + "…"


def needs_cap(cfg, spent):
    """T-15593: whether sampo tree resume with no --max-usd would be refused for what this tree has cost."""
    most = user_cap(cfg) if cfg.get("max_usd_set") else cfg.get("max_usd") if cfg.get("host") else DEFAULT_USD
    return bool(most) and (spent >= most or most < LEAST)


def goes_on_alone(state):
    """T-15593: whether a tree with this state.json is one that goes on by itself once nothing holds it."""
    return bool(state.get("auto")) and state.get("stage") != "done" and (state.get("attempts") or 0) <= AUTO_TRIES


def outlook(p, folder, state):
    """T-15593: whether a stopped tree of this machine goes on by itself, and if not what holds it: the words after 'it'."""
    from sampo import core as c, models
    tid = os.path.basename(folder)
    cfg, spent = load(os.path.join(folder, "run.json")), state.get("usd") or 0
    higher = needs_cap(cfg, spent)
    go = f"sampo tree resume {tid}" + (" --max-usd with a higher sum" if higher else "")
    meta = c.read_meta(p)
    if not meta.get("drive", True):
        return f"does not go on by itself while the drive is off (sampo drive on); {go} goes on now"
    try:
        c.refuse_if_paused(p)
    except c.PolicyError:
        return "waits while a pause is on (sampo pause off lifts it)"
    if meta.get("sensitive"):
        return "does not go on: this repo is marked sensitive (sampo sensitive off lifts that)"
    if models.local_only():
        return "waits while local-only mode is on"
    cap = user_cap(cfg)
    if cap and (cap <= spent or cap < LEAST):
        return (f"does not go on by itself: your --max-usd {cap:g} is used up; sampo tree resume {tid} --max-usd with a higher "
                "sum goes on")
    if higher and not cfg.get("max_usd_set"):
        return (f"does not go on by itself: it has cost ${spent:.2f}, and a tree with no --max-usd of yours stops at "
                f"${DEFAULT_USD}; {go} goes on")
    if at := not_yet(state):
        return f"goes on by itself after {clock(at)}"
    if other := next((os.path.basename(x) for x in tree_folders(p) if x != folder and locked(x)), None):
        return f"goes on by itself once tree {other} has ended"
    try:
        short = left_today() < (AUTO_LEFT if cfg.get("max_usd_set") else max(AUTO_LEFT, LEAST - spent))
    except Exception:  # a budget that can't be read starts nothing either
        short = True
    return f"goes on by itself {'once the day' + chr(39) + 's budget allows' if short else 'at the next session start or tick'}"


class Run:
    def __init__(self, folder, launch):
        self.folder, self.launch = folder, launch
        self.cfg = load(os.path.join(folder, "run.json"))
        self.prompts = os.path.join(folder, "prompts")
        if not os.path.isdir(self.prompts):
            self.prompts = PROMPTS
        old = load(os.path.join(folder, "state.json"))
        spent = max(old.get("usd") or 0, self.cfg.get("spent") or 0)
        limit = self.cfg.get("pieces") or PIECES
        self.state = {"id": self.cfg["id"], "stage": "starting", "why": "", "pieces": 0, "done": 0, "failed": [], "whole": [],
                      "part": [], "unaudited": [], "unchecked": [], "limit": limit, "room": limit, "usd": spent,
                      "max_usd": self.cfg.get("max_usd"), "missing": [], "reader": "", "auto": False,
                      "attempts": old.get("attempts") or 0, "made_from": old.get("made_from") or "",
                      "barren": old.get("barren") or 0, "not_before": 0}
        self.answered, self.reply = False, ""  # T-15593: whether a model answered in this try; what a child on a limit printed
        self.planned = False  # T-15593: plan.md holds this run's finished plan, so no stop writes over it
        self.error = ""
        self.answers = {}  # kind -> {label: answer}, kept as they come: what a stop can still write
        self.keep = SMALL * USD["check"] + USD["plan"]  # what splitting and auditing leave for the checks and the plan
        self.local = set()  # T-15275: the kinds that run on a local model: asked for, and passed by compare

    def asked(self, path):
        """T-15275: where a node's prompt is kept beside its answer, in asked/ (the nodes folder holds only answers)."""
        return os.path.join(self.folder, "asked", os.path.basename(path) + ".prompt")

    def save(self, **kw):
        self.state.update(kw)
        write(os.path.join(self.folder, "state.json"), json.dumps(self.state))

    def prompt(self, name):
        text = read(os.path.join(self.prompts, name + ".md")).strip()
        if not text:
            raise ValueError(f"no prompt {name}.md")
        return text

    def stopped(self):
        return os.path.exists(os.path.join(self.folder, "stop"))

    def held(self, why):
        """T-15593: what a stop that is not the user's adds to state.json: when the tree may be tried again (retry_at), how many
        stops in a row brought no model answer (barren), and such a try given back, so a limit that lasts hours uses up none of
        AUTO_TRIES. A --max-usd that stops it does not pass with time, so that try counts. LIMIT_TRIES in a row end it."""
        barren = 0 if self.answered else self.state["barren"] + 1
        kept = {"barren": barren, "not_before": retry_at(why, self.reply, barren)}
        if barren and not why.startswith("--max-usd"):
            kept["attempts"] = self.state["attempts"] - 1
        if barren >= LIMIT_TRIES:
            kept["auto"] = False
        return kept

    def ask(self, kind, nodes):
        """{label: answer} of [(label, [prompt parts])]: a kept answer, else asked AT_ONCE at a time, twice before it is
        named failed (its answer is then ''). A stop keeps and counts what came back first. Under --max-usd the checks
        leave the plan's money, and everything before them the checks' and the plan's: a split, audit or check that no
        longer fits is left out (and, but for a split, named), so what there is still gets its plan."""
        model, got, queue = MODELS[kind], {}, []
        kept = self.answers.setdefault(kind, {})
        head = [self.prompt("rules"), data("words", self.cfg["words"]), data("project", self.cfg["root"])]
        for label, parts in nodes:
            prompt = "\n\n".join(head + parts)
            path = os.path.join(self.folder, "nodes", file_name(kind, label, prompt))
            got[label] = kept[label] = read(path)
            if not got[label]:
                queue.append((label, path, prompt, 1))
        while queue:
            if self.stopped():
                raise Stop(STOPPED)
            n, cap = min(AT_ONCE, len(queue)), None
            limit, now = self.cfg.get("max_usd"), load(os.path.join(self.folder, "run.json"))
            typed = user_cap(now) if now.get("cap_at") != self.cfg.get("cap_at") else None
            if typed and (not limit or typed < limit):  # T-15593: a lower cap typed while it runs binds from this batch on
                limit = self.cfg["max_usd"] = self.state["max_usd"] = typed
                self.cfg.update(user_cap=typed, max_usd_set=True)
            if limit:
                left = limit - self.state["usd"] - {"check": USD["plan"], "plan": 0, "reader": 0}.get(kind, self.keep)
                n = min(n, max(0, int(left / USD[kind] + 1e-9)))
                if not n and kind in ("split", "audit", "check"):
                    if kind != "split":  # a piece not split is still read whole
                        self.state["un" + kind + "ed"] += [x[0] for x in queue]
                    break
                if not n:
                    raise Stop(f"--max-usd {limit:g} is reached (${self.state['usd']:.2f} spent); a higher one goes on")
                cap = min(left / n, 10 * USD[kind])
            batch, queue, refused = queue[:n], queue[n:], ""
            run = self.local_run if kind in self.local else self.launch  # T-15275: a kind passed by compare runs here
            answers = run([(model, x[2], cap, USD[kind]) for x in batch])
            halted = self.stopped()
            for (label, path, prompt, tries), (text, error, usd) in zip(batch, answers):
                if error and re.match(r"budget|usage limit", error):
                    refused, self.reply = error, f"{text or ''}\n{error}"  # T-15593: the reply may name the reset
                    continue
                self.state["usd"] = round(self.state["usd"] + (USD[kind] if usd is None else usd), 6)
                if text and not error and VALID[kind](text):
                    write(path, text)
                    write(self.asked(path), prompt)  # T-15275: what compare asks a local model, the same words
                    got[label] = kept[label] = text
                    self.answered = self.answered or kind not in self.local
                    print(time.strftime("%H:%M"), kind, label.splitlines()[0][:80], "done", flush=True)
                elif halted:  # ended by the stop, so no failure of the node
                    continue
                elif tries < 2:
                    queue.append((label, path, prompt, tries + 1))
                else:
                    self.error = (error or "an answer in the wrong form")[:300]
                    self.state["failed"].append(f"{kind}: {label.splitlines()[0]}")
                    write(path + ".bad", f"{self.error}\n{text or ''}")
            if kind == "audit":
                self.state["done"] = sum(map(bool, got.values()))
            self.save()
            if kind in ("audit", "check"):  # should the process be killed, this stands
                self.partial(f"Not finished, at {self.state['stage']}: this is what there was when it was written")
            if refused or halted:
                raise Stop(STOPPED if halted else refused)  # T-15593: the user's stop wins over a limit in the same batch
        if kind == "audit":
            self.save(done=sum(map(bool, got.values())))
        return got

    def findings(self):
        """(the audited pieces' findings by category, one text of them: the checked first, then the rest marked so)."""
        groups, held = {}, self.answers.get("check", {})
        for label, text in self.answers.get("audit", {}).items():
            if text:
                groups.setdefault(label.split(" / ")[0], []).append(f"## {label}\n{text}")
        body = [f"## {k} (checked)\n{held[k]}" for k in groups if held.get(k)]
        body += [f"## {k} (not checked)\n" + "\n".join(v) for k, v in groups.items() if not held.get(k)]
        return groups, "\n\n".join(body)

    def partial(self, first):
        """plan.md by code, once a piece is audited: why there is no plan yet, the findings there are, and under them the
        plan an earlier run of this tree wrote, if one did."""
        if self.planned:
            return
        body = self.findings()[1]
        if body:
            if before := read(os.path.join(self.folder, "model-plan.md")):
                body += f"\n\n# The plan written before\n\n{before}"
            write(os.path.join(self.folder, "plan.md"), self.head(first) + "\n\n" + body)

    def grown(self, level, wishes, tree, room):
        """The pieces under these, level by level: each splits itself or says that it is small enough. Once there are as many
        as may be read (room), a piece stays whole: it is read as it is, and none is left out. So does the piece that names
        the ones past a number: splitting it could lose one."""
        whole = []
        for _ in range(DEPTH - 1):
            got = self.ask("split", [(" / ".join(path), [self.prompt("split"), data("tree", tree), wishes,
                                                         data("piece", " / ".join(path) + "\n" + about)])
                                     for path, about in level if not about.startswith(OTHERS)])
            coming = []
            for i, (path, about) in enumerate(level):
                label = " / ".join(path)
                kids = [] if about.startswith(OTHERS) else capped(named(got[label]), 8)
                if len(kids) < 2:
                    whole.append((label, about))
                elif len(whole) + len(coming) + len(kids) + len(level) - i - 1 > room:
                    whole.append((label, about))
                    self.state["whole"].append(label)
                else:
                    coming += [((*path, a), b) for a, b in kids]
            level = coming
        return whole + [(" / ".join(path), about) for path, about in level]

    def words(self):
        """What the wishes are read from, and what was left out: kept from the first start, and taken again only when a
        request file or a message of the user's is new or changed, so a resume with nothing changed asks nothing again."""
        path = os.path.join(self.folder, "sources.json")
        old = load(path)
        files, voice, texts, part = sources(self.cfg)
        if old.get("files") == files and not set(voice) - set(old.get("voice") or []):
            return old["items"], old["part"]
        write(path, json.dumps({"files": files, "voice": voice, "items": voice + texts, "part": part}))
        return voice + texts, part

    def read_line(self):
        """T-15275: the line of work this tree reads, decided before any node is paid: the live branch when another one
        holds this commit with LIVE_AHEAD commits more (read from a snapshot of its commit, here or on the other machine),
        else the checkout as it is, with the newer branch named. Kept in run.json, so a resume reads what the first start read.
        The user's own request files are read from the checkout either way (asks_root): they are often in no commit.
        T-15593: a git that fails stops the tree before anything is paid, and the next start decides again."""
        cfg, src = self.cfg, os.path.join(self.folder, "src")
        drop_snapshots(os.path.dirname(self.folder), self.folder)
        git_root = cfg.get("git") or cfg["root"]
        try:
            if (read_of := cfg.get("read")):
                if read_of.get("live") and not os.path.isdir(src):
                    snapshot(git_root, read_of["commit"], src)
                return
            here = line_here(git_root)
            if not here and in_repo(git_root) and git(git_root, "rev-parse", "--git-dir") is None:
                raise OSError("git could not read this folder's commit")
            live = live_line(git_root)
            if live and live["ahead"] >= LIVE_AHEAD:
                snapshot(git_root, live["commit"], src)
        except OSError as e:
            raise Stop(f"{e}, so what this tree would read is not known; nothing was paid for it") from e
        cfg["git"] = git_root
        if live and live["ahead"] >= LIVE_AHEAD:
            cfg.update(asks_root=cfg["root"], root=src)
            cfg["read"] = dict(live, of=here.get("branch", ""), of_commit=here.get("commit", ""), live=True)
        else:
            cfg["read"] = dict(here, live=False, **({"newer": live} if live else {}))
        made = cfg["read"]
        if made.get("commit") and (skip := skipped_line(git_root, made["commit"])):
            made["skipped"] = skip
        path = os.path.join(self.folder, "run.json")
        # T-15593: a cap typed since this process started stays
        write(path, json.dumps(dict(cfg, **{k: v for k, v in load(path).items() if k in ("user_cap", "max_usd_set", "cap_at")})))
        self.state["made_from"] = (f"{made['commit']} on {made.get('branch') or 'no branch'}" if made.get("commit") else "the folder "
                                   "as it is (no commit)") + (f"; not branch {live['branch']}, {live['ahead']} commits ahead of it"
                                                              if live and not made["live"] else "")
        if skip := made.get("skipped"):
            self.state["made_from"] += f"; not read: branch {skip['branch']}, {skip['ahead']} commits this lacks"
        self.save(made_from=self.state["made_from"])

    def show_wishes(self, got, items):
        """T-15275: wishes.md, each wish with the words it came from, in full: the quote the model gave is kept only when
        it is found in the user's own words, else it is said so."""
        source = re.sub(r"\s+", " ", "\n".join(items))
        wishes = []  # [wish line, words line]
        for line in "\n".join(got.values()).splitlines():
            stripped = line.strip()
            if stripped.startswith("from:") and wishes:
                quote = stripped[5:].strip().strip('"').strip()
                found = bool(quote) and re.sub(r"\s+", " ", quote) in source
                wishes[-1][1] = f'  words: "{quote}"' if found else "  words: not in the user's own words (not kept)"
            elif stripped.startswith("- "):
                wishes.append([line.rstrip(), "  words: none given"])
        out = [x for wish, words in wishes for x in (wish, words)]
        write(os.path.join(self.folder, "wishes.md"), "\n".join(out) + "\n" if out else "none\n")

    def local_run(self, batch):
        """T-15275: the same batch as launch, each answered by a model on this machine; no budget is spent."""
        from sampo import core as c
        p = c.project_by_slug(self.cfg["project"]) if self.cfg.get("project") else None
        out = []
        for model, prompt, cap, est in batch:
            try:
                out.append((local_answer(prompt, p), None, 0))
            except ValueError as e:
                out.append((None, str(e), 0))
            except c.PolicyError as e:  # T-15593: a pause during a local node stops the run as a pause does (resumes later)
                raise Stop(str(e)) from e
        return out

    def second_reader(self, wishes, plan):
        """T-15275: one reader checks the plan against the user's wishes: the wishes in no wave, and not under 'not planned',
        are named at the head of the plan."""
        self.save(stage="reader")
        got = self.ask("reader", [("plan", [self.prompt("reader"), wishes, data("plan", plan)])])["plan"]
        if not got:
            self.state["reader"] = f"the second reader did not answer: {self.error}"
            return
        self.state["missing"] = [str(x.get("wish")) for x in rows(got) if x.get("wish")][:20]
        self.state["reader"] = "checked"

    def go(self):
        os.makedirs(os.path.join(self.folder, "nodes"), exist_ok=True)
        os.makedirs(os.path.join(self.folder, "asked"), exist_ok=True)
        self.read_line()
        room = self.state["limit"]
        items, part = self.words()
        self.save(stage="wishes", part=part)
        got = self.ask("wishes", [(f"part {i + 1}", [self.prompt("wishes"), data("sources", x)])
                                  for i, x in enumerate(thirds(items))])
        self.show_wishes(got, items)
        wishes = data("wishes", "\n".join(got.values()) or "none")
        self.save(stage="categories")
        views = self.ask("view", [(v, [self.prompt("names").replace("{view}", self.prompt(f"view-{v}")), wishes])
                                  for v in ("day", "code", "best")])
        if not any(views.values()):  # every view failed: the mechanism, not the project; nothing more is paid for
            return self.save(stage="failed", why=f"no view of the project came back: {self.error}")
        joined = self.ask("join", [("first level", [self.prompt("join"), wishes,
                                                    *[data(f"view {k}", v) for k, v in views.items() if v]])])
        tops = capped(named(joined["first level"]), 18)
        if not tops:
            return self.save(stage="failed", why=f"no categories came of it: {self.error}")
        tree = "\n".join(f"- {a}: {b}" for a, b in tops)
        self.keep = (len(tops) + 1) * USD["check"] + USD["plan"]  # one check a category, one for what the critic adds
        if limit := self.cfg.get("max_usd"):
            node = USD["split"] + USD["audit"]
            left = limit - self.state["usd"] - self.keep - USD["gaps"]
            if left < len(tops) * node:
                least = math.ceil(self.state["usd"] + self.keep + USD["gaps"] + len(tops) * node)
                raise Stop(f"--max-usd {limit:g} is too small for the {len(tops)} categories of this project: "
                           f"give at least ${least}")
            room = min(room, max(len(tops), int(left / node)))  # no more pieces than can be audited
        self.save(stage="split", room=room)
        leaves = self.grown([((a,), b) for a, b in tops], wishes, tree, room)
        self.save(stage="gaps", pieces=len(leaves))
        listing = "\n".join(f"- {a}: {b}" for a, b in leaves)
        more = capped(named(self.ask("gaps", [("gaps", [self.prompt("gaps"), wishes, data("pieces", listing)])])["gaps"]), 15)
        if more:  # the critic's pieces have a room of their own when the limit is used up
            leaves += self.grown([(("Between the others", a), b) for a, b in more], wishes, tree,
                                 max(room - len(leaves), room // 3))
        write(os.path.join(self.folder, "tree.txt"), "\n".join(f"{a}\n    {b}" for a, b in leaves))
        self.keep = len({a.split(" / ")[0] for a, _ in leaves}) * USD["check"] + USD["plan"]
        self.save(stage="audit", pieces=len(leaves))
        self.ask("audit", [(a, [self.prompt("audit"), wishes, data("piece", f"{a}\n{b}")]) for a, b in leaves])
        groups = self.findings()[0]
        short = [f"{len(self.state['unaudited'])} pieces not audited"] if self.state["unaudited"] else []
        if not groups:
            why = "--max-usd is reached before any audit; a higher one goes on" if short else f"no piece was audited: {self.error}"
            return self.save(stage="stopped" if short else "failed", why=why)
        self.save(stage="check")
        self.ask("check", [(k, [self.prompt("check"), wishes, data("category", k), data("findings", "\n\n".join(v))])
                           for k, v in groups.items()])
        body = self.findings()[1]
        self.save(stage="plan")
        plan = self.ask("plan", [("plan", [self.prompt("plan"), wishes, data("findings", body)])])["plan"]
        if not plan:
            why = f"the plan failed twice: {self.error}"
            self.partial(f"Stopped at plan: {why}")
            return self.save(stage="failed", why=why)
        write(os.path.join(self.folder, "model-plan.md"), plan)
        # T-15593: the finished plan is on disk before the reader is asked; a reader that cannot be paid is a note in it
        self.state["reader"] = "the second reader has not run yet"
        write(os.path.join(self.folder, "plan.md"), self.head() + "\n\n" + plan)
        self.planned = True
        try:
            self.second_reader(wishes, plan)
        except Stop as e:  # a usage limit or a pause passes: the tree stops, goes on and asks then
            if self.stopped() or not str(e).startswith(("budget", "--max-usd")):
                raise
            self.state["reader"] = "the second reader did not run: budget"
        write(os.path.join(self.folder, "plan.md"), self.head() + "\n\n" + plan)
        if self.state["unchecked"]:
            short.append(f"{len(self.state['unchecked'])} categories not checked")
        if short:  # the plan stands, and the same words with a higher --max-usd read the rest and write it anew
            return self.save(stage="stopped", why=f"--max-usd {self.cfg['max_usd']:g} is reached: {', '.join(short)}; "
                                                  "a higher one goes on")
        self.save(stage="done", why="")

    def head(self, first=""):
        """The top of the plan, written here and not by a model: what it does not cover."""
        s = self.state
        out = [f"# TREE {s['id']}: {' '.join(self.cfg['words'].split())[:200]}", *([first] if first else []),
               f"Pieces: {s['pieces']}, audited: {s['done']}."]
        if s.get("made_from"):  # T-15275: the commit the plan was made from, and the line of work that was read
            out.append(f"Made from {s['made_from']}" + self.read_note())
        if s.get("reader") == "checked":
            if s["missing"]:
                out.append("Wishes in no wave and not under 'not planned' (second reader): " + "; ".join(s["missing"]))
        elif s.get("reader"):
            out.append(f"NOT checked against the wishes: {s['reader']}")
        for key, said in (("failed", "NOT covered, failed twice"), ("unaudited", "NOT audited, --max-usd reached"),
                          ("unchecked", "Not checked, --max-usd reached"), ("part", "Read in part"),
                          ("whole", f"Read whole, not split further, at the limit of {s['room']} pieces")):
            if s[key]:
                out.append(f"{said}: " + "; ".join(s[key]))
        return "\n".join(out)

    def read_note(self):
        """T-15275: what was read instead of the folder given, said in the head of the plan."""
        read = self.cfg.get("read") or {}
        if not read.get("live"):
            return ""
        return (f"; read branch {read.get('branch')} at {read.get('commit')}, {read.get('ahead')} commits ahead of "
                f"{read.get('of') or 'the folder'} at {read.get('of_commit') or '?'}")


def argv(model, cap, root):
    """One node's argv: the audit reviewer's own (read only, dontAsk, the deny rules for credentials and secret files, no
    MCP), with this system text and no reply schema."""
    from sampo import auditrun
    return auditrun._argv(model, cap, root, system=SYSTEM, schema=False)


def sampo_launch(cfg):
    """Here: the audit's launch path, so the budget, the ledger, the pause and the clean environment are Sampo's."""
    from sampo import budget, core as c, ideas
    p = c.project_by_slug(cfg["project"])

    def launch(batch):
        try:
            c.refuse_if_paused(p)
            if c.read_meta(p).get("sensitive"):  # marked so while the tree ran
                raise Stop("this repo is marked sensitive now")
            # each batch is a command of its own: the run's cap is its --max-usd; the day's cap and the ledger hold
            budget.RUN.update(usd=0.0, assumed=0.0)
            budget.check("tree", sum(x[3] for x in batch), day_held=remote_held())
            jobs = [(budget.limited(argv(m, budget.share(len(batch), est), cfg["root"]), cap), prompt, f"tree {cfg['id']}")
                    for m, prompt, cap, est in batch]
            usage = []
            got = ideas.run_children(jobs, TIMEOUT, "tree", project=p.slug, usage=usage, each=batch[0][3],
                                     die_with_parent=True)
        except (c.PolicyError, budget.BudgetError, OSError) as e:
            raise Stop(str(e))
        return [(text, why, row.get("usd")) for (text, why), row in zip(got, usage)]
    return launch


ENV = {"PATH", "HOME", "USER", "LOGNAME", "SHELL", "LANG", "LANGUAGE", "TERM", "TZ", "TMPDIR",
       "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CONFIG_DIR",
       "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "SSL_CERT_FILE", "SSL_CERT_DIR", "NODE_EXTRA_CA_CERTS",
       "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "no_proxy"}


def own_env():
    """What a node's claude gets on a machine without Sampo (here ideas.child_env does it): these names and no other, so its own
    login and the way to its models, and nothing else that machine keeps in its environment."""
    cloud = ("AWS_", "GOOGLE_", "GCLOUD_", "CLOUD_ML_", "ANTHROPIC_VERTEX_", "ANTHROPIC_BEDROCK_") if any(
        os.environ.get(f"CLAUDE_CODE_USE_{x}") for x in ("BEDROCK", "VERTEX")) else ()
    env = {k: v for k, v in os.environ.items() if k in ENV or k.startswith(("LC_", "XDG_", *cloud))}
    return dict(env, CLAUDE_CODE_DISABLE_CLAUDE_MDS="1", CLAUDE_CODE_SAFE_MODE="1")


def own_launch(cfg, folder):
    """On a machine without Sampo: the argv the asking machine made, run with this machine's claude."""
    exe = shutil.which("claude") or os.path.expanduser("~/.local/bin/claude")  # ssh's PATH often lacks it
    env = own_env()

    def on_that_machine(batch):
        running, out = [], []
        with tempfile.TemporaryDirectory(dir=folder) as cwd:
            try:
                for model, prompt, cap, est in batch:
                    words = [{"{model}": model, "{root}": cfg["root"]}.get(x, x) for x in cfg["argv"]]
                    words[words.index("--max-budget-usd") + 1] = f"{max(0.01, cap or 10 * est):g}"
                    files = [tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace", dir=cwd) for _ in range(3)]
                    files[0].write(prompt)
                    files[0].seek(0)
                    try:
                        running.append((subprocess.Popen([exe, *words[1:]], stdin=files[0], stdout=files[1],
                                                         stderr=files[2], cwd=cwd, env=env), files))
                    except OSError as e:
                        raise Stop(f"can't start claude on this machine: {e}")
                end = time.monotonic() + TIMEOUT
                while any(pr.poll() is None for pr, _ in running) and time.monotonic() < end:
                    if os.path.exists(os.path.join(folder, "stop")):
                        break
                    time.sleep(0.2)
            finally:
                for pr, _ in running:
                    if pr.poll() is None:
                        pr.kill()
                        pr.wait()
            for pr, files in running:
                for f in files[1:]:
                    f.seek(0)
                so, se = files[1].read(), files[2].read()
                got = next((x for x in reversed(rows(so)) if "result" in x or "subtype" in x), {})
                usd = got.get("total_cost_usd")
                if pr.returncode == 0 and not got.get("is_error"):
                    out.append((str(got.get("result") or ""), None, usd))
                elif re.search(r"(?i)usage limit|hit your limit", so + se):
                    out.append((None, "usage limit on that machine", usd))
                else:
                    out.append((None, f"exit {pr.returncode}: {(se or so).strip()[-200:]}", usd))
                for f in files:
                    f.close()
        return out
    return on_that_machine


def locked(folder):
    """Whether a worker holds this tree: it keeps the lock file locked as long as it lives, so a reused pid never reads as it."""
    try:
        with open(os.path.join(folder, "lock"), "r+", opener=nofollow) as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return True
    except OSError:
        return False
    return False


def spawn(folder, command, env=None, alone=False):
    """A detached worker that holds the folder's lock from its first moment. False when one runs already, or, for a start nobody
    asked for (alone), when the user stopped the tree since it was chosen: read under the lock, so no stop is passed by."""
    with open(os.path.join(folder, "lock"), "a", opener=nofollow) as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        state = os.path.join(folder, "state.json")
        if alone and (os.path.lexists(os.path.join(folder, "stop")) or not load(state).get("auto")):
            return False
        if not alone:  # the user's own start takes an old stop away; one that lands during an automatic start stays for the worker
            with contextlib.suppress(FileNotFoundError):
                os.unlink(os.path.join(folder, "stop"))
        write(state, json.dumps(dict(load(state), stage="starting", why="")))
        with open(os.path.join(folder, "log"), "a", opener=nofollow) as log:
            subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True,
                             pass_fds=(lock.fileno(),), env=env, cwd=folder)
    return True


def end_children():
    """The claude processes this worker started, their groups ended: ideas keeps each with the pid of what started it."""
    from sampo import ideas, killsafe
    folder = ideas._registry()
    for name in os.listdir(folder) if os.path.isdir(folder) else []:
        if name.isdigit() and read(os.path.join(folder, name)).split()[3:4] == [str(os.getpid())]:
            with contextlib.suppress(OSError):
                killsafe.killpg(int(name), 9)


def worker(folder):
    """The detached run itself. Every way out leaves its stage and why in state.json. A stop ends the children, not this
    process: what they had answered is kept."""
    cfg = load(os.path.join(folder, "run.json"))
    here = not cfg.get("remote")
    run = Run(folder, sampo_launch(cfg) if here else own_launch(cfg, folder))
    # T-15593: a kind compare passed runs on its local model by default, and --local names which of them do; until it passes,
    # Claude answers it
    run.local = passed_kinds(folder) & set(cfg.get("local") or MODELS) if here else set()
    # auto: a process that dies without a word (a kill) is a crash too, so each start counts as one that may go on by itself;
    # only a stop by the user clears it
    run.save(attempts=run.state["attempts"] + 1, auto=True)
    over = threading.Event()

    def watch():
        while not over.wait(0.3):
            if run.stopped():
                end_children()
    if here:  # the other machine's launcher watches the stop file itself
        threading.Thread(target=watch, daemon=True).start()
    def at_their_cap(why):  # T-15593: the user's own --max-usd is reached: only they can raise it, so nothing goes on by itself
        cap = user_cap(run.cfg)  # a run at a default cap below it may still go on by itself, up to theirs
        return why.startswith("--max-usd") and bool(cap) and (run.cfg.get("max_usd") or 0) >= cap

    try:
        run.go()
        # the tree's own verdict (no view, no plan) is not a crash, so it waits
        if run.state["stage"] == "failed" or at_their_cap(run.state["why"]):
            run.save(auto=False)
    except Stop as e:  # T-15275: a limit, a budget window or a pause goes on by itself; only a stop by the user does not
        why = STOPPED if run.stopped() else str(e)  # T-15593: theirs wins over whatever else ended it
        run.partial(f"Stopped at {run.state['stage']}: {why}")
        after = {"auto": why != STOPPED and not at_their_cap(why)}
        if here and after["auto"]:  # T-15593: not at the next tick: it waits for what stopped it to pass
            after.update(run.held(why))
        run.save(stage="stopped", why=why, **after)
    except Exception as e:
        why = f"{type(e).__name__}: {e}"
        run.partial(f"Stopped at {run.state['stage']}: {why}")
        run.save(stage="failed", why=why, auto=not run.stopped())
        raise
    finally:
        over.set()


def last_state(folder):
    """state.json, with the user's stop on it when it came as the run ended: the stop file stays until the next start."""
    state = load(os.path.join(folder, "state.json"))
    if state.get("stage") != "done" and os.path.exists(os.path.join(folder, "stop")) and not locked(folder):
        state.update(auto=False, stage="stopped", why=STOPPED)
    return state


def folder_view(folder):
    running = locked(folder)  # asked first: a worker writes its last state before it lets the lock go
    state = last_state(folder)
    state["running"] = running
    if not running and state.get("stage") not in ENDED:
        state.update(stage="stopped", why="its process is gone")
    return state


def stop(folder):
    """The user's stop: a running worker finds the stop file; a tree that had stopped by itself (a limit, a crash) no longer goes on
    by itself. Whether there was anything to stop. The state is written under the lock, so an automatic start (spawn) comes wholly
    before it, and finds the stop file, or after it, and finds the tree stopped."""
    if not os.path.isdir(folder):
        return False
    with open(os.path.join(folder, "lock"), "a", opener=nofollow) as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            write(os.path.join(folder, "stop"), "")
            return True
        path = os.path.join(folder, "state.json")
        state = load(path)
        if not state.get("auto") or state.get("stage") == "done":
            return False
        write(path, json.dumps(dict(state, auto=False, stage="stopped", why=STOPPED)))
    return True


def far(folder, action):
    """What ssh runs on the other machine, where this file lies in the tree's folder; `work` is the worker on either. Every
    answer's first line is the state, so the asking machine books the cost on each."""
    folder = os.path.abspath(folder)
    if action == "work":
        worker(folder)
    elif action == "start":
        path = os.path.join(folder, "run.json")
        cfg = load(path)
        cfg["root"] = os.path.abspath(os.path.expanduser(cfg["root"]))
        if not os.path.isdir(cfg["root"]):
            print(json.dumps({"refused": f"no such folder on that machine: {cfg['root']}"}))
            return
        write(path, json.dumps(cfg))
        started = spawn(folder, [sys.executable, "-I", os.path.abspath(__file__), folder, "work"])
        print(json.dumps(dict(folder_view(folder), started=started)))
    else:
        ended = action == "stop" and stop(folder)
        print(json.dumps(dict(folder_view(folder), **({"ended": True} if ended else {}))))
        if action in ("plan", "wishes"):  # T-15275: the wishes read as the words of the tree's own folder
            print(read(os.path.join(folder, "plan.md" if action == "plan" else "wishes.md")))


def ssh(host, words, sent=""):
    """words run on host, each one quoted for its shell: what it prints."""
    try:
        r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", "--", host, shlex.join(words)],
                           input=sent, capture_output=True, text=True, errors="replace", timeout=90)
    except subprocess.TimeoutExpired:  # its own message holds the whole command
        raise OSError(f"ssh {host}: no answer in 90 s") from None
    if r.returncode:
        raise OSError(f"ssh {host}: {(r.stderr or r.stdout).strip()[-300:] or r.returncode}")
    return r.stdout


def on_host(cfg, action):
    there = f".cache/sampo-tree/{cfg['id']}"
    return ssh(cfg["host"], ["python3", "-I", f"{there}/treerun.py", there, action])


def answer(text):
    """(the state line of the other machine's answer, what follows it)."""
    got = text.split("\n")
    for i, line in enumerate(got):
        if found := rows(line):
            return found[0], "\n".join(got[i + 1:])
    raise OSError("the other machine gave no status")


@contextlib.contextmanager
def holding():
    """One at a time over every project: what trees on other machines hold, and the booking of what they spent."""
    from sampo import core as c
    os.makedirs(c.state_dir(), exist_ok=True)
    with open(os.path.join(c.state_dir(), "tree-holds.lock"), "a", opener=nofollow) as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def remote_held(skip=""):
    """The unbooked --max-usd of every tree on another machine not seen to have ended: no ledger of ours holds it yet."""
    from sampo import core as c
    held = 0.0
    for path in glob.glob(os.path.join(glob.escape(c.projects_dir()), "*", "tree", "*", "run.json")):
        cfg = load(path)
        if cfg.get("open") and path != skip and time.time() - (cfg.get("since") or 0) < HOLD_S:
            held += max(0, (cfg.get("max_usd") or 0) - (cfg.get("booked") or 0))
    return held


def left_today(skip=""):
    """What a tree may still spend today: the day's cap, less the ledger and what trees on other machines hold."""
    from sampo import budget
    try:
        spent = budget.spent(budget.ledger(limit=None, strict=True))[0]
        return max(0.0, budget.effective(admission=True)[0]["day"] - spent - remote_held(skip))
    except budget.BudgetError as e:
        from sampo import cli
        raise cli.UsageError(str(e))


def release(folder):
    """A tree on another machine holds nothing more."""
    with holding():
        path = os.path.join(folder, "run.json")
        write(path, json.dumps(dict(load(path), open=False)))


def heard(p, folder, text):
    """(state, the rest) of an answer of the other machine: what it has spent since the last one is booked here, once."""
    from sampo import budget
    got, rest = answer(text)
    cfg = load(os.path.join(folder, "run.json"))
    usd = got.get("usd")
    state = {"id": cfg["id"], "host": cfg["host"], "stage": one_line(got.get("stage") or "?", 20),
             "why": one_line(got.get("why") or "", 300), "running": got.get("running") is True,
             "made_from": one_line(got.get("made_from") or "", 300),  # T-15593: and the branch it passed by, said there
             "usd": usd if isinstance(usd, (int, float)) and math.isfinite(usd) and usd > 0 else 0,
             "max_usd": cfg.get("max_usd"), "limit": cfg.get("pieces"),
             **{k: got[k] if isinstance(got.get(k), int) else 0 for k in ("pieces", "done")},
             **{k: [one_line(x) for x in got[k][:200]] if isinstance(got.get(k), list) else []
                for k in ("failed", "whole", "part", "unaudited", "unchecked")}}
    with holding():
        path = os.path.join(folder, "run.json")
        cfg = load(path)
        owed = state["usd"] - (cfg.get("booked") or 0)
        if owed > 1e-6:  # that machine has no ledger of ours
            budget.record("tree", round(owed, 6), project=p.slug, detail=f"tree {cfg['id']} on {cfg['host']}")
            cfg["booked"] = state["usd"]
        if not state["running"]:
            cfg["open"] = False
        write(path, json.dumps(cfg))
    write(os.path.join(folder, "state.json"), json.dumps(state))
    return state, rest


def folder_of(p, tid=None):
    """The folder of tree tid in project p; no tid: the newest."""
    from sampo import cli
    base = os.path.join(p.dir, "tree")
    if not tid:
        have = [x for x in glob.glob(os.path.join(glob.escape(base), "*", "run.json")) if ID.fullmatch(x.split(os.sep)[-2])]
        if not have:
            raise cli.UsageError('no tree in this project yet: sampo tree run "<your words>"')
        return os.path.dirname(max(have, key=os.path.getmtime))
    if not ID.fullmatch(tid) or not os.path.exists(os.path.join(base, tid, "run.json")):
        raise cli.UsageError(f"no tree {tid[:40]!r} in this project (sampo tree list)")
    return os.path.join(base, tid)


def view(p, tid=None, action="status"):
    """The tree's state; a remote one is asked over ssh (action status, or stop) and kept here."""
    folder = folder_of(p, tid)
    cfg = load(os.path.join(folder, "run.json"))
    if not cfg.get("host"):
        ended = action == "stop" and stop(folder)
        state = dict(folder_view(folder), id=cfg["id"], host="", **({"ended": True} if ended else {}))
        if goes_on_alone(state) and not state["running"]:  # T-15593
            state["outlook"] = outlook(p, folder, state)
        return state
    try:
        text = on_host(cfg, action)
    except OSError as e:
        if "can't open file" in str(e):  # its script is not there: nothing was ever started
            release(folder)
        raise
    return heard(p, folder, text)[0]


def start(p, words, host="", pieces=PIECES, max_usd=None, local=()):
    """(id, started, max_usd) of the tree for these words: a new one, or the unfinished one of the same words going on.
    local: the kinds of node to ask of a model on this machine, once compare has passed them (T-15275)."""
    from sampo import budget, cli, core as c, ideas, models
    from sampo.base import deniedfiles
    words = words.strip()
    if not words:
        raise cli.UsageError('say what the tree is for: sampo tree run "<your words>"')
    if not 1 <= pieces <= 500 or max_usd is not None and not (math.isfinite(max_usd) and max_usd > 0):
        raise cli.UsageError("--pieces takes 1 to 500, --max-usd a sum over 0")
    if set(local) - set(MODELS):
        raise cli.UsageError(f"--local takes node kinds: {', '.join(MODELS)}")
    if max_usd is not None and max_usd < LEAST:
        raise cli.UsageError(f"--max-usd {max_usd:g} is too small for even a small tree: the least is ${LEAST}")
    c.refuse_if_paused(p)
    if c.read_meta(p).get("sensitive"):
        raise cli.UsageError("this repo is marked sensitive (sampo sensitive on), so a tree can't send it to a model or to another machine")
    if models.local_only():
        raise cli.UsageError("a tree calls Claude models: not in local-only mode")
    try:
        budget.check("tree", 3 * USD["view"])
    except budget.BudgetError as e:
        raise cli.UsageError(str(e))
    root = p.root
    if host:
        got = HOST.fullmatch(host)
        if not got:
            raise cli.UsageError(f"--host takes USER@HOST:PATH, not {host[:80]!r}")
        host, root = got.groups()
    base = os.path.join(p.dir, "tree")
    key = "tree-" + hashlib.sha256("\0".join((words, host, root)).encode()).hexdigest()[:6]
    words = c.redact(words)  # after the id, before anything is written or sent: a key pasted into them stays here
    tid, n = key, 1
    while os.path.exists(os.path.join(base, tid, "run.json")):
        try:
            state = view(p, tid)
        except OSError:
            if not host:
                raise
            break  # its folder over there is gone or unreadable: send it again; an unreachable host fails there too
        if state["running"]:
            if host and max_usd is not None:  # T-15593: the worker over there reads its own run.json: the cap is sent, not only kept here
                return resume(p, tid, max_usd)
            running = os.path.join(base, tid, "run.json")
            if max_usd is not None:  # T-15593: typed for a tree that runs: it binds that one too
                keep_cap(running, max_usd)
            cfg = load(running)
            cap = user_cap(cfg)
            return tid, False, min(cfg.get("max_usd") or cap, cap) if cap else cfg.get("max_usd")
        if state["stage"] != "done":
            break
        n += 1
        tid = f"{key}-{n}"
    folder = os.path.join(base, tid)
    path = os.path.join(folder, "run.json")
    if max_usd is not None and os.path.exists(path):  # T-15593: kept even when the budget refuses this start
        keep_cap(path, max_usd)
    cfg = {"id": tid, "words": words, "root": root, "pieces": pieces, "max_usd": max_usd, "remote": bool(host),
           "secrets": deniedfiles.PATTERN, "local": sorted(set(local)), "max_usd_set": max_usd is not None,
           # T-15593: a run of the same words without one has the default cap; the typed one still holds every automatic start
           "user_cap": max_usd or user_cap(load(path)), "cap_at": load(path).get("cap_at")}
    if not host:
        spent = load(os.path.join(folder, "state.json")).get("usd") or 0
        left = left_today()
        cfg["max_usd"] = max_usd = max_usd or min(DEFAULT_USD, spent + left)
        if max_usd <= spent or max_usd < LEAST:
            raise cli.UsageError(f"budget: this tree has cost ${spent:.2f} and ${left:.2f} is left of today, and a small tree "
                                 f"needs ${LEAST}: give --max-usd over what it has cost, or wait for tomorrow")
        os.makedirs(folder, 0o700, exist_ok=True)
        cfg.update(project=p.slug, voice=c.redact(ideas.user_voice(p, 150)), git=p.root)
        write(path, json.dumps(cfg))
        lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        code = "import sys; sys.path.insert(0, sys.argv[1]); from sampo import treerun; treerun.far(sys.argv[2], 'work')"
        return tid, spawn(folder, [sys.executable, "-I", "-c", code, lib, folder], c.detached_env()), max_usd
    ssh(host, ["python3", "-I", "-c", ""])  # a machine that can't be reached holds nothing and leaves no record
    with holding():
        left, booked, fresh = left_today(path), load(path).get("booked") or 0, not os.path.exists(path)
        cfg["max_usd"] = max_usd = max_usd or min(DEFAULT_USD, booked + left)
        if not 0 < max_usd - booked <= left + 1e-9 or max_usd < LEAST:
            raise cli.UsageError(f"budget: --max-usd {max_usd:g} does not fit what is left of today (${left:.2f} beside what "
                                 f"trees on other machines hold; a small tree needs ${LEAST})")
        os.makedirs(folder, 0o700, exist_ok=True)
        # written before the start: one that gets no answer may run all the same, and holds its sum until it is seen
        since = time.time()
        write(path, json.dumps(dict(cfg, host=host, booked=booked, open=True, since=since)))
        write(os.path.join(folder, "state.json"), json.dumps({"stage": "asked", "why": "that machine has not answered yet",
                                                              "usd": booked}))
    # only this goes there: the script, the prompts, the words asked and the argv
    sent = dict(cfg, spent=booked, argv=argv("{model}", 1.0, "{root}"))
    files = {"treerun.py": read(os.path.abspath(__file__)), "run.json": json.dumps(sent),
             **{f"prompts/{n}": read(os.path.join(PROMPTS, n)) for n in sorted(os.listdir(PROMPTS))}}
    try:  # the gate of every paid start, asked here: that machine has no caps of ours
        with budget.admit("tree", p.slug, 3 * USD["view"]):
            text = ssh(host, ["python3", "-I", "-c", BOOT, tid], json.dumps(files))
    except budget.BudgetError as e:
        release(folder)
        raise cli.UsageError(str(e))
    got = answer(text)[0]
    if refused := got.get("refused"):
        if fresh:
            with holding():  # a second start of the same words may have made the folder its own meanwhile
                if load(path).get("since") == since:
                    shutil.rmtree(folder, ignore_errors=True)
        else:
            release(folder)
        raise cli.UsageError(c.plain(str(refused))[:300])
    heard(p, folder, text)
    return tid, got.get("started") is True, max_usd


def tree_folders(p):
    """The folders of the trees of project p, oldest first."""
    have = []
    for x in glob.glob(os.path.join(glob.escape(p.dir), "tree", "*", "run.json")):
        if ID.fullmatch(x.split(os.sep)[-2]):
            try:
                have.append((os.path.getmtime(x), os.path.dirname(x)))
            except OSError:  # T-15593: a tree removed since the glob is no tree; it must not abort the listing
                continue
    return [folder for _, folder in sorted(have)]


def record_of(folder):
    """T-15275: compare's record is the project's, beside its trees: one decision for every tree, not one per folder."""
    return os.path.join(os.path.dirname(folder), "compare.json")


def passed_kinds(folder):
    """T-15275: the node kinds compare has passed for a local model: the only ones that run on one."""
    got = load(record_of(folder))
    return {k for k, v in got.items() if k in COMPARED and isinstance(v, dict) and v.get("passed") is True}


def agreed(kind, mine, theirs):
    """Whether a local model's answer has the shape of Claude's for this kind: the same names (at least half), the same
    leaf flag, and findings or none alike; the wording may differ."""
    def names(text):
        return {n.lower() for n, _ in named(text)}
    if kind in ("view", "join", "gaps"):
        a, b = names(mine), names(theirs)
        return bool(a | b) and len(a & b) / len(a | b) >= 0.5 or (not a and not b)
    if kind == "split":
        leaf = [any(x.get("leaf") is True for x in rows(t)) for t in (mine, theirs)]
        return leaf[0] == leaf[1] and (leaf[0] or bool(names(mine)) == bool(names(theirs)))
    if kind == "audit":
        return any(x.get("title") for x in rows(mine)) == any(x.get("title") for x in rows(theirs))
    if kind == "check":
        return any(x.get("id") for x in rows(mine)) == any(x.get("id") for x in rows(theirs))
    return False  # T-15593: nothing compares the other kinds (COMPARED), so none of them can pass


def compare(p, folder, kinds=()):
    """T-15275: for each kind (all, or those named) its nodes Claude answered are asked again of a model on this machine.
    A kind passes when every local answer is valid, at least LOCAL_MIN nodes were asked, and at least LOCAL_AGREE of them
    agree with Claude's. The record is kept in compare.json; until a kind passes, Claude still answers it."""
    nodes = os.path.join(folder, "nodes")
    found = {}
    for name in sorted(os.listdir(nodes)) if os.path.isdir(nodes) else []:
        kind = name.split("-", 1)[0]
        if name.endswith(".md") and kind in MODELS and (not kinds or kind in kinds) \
                and os.path.exists(os.path.join(folder, "asked", name + ".prompt")):
            found.setdefault(kind, []).append(name)
    record = load(record_of(folder))
    for kind, names in sorted(found.items()):
        if kind not in COMPARED:  # T-15593: no model is asked; Claude keeps the kind
            record[kind] = {"nodes": len(names), "compared": False, "passed": False}
            continue
        names = names[:6]
        valid, same, errors = 0, 0, []
        for name in names:
            mine, prompt = read(os.path.join(nodes, name)), read(os.path.join(folder, "asked", name + ".prompt"))
            try:
                theirs = local_answer(prompt, p)
            except ValueError as e:
                errors.append(str(e)[:200])
                continue
            if VALID[kind](theirs):
                valid += 1
                same += bool(agreed(kind, mine, theirs))
        passed = len(names) >= LOCAL_MIN and valid == len(names) and same >= LOCAL_AGREE * len(names)
        record[kind] = {"nodes": len(names), "valid": valid, "agree": same, "passed": passed, "errors": errors[:2],
                        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    write(record_of(folder), json.dumps(record, indent=1))
    return {k: record[k] for k in found}


def resume(p, tid=None, max_usd=None, alone=False):
    """T-15275: sampo tree resume ID: the same tree goes on from its own folder, with no words asked again. What came back
    is kept, a piece that failed twice is asked again, and a finished tree with failed pieces asks only those.
    alone: nobody asked for it now (resume_due): with no cap of the user's it takes half of what is left of the day at most, or what
    the smallest tree needs, and it never goes past a cap the user typed (user_cap)."""
    from sampo import cli, core as c, models
    if max_usd is not None and not (math.isfinite(max_usd) and max_usd > 0):
        raise cli.UsageError("--max-usd takes a sum over 0")
    folder = folder_of(p, tid)
    path = os.path.join(folder, "run.json")
    if max_usd is not None and not alone:  # T-15593: the user's from now on, whether or not this call starts anything
        keep_cap(path, max_usd)
    cfg = load(path)
    c.refuse_if_paused(p)  # T-15593: before the host branch too: nothing is sent or started under a hold
    if c.read_meta(p).get("sensitive"):
        raise cli.UsageError("this repo is marked sensitive (sampo sensitive on), so a tree can't send it to a model")
    if models.local_only():
        raise cli.UsageError("a tree calls Claude models: not in local-only mode")
    if cfg.get("host"):
        return resume_remote(p, folder, cfg, max_usd)
    cap = user_cap(cfg)
    if folder_view(folder)["running"]:
        return cfg["id"], False, min(cfg.get("max_usd") or cap, cap) if cap else cfg.get("max_usd")
    spent = load(os.path.join(folder, "state.json")).get("usd") or 0
    left = left_today()
    if max_usd is None and not cfg.get("max_usd_set"):
        # the default cap is what is left of today, as at the first start
        max_usd = min(DEFAULT_USD, spent + (min(left, max(AUTO_LEFT, left / 2, LEAST - spent)) if alone else left))
    max_usd = max_usd or (cap if cfg.get("max_usd_set") else None) or cfg.get("max_usd") or DEFAULT_USD
    cfg["max_usd"] = max_usd = min(max_usd, cap) if alone and cap else max_usd
    if max_usd <= spent or max_usd < LEAST:
        raise cli.UsageError(f"budget: this tree has cost ${spent:.2f} and ${left:.2f} is left of today, and a small tree "
                             f"needs ${LEAST}: give --max-usd over what it has cost, or wait for tomorrow")
    with holding():  # read again: a cap typed since this call began is kept, and binds an automatic start
        now = load(path)
        if alone and user_cap(now):
            max_usd = min(max_usd, user_cap(now))
        write(path, json.dumps(dict(now, max_usd=max_usd)))
    kept = os.path.join(folder, "state.json")
    if not alone and (state := load(kept)).get("barren"):  # T-15593: asked for by the user: the stops with no answer count anew
        write(kept, json.dumps(dict(state, barren=0)))
    lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    code = "import sys; sys.path.insert(0, sys.argv[1]); from sampo import treerun; treerun.far(sys.argv[2], 'work')"
    return cfg["id"], spawn(folder, [sys.executable, "-I", "-c", code, lib, folder], c.detached_env(), alone=alone), max_usd


def resume_remote(p, folder, cfg, max_usd=None):
    """T-15275: a tree on another machine goes on: its folder is sent again with the same words and the cost it booked."""
    from sampo import budget, cli, core as c
    path = os.path.join(folder, "run.json")
    with holding():
        was = load(path)
        cfg = dict(was)
        left, booked = left_today(path), was.get("booked") or 0
        typed = user_cap(cfg) if cfg.get("max_usd_set") else None
        cfg["max_usd"] = max_usd = max_usd or typed or cfg.get("max_usd") or min(DEFAULT_USD, booked + left)
        if not 0 < max_usd - booked <= left + 1e-9 or max_usd < LEAST:
            runs = (f". If it still runs over there, it keeps its cap of ${was.get('max_usd') or 0:g}: sampo tree stop {cfg['id']} "
                    "ends it") if was.get("open") else ""
            raise cli.UsageError(f"budget: --max-usd {max_usd:g} does not fit: this tree has cost ${booked:.2f}, and ${left:.2f} is left "
                                 f"of today beside what trees on other machines hold (a small tree needs ${LEAST}){runs}")
        write(path, json.dumps(dict(cfg, open=True, since=time.time())))
    sent = dict(cfg, spent=booked, argv=argv("{model}", 1.0, "{root}"))
    files = {"treerun.py": read(os.path.abspath(__file__)), "run.json": json.dumps(sent),
             **{f"prompts/{n}": read(os.path.join(PROMPTS, n)) for n in sorted(os.listdir(PROMPTS))}}
    try:
        with budget.admit("tree", p.slug, 3 * USD["view"]):
            text = ssh(cfg["host"], ["python3", "-I", "-c", BOOT, cfg["id"]], json.dumps(files))
    except (budget.BudgetError, OSError) as e:
        sent_not = isinstance(e, budget.BudgetError)
        if was.get("open"):  # T-15593: one that may still run over there, by its old cap, holds that much; after a broken call
            # nobody knows which of the two caps it has: the higher one is held
            with holding():
                old = was.get("max_usd") or 0
                write(path, json.dumps(dict(load(path), max_usd=old if sent_not else max(old, max_usd))))
        elif sent_not:
            release(folder)
        raise cli.UsageError(str(e)) if sent_not else e
    got = answer(text)[0]
    if refused := got.get("refused"):
        release(folder)
        raise cli.UsageError(c.plain(str(refused))[:300])
    heard(p, folder, text)
    return cfg["id"], got.get("started") is True, max_usd


def waiting(p):
    """The folders of project p's trees that may go on by themselves, the budget not asked: none while one of its trees runs (one
    at a time: a running tree holds its lock), from an unattended worker's session or with the drive off."""
    from sampo import core as c
    if c.unattended_worker() or not c.read_meta(p).get("drive", True):
        return []
    folders = tree_folders(p)
    if any(locked(folder) for folder in folders):
        return []
    out = []
    for folder in folders:
        state = last_state(folder)
        if goes_on_alone(state) and not not_yet(state) and not load(os.path.join(folder, "run.json")).get("host"):
            out.append(folder)
    return out


def start_due(p, popen=None):
    """T-15593: the trigger beside a session start, at each tick (a session's sweep, the hourly timer): a tree stopped at night by a
    usage limit goes on once it may, with nobody there. The start is a process of its own in its own scope, so the tree outlives
    the timer's service. Whether one was started."""
    from sampo import core as c
    if os.environ.get("FOREMAN_NO_BACKGROUND") or not waiting(p) or left_today() < AUTO_LEFT:
        return False
    fm = os.path.join(c.PLUGIN_ROOT, "bin", "fm")
    (popen or subprocess.Popen)(c.worker_scope_argv([sys.executable, fm, "tree", "resume", "--due", "-p", p.slug]), cwd=p.root,
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                start_new_session=True, env=c.detached_env())
    return True


def resume_due(p, said=None):
    """T-15275: the unfinished tree of project p that goes on by itself now: stopped by a limit, a budget window, a pause
    or a crash, on this machine, not running, with fewer than AUTO_TRIES goes, its wait over (not_before), and budget left
    today. Returns [(id, started)]. Each start is also kept in the tree's went.txt for the next session start to say.
    T-15593: it is paid work nobody asked for at this moment, so it starts only where the user's own run would: a tree in
    Sampo's state folder (`sampo tree run` made it, never a file of the repo), not from an unattended worker's session, not
    with the drive off or a pause on, not on the last cents of the day, and one at a time. What the tree has cost counts
    against the cap it had (resume); its lock file lets one session start it. said: a list that gets one line for each start."""
    from sampo import cli, core as c
    out = []
    for folder in waiting(p):
        cfg, state = load(os.path.join(folder, "run.json")), load(os.path.join(folder, "state.json"))
        try:
            if left_today() < AUTO_LEFT:
                break
            tid, started, most = resume(p, cfg["id"], alone=True)
        except (cli.UsageError, c.PolicyError, OSError):  # still no budget, or paused: the next start asks again
            continue
        out.append((tid, started))
        if started:
            head = f"tree {tid} (here): went on by itself"
            why = f"(it had stopped: {one_line(state.get('why') or 'its process ended before it said why')})"
            cost = f"${state.get('usd') or 0:.2f} of at most ${most or 0:.2f}; stop it: sampo tree stop {tid}"
            with contextlib.suppress(OSError):  # what a tick prints goes nowhere
                write(os.path.join(folder, "went.txt"), c.plain(f"{head} at {clock(time.time())} {why}; it had cost {cost}"))
            if said is not None:
                said.append(c.plain(f"{head} just now {why}; it has cost {cost}"))
        break  # the next one at a later start: two would share what is left of the day. Not started: another session just did it
    return out


def start_lines(p, due=True):
    """T-15593: what a session start says of project p's trees: the one that just went on by itself, or, once, one that went on
    since the last session start (went.txt), then how the others stand. An unattended worker's session leaves went.txt for
    the user's own."""
    from sampo import core as c
    said = []
    due = due and not os.environ.get("FOREMAN_NO_BACKGROUND")  # as start_due: no worker in the background, no paid one either
    went = {tid for tid, started in (resume_due(p, said) if due else []) if started}
    for folder in [] if c.unattended_worker() else tree_folders(p):
        path = os.path.join(folder, "went.txt")
        if kept := read(path):
            with contextlib.suppress(OSError):
                os.unlink(path)
            if os.path.basename(folder) not in went:
                said.append(one_line(kept, 500))
    return said + [x for x in session_lines(p) if x.split()[1] not in went]


def session_lines(p):
    """T-15275: how each unfinished or failed tree of project p stands, for the start of a session. Trees on another
    machine are named, not asked (no ssh at a start). One that waits for the user is named for NAMED_DAYS (sampo tree list has all)."""
    out = []
    for folder in tree_folders(p):
        cfg, state = load(os.path.join(folder, "run.json")), last_state(folder)
        with contextlib.suppress(OSError):
            if not state.get("auto") and time.time() - os.path.getmtime(os.path.join(folder, "state.json")) > NAMED_DAYS * 86400:
                continue
        tid, stage, host = cfg.get("id") or os.path.basename(folder), state.get("stage"), cfg.get("host") or "here"
        head = f"tree {tid} ({host}):"
        why = f"{head} {one_line(stage or 'unknown', 20)}: {one_line(state.get('why') or 'its process ended before it said why')}"
        higher = needs_cap(cfg, state.get("usd") or 0) or str(state.get("why")).startswith("--max-usd")
        resume_it = f"sampo tree resume {tid}" + (" --max-usd with a higher sum" if higher else "")
        if not cfg.get("host") and folder_view(folder)["running"]:
            out.append(f"{head} running")
        elif cfg.get("host") and (state.get("running") or stage == "asked"):  # T-15593: as last heard; no ssh says more
            started = "asked to start there, no answer yet" if stage == "asked" else "started there"
            out.append(f"{head} {started}; sampo tree status {tid} asks how it stands")
        elif stage == "done" and not state.get("failed"):
            continue
        elif stage == "done":
            out.append(f"{head} done; {len(state['failed'])} piece(s) failed: {resume_it} asks only those")
        elif cfg.get("host"):
            out.append(f"{why}; it does not go on by itself: {resume_it} goes on")
        elif goes_on_alone(state):
            out.append(f"{why}; it {outlook(p, folder, state)}")
        else:
            out.append(f"{why}; {resume_it} goes on")
    return out[-8:]


def wishes_text(p, tid=None):
    """T-15275: what the tree understood from the user's words: each wish, then the words it came from, in full."""
    folder = folder_of(p, tid)
    cfg = load(os.path.join(folder, "run.json"))
    if cfg.get("host"):
        return heard(p, folder, on_host(cfg, "wishes"))[1]
    return read(os.path.join(folder, "wishes.md")) or "no wishes yet (sampo tree status ID)"


def plan_warnings(folder, plan):
    """T-15275: what is wrong with a plan's citations since it was made: the code of the files it cites that changed since
    the commit it names, else why that cannot be checked."""
    cfg = load(os.path.join(folder, "run.json"))
    if cfg.get("host"):
        return ["the code of a plan made on another machine is not checked here"]
    read_of = cfg.get("read") or {}
    made, repo = read_of.get("commit") or "", cfg.get("git") or ""
    if not made or not repo:
        return ["the plan names no commit, so its code can't be checked"]
    if git(repo, "cat-file", "-e", f"{made}^{{commit}}") is None:
        return [f"warning: the plan was made from commit {made}, which is not in this repo: its code can't be checked"]
    cited = sorted({x for x in CITED.findall(plan) if not x.startswith(("/", ".."))})
    now = (git(repo, "rev-parse", "--verify", "-q", read_of.get("branch") or "HEAD") or "").strip()
    if not cited or not now:
        return []
    names = git(repo, "diff", "--name-only", "-z", made, now, "--", *cited)
    if names is None:  # T-16034: read as "nothing changed" before
        return [f"warning: git could not compare the code with commit {made}, so what the plan cites can't be checked"]
    changed = sorted({n for n in names.split("\0") if n})
    if changed:
        return [f"warning: the code this plan cites changed since commit {made}: {', '.join(changed)}; check those lines "
                "before a builder starts"]
    return []


def said(state):
    """status as text."""
    s = state
    out = [f"{s['id']} {s.get('stage')}" + (f": {one_line(s['why'], 400)}" if s.get("why") else ""),
           f"  pieces {s.get('pieces', 0)}, audited {s.get('done', 0)}, failed {len(s.get('failed') or [])}, ${s.get('usd') or 0:.2f}"
           + (f" of ${s['max_usd']:g}" if s.get("max_usd") else "") + (f", on {s['host']}" if s.get("host") else "")]
    if s.get("outlook"):
        out.append(f"  it {s['outlook']}")
    elif s.get("host") and not s.get("running") and s.get("stage") in ("stopped", "failed"):
        out.append(f"  it does not go on by itself: sampo tree resume {s['id']} goes on")
    if s.get("made_from"):  # T-15275: what it reads, said as soon as it starts, before anything is paid
        out.append(f"  reads {one_line(s['made_from'], 400)}")
    if s.get("limit"):
        out.append(f"  --pieces {s['limit']} limits splitting, not the total")
    for key, label in (("failed", "failed twice"), ("unaudited", "not audited"), ("unchecked", "not checked"),
                       ("part", "read in part"), ("whole", "read whole at the limit")):
        if got := s.get(key):
            out.append(f"  {label}: " + one_line("; ".join(got[:10]), 400) + (f" (+{len(got) - 10} more)" if len(got) > 10 else ""))
    return "\n".join(out)


def will_read(cfg):
    """T-15593: what the tree of this run.json reads, for the line said at its start: the choice kept there, else the one its
    worker, just started, is about to keep (Run.read_line). {} for a tree on another machine, which chooses there."""
    if cfg.get("read") or cfg.get("host"):
        return cfg.get("read") or {}
    with contextlib.suppress(OSError):  # the tree has started all the same; its worker says what it could not read
        live, here = live_line(cfg["git"]), line_here(cfg["git"])
        read = (dict(live, of=here.get("branch", ""), live=True) if live and live["ahead"] >= LIVE_AHEAD else
                dict(here, live=False))
        if read.get("commit") and (skip := skipped_line(cfg["git"], read["commit"])):
            read["skipped"] = skip
        return read
    return {}


def cmd(args):
    """sampo tree run | resume | status | plan | wishes | list | stop | compare."""
    from sampo import cli, core as c
    p = cli.resolve(args)
    action, word = args.action, " ".join(args.words)
    if action in ("run", "stop", "resume", "compare") and c.unattended_worker():
        raise cli.UsageError("an unattended worker starts and stops no tree: the session that launched it does")
    try:
        if action == "run":
            tid, started, most = start(p, word, args.host or "", args.pieces, args.max_usd, tuple(args.local or ()))
            got = {"id": tid, "started": started, "max_usd": most}
            text = (f"{tid}: {'started' if started else 'already running'}; it costs at most about ${most or 0:g} (--max-usd). "
                    f"Follow it: sampo tree status {tid}; then: sampo tree plan {tid}")
            read_of = will_read(load(os.path.join(folder_of(p, tid), "run.json")))
            if read_of.get("live"):  # T-15275: said before anything is paid, as the line of work it reads
                text += (f"\nReads branch {read_of.get('branch')} at {read_of.get('commit')}, {read_of.get('ahead')} commits ahead "
                         f"of the folder's {read_of.get('of') or 'checkout'}")
            if read_of.get("skipped"):  # T-15593: one line, whatever is read
                text += "\n" + c.plain(not_read(read_of["skipped"]))
        elif action == "resume" and getattr(args, "due", False):
            lines = []
            got = {"resumed": [tid for tid, started in resume_due(p, lines) if started]}
            text = c.redact("\n".join(lines)) or "no tree of this project goes on by itself now"
        elif action == "resume":
            tid, started, most = resume(p, word.split()[0] if word else None, args.max_usd)
            got = {"id": tid, "started": started, "max_usd": most}
            text = (f"{tid}: {'resumed' if started else 'already running'}; it costs at most about ${most or 0:g}. "
                    f"Follow it: sampo tree status {tid}")
        elif action == "compare":
            parts = args.words
            tid = parts[0] if parts and ID.fullmatch(parts[0]) else None
            kinds = [x for x in (parts[1:] if tid else parts)]
            folder = folder_of(p, tid)
            if load(os.path.join(folder, "run.json")).get("host"):
                raise cli.UsageError("compare runs where the tree's folder is: on the machine that holds the tree")
            got = compare(p, folder, kinds)
            text = "\n".join("{}: not compared; nothing checks its answers against Claude's, so Claude keeps it".format(k)
                              if v.get("compared") is False else
                              f"{k}: {v['valid']}/{v['nodes']} valid, {v['agree']} agree with Claude; "
                              f"{'passes: runs on the local model' if v['passed'] else 'fails: Claude keeps it'}"
                              for k, v in got.items()) or "no node to compare: a kind needs answers from Claude first"
        elif action == "wishes":
            folder = folder_of(p, word or None)
            got = {"id": load(os.path.join(folder, "run.json")).get("id"), "wishes": wishes_text(p, word or None)}
            text = c.redact(c.plain_lines(got["wishes"])).strip()
        elif action == "status":
            got = view(p, word or None)
            text = c.redact(c.plain_lines(said(got)))
        elif action == "plan":
            folder = folder_of(p, word or None)
            cfg = load(os.path.join(folder, "run.json"))
            plan = heard(p, folder, on_host(cfg, "plan"))[1] if cfg.get("host") else read(os.path.join(folder, "plan.md"))
            plan = c.redact(c.plain_lines(plan)).strip()
            warned = plan_warnings(folder, plan) if plan and not cfg.get("host") else []
            got = {"id": cfg["id"], "plan": plan, "warnings": warned}
            text = "\n".join([*warned, plan]) if plan else f"{cfg['id']}: no plan yet (sampo tree status {cfg['id']})"
        elif action == "stop":
            got = view(p, word or None, "stop")
            text = (f"{got['id']}: stopping; the same words go on from here" if got["running"] else
                    f"{got['id']}: stopped, and it no longer goes on by itself; sampo tree resume {got['id']} goes on" if got.get("ended")
                    else c.redact(c.plain(f"{got['id']}: {got.get('stage')}" + (f" ({got['why']})" if got.get("why") else ""))
                             + "; nothing to stop"))
        else:  # list: what this machine last saw, no ssh
            got = []
            for path in sorted(glob.glob(os.path.join(glob.escape(p.dir), "tree", "*", "run.json")), key=os.path.getmtime):
                cfg, folder = load(path), os.path.dirname(path)
                state = load(os.path.join(folder, "state.json")) if cfg.get("host") else folder_view(folder)
                got.append({"id": cfg.get("id"), "stage": state.get("stage", "?"), "usd": state.get("usd") or 0,
                            "host": cfg.get("host", ""), "words": " ".join(str(cfg.get("words")).split())[:80]})
            text = c.redact("\n".join(c.plain(f"{x['id']} {x['stage']} ${x['usd']:.2f} {x['host']} {x['words']}") for x in got)
                            or "no tree yet")
    except (OSError, subprocess.SubprocessError) as e:
        raise cli.UsageError(c.plain(str(e))[:400])
    cli.out(args, got, text)


if __name__ == "__main__":
    far(sys.argv[1], sys.argv[2])
