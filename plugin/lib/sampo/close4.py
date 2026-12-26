"""sampo close4 (T-7289): the one close the claude-ops close_4*.sh scripts wrote by hand, as a verb: focus the task, prove it,
then finish it only if the proof passed, and show it. Each step is its own sampo call, a child process with no pipe, so
the status a step exits with is the one read: the first step that exits nonzero stops the chain and nothing after it
runs. The script versions also ran `sampo code` and a number of record-keeping calls (task set, lane accept, evidence);
those are not part of the close and stay out of this verb (see the task's decision)."""
import os
import shlex
import subprocess
import sys

SAMPO = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "bin", "sampo")


def chain(tid, run, finish_args=(), timeout=None, project=None, steps=(), review=False):
    """The sampo argument lists one close makes, in order. finish_args are the flags sampo task finish takes (its audit,
    lens, lesson and docs); a project is passed to each call as -p. T-14039: steps are the brief's step numbers the same
    command is recorded under first; review asks the task's lens reviewers after the proof (audit run writes their brief,
    asks them and records each lens), and the finish then judges what they found."""
    pre = ["-p", project] if project else []
    prove = ["task", "prove", tid, "--run", run] + (["--timeout", str(timeout)] if timeout else [])
    return [
        pre + ["focus", tid],
        *(pre + ["task", "evidence", tid, "--step", str(n), "--run", run] for n in steps),
        pre + prove,
        *([pre + ["audit", "run", tid]] if review else []),
        pre + ["task", "finish", tid, *finish_args],
        pre + ["task", "show", tid],
    ]


def _sampo(argv):
    """One sampo call, its output going to the terminal as it runs; its exit status is returned."""
    return subprocess.run([sys.executable, SAMPO, *argv], check=False).returncode


def run_chain(steps, runner=None):
    """Run the steps in order until one exits nonzero. Returns (exit status, the failing step) or (0, None)."""
    runner = runner or _sampo
    for argv in steps:
        rc = runner(argv)
        if rc:
            return rc, argv
    return 0, None


def cmd_close4(args):
    finish = list(getattr(args, "finish", None) or [])
    if finish[:1] == ["--"]:
        finish = finish[1:]
    steps = chain(args.id, args.run, finish, timeout=args.timeout, project=getattr(args, "project", None),
                  steps=getattr(args, "step", None) or (), review=getattr(args, "review", False))
    if args.dry_run:
        for argv in steps:
            print("sampo " + shlex.join(argv))
        return 0
    rc, failed = run_chain(steps)
    if rc:
        print(f"sampo close4: stopped at `sampo {shlex.join(failed)}` (exit {rc}); the calls after it did not run",
              file=sys.stderr)
    return rc
