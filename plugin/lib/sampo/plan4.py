"""sampo plan4 ID (T-7288): the calls the plan_4*.sh scripts made, as one verb. Those scripts (131 of them, one per task,
written by hand) ran `sampo task ac ID edit N --verify CMD`, `sampo task set ID --section S --text T` (the `s` helper),
`sampo task ac ID add "TEXT :: CMD"`, `sampo task step ID add TEXT`, `sampo task log ID TEXT` and `sampo lane brief ID`.

The verb runs those same handlers in-process, in that order, and stops at the first call that fails (no later call runs).
Every flag is checked before the first call. Before each call it checks the task: a call whose effect is already there
(the same verify on that criterion, the same criterion text, the same section text, the same step, the same log line,
the same field value) is skipped, so a second run changes nothing. Text matches are exact, never substrings.
--dry-run prints the chain (one `sampo …` line per call; `# already: …` for one that would be skipped) and writes nothing."""
import contextlib
import io
import re
import shlex
import sys

from sampo import core as c  # noqa: E402  (the verb's module is imported only when it runs)

_CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")  # a brief's escape codes never reach the terminal from this verb
_AC_LINE = re.compile(r"^- \[.\] (.*)$")


def chain(tid, verify=(), section=(), set_=(), ac=(), step=(), log=(), brief=False):
    """The argv calls for these flags, in run order, each a list without the leading `sampo`. Raises ValueError naming
    the first flag that is not well formed: nothing runs for a malformed flag."""
    calls = []
    for v in verify:
        n, sep, cmd = v.partition("=")
        if not (sep and n.strip().isdigit() and cmd.strip()):
            raise ValueError(f"--verify takes N=CMD (criterion number, then its verify), not {v!r}")
        calls.append(["task", "ac", tid, "edit", n.strip(), "--verify", cmd])
    for s in section:
        name, sep, text = s.partition("=")
        if not (sep and name.strip()):
            raise ValueError(f"--section takes NAME=TEXT, not {s!r}")
        calls.append(["task", "set", tid, "--section", name, "--text", text])
    for kv in set_:
        key, sep, value = kv.partition("=")
        if not (sep and key.strip()):
            raise ValueError(f"--set takes KEY=VALUE, not {kv!r}")
        calls.append(["task", "set", tid, kv])
    for text in ac:
        if not text.strip():
            raise ValueError("--ac takes the criterion text, and an empty one is refused")
        calls.append(["task", "ac", tid, "add", text])
    for text in step:
        if not text.strip():
            raise ValueError("--step takes the step text, and an empty one is refused")
        calls.append(["task", "step", tid, "add", text])
    for text in log:
        if not text.strip():
            raise ValueError("--log takes the log line, and an empty one is refused")
        calls.append(["task", "log", tid, text])
    if brief:
        calls.append(["lane", "brief", tid])
    return calls


def already(b, argv):
    """True when the call's effect is already on the brief b, so running it again would only repeat it."""
    if b is None:
        return False
    if argv[:2] == ["task", "ac"] and argv[3] == "edit":
        return (int(argv[4]), argv[6]) in list(b.verify_cmds())
    if argv[:2] == ["task", "ac"] and argv[3] == "add":
        text = c.split_verify(argv[4])[0].strip()
        for ln in b.section("Acceptance criteria").splitlines():
            m = _AC_LINE.match(ln)
            if m and c.split_verify(m.group(1))[0].strip() == text:
                return True
        return False
    if argv[:2] == ["task", "set"] and argv[3] == "--section":
        return b.section(argv[4]).strip() == argv[6].strip()
    if argv[:2] == ["task", "set"]:
        key, _, value = argv[3].partition("=")
        return str(b.meta.get(key, "")) == value
    if argv[:2] == ["task", "step"]:
        return argv[4] in [s.text for s in b.steps()]
    if argv[:2] == ["task", "log"]:
        logged = c.redact(argv[3])  # append_log stores the redacted line: "- <ts> <text>", ts has no space
        for ln in b.section("Log").splitlines():
            if ln.startswith("- ") and ln[2:].partition(" ")[2] == logged:
                return True
        return False
    return False  # lane brief reads the task and is never skipped


def _show(argv):
    """One line per call: a newline inside an argument is shown as \\n (the display only; the call gets the real text)."""
    return "sampo " + shlex.join([a.replace("\n", "\\n") for a in argv])


def _brief_lines(text):
    """The lines a lead reads from a brief: the launch, refusal, gate, plan and rival lines (the scripts' grep), with
    control characters removed."""
    keep = ("launch", "refus", "gate", "plan", "rival")
    return [_CTRL.sub("", ln)[:260] for ln in text.splitlines() if ln and "://" not in ln and any(k in ln for k in keep)]


def run(args, calls, p, say):
    """Run the calls in order through the verbs' own handlers. Returns the first nonzero exit, or 0."""
    from sampo import cli
    project = getattr(args, "project", None)
    prefix = ["-p", project] if project else []
    done = skipped = 0
    for i, argv in enumerate(calls, 1):
        if already(c.find_brief(p, args.id), argv):
            skipped += 1
            say(f"# already: {_show(argv)}")
            continue
        is_brief = argv[:2] == ["lane", "brief"]
        buf = io.StringIO()
        with contextlib.ExitStack() as stack:
            if is_brief:  # the brief's text is read here: its launch, refusal and plan lines, not the whole thing
                stack.enter_context(contextlib.redirect_stdout(buf))
                stack.enter_context(contextlib.redirect_stderr(buf))
            try:
                rc = cli.main(prefix + argv)
            except SystemExit as e:
                rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        if is_brief:
            text = buf.getvalue()
            if rc:
                sys.stderr.write(_CTRL.sub("", text))
            else:
                for ln in _brief_lines(text):
                    say(ln)
        if rc:
            print(f"sampo plan4: stopped at call {i} of {len(calls)} ({_show(argv)}): exit {rc}; "
                  f"the calls after it did not run", file=sys.stderr)
            return rc
        done += 1
    say(f"plan4 {args.id}: {done} call{'' if done == 1 else 's'} run, {skipped} already in place.")
    return 0


def cmd_plan4(args):
    from sampo import cli
    p = cli.resolve(args, create=False)  # -p SLUG names the project, else the cwd's; a bare cwd is a usage error
    if p is None:
        raise cli.UsageError("sampo plan4 runs inside a project: cd into one, or pass -p PROJECT")
    args.id = args.id.upper()
    try:
        calls = chain(args.id, verify=args.verify, section=args.section, set_=args.set, ac=args.ac, step=args.step,
                      log=args.log, brief=args.brief)
    except ValueError as e:
        raise cli.UsageError(str(e)) from None
    if not calls:
        raise cli.UsageError("sampo plan4 ID needs at least one of --verify, --section, --set, --ac, --step, --log or --brief")
    if args.dry_run:  # reads the task only to mark the calls already in place; a task not made yet shows every call
        b = c.find_brief(p, args.id)
        lines = [f"# already: {_show(a)}" if already(b, a) else _show(a) for a in calls]
        return cli.out(args, {"task": args.id, "dry_run": True, "calls": [_show(a) for a in calls]}, "\n".join(lines))
    return run(args, calls, p, print) if not getattr(args, "json", False) else _json(args, calls, p)


def _json(args, calls, p):
    """--json: the run's own lines are dropped; the one object says what ran and the exit."""
    from sampo import cli
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = run(args, calls, p, lambda s: None)
    cli.out(args, {"task": args.id, "calls": [_show(a) for a in calls], "exit": rc}, None)
    return rc
