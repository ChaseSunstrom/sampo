"""fm task auto: one call for the routine that closes a task (T-7934).

The routine a session repeated five times in two sessions (T-6388's repeat record): record a step's evidence, then
finish the task (with its commit). Each call is the real sampo verb run as its own process, so every
gate and refusal is the one a typed call would meet. The routine stops on the first call that exits non-zero, and
that call's own output (its refusal and the fix it names) is what the caller reads.
"""
import json
import os
import re
import subprocess
import sys


WAIT_ROUNDS = 3  # Each task wait blocks for up to 100 s. A pending result leaves the task open.


def routine_calls(task, step, run, audit=None, commit=None, docs=None, background=False, with_files=()):
    """The argv lists the routine runs, in order (without the leading 'sampo').

    Values go in as --flag=VALUE: a value that starts with '-' (a commit message, a run string) stays a value; as a
    separate argv element argparse would read it as a flag, after the first finish had already closed the task.
    T-9633: background is typed evidence --background, so the check runs detached and the routine waits for its result
    before the finish (a finish before the record would refuse); with_files are typed finish --with FILE, with the commit."""
    calls = [["task", "evidence", task, f"--step={step}", f"--run={run}"]]
    if background:
        calls[0].append("--background")
        calls.append(["task", "wait", task])
    close = ["task", "finish", task]
    if audit:
        close.append(f"--audit={audit}")
    if docs:
        close.append(f"--docs={docs}")
    if commit:  # T-7934 review: one finish carries the commit; a second finish found a lane's auto commit already made
        close.append(f"--commit={commit}")
        close.extend(f"--with={path}" for path in with_files)
    calls.append(close)
    return calls


def self_command():
    """The launcher this process runs, run by this Python: each child is the same program, a lane's own plugin
    included (its launcher re-execs). Falls back to `sampo` on PATH when the launcher is not a file (T-7934).
    A bare name (typed from a shell as `sampo`) is never tested against the cwd: a file named sampo there is not the
    launcher, so only a path (it has a separator) counts. ponytail: a relative path is taken as given; add which-lookup if needed."""
    arg0 = sys.argv[0] if sys.argv else ""
    if arg0 and os.sep in arg0 and os.path.isfile(arg0):
        return [sys.executable, os.path.realpath(arg0)]
    return ["sampo"]


def run_routine(task, step, run, audit=None, commit=None, docs=None, command=("sampo",), project=None, quiet=False,
                runner=subprocess.run, background=False, with_files=()):
    """Run the routine's calls; stop on the first non-zero exit.

    A child names the project (`-p`) only when the caller did (T-7934 review: a slug from a lane resolves to the main
    checkout, so a child runs where the caller did not; with no flag each child resolves from the same cwd). quiet (--json)
    sends the children's output to stderr, so the caller's stdout holds only its own JSON.
    command is the program argv (self_command() from the verb); Returns (exit_code, ran) where ran is a list of
    (argv, exit_code) for the calls that ran. An empty --audit, --docs or --commit is refused before any call (T-7934
    review): the routine would otherwise drop it and still exit 0 with the commit the user asked for left out."""
    for flag, value in (("--audit", audit), ("--docs", docs), ("--commit", commit)):
        if value is not None and not str(value).strip():
            sys.stderr.write(f"{flag} is empty: give it a value or leave the flag out\n")
            return 2, []
    if any(not str(f).strip() for f in with_files):  # T-9633: an empty --with is refused before any call, as --commit is
        sys.stderr.write("--with is empty: give it a file or leave the flag out\n")
        return 2, []
    if with_files and not commit:  # T-9633: a file to commit with no commit would be dropped without a word
        sys.stderr.write("--with needs --commit: the files are committed with the task's commit\n")
        return 2, []
    ran = []
    head = list(command) + (["-p", project] if project else [])
    calls = routine_calls(task, step, run, audit=audit, commit=commit, docs=docs,
                          background=background, with_files=with_files)
    if background:
        # A plain wait exits 0 even if another waiter took the receipt. Require this exact launch before closing.
        evidence = calls.pop(0)
        result = runner(head + evidence + ["--json"], stdout=subprocess.PIPE)
        if result.returncode:
            return result.returncode, [(evidence, result.returncode)]
        try:
            launch = json.loads(result.stdout)["launch"]
        except (KeyError, TypeError, ValueError):
            launch = None
        if not isinstance(launch, str) or not re.fullmatch(r"[0-9]{1,24}", launch):
            sys.stderr.write(f"{task}: missing background receipt, check `sampo task wait {task}` before finishing\n")
            return 1, [(evidence, 1)]
        ran.append((evidence, 0))
        calls[0].append(f"--bg-launch={launch}")
    for argv in calls:
        rounds = WAIT_ROUNDS if argv[:2] == ["task", "wait"] else 1
        for _ in range(rounds):
            code = (runner(head + argv, stdout=sys.stderr) if quiet else runner(head + argv)).returncode
            ran.append((argv, code))
            if code != 124:
                break
        if code:
            return code, ran
    return 0, ran
