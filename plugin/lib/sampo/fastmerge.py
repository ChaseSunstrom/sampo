"""T-10590: sampo lane merge --now IDS --why REASON, the quick land for a stuck pipeline.

2026-12-03: three classes red on trunk made every train blame and cull every lane. The train's whole bill (hook bench, extras
wall, prefix bisection, a gate per lane) was paid to find nothing. This lands the chosen accepted lanes in minutes instead.

Kept: the force-merge grant (the user's standing core yes), the pause, each lane's holds (land_holds without the hook
timing: review, private terms, guard replay, self-change rows), merge conflicts, a compile smoke after each merge.
Left out: the hook bench, the extras wall, the criteria stage, prefix bisection.
Judged: only the test classes lanes can break together (T-10700: _interaction: what two lanes reach, a file two lanes change,
each lane's own tests, a lane's tests trunk's drift reaches, the repo-shape modules; the wide union only when a lane's reach is
unknown). For a wide selection trunk runs only the modules that fail on the merged tree. A class red
on both sides is forgiven (trunk's, not the merge's). A class the merge newly turns red is refused: a parallel probe of each
lane alone on trunk's tip names the lane that turns it red; the others land. Red with no lane to name, or a red no line
names, or a timeout: nothing lands on a guess (fail closed).
Written: a `fast_merge` ledger event with the reason, before the fast-forward. The post-merge verify runs behind, as for any
merge; a red it finds files an urgent trunk-red fix (capture_red), so the bypass is never a silent one."""
import collections
import concurrent.futures
import contextlib
import contextvars
import json
import math
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time

from sampo import core as c

GRANT = "force-merge"  # the consent word: a standing core yes, or this key in a brief's allow, grants it
LOCK_WAIT_S = 120.0  # the automated land loop gets control back to reschedule
QM_WAIT_DEFAULT_S = 3600.0  # a manual queue entry can span one long train gate (T-12471)
ROUNDS = 3  # verify rounds: a blamed lane leaves, the rest are judged again, at most this many times
UNNAMED = "(a red no line names)"
TIMED_OUT = "(timed out)"
PROBES = 4  # alone-probes at once
RESUME_SECONDS = 600.0  # T-11981: a merged-tree run that its deadline cut gets this long to run the classes it did not reach
_NOT_RUN_COUNT = re.compile(r"(?m)^not run \((?:worker or local admission )?deadline\): (\d+)$")  # run.py's deadline header: classes left unrun
JUDGE_SECONDS = 1200  # total test budget, including comparisons and all rounds of individual lane probes
JUDGE_PER_FILE = 100  # T-15695: and this for each test file past ten: 37 files took 45 to 58 min on a busy host, so 20 could not end
_JUDGE_END = contextvars.ContextVar("quick_merge_deadline", default=None)
# T-11529: the most classes trunk's drift may add to the judge. A lane far behind trunk reaches most of the suite through
# it (T-8029: about 240 test files for a 3-file change, an hour on a loaded host); past this the post-merge verify, which
# runs the wide set behind and files a FIX for a red, judges them (the user, 2026-12-07: stuck work is merged directly)
MOVED_CAP = 40
# T-11614: the same for the tests two or more lanes share: lanes on the hub files (cli.py, lanes.py, core.py) share nearly
# every test, so a 14-lane batch judged 265 test files on both sides, then probed, 100 min with nothing landed
SHARED_CAP = 40


class Unblamed(str):
    """T-10630: a refusal that names no lane (the merged lanes turn a class red together and no lane alone does, or a last
    round is still red): a plain string to the ledger and the printout, but the default land reads the type: these lanes
    go to the gated train alone, whose prefix halving finds a culprit pair. A refusal that names a lane stays a plain str."""


def _g():
    """The git runner every land path shares (lanes._git), read late: lanes imports this module."""
    from sampo.lanes import _git
    return _git


PREFIX = "sampo-fast-"  # the scratch trees a quick land makes (_tree), swept by sweep_stale_trees


@contextlib.contextmanager
def _stop_on_signal():
    """T-11616: SIGTERM and SIGHUP raise SystemExit in this thread while the block runs, so its cleanup runs. A plain signal
    ends the process with no `finally`: 8 sampo-fast trees and their locks were left on 2026-12-07. Only in the main
    thread (a signal handler can be set nowhere else); the previous handlers are put back when the block ends."""
    def stop(signum, frame):
        if not c.after_compile(signum, frame):
            raise SystemExit(128 + signum)
    prev = {}
    try:
        for sig in (signal.SIGTERM, signal.SIGHUP):
            prev[sig] = signal.signal(sig, stop)
    except ValueError:  # not the main thread: no handler here, the cleanup still runs on any exception
        pass
    try:
        yield
    finally:
        for sig, old in prev.items():
            signal.signal(sig, old if old is not None else signal.SIG_DFL)


def sweep_stale_trees():
    """T-11616: the sampo-fast trees of a quick land that is gone (a reboot, a kill -9: no cleanup ran), removed with their
    locks and registrations. Only a tree whose lock names a pid that is gone is removed: a tree with no readable owner (no
    lock, an empty one) is kept, since its owner may be alive. Called under the trunk lock, so no other quick land is
    making one. Returns the removed paths."""
    found = [x for x in c.scratch_leftovers() if os.path.basename(x["path"]).startswith(PREFIX) and x["pid"] > 0]
    return c.scratch_sweep(found) if found else []


@contextlib.contextmanager
def _tree(main, at):
    """A scratch worktree of `main`'s repo at commit `at`, removed (and its scratch lock released) when the block ends, also
    when a SIGTERM or SIGHUP stops the land while it is out (_stop_on_signal)."""
    from sampo import lanes
    git = _g()
    with _stop_on_signal():
        wt = lanes.verify_scratch(PREFIX, main)  # T-14627: none on a full disk
        try:
            r = git(main, "worktree", "add", "-q", "--detach", wt, at)
            if r.returncode:
                raise c.PolicyError(f"git worktree add failed: {(r.stderr or r.stdout).strip()[:300]}")
            yield wt
        finally:
            git(main, "worktree", "remove", "--force", wt)
            shutil.rmtree(wt, ignore_errors=True)
            c.scratch_release(wt)


def _head(git, wt):
    # A value cached before the trunk lock or a scratch merge is no publication proof.
    result = git(wt, "rev-parse", "HEAD", fresh=True)
    return result.stdout.strip() if not result.returncode else ""


@contextlib.contextmanager
def _built(p, main, base, items, prove=True):
    """Merge `items` [(brief, tip)] one by one into a scratch tree at `base`, a compile smoke after each: yields (tree,
    [(brief, tip, merge sha)] that stayed in, {id: why} of those left out). A conflict, a refused merge or a merge that
    does not compile leaves that lane out and the tree as it was. T-12669: `prove` False runs no union proof (train._merge_in)."""
    from sampo import train
    git = _g()
    with _tree(main, base) as wt:
        kept, left, log = [], {}, []
        for b, tip in items:
            before = _head(git, wt)
            sha = train._merge_in(wt, b, tip, log, kept={}, moved={}, p=p, prove=prove)
            if not sha:
                left[b.id] = next((w for i, w in reversed(log) if i == b.id), "its merge did not apply")
                continue
            bad = train._live_smoke(wt)
            if bad:
                git(wt, "reset", "-q", "--hard", before)
                git(wt, "clean", "-fdq")
                left[b.id] = "its merge does not compile: " + c.fit(c.plain(bad), 240)
                continue
            kept.append((b, tip, sha))
        yield wt, kept, left


def _pending(tests, cut=()):
    """T-14544: prefer the runner's exact cut classes. With no report, name
    the selected modules without guessing which tests ever got a slot."""
    from sampo import train
    if not cut and not tests:
        return ""
    label, names = (("classes not run", sorted(cut)) if cut else
                    ("unconfirmed modules", list(dict.fromkeys(map(train._stem, tests)))))
    shown = c.redact(c.plain(c.joinmore(names, 40)))
    return f"; {label}: {c.fit(shown, 1600)}"


def _judge_remaining(tests=()):
    end = _JUDGE_END.get()
    left = end - time.monotonic() if end is not None else JUDGE_SECONDS
    if left <= 0:
        raise c.PolicyError(f"quick merge test deadline reached{_pending(tests)}, nothing was merged and no lane is blamed")
    return left


def _submit(ex, fn, *args):
    # A pool worker needs the caller's deadline, including when a probe waited for a slot.
    return ex.submit(contextvars.copy_context().run, fn, *args)


def _selected(cmd, tests, got):
    """T-14544: a selected check must account for all its tests, including
    when a different test failed. A missing file on trunk never enters here."""
    from sampo import train
    code, out = got
    out = out or ""
    if code == 124 or train._cut(out):
        return got  # the timeout verdict names the classes that did not run
    why = ""
    if c.partial_tests(out):
        why = "skipped or partial tests"
        named = re.findall(r"(?m)^run\.py: not every test ran in: (.+)$", out)  # T-15613: which, not every module of the check
        if named:
            why += " in " + c.fit(c.redact(c.plain(named[-1])), 400)
            tests = ()
    elif code == 0 and (c.failed_summary(out) or train._ANY_RED.search(out)):
        why = "the check reported failures despite exit zero"
    elif code == 0 and c._RUN_PY.search(cmd):
        # A cache hit or a join still has a native count and an OK footer.
        total = re.search(r"(?m)^Ran \d+ tests? in [^\n]*\n\s*OK\s*\Z", out)
        if not total or not c._SOME_TESTS.search(total.group()):
            why = "no complete test runner result"
    if why:
        raise c.PolicyError(f"incomplete quick-merge check: {why}{_pending(tests)}, nothing was merged and no lane is blamed")
    return got


def _run(wt, template, tests):
    """(exit, output) of the affected `template` on the test files of `tests` that exist in `wt`; (0, '') with none:
    no test there reaches the change, so there is nothing red to find. Origin land: run.py reuses a class green at the
    same closure (what it read, hashed), as the train's gate does (T-6006); a probe origin reused nothing, so trunk's
    side, already green at its code, reran every class (2026-12-04: 95 min for 8 lanes)."""
    from sampo import train
    ts = [t for t in tests if os.path.exists(os.path.join(wt, t))]
    if not ts:
        return 0, ""
    cmd = template.replace("{tests}", shlex.join(ts)).replace("{names}", shlex.join(map(train._stem, ts)))
    full = "nice -n 10 bash -c " + shlex.quote(cmd) if shutil.which("nice") else cmd
    got = c.run_command(wt, full, _judge_remaining(ts), run_id=c.new_run_id(cmd), origin="land", priority=True)
    return _selected(cmd, ts, got)


def _run_trunk(wt, template, tests):
    """_run for trunk's tip, with no reuse (origin probe): this run exists to find what is red on trunk now, so a class
    is forgiven only for a red trunk really shows. 2026-12-04 08:48: trunk's side reused green records for 16-19 classes
    red on trunk (forgiven at 04:43), and all 5 lanes of a batch were refused for them."""
    from sampo import train
    ts = [t for t in tests if os.path.exists(os.path.join(wt, t))]
    if not ts:
        return 0, ""
    cmd = template.replace("{tests}", shlex.join(ts)).replace("{names}", shlex.join(map(train._stem, ts)))
    full = "nice -n 10 bash -c " + shlex.quote(cmd) if shutil.which("nice") else cmd
    got = c.run_command(wt, full, _judge_remaining(ts), run_id=c.new_run_id(cmd), origin="probe", priority=True)
    return _selected(cmd, ts, got)


def _for_template(p, template, tests):
    """The tests the one affected `template` runs, as cli.affected groups them: its runner's kind (cli._runnable), none an
    affected_by runner takes, and for a {names} runner only its own folder. 2026-12-04: a JavaScript test in the list made
    run.py fail 'no test matches foreman-ui.test' on trunk and on the merge alike, so nothing could land; the tests
    another runner takes are left to the post-merge verify. A {names} runner finds a module by its bare name, so only a
    file named as a test (test_x.py, x_test.py, x.test.py) goes to it: a helper in the tests folder (__init__.py,
    helpers.py) made run.py fail 'no test matches __init__' on both sides, 2026-12-04."""
    from sampo import cli
    by = c.read_meta(p).get("affected_by") or {}
    ts = cli._runnable(template, [t for t in tests if not any(t.endswith(e) for e in by)])
    if "{names}" in template:
        run = cli._template_runner(p.root, template)
        home = os.path.dirname(run) + "/" if run and os.path.dirname(run) else ""
        ts = [t for t in ts if t.startswith(home) and c.TESTISH.search(os.path.basename(t))]
    return ts


def _tail(out, n=2, width=300):
    """The last `n` non-empty lines of a run's output, on one line: what an unnamed or timed-out red says of itself
    (2026-12-04: 58 lanes were refused as '(a red no line names)' with nothing to say why)."""
    lines = [x.strip() for x in (out or "").splitlines() if x.strip()]
    return c.fit(c.plain(" | ".join(lines[-n:])), width) if lines else "(no output)"


def _judge(got, tests=()):
    """(kind, classes, said): 'green' (exit 0), 'timeout' (124 or unfinished classes), 'red' with the
    classes the output names, or 'unnamed' for a red no line names; `said` is the end of an unnamed or timed-out run's
    output with its exit code, so a refusal can say why."""
    from sampo import train
    code, out = got
    if type(code) is not int or code == 5 or (not code and c.incomplete_check("", code, out)):
        raise c.PolicyError("incomplete quick-merge check: invalid status or no tests ran, nothing was merged")
    # run.py exits 1 when it saw both failures and unfinished classes. Even
    # if trunk fails the same tests, the unfinished ones have no verdict.
    cut = train._cut(out)
    if code == 124 or cut:
        why = "worker or local admission deadline" if "worker or local admission deadline" in (out or "") else _tail(out)
        return "timeout", set(), why + _pending(tests, cut)
    if code == 0:
        return "green", set(), ""
    names = set(train._failed(out))
    return ("red", names, "") if names else ("unnamed", set(), f"exit {code}: {_tail(out)}")


def _no_verdict(j):
    return j[0] in ("unnamed", "timeout")


def _resume(wt, template, tests, raw, got):
    """T-11981: a merged-tree run that its deadline cut is resumed, not thrown away (a 41-lane batch lost an hour to one unrun
    class). Only when it cut: no exit 124, no red line of any kind, and run.py's header counts exactly the `not run class`
    lines it printed. Then the modules of those classes run alone on the same tree, with RESUME_SECONDS of their own; run.py's
    cache hands back the classes that finished green (origin land), so only the unrun ones run. The resumed verdict stands:
    green lands the whole selection, a red or a cut again refuses it. Anything else returns `got` unchanged."""
    from sampo import train
    code, out = raw[0], raw[1] or ""
    cut = train._cut(out)
    head = _NOT_RUN_COUNT.search(out)
    if code == 124 or not cut or not head or int(head.group(1)) != len(cut):
        return got
    if train._ANY_RED.search(out) or c.failed_summary(out):
        return got  # a red the run named: that verdict is trunk's to compare, not a run to resume
    mods = {train._mod(k) for k in cut}
    paths = [t for t in tests if train._stem(t) in mods]
    if {train._stem(t) for t in paths} != mods or not all(os.path.exists(os.path.join(wt, t)) for t in paths):
        return got  # a cut class with no module in the selection (or none on the tree): nothing here can run it
    token = _JUDGE_END.set(time.monotonic() + RESUME_SECONDS)
    try:
        again = _run(wt, template, paths)
    finally:
        _JUDGE_END.reset(token)
    return _judge(again, paths)


def _run_judged(wt, template, tests):
    """_judge(_run(...)) for the merged tree, resumed when its deadline cut the run (_resume)."""
    raw = _run(wt, template, tests)
    return _resume(wt, template, tests, raw, _judge(raw, tests))


def _cover(twt, template, tests, trunk, judged, merged):
    """(trunk, judged modules): trunk's verdict made to cover every module a named red of the merged tree is in, since a
    class trunk never judged is no new red. The modules trunk's run did not judge (a later round's test, or every module
    when that run ended with no verdict) run on trunk's tip now, fresh, and only those; their reds join trunk's. A rerun
    with no verdict, or a red module with no test path to run, blames no lane. 2026-12-04 10:21: trunk's 545-module run
    gave no verdict, every merged red counted as new, and 3 lanes were refused for classes red on trunk."""
    from sampo import train
    if merged[0] != "red":
        return trunk, judged
    if _no_verdict(trunk):
        trunk, judged = ("green", set(), ""), set()  # nothing that run said holds: what matters is rerun below
    need = {train._mod(k) for k in merged[1]} - judged
    if not need:
        return trunk, judged
    paths = [t for t in tests if train._stem(t) in need]
    # 2026-12-04 16:59: the merged run can turn red a module the touched list does not name (its runner picks more than
    # it is handed): its file beside the listed tests in trunk's tree is asked about, with their extension
    for m in sorted(need - {train._stem(t) for t in paths}):
        for d, ext in dict.fromkeys((os.path.dirname(t), os.path.splitext(t)[1]) for t in tests):
            cand = os.path.join(d, m + ext)
            if os.path.isfile(os.path.join(twt, cand)):
                paths.append(cand)
                break
    if need - {train._stem(t) for t in paths}:
        raise c.PolicyError("trunk's tip cannot be asked about " + c.joinmore(sorted(need - {train._stem(t) for t in paths}), 6)
                            + " (no test path for it): nothing was merged and no lane is blamed")
    got = _judge(_run_trunk(twt, template, paths), paths)
    if _no_verdict(got):
        raise c.PolicyError(f"trunk's tip gave no verdict on the modules the merged tree turns red ({got[0]}, {got[2]}): "
                            "nothing was merged and no lane is blamed")
    reds = trunk[1] | got[1]
    return ("red" if reds else "green", reds, ""), judged | need


def verdict(merged, trunk):
    """(new, forgiven) from the merged tree's judged run and trunk's. A class red on both sides is trunk's: forgiven. A class
    only the merge turns red is new. An unnamed or timed-out merged run is one new red (nothing lands on it); trunk's run
    that is unnamed or timed out forgives nothing."""
    mk, mc = merged[0], merged[1]
    if mk == "green":
        return set(), set()
    if mk == "timeout":
        return {TIMED_OUT}, set()
    if mk == "unnamed":
        return {UNNAMED}, set()
    if trunk[0] != "red":
        return set(mc), set()
    return mc - trunk[1], mc & trunk[1]


def _alone(p, main, base, b, tip, template, tests, trunk, new):
    """The classes lane `b` turns red alone on trunk's tip among those `new` names (a marker for an unnamed or timed-out red),
    from the tests of the modules `new` names (all of `tests` for a marker), with what an unnamed or timed-out run said.
    Empty: green alone, or it did not merge."""
    from sampo import train
    mods = {train._mod(k) for k in new if k not in (UNNAMED, TIMED_OUT)}  # pkg.test_x.Cls names test_x, as mod.Cls does
    own = [t for t in tests if train._stem(t) in mods] if mods and not (new & {UNNAMED, TIMED_OUT}) else list(tests)
    with _built(p, main, base, [(b, tip)]) as (wt, kept, _left):
        if not kept:
            return set(), ""
        j = _judge(_run(wt, template, own), own)
        if j[0] == "timeout":
            raise c.PolicyError(f"individual merge probe timed out ({j[2]}), nothing was merged and no lane is blamed")
        mine = verdict(j, trunk)[0]
        return (mine & new if mine - {UNNAMED, TIMED_OUT} else mine), j[2]


def _blame(p, main, base, kept, template, tests, trunk, new):
    """{id: why} for the lanes whose own merge, alone on trunk's tip, turns a class of `new` red; the probes run at once.
    An unnamed or timed-out red says how its run ended."""
    def one(item):
        _judge_remaining(tests)
        b, tip, _ = item
        return b.id, _alone(p, main, base, b, tip, template, tests, trunk, new)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(PROBES, len(kept)))) as ex:
        futures = [_submit(ex, one, item) for item in kept]
        rows = [f.result() for f in futures]
    return {i: ("its merge newly turns " + c.joinmore(sorted(cls), 6) + " red, which trunk's tip does not fail "
                "(the lane alone on trunk's tip, in a parallel probe)" + (f"; its run ended {said}" if said else ""))
            for i, (cls, said) in rows if cls}


def _grant(p, briefs):
    """True when the force-merge grant stands: the user's standing core yes, or `force-merge` on every named brief's allow."""
    meta = c.read_meta(p)
    if c.consent_standing(meta) & {"core", GRANT}:
        return True
    return bool(briefs) and all(GRANT in c.consent_allow(b) for b in briefs)


def _alternates_unreadable(main, git):
    """T-13992: why the object store at main borrows objects it cannot show ('' when it borrows none, or every store it
    borrows is readable). objects/info/alternates names the stores whose objects the repo reads without holding them; a
    file, link or store named there that can't be read could hide the objects the gate checked, so the refusal is fail
    closed. An unresolvable path is refused too: no answer is no proof."""
    r = git(main, "rev-parse", "--git-path", "objects/info/alternates")
    alt = (r.stdout or "").strip()
    if r.returncode or not alt:
        return "the alternates file's path can't be resolved"
    alt = os.path.join(main, alt) if not os.path.isabs(alt) else alt
    if not os.path.lexists(alt):
        return ""
    if not os.access(alt, os.R_OK):
        return f"{alt} is unreadable"
    objects = os.path.dirname(os.path.dirname(alt))
    try:
        with open(alt, encoding="utf-8", errors="replace") as f:
            stores = [x.strip() for x in f if x.strip() and not x.lstrip().startswith("#")]
    except OSError as e:
        return f"{alt} can't be read ({e.strerror or e})"
    for store in stores:
        path = store if os.path.isabs(store) else os.path.join(objects, store)
        if not os.access(path, os.R_OK | os.X_OK):
            return f"{alt} names {store}, which can't be read"
    return ""


def _resolve(p, main, base, ids, printed=None, printed_base=None, unread=None):
    """([(brief, tip)] able to merge, {id: why} refused before any hold): a spike, a lane without its branch, a lane
    already on trunk. T-11954: with `printed` ({id: tip}, the tips the lead's batch read and merge_now checked under the
    lock) a lane's tip is that printed commit, never a second read of its branch: the tip checked and the tip merged are
    one value, so a commit that reaches the branch after the check never lands."""
    import re
    from sampo import big, cli, train
    from sampo.lanes import _ref_ok
    git = _g()
    ok, refused = [], {}
    why_alt = _alternates_unreadable(main, git)  # T-13992: nothing lands from a store whose borrowed objects can't be read
    if why_alt:
        return [], {tid: f"{why_alt}: the object store's alternates can't be checked, so nothing lands" for tid in ids}
    for tid in ids:
        b = cli.need_brief(p, tid)
        br = b.meta.get("lane_branch") or f"foreman/{b.id}"
        if why := big.trunk_hold(p, b):
            refused[b.id] = why
        elif b.meta.get("lane_spike"):
            refused[b.id] = "a spike is never merged"
        elif not _ref_ok(main, br):
            refused[b.id] = f"no branch {br}"
        elif unread and b.id in unread:  # T-13458: a lane whose diff the batch cut was never read whole: never past review
            refused[b.id] = ("its diff was cut by the batch (not read whole): never merged past review; the lead reads it "
                             "whole, or it waits for the pilot's full review")
        else:
            if printed is None:
                tip = train._lane_tip(main, b, fresh=True)
            else:  # only a hex id: a printed value is never read as an option or a ref expression
                want = str(printed.get(b.id) or "")
                tip = (git(main, "rev-parse", "--verify", f"{want}^{{commit}}").stdout.strip()
                       if re.fullmatch(r"[0-9a-f]{7,64}", want) else "")
            if tip and printed is not None and printed_base is not None and str(printed_base.get(b.id) or "") != str(base):
                # T-13456: the diff the lead read was against another trunk: it is not the diff that would land on this one
                refused[b.id] = ("trunk moved since the batch printed it (its diff was read against another trunk): "
                                 "sampo lane drive again")
            elif tip and printed is not None and train._lane_tip(main, b, fresh=True) != tip:
                # T-13457: the lane's branch moved since the print: the commit the lead read is not the one that would land
                refused[b.id] = "its tip moved since the batch printed it (the lead read another commit): sampo lane drive again"
            elif not tip:
                refused[b.id] = f"branch {br} does not resolve to a commit"
            elif git(main, "merge-base", "--is-ancestor", tip, base).returncode == 0:
                refused[b.id] = "its tip is already on trunk"
            else:
                ok.append((b, tip))
    return ok, refused


def _review_pass(b, tip, base, main, git):
    """T-11444 review: '' when lane `b` at `tip` may go past its review hold on the lead's --past-review, else why not.
    Never a security lane, judged as lanes._security_reason judges one (type SECURITY, a risky stored tier, a diff that
    touches a sensitive path) and also never a diff into code that runs or gates Sampo (hooks, the guard, schemas,
    settings: c._RISKY_PATH); its diff is read from trunk's merge-base, in the main checkout, so a lane with no worktree
    is judged too. A diff git cannot read fails closed."""
    if str(b.type).upper() == "SECURITY":
        return "its type is SECURITY"
    if b.meta.get("changes_asked"):  # T-13992: a pending changes request blocks an accepted tip; past review never waives it
        return "the lane pilot asked for changes (changes_asked) and the lane has not answered them"
    if c.stored_ptier(b) == "risky":
        return "its stored process tier is risky"
    names = git(main, "diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--name-only", "-z", f"{base}...{tip}")
    diff = git(main, "diff", "--no-ext-diff", "--no-textconv", f"{base}...{tip}")
    if names.returncode or diff.returncode:
        return "its diff cannot be read"
    files = [x for x in names.stdout.split("\0") if x]
    if files and c.sensitive(files, diff.stdout):
        return "its diff touches a sensitive path"
    # T-11985 review: prose that steers an agent (CLAUDE.md, skills/, rules/) is code here, not docs: it is read by every agent
    code = [x for x in files if c._AGENT_DRIVING.search(x) or not x.lower().endswith(c.PROSE_EXT)]
    if any(c._RISKY_PATH.search(x) or c._AGENT_DRIVING.search(x) for x in code):
        return "its diff touches code that runs or gates Sampo (hooks, guard, schema, settings or agent-steering prose)"
    return ""


def _holds(p, main, items, past_review=False, base="", git=None, passed=None):
    """land_holds for each (brief, tip), up to train.hold_jobs() at once, without the hook timing (no bench here): the
    reasons in order ('' when none). T-11444: with past_review, a lane _review_pass clears is judged without its review
    hold (every other hold stays) and the review hold it went past is put in `passed` {id: why}; a lane it does not
    clear keeps every hold, its refusal naming why it was not passed."""
    from sampo import lanes, train

    def one(bt):
        # T-4805 exempt: a hold with no landing of its own; _land records the fast-forward it makes (lanes.log_landed)
        b, tip = bt
        if secret := train._secret_hold(p, b, main, tip, base or "HEAD"):  # T-12190: first, and past a review hold too
            return secret
        if not past_review:
            return lanes.land_holds(p, b, main, tip, timing=False)
        why_not = _review_pass(b, tip, base, main, git or _g())
        if why_not:
            hold = lanes.land_holds(p, b, main, tip, timing=False)
            return lanes.Hold(f"{hold} (--past-review refused: {why_not})", getattr(hold, "kind", "")) if hold else hold
        hold = lanes.land_holds(p, b, main, tip, timing=False, review=False)
        if not hold and passed is not None and (rh := lanes.review_hold(b, tip)):
            passed[b.id] = str(rh)
        return hold
    if len(items) < 2 or train.hold_jobs() == 1:
        return [one(bt) for bt in items]
    with concurrent.futures.ThreadPoolExecutor(max_workers=train.hold_jobs()) as ex:
        return list(ex.map(one, items))


def _merged_only(p, main, base, live, refused):
    """T-11620: the user's force merge (2026-12-07: 'if it's going to take too long, you can just force merge
    everything'): the merge of the live lanes with no test judge. A conflict or a merge that does not compile still
    leaves its lane out (_built); a queued wide check files a fix on red. (kept, forgiven, tip)."""
    git = _g()
    with _built(p, main, base, live, prove=False) as (wt, kept, left):  # T-12669: no test judge means no union proof either
        refused.update(left)
        return kept, set(), (_head(git, wt) if kept else base)


@contextlib.contextmanager
def _waiting(p, ids):
    """T-12471: a marker under merge-waiting/ while this quick land waits for the trunk lock (pid, pid start ticks, since,
    ids). A train about to take the lock yields to a live marker older than itself (train._train_run_lock), so a quick
    land is not starved behind back-to-back trains. Removed on every exit; an unwritable marker never stops the land."""
    path = os.path.join(p.dir, "merge-waiting", f"{os.getpid()}.json")
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".tmp", "w", opener=c.nofollow) as f:
            json.dump({"pid": os.getpid(), "start": c.proc_ticks(os.getpid()), "since": time.time(), "ids": list(ids)}, f)
        os.replace(path + ".tmp", path)
    except OSError:
        pass
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            os.remove(path)


def _queue_wait_s():
    """One bounded lock wait. The lock already backs off and detects a nested acquisition."""
    try:
        wait = float(os.environ.get("QM_WAIT_S", QM_WAIT_DEFAULT_S))
    except ValueError:
        return QM_WAIT_DEFAULT_S
    return min(wait, QM_WAIT_DEFAULT_S) if math.isfinite(wait) and wait >= 0 else QM_WAIT_DEFAULT_S


def _merge_preflight(p, ids, default):
    """Check before joining the queue and again after the wait, before accepting work."""
    from sampo import cli, train
    if stop := train.paused_stop(p):
        raise c.PolicyError(stop)
    template = c.read_meta(p).get("affected") or ""
    if not template:
        raise c.PolicyError("no affected command configured (sampo check affected '<cmd with {tests}>'): the quick land "
                            "judges only the touched classes, so it has no way to run them")
    briefs = [cli.need_brief(p, i) for i in ids]
    if not default and not _grant(p, briefs):
        raise c.PolicyError("sampo lane merge --now bypasses the train's gates and needs the force-merge grant: the user's "
                            "standing core yes (sampo standing), and none is recorded; nothing was merged")
    return template


def merge_now(p, ids, why, main=None, past_review=False, skip_judge=False, printed=None, default=False, printed_base=None,
              unread=None, wait_s=0):
    """Land the accepted lanes `ids` on trunk now: {"merged": [ids], "refused": {id: reason}, "forgiven": [classes]}.
    A PolicyError (nothing landed) when there is no reason, the grant or an affected command, the project is paused, a
    train holds the lock, or the fast-forward is refused. Lanes refused one by one are in `refused`; the rest land.
    T-11444: past_review (the lead's --past-review, 2026-12-07 user: stuck work is merged directly) lands a lane its
    review hold alone keeps out; a SECURITY lane keeps it; the fast_merge event lists the lanes that went past it.
    T-11954: printed {id: tip} (the tips a lead's batch printed) is read again under the train lock: a named lane whose
    tip is not the printed one, or that is missing from it, is a PolicyError and nothing lands.
    T-13167: default (the land's own quick path, train._quick_land) needs no grant, leaves the repo-shape modules to the
    out-of-band trunk run (shape_run), and lets a held trunk lock come up as c.LockTimeout, the land loop's own wait."""
    from sampo import cli, lanes
    t0 = time.monotonic()
    why = (why or "").strip()
    if not why:
        raise c.PolicyError("sampo lane merge --now needs --why REASON: the ledger keeps why the pipeline was bypassed")
    ids = list(dict.fromkeys(i for i in ids if i))
    if not ids:
        raise cli.UsageError("sampo lane merge --now IDS --why REASON: name the lanes to land")
    from sampo import hitl  # review 3: a gated run merges its gated lanes only; the rest are left (and logged)
    named, ids = ids, hitl.scope_filter(ids, "lane merge", p)
    if not ids:
        return {"merged": [], "refused": {i: hitl.left_why(i) for i in named}, "forgiven": [], "judged": {}}
    main = main or p.root
    _merge_preflight(p, ids, default)
    with contextlib.ExitStack() as st:
        wait = LOCK_WAIT_S if default else _queue_wait_s()
        if wait_s:  # T-14056: merge --now --wait queues behind a running train or merge for up to wait_s, not the quick wait
            wait = wait_s
            print(f"sampo lane merge --now: queued for the trunk lock (up to {wait:g} s)", file=sys.stderr)
        with _waiting(p, ids):
            try:
                st.enter_context(lanes.train_lock(p, timeout=wait))
            except c.LockTimeout:
                if default:
                    raise
                raise c.PolicyError(f"a train or a close holds the trunk lock after {wait:g} s: let it end (or "
                                    "stop it), then run this again; nothing was merged",
                                    then=f"sampo lane merge {' '.join(ids)} --now --wait --why {shlex.quote(why)}") from None
        template = _merge_preflight(p, ids, default)
        sweep_stale_trees()  # T-11616: a land a reboot cut off left its tree; this one is the next quick land
        # T-13457: the printed tips are checked per named lane in _resolve, under this lock, and a lane that moved is left
        # out and named (the others land): drive no longer refuses the batch on a check of its own
        targets = {} if not default else None
        res = _land(p, main, ids, why, template, t0, _g(), past_review, skip_judge, printed, shapes=not default,
                    printed_base=printed_base, unread=unread, record_live=not default, targets=targets)
    if targets is not None and res["merged"]:
        if past_review or skip_judge:  # T-12609: no close on a bypassed proof, but the brief says what it still owes
            _owe(p, res, targets, "its review" if past_review else "a judgement")
        else:
            _close_merged(p, main, res, targets)
    res["refused"].update((i, hitl.left_why(i)) for i in named if i not in ids)
    return res


def _owe(p, res, targets, missing):
    """T-12609: an emergency merge skipped a proof, so it closes nothing; each merged task's Log names the gap and the call
    that closes it, instead of leaving a merged task open with no word of why."""
    for tid in res["merged"]:
        if tid in targets:
            try:
                _follow_up(p, tid, targets[tid], f"merged without {missing}: read its diff and its trunk checks, record the "
                                                 f"audit (sampo task audit {tid} self HOW RESULT), then sampo lane land --merged closes it")
            except c.LockTimeout:
                res["close_note"] = f"project lock busy, could not record what {tid} still owes"


def _follow_up(p, tid, target, why):
    """Record one gap on this publication without recreating a cleared mark or changing a hold."""
    from sampo import cli
    path, _, mark, _ = target
    note = "quick merge follow-up: " + why

    def record(b):
        if (b.status not in c.RUNNABLE or b.meta.get("lane_stop") != mark or b.meta.get("lane") != path
                or note in b.section("Log").rsplit("by the quick land", 1)[-1]):
            return cli._NO_TASK_CHANGE
        b.append_log(note)

    cli.mutate(p, tid, record, "quick_merge_follow_up", wait=1)


def _close_merged(p, main, res, targets):
    """T-12609: a judged manual quick merge owes its own closes, outside the trunk lock.

    A normal train already owns its close. A bypass, live run or failed post-merge capture
    still needs verification. Never spend on a draft or turn a later error into a failed merge.
    """
    from sampo import cli, lanes, train
    res.update(closed=[], hand=[])

    def hold(tid):
        path, tip, mark, registered = targets[tid]
        b = cli.need_brief(p, tid)
        if (not path or b.status not in c.RUNNABLE or b.meta.get("lane_stop") != mark
                or b.meta.get("lane") != path or _head(_g(), path) != tip or lanes.review_hold(b, tip)):
            return "recheck the landed lane and review before closing"
        gaps = [] if b.audits() else [train.MISSING_AUDIT]
        if not registered:
            # pm_record returns None on projects without a suite. Neither case proves a safe close.
            gap = ("post-merge verification was not registered" if lanes.pm_cmd(main, p=p)
                   else "no post-merge suite configured")
            gaps.append(gap + ". Verify the landed merge before closing")
        return ". ".join(gaps)

    try:
        with c.lock(os.path.join(p.dir, "land"), timeout=1):
            if train.paused_stop(p) or train.machine_stop(p) or train.live_mode(p):
                res["close_note"] = "close deferred to the next verified landing pass"
                return
            ready = {}
            for tid in res["merged"]:
                target = targets.get(tid)
                if not target:
                    res["hand"].append((tid, "could not confirm post-merge verification registration"))
                    continue
                if why := hold(tid):
                    res["hand"].append((tid, why))
                else:
                    ready[tid] = target[0]
            if ready:
                done, left = train.close_landed(p, main, list(ready), who="sampo lane merge --now",
                                                draft=False, sweep=ready, claim_check=hold)
                res["closed"] = [t for t, _ in done]
                for tid, why in left:
                    # This fixed ownership marker must survive even an unavailable term list.
                    if why != train.CLOSING_ELSEWHERE:
                        try:
                            why = c.fit(c.redact_local(c.redact(" ".join(why.split()))), 240)
                        except c.PrivateTermsUnreadable:
                            why = c.PRIVATE_UNREADABLE
                    res["hand"].append((tid, why))
            busy = []
            for tid, why in res["hand"]:
                if tid in targets and why != train.CLOSING_ELSEWHERE:
                    try:
                        _follow_up(p, tid, targets[tid], why)
                    except c.LockTimeout:
                        busy.append(tid)
            if busy:
                res["close_note"] = "project lock busy, could not record the follow-up for " + c.joinmore(busy, 8)
    except c.LockTimeout:
        res["close_note"] = "close lock busy, retry with sampo lane land --merged"
    except Exception as exc:  # noqa: BLE001: publication succeeded, retain the merged result
        res["close_note"] = f"close interrupted ({type(exc).__name__}), inspect the merged tasks before retrying"


def _batch_held(p, main, base, batch, refused, past_review, git):
    """T-11014, T-11040: re-read all the briefs that contributed to this verdict before splitting or landing."""
    from sampo import lanes
    # T-11985: the same review waiver applies throughout. Ownership and blocks are checked even with a waiver.
    turned = {b.id: w for b, tip, _ in batch
              if (w := lanes.review_hold_now(p, b, tip, review=not (
                  past_review and not _review_pass(b, tip, base, main, git))))}
    if not turned:
        return False
    refused.update(turned)
    refused.update({b.id: "its batch's gate ran, and a lane of it is now held (see the lane named): nothing merged; "
                          "run it again" for b, _, _ in batch if b.id not in turned})
    return True


def _land(p, main, ids, why, template, t0, git, past_review=False, skip_judge=False, printed=None, shapes=True,
          printed_base=None, unread=None, record_live=True, targets=None):
    from sampo import cli, lanes, train
    branch = git(main, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip()
    base = _head(git, main)
    if not branch or not base:
        raise c.PolicyError(f"{main} is on no branch: check one out for the quick land to fast-forward")
    pre_tree = c.worktree_tree(main)
    # T-11954: the printed tips, when the lead's batch gave them; T-13456/57/58: the printed trunk base, and the lanes whose
    # diff was cut, are checked here too, under the same trunk lock as the merge
    items, refused = _resolve(p, main, base, ids, printed, printed_base, unread)
    live = []
    passed = {}  # T-11444: {id: the review hold it went past}
    for (b, tip), hold in zip(items, _holds(p, main, items, past_review, base, git, passed)):
        if hold:
            refused[b.id] = hold  # T-13768: keep the kind for lane merge --now. Hold still serializes as plain text.
        else:
            live.append((b, tip))
    if shapes and not skip_judge:  # T-12806: a lane whose merge with trunk turns a repo-shape class red stays out before trunk moves
        # (the default land runs it in train._quick_land; the forced merge, skip_judge, is holds, conflicts and the smoke only)
        keep = []
        for b, tip in live:
            if shape_error := lanes._return_shape(main, tip, base, b.id, strict=True):
                refused[b.id] = shape_error
            else:
                keep.append((b, tip))
        live = keep
    final, forgiven, tip, sizes = [], set(), base, {}
    if live and skip_judge:  # T-11620: the user's force merge: holds, conflicts and the smoke only
        final, forgiven, tip = _merged_only(p, main, base, live, refused)
    elif live:
        token = _JUDGE_END.set(time.monotonic() + JUDGE_SECONDS)
        try:
            final, forgiven, tip = _judged(p, main, base, live, template, refused, sizes, shapes, past_review)
            _judge_remaining()  # even a late green result cannot move trunk
        finally:
            _JUDGE_END.reset(token)
    if len(final) > 1:
        train._batch_self_gate(p, main, base, tip)
    if final and _batch_held(p, main, base, final, refused, past_review, git):
        final, forgiven, tip = [], set(), base
    secs = round(time.monotonic() - t0, 1)
    merged = [b.id for b, _, _ in final]
    data = {"why": c.fit(c.redact(why), 300), "merged": merged, "refused": {i: c.fit(w, 200) for i, w in refused.items()},
            "forgiven": sorted(forgiven)[:20], "base": base, "tip": tip if merged else base, "secs": secs}
    if sizes:  # T-10700: how far the merge's tests were narrowed, so the next merge's ledger line measures the speedup
        data["judged"] = sizes
    if skip_judge:
        data["skip_judge"] = True  # T-11620: no test ran first. Check registration below before reporting verification.
    if past := {i: c.fit(passed[i], 200) for i in merged if i in passed}:
        data["past_review"] = past  # T-11444: each lane landed past its review hold, with the hold it went past
    c.log_event(p, "fast_merge", data=data)  # before the fast-forward: a bypass always leaves its record
    if not merged:
        return {"merged": [], "refused": refused, "forgiven": sorted(forgiven), "judged": sizes}
    with train._publishing():  # no stop falls between the marks, the fast-forward and the records
        got = _publish(p, main, final, why, base, tip, branch, pre_tree, passed, record_live, targets)
    return {"merged": merged, "refused": refused, "forgiven": sorted(forgiven), "judged": sizes, **got}


def _publish(p, main, final, why, base, tip, branch, pre_tree, passed, record_live, targets):
    """The quick land's publication: the lanes `final` [(brief, lane tip, merge sha)] marked as merged, trunk fast-forwarded to
    `tip` (the marks undone when git refuses), and each merge queued for its verify. {note, merged_at}."""
    from sampo import cli, lanes, train
    merged = [b.id for b, _, _ in final]
    marks = {}
    for b, _, _ in final:
        def done(x, b=b):
            marks[b.id] = train.mark_publication(x, base, pre_tree)
            x.append_log(f"merged {b.meta.get('lane_branch') or 'foreman/' + b.id} by the quick land (sampo lane merge --now): "
                         f"{c.fit(c.redact(why), 200)}")
        cli.mutate(p, b.id, done, "lane_merge", {"train": merged, "fast": True})
    try:
        with train.publication_lock(p), c.lock(p.dir):
            lanes.publication_check(p, ((b, lt) for b, lt, _ in final), waived=passed)  # T-14134: a waived review stays waived
            ff, note = train._fast_forward(main, tip)
    except (c.LockTimeout, c.PolicyError) as exc:
        # The lane marks and fast_merge ledger entry precede publication. Roll back both on timeout.
        ff, note = subprocess.CompletedProcess([], 1, "", str(exc)), ""
    if ff.returncode and not train._on_trunk(p, main, tip, ff):
        for b, _, _ in final:
            cli.mutate(p, b.id, lambda x: train.undo_publication(x, marks[x.id], "quick land"),
                       "lane_merge", {"train": merged, "undone": True, "fast": True})
        c.log_event(p, "fast_merge_undone", data={"tip": tip[:12], "error": c.fit((ff.stderr or ff.stdout).strip(), 200)})
        raise c.PolicyError(f"fast-forward of {branch} to {tip[:9]} refused: {(ff.stderr or ff.stdout).strip()[:300]}")
    merged_at = round(time.time(), 3)
    lanes.log_landed(p, ",".join(merged), base, tip)
    if record_live:  # default lands write this with their train number in _train_times
        train.lane_live_events(p, merged, {b.id: b for b, _, _ in final}, merged_at)
    for b, lane_tip, sha in final:  # register when configured. A red files an urgent fix (capture_red)
        try:
            pending = lanes.pm_record(p, sha, b.id, main, spawn=False, fast_merge=True)
            if targets is not None:
                targets[b.id] = (b.meta.get("lane"), lane_tip, marks[b.id][1]["lane_stop"], bool(pending))
        except Exception as e:  # noqa: BLE001: the landing stands; a verify not queued is said, never silent
            c.log_event(p, "postmerge_capture_failed", task=b.id, data={"error": c.fit(str(e), 200), "at": "fast_merge"})
    with contextlib.suppress(Exception):
        lanes.pm_spawn(p, main)
    return {"note": note, "merged_at": merged_at}


def _files_between(git, main, *args):
    """The files `git diff --name-only ARGS` lists (both sides of a rename), or None when git cannot say."""
    r = git(main, "diff", "--name-only", "--no-renames", "-z", *args)
    return None if r.returncode else [f for f in r.stdout.split("\0") if f]


def _lane_files(git, main, base, tip):
    """The files the lane's own commits change since it left trunk (merge-base of `base` and `tip` to `tip`), or None."""
    return _files_between(git, main, f"{base}...{tip}")


def _trunk_moved(git, main, base, tip):
    """The files trunk changed between the lane's merge-base with trunk and `base`, or None: what moved under the lane
    since its accept judged its tests at its own tip."""
    mb = git(main, "merge-base", base, tip)
    return None if mb.returncode or not mb.stdout.strip() else _files_between(git, main, mb.stdout.strip(), base)


def _interaction(p, main, wt, base, kept, template, files):
    """T-10700: (tests, stats) the merge of `kept` [(brief, tip, sha)] judges, narrowed to what lanes can break together.
    Each lane was accepted with its own affected tests green at its tip, so the merge needs: the tests two or more lanes
    reach (cli.affected per lane), the tests of a file two lanes change, each lane's changed test files, and a lane's tests
    that the files trunk changed under it since its base reach too. A lane whose tip is not its accept stamp (a commit after
    the accept, which --past-review does not re-judge) keeps all its own tests: none ran at that tip. `files` is the merge's whole changed-file union: the
    wide union cli.affected gives it is the fallback, whenever git or the selector cannot answer for a lane (fail wide, never
    narrow on a guess), and the number the stats report against. The post-merge verify runs the wide set behind."""
    from sampo import cli
    git = _g()
    q = c.Project(p.slug, wt, p.dir, p.lane)

    # The union, individual lanes, shared files and trunk drift often ask the same question.
    # Reuse only in this round, with one candidate, base and template. Never cache an error.
    selections = {}

    def reach(fs):
        key = frozenset(fs)
        if key not in selections:
            _cmd, ts, _ = cli.affected(q, since=base, only=sorted(key))
            selections[key] = frozenset(_for_template(p, template, list(ts or [])))
        return selections[key]
    wide = reach(files)
    stats = {"lanes": len(kept), "wide": len(wide), "narrow": len(wide), "shared": 0, "moved": 0, "fallback": ""}
    try:
        lane = {}  # lane id -> (its files, the tests those reach)
        for b, tip, _sha in kept:
            fs = _lane_files(git, main, base, tip)
            if fs is None:
                raise ValueError(f"git could not list {b.id}'s files")
            lane[b.id] = (set(fs), reach(fs) if fs else set())
        twice = {t for t, n in collections.Counter(t for _, ts in lane.values() for t in ts).items() if n > 1}
        both = {f for f, n in collections.Counter(f for fs, _ in lane.values() for f in fs).items() if n > 1}
        keep = twice | (reach(both) if both else set())
        stats["shared"] = len(keep)
        if len(keep) > SHARED_CAP:  # T-11614: too many to judge here; the verify behind runs them
            stats["shared_left"], stats["shared"], keep = len(keep), 0, set()
        moved = set()
        for b, tip, _sha in kept:
            fs, ts = lane[b.id]
            keep |= {t for t in ts if t in fs}  # a lane's changed test: in no accept record of trunk
            stamps = {str(b.meta.get(k) or "") for k in ("accepted_tip", "reviewed_tip")} - {""}
            if tip not in stamps:  # review fix: the lane's own tests ran green at its accept tip, not at this one: all of them
                keep |= ts
            mv = _trunk_moved(git, main, base, tip)
            if mv is None:
                raise ValueError(f"git could not list the files trunk moved under {b.id}")
            if mv and ts:
                moved |= ts & reach(mv)
        stats["moved"] = len(moved - keep)  # the ones only trunk's drift added
        if stats["moved"] > MOVED_CAP:  # T-11529: too many to judge here; the verify behind runs them
            stats["moved_left"], stats["moved"] = stats["moved"], 0
        else:
            keep |= moved
    except Exception as e:  # noqa: BLE001: no verdict on a lane's reach: judge the wide union, as before this narrowing
        stats["fallback"] = c.fit(c.plain(str(e)), 120)
        return sorted(wide), stats
    stats["narrow"] = len(keep)
    return sorted(keep), stats


def _judged(p, main, base, live, template, refused, stats=None, shapes=True, past_review=False):
    """(kept [(brief, tip, sha)], forgiven classes, tip) after the verify rounds; `refused` gets every lane left out.
    `stats` (a dict) gets the sizes of the narrowed and the wide test sets of the last round (T-10700)."""
    from sampo import cli, train
    git = _g()
    items, forgiven, trunk, judged = list(live), set(), None, set()
    with _tree(main, base) as twt:
        for rnd in range(ROUNDS):
            _judge_remaining()
            with _built(p, main, base, items) as (wt, kept, left):
                refused.update(left)
                if not kept:
                    return [], set(), base
                files = train._train_files(main, wt, base)
                if files is None:
                    raise c.PolicyError("git could not list the files the merge changes: nothing was merged")
                tests, sizes = _interaction(p, main, wt, base, kept, template, files)  # T-10700: not the wide union
                if stats is not None:
                    stats.update(sizes)
                # T-10628: the train judges the repo-shape modules whole, and --affected follows imports, so it never picks
                # the tests that read source as text (T-10590's ClosureReuse): they run here too, on both sides
                if shapes:  # T-13167: the default quick land leaves them to shape_run, on trunk, out of band
                    tests += [t for t in (f"plugin/tests/{m}.py" for m in c.repo_shape_modules()) if t not in tests]
                wide = len(tests) > cli.HUB_CAP
                if not rnd and (end := _JUDGE_END.get()) is not None:  # once: later rounds judge no more files
                    _JUDGE_END.set(end + JUDGE_PER_FILE * max(0, len(tests) - 10)  # (the caller's reset drops it)
                                   + JUDGE_SECONDS * (c.load_factor(cap=3) - 1))  # T-15695: 8 files were cut twice at load 55
                if trunk is None and (wide or c.load_factor() >= 1.5):
                    # Wide suites, and any quick merge on a busy host, judge the entire candidate first (T-15695: an explicit --now too).
                    # A green needs no baseline. For a red, _cover probes every failing module fresh on trunk.
                    trunk = ("deferred", set(), "")
                # A changed test can catch a semantic conflict minutes before a large suite reaches it.
                # Only a newly failing class may short-circuit into isolation. The full selection still
                # decides every landing, including a rerun when no single lane reproduces an early red.
                early_red = None
                # T-14544: explicit --now runs the same small screen as the
                # default path. Its full selection still includes the shape modules.
                if wide and ("{names}" in template or "{tests}" in template):
                    touched = set(files)
                    focus = [t for t in tests if t in touched]
                    # An existing caller can break on a new keyword too (T-14295). Keep changed tests
                    # first and fill spare slots only from the already selected modules.
                    if len(focus) < 4:
                        peers = {"test_" + os.path.basename(f) for f in touched if f.endswith(".py")}
                        focus.extend([t for t in tests if t not in touched and os.path.basename(t) in peers][:4 - len(focus)])
                    if 0 < len(focus) <= 4 and len(focus) < len(tests):
                        probe = _run_judged(wt, template, focus)
                        if _no_verdict(probe):
                            raise c.PolicyError(f"changed tests gave no verdict ({probe[0]}, {probe[2]}): "
                                                "nothing was merged and no lane is blamed")
                        if probe[0] == "red":
                            trunk, judged = _cover(twt, template, tests, trunk, judged, probe)
                            if verdict(probe, trunk)[0]:
                                early_red = probe
                if early_red is not None:
                    merged_j = early_red
                elif trunk is None:
                    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
                        fm_ = _submit(ex, _run_judged, wt, template, tests)
                        ft_ = _submit(ex, _run_trunk, twt, template, tests)
                        merged_j, trunk = fm_.result(), _judge(ft_.result(), tests)
                    judged = set() if _no_verdict(trunk) else {train._stem(t) for t in tests}
                else:
                    merged_j = _run_judged(wt, template, tests)
                if (wide or trunk[0] == "deferred") and _no_verdict(merged_j):
                    mode = "wide" if wide else "quick"
                    raise c.PolicyError(f"{mode} merge gave no verdict ({merged_j[0]}, {merged_j[2]}): "
                                        "nothing was merged and no lane is blamed")
                if _no_verdict(merged_j) and _no_verdict(trunk):  # 2026-12-04: 58 lanes each blamed for what trunk did too
                    raise c.PolicyError(f"the touched tests give no verdict on trunk's tip either ({trunk[0]}, {trunk[2]}); "
                                        f"the merged tree: {merged_j[0]}, {merged_j[2]}: nothing was merged and no lane is "
                                        "blamed for it")
                if merged_j[0] == "timeout":  # 2026-12-04: a timed-out run sent every lane to an alone probe of the whole
                    # list (433 modules each, 20 lanes): a run that proves nothing names no lane; the batch waits for a
                    # lower load or is split
                    raise c.PolicyError(f"the merged tree's run timed out ({merged_j[2]}) at load {c.load_factor():.1f}x: "
                                        "nothing was merged and no lane is blamed; run a smaller batch or wait for a "
                                        "lower load")
                trunk, judged = _cover(twt, template, tests, trunk, judged, merged_j)
                new, forg = verdict(merged_j, trunk)
                if not new:
                    return kept, forgiven | forg, _head(git, wt)
                said = f"; the run ended {merged_j[2]}" if merged_j[2] else ""
                if rnd == ROUNDS - 1:
                    why = "the merged lanes newly turn " + c.joinmore(sorted(new), 6) + " red together; a last round still red" + said
                    refused.update({b.id: Unblamed(why) for b, _, _ in kept})
                    return [], set(), base
                # A lane dropped after isolation would disappear from the final review check. Check before
                # starting those probes and once more before acting on their (potentially slow) results.
                if _batch_held(p, main, base, kept, refused, past_review, git):
                    return [], set(), base
                blamed = _blame(p, main, base, kept, template, tests, trunk, new)
                if _batch_held(p, main, base, kept, refused, past_review, git):
                    return [], set(), base
                if not blamed:  # one rerun for a flake; red again with no lane to name: nothing lands on a guess
                    aj = _run_judged(wt, template, tests)
                    if aj[0] == "timeout":
                        raise c.PolicyError(f"merge rerun timed out ({aj[2]}), nothing was merged and no lane is blamed")
                    trunk, judged = _cover(twt, template, tests, trunk, judged, aj)
                    again = verdict(aj, trunk)
                    if not again[0]:
                        return kept, forgiven | again[1], _head(git, wt)
                    why = ("the merged lanes newly turn " + c.joinmore(sorted(new), 6) + " red together, and no lane "
                           "alone does: an interaction, so none of them was merged" + said)
                    refused.update({b.id: Unblamed(why) for b, _, _ in kept})
                    return [], set(), base
                refused.update(blamed)
                items = [(b, tip) for b, tip, _ in kept if b.id not in blamed]
                if not items:
                    return [], set(), base
    return [], set(), base


def capture_red(p, r, sha, classes):
    """A fast merge's verify found a red: file the urgent trunk-red fix at once (planned, scope and a verify per class), the
    lane's task named. Never raises: a fix that cannot be filed is a ledger line, the verdict stands (lanes._pm_keep asks again)."""
    try:
        from sampo import cli, eco
        names = c.joinmore([c.fit(c.plain(k), 100) for k in sorted(classes)], 8)
        key = f"(fast-merge red at {sha[:12]})"
        text = (f"Trunk red after a fast merge: {names}\n\nThe verify behind the quick land (sampo lane merge --now, "
                f"{r.get('task')}) found {names} red on {sha[:9]}: the land skipped the train's gates on the reason it "
                f"logged, so this is the fix it owes. Make the class pass on its code, test first. {key}")
        fix, _new = eco.trunk_red_file(p, text, key, sorted(classes))
        cli.mutate(p, fix.id, lambda x: x.meta.update(priority="urgent"), "fast_merge_urgent",
                   {"sha": sha[:12], "lane": r.get("task"), "classes": sorted(classes)[:20]})
    except Exception as e:  # noqa: BLE001
        with contextlib.suppress(Exception):
            c.log_event(p, "postmerge_capture_failed", task=r.get("task"), data={"error": c.fit(str(e), 200), "at": "fast_merge"})


SHAPE_EVERY_N = 6  # T-13167: the out-of-band shape run is due after this many quick merges since the last green ...
SHAPE_EVERY_S = 1800  # ... or this long after the first of them
SHAPE_WINDOW = 32  # the most merges one bisect covers (an older mark is treated as this far back)


def _shape_at(p, main, sha):
    """(verdict, names, said) of the whole repo-shape run on a scratch tree at `sha` (origin probe: nothing reused). The
    project's own affected template runs the repo-shape modules' test files that the tree holds (plugin/tests/<m>.py), so
    a repo whose runner is not Sampo's run.py runs them too; none there is green (no shape set to break)."""
    template = c.read_meta(p).get("affected") or ""
    files = [os.path.join("plugin", "tests", m + ".py") for m in c.repo_shape_modules()]
    with _tree(main, sha) as wt:
        ts = [f for f in files if os.path.exists(os.path.join(wt, f))]
        if not template or not ts:
            return "green", set(), ""
        cmd = template.replace("{tests}", shlex.join(ts)).replace("{names}", shlex.join(m[:-3].rsplit("/", 1)[-1] for m in ts))
        full = "nice -n 10 bash -c " + shlex.quote(cmd) if shutil.which("nice") else cmd
        return _judge(c.run_command(wt, full, c.load_scaled(3600), run_id=c.new_run_id("shape " + sha), origin="probe",
                                    priority=True))


def _shape_rows(p, main=None):
    """Resolve the green mark and the following quick merges in one ordered snapshot."""
    from sampo import lanes
    mark = c.read_meta(p).get("shape_green") or ""
    recs = lanes.pm_records(p)
    after = (recs.get(mark) or {}).get("n", 0) if mark else 0
    rows = [r for r in recs.values() if r.get("fast_merge") and r.get("n", 0) > after]
    if rows and not after and c.full_sha(mark):
        # A green tip can be an ordinary commit with no post-merge record. Count and bisect only work
        # outside that green history. A failed walk or a commit beyond the bounded walk stays eligible.
        git, root = _g(), main or p.root
        if git(root, "merge-base", "--is-ancestor", mark, "HEAD", timeout=10, fresh=True).returncode == 0:
            history = git(root, "rev-list", "--max-count=32768", mark, timeout=10, fresh=True)
            if history.returncode == 0:
                covered = set(history.stdout.splitlines())
                rows = [r for r in rows if r["sha"] not in covered]
    return mark, rows


def _shape_due(rows, now):
    if len(rows) >= SHAPE_EVERY_N:
        return True
    for row in rows:
        stamp = row.get("at")
        if isinstance(stamp, (int, float)) and not isinstance(stamp, bool):
            age = now - stamp
        elif parsed := c.parse_ts(stamp):  # pm_record stores c.now(), not epoch seconds
            age = now - parsed.timestamp()
        else:
            continue
        if age >= SHAPE_EVERY_S:
            return True
    return False


def shape_due(p, now=None):
    """T-13167: True when the number or age of quick merges since the green mark reaches its limit."""
    return _shape_due(_shape_rows(p)[1], time.time() if now is None else now)


def _shape_window(git, main, head, rows):
    """Keep the newest eligible merges, in landing order. Older rows cannot affect a full window."""
    newest = []
    for r in reversed(rows):
        if git(main, "merge-base", "--is-ancestor", r["sha"], head).returncode == 0:
            newest.append(r["sha"])
            if len(newest) >= SHAPE_WINDOW:
                break
    return newest[::-1]


def shape_run(p, main, force=False):
    """T-13167: the repo-shape run, on trunk, out of the merge path. {"state": "idle"|"green"|"kept"|"red"|"timeout"|"busy"}.
    Runs the whole shape set on trunk's tip when quick merges landed since the last green one (`force`: or when not yet due).
    Green: the mark moves to that tip. Red: bisects the quick merges since the mark (oldest first, at most SHAPE_WINDOW) and
    keeps the first red one on record with its urgent fix (lanes._pm_keep): every merge stays on trunk. A red that a kept merge
    already has a fix for, or that no merge of the window explains, is "red": the second files a fix of its own. A timed-out run
    is "timeout": the mark stays. A trunk with a final answer (shape_red) is not run again until it moves; a run that was cut,
    paused or could not file its fix gives none."""
    from sampo import lanes
    from sampo import ahead
    if ahead.paused(p):  # security review: a paused project runs nothing and files nothing
        return {"state": "paused"}
    mark, rows = _shape_rows(p, main)
    if not force and not _shape_due(rows, time.time()):
        return {"state": "idle"}
    git = _g()
    head = git(main, "rev-parse", "HEAD").stdout.strip()
    if not head or mark == head or (not force and c.read_meta(p).get("shape_red") == head):
        return {"state": "idle"}
    cands = _shape_window(git, main, head, rows)
    if not cands and not force:
        return {"state": "idle"}
    kind, names, said = _shape_at(p, main, head)
    if kind == "green":
        c.update_meta(p, shape_green=head)
        return {"state": "green", "sha": head}
    if kind == "timeout":
        return {"state": "timeout", "said": said}

    def final(**res):
        c.update_meta(p, shape_red=head)  # answered: this trunk is not run again every hour. A cut run or a pause leaves it due
        return {"state": "red", **res}

    def unexplained(classes, why):
        # a red on trunk that no merge of the window explains wants a fix like any other (one per cause: an open one is joined)
        try:
            fix, _ = lanes.trunk_red_capture(p, f"The repo-shape run fails these on trunk at {head[:9]}, and no quick merge since the "
                                                f"last green run explains it ({c.fit(c.plain(why), 200) or 'there is none'}). Fix it "
                                                "forward, or find what turned it red.", sorted(classes) or ["suite exit 1"], head, shape=True)
        except Exception as e:  # noqa: BLE001: red all the same; with no fix filed it is no final answer, so the next run asks again
            c.log_event(p, "postmerge_capture_failed", data={"error": c.fit(str(e), 200), "at": "shape_run"})
            return {"state": "red", "names": sorted(classes), "said": why}
        return final(names=sorted(classes), said=why, fix=fix)

    known = {k for r in lanes.pm_records(p).values() if r.get("state") in lanes.PM_KEPT for k in r.get("classes") or []}
    if names and names <= known:
        return final(names=sorted(names), said="a merge on record already has the fix for these")
    names = set(names) - known  # what is on record with its fix is no part of the question
    if not cands or not names:
        return unexplained(names, said)
    # T-13464. Trunk can include commits after the last quick merge. Only reuse a run at its exact commit.
    lo, hi = -1, len(cands) - 1
    hit = (kind, names, said) if cands[hi] == head else None
    while hi - lo > 1:
        if ahead.paused(p):
            return {"state": "paused"}
        mid = (lo + hi) // 2
        got = _shape_at(p, main, cands[mid])
        if got[0] == "timeout":
            return {"state": "timeout", "said": got[2]}
        if got[0] == "green" or (got[0] == "red" and got[1] and not names.intersection(got[1])):
            lo = mid
        else:
            hi, hit = mid, got
    sha = cands[hi]
    if hit is None:
        if ahead.paused(p):
            return {"state": "paused"}
        hit = _shape_at(p, main, sha)
        if hit[0] == "timeout":
            return {"state": "timeout", "said": hit[2]}
    # Require the same named failure at trunk and the merge, absent from the merge's parent.
    shared = names.intersection(hit[1])
    if hit[0] != "red" or not shared:
        return unexplained(names, hit[2] or "no matching failure on the merge")
    if ahead.paused(p):
        return {"state": "paused"}
    parent = git(main, "rev-parse", "-q", "--verify", f"{sha}^1")
    parent_sha = parent.stdout.strip() if not parent.returncode else ""
    pk, pnames, psaid = _shape_at(p, main, parent_sha) if parent_sha else ("unnamed", set(), "")
    if pk == "timeout":
        return {"state": "timeout", "said": psaid}
    if ahead.paused(p):  # the bisect can run long: the pause is read again before anything is filed
        return {"state": "paused"}
    if pk not in ("green", "red") or shared <= pnames:
        return unexplained(names, f"the merge's parent is {pk} too: no merge of the window is to blame")
    red = sorted(shared - pnames)
    rec = lanes._pm_rec(p, sha) or {}
    stays = rec.get("state") in lanes.PM_KEPT  # red for another class already: both are on its record
    # its own verify may not have run yet: this red takes its place, so the record owes the suite and the checks still
    owed = {} if stays or rec.get("state") in ("green", "settled") else lanes._pm_unpaid(rec.get("behind") or [], [], suite=True)
    lanes.pm_set(p, sha, state="red", classes=sorted({*red, *((rec.get("classes") or []) if stays else [])}), **owed)
    task = next(r.get("task") for r in rows if r["sha"] == sha)
    lanes._pm_keep(p, main, sha)  # the merge stays on trunk, its fix is filed and its task's log says so
    kept = lanes._pm_rec(p, sha) or {}
    if not kept:  # its record was cleaned up long ago: the fix alone names it
        return {**unexplained(names, f"{sha[:9]}, the merge of {task}, brought it and has no record"), "culprit": task, "sha": sha}
    rest = names.difference(red)
    left = unexplained(rest, f"{sha[:9]} explains only {', '.join(red)}") if rest else final()
    return {**left, "state": str(kept.get("state") or "red"), "culprit": task, "sha": sha, "names": red, "fix": kept.get("fix") or ""}


def render(res):
    """The report lines of merge_now's result."""
    lines = [f"Merged {len(res['merged'])}: {', '.join(res['merged']) or 'none'}"]
    lines += [f"  left out {i}: {w}" for i, w in res["refused"].items()]
    if res.get("forgiven"):
        lines.append("Red on trunk too, so forgiven: " + c.joinmore(res["forgiven"], 8))
    if res.get("note"):
        lines.append(res["note"])
    j = res.get("judged") or {}
    if j:  # T-10700
        lines.append(f"Judged {j['narrow']} of {j['wide']} touched test modules (narrowed to what {j['lanes']} lanes share, "
                     f"each lane's own tests and trunk's drift" + (f"; {j['fallback']}: the wide set ran" if j.get("fallback") else "")
                     + (f"; {j['moved_left']} classes trunk's drift reaches were left to the verify" if j.get("moved_left") else "")
                     + (f"; {j['shared_left']} classes the lanes share were left to the verify" if j.get("shared_left") else "")
                     + ").")
    if res["merged"]:
        lines.append("When queued, post-merge verification runs the wide set separately. A failure there files an urgent fix.")
        if res.get("closed"):
            lines.append("Closed " + ", ".join(res["closed"]))
        lines.extend(f"  still open {t}: {why}" for t, why in res.get("hand", []))
        if res.get("close_note"):
            lines.append(res["close_note"])
        if set(res["merged"]) - set(res.get("closed", [])):
            lines.append("Use sampo lane land --merged for outstanding closes.")
    return "\n".join(lines)
