"""Reproduce Sampo's doctor and replay diagnostics on a private linked checkout.

Run with python3 -I scripts/sampo_selfcheck.py from a clean, trusted Sampo worktree.
Neither command can see the operator's registry or session history. No PM credit.
"""
import argparse
import contextlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
CHECKS = ("doctor", "replay")
BASE = {"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "LANG": "C.UTF-8",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_OPTIONAL_LOCKS": "0",
        "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_ALLOW_PROTOCOL": ""}
GUEST = dict(BASE, HOME="/home/probe", FOREMAN_HOME="/work", FOREMAN_STATE="/home/probe/state",
             PATH="/work/plugin/bin:/usr/bin:/bin", XDG_RUNTIME_DIR="/run/probe", TMPDIR="/tmp",
             CLAUDE_CONFIG_DIR="/home/probe/.claude", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
             FOREMAN_NO_LOCAL_MODELS="1", FOREMAN_NO_BACKGROUND="1", PYTHONDONTWRITEBYTECODE="1")

# This program is only passed to the isolated interpreter. It has no host entry point.
PREPARE = r"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, "/work/plugin/lib")
from sampo import core
p = core.init_project("/work", sensitive=False)
core.regen_views(p, mirror=False)
if [project.root for project, _ in core.all_projects()] != ["/work"]:
    raise RuntimeError("expected a single Sampo checkout in the temporary registry")
claude = Path(os.environ["CLAUDE_CONFIG_DIR"])
folder = claude / "projects/-work"
(folder / "memory").mkdir(parents=True)
(claude / "CLAUDE.md").write_text("# Diagnostic fixture\nOnly examine the Sampo checkout.\n")
(folder / "memory/MEMORY.md").write_text("# Diagnostic fixture\nUse Sampo's test fixtures in the disposable home.\n")
if sys.argv[1] == "replay":
    # Exercise the real session reader on checked-in Sampo tool use, without replay --accept.
    session = Path("plugin/tests/fixtures/claude-worker-stream.jsonl")
    count = 0
    with (folder / "sample.jsonl").open("x") as f:
        for line in session.read_text().splitlines():
            content = json.loads(line).get("message", {}).get("content", [])
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "Bash":
                    print(json.dumps({"cwd": "/work", "message": {"content": [block]}}), file=f)
                    count += 1
    if not count:
        raise RuntimeError("no fixture commands to replay")
os.execv("/work/plugin/bin/fm", ["fm", sys.argv[1]])
"""


def git(*args):
    return subprocess.run(["/usr/bin/git", "--no-replace-objects", "-c", "core.fsmonitor=false", *args],
                          cwd=ROOT, env=BASE, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          timeout=30, check=True, text=True).stdout


def checkout():
    # Never expose a primary checkout's state/, settings or private session store.
    dot = ROOT / ".git"
    if dot.is_symlink() or not dot.is_file():
        raise ValueError("use a private linked Sampo worktree")
    admin = Path(git("rev-parse", "--absolute-git-dir").strip())
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    if (admin.parent != common / "worktrees" or common.name != ".git"
            or (admin / "gitdir").read_text().strip() != str(dot)):
        raise ValueError("expected a registered linked checkout")
    for part in (admin / "index", common / "objects"):
        if part.is_symlink() or part.resolve(strict=True) != part:
            raise ValueError("indirect Git metadata")
    head = git("rev-parse", "--verify", "HEAD^{commit}").strip()
    if any(entry.startswith("160000 ") for entry in git("ls-files", "--stage", "-z").split("\0")):
        raise ValueError("cannot expose nested repositories")
    if (not re.fullmatch("[a-f0-9]{40}|[a-f0-9]{64}", head)
            or git("diff", "--no-ext-diff", "--no-textconv", "--name-only", "HEAD")):
        raise ValueError("a clean commit is required")
    caches = set()
    for rel in filter(None, git("ls-files", "--others", "-z").split("\0")):  # includes ignored files
        path = Path(rel)
        if "__pycache__" not in path.parts[:-1]:
            raise ValueError("the worktree contains additional files")
        caches.add(str(Path(*path.parts[:path.parts.index("__pycache__") + 1])))
    return head, admin / "index", common / "objects", sorted(caches)


def _doctor_caches(stack):
    """Only the private linked checkout can supply mount points. Guest writes stay in tmpfs."""
    mounts = []
    for rel in ("plugin/lib", "plugin/lib/sampo"):
        parent = ROOT / rel
        if not parent.is_dir():
            continue
        path = parent / "__pycache__"
        if path.resolve() != path or path.is_symlink():
            raise ValueError("indirect diagnostic cache")
        try:
            path.mkdir(mode=0o700)
        except FileExistsError:
            if not path.is_dir():
                raise ValueError("invalid diagnostic cache")
        else:
            # Never remove a pre-existing directory or anything written by a different process.
            stack.callback(path.rmdir)
        mounts.append(str(path.relative_to(ROOT)))
    return mounts


def command(verb, here, meta, *, writable=()):
    if verb not in CHECKS:
        raise ValueError("unknown diagnostic")
    head, index, objects, caches = meta
    # The guest's Git view is detached at the worktree's real HEAD. No user or repository
    # settings, other worktrees, credentials, hooks or remotes are mounted.
    # Bind just this disposable directory so doctor measures the actual temporary filesystem.
    (here / "home").mkdir(mode=0o700)
    (here / "HEAD").write_text(head + "\n")
    (here / "gitfile").write_text("gitdir: /git\n")
    (here / "passwd").write_text(f"probe:x:{os.getuid()}:{os.getgid()}:probe:/home/probe:/bin/sh\n")
    cmd = ["/usr/bin/bwrap", "--unshare-all", "--unshare-user", "--disable-userns",
           "--die-with-parent", "--new-session", "--proc", "/proc", "--dev", "/dev",
           "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib",
           "--symlink", "usr/lib64", "/lib64", "--ro-bind", str(here / "passwd"), "/etc/passwd",
           "--tmpfs", "/run", "--perms", "0700", "--dir", "/run/probe",
           "--size", str(256 << 20), "--tmpfs", "/tmp", "--bind", str(here / "home"), "/home/probe",
           "--dir", "/git/refs",
           "--ro-bind", str(here / "HEAD"), "/git/HEAD", "--ro-bind", str(index), "/git/index",
           "--ro-bind", str(objects), "/git/objects", "--ro-bind", str(ROOT), "/work",
           "--ro-bind", str(here / "gitfile"), "/work/.git"]
    # Each doctor invocation starts empty. Cover stale caches before reading checkout code.
    for path in sorted(set(caches).union(writable)):
        if path in writable:
            cmd += ["--size", str(64 << 20), "--tmpfs", "/work/" + path]
        else:
            cmd += ["--tmpfs", "/work/" + path, "--remount-ro", "/work/" + path]
    flags = ["-I"] if writable else ["-I", "-B"]
    return cmd + ["--chdir", "/work", "--", "/usr/bin/python3", *flags, "-c", PREPARE, verb]


def diagnostic(verb, meta):
    with tempfile.TemporaryDirectory(prefix="sampo-diagnostic-", dir="/tmp") as work, contextlib.ExitStack() as stack:
        writable = _doctor_caches(stack) if verb == "doctor" else ()
        env = GUEST.copy()
        if writable:
            env.pop("PYTHONDONTWRITEBYTECODE", None)
        argv = command(verb, Path(work), meta, writable=writable)
        run = subprocess.run(argv, env=env, stdin=subprocess.DEVNULL,
                             timeout=3600, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, errors="replace")
    print(run.stdout, end="")
    if run.returncode:
        return run.returncode
    if verb == "doctor":
        complete = re.search(r"(?m)^fm doctor: OK \([1-9]\d* pass, \d+ warn, 0 fail\)$", run.stdout)
    else:
        complete = (re.search(r"(?m)^Guard replay: [1-9]\d* real commands ", run.stdout)
                    and re.search(r"(?m)^  guard cases: [1-9]\d* labelled, 0 drifted$", run.stdout))
    if not complete:
        raise ValueError("missing or incomplete native diagnostic summary")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("verb", nargs="?", choices=CHECKS)
    args = parser.parse_args(argv)
    try:
        meta = checkout()
        ok = True
        for name in ((args.verb,) if args.verb else CHECKS):
            print(f"Diagnostic only · fm {name} at {meta[0]}\n"
                  "Disposable registry, memory and session fixtures. No operator history, baseline or merge proof.",
                  flush=True)
            status = diagnostic(name, meta)
            print(f"Diagnostic fm {name} exit {status}", flush=True)
            ok &= status == 0
        if checkout() != meta:
            raise ValueError("the diagnostic checkout changed")
        return 0 if ok else 1
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Isolated check unavailable: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
