"""T-1065: the ledger's hash chain. Each line fm writes carries prev, the hash of the line before it (fmcore.log_event);
fm verify-ledger walks fm tidy's monthly archives and then the live file and proves no chained line was edited or
removed. The chain can't see lines cut from its tail: the head a finish receipt names is the anchor for that
(fm verify-ledger --head H)."""
import json
import os
import re

from sampo import core as c

_CHAINED = b'{"prev": "'
DEFERRED_TO_FULL = "next full gate"  # T-12039: the close_affected data mark _shape_run_stands_in writes


def linked_modules(paths):
    """T-13845: the test modules a deferral records (its close's linked test files, test_x.py -> test_x), sorted."""
    return sorted({os.path.basename(str(t)).rsplit(".", 1)[0] for t in paths or () if str(t)})


def linked_checks(paths):
    """Keep the required plugin commands identifiable even if the module list is cut."""
    paths = list(paths or ())
    mods = {m[1] for path in paths if (m := re.match(r"^(?:\./)?mods/([\w-]+)/", str(path)))}
    return {"linked": linked_modules(paths), "linked_mods": sorted(mods)}


def _needed_checks(data):
    linked = data.get("linked")
    mods = data.get("linked_mods", [])
    if (not isinstance(mods, list) or data.get("linked_mods_n", len(mods)) != len(mods)
            or any(not isinstance(m, str) or not re.fullmatch(r"[\w-]+", m) for m in mods)):
        return None
    # Older rows stored file stems only. The project's UI tests use *.test.tsx.
    if not mods and isinstance(linked, list) and any(isinstance(k, str) and k.endswith(".test") for k in linked):
        mods = ["sampo-ui"]
    # A cut list can still need both runners, but cannot establish disjoint failure names.
    if (not isinstance(linked, list) or data.get("linked_n", len(linked)) != len(linked)
            or any(not isinstance(name, str) or not name.strip() for name in linked)):
        linked = None
    return linked, set(mods), bool("linked" in data or data.get("shape") or mods)


def _passed_mods(results):
    passed = set()
    for row in results:
        match = re.fullmatch(r"(?:~/\.local/bin/)?claude plugin test (?:\./)?mods/([\w-]+)/?", row["cmd"].strip())
        if match and row["exit"] == 0:
            passed.add(match[1])
    if passed & {"sampo-ui", "foreman-ui"}:  # shipped compatibility symlink
        passed.update(("sampo-ui", "foreman-ui"))
    return passed


def _module(name):
    """T-13845: the module a failing test's id belongs to: test_x.Class.test or plugin/tests/test_x.py::Class::test -> test_x."""
    name = str(name)
    head = name.split("::")[0] if "::" in name else name.split(".")[0]
    head = os.path.basename(head)
    return head[:-3] if head.endswith(".py") else head


def _is_test_cmd(cmd):
    """T-13845: whether a gate command runs tests (the suite's runner, pytest, unittest, a plugin's test command). A
    non-test gate (fm doctor, an e2e script, a bench) that is red does not block a deferral: it tests nothing of the task."""
    cmd = str(cmd or "")
    return bool(c._is_test_run(cmd) or c._RUN_PY.search(cmd) or re.search(r"\bplugin test\b", cmd))


def _suite_args(args):
    """Return run.py options only for an actual full run. Selectors, queries and unknown flags fail closed."""
    options = {}
    words = iter(args)
    for word in words:
        if word in ("--whole", "--sandbox"):
            continue
        if word in ("-j", "--timeout", "--deadline", "--load"):
            key, value = word, next(words, "")
        elif word.startswith("-j"):
            key, value = "-j", word[2:].removeprefix("=")
        else:
            key, _, value = word.partition("=")
        if key not in ("-j", "--timeout", "--deadline", "--load") or not (
                re.fullmatch(r"[1-9][0-9]*", value) or (key == "--load" and value == "0")):
            return None
        try:
            options[key] = int(value)
        except ValueError:
            return None
    return options


def _admission_words(cmd):
    """Recognize literal launch wrappers only. Never expand, run or give proof credit to a shell command."""
    import shlex
    for _ in range(4):
        if "\n" in cmd or "\r" in cmd:
            return []
        try:
            words = shlex.split(cmd)
        except ValueError:
            return []
        i = 0
        while i < len(words):
            word = words[i]
            if re.match(r"[a-zA-Z_]\w*=", word) or word == "exec":
                i += 1
            elif os.path.basename(word) == "env":
                i += 1
                # Consume option arguments as data even when they resemble the
                # runner. This parser controls load admission only.
                while i < len(words):
                    option = words[i]
                    if option in ("-u", "--unset", "-C", "--chdir"):
                        if i + 1 == len(words):
                            return []
                        i += 2
                    elif option in ("-i", "--ignore-environment") or option.startswith(("-u", "-C", "--unset=", "--chdir=")):
                        i += 1
                    else:
                        if option == "--":
                            i += 1
                        break
            else:
                break
        if i == len(words):
            return []
        exe = os.path.basename(words[i])
        if exe in ("sh", "bash", "dash", "zsh") and words[i+1:i+2] in (["-c"], ["-lc"]) and len(words) == i + 3:
            cmd = words[i+2]
            continue
        if re.fullmatch(r"python[\d.]*", exe):
            i += 1
            while i < len(words) and re.fullmatch(r"-[uBIEsSPOqbv]+", words[i]):
                i += 1
            if i < len(words) and words[i] == "--":
                i += 1
        return words[i:]
    return []


def _suite_options(cmd, *, admission=False):
    """Admission also covers explicit interpreters, absolute checkouts and environment-prefixed launches.
    Proof only credits the repository-relative runner without a cache or other environment prefix."""
    if not isinstance(cmd, str) or "\n" in cmd or "\r" in cmd:
        return None
    if admission:
        words = _admission_words(cmd)
    else:
        words = cmd.split()
        if words and words[0] in ("python", "python3"):
            words = words[1:]
    if not words or not (re.fullmatch(r"(?:\./)?(?:plugin/)?tests/run\.py", words[0])
                         or admission and ("/" + os.path.normpath(words[0])).endswith("/plugin/tests/run.py")):
        return None
    return _suite_args(words[1:])


def _full_suite(cmd, *, admission=False):
    return _suite_options(cmd, admission=admission) is not None


def _complete_results(d):
    """A truncated result set or an affected-only train says nothing about omitted tests."""
    rows = d.get("results")
    if (not isinstance(rows, list) or not rows or d.get("results_n", len(rows)) != len(rows)
            or d.get("skip_tests") or d.get("skip_tests_n")):
        return []
    for row in rows:
        if (not isinstance(row, dict) or type(row.get("exit")) is not int or not isinstance(row.get("cmd"), str)
                or not row["cmd"].strip() or "affected" in row or row.get("unstable") or row.get("skipped")):
            return []
        if c._RUN_PY.search(row["cmd"]) and not _full_suite(row["cmd"]):
            return []
    return rows


def _red_covers(d, linked):
    """T-13845: whether a red full run covers a deferral that recorded its linked modules. The run must be the whole
    suite, not skip any red-first tests, and every test command must have passed or failed only in classes outside those
    modules, with its failing names complete. A test command that failed with no names (a crash, a timeout, a cut list)
    covers nothing; a red non-test gate does not block."""
    if not linked or d.get("skip_tests"):
        return False
    tests = [r for r in d.get("results") or [] if isinstance(r, dict) and _is_test_cmd(r.get("cmd"))]
    if not any(_full_suite(r.get("cmd")) for r in tests):
        return False
    for r in tests:
        if not r.get("exit"):
            continue
        names = r.get("failing") or []
        if (r["exit"] != 1 or not isinstance(names, list) or not names or r.get("failing_n") != len(names)
                or any(not isinstance(name, str) or not name.strip() for name in names)):
            return False
        if any(_module(n) in linked for n in names):
            return False
    return True


LINKED_PASS = "linked_suite_pass"
COVERAGE_EVENTS = ("check_run", "close_affected", LINKED_PASS)


def _deferral_id(event):
    # The chain predecessor changes even when the same close retries in the same second.
    prev = event.get("prev")
    tid = event.get("task")
    if (isinstance(prev, str) and re.fullmatch(r"[0-9a-f]{16}", prev) and isinstance(tid, str)
            and re.fullmatch(r"T-[0-9]+", tid)):
        return tid + "/" + prev


def _complete_probe(rec):
    return (isinstance(rec, dict) and rec.get("origin") == "verify" and rec.get("ok") is True
            and rec.get("whole") is True and isinstance(rec.get("run_id"), str)
            and re.fullmatch("[0-9a-f]{16}", rec["run_id"])
            and all(type(rec.get(k)) is int and rec[k] > 0 for k in ("ran", "classes"))
            and all(type(rec.get(k)) is int and rec[k] == 0 for k in
                    ("cached", "joined", "n_not_run", "n_failed", "n_admission_stop")))


def _closed_here(p, tid):
    """A retained worktree is not evidence that its change is missing.
    Require the configured integration gate both before and after the probe.
    Worktree removal still has its separate default-branch safety check."""
    try:
        b = c.find_brief(p, tid)
        if not b or b.status != "done":
            return False
        path = b.meta.get("lane")
        if not path:
            return True
        from sampo import lanes, train
        return (not p.lane and b.meta.get("verified") == "strong" and not b.meta.get("unproven")
                and not b.meta.get("lead_claim") and not b.meta.get("changes_asked")
                and isinstance(path, str) and os.path.isdir(path)
                and os.path.isfile(os.path.join(p.dir, "run.integration-branch"))
                and not train._commit_pending(b) and not lanes.landing_wait(p, b)
                and c._git(path, "status", "--porcelain", "-uall", timeout=15, fail=None, fresh=True) == "")
    except (OSError, ValueError, c.CorruptState, c.PolicyError):
        return False


def linked_snapshot(p, root, sha):
    """Freeze only existing obligations for completed work on a clean integration revision."""
    pending = {}
    for event in _window(p):
        update_deferrals(pending, event)
    keys = [key for tid, (needed, key) in pending.items() if needed and key and _closed_here(p, tid)]
    if keys and c._git_head(root) == sha:
        tree = c.full_sha(c._git(root, "rev-parse", "--verify", f"{sha}^{{tree}}").strip())
        if tree and tree == c.worktree_tree(root):
            return dict(sha=sha, tree=tree, env=c.env_id(), deferrals=keys)


def record_linked_pass(p, root, snap, rec, checks):
    """A fresh isolated probe covers linked tests only. It grants no project gate, approval or merge."""
    if (not snap or not _complete_probe(rec) or c.env_id() != snap["env"]
            or c.worktree_tree(root) != snap["tree"] or c._git_head(root) != snap["sha"]):
        return
    keys = [key for key in snap["deferrals"] if _closed_here(p, key.partition("/")[0])]
    run = {k: rec[k] for k in ("origin", "ok", "whole", "run_id", "ran", "classes", "cached", "joined",
                               "n_not_run", "n_failed", "n_admission_stop")}
    results = [{"cmd": cmd, "exit": 0} for cmd in checks]
    for i in range(0, len(keys), 100):
        c.log_event(p, LINKED_PASS, data=dict(snap, deferrals=keys[i:i + 100], probe=run, results=results))



def update_deferrals(pending, event):
    """Observe one ledger event. Return the tasks this check covered, or None for a non-check."""
    kind = event.get("event")
    data = event.get("data")
    if not isinstance(data, dict):
        return [] if kind == "check_run" else None
    if kind == "close_affected" and data.get("deferred") == DEFERRED_TO_FULL:
        if isinstance(event.get("task"), str):
            pending[event["task"]] = _needed_checks(data), _deferral_id(event)
    selected = None
    if kind == LINKED_PASS:
        keys = data.get("deferrals")
        if (not pending or not _complete_probe(data.get("probe")) or not c.full_sha(data.get("sha"))
                or not c.full_sha(data.get("tree")) or not isinstance(keys, list)
                or data.get("deferrals_n", len(keys)) != len(keys) or not all(isinstance(k, str) for k in keys)):
            return None
        selected = set(keys)
    elif kind != "check_run":
        return None
    results = _complete_results(data) if pending else []
    if selected is not None and (not results or not _full_suite(results[0]["cmd"]) or any(r["exit"] for r in results)):
        return None
    if not results:
        return []
    green = not any(r["exit"] for r in results)
    full = any(_full_suite(r["cmd"]) for r in results)
    passed = _passed_mods(results)
    hit = []
    for task, (needed, key) in pending.items():
        if needed is None or (selected is not None and key not in selected):
            continue
        linked, mods, suite = needed
        if (suite and not full) or not mods.issubset(passed):
            continue
        if green or _red_covers(data, linked):
            hit.append(task)
    for task in hit:
        del pending[task]
    return hit if selected is None else None


def _walk(events):
    """Pending closes and the ones covered by the last check_run in ledger order."""
    pending, covered = {}, []
    for event in events:
        hit = update_deferrals(pending, event)
        if hit is not None:
            covered = hit
    return list(pending), covered


def covered_by_full(events):
    """T-12202: the tasks whose linked tests a close deferred to the next full gate (close_affected, deferred =
    'next full gate') that the last full run in `events` (oldest first, check_run) covers: a green run covers those with all required runners
    pending before it, a red full run covers those whose recorded linked modules none of its failures name (T-13845).
    [] when the last run covers none or none was deferred to it."""
    return _walk(events)[1]


DEFERRED_WINDOW = 50000  # T-12202: a deferral can sit far back before the green full run that covers it


def covers_line(tasks):
    """T-12202: the line a green full gate prints for the closes it covers (check report and close reader share it)."""
    return f"✓ covers the linked tests deferred to the next full gate by {c.joinmore([c.plain(str(t)) for t in tasks], 10)}"


def _window(p):
    return c.ledger_tail(p, DEFERRED_WINDOW, kinds=COVERAGE_EVENTS)


def covers_notes(p):
    """T-12202: the check report's lines for a green full run: the closes it covers, [] when it covers none."""
    covered = covered_by_full(_window(p))
    return [covers_line(covered)] if covered else []


def pending_line(p, task):
    """T-12202: the close-time line for a task whose linked tests wait for the next full gate, or '' when none does."""
    if not pending_for(_window(p), task):
        return ""
    return (f"{c.plain(str(task))}: its linked tests are deferred to the next full gate; a fresh green full sampo check "
            "or train covers them (green, or red without its modules failing), and only then is the close covered")


def pending_for(events, task):
    """T-12202: True when `task`'s linked tests a close deferred to the next full gate and no green full run has
    covered them yet (the close-time reader of the same mark)."""
    return task in _walk(events)[0]


def _prev_ok(body, prev):
    """T-14400: (ok, short) for a chained line's bytes after `{"prev": "`. A whole prev string (a closing quote in the
    bytes) must equal the expected hash. A cut one must be a prefix of it; short is True when fewer than 16 characters
    were kept, the cut that is damage only through an accept pinned to a head the chain keeps."""
    text = body.decode("ascii", "replace")
    close = text.find('"')
    if close >= 0:
        return text[:close] == prev, False
    return len(text) <= len(prev) and prev.startswith(text), len(text) < len(prev)


def _short_why(before, head):
    """The damage reason of a cut prev shorter than 16 characters: it reads as an edit until accepted against the line
    before it (`head`, its hash: the remedy names it)."""
    return (f"doesn't follow {before}: a cut prev shorter than 16 characters reads as an edit unless it is accepted "
            f"against the line before it. First compare with an independent receipt "
            f"(fm verify-ledger --accept-damage --head {head})")


def _torn_chain(unpinned, prev):
    """T-14400: the cut before a torn line (its prev is the cut's hash, in part) is pinned by nothing: it leaves `unpinned`
    and is marked a torn chain, unproven until accepted against the head of the line before it. True when one was."""
    cut = unpinned.pop(prev, None)
    if cut is None:
        return False
    cut["torn_chain"] = True
    return True


def chain(p, anchor=None):
    """The ledger's chain: head (the hash the next line will carry; None when broken), chained/lines counts, start (where the chain
    begins: lines before it predate it), gaps (unchained lines after the start: an older Sampo wrote them; the line
    before each is unproven), broken (the first break, else None) and, given an anchor, whether a line hashes to it."""
    r = {"head": None, "chained": 0, "lines": 0, "start": None, "gaps": [], "broken": None, "damaged": []}
    prev, prev_at, found, pending, damage = c.ledger_hash(b""), "the start of the ledger", False, {}, None
    unpinned = {}  # T-2664: each cut-short line no later line has chained to yet, by its own hash (the next line's prev)
    unchained = None  # T-14400: the newest unchained line after the start that no later whole line has chained to yet
    gap_doubts = []  # T-14400 (adversary): an unchained line followed by another unchained line; pinned by nothing, unproven
    acked_short = []  # T-14400: short cuts an ack covered; proven clean only by a trusted head equal to the line before each
    # The writer emits UTF-8 and a fixed length link. Avoid decoding the full payload
    # once for the link and again for JSON. Legacy unchained rows keep encoding detection.
    decode = json.JSONDecoder().decode
    link = slice(len(_CHAINED), len(_CHAINED) + 17)
    for path in c.ledger_files(p, strict=True):
        name = os.path.relpath(path, p.dir)
        try:
            f = open(path, "rb")
        except FileNotFoundError:
            if name != "ledger.jsonl":
                raise  # an archive disappeared between listing and verification
            continue
        with f:
            for n, raw in enumerate(f, 1):
                raw, at = raw.rstrip(b"\n"), f"{name}:{n}"
                r["lines"] += 1
                torn_pred = False  # T-14400: this line's prev is torn and the cut before it can never be pinned by a whole line
                # T-14400 (adversary): a damaged line whose prev names an unchained line relies on bytes nothing has proven:
                # a doubt, unproven until anchored on that line's hash (taken before a whole line clears the gap)
                gap_prev = bool(unchained and unchained["hash"] == prev)
                chained = raw.startswith(_CHAINED)
                if r["start"] and raw.endswith(b"\0"):  # T-1456: an unclean shutdown zero-filled the unflushed tail
                    short = False
                    if chained:  # T-14400: its prev, as far as the bytes before the zeroing read; unreadable is an edit
                        ok, short = _prev_ok(raw[link].split(b"\0", 1)[0], prev)
                        if not ok:
                            r["broken"] = f"{at} doesn't follow {prev_at}: one of them was edited, or lines between " \
                                          f"them were removed"
                            return r
                        if not short:  # T-14400: a short zeroed line proves nothing about the line before it: no pin
                            unpinned.pop(prev, None)
                        else:
                            torn_pred = _torn_chain(unpinned, prev)
                        if unchained and unchained["hash"] == prev:
                            unchained = None
                    # keyed by the line before it too: the same number of zero bytes always hashes the same
                    key = f"{prev}:{c.ledger_hash(raw)}"
                    zeros = len(raw) - len(raw.rstrip(b"\0"))
                    why = f"ends in {zeros} zero bytes: an unclean shutdown lost the events written just before it"
                    damage = pending[key] = {"at": at, "bytes": zeros, "what": f"{zeros} zero bytes", "key": key,
                                             "before": prev, "short": short, "hash": c.ledger_hash(raw),
                                             "index": r["lines"], "why": _short_why(prev_at, prev) if short else why,
                                             "torn_chain": torn_pred or gap_prev}
                    r["damaged"].append(damage)
                    found = found or c.ledger_hash(raw) == anchor
                    prev, prev_at = c.ledger_hash(raw), at
                    continue
                if chained:
                    r["start"] = r["start"] or at
                    # T-14400: a whole prev must equal the expected hash at any line length; a cut one must be a prefix of
                    # it, and one shorter than 16 characters is damage only through an accept pinned to a head (see _prev_ok)
                    body = raw[link]
                    ok, short = _prev_ok(body, prev)
                    if not ok:
                        r["broken"] = f"{at} doesn't follow {prev_at}: one of them was edited, or lines between " \
                                      f"them were removed"
                        return r
                    if b'"' in body:  # a whole prev: its bytes name the line before, so that line is pinned if it is the one
                        r["chained"] += 1
                        unpinned.pop(prev, None)  # T-14400: only the line right after a damaged one pins it
                        if unchained and unchained["hash"] == prev:
                            unchained = None
                    elif len(body) >= len(prev):  # T-14400 (adversary): the whole hash with no quote names its line as fully
                        unpinned.pop(prev, None)
                        if unchained and unchained["hash"] == prev:
                            unchained = None
                    else:  # a cut prev names the line before it only in part: it pins nothing, so that cut is a torn chain
                        torn_pred = _torn_chain(unpinned, prev)
                elif r["start"]:
                    # T-14400: an unchained line after the start (an unlocked write) is pinned only by the whole line that
                    # follows it, whose prev names its bytes; a replaced chained line cannot be, since that line's prev names
                    # the original's. Unchained lines in a run are reported as gaps, each unproven; the newest one is broken.
                    r["gaps"].append(at)
                    if unchained:  # the line before this one stays unchained: no whole line pinned it
                        gap_doubts.append(unchained)
                    unchained = {"at": at, "hash": c.ledger_hash(raw)}
                if r["start"]:
                    try:
                        e = decode(raw.decode("utf-8", "surrogatepass")) if chained else json.loads(raw)
                    except ValueError:
                        if not chained:
                            r["broken"] = f"{at} is not a whole JSON line: cut short or corrupted"
                            return r
                        # T-2664: a chained line a crash cut short as it was written; once a later line chains to
                        # these bytes they are what was written, not an edit: damage to accept, like a zeroed line
                        key = f"{prev}:{c.ledger_hash(raw)}"
                        why = f"was cut short at {len(raw)} bytes by an unclean shutdown; the next line chains " \
                              "to those bytes, so the rest of that event was lost, not edited"
                        damage = pending[key] = {
                            "at": at, "bytes": 0, "what": f"cut short at {len(raw)} bytes", "key": key, "before": prev,
                            "short": short, "hash": c.ledger_hash(raw), "index": r["lines"],
                            "why": _short_why(prev_at, prev) if short else why, "torn_chain": torn_pred or gap_prev}
                        unpinned[c.ledger_hash(raw)] = damage  # every cut stays unpinned until its own next line chains to it
                        r["damaged"].append(damage)
                        found = found or c.ledger_hash(raw) == anchor
                        prev, prev_at = c.ledger_hash(raw), at
                        continue
                    # the first write after a crash names the line before the damage: lines removed there show
                    if damage and isinstance(e, dict) and e.get("after_damage") not in (None, damage["before"]):
                        r["broken"] = f"{at} names a different line before the damage at {damage['at']}: lines " \
                                      f"before it were edited or removed"
                        return r
                    damage = None
                    if chained and isinstance(e, dict) and e.get("event") == DAMAGE_ACK:  # never trust an unchained gap
                        data = e.get("data") if isinstance(e.get("data"), dict) else {}
                        keys = data.get("keys")
                        for k in keys if isinstance(keys, list) else ():
                            if isinstance(k, str) and k in pending:
                                # T-14400: the ack's own head is advisory; a short cut it covers is unproven until a
                                # trusted head equal to the line before it is given
                                d = pending.pop(k)
                                d["accepted"] = True
                                if d.get("short"):
                                    acked_short.append(d)
                prev, prev_at = c.ledger_hash(raw), at
                found = found or prev == anchor
    if anchor:
        r["anchor"] = {"head": anchor, "found": found}
    # T-14400: the newest line unchained and nothing chained to it is a doubt, unproven until anchored on its own hash
    # (a write after it pins it, where a write can chain; a log with no lock never can, so it is never a clean OK)
    plain = [d for d in unpinned.values() if not d.get("torn_chain")]
    if plain:  # the newest line: nothing pins its bytes, so a cut and an edit look the same
        d = min(plain, key=lambda x: x["index"])  # the earliest one that nothing pinned
        r["broken"] = f"{d['at']} {d['why']}" if d["short"] else \
            f"{d['at']} is not a whole JSON line: cut short or corrupted"
        return r
    plain_pending = [d for d in pending.values() if not d.get("torn_chain")]
    if plain_pending:
        d = plain_pending[0]
        r["broken"] = f"{d['at']} {d['why']}" + ("" if d["short"] else
                                                 " (fm verify-ledger --accept-damage records it once you've checked)")
        r["damage_only"] = True
        return r
    if pending:  # T-14400: a torn chain's cuts are damage to accept, and unproven until then (below), never broken
        r["damage_only"] = True
    # T-14400: an acked short cut is clean only against a trusted head equal to the hash of the line before it; a torn
    # chain's cut is clean only once accepted and against the head of the line before it
    torn = [d for d in r["damaged"] if d.get("torn_chain") and (not d.get("accepted") or d["before"] != anchor)]
    unproven = list({id(d): d for d in [*(d for d in acked_short if d["before"] != anchor), *torn]}.values())
    named = [{"at": d["at"], "before": d["before"], "what": d["what"], "accepted": bool(d.get("accepted"))}
             for d in unproven]
    # an unchained line followed by another unchained line is proven only by a head equal to its own hash
    trailing = [unchained] if unchained else []
    named += [{"at": g["at"], "before": g["hash"], "what": "unchained after the chain's start, no whole line pins it",
               "accepted": True} for g in [*gap_doubts, *trailing] if g["hash"] != anchor]
    if named:
        r["unproven"] = named
    r["head"] = prev
    return r


DAMAGE_ACK = c.DAMAGE_ACK


def accept_damage(p, anchor=None, reason=None):
    """Record a reason and the exact hashes of confirmed crash damage. A note cannot replace the receipt check."""
    r = chain(p, anchor)
    if not r.get("damage_only") or (anchor and not r["anchor"]["found"]):
        return []
    new = [d for d in r["damaged"] if not d.get("accepted")]
    # T-14400: a cut prev shorter than 16 characters, or a cut in a torn chain, is accepted only against the line before it,
    # as the head; the others stay for their own accept
    new = [d for d in new if not ((d.get("short") or d.get("torn_chain")) and d["before"] != anchor)]
    note = c.cmd_for_log(reason or "", 240).strip() or "Explicit acknowledgment of the listed torn or zeroed records"
    n = c.LEDGER_LIST_CAP  # T-3403: log_event cuts longer lists, so ack in chunks it keeps whole
    for i in range(0, len(new), n):
        c.log_event(p, DAMAGE_ACK, data={"keys": [d["key"] for d in new[i:i + n]], "head": anchor,
                                         "lines": [f"{d['at']} ({d['what']})" for d in new[i:i + n]], "reason": note})
    return new


def receipt(p):
    """The finish receipt's line (T-1065)."""
    r = chain(p)
    if r["broken"]:
        return f"Ledger: chain broken at {r['broken']} (fm verify-ledger)"
    if r.get("unproven"):  # T-14400: a WARN with its remedy, not a red: the receipt still names the head
        return f"Ledger: head {r['head']} (unproven cut(s) at " + ", ".join(
            u["at"] for u in r["unproven"]) + ". Check each against an independent receipt with fm verify-ledger --head <before>)"
    n = sum(1 for d in r["damaged"] if d.get("accepted"))
    return f"Ledger: head {r['head']} ({r['chained']} chained line{'' if r['chained'] == 1 else 's'}" + \
        (f"; {n} crash-damaged line{'' if n == 1 else 's'} accepted" if n else "") + ")"


def cmd_verify_ledger(args):
    from sampo import cli
    p = cli.resolve(args)
    accepting, reason = getattr(args, "accept_damage", False), getattr(args, "reason", None)
    if reason is not None and (not accepting or not c.plain(reason).strip()):
        why = "Use --reason with --accept-damage and a nonempty explanation."
        cli.out(args, {"head": None, "error": why}, why)
        return 2
    try:
        accepted = accept_damage(p, getattr(args, "head", None), reason) if accepting else []
        r = chain(p, getattr(args, "head", None))
        if accepted:
            confirmed = {d["key"] for d in r["damaged"] if d.get("accepted")}
            if any(d["key"] not in confirmed for d in accepted):
                raise OSError("acknowledgment missing from verified chain")
    except (OSError, c.LockTimeout) as exc:
        why = f"Ledger verification failed ({type(exc).__name__}). Check the ledger and archives before retrying."
        cli.out(args, {"head": None, "broken": why}, why)
        return 1
    lost = r.get("anchor") and not r["anchor"]["found"]
    if r["broken"]:
        text = f"Ledger broken: {r['broken']}."
    elif lost:
        text = f"Ledger broken: no line hashes to the head {args.head}: it and the lines after it were removed or " \
               f"rewritten."
    elif not r["chained"]:
        text = f"Ledger: no chained lines yet ({r['lines']} lines predate the chain)."
    elif r.get("unproven"):  # T-14400: exit 3, a named WARN with the remedy, never a clean OK
        text = f"Ledger unproven: {len(r['unproven'])} cut(s) are not proven clean: " + "; ".join(
            f"{u['at']} ({u['what']}): " + (f"fm verify-ledger --head {u['before']} proves it" if u["accepted"] else
                                            f"fm verify-ledger --accept-damage --head {u['before']} accepts it")
            for u in r["unproven"])
        text += ("\nUse a head from an independent receipt saved before the damage. "
                 "The hashes shown here come from the current ledger.")
    else:
        text = f"Ledger OK: head {r['head']}, {r['chained']} chained lines from {r['start']}" + (
            f" (the {r['lines'] - r['chained'] - len(r['gaps'])} lines before it predate the chain)"
            if r["lines"] > r["chained"] + len(r["gaps"]) else "") + "; an edit to the last line shows only with " \
                                                                       "--head (a finish receipt's)."
    if accepted:
        text = "Crash damage accepted: " + ", ".join(f"{d['at']} ({d['what']})" for d in accepted) + \
               "\n" + text
    elif getattr(args, "accept_damage", False) and r["broken"]:
        text += "\nNothing accepted: --accept-damage covers only lines an unclean shutdown zeroed or cut short " \
                "that a later line chains to."
    recorded = [d for d in r["damaged"] if d.get("accepted")]
    if recorded and not r["broken"]:
        text += "\nRecorded damage acknowledgments include " + c.joinmore(
            (f"{d['at']} ({d['what']})" for d in recorded), 10)
    if r["gaps"] and not r["broken"]:
        text += f"\n{len(r['gaps'])} unchained line(s) after the start (an older Sampo wrote them; the line before " \
                f"each is unproven): " + ", ".join(r["gaps"][:10])
    cli.out(args, r, text)
    if r["broken"] or lost:
        return 1
    return 3 if r.get("unproven") else 0  # T-14400: 3 is unproven, named with its remedy; 1 stays broken


def cmd_outbound(args):
    """T-1086: fm outbound [ID]: the requests a task's sessions made to the outside (hosts, queries, MCP tools), counted."""
    import collections
    from sampo import cli
    p = cli.resolve(args)
    act = c.active_brief(c.load_briefs(p), p.lane)
    tid = args.id or (act.id if act else None)
    if not tid:
        raise cli.UsageError("fm outbound needs a task id (no task is focused)")
    n = collections.Counter((e["data"].get("tool"), e["data"].get("target")) for e in c.ledger_events(p, ["outbound"])
                            if e.get("task") == tid)
    rows = [{"tool": t, "target": g, "count": k} for (t, g), k in n.most_common()]
    text = f"{tid}: " + (f"{sum(n.values())} outbound request(s)\n" + "\n".join(
        f"  {r['count']:>3}  {r['tool']}  {r['target']}" for r in rows) if rows else "no outbound requests logged")
    return cli.out(args, {"id": tid, "outbound": rows}, text)
