"""fm draft (T-1062): while nobody is waiting on the queue, a headless claude drafts the top queued S task in a throwaway
worktree on branch draft/T-x, ready to review. The draft is fingerprinted (task id + brief hash) in draft.json and swept
when the queue's top or its brief changes. Never merged; fm tidy's lanes pass and the branch name are the user's to act on."""
import hashlib
import json
import os
import re
import shutil
import subprocess

from sampo import core as c

TIMEOUT = 1800
DRAFT_USD = 0.5  # what one draft is taken to cost until the ledger has a mean of its own (a builder's estimate)


def _top(p):
    """The first queued S task whose dependencies are closed, or None."""
    briefs = c.load_briefs(p)
    by_id = {b.id: b for b in briefs}
    return next((b for b in c.work_queue(briefs) if b.tier == "S" and not c.open_deps(b, by_id)), None)  # T-8848


def _fp(b):
    with open(b.path, "rb") as f:
        return {"task": b.id, "hash": hashlib.sha256(f.read()).hexdigest()[:16]}


def _wt(p, tid):
    return os.path.join(os.path.dirname(p.root), os.path.basename(p.root) + ".draft", tid)


def _drop(p, tid):
    c._git(p.root, "worktree", "remove", "--force", _wt(p, tid), timeout=60)
    shutil.rmtree(_wt(p, tid), ignore_errors=True)
    c._git(p.root, "worktree", "prune", timeout=30)
    c._git(p.root, "branch", "-D", f"draft/{tid}", timeout=30)


def sweep(p):
    """Remove the draft when the queue's top (or its brief) no longer matches; the swept task ids."""
    path = os.path.join(p.dir, "draft.json")
    try:
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        return []
    top = _top(p)
    if top and _fp(top) == old:
        return []
    _drop(p, old["task"])
    os.remove(path)
    return [old["task"]]


def _run(p, tid, cmd, wt, env):
    """The draft's one session, and its row in the spend ledger, also when it is cut before it told its cost."""
    from sampo import budget
    out = ""
    try:
        out = subprocess.run(cmd, cwd=wt, env=env, capture_output=True, text=True, timeout=TIMEOUT).stdout or ""
    except OSError:  # it never started
        raise
    except BaseException:
        budget.record("draft", None, project=p.slug, detail=f"{tid} (stopped: cost unknown)",
                      child=budget.child_fields("", tid, "builder"), assumed=budget.assume(None, "draft", DRAFT_USD, cmd))
        raise
    _, usd = budget.result(out)
    budget.record("draft", usd, project=p.slug, detail=tid, child=budget.child_fields(out, tid, "builder"),
                  assumed=budget.assume(usd, "draft", DRAFT_USD, cmd))


def cmd_draft(args):
    from sampo import cli
    p = cli.resolve(args)
    swept = sweep(p)
    if args.status:
        path = os.path.join(p.dir, "draft.json")
        cur = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                cur = json.load(f)["task"]
        return cli.out(args, {"swept": swept, "draft": cur},
                         "\n".join([f"swept the stale draft of {t}" for t in swept] + [f"draft: {cur or 'none'}"]))
    top = _top(p)
    if not top:
        return cli.out(args, {"drafted": None, "swept": swept}, "nothing to draft: no unblocked queued S task")
    if os.path.exists(os.path.join(p.dir, "draft.json")):
        return cli.out(args, {"drafted": None, "swept": swept}, "a draft is already waiting for review")
    if c.read_meta(p).get("sensitive"):
        raise cli.UsageError("sensitive project: nothing is drafted")
    wt = _wt(p, top.id)
    os.makedirs(os.path.dirname(wt), exist_ok=True)
    r = c._git(p.root, "worktree", "add", "-q", "-b", f"draft/{top.id}", wt, "HEAD", timeout=120, proc=True)
    if r.returncode:
        raise cli.UsageError(f"git worktree add: {r.stderr.strip()[:200]}")
    title = re.sub(r"[\x00-\x1f\"]", " ", top.title)[:200]
    prompt = (f"Draft task {top.id} (titled \"{title}\") in this throwaway worktree: edit files so the change is ready "
              f"to review, with its test. Do not commit, push or merge; do not run fm. Brief:\n{top.section('Acceptance criteria')[:1500]}")
    try:
        import argparse
        from sampo import budget, serve
        # same flags fm run gives its sessions (sandbox, models, permission mode); only the prompt differs
        # acceptEdits: a headless session can't answer an edit prompt, and the draft only ever edits its own throwaway
        # worktree (never merged); shell commands still ask (denied headless) and the guard still runs. GR-1: never the mode
        # pilotsig picks (T-14893 took it): its bypassPermissions is for a run under the kernel's bound, and a draft has none
        cmd = serve._claude_cmd(p, top, argparse.Namespace(max_usd=0, permission_mode="acceptEdits"), {})
        cmd[2] = prompt
        est = budget.estimate("draft", 1, DRAFT_USD)
        with budget.admit("draft", p, est, cap=budget.session_cap(p, est)) as operation:
            cmd = budget.limited(cmd, operation.cap)
            _run(p, top.id, cmd, wt, serve._lane_env({**os.environ, **c.CLAUDE_WORKER_ENV}, wt))
        c._git(wt, "add", "-A", timeout=60)
        c._git(wt, "-c", "user.name=Sampo draft", "-c", "user.email=foreman@localhost", "-c", "commit.gpgsign=false",
               "commit", "-q", "--no-verify", "-m", f"draft: {top.id} (not reviewed)", timeout=60)
    except (OSError, subprocess.SubprocessError, budget.BudgetError) as e:
        _drop(p, top.id)
        raise cli.UsageError(f"the draft of {top.id} failed: {e}")
    with c.lock(p.dir):
        with open(os.path.join(p.dir, "draft.json"), "w", encoding="utf-8") as f:
            json.dump(_fp(top), f)
        c.log_event(p, "draft", task=top.id, data={"branch": f"draft/{top.id}"}, session=cli.session())
    cli.out(args, {"drafted": top.id, "branch": f"draft/{top.id}", "worktree": wt, "swept": swept},
              f"drafted {top.id} on draft/{top.id} ({wt}): review it, then merge or `fm draft --status` to sweep")


# ---------------------------------------------------------------- T-2407 (#3): draft ahead
AHEAD = "ahead.json"  # the one speculative draft waiting: {id, tid, wt, at, keys, plan}
AHEAD_DAYS, ADOPT = 3, 0.6  # removed (scored expired) after 3 days; adopted by a request covering 60%+ of its keys
_WORD = re.compile(r"[a-z][a-z0-9_]{2,}")


def _keys(title, paths):
    """A request's words (3+ letters) and paths: what a draft and a new request are compared on."""
    return sorted(set(_WORD.findall(str(title).lower())) | {str(x) for x in paths or ()})


def _ahead_doc(p):
    try:
        with open(os.path.join(p.dir, AHEAD), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and isinstance(d.get("id"), str) else None


def _drop_ahead(p, score=None):
    """Remove the waiting draft (worktree, branch, file); a score ({adopted, for} or {expired}) goes in the book."""
    from sampo import foresight
    d = _ahead_doc(p)
    if d and re.fullmatch(r"ahead-[\w.-]+", str(d.get("tid") or "")):
        _drop(p, d["tid"])
    try:
        os.remove(os.path.join(p.dir, AHEAD))
    except OSError:
        pass
    if d and score:
        c.append_line(os.path.join(p.dir, foresight.PREDICTIONS),
                      json.dumps(dict({"kind": "draft", "id": d["id"], "at": c.now()}, **score)) + "\n")


def sparse_checkout(wt, lines):
    """T-14700: on a worktree made with --no-checkout, materialize only the paths the sparse patterns `lines` keep. The
    whole tree stays in the index (skip-worktree on the rest), so git status is clean and a commit keeps every path.
    Sparse patterns and options belong to this new worktree and this one read-tree call. A Git without a private
    patterns path, or patterns already there, gets a normal checkout. True when the index tree equals HEAD's."""
    gitdir = c._git(wt, "rev-parse", "--absolute-git-dir").rstrip("\n")
    patterns = c._git(wt, "rev-parse", "--git-path", "info/sparse-checkout").rstrip("\n")
    opts = []
    if gitdir and patterns == os.path.join(gitdir, "info", "sparse-checkout"):
        try:
            os.makedirs(os.path.dirname(patterns), exist_ok=True)
            with open(patterns, "x", encoding="utf-8") as f:
                f.write("".join(line + "\n" for line in lines))
        except OSError:
            pass  # never replace existing patterns
        else:
            opts = ["-c", "core.sparseCheckout=true", "-c", "core.sparseCheckoutCone=false"]
    if c._git(wt, *opts, "read-tree", "-mu", "HEAD", timeout=120, proc=True).returncode:
        return False
    # Never commit a partial or empty index on top of a populated parent.
    tree = c._git(wt, "rev-parse", "HEAD^{tree}", fresh=True).strip()
    return bool(tree and c._git(wt, "write-tree", timeout=60).strip() == tree)


def _plan_worktree(p, tid, wt):
    """Keep the entire Git tree in the index, but materialize only the plan (sparse_checkout)."""
    if c._git(p.root, "worktree", "add", "-q", "--no-checkout", "-b", f"draft/{tid}", wt, "HEAD",
              timeout=120, proc=True).returncode:
        return False
    return sparse_checkout(wt, ["/DRAFTED-AHEAD.md"])


def ahead(p):
    """T-2407 (#3), on the tick: while next-request beats its naive baseline (and neither the kind nor the draft-ahead
    trigger route is muted), the newest unscored prediction is planned ahead: the plan of this user's closest past
    request of the predicted type, committed alone as DRAFTED-AHEAD.md (no code) in a throwaway worktree on
    draft/ahead-ID, labelled speculative; never pushed or merged. One draft per prediction; one older than AHEAD_DAYS
    is removed and scored expired. The new draft, or None."""
    from sampo import foresight as fs
    from sampo import triggers
    d = _ahead_doc(p)
    if d:
        if (c.age_days(d.get("at")) or 0) > AHEAD_DAYS:
            _drop_ahead(p, {"expired": True})
        return None
    if c.read_meta(p).get("sensitive") or triggers.row(p, "draft-ahead")["route"] == "muted":
        return None
    rows = fs._book(p)
    pred = next((r for r in reversed(rows) if r.get("kind") == "next-request"), None)
    if not pred or any(r.get("id") == pred["id"] and r.get("kind") in ("score", "draft") for r in rows):
        return None
    lead = fs.leading(p, rows, pred)  # T-2912: the local arm's guess when it leads the count, else the count's
    if not lead:
        return None
    want = lead[1]
    wp = set(want.get("paths") or ())
    past = [(b, ps) for b, t, ps in fs._requests(p) if t == want.get("type")]
    if not past:
        return None
    src = max(enumerate(past), key=lambda x: (len(wp & set(x[1][1])), x[0]))[1][0]  # most shared paths, then newest
    body = lambda name: re.sub(r"(?m)^#+\s*", "", src.section(name)).strip() or "(none)"  # noqa: E731
    # T-4817: the plan is committed to a branch that may be pushed: private terms and this machine's layout go too;
    # strict, so an unreadable term list raises before any worktree is made (the tick's note says the fixed line)
    plan = c.redact_local(c.redact(f"Speculative: Sampo predicted the next request is a {want.get('type')} touching "
                    f"{', '.join(sorted(wp)) or 'no known paths'} ({pred['id']}); this is the plan of {src.id} "
                    f"({c.plain(src.title)}), the closest past one. A plan only, no code; never pushed or merged.\n\n"
                    f"Approach:\n{body('Approach (options → choice → why)')}\n\nSteps:\n{body('Steps')}\n"))
    tid = "ahead-" + re.sub(r"[^\w.-]", "-", pred["id"])
    wt = _wt(p, tid)
    os.makedirs(os.path.dirname(wt), exist_ok=True)
    def blocked(stage):
        # Do not score, adopt or retry a failed prediction. The explicit reason contains no command output.
        c.append_line(os.path.join(p.dir, fs.PREDICTIONS),
                      json.dumps({"kind": "draft", "id": pred["id"], "at": c.now(), "blocked": stage}) + "\n")

    filename = "DRAFTED-AHEAD.md"
    # A tracked file or symlink with the reserved name belongs to the project.
    if c._git(p.root, "ls-tree", "--name-only", "HEAD", "--", filename, fail="unknown", fresh=True):
        return blocked("reserved path")
    if not _plan_worktree(p, tid, wt):
        return blocked("worktree")
    try:
        with open(os.path.join(wt, filename), "x", encoding="utf-8") as f:
            f.write(f"# Drafted ahead\n\n{plan}")
    except OSError:
        return blocked("write")
    if c._git(wt, "add", "--", filename, timeout=60, proc=True).returncode:
        return blocked("add")
    result = c._git(wt, "-c", "user.name=Sampo draft", "-c", "user.email=foreman@localhost", "-c", "commit.gpgsign=false",
                    "commit", "-q", "--no-verify", "-m", f"draft ahead: {pred['id']} (speculative, not reviewed)",
                    "--only", "--", filename, timeout=60, proc=True)
    committed = c.git_paths(c._git(wt, "diff", "-z", "--name-only", "HEAD~", "HEAD", fresh=True, fail=None))
    if result.returncode or committed != [filename]:  # an unreadable diff (None) is unequal: blocked, fail closed
        return blocked("commit")
    doc = {"id": pred["id"], "tid": tid, "wt": wt, "at": c.now(), "keys": _keys(src.title, wp), "plan": plan}
    with c.lock(p.dir):
        c.write_atomic(os.path.join(p.dir, AHEAD), json.dumps(doc))
        c.append_line(os.path.join(p.dir, fs.PREDICTIONS),
                      json.dumps({"kind": "draft", "id": pred["id"], "at": doc["at"], "made": src.id}) + "\n")
    return doc


def adopt(p, b, source="user"):
    """T-2407: at task creation (fm task new, fm capture); one stat when no draft waits. A request covering ADOPT+ of
    the draft's words and paths takes its plan (returned, for the caller to attach as 'Drafted ahead') and the draft is
    removed and scored adopted; any other request, and every capture Sampo files itself (source: the request's,
    not a reused capture's), leaves it."""
    if source != "user" or not os.path.exists(os.path.join(p.dir, AHEAD)):
        return None
    d = _ahead_doc(p)
    keys = set(d.get("keys") or ()) if d else set()
    scope = b.meta.get("scope") if isinstance(b.meta.get("scope"), list) else []
    if not keys or len(keys & set(_keys(b.title, scope))) / len(keys) < ADOPT:
        return None
    _drop_ahead(p, {"adopted": True, "for": b.id})
    return str(d.get("plan") or "")
