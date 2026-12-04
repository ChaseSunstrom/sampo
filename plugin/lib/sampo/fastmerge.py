"""T-10590: sampo lane merge --now IDS --why REASON, the quick land for a stuck pipeline.

2026-12-03: three classes red on trunk made every train blame and cull every lane. The train's whole bill (hook bench, extras
wall, prefix bisection, a gate per lane) was paid to find nothing. This lands the chosen accepted lanes in minutes instead.

Kept: the force-merge grant (the user's standing core yes), the pause, each lane's holds (land_holds without the hook
timing: review, private terms, guard replay, self-change rows), merge conflicts, a compile smoke after each merge.
Left out: the hook bench, the extras wall, the criteria stage, prefix bisection.
Judged: only the test classes lanes can break together (T-10700: _interaction: what two lanes reach, a file two lanes change,
each lane's own tests, a lane's tests trunk's drift reaches, the repo-shape modules; the wide union only when a lane's reach is
unknown), run on trunk's tip and on the merged tree at once. A class red
on both sides is forgiven (trunk's, not the merge's). A class the merge newly turns red is refused: a parallel probe of each
lane alone on trunk's tip names the lane that turns it red; the others land. Red with no lane to name, or a red no line
names, or a timeout: nothing lands on a guess (fail closed).
Written: a `fast_merge` ledger event with the reason, before the fast-forward. The post-merge verify runs behind, as for any
merge; a red it finds files an urgent trunk-red fix (capture_red), so the bypass is never a silent one."""
import collections
import concurrent.futures
import contextlib
import os
import shlex
import shutil
import time

from sampo import core as c

GRANT = "force-merge"  # the consent word: a standing core yes, or this key in a brief's allow, grants it
LOCK_WAIT_S = 120.0  # how long a running train or close holds this off before it is refused
ROUNDS = 3  # verify rounds: a blamed lane leaves, the rest are judged again, at most this many times
UNNAMED = "(a red no line names)"
TIMED_OUT = "(timed out)"
PROBES = 4  # alone-probes at once


def _g():
    """The git runner every land path shares (lanes._git), read late: lanes imports this module."""
    from sampo.lanes import _git
    return _git


@contextlib.contextmanager
def _tree(main, at):
    """A scratch worktree of `main`'s repo at commit `at`, removed (and its scratch lock released) when the block ends."""
    git = _g()
    wt = c.scratch_tree("sampo-fast-", main)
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
    return git(wt, "rev-parse", "HEAD").stdout.strip()


@contextlib.contextmanager
def _built(p, main, base, items):
    """Merge `items` [(brief, tip)] one by one into a scratch tree at `base`, a compile smoke after each: yields (tree,
    [(brief, tip, merge sha)] that stayed in, {id: why} of those left out). A conflict, a refused merge or a merge that
    does not compile leaves that lane out and the tree as it was."""
    from sampo import train
    git = _g()
    with _tree(main, base) as wt:
        kept, left, log = [], {}, []
        for b, tip in items:
            before = _head(git, wt)
            sha = train._merge_in(wt, b, tip, log, kept={}, moved={}, p=p)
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
    return c.run_command(wt, full, c.load_scaled(1200), run_id=c.new_run_id(cmd), origin="land", priority=True)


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
    return c.run_command(wt, full, c.load_scaled(1200), run_id=c.new_run_id(cmd), origin="probe", priority=True)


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


def _judge(got):
    """(kind, classes, said): 'green' (exit 0, or 5 for no tests), 'timeout' (124: it proves nothing), 'red' with the
    classes the output names, or 'unnamed' for a red no line names; `said` is the end of an unnamed or timed-out run's
    output with its exit code, so a refusal can say why."""
    from sampo import train
    code, out = got
    if code in (0, 5):
        return "green", set(), ""
    if code == 124:
        return "timeout", set(), _tail(out)
    names = set(train._failed(out))
    return ("red", names, "") if names else ("unnamed", set(), f"exit {code}: {_tail(out)}")


def _no_verdict(j):
    return j[0] in ("unnamed", "timeout")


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
    got = _judge(_run_trunk(twt, template, paths))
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
        j = _judge(_run(wt, template, own))
        mine = verdict(j, trunk)[0]
        return (mine & new if mine - {UNNAMED, TIMED_OUT} else mine), j[2]


def _blame(p, main, base, kept, template, tests, trunk, new):
    """{id: why} for the lanes whose own merge, alone on trunk's tip, turns a class of `new` red; the probes run at once.
    An unnamed or timed-out red says how its run ended."""
    def one(item):
        b, tip, _ = item
        return b.id, _alone(p, main, base, b, tip, template, tests, trunk, new)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(PROBES, len(kept)))) as ex:
        rows = list(ex.map(one, kept))
    return {i: ("its merge newly turns " + c.joinmore(sorted(cls), 6) + " red, which trunk's tip does not fail "
                "(the lane alone on trunk's tip, in a parallel probe)" + (f"; its run ended {said}" if said else ""))
            for i, (cls, said) in rows if cls}


def _grant(p, briefs):
    """True when the force-merge grant stands: the user's standing core yes, or `force-merge` on every named brief's allow."""
    meta = c.read_meta(p)
    if c.consent_standing(meta) & {"core", GRANT}:
        return True
    return bool(briefs) and all(GRANT in c.consent_allow(b) for b in briefs)


def _resolve(p, main, base, ids):
    """([(brief, tip)] able to merge, {id: why} refused before any hold): a spike, a lane without its branch, a lane
    already on trunk."""
    from sampo import cli
    from sampo.lanes import _ref_ok
    git = _g()
    ok, refused = [], {}
    for tid in ids:
        b = cli.need_brief(p, tid)
        br = b.meta.get("lane_branch") or f"foreman/{b.id}"
        if b.meta.get("lane_spike"):
            refused[b.id] = "a spike is never merged"
        elif not _ref_ok(main, br):
            refused[b.id] = f"no branch {br}"
        else:
            tip = git(main, "rev-parse", "--verify", f"{br}^{{commit}}").stdout.strip()
            if not tip:
                refused[b.id] = f"branch {br} does not resolve to a commit"
            elif git(main, "merge-base", "--is-ancestor", tip, base).returncode == 0:
                refused[b.id] = "its tip is already on trunk"
            else:
                ok.append((b, tip))
    return ok, refused


def _holds(p, main, items):
    """land_holds for each (brief, tip), up to train.hold_jobs() at once, without the hook timing (no bench here): the
    reasons in order ('' when none)."""
    from sampo import lanes, train

    def one(bt):
        return lanes.land_holds(p, bt[0], main, bt[1], timing=False)
    if len(items) < 2 or train.hold_jobs() == 1:
        return [one(bt) for bt in items]
    with concurrent.futures.ThreadPoolExecutor(max_workers=train.hold_jobs()) as ex:
        return list(ex.map(one, items))


def merge_now(p, ids, why, main=None):
    """Land the accepted lanes `ids` on trunk now: {"merged": [ids], "refused": {id: reason}, "forgiven": [classes]}.
    A PolicyError (nothing landed) when there is no reason, the grant or an affected command, the project is paused, a
    train holds the lock, or the fast-forward is refused. Lanes refused one by one are in `refused`; the rest land."""
    from sampo import cli, lanes, train
    t0 = time.monotonic()
    why = (why or "").strip()
    if not why:
        raise c.PolicyError("sampo lane merge --now needs --why REASON: the ledger keeps why the pipeline was bypassed")
    ids = list(dict.fromkeys(i for i in ids if i))
    if not ids:
        raise cli.UsageError("sampo lane merge --now IDS --why REASON: name the lanes to land")
    main = main or p.root
    if stop := train.paused_stop(p):
        raise c.PolicyError(stop)
    template = c.read_meta(p).get("affected") or ""
    if not template:
        raise c.PolicyError("no affected command configured (sampo check affected '<cmd with {tests}>'): the quick land "
                            "judges only the touched classes, so it has no way to run them")
    briefs = [cli.need_brief(p, i) for i in ids]
    if not _grant(p, briefs):
        raise c.PolicyError("sampo lane merge --now bypasses the train's gates and needs the force-merge grant: the user's "
                            "standing core yes (sampo standing), and none is recorded; nothing was merged")
    with contextlib.ExitStack() as st:
        try:
            st.enter_context(lanes.train_lock(p, timeout=LOCK_WAIT_S))
        except c.LockTimeout:
            raise c.PolicyError(f"a train or a close holds the trunk lock after {LOCK_WAIT_S:.0f} s: let it end (or stop "
                                "it), then run this again; nothing was merged") from None
        return _land(p, main, ids, why, template, t0, _g())


def _land(p, main, ids, why, template, t0, git):
    from sampo import cli, lanes, train
    branch = git(main, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip()
    base = _head(git, main)
    if not branch or not base:
        raise c.PolicyError(f"{main} is on no branch: check one out for the quick land to fast-forward")
    pre_tree = c.worktree_tree(main)
    items, refused = _resolve(p, main, base, ids)
    live = []
    for (b, tip), hold in zip(items, _holds(p, main, items)):
        if hold:
            refused[b.id] = str(hold)
        else:
            live.append((b, tip))
    final, forgiven, tip, sizes = [], set(), base, {}
    if live:
        final, forgiven, tip = _judged(p, main, base, live, template, refused, sizes)
    secs = round(time.monotonic() - t0, 1)
    merged = [b.id for b, _, _ in final]
    data = {"why": c.fit(c.redact(why), 300), "merged": merged, "refused": {i: c.fit(w, 200) for i, w in refused.items()},
            "forgiven": sorted(forgiven)[:20], "base": base, "tip": tip if merged else base, "secs": secs}
    if sizes:  # T-10700: how far the merge's tests were narrowed, so the next merge's ledger line measures the speedup
        data["judged"] = sizes
    c.log_event(p, "fast_merge", data=data)  # before the fast-forward: a bypass always leaves its record
    if not merged:
        return {"merged": [], "refused": refused, "forgiven": sorted(forgiven), "judged": sizes}
    for b, _, _ in final:
        def done(x, b=b):
            for k in ("base", "base_tree", "paused_tree"):
                x.meta.pop(k, None)
            x.meta.update({"base": base}, **({"base_tree": pre_tree} if pre_tree else {}))
            x.append_log(f"merged {b.meta.get('lane_branch') or 'foreman/' + b.id} by the quick land (sampo lane merge --now): "
                         f"{c.fit(c.redact(why), 200)}")
            x.meta.update(lane_stop=f"merged {c.now()}")
        cli.mutate(p, b.id, done, "lane_merge", {"train": merged, "fast": True})
    ff, note = train._fast_forward(main, tip)
    if ff.returncode:
        for b, _, _ in final:
            cli.mutate(p, b.id, lambda x: x.meta.update(lane_stop=f"refused {c.now()}: the quick land's fast-forward failed"),
                       "lane_merge", {"train": merged, "undone": True, "fast": True})
        c.log_event(p, "fast_merge_undone", data={"tip": tip[:12], "error": c.fit((ff.stderr or ff.stdout).strip(), 200)})
        raise c.PolicyError(f"fast-forward of {branch} to {tip[:9]} refused: {(ff.stderr or ff.stdout).strip()[:300]}")
    lanes.log_landed(p, ",".join(merged), base, tip)
    for b, _, sha in final:  # the verify behind, as any merge has; its red files an urgent fix (capture_red)
        try:
            lanes.pm_record(p, sha, b.id, main, spawn=False)
            if sha in lanes.pm_records(p):
                lanes.pm_set(p, sha, fast_merge=True)
        except Exception as e:  # noqa: BLE001: the landing stands; a verify not queued is said, never silent
            c.log_event(p, "postmerge_capture_failed", task=b.id, data={"error": c.fit(str(e), 200), "at": "fast_merge"})
    with contextlib.suppress(Exception):
        lanes.pm_spawn(p, main)
    return {"merged": merged, "refused": refused, "forgiven": sorted(forgiven), "note": note, "judged": sizes}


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
    that the files trunk changed under it since its base reach too. `files` is the merge's whole changed-file union: the
    wide union cli.affected gives it is the fallback, whenever git or the selector cannot answer for a lane (fail wide, never
    narrow on a guess), and the number the stats report against. The post-merge verify runs the wide set behind."""
    from sampo import cli
    git = _g()
    q = c.Project(p.slug, wt, p.dir, p.lane)

    def reach(fs):
        _cmd, ts, _ = cli.affected(q, since=base, only=sorted(fs))
        return set(_for_template(p, template, list(ts or [])))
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
        drift, moved = {}, set()  # trunk's moved files (by the lane's merge-base) -> the tests they reach
        for b, tip, _sha in kept:
            fs, ts = lane[b.id]
            keep |= {t for t in ts if t in fs}  # a lane's changed test: in no accept record of trunk
            mv = _trunk_moved(git, main, base, tip)
            if mv is None:
                raise ValueError(f"git could not list the files trunk moved under {b.id}")
            if mv and ts:
                key = frozenset(mv)
                if key not in drift:
                    drift[key] = reach(mv)
                moved |= ts & drift[key]
        stats["moved"] = len(moved - keep)  # the ones only trunk's drift added
        keep |= moved
    except Exception as e:  # noqa: BLE001: no verdict on a lane's reach: judge the wide union, as before this narrowing
        stats["fallback"] = c.fit(c.plain(str(e)), 120)
        return sorted(wide), stats
    stats["narrow"] = len(keep)
    return sorted(keep), stats


def _judged(p, main, base, live, template, refused, stats=None):
    """(kept [(brief, tip, sha)], forgiven classes, tip) after the verify rounds; `refused` gets every lane left out.
    `stats` (a dict) gets the sizes of the narrowed and the wide test sets of the last round (T-10700)."""
    from sampo import train
    git = _g()
    items, forgiven, trunk, judged = list(live), set(), None, set()
    with _tree(main, base) as twt:
        for rnd in range(ROUNDS):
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
                tests += [t for t in (f"plugin/tests/{m}.py" for m in c.repo_shape_modules()) if t not in tests]
                if trunk is None:  # trunk's tip runs the same tests once, at the same time as the merged tree's first run
                    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
                        fm_ = ex.submit(_run, wt, template, tests)
                        ft_ = ex.submit(_run_trunk, twt, template, tests)
                        merged_j, trunk = _judge(fm_.result()), _judge(ft_.result())
                    judged = set() if _no_verdict(trunk) else {train._stem(t) for t in tests}
                else:
                    merged_j = _judge(_run(wt, template, tests))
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
                    refused.update({b.id: why for b, _, _ in kept})
                    return [], set(), base
                blamed = _blame(p, main, base, kept, template, tests, trunk, new)
                if not blamed:  # one rerun for a flake; red again with no lane to name: nothing lands on a guess
                    aj = _judge(_run(wt, template, tests))
                    trunk, judged = _cover(twt, template, tests, trunk, judged, aj)
                    again = verdict(aj, trunk)
                    if not again[0]:
                        return kept, forgiven | again[1], _head(git, wt)
                    why = ("the merged lanes newly turn " + c.joinmore(sorted(new), 6) + " red together, and no lane "
                           "alone does: an interaction, so none of them was merged" + said)
                    refused.update({b.id: why for b, _, _ in kept})
                    return [], set(), base
                refused.update(blamed)
                items = [(b, tip) for b, tip, _ in kept if b.id not in blamed]
                if not items:
                    return [], set(), base
    return [], set(), base


def capture_red(p, r, sha, classes):
    """A fast merge's verify found a red: file the urgent trunk-red fix at once (planned, scope and a verify per class), the
    lane's task named. Never raises: a fix that cannot be filed is a ledger line, the verdict (a revert) stands as before."""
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
                     + "); the verify behind runs the wide set.")
    if res["merged"]:
        lines.append("The verify runs behind; a red it finds files an urgent fix. sampo lane land --merged closes these tasks.")
    return "\n".join(lines)
