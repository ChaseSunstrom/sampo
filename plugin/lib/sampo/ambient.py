"""T-0705 (Frontier 05, first slice): ambient verification. After an edit, the affected tests (fm check --affected's
selection) run in a detached process, out of the model's turns. Only a flip reaches the model — passing tests that now
fail, or failing ones that pass again — as one note on its next tool call; a pass never closes a step (T-0994: that
closed steps mid-work), its note names the evidence line for when the step is done. Opt-in per project (fm check
ambient on); skipped on a strained host; nothing leaves the machine."""
import json
import os
import re

from sampo import core as c
from sampo import editverdict
from sampo.core import subprocess  # T-3577: imported on first use

RERUNS = 3  # edits that land during a run trigger at most this many reruns, then the next edit starts a new one
FAILED = c.lazy(r"^(?:FAIL|ERROR): (\S+)|^FAILED (\S+)", re.M)  # unittest 'FAIL: name (mod.Class.name)', pytest 'FAILED path::name'
RED_STEP = c.lazy(r"(?i)\b(fail|red\b|reproduc|repro\b)")  # a step that wants a red run, which a pass won't verify
ENDED_LINE = re.compile(r"^INCOMPLETE \(ended from outside\)\s*$", re.M)  # run.py's last line when an outside end ended it (T-4399)
RED_NOTE = "Ambient tests: ✗"  # the start of a red note: a no-verdict or skip note never replaces an unread one (T-4823)


def _dir(p):
    d = os.path.join(p.dir, "ambient")
    os.makedirs(d, exist_ok=True)
    return d


def after_edit(p, path):
    """The PostToolUse hook's call after an edit: start a run, or mark the running one dirty so it runs again."""
    if not path.startswith(p.root.rstrip("/") + "/"):
        return
    try:  # T-4259: invalidate even an edit followed by a revert while the gates suppress ambient launches.
        os.unlink(os.path.join(p.dir, "ambient", "checking.json"))
    except OSError:
        pass
    if not c.read_meta(p).get("ambient"):
        return
    try:  # T-3277: the file waits for the next run, which rules it keep/neutral/harmful; never breaks the hook
        editverdict.queue(p, path)
    except OSError:
        pass
    if c.host_strain() \
            or c.gates_live(p, here=True) \
            or c.gates_live(p, key="ship_testing"):  # T-1965, T-1984: no second suite beside full gates or fm ship's run
        # ponytail: an edit during fm ship's run waits for the next edit or the close gates, no run after the ship
        return
    if os.environ.get("FOREMAN_AMBIENT_SYNC"):  # tests: inline, so the result is there when the hook returns
        return run(p)
    if os.environ.get("FOREMAN_NO_BACKGROUND") or p.lane:  # T-4287: `sampo check ambient run` refuses in a lane (its
        # results are one folder per project), so each lane edit started a process only to be refused: 1,805 in 14 days,
        # each booked as a turn the lead lost. A lane has its own affected check
        return
    if running(p):
        open(os.path.join(_dir(p), "dirty"), "w").close()
        return
    subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "check", "ambient", "run"], cwd=p.root,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def running(p):
    """A run is live: run.pid holds "pid ticks" (T-5985: the start time too, so a reused pid is no live run; a file
    with the pid alone, from an older run, falls back to the pid answering)."""
    try:
        with open(os.path.join(_dir(p), "run.pid")) as f:
            parts = f.read().split()
        return c.same_process(int(parts[0]), int(parts[1]) if len(parts) > 1 else 0)
    except (OSError, ValueError, IndexError):
        return False


def _scope(p, edited):
    """T-4287. Queue entries are already relative to this checkout. Only narrow after green here."""
    return edited if edited and _prev(p, same_root=True) == 0 else None


def _claim(p, pid, token):
    """T-4881: the one way into a run. A flock on run.lock is held for the whole run, so a contender that finds it held
    stands down; the kernel drops the lock when its owner dies, so an interrupted run never blocks the next one. Under
    the lock a stale run.pid (its owner gone) is removed and re-created with O_EXCL, and a live one is left alone.
    Returns the lock's fd, or None to stand down."""
    import fcntl
    lock = c.open_lock_file(os.path.join(_dir(p), "run.lock"))
    claimed = False
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if running(p):
            return None
        try:
            os.unlink(pid)
        except FileNotFoundError:
            pass
        fd = os.open(pid, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        owned = None
        try:
            try:
                owned = os.fstat(fd)
                marker = token.encode()
                if os.write(fd, marker) != len(marker):
                    raise OSError("incomplete ambient claim")
            finally:
                os.close(fd)
        except OSError:
            # A PID-only prefix looks like a live legacy run. Discard a failed
            # claim only while it is still our inode and we hold the lock.
            if owned is not None and os.path.samestat(os.lstat(pid), owned):
                os.unlink(pid)
            raise
        claimed = True
        return lock
    except OSError:
        return None
    finally:
        if not claimed:
            os.close(lock)



def _unclaim(pid, token, lock):
    """T-4881: a run removes run.pid only while it still holds its own token, so a successor's file is never removed.
    The lock goes last: closing its fd is what lets the next run in."""
    try:
        with open(pid) as f:
            if f.read().strip() == token:
                os.unlink(pid)
    except (OSError, ValueError):
        pass
    finally:
        os.close(lock)


def _sharing(p, name):
    try:
        with c.open_regular(os.path.join(_dir(p), name)) as f:
            raw = f.read(2049)
        value = json.loads(raw) if len(raw) <= 2048 else None
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError, RecursionError):
        return {}


def _inputs(p, cmd, env, tree):
    # Hash only. The raw argument vector and environment can contain private values.
    import sys
    return _key(json.dumps([p.root, cmd, tree, env, c.env_id(), sys.executable, sys.version], sort_keys=True))


def begin_check(p, cmd, env, *, tree=None, tests=None):
    """T-4259: announce actual work only after the gate's wait for ambient. Never wait on gates_running itself."""
    try:
        if env.get("FOREMAN_SKIP_TESTS") or not (c.read_meta(p).get("ambient") or running(p)):
            return None
        # A full check may have waited on another run or on load since its cache lookup.
        # Advertise only a tree still current at command start. Joining is optional.
        current = c.worktree_tree(p.root)
        if tree is not None and tree != current:
            return None
        tree = current
        pid = os.getpid()
        ticks = c.proc_ticks(pid)
        if not tree or not ticks:
            return None
        offer = {"id": os.urandom(16).hex(), "pid": pid, "ticks": ticks, "inputs": _inputs(p, cmd, env, tree),
                 "tests": _key(json.dumps(tests)) if tests is not None else None}
        c.write_atomic(os.path.join(_dir(p), "checking.json"), json.dumps(offer), durable=False, mode=0o600)
        return offer["id"]
    except (OSError, TypeError, ValueError):
        return None  # sharing is optional


def end_check(p, token, cmd, code, output):
    """A separate completion cannot recreate the offer invalidated by an edit or a newer command."""
    if token is None:
        return
    try:
        if _sharing(p, "checking.json").get("id") != token:
            return
        green = (type(code) is int and code == 0 and bool(output) and c.passed_summary(output)
                 and bool(re.search(r"(?m)^Ran [1-9]\d* tests? (?:in|across) |\b[1-9]\d* passed\b", output))
                 and not c.partial_tests(output)
                 and not c.incomplete_check(cmd, code, output) and "INCOMPLETE" not in output)
        c.write_atomic(os.path.join(_dir(p), "checked.json"), json.dumps({"id": token, "passed": green}),
                       durable=False, mode=0o600)
    except (OSError, TypeError, ValueError):
        pass


def _joined(p, cmd, tests, env, before):
    """Only take a success observed after finding the same check live. Never publish it as a close verdict."""
    offer = _sharing(p, "checking.json")
    if not before or not offer.get("id") or any(type(offer.get(k)) is not int or offer[k] <= 0 for k in ("pid", "ticks")):
        return False
    try:
        key = _inputs(p, cmd, env, before)
        if offer.get("inputs") != key or offer["tests"] not in (None, _key(json.dumps(tests))):
            return False

        def busy():
            return (_sharing(p, "checking.json") == offer and c.proc_ticks(offer["pid"]) == offer["ticks"]
                    and _sharing(p, "checked.json").get("id") != offer["id"])

        # False on the first poll means no live, unfinished match was observed. Ignore any older receipt.
        if not c.wait_while(busy, "the check on this tree", "sampo check ambient", limit=300):
            return False
        result = _sharing(p, "checked.json")
        return (result.get("id") == offer["id"] and result.get("passed") is True
                and _inputs(p, cmd, env, c.worktree_tree(p.root)) == key
                and not os.path.exists(os.path.join(_dir(p), "dirty")) and _sharing(p, "checking.json") == offer)
    except (OSError, KeyError, TypeError, ValueError):
        return False


def run(p):
    """Run the affected tests until no edit landed meanwhile (at most RERUNS more times); record flips and evidence."""
    from sampo import cli
    d = _dir(p)
    pid = os.path.join(d, "run.pid")
    token = f"{os.getpid()} {c.proc_ticks(os.getpid())}"
    lock = _claim(p, pid, token)
    if lock is None:  # another run holds the claim, live or taking over: it rules these edits
        return
    try:
        for _ in range(1 + RERUNS):
            try:
                os.unlink(os.path.join(d, "dirty"))
            except OSError:
                pass
            edited = editverdict.take(p)  # T-3277: the files edited since the last run: this run rules them
            cmd, tests, _ = cli.affected(p, only=_scope(p, edited))  # T-4287: the edit's own linked tests, not the set
            if not cmd:  # an edit that undid the change selects nothing; a failing last run still needs its answer
                cmd, tests = _last_failing(p)
                if not cmd and edited:  # nothing linked to what was edited: neutral, no run
                    _rule(p, edited, None, {}, 0, c.active_brief(c.load_briefs(p), p.lane))  # no run: neutral
            try:  # T-0901: the affected template is a stored command; one the guard refuses never runs here
                if cmd:
                    cli.guard_stored(p, None, cmd)
            except c.PolicyError as e:  # said where fm check --affected would say it, never silently
                # T-6300 review: redacted before the cut, so a token straddling the 200 characters leaves no head
                c.log_event(p, "ambient_refused", data={"cmd": c.cmd_for_log(cmd, 200), "why": c.fit(c.redact_command(str(e)), 300)})  # T-6300 review: the PolicyError embeds the stored command, so its shell forms too
                cmd = None
            if cmd:
                # T-4267: at nice 10 like the lane gates (T-4197): an edit's check never competes with a gate
                env, _ = cli._venv_env(p.root, cli._skip_env({}), cmd)  # T-4150: the project's own interpreter
                limit, said = _limit(p, cmd, tests, env)  # T-4823: sized from the set's recorded seconds (T-4788)
                if limit is None:  # too big for an early warning: no run, no record; one note per set, later skips only logged
                    c.log_event(p, "ambient_skipped", data={"tests": len(tests), "why": c.fit(said, 200)})
                    if _skipped(p) != c.cmd_for_log(cmd, 1 << 20) and _say(p, f"Ambient tests skipped: {c.fit(said, 200)}", keep_red=True):
                        c.write_atomic(os.path.join(_dir(p), "skipped"), c.cmd_for_log(cmd, 1 << 20))  # T-6300 review: no raw command on disk
                else:
                    _forget_skip(p)  # a run starts the set again: its next skip is noted again
                    before = c.worktree_tree(p.root)  # T-3270: the verdict is for the tree the run began on
                    if _joined(p, cmd, tests, env, before):
                        c.log_event(p, "ambient_joined", data={"tests": len(tests)})
                    else:
                        # T-5589: an early warning no one waits on: low, so a land's gate and a lane's criteria take freed slots first
                        code, output = c.run_command(p.root, cmd, limit, niced=True, env=env, low=True)
                        cut = _no_verdict(code, output, limit)
                        if cut:  # T-4823: no verdict is no red and no pass: last.json and the pass record stay as they were
                            _say(p, f"Ambient tests: {cut}: {c.fit(c.cmd_for_log(cmd, 1 << 20), 150)}", keep_red=True)  # never over an unread red
                            c.log_event(p, "ambient_cut", data={"tests": len(tests), "exit": code, "limit": limit})
                        else:
                            _record(p, cmd, tests, code, output, edited)
                            _write_pass(p, cmd, before, code)
            editverdict.release(p)  # T-3277: a batch no ledger line was written for (skipped, cut, refused) waits again
            if not os.path.exists(os.path.join(d, "dirty")):
                break
    except Exception as e:  # never a crash in a detached run: one line in the folder says why
        c.write_atomic(os.path.join(d, "error.txt"), f"{type(e).__name__}: {e}\n")
    finally:
        try:
            editverdict.release(p)  # T-3277: a run that raised before ruling its batch leaves the edits queued
        except OSError:
            pass
        finally:
            _unclaim(pid, token, lock)


def _limit(p, cmd, tests, env):
    """T-4823: (the run's limit in s, or None to skip it, what to say), sized as ship's affected stage is (T-4788): the
    set's recorded seconds (release._run_times, a child read of run.py's record) through release._affected_limit. A
    sizing that raises gets the old limit: a detached run never crashes on its own sizing."""
    from sampo import release
    try:
        times, suite, jobs = release._run_times(p.root, cmd, {k: v for k, v in env.items() if not k.startswith("GIT_")})
        return release._affected_limit(tests, times, suite, c.host_load(), jobs)
    except Exception as e:
        c.log_event(p, "ambient_sizing_failed", data={"why": c.fit(c.plain(str(e)), 200)})
        return release.AFFECTED_OLD, ""


def _no_verdict(code, out, limit):
    """T-4823: what a run that never reached a verdict says, or None when it has one. A red line in the output is a red
    whatever ended the run (a runner that printed FAIL and then hung still failed). Otherwise a run its limit ended
    exits 124 (run.py's own deadline, or the timeout run_command kills it at). Exit 125 means run.py's first failure
    could not be confirmed. Interrupt, kill and termination count as external stops with or without a footer
    (130, 137, 143 or -2, -9, -15). Other signal exits require run.py's INCOMPLETE line. A test printing
    the same message alone does not establish an external stop (T-4399)."""
    from sampo import release
    out = out or ""
    if release._TEST_RED.search(out) or FAILED.search(out):
        return None
    if code == 124:
        return f"timed out after {limit} s (no verdict)"
    if code == 125:
        return "unconfirmed failure (no verdict)"
    if ended_from_outside(code, out):
        return "ended from outside (no verdict)"
    return None


SIGNAL_EXITS = (130, 137, 143)  # SIGINT, SIGKILL, SIGTERM as a shell reports them (128 + n)
SIGNAL_KILLS = (-2, -9, -15)  # the same signals as Popen reports them when the process itself was killed (T-11663)


def ended_from_outside(code, out):
    """T-6032: True when a run's outside end left it no verdict: a signal ended it (exit 130/137/143, or -2/-9/-15 as
    Popen reports a process killed by the signal itself), or another signal's 128+n / negative code with run.py's
    INCOMPLETE line. A red line in the output is still a red, whatever ended the run. One reading for the ambient runs
    and the post-merge verify (lanes._pm_ended_check). T-11663: a SIGTERM or SIGKILL reached the run as -15/-9 or 137,
    and the post-merge verify read it red and reverted the merge (T-5050)."""
    from sampo import release
    out = out or ""
    if release._TEST_RED.search(out) or FAILED.search(out):
        return False
    return code in SIGNAL_EXITS or code in SIGNAL_KILLS or ((code > 128 or code < 0) and bool(ENDED_LINE.search(out)))


def _say(p, text, keep_red=False):
    """The note for the model's next tool call (one, then gone; see note). keep_red: a note that must not replace an
    unread red one (T-4823: a no-verdict or skip note never hides a flip of the same detached run). True when written."""
    path = os.path.join(_dir(p), "note.json")
    if keep_red and _unread_red(path):
        return False
    c.write_atomic(path, json.dumps({"text": text, "ts": c.now()}))
    return True


def _unread_red(path):
    try:
        with open(path) as f:
            text = json.load(f).get("text")
    except (OSError, ValueError, AttributeError):
        return False
    return isinstance(text, str) and text.startswith(RED_NOTE)


def _skipped(p):
    """T-4823: the command whose skip note was written last, until a run starts that set again (one note per set)."""
    try:
        with open(os.path.join(_dir(p), "skipped")) as f:
            return f.read()
    except OSError:
        return None


def _forget_skip(p):
    try:
        os.unlink(os.path.join(_dir(p), "skipped"))
    except OSError:
        pass


def _last_failing(p):
    try:
        with open(os.path.join(_dir(p), "last.json")) as f:
            last = json.load(f)
    except (OSError, ValueError):
        return None, []
    # T-6300 review: last.json keeps the redacted command, which can't be run again: a secret-bearing one is not re-run,
    # and the run says so (the note), never silently. The flag says it (written by _record), not a text match: a
    # command may hold the literal [REDACTED (a pytest -k filter) and still be runnable.
    cmd = last.get("cmd")
    # A last.json without the flag (written before it existed) falls back to the redaction marker's text.
    redacted = last["redacted"] if "redacted" in last else "[REDACTED" in str(cmd)
    if last.get("exit") and cmd and redacted:
        _say(p, "Ambient tests: the last failing run's command holds a secret, so it is not run again here; run it by hand.",
             keep_red=True)  # never over an unread red flip note
    return (cmd, last.get("tests") or []) if last.get("exit") and cmd and not redacted else (None, [])


def _prev(p, same_root=False):
    """The exit of the run before this one (None: none yet)."""
    try:
        with open(os.path.join(_dir(p), "last.json")) as f:
            last = json.load(f)
        if same_root and last.get("root") != p.root:
            return None
        return last.get("exit")
    except (OSError, ValueError, AttributeError):
        return None


def _rule(p, files, code, linked, tests, act, prev=False):
    """T-3277: one ledger line per edited file, then the taken batch is done; the files ruled harmful (a linked one
    first: the note names it before the bystanders of its batch). A ledger that cannot be written never breaks the run
    (the flip note still goes out, the batch stays queued)."""
    try:
        rows = editverdict.record(p, files, _prev(p) if prev is False else prev, code, linked, act.id if act else None,
                                  tests)
        editverdict.done(p)
        return [r["file"] for r in sorted(rows, key=lambda r: not r["linked"]) if r["verdict"] == editverdict.HARMFUL]
    except Exception as e:
        c.log_event(p, "ambient_ledger_failed", data={"why": c.fit(c.plain(str(e)), 200)})
        return []


def _record(p, cmd, tests, code, output, edited=()):
    d = _dir(p)
    last = os.path.join(d, "last.json")
    prev = _prev(p)
    act = c.active_brief(c.load_briefs(p), p.lane)
    harmful = _rule(p, list(edited), code, editverdict.linked_for(p, edited, tests), len(tests), act, prev=prev) \
        if edited else []  # T-3277: ruled against the exit before this run, which last.json is about to replace
    red = c.cmd_for_log(cmd, 1 << 20)  # T-6300 review: the affected command's text on disk and in the messages is the redacted one
    c.write_atomic(last, json.dumps({"cmd": red, "redacted": c.redact_command(cmd) != cmd, "tests": tests, "exit": code,
                                     "root": p.root, "ts": c.now()}))
    cur = act.current_step() if act else None
    if code and (prev is None or not prev):
        # T-1275: the failing tests' own names, then the command; never the runner's timing or class counts
        bad = list(dict.fromkeys(m.group(1) or m.group(2) for m in FAILED.finditer(c.redact(output)[:200000])))
        head = f"Ambient tests: ✗ now fail ({', '.join(c.fit(b, 50) for b in bad[:3]) if bad else f'exit {code}'})"
        head += (f" after editing {editverdict.names(harmful)}" if harmful else "") + ": "
        text = head + c.fit(red, max(20, 220 - len(head)))
    elif not code and prev:
        # T-0994: a pass is no proof the step is done (recorded as evidence, it closed steps mid-work); when it is:
        text = "Ambient tests: ✓ affected tests pass again."
        if cur and not RED_STEP.search(cur.text):
            tail = f" When step {cur.n} is done: fm task evidence {act.id} --step {cur.n} --run \""
            text += tail + c.fit(red, max(20, 200 - len(text) - len(tail) - 2)) + "\"."
    else:
        text = None
    if text:
        _say(p, text)
    c.log_event(p, "ambient_run", task=act.id if act else None, data={"tests": len(tests), "exit": code,
                                                                       "flip": bool(text)})


def _write_pass(p, cmd, before, code):
    """T-3270: the run's verdict for the close, kept only when the working tree is the one the run began on and no edit
    landed during the run (the dirty marker: an edit then a revert leaves the tree id as it was). An edit, or a file a
    test wrote during the run, moves the tree: then the run answers for neither tree and nothing is kept."""
    if before is None or os.path.exists(os.path.join(_dir(p), "dirty")) or c.worktree_tree(p.root) != before:
        return
    c.write_atomic(os.path.join(_dir(p), "verdict.json"), json.dumps({"cmd": c.cmd_for_log(cmd, 1 << 20), "key": _key(cmd),
                                                                     "tree": before, "exit": code, "env": c.env_id(), "ts": c.now()}))


def _key(cmd):
    """T-6300 review: the verdict is keyed on the raw command's hash: two commands that differ only in a secret redact the
    same, so the redacted text can't tell their verdicts apart. The redacted text stays on disk for the report."""
    import hashlib  # T-7279: imported where it hashes, so the PostToolUse hook path never loads it at import
    return hashlib.sha256(str(cmd).encode("utf-8", "replace")).hexdigest()


def passed(p, cmd):
    """T-3270: True when the last ambient verdict for this command passed on the working tree as it is now, in this
    environment (c.env_id, as the gate cache keys on it) and no older than the gate cache's window (cli.CACHE_DAYS).
    The close then skips its own run; a red verdict, another command, another environment, a stale one or a moved tree
    reruns it. Limit: only the tree id is compared, and the ignored files are not in it, so a gitignored input's change
    is not seen."""
    from sampo import cli
    try:
        with open(os.path.join(p.dir, "ambient", "verdict.json")) as f:
            v = json.load(f)
    except (OSError, ValueError):
        return False
    if not isinstance(v, dict) or v.get("key") != _key(cmd) or v.get("exit") != 0 or not v.get("tree") \
            or v.get("env") != c.env_id():
        return False
    age = c.age_days(v.get("ts"))
    if age is None or age >= cli.CACHE_DAYS:
        return False
    return c.worktree_tree(p.root) == v["tree"]


def note(p):
    """The flip waiting for the model, once: the PreToolUse hook's note, then it's gone."""
    path = os.path.join(p.dir, "ambient", "note.json")
    try:
        with open(path) as f:
            text = json.load(f).get("text")
        os.unlink(path)
    except (OSError, ValueError):
        return None
    return text
