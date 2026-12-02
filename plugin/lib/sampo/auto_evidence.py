"""fm task auto: one call for the routine that closes a task (T-7934).

The routine a session repeated five times in two sessions (T-6388's repeat record): record a step's evidence, then
finish the task (with its commit). Each call is the real sampo verb run as its own process, so every
gate and refusal is the one a typed call would meet. The routine stops on the first call that exits non-zero, and
that call's own output (its refusal and the fix it names) is what the caller reads.
"""
import os
import subprocess
import sys


def routine_calls(task, step, run, audit=None, commit=None, docs=None):
    """The argv lists the routine runs, in order (without the leading 'sampo').

    Values go in as --flag=VALUE: a value that starts with '-' (a commit message, a run string) stays a value; as a
    separate argv element argparse would read it as a flag, after the first finish had already closed the task."""
    calls = [["task", "evidence", task, f"--step={step}", f"--run={run}"]]
    close = ["task", "finish", task]
    if audit:
        close.append(f"--audit={audit}")
    if docs:
        close.append(f"--docs={docs}")
    if commit:  # T-7934 review: one finish carries the commit; a second finish found a lane's auto commit already made
        close.append(f"--commit={commit}")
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
                runner=subprocess.run):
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
    ran = []
    head = list(command) + (["-p", project] if project else [])
    for argv in routine_calls(task, step, run, audit=audit, commit=commit, docs=docs):
        code = (runner(head + argv, stdout=sys.stderr) if quiet else runner(head + argv)).returncode
        ran.append((argv, code))
        if code != 0:
            return code, ran
    return 0, ran
