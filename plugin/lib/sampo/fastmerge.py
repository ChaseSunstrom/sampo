"""T-10590: sampo lane merge --now IDS --why REASON, the quick land for a stuck pipeline.

2026-12-03: three classes red on trunk made every train blame and cull every lane. The train's whole bill (hook bench, extras
wall, prefix bisection, a gate per lane) was paid to find nothing. This lands the chosen accepted lanes in minutes instead.

Kept: the force-merge grant (the user's standing core yes), the pause, each lane's holds (land_holds without the hook
timing: review, private terms, guard replay, self-change rows), merge conflicts, a compile smoke after each merge.
Left out: the hook bench, the extras wall, the criteria stage, prefix bisection.
Judged: only the test classes the merge touches (cli.affected), run on trunk's tip and on the merged tree at once. A class red
on both sides is forgiven (trunk's, not the merge's). A class the merge newly turns red is refused: a parallel probe of each
lane alone on trunk's tip names the lane that turns it red; the others land. Red with no lane to name, or a red no line
names, or a timeout: nothing lands on a guess (fail closed).
Written: a `fast_merge` ledger event with the reason, before the fast-forward. The post-merge verify runs behind, as for any
merge; a red it finds files an urgent trunk-red fix (capture_red), so the bypass is never a silent one."""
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
    final, forgiven, tip = [], set(), base
    if live:
        final, forgiven, tip = _judged(p, main, base, live, template, refused)
    secs = round(time.monotonic() - t0, 1)
    merged = [b.id for b, _, _ in final]
    data = {"why": c.fit(c.redact(why), 300), "merged": merged, "refused": {i: c.fit(w, 200) for i, w in refused.items()},
            "forgiven": sorted(forgiven)[:20], "base": base, "tip": tip if merged else base, "secs": secs}
    c.log_event(p, "fast_merge", data=data)  # before the fast-forward: a bypass always leaves its record
    if not merged:
        return {"merged": [], "refused": refused, "forgiven": sorted(forgiven)}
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
    return {"merged": merged, "refused": refused, "forgiven": sorted(forgiven), "note": note}


def _judged(p, main, base, live, template, refused):
    """(kept [(brief, tip, sha)], forgiven classes, tip) after the verify rounds; `refused` gets every lane left out."""
    from sampo import cli, train
    git = _g()
    items, forgiven, trunk = list(live), set(), None
    with _tree(main, base) as twt:
        for rnd in range(ROUNDS):
            with _built(p, main, base, items) as (wt, kept, left):
                refused.update(left)
                if not kept:
                    return [], set(), base
                files = train._train_files(main, wt, base)
                if files is None:
                    raise c.PolicyError("git could not list the files the merge changes: nothing was merged")
                _cmd, tests, _ = cli.affected(c.Project(p.slug, wt, p.dir, p.lane), since=base, only=files)
                tests = _for_template(p, template, list(tests or []))
                # T-10628: the train judges the repo-shape modules whole, and --affected follows imports, so it never picks
                # the tests that read source as text (T-10590's ClosureReuse): they run here too, on both sides
                tests += [t for t in (f"plugin/tests/{m}.py" for m in c.repo_shape_modules()) if t not in tests]
                if trunk is None:  # trunk's tip runs the same tests once, at the same time as the merged tree's first run
                    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
                        fm_ = ex.submit(_run, wt, template, tests)
                        ft_ = ex.submit(_run, twt, template, tests)
                        merged_j, trunk = _judge(fm_.result()), _judge(ft_.result())
                else:
                    merged_j = _judge(_run(wt, template, tests))
                if _no_verdict(merged_j) and _no_verdict(trunk):  # 2026-12-04: 58 lanes each blamed for what trunk did too
                    raise c.PolicyError(f"the touched tests give no verdict on trunk's tip either ({trunk[0]}, {trunk[2]}); "
                                        f"the merged tree: {merged_j[0]}, {merged_j[2]}: nothing was merged and no lane is "
                                        "blamed for it")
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
                    again = verdict(_judge(_run(wt, template, tests)), trunk)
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
    if res["merged"]:
        lines.append("The verify runs behind; a red it finds files an urgent fix. sampo lane land --merged closes these tasks.")
    return "\n".join(lines)
