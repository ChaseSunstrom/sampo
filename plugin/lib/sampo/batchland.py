"""T-13445: `sampo lane land-batch ID`, the tail of a lead batch for one finished lane as one verb (it replaces the lead's
hand scripts merge_lane.sh and accept_bN.sh). In order: accept with the brief's audits (`--no-land`, so no background land
holds the trunk lock and an unexpected start holds the batch); the adversary review at the tip when the lane is risky or
SECURITY; a direct merge (`lane merge --now`) retried every MERGE_RETRY seconds up to --deadline, stopping at once on a hold
a retry cannot change (a lane or stage hold, missing acceptance, a conflict); then, once no other `lane land --merged` runs,
the laneless close pass (`lane land --merged`). A dry run (the default) prints the plan and runs nothing; --run does it."""
import os
import re
import shlex
import subprocess
import sys
import time

from sampo import core as c

MERGE_DEADLINE = 10800  # seconds the direct merge is retried by default: the hand scripts' three hours
MERGE_RETRY = 60  # seconds between tries
MERGE_REPEAT = 3  # a third identical refusal needs a changed plan, even when another reason intervened
CLOSE_WAIT = 7200  # seconds the close pass waits for another `lane land --merged` to finish
POLL = 30  # seconds between polls of that wait
ACCEPT_TIMEOUT = 3600
REVIEW_TIMEOUT = 2400  # the adversary review's own --timeout (REVIEW_SECONDS) runs inside it
REVIEW_SECONDS = 1800
MERGE_TIMEOUT = 3600
CLOSE_TIMEOUT = 14400
# T-13768: a lane hold includes its kind. The final review_hold_now recheck can still
# return a bare "held:" for the same task after a block or ownership change.
_HOLD = re.compile(r"held(?: \([\w-]+\))?:")
_LEGACY_HOLD = re.compile(r"\b(?:not reviewed at this tip|not accepted|conflict(?:s|ed)?|held: the land stage)\b", re.I)
_NOISE = ("Next:", "(Next:", "[Sampo:", "⚠ Needs you:", "sampo: running the lane's own plugin")
LOCK_NOISE = "sampo: waiting for the project lock"
AUDIT_SECTION = "Audits"
SAMPO_BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "bin", "sampo")
_BG_LAND = "land started in the background (pid "
CLEARED = re.compile(r"adversary ok")  # the adversary review's verdict line (audit run prints "<id>: adversary ok.")


class Live:
    """The real calls: sampo's own verbs as subprocesses in the main checkout, git, /proc and the clock."""

    def __init__(self, main, quiet=False):
        self.main, self.quiet = main, quiet

    def note(self, line):
        if not self.quiet:
            print(line, flush=True)

    def run(self, argv, timeout):
        env = dict(os.environ, SAMPO_SLOT_PRIORITY="1")
        try:
            r = subprocess.run([sys.executable, SAMPO_BIN, *argv], cwd=self.main, env=env, capture_output=True, text=True,
                               timeout=timeout)
            rc, text = r.returncode, (r.stdout or "") + "\n" + (r.stderr or "")
        except subprocess.TimeoutExpired as e:
            rc, text = 124, _text(e.stdout) + "\n" + _text(e.stderr) + f"\n(timed out after {timeout} s)"
        return rc, "\n".join(ln for ln in text.splitlines() if not ln.startswith(LOCK_NOISE))

    def sleep(self, s):
        time.sleep(s)

    def now(self):
        return time.monotonic()

    def on_trunk(self, branch):
        # the main checkout's HEAD is the trunk tip: a lane is on trunk once its branch is an ancestor of it
        return subprocess.run(["git", "-C", self.main, "merge-base", "--is-ancestor", branch, "HEAD"],
                              capture_output=True).returncode == 0

    def tip(self, branch):
        r = subprocess.run(["git", "-C", self.main, "rev-parse", "--verify", "-q", branch], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""

    def land_merged_running(self):
        # T-13572: the one answer the lander itself keeps, the lock a closes-only land holds for its whole life
        from sampo import train
        p = c.find_project(self.main)
        return bool(p) and train.merged_landing(p)


def _text(x):
    return x.decode("utf-8", "replace") if isinstance(x, bytes) else (x or "")


def parse_audits(text, source):
    """One audit per line, `LENS | HOW | RESULT`; blank lines, '#' comments and list bullets are skipped."""
    from sampo import cli
    rows = []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip().lstrip("-*").strip()
        if not line or line.startswith("#"):
            continue
        parts = [x.strip() for x in line.split("|", 2)]
        if len(parts) != 3 or not all(parts):
            raise cli.UsageError(f"{source} line {n}: want LENS | HOW | RESULT, got {line[:120]!r}")
        rows.append(tuple(parts))
    return rows


def audit_rows(b, path):
    """The audits to accept with: the --audits FILE when given, else the brief's Audits section."""
    if path:
        try:
            with open(path, encoding="utf-8") as f:
                text, source = f.read(), path
        except OSError as e:
            raise c.PolicyError(f"--audits {path}: {e.strerror or e}")
    else:
        text, source = b.section(AUDIT_SECTION), f"the brief's {AUDIT_SECTION} section"
    rows = parse_audits(text, source)
    if not rows:
        raise c.PolicyError(f"{b.id} has no audits: give --audits FILE, or an {AUDIT_SECTION} section in its brief "
                            "(LENS | HOW | RESULT per line)")
    return rows


def is_risky(b):
    """The adversary review runs for a risky process tier (the stored one, or a claimed L) and for SECURITY tasks."""
    return str(b.type).upper() == "SECURITY" or c.ptier_now(b)[0] == "risky"


def accept_argv(tid, rows):
    argv = ["lane", "accept", tid, "--no-land"]
    for lens, how, result in rows:
        argv += ["--audit", lens, how, result]
    return argv


def review_argv(tid):
    return ["audit", "run", tid, "--lens", "adversary", "--timeout", str(REVIEW_SECONDS)]


def merge_argv(tid, why):
    return ["lane", "merge", tid, "--now", "--skip-judge", "--past-review", "--why", why]


CLOSE_ARGV = ["lane", "land", "--merged"]


def shown(argv):
    return "sampo " + shlex.join(argv)


def tail(text, n=3):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return " | ".join(ln[:200] for ln in lines[-n:]) or "no output"


def _merge_refusal(tid, text):
    """Return (stop, reason). Read the marker and its reason from the same line, before clipping."""
    refusal = legacy = fallback = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(_NOISE):
            continue
        body = line.removeprefix("sampo: refused: ").removeprefix("nothing was merged: ")
        subject, _, reason = body.partition(": ")
        if subject == tid:
            if _HOLD.match(reason):
                return True, line[:200]
            refusal = refusal or line
        elif re.match(r"T-\d+\b", body) and not body.startswith(tid + " "):
            continue  # a different lane's output
        if body != line:
            refusal = line
        if not legacy and _LEGACY_HOLD.search(line):
            legacy = line
        if not fallback or line.startswith(("sampo:", "(timed out after ")):
            fallback = line
    reason = refusal or legacy or fallback or "no output"
    return bool(_LEGACY_HOLD.search(reason)), reason[:200]


def plan_lines(tid, rows, risky, why, deadline, on_trunk):
    """The dry run's steps, one line each, in the order --run takes them."""
    lines = []
    if on_trunk:
        lines.append(f"1 accept, review and merge: skipped, {tid} is already on trunk")
    else:
        lines.append(f"1 accept: {shown(accept_argv(tid, rows))} ({len(rows)} audits)")
        lines.append("2 hold the batch if accept reports a background land despite --no-land")
        lines.append(f"3 adversary review at the tip: {shown(review_argv(tid))}" if risky
                     else "3 adversary review: skipped (process tier normal)")
        lines.append(f"4 direct merge: {shown(merge_argv(tid, why or 'WHY'))}, retried every {MERGE_RETRY} s "
                     f"for up to {deadline} s, stopping on a hold or the same failure {MERGE_REPEAT} times")
    lines.append(f"5 close pass once no other lane land --merged runs: {shown(CLOSE_ARGV)}")
    return lines


def run(p, args, main, b, ops):
    """The batch's tail for brief b, its calls made through ops (Live, or a fake in tests). Returns the dry run's text
    and steps; a run prints its steps through ops.note and raises c.PolicyError at the first stop, with the reason."""
    from sampo import cli
    if p.lane:
        raise c.PolicyError(f"sampo lane land-batch runs from the main checkout ({main}), not from inside a lane. Run `"
                            f"{c.main_run(main, 'lane', 'land-batch', b.id)}`",
                            then=c.main_run(main, 'lane', 'land-batch', b.id))
    if not b.meta.get("lane"):
        raise cli.UsageError(f"{b.id} has no lane: land-batch takes a finished lane (sampo lane list)")
    tid = b.id
    branch = b.meta.get("lane_branch") or f"foreman/{tid}"
    deadline = MERGE_DEADLINE if args.deadline is None else args.deadline
    if deadline < 0:
        raise cli.UsageError("sampo lane land-batch --deadline takes seconds, 0 or more")
    rows = audit_rows(b, args.audits)
    risky = is_risky(b)
    why = (args.why or "").strip()
    on_trunk = ops.on_trunk(branch)
    if not args.run:
        steps = plan_lines(tid, rows, risky, why, deadline, on_trunk)
        text = "\n".join([f"lane land-batch {tid}: dry run, nothing run (add --run to do it)"] + steps)
        return {"id": tid, "run": False, "steps": steps, "text": text}
    if not why:
        raise cli.UsageError("sampo lane land-batch --run needs --why READ: the lead's one-line read of the batch (logged)")
    steps = []

    def say(line):
        steps.append(line)
        ops.note(line)

    if on_trunk:
        say(f"{tid} is already on trunk: accept, review and merge skipped")
    else:
        rc, text = ops.run(accept_argv(tid, rows), ACCEPT_TIMEOUT)
        if rc != 0:
            raise c.PolicyError(f"accept refused {tid} (exit {rc}); nothing merged: {tail(text)}")
        # T-13709. The output includes free text and cannot establish ownership of another process.
        if _BG_LAND in text:
            raise c.PolicyError(f"accept reported a background land despite --no-land for {tid}. "
                                "Check the lane status before retrying. No process was stopped.")
        say(f"accepted {tid} ({len(rows)} audits)")
        tip = ops.tip(branch)  # the tip the audits and the review are about: the merge refuses any other
        if risky:
            rc, text = ops.run(review_argv(tid), REVIEW_TIMEOUT)
            if rc != 0 or not CLEARED.search(text):  # audit run exits 0 on a "changes needed" verdict too
                raise c.PolicyError(f"adversary review did not clear {tid} (exit {rc}); nothing merged: {tail(text)}")
            say(f"adversary review at the tip: adversary ok ({REVIEW_SECONDS} s cap)")
        else:
            say("adversary review: skipped (process tier normal)")
        _merge(tid, branch, why, deadline, ops, say, tip)
    _close(ops, say)
    return {"id": tid, "run": True, "merged": True, "steps": steps, "text": None}


def _merge(tid, branch, why, deadline, ops, say, tip):
    """The direct merge, retried every MERGE_RETRY seconds (a trunk lock busy, say) until the deadline; a hold a retry
    cannot change stops it at once, with the reason. The lane's tip must still be the one the audits and the review
    read (a commit made after them is not reviewed), checked before every try."""
    end = ops.now() + deadline
    tries, failures = 0, {}
    while tries == 0 or ops.now() < end:  # one try always: --deadline 0 means no retries, not no merge
        if ops.tip(branch) != tip:
            raise c.PolicyError(f"{tid}'s lane moved after its audits and review (reviewed {tip[:12]}); nothing more "
                                "merged: review the new tip, then run land-batch again")
        tries += 1
        rc, text = ops.run(merge_argv(tid, why), MERGE_TIMEOUT)
        if ops.on_trunk(branch):
            say(f"merged {tid} to trunk (try {tries})")
            return
        hold, last = _merge_refusal(tid, text)
        if hold:
            raise c.PolicyError(f"merge held on try {tries} for {tid}: {last}; nothing more run")
        signature = (rc, last)
        failures[signature] = failures.get(signature, 0) + 1
        if failures[signature] >= MERGE_REPEAT:
            message = (f"gave up on {tid} after {tries} tries: same merge failure {MERGE_REPEAT} times "
                       f"(exit {rc}, {last}). Check the lane and resolve the refusal before retrying. No close pass run.")
            say(message)
            raise c.PolicyError(message)
        left = end - ops.now()
        say(f"try {tries}: {tid} not on trunk yet ({last}); again in {MERGE_RETRY} s" if left > 0 else
            f"try {tries}: {tid} not on trunk yet ({last})")
        if left <= 0:  # past the deadline: no sleep (a negative one raised), the give-up below says so
            break
        ops.sleep(min(MERGE_RETRY, left))
    raise c.PolicyError(f"gave up: {tid} is not on trunk after {deadline} s ({tries} tries; last: {last}); no close pass run")


def _close(ops, say):
    """The laneless close pass, once no other `lane land --merged` runs (it would refuse with a land already running)."""
    end = ops.now() + CLOSE_WAIT
    waiting = False
    delay = 5  # first polls come quickly; the gap doubles up to POLL
    while ops.land_merged_running():
        if ops.now() >= end:
            raise c.PolicyError(f"another lane land --merged still runs after {CLOSE_WAIT} s; the close pass did not run "
                                "(the merge is on trunk: run sampo lane land --merged when that land ends)")
        if not waiting:
            say("waiting: another lane land --merged runs first")
            waiting = True
        ops.sleep(delay)
        delay = min(delay * 2, POLL)
    rc, text = ops.run(CLOSE_ARGV, CLOSE_TIMEOUT)
    if rc != 0:
        raise c.PolicyError(f"close pass exited {rc}: {tail(text)}")
    say("close pass done: sampo lane land --merged")


def cmd(p, args, main):
    """sampo lane land-batch ID [--run] [--why READ] [--audits FILE] [--deadline SECONDS]: a dry run unless --run."""
    from sampo import cli
    if not args.id:
        raise cli.UsageError("sampo lane land-batch needs a task id: sampo lane land-batch T-N [--run --why READ]")
    b = cli.need_brief(p, args.id.upper())
    res = run(p, args, main, b, Live(main, quiet=bool(getattr(args, "json", False))))
    return cli.out(args, res, res["text"])
