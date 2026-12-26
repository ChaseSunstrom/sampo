"""T-10683: a porcelain for people. Four short verbs (make, review, land, undo) and a --terse one-line form of status, why
and cost. Each verb runs the existing verb through cli.main, as a person typing it would (its refusals, Next lines and lock
handling come with it), and only summarizes the captured output: the default is one line, --explain prints what the verb
printed. Ceremony: the stage table decides, through hitl.stage_hold (the same gate `lane land` itself applies): a stage on ask is
answered only by a person at a real terminal; an agent session never answers it, and a confined process or one with no
terminal is held, never let through. land has no gate of its own here: `lane land` gates it. Nothing here loosens the table."""
import contextlib
import io
import json
import sys

from sampo import core as c

LINE = 120  # a one-line summary's longest text; the rest is --explain


def _first(text, cap=LINE):
    """The first non-blank line, cut at cap characters; cap None keeps it whole (a refusal's line must read in full)."""
    for ln in text.splitlines():
        if ln.strip():
            ln = ln.strip()
            return ln if cap is None or len(ln) <= cap else ln[:cap - 3] + "..."
    return ""


def project_of(args):
    """The project a verb names, resolved once for its gate and its action alike: -p, then the cwd's, then $FOREMAN_PROJECT
    (cli.resolve, the rule every verb uses). No project is a UsageError, so a gate is never skipped for want of one."""
    from sampo import cli
    return cli.resolve(args, create=False)


def run_verb(p, argv):
    """The existing verb named by argv, run as the command line would, against project p by its slug: (rc, stdout, stderr).
    Its logic is not copied here."""
    from sampo import cli
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = cli.main(["-p", p.slug, *argv])
        except SystemExit as e:  # argparse's own exits (a usage error, --help)
            rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    return (rc if isinstance(rc, int) else 0), out.getvalue(), err.getvalue()


def held(p, stage, task_id, verb):
    """None when the stage lets the verb go on, else the line that holds it: the shared gate (hitl.stage_hold), so a person
    answers at a real terminal and an agent session never does. p is the project the verb acts on (project_of)."""
    from sampo import hitl
    return hitl.stage_hold(p, stage, [task_id], verb, f"sampo {verb}")


def _explain(out, err):
    # Keep the one-stream report on stdout, including an error-only refusal.
    sys.stdout.write(out or err)
    if out and err:
        sys.stderr.write(err)


def _emit(args, verb, ok, detail, out, err):
    if getattr(args, "explain", False):
        _explain(out, err)
        return
    print(f"{verb}: {'ok' if ok else 'failed'}{': ' + detail if detail else ''}")


def cmd_make(args):
    ask = " ".join(args.words).strip()
    if not ask:
        print("make: say what to build, in words: make \"add a retry to the mailer\"")
        return 2
    p = project_of(args)
    hold = held(p, "intake", None, "make")
    if hold:
        print(hold)
        return 2
    rc, out, err = run_verb(p, ["task", "new", ask, "--type", "FEATURE", "--tier", "S", "--json"])
    if rc == 0 and not getattr(args, "explain", False):
        try:
            tid = json.loads(out)["id"]
        except (ValueError, KeyError):
            tid = ""
        print(f"make: filed {tid or '?'}; sampo run builds it")
        return 0
    _emit(args, "make", rc == 0, _first(err or out), out, err)
    return rc


def cmd_review(args):
    rc, out, err = run_verb(project_of(args), ["check"])
    detail = "" if rc == 0 else _first(out or err)
    _emit(args, "review", rc == 0, detail or ("gates green" if rc == 0 else ""), out, err)
    return rc


def cmd_land(args):
    p = project_of(args)  # the land stage is gated inside `lane land` itself, the one place every land passes (T-13430)
    rc, out, err = run_verb(p, ["lane", "land", args.task])
    detail = _first(out or err) if rc == 0 else _first(err or out, cap=None)  # a refusal reads in full
    if rc == 0 and not detail:  # a silent success is named, so nobody reads a no-op as a land
        detail = "it printed nothing; sampo lane list shows the lanes"
    _emit(args, "land", rc == 0, detail, out, err)
    return rc


def cmd_undo(args):
    """A preview only: task revert names the commits and the git command and never reverts (T-0732), so nothing here does
    either; the person runs that command. --explain prints the whole preview, with the command."""
    rc, out, err = run_verb(project_of(args), ["task", "revert", args.task])
    if getattr(args, "explain", False):
        _explain(out, err)
        return rc
    if rc:
        print(f"undo: failed: {_first(err or out)}")
        return rc
    print(f"undo: {_first(out)}; nothing reverted (--explain has the git command)")
    return 0


def terse(fn, verb, **shape):
    """A verb's --terse form: its own handler run with its output captured, then its first line (shape: flags the one-line
    form sets on the handler, such as state's --line); without --terse the handler runs as it always did."""
    def run(args):
        if not getattr(args, "terse", False):
            return fn(args)
        for k, v in shape.items():
            setattr(args, k, v)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = fn(args)
        print(f"{verb}: {_first(buf.getvalue()) or 'nothing to show'}")
        return rc if isinstance(rc, int) else 0
    run.module = getattr(fn, "module", None) or fn.__module__  # lazy handlers name their implementation
    return run
