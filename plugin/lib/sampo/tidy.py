"""fm tidy: hygiene for Sampo state, auto memory, CLAUDE.md and rules (BUILD_PROMPT §9).

Dry-run by default. --apply performs only safe, reversible actions (archive, rotate, roll up, dedupe after
archiving a copy) and logs them; everything needing judgment (stale inbox items, dead paths, cycles,
oversize memory, contradictions) is reported for a decision. Nothing is deleted without an archive copy,
except derived caches (old statusline snapshots).
"""
import datetime
import fcntl
import glob
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import time

from sampo import core as c
from sampo import lanes
from sampo.lanes import human
from sampo.triggers import _looks_like_path, path_part

ARCHIVE_AFTER_DAYS = 14
INBOX_STALE_DAYS = 30
LEDGER_ROLL_BYTES = 1_000_000
EVENTS_ROTATE_BYTES = 5_000_000
HOOKS_LOG_ROTATE_BYTES = 1_000_000
ROTATED_KEEP = 3
SNAPSHOT_MAX_DAYS = 7
STACKS_MAX_DAYS = 14  # T-1405: state/logs/stacks, a hung long verb's stack dumps
REVERTED_DAYS = 30  # T-1442: fm code's kept-aside copies of reverted files
WORK_SNAPSHOT_DAYS = 14 # T-0884: saved working files before a discarding command
MEMORY_MAX_LINES, MEMORY_MAX_BYTES = 200, 25_000
GLOBAL_MD_MAX, PROJECT_MD_MAX = 50, 150
KNOWN_PLUGINS = {"ponytail", "claude-hud", "security-guidance", "code-review", "context7", "skill-creator",
                 "claude-md-management", "plugin-dev", "frontend-design", "clangd-lsp", "rust-analyzer-lsp",
                 "pyright-lsp", "typescript-lsp", "gopls-lsp", "playwright", "chrome-devtools-mcp", "sampo", "foreman",
                 "ecc", "superpowers", "design", "figma", "document-skills", "differential-review",
                 "insecure-defaults", "static-analysis", "sharp-edges", "supply-chain-risk-auditor", "c-review"}
LSP_BINARIES = {"clangd-lsp": "clangd", "pyright-lsp": "pyright-langserver", "typescript-lsp": "typescript-language-server",
                "gopls-lsp": "gopls", "rust-analyzer-lsp": "rust-analyzer"}


def finding(project, kind, severity, detail, fix="", auto=False, **extra):
    """T-4543: `extra` (a path, bytes) rides in the report's JSON; bytes also orders a kind's items, largest first."""
    return {"project": project, "kind": kind, "severity": severity, "detail": detail, "fix": fix, "auto": auto, **extra}


# ---------------------------------------------------------------- helpers

_PATH_TOKEN = re.compile(r"`([^`\s]+)`")


def dead_paths(text, base):
    out = []
    for tok in _PATH_TOKEN.findall(text):
        if not _looks_like_path(tok):
            continue
        part = path_part(tok)
        path = os.path.expanduser(part) if part.startswith("~") else os.path.join(base, part)
        if not os.path.exists(path.rstrip("/")) and tok not in out:
            out.append(tok)
    return out


def stale_commands(text, root):
    out = []
    pkg = os.path.join(root, "package.json")
    scripts = None
    if os.path.isfile(pkg) and not os.path.islink(pkg):  # a link may point at a FIFO or outside the tree (fm find)
        try:
            with open(pkg, encoding="utf-8", errors="replace") as f:
                scripts = set((json.load(f).get("scripts") or {}).keys())
        except (OSError, ValueError, TypeError, AttributeError, RecursionError):
            scripts = None
    if scripts is not None:  # without a package.json, npm lines are generic guidance, not this repo's commands
        for m in re.finditer(r"\b(?:npm run|pnpm run|yarn run|bun run)\s+([\w:.-]+)", text):
            if m.group(1) not in scripts:
                out.append(m.group(0))
    mk = os.path.join(root, "Makefile")
    if os.path.isfile(mk) and not os.path.islink(mk):
        with open(mk, errors="replace") as f:
            targets = set(re.findall(r"^([\w.-]+)\s*:(?!=)", f.read(1 << 20), re.M))
        for m in re.finditer(r"`make\s+([\w.-]+)", text):
            if m.group(1) not in targets:
                out.append(f"make {m.group(1)}")
    return list(dict.fromkeys(out))


def _norm(line):
    return re.sub(r"\s+", " ", line.strip().lstrip("-*").strip().lower())


def _read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def memory_dir(root):
    return os.path.join(os.path.expanduser("~"), ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", root), "memory")


# ---------------------------------------------------------------- per-project checks

def unblocked(p, b, status):
    """T-0657: why a blocked task may be worth retrying — every task it depends on closed, or a project file its block
    reason names changed since it was blocked — or None."""
    deps = b.meta.get("depends_on") or []
    if deps and all(status.get(d) in c.CLOSED for d in deps):
        return "its dependencies are closed"
    rv = b.meta.get("revisit")  # T-1183: --until installed NAME / exists PATH / a date / a changed file
    if rv and c.deferral_due(p.root, rv, datetime.date.today().isoformat()):
        return f"its --until condition holds ({rv.split(' @')[0]})"
    last = re.findall(r"(?m)^- (\S+) blocked: (.*)$", b.section("Log"))
    at = c.parse_ts(last[-1][0]) if last else None
    if not at:
        return None
    for tok in re.findall(r"[\w./-]+", last[-1][1]):
        tok = tok.rstrip(".")
        path = os.path.realpath(os.path.join(p.root, tok))
        if (_looks_like_path(tok) and path.startswith(os.path.realpath(p.root) + os.sep) and os.path.isfile(path)
                and _changed_since(p.root, path, at.timestamp())):
            return f"{tok} changed since it was blocked"
    return None


def _changed_since(root, path, t):
    """T-1106: a commit touched path after t, or it has uncommitted edits made after t. Not its mtime alone: a fresh
    clone or a builder's worktree gives every file a new one (T-1077's lesson)."""
    if not c.git_root(root):
        return os.path.getmtime(path) > t + 1
    rel = os.path.relpath(path, root)
    if c._git(root, "log", "-1", "--format=%ct", f"--since=@{int(t) + 1}", "--", rel, timeout=30).strip():
        return True
    dirty = c._git(root, "status", "--porcelain", "--", rel, timeout=30).strip()
    return bool(dirty) and os.path.getmtime(path) > t + 1


def _git_facts(root, since):
    """T-1077: the paths in HEAD, the ones changed since HEAD, and when each path last changed on the first-parent
    line since `since` (a merged lane's change at its merge), in three git calls; all empty outside git. T-14145: None
    for all three when the tree or the changes can't be read, so stale_plans re-plans every scoped plan."""
    if not c.git_root(root) or not c._git(root, "rev-parse", "-q", "--verify", "HEAD", fail=None).strip():
        return set(), set(), {}  # T-14145: outside git, or a repo with no commit: nothing is tracked, so the files are read by mtime
    head = c.git_names(root, "ls-tree", "-r", "--name-only", "HEAD", timeout=30)
    dirty = c.git_names(root, "diff", "--name-only", "HEAD", timeout=30)
    if head is None or dirty is None:
        return None, None, None
    head, dirty = set(head), set(dirty)
    commits = c.git_log_names(c._git(root, "log", "-z", "--first-parent", "--diff-merges=first-parent", "--no-renames",
                                     "--name-only", f"--since=@{int(since) - 2}", "--format=%x01%ct", timeout=30, fail=None))
    if commits is None:  # decision: an unreadable history shows no landed change, so the caller treats the plans as stale
        return head, dirty, None
    log = {}
    for header, names in commits:
        for name in names:
            log.setdefault(name, int(header))  # newest first
    return head, dirty, log


def stale_plans(p, briefs):
    """T-1077: {id: why} for each queued (planned) brief that needs a re-plan: a dependency was dropped, a scope path
    changed after the brief was last edited, or a scope path that existed is gone (one that never existed is a file the
    plan creates). Seen from the main checkout, as git has it: a tracked file by when its change landed, so a fresh
    clone's or a lane's checkout mtimes mean nothing; an uncommitted or untracked one by its mtime.
    ponytail: a fast-forwarded commit counts at the time it was made, not when it landed."""
    status = {b.id: b.status for b in briefs}
    planned = [b for b in briefs if b.status == "planned"]
    ats = {b.id: t.timestamp() + 1 for b in planned if (t := c.parse_ts(b.meta.get("updated")))}
    root = os.path.realpath(c.main_view(p).root)
    unreadable = None
    if any(b.meta.get("scope") for b in planned if b.id in ats):
        head, dirty, log = _git_facts(root, min(ats.values()))
        if head is None:  # T-14145: git can't say what the tree holds: every scoped plan is re-planned, never passed
            unreadable = "git could not list the repo, so its scope can't be checked"
    out = {}
    for b in planned:
        dropped = next((d for d in b.meta.get("depends_on") or [] if status.get(d) == "dropped"), None)
        if dropped:
            out[b.id] = f"its dependency {dropped} was dropped"
            continue
        if unreadable and b.meta.get("scope"):  # after the dropped check: its reason still shows
            out[b.id] = unreadable
            continue
        at = ats.get(b.id)
        if at and b.meta.get("scope") and log is None:  # decision: unreadable history clears no scope, so the plan needs a re-plan
            out[b.id] = "git could not read the history of its scope, so it needs a re-plan"
            continue
        for s in b.meta.get("scope") or [] if at else []:
            path = os.path.realpath(os.path.join(root, s))
            if re.search(r"[*?\[]", s) or not path.startswith(root + os.sep):
                continue
            if os.path.basename(path) == "CHANGELOG.md":  # T-1890: every finished task appends to it: no re-plan
                continue
            rel = os.path.relpath(path, root)
            landed = max((t for f, t in log.items() if f == rel or f.startswith(rel + "/")), default=0)
            if not os.path.exists(path):
                if rel in head or landed > at:
                    out[b.id] = f"{s} is gone"
                    break
            elif landed > at or (os.path.isfile(path) and (rel in dirty or rel not in head)
                                 and os.path.getmtime(path) > at):
                out[b.id] = f"{s} changed since it was planned"
                break
    return out


DEFER_DROP_DAYS = 90


def triage_deferred(p, briefs):
    """T-1048: [(id, verdict, why)] for each deferred brief; proposes only, nothing is applied. do: its --until date or
    file change came (nothing else says it is ready: a young brief with untouched files is not). drop: 90+ days old
    with no scope file left (or none named) and no revisit trigger. ask: the rest."""
    root, today, out = c.main_view(p).root, c.datetime.date.today().isoformat(), []
    for b in briefs:
        if b.status != "deferred":
            continue
        age, rv = c.age_days(b.meta.get("updated")) or 0, b.meta.get("revisit")
        scope = b.meta.get("scope") or []
        live = gone = False
        for s in scope:  # like stale_plans: a path that never existed is a file the plan creates, not a dead one
            if re.search(r"[*?\[]", s):
                live = live or bool(glob.glob(os.path.join(root, s), recursive=True))
            elif os.path.exists(os.path.join(root, s)):
                live = True
            elif c._git(root, "log", "-1", "--format=%ct", "--", s, timeout=30).strip():
                gone = True
        if rv and c.deferral_due(root, rv, today):
            out.append((b.id, "do", f"its revisit trigger came ({rv})"))
        elif age >= DEFER_DROP_DAYS and not live and not rv and (gone or not scope):
            out.append((b.id, "drop", f"{int(age)}d old, " + ("its scope is gone" if gone else "no scope and no trigger")))
        else:
            out.append((b.id, "ask", f"{int(age)}d old" + (f", revisit {rv}" if rv else "")))
    return out


EXAM_WORK_DAYS = 14


def _prune_exam_work(p, apply, actions):
    """T-2568: a graded exam run's work copies (the repo copies its grade reads) once its newest grade is EXAM_WORK_DAYS
    old and a newer graded run of the same tier exists for that agent. Answers, grades and keys stay; a PRUNED marker
    makes a regrade ask for a rerun. Ungraded runs are never touched."""
    from sampo import louhi
    from sampo import rune
    last = {}  # (tier, agent, run) -> newest grade time
    for x in c.tail_jsonl(os.path.join(rune.home(p), "exam.jsonl"), 100000):
        if isinstance(x, dict) and x.get("run") and x.get("agent") and x.get("at"):
            k = ("long" if x.get("tier") == "long" else "short", str(x["agent"]), str(x["run"]))
            last[k] = max(last.get(k, ""), str(x["at"]))
    newest = {}
    for (tier, agent, _), at in last.items():
        newest[(tier, agent)] = max(newest.get((tier, agent), ""), at)
    out = []
    for (tier, agent, run), at in sorted(last.items()):
        if "/" in run or "/" in agent or run.startswith(".") or agent.startswith("."):
            continue  # a line's text never names a path outside the exam store
        base = os.path.join(louhi.root(p), *(("long",) if tier == "long" else ()), run, "work", agent)
        age = c.age_days(at) or 0
        if (at == newest[(tier, agent)] or age < EXAM_WORK_DAYS or os.path.islink(base) or not os.path.isdir(base)
                or louhi.pruned(base)):  # a symlinked work dir is never followed
            continue
        mb = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(base) for f in fs
                 if not os.path.islink(os.path.join(d, f))) / 1e6
        out.append(finding(p.slug, "exam_work", "action", f"{tier} exam {run} ({agent}): work copies {mb:.0f} MB, "
                           f"graded {int(age)}d ago, a newer run graded since", "remove them; answers and grades stay",
                           auto=True))
        if apply:
            shutil.rmtree(base, ignore_errors=True)
            os.makedirs(base, exist_ok=True)
            c.write_atomic(os.path.join(base, louhi.PRUNED), at + "\n")
            actions.append(("exam_work", f"{run}/{agent}"))
    return out


STALE_CAPTURE_DAYS = 14
CAPTURE_REPORT = "capture-review.json"


def stale_captures(briefs):
    """T-8668: old captures, including those an inbox sweep already marked kept. A new edit restarts the clock."""
    old = [(c.age_days(b.meta.get("updated")) or 0, b) for b in briefs if b.status == "captured"]
    return [b for days, b in sorted(old, key=lambda pair: (-pair[0], pair[1].id)) if days > STALE_CAPTURE_DAYS]


def _addressed(item, other, delivered):
    """Recommend a comparison only on matching requests and a later verified delivery. Never close either task."""
    from sampo import commitments
    at = c.parse_ts(delivered.get(other.id))
    began = c.parse_ts(item.meta.get("created"))
    if not at or not began or at < began or at > datetime.datetime.now(datetime.timezone.utc):
        return False
    if (other.meta.get("done_in") or other.meta.get("merged_into")
            or item.meta.get("scope") != other.meta.get("scope")
            or item.section("Raw request").strip() != other.section("Raw request").strip()):
        return False
    return commitments._ran_criteria(item, other)


def capture_review(p, apply=False):
    """T-8668: classify against the current inbox, independently of previous recommendations.
    The report contains only task ids, outcomes and fingerprints. Nothing in it can change a task."""
    from sampo import ahead, eco, runway
    briefs = c.load_briefs(p)
    items = stale_captures(briefs)
    free = {b.id for b in c.independent_briefs(briefs)}
    groups = {}
    plans = {}
    for b in items:
        groups.setdefault((b.type, b.title), [])
    for b in briefs:
        group = groups.get((b.type, b.title))
        if group is not None and b.id in free and b.status in ("done", "captured"):
            group.append(b)
        elif group is not None and b.status == "planned":
            plans.setdefault((b.type, b.title), []).append(b)
    deliveries = runway.Deliveries(root=p.root)
    if any(b.status == "done" for group in groups.values() for b in group):
        # A missing or older proof falls back to review. Read the ledger once, never once per capture.
        for event in c.ledger_tail(p, 5000, kinds=runway.COVERAGE_EVENTS):
            deliveries.observe(event)
    covered = deliveries.covered()
    path = os.path.join(p.dir, CAPTURE_REPORT)
    try:
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
        if not isinstance(old, dict):
            old = {}
    except (OSError, ValueError):
        old = {}
    findings, report = [], {}
    counts = dict(stale=len(items), exact_duplicate=0, addressed=0, planned_match=0, manual_review=0, no_action=0, pending=0)
    # Full filings, including bodies and non-bookkeeping log lines, must match. Titles alone only narrow the search.
    copies = {}
    for group in groups.values():
        for b in sorted(group, key=lambda x: c.id_num(x.id)):
            if b.status == "captured" and len(group) > 1:
                data = json.dumps(eco._sweep_payload(b), sort_keys=True)
                copies[b.id] = copies.setdefault(hashlib.sha256(data.encode()).digest(), b.id)
    for b in items:
        target = None
        outcome = "manual_review"
        if b.id not in free:
            outcome = "no_action"
        elif copies.get(b.id, b.id) != b.id:
            outcome, target = "exact_duplicate", copies[b.id]
        else:
            for other in groups[b.type, b.title]:
                if other.status == "done" and _addressed(b, other, covered):
                    outcome, target = "addressed", other.id
                    break
            # A single planned filing can guide human review. Never equate its plan with delivery.
            candidates = plans.get((b.type, b.title), ())
            if outcome == "manual_review" and len(candidates) == 1:
                plan = candidates[0]
                raw = b.section("Raw request").strip()
                if (plan.id in free and raw and raw == plan.section("Raw request").strip()
                        and (b.meta.get("scope") or []) == (plan.meta.get("scope") or [])):
                    outcome, target = "planned_match", plan.id
        fix = {"planned_match": f"Compare the existing plan with sampo task show {b.id} {target}.",
               "manual_review": f"Inspect sampo task show {b.id} --full and decide the next check.",
               "no_action": "Leave it with the current owner or batch.",
               "addressed": f"Compare the verified checks in {target} with sampo task show {b.id} {target}.",
               "exact_duplicate": f"Compare the identical filings with sampo task show {b.id} {target}."}[outcome]
        row = {"outcome": outcome, "target": target, "digest": hashlib.sha256(b.render().encode()).hexdigest()}
        if outcome == "planned_match":
            row["plan_digest"] = hashlib.sha256(plan.render().encode()).hexdigest()
        report[b.id] = row
        reviewed = old.get(b.id) == row
        counts[outcome] += 1
        counts["pending"] += int(not reviewed)
        findings.append(finding(p.slug, "stale_capture", "info" if reviewed or outcome == "no_action" else "warn",
                                f"{b.id} untouched for {int(c.age_days(b.meta['updated']))} days, {outcome.replace('_', ' ')}",
                                fix, task=b.id, outcome=outcome, target=target, reviewed=reviewed))
    saved = False
    if apply and report != old:
        with c.lock(p.dir):
            if ahead.paused(p):
                raise c.PolicyError("capture review is paused")
            c.write_atomic(path, json.dumps(report, sort_keys=True))
            saved = True
    return findings, counts, saved


def check_project(p, apply, actions):
    out, slug = [], p.slug
    briefs = c.load_briefs(p)
    from sampo import docs  # fmdocs reuses this module's detectors
    for f in docs.scan(p.root):
        out.append(finding(slug, "docs_drift", "warn", f"{f['file']}: {f['kind']} `{f['detail']}` doesn't exist",
                           "update the doc (fm docs lists every drift)"))
    for b in briefs:
        age = c.age_days(b.meta.get("updated")) or 0
        if b.status in c.CLOSED and age > ARCHIVE_AFTER_DAYS:
            out.append(finding(slug, "archive_task", "action", f"{b.id} {b.status} {int(age)}d ago: {b.title}",
                               "move to archive/YYYY-MM/", auto=True))
            if apply:
                dest = os.path.join(p.dir, "archive", (b.meta.get("updated") or c.now())[:7])  # not a list: a path or word fragment, not a list
                os.makedirs(dest, exist_ok=True)
                shutil.move(b.path, os.path.join(dest, os.path.basename(b.path)))
                actions.append(("archive_task", b.id))
        elif b.status == "captured" and age > INBOX_STALE_DAYS:
            out.append(finding(slug, "inbox_stale", "warn", f"{b.id} captured {int(age)}d ago: {b.title}",
                               f"keep (fm task new … --from {b.id}) or drop (fm task drop {b.id} \"<why>\")"))
    _, cycles, dangling = c.order_queue(briefs, c.archived_ids(p))
    by_id = {b.id: b for b in briefs}
    for cyc in cycles:  # T-0383: a cycle through an edge fm relate inferred is undone there
        guess = next(((a, d) for a in cyc for d in c._deps(by_id[a]) if d in cyc
                      and d not in (by_id[a].meta.get("depends_on") or [])), None)
        out.append(finding(slug, "cycle", "warn", "dependency cycle: " + " ↔ ".join(cyc),
                           f"fm relate --drop {guess[0]} {guess[1]} (inferred) or fm relate --clear" if guess
                           else "fm task set ID depends_on=…"))
    for a, d in dangling:
        out.append(finding(slug, "dangling_dep", "warn", f"{a} depends on unknown {d}", f"fm task set {a} depends_on=…"))
    status = {b.id: b.status for b in briefs}
    for tid, why in stale_plans(p, briefs).items():
        out.append(finding(slug, "stale_plan", "warn", f"{tid} re-plan: {why}", f're-read its Steps against the code, '
                           f'fix what no longer holds, then fm task log {tid} "plan re-read: <what changed, or still valid>"'))
    for date, decision, sunset in c.expired_decisions(p):  # T-1084
        out.append(finding(slug, "decision_expired", "warn", f"decision of {date} hit its sunset {sunset}: {c.fit(decision, 80)}",
                           'keep it (fm decide "<it again>" --revisited WORDS) or undo it (--reverses WORDS)'))
    asks = []
    for tid, verdict, why in triage_deferred(p, briefs):
        if verdict == "ask":
            asks.append(tid)
            continue
        out.append(finding(slug, "deferred_triage", "warn" if verdict == "drop" else "info", f"{tid} deferred: propose {verdict} ({why})",
                           f'fm task drop {tid} "{why}"' if verdict == "drop" else f"fm task set {tid} status=planned"))
    if asks:
        out.append(finding(slug, "deferred_triage", "info", f"{len(asks)} deferred briefs to decide: {', '.join(asks)}",
                           "do each (fm task set ID status=planned) or drop it (fm task drop ID \"<why>\")"))
    for b in briefs:
        why = unblocked(p, b, status) if b.status == "blocked" else None
        if why:
            out.append(finding(slug, "unblockable", "action", f"{b.id} is blocked but {why}",
                               "reopened as planned: fm next picks it up", auto=True))
            if apply:  # T-0657: what it waited on changed, so it's worth another try
                from sampo import cli
                cli.mutate(p, b.id, lambda x: (x.meta.update(status="planned"), x.append_log(f"reopened: {why}")),
                             "task_set", {"status": "planned", "why": why})
                actions.append(("reopen", b.id))
    from sampo import cli
    for tid in cli.unanswered_asks(p):  # T-0622: an ask nobody answered goes quiet after a week, never deleted
        b = c.find_brief(p, tid)
        if b and (c.age_days(b.meta.get("created")) or 0) > cli.ASK_DAYS:
            out.append(finding(slug, "ask_expired", "action", f"{tid} (an unanswered ask from fm second session) is "
                               f"{cli.ASK_DAYS}+ days old", "deferred, not dropped", auto=True))
            if apply:
                cli.mutate(p, tid, lambda x: (x.meta.update(status="deferred"), x.append_log(
                    f"deferred: an unanswered ask, {cli.ASK_DAYS}+ days old (T-0622)")), "task_defer",
                    {"reason": "unanswered ask expired"})
                actions.append(("ask_expired", tid))
    from sampo import repeats
    n = repeats.open_candidates(repeats.scan(p))
    if n:
        out.append(finding(slug, "repeats", "info", f"{n} repeated command(s) or procedure(s) could become project tools",
                           "fm repeats lists them, each with a suggestion (fm check add, a script, a project skill)"))
    from sampo import lanes as slanes
    out += slanes.stale(p, briefs, apply, actions, finding)
    fin = slanes.finished_findings(p, briefs, apply, actions, finding)  # T-4543: never in fm night's lanes-only run
    out += fin
    out += slanes.orphan_checkout_findings(p, apply, actions, finding)  # T-7808: a lane checkout whose git is gone
    out += slanes.bytecode_findings(p, briefs, apply, actions, finding,  # T-4655: the idle lanes that stay, bytecode only
                                    skip=[f["path"] for f in fin if "path" in f])
    out += slanes.cargo_cache_findings(p, apply, actions, finding,  # T-4717: the shared cargo cache's cap, the kept lanes' targets
                                       skip=[f["path"] for f in fin if "path" in f])
    out += _roll_ledger(p, apply, actions)
    out += _trim_ahead(p, apply, actions)  # T-4664
    out += _prune_snapshots(p, apply, actions)
    out += _prune_exam_work(p, apply, actions)  # T-2568
    out += _prune_reverted(p, apply, actions)
    out += _prune_merge_temps(p, apply, actions)  # T-14829
    out += _prune_site(p, apply, actions)  # T-14185
    out += _prune_postmerge(p, apply, actions)  # T-14177
    out += _sweep_queue(p, apply, actions)  # T-6921
    out += _prune_door_snapshots(p, apply, actions)
    out += _backup_state(p, apply, actions)
    out += _check_memory(p, apply, actions)
    out += _hygiene(p, apply, actions)
    out += _check_instructions(slug, p.root, [os.path.join(p.root, "CLAUDE.md"), os.path.join(p.root, ".claude", "CLAUDE.md"),
                                              os.path.join(p.root, "CLAUDE.local.md")],
                               os.path.join(p.root, ".claude", "rules"), PROJECT_MD_MAX)
    if apply:
        c.update_meta(p, last_tidy=c.now())  # T-1879: before the views, or STATE.md says "Last tidy: never" after one
        with c.lock(p.dir):
            c.regen_views(p)
        c.log_event(p, "tidy", data={"actions": [f"{k}:{v}" for k, v in actions if k != "global"][:50],
                                     "findings": len(out)})
    return out


HINT_STALE_DAYS = 60


def _hygiene(p, apply, actions):
    """T-1072: a known fix that keeps missing is removed on --apply (its line copied to archive/fixes-removed.md first);
    one unused for 60 days is only listed (a quarterly fix is still a fix), and so is one synced from the repo (fmsync
    would put it back). Of the cards the map picked for this project, those no edit used in 60 days are listed once
    (a shipped card file is never retired). Lessons keep no fire record."""
    from sampo import fixes
    slug, out, st = p.slug, [], fixes._load(fixes._stats_path())
    for f in fixes.known(p, st):
        x = (st.get("fixes") or {}).get(f["id"]) or {}
        age = c.age_days(x.get("last"))  # no record at all: unknown age, kept
        losing = fixes._losing(st, f["id"])
        if not (losing or (age and age > HINT_STALE_DAYS)):
            continue
        synced = f["store"] == "project" and not f["trusted"]
        what = "keeps missing" if losing else f"unused {int(age)}d"
        out.append(finding(slug, "losing_fix" if losing else "stale_fix", "warn",
                           f"known fix `{f['sig'][:60]}` ({what}{'; shared: change it in the repo file' if synced else ''})",
                           "fm tidy --apply retires it" if losing and not synced else
                           "listed only: fm fix rm <n> if it no longer applies", auto=losing and not synced))
        if apply and losing and not synced:
            line = fixes._line({k: v for k, v in f.items() if k != "trusted"})
            if fixes.remove(p, f["id"]):
                d = os.path.join(p.dir, "archive")
                os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, "fixes-removed.md"), "a", encoding="utf-8") as fh:
                    fh.write(f"<!-- removed {c.now()[:10]} -->\n{line}")
                actions.append(("losing_fix", f["id"]))
    try:
        with open(os.path.join(p.dir, "map.json"), encoding="utf-8") as fh:
            rows = json.load(fh).get("lib_cards")
    except (OSError, ValueError, AttributeError):
        rows = None
    mine = {x["name"] for x in rows if isinstance(x, dict) and isinstance(x.get("name"), str)} if isinstance(rows, list) else set()
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - HINT_STALE_DAYS * 86400))
    used = {(e.get("data") or {}).get("card") for e in c.ledger_events(p, ("enforce",), since=since)
            if (e.get("data") or {}).get("kind") == "card_injected"}
    hit = c.rule_last_hits(p)  # T-1115: rules no call matched in the window, older than it (the user removes them)
    quiet = [f"{n} `{c.fit(r['pattern'], 40)}`" for n, r in enumerate(c.rules(p), 1)
             if str(r.get("at") or "") < since and str(hit.get(r["pattern"]) or "") < since]
    if quiet:
        out.append(finding(slug, "quiet_rule", "info", f"rule(s) no call matched in {HINT_STALE_DAYS} days: "
                           + c.joinmore(quiet, 8), "listed only: the user removes a rule (fm rule rm N) if it's obsolete"))
    ignored = sorted(c.hints_quiet(p))
    if ignored:
        out.append(finding(slug, "ignored_hint", "info", f"hints shown {c.QUIET_AFTER}+ times running without use: "
                           + ", ".join(ignored), "listed only: Next already shortens them to the bare command"))
    names = sorted(mine - used)
    if names:  # info, not warn: a clean project shouldn't read as needing action
        out.append(finding(slug, "unused_card", "info", f"{len(names)} of {len(mine)} cards picked for this project reached no "
                           f"edit here in {HINT_STALE_DAYS} days: {', '.join(names[:8])}",
                           "listed only: cards ship with the plugin (fm lib stats shows use)"))
    return out


BACKUP_KEEP = 5
BACKUP_PARTS = ("tasks", "archive", "meta.json", "ledger.jsonl", "decisions.md")  # the record; the rest is derived


def _backup_state(p, apply, actions):
    """T-0922: a dated copy of the project's record (briefs, ledger, meta, decisions) at each tidy --apply, the newest
    BACKUP_KEEP kept; views, graphs, research and audits are rebuilt or reference, so they stay out."""
    if not apply:
        return []
    import tarfile
    d = os.path.join(p.dir, "backups")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + ".tar.gz")
    with tarfile.open(path + ".part", "w:gz") as t:  # no lock: seconds of gzip would starve the hooks' quick locks
        # (state files are replaced whole; a ledger line caught mid-append only costs the copy its last line)
        for part in BACKUP_PARTS:
            if os.path.exists(os.path.join(p.dir, part)):
                t.add(os.path.join(p.dir, part), arcname=part)
    os.replace(path + ".part", path)
    old = sorted(f for f in os.listdir(d) if f.endswith(".tar.gz"))[:-BACKUP_KEEP]
    for f in old:
        os.remove(os.path.join(d, f))
    actions.append(("backup", os.path.basename(path)))
    return [finding(p.slug, "state_backup", "info", f"record backed up to backups/{os.path.basename(path)}",
                    f"the newest {BACKUP_KEEP} are kept" + (f"; {len(old)} older removed" if old else ""))]


def _prune_snapshots(p, apply, actions):
    """T-0884: work snapshots (refs/foreman/snapshots/<UTC stamp>-<sha>) older than WORK_SNAPSHOT_DAYS go."""
    top = c.git_root(p.root)
    refs = c._git(top, "for-each-ref", "--format=%(refname)", c.SNAPSHOTS, timeout=30).split() if top else []
    cut = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(time.time() - WORK_SNAPSHOT_DAYS * 86400))
    old = [r for r in refs if r[len(c.SNAPSHOTS):].split("-", 1)[0] < cut]
    if not old:
        return []
    if apply:
        for r in old:
            c._git(top, "update-ref", "-d", r, timeout=10)
        actions.append(("snapshots", len(old)))
    return [finding(p.slug, "work_snapshots", "action", f"{len(old)} work snapshot(s) older than {WORK_SNAPSHOT_DAYS}d",
                    "deleted (git gc reclaims them)", auto=True)]


def _prune_reverted(p, apply, actions):
    """T-1442: fm code's private copies of reverted files (<state>/code/reverted/) older than REVERTED_DAYS go. Plain files
    only: a link, a folder, or a reverted/ that is itself a link (the worker can write there) is left alone."""
    d, cut, old = os.path.join(p.dir, "code", "reverted"), time.time() - REVERTED_DAYS * 86400, []
    try:
        if not stat.S_ISDIR(os.lstat(os.path.join(p.dir, "code")).st_mode) or not stat.S_ISDIR(os.lstat(d).st_mode):
            return []
        for n in os.listdir(d):
            st = os.lstat(os.path.join(d, n))
            if stat.S_ISREG(st.st_mode) and st.st_mtime < cut:
                old.append(os.path.join(d, n))
    except OSError:
        return []
    if not old:
        return []
    if apply:
        for f in old:
            try:
                os.unlink(f)
            except OSError:  # gone meanwhile
                pass
        actions.append(("reverted", len(old)))
    return [finding(p.slug, "old_reverted", "action", f"{len(old)} fm code reverted cop(ies) older than {REVERTED_DAYS}d",
                    "deleted (the worker's discarded file versions)", auto=True)]


def _prune_merge_temps(p, apply, actions):
    """T-14829: the `.merge_file_XXXXXX` temps an external merge driver left at the git root when its merge trial was
    killed (core._git drops a call's own; this takes any older one). Untracked regular files only, older than a day."""
    top = c.git_root(p.root)
    if not top:  # T-14829: outside git there is no root to tidy (None would list the cwd and join None)
        return []
    cut, names = time.time() - 86400, []
    try:
        for n in os.listdir(top):
            f = os.path.join(top, n)
            if re.fullmatch(r"\.merge_file_[A-Za-z0-9]{6}", n) and os.path.isfile(f) and not os.path.islink(f) \
                    and os.path.getmtime(f) < cut:
                names.append(n)
    except OSError:
        return []
    listed = c.git_paths(c._git(top, "ls-files", "-z", "--", *names, fail=None)) if names else []
    if listed is None:  # decision: deleting needs every name known untracked, so an unlisted repo deletes none (next run asks again)
        return []
    tracked = set(listed)
    old = [n for n in names if n not in tracked]
    if not old:
        return []
    if apply:
        for n in old:
            try:
                os.unlink(os.path.join(top, n))
            except OSError:  # gone meanwhile
                pass
        actions.append(("merge_temps", len(old)))
    return [finding(p.slug, "merge_temps", "action", f"{len(old)} merge temp(s) at the git root older than a day",
                    "deleted (a killed merge trial's driver files)", auto=True)]


def _site_is_plain(site, cut):
    """T-14185: True only when no `.git` (file or folder) sits anywhere under site, nothing in it was written after cut,
    and every folder could be read. A gh-pages worktree or nested clone keeps its work there."""
    bad = []
    for dp, dns, fns in os.walk(site, onerror=lambda e: bad.append(e)):
        if ".git" in dns or ".git" in fns:
            return False
        for n in dns + fns + ["."]:
            try:
                if os.path.getmtime(os.path.join(dp, n)) > cut:
                    return False
            except OSError:
                return False
    return not bad


def _prune_site(p, apply, actions):
    """T-14185: a git-ignored _site/ at the git root is a static site's build output: listed, removed on --apply. A tracked
    one is never touched (check-ignore answers no for a tracked path). A folder with a nested repository, or written in the
    last day, is kept."""
    top = c.git_root(p.root)
    if not top:  # T-14185: outside git there is no _site/ to find
        return []
    site = os.path.join(top, "_site")
    if not os.path.isdir(site) or os.path.islink(site) or c._git(top, "check-ignore", "-q", "--", "_site", fail=None,
                                                                    timeout=10) is None:
        return []
    if not _site_is_plain(site, time.time() - 86400):
        return [finding(p.slug, "site_build", "info", "_site/ at the git root is kept: it holds a nested repository or was "
                        "written in the last day", "left in place")]
    if apply:
        shutil.rmtree(site, ignore_errors=True)
        actions.append(("site_build", 1))
    return [finding(p.slug, "site_build", "action", "_site/ at the git root is git-ignored build output",
                    "deleted (the site's build writes it again)", auto=True)]


PM_RECORD_DAYS = 30  # T-14177: settled post-merge records older than this go (a task that keeps a lane keeps its records)
PM_SETTLED = ("green", "settled", "inherited", "reverted")


def _prune_postmerge(p, apply, actions):
    """T-14177: postmerge/<sha>.json records that settled long ago and whose task keeps no lane. Red, conflict, pending and
    running records stay (_pm_blocker reads them), and so does every record of a task with a lane (_cleanup_wait needs it).
    Under the postmerge lock, since the runner writes these records under the same one."""
    d, cut = lanes._pm_dir(p), time.time() - PM_RECORD_DAYS * 86400
    if not os.path.isdir(d):
        return []
    keep = {b.id for b in c.load_briefs(p) if b.meta.get("lane")}
    top = c.git_root(p.root)
    main = (c.main_worktree(top) if top else None) or top
    if main:  # T-14177: a task whose lane folder is still on disk keeps its records, though its brief lost the lane field
        home = os.path.join(os.path.dirname(main), os.path.basename(main) + ".lanes")
        if os.path.isdir(home):
            keep |= set(os.listdir(home))
    old = []
    with c.lock(d):
        for name in os.listdir(d):
            f = os.path.join(d, name)
            try:
                with open(f) as fh:
                    row = json.load(fh)
            except (OSError, ValueError):
                continue
            if not isinstance(row, dict) or row.get("state") not in PM_SETTLED or row.get("task") in keep:
                continue
            try:
                if c.parse_ts(row.get("at")).timestamp() < cut:
                    old.append(f)
            except (AttributeError, TypeError, ValueError, OverflowError):
                continue  # no readable age: the record stays
        if old and apply:
            for f in old:
                try:
                    os.unlink(f)
                except OSError:  # gone meanwhile
                    pass
            actions.append(("postmerge_records", len(old)))
    if not old:
        return []
    return [finding(p.slug, "postmerge_records", "action",
                    f"{len(old)} settled post-merge record(s) older than {PM_RECORD_DAYS}d, with no lane kept",
                    "deleted (a settled verify with nothing left to check)", auto=True)]


def _small_plan(p, b):
    """T-6921: the scope files of a not-started M task whose plan is small (one or two concrete files, one to three steps,
    no lane), else None. A task with no steps is not small: nothing says what it will do. An explore or confirm task, one
    with evidence, a batch host and a host's member stay as they are: S would drop the plan or the yes they wait for."""
    from sampo import cli
    if b.status not in ("captured", "planned") or b.tier != "M" or b.meta.get("lane") or b.evidence():
        return None
    if any(b.meta.get(k) for k in ("explore", "confirm", "batch", "batched_in")):
        return None
    files = sorted(set(cli._scope_paths(b.meta.get("scope") or [])))
    if not files or len(files) > 2 or any(re.search(r"[*?\[]", f) or f.endswith("/") or os.path.isdir(
            os.path.join(p.root, f)) for f in files):
        return None
    if not 1 <= len(b.steps()) <= 3:
        return None
    return files


def _sweep_queue(p, apply, actions):
    """T-6921: the queue's upkeep, run by check_project and by the night's queue step. A not-started M task whose plan is
    small (at most two concrete scope files, three steps, no open dependency, no lane) goes down to S with its reason logged;
    related not-started tasks are batched as `sampo batch --suggest --apply` would, each group split under the lane cap.
    A second run changes nothing: an S task is not M, and a batched member is no longer batchable."""
    from sampo import cli
    briefs = c.load_briefs(p)
    by_id = {b.id: b for b in briefs}
    small = []
    for b in briefs:
        files = _small_plan(p, b)
        if files is None or c.open_deps(b, by_id):
            continue
        small.append((b, files))
    out = []
    if apply:
        retiered = 0
        for b, files in small:
            def retier(fresh, files=files):  # T-6921: judged again on the brief as it is under the lock, not the copy above
                if _small_plan(p, fresh) != files:
                    return cli._NO_TASK_CHANGE
                fresh.meta["tier"] = "S"
                fresh.append_log(f"retiered from M to S: its plan names {len(files)} file(s), 1 to 3 steps, no open dependency "
                                 "and no lane")
                return None
            try:
                _, r = cli.mutate(p, b.id, retier, "queue_retier")
            except (cli.UsageError, c.PolicyError) as e:
                out.append(finding(p.slug, "queue_retier", "warn", f"{b.id} not retiered: {e}"))
                continue
            if r is not cli._NO_TASK_CHANGE:
                retiered += 1
                actions.append(("retier", b.id))
        if retiered:
            out.append(finding(p.slug, "queue_retier", "action", f"{retiered} not-started M task(s) with a small plan",
                               "retiered to S (the reason is logged)", auto=True))
    elif small:
        out.append(finding(p.slug, "queue_retier", "action", f"{len(small)} not-started M task(s) with a small plan: "
                           + c.joinmore([b.id for b, _ in small], 8), "retiered to S (the reason is logged)", auto=True))
    if apply:
        # T-15386: the groups are worked out with no lock, and each batch takes the project's lock for itself and judges its members
        # again under it. One lock around all of it kept every other sampo command out for over five minutes on 2026-12-28.
        subs = [s for g in c.related_groups(c.load_briefs(p)) for s in cli._split_batch(p, g) if len(s) > 1]
        made = []
        for s in subs:  # T-6921: one group that can't be a host (a cycle between batches) is said, and the rest still run
            try:
                made.append(cli._make_batch(p, s, None))
            except (cli.UsageError, c.PolicyError, c.LockTimeout) as e:
                out.append(finding(p.slug, "queue_batch", "warn", f"batch of {', '.join(s)} not made: {e}"))
        if made:
            actions.append(("batch", len(made)))
    else:
        made = [s for g in c.related_groups(briefs) for s in cli._split_batch(p, g) if len(s) > 1]
    if made:
        which = "" if apply else ": " + c.joinmore([" + ".join(s) for s in made], 4, "; ")  # a dry run names each group
        out.append(finding(p.slug, "queue_batch", "action", f"{len(made)} batch(es) of related queued tasks{which}",
                           "batched (sampo batch --suggest --apply)", auto=True))
    return out


def _prune_door_snapshots(p, apply, actions):
    """T-2342: the copies fm focus takes before a one-way step (<state>/door-snapshots/<task>-step<N>[.json]) go once their
    task has been closed for WORK_SNAPSHOT_DAYS; a task still open (or one this can't find) keeps them. A link is never followed."""
    d, old = os.path.join(p.dir, "door-snapshots"), {}
    try:
        if not stat.S_ISDIR(os.lstat(d).st_mode):
            return []
        briefs = {b.id: b for b in c.load_briefs(p, include_archive=True)}
        for n in os.listdir(d):
            m = re.match(r"(T-\d+)-(?:step|verify)\d+(?:\.json|\.out)?$", n)  # T-4377: .out holds the outside paths' copies
            b = briefs.get(m.group(1)) if m else None
            if b and b.status in c.CLOSED and (c.age_days(b.meta.get("updated")) or 0) > WORK_SNAPSHOT_DAYS:
                old[n] = os.path.join(d, n)
    except OSError:
        return []
    if not old:
        return []
    if apply:
        for f in old.values():
            try:
                if os.path.isdir(f) and not os.path.islink(f):
                    shutil.rmtree(f, ignore_errors=True)
                else:
                    os.unlink(f)
            except OSError:
                pass
        actions.append(("door_snapshots", len(old)))
    return [finding(p.slug, "old_door_snapshots", "action",
                    f"{len(old)} one-way-step snapshot(s) of tasks closed over {WORK_SNAPSHOT_DAYS}d ago",
                    "deleted (their Undo lines no longer restore anything)", auto=True)]


def _trim_ahead(p, apply, actions):
    """T-4664: the foresight rows file (ahead.jsonl) grows by a few rows a turn: past ahead.ROWS_MAX keep its bounded tail."""
    from sampo import ahead
    try:
        size = os.path.getsize(os.path.join(p.dir, ahead.ROWS))
    except OSError:
        return []
    if size <= ahead.ROWS_MAX:
        return []
    if apply and ahead.trim(p):
        actions.append(("trim_ahead", size))
    return [finding(p.slug, "trim_ahead", "action", f"{ahead.ROWS} is {size // 1024} KB",
                    f"keep its last {ahead.ROWS_KEEP // 1024} KB", auto=True)]


def _roll_ledger(p, apply, actions):
    path = os.path.join(p.dir, "ledger.jsonl")
    try:
        size = os.path.getsize(path)
    except OSError:
        return []
    if size <= LEDGER_ROLL_BYTES:
        return []
    out = [finding(p.slug, "roll_ledger", "action", f"ledger.jsonl is {size // 1024} KB",
                   "move past months to archive/ledger-YYYY-MM.jsonl", auto=True)]
    if apply:
        month, rolled = c.now()[:7], {}
        # T-1099: bytes, under the ledger's own flock (log_event's), rewritten in place: write_atomic would swap the
        # inode, and a writer waiting on the old one would append to the unlinked file. ponytail: an older Foreman's
        # log_event never flocks, so its line can land mid-roll (lost) or between a writer's tail read and its write
        # (a false break in fm verify-ledger); closing that needs every writer upgraded.
        side = path + ".rolling"
        with open(path, "r+b") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            _resume_rewrite(f, side)
            f.seek(0)
            lines = f.readlines()
            run = ([os.path.basename(a)[7:14] for a in c.ledger_files(p)[:-1]] or [None])[-1]
            months = []
            for line in lines:  # months never fall, so the archives read in chain order and the rolled lines are a prefix
                m = _ledger_month(line, month)
                run = max(run, m) if run and m else run or m  # no ts, or a future one: the line before's month
                months.append(run)
            first = next((m for m in months if m), month)  # leading lines with no ts go with the first that has one
            months = [m or first for m in months]
            cut = sum(m < month for m in months)
            for line, m in zip(lines[:cut], months):
                rolled.setdefault(m, []).append(line if line.endswith(b"\n") else line + b"\n")
            os.makedirs(os.path.join(p.dir, "archive"), exist_ok=True)
            for m, chunk in rolled.items():
                chunk = b"".join(chunk)
                with open(os.path.join(p.dir, "archive", f"ledger-{m}.jsonl"), "a+b") as a:
                    a.seek(max(0, a.seek(0, os.SEEK_END) - len(chunk)))
                    if a.read() != chunk:  # equal: a roll that died before its rewrite archived these already
                        a.write(chunk)
                        a.flush()
                        os.fsync(a.fileno())  # archived for good before the live file lets them go
            if cut:
                _rewrite(f, side, b"".join(lines), b"".join(lines[cut:]))
        if rolled:
            c.log_event(p, "ledger_rolled", data={m: len(v) for m, v in rolled.items()})
            actions.append(("roll_ledger", ",".join(sorted(rolled))))
    return out


def _rewrite(f, side, whole, keep):
    """The live ledger `whole` cut down to its suffix `keep`, in place. The sidecar first holds keep, the old size and the
    hash of the bytes past keep that the rewrite leaves until its truncate, so a roll that dies midway can be resumed."""
    c.write_atomic(side, b"%d %s\n" % (len(whole), c.ledger_hash(whole[len(keep):]).encode()) + keep)
    f.seek(0)
    f.write(keep)
    f.flush()
    os.ftruncate(f.fileno(), len(keep))
    os.fsync(f.fileno())
    os.remove(side)


def _resume_rewrite(f, side):
    """T-1099 review: finish a rewrite a dead roll left. Bytes past the sidecar's keep still as they were: it never
    truncated, so the live ledger is keep plus whatever landed past the old size since. Else it did, and the sidecar
    is stale."""
    try:
        with open(side, "rb") as s:
            head, keep = s.readline(), s.read()
    except FileNotFoundError:
        return
    size, h = head.split()
    live = f.read()
    if c.ledger_hash(live[len(keep):int(size)]) == h.decode():
        _rewrite(f, side, live, keep + live[int(size):])
    else:
        os.remove(side)


def _ledger_month(line, month):
    """A ledger line's YYYY-MM, None when its ts is missing, unparseable or past `month` (a clock that ran ahead)."""
    try:
        ts = json.loads(line.decode("utf-8", "replace")).get("ts")
    except (ValueError, AttributeError, RecursionError):
        return None
    m = ts[:7] if isinstance(ts, str) and re.match(r"\d{4}-\d\d", ts) else None
    return m if m and m <= month else None


def _check_memory(p, apply, actions):
    d = memory_dir(p.root)
    index = os.path.join(d, "MEMORY.md")
    text = _read(index)
    out = []
    if text is None:
        return out
    lines = text.splitlines()
    if len(lines) > MEMORY_MAX_LINES or len(text.encode()) > MEMORY_MAX_BYTES:
        out.append(finding(p.slug, "memory_oversize", "warn", f"MEMORY.md is {len(lines)} lines / {len(text.encode())} B "
                           f"(startup window {MEMORY_MAX_LINES} lines / {MEMORY_MAX_BYTES} B)", "move detail into topic files"))
    seen, dupes, deduped = set(), [], []
    for line in lines:
        key = _norm(line)
        if key and not line.lstrip().startswith("#") and key in seen:
            dupes.append(line.strip())
            continue
        seen.add(key)
        deduped.append(line)
    if dupes:
        out.append(finding(p.slug, "memory_duplicate", "action", f"{len(dupes)} duplicate MEMORY.md line(s): {dupes[0][:80]}",
                           "keep the first occurrence (a copy is archived first)", auto=True))
        if apply:
            os.makedirs(os.path.join(p.dir, "archive"), exist_ok=True)
            shutil.copy2(index, os.path.join(p.dir, "archive", f"memory-{time.strftime('%Y%m%d-%H%M%S')}.md"))
            c.write_atomic(index, "\n".join(deduped) + ("\n" if text.endswith("\n") else ""))
            actions.append(("memory_duplicate", len(dupes)))
    for tok in dead_paths(text, p.root):
        out.append(finding(p.slug, "memory_dead_path", "warn", f"MEMORY.md mentions missing path `{tok}`",
                           "update or remove the entry"))
    for f in sorted(os.listdir(d)):
        full = os.path.join(d, f)
        if f != "MEMORY.md" and re.search(r"progress|status|todo|tasks", f, re.I) and os.path.getsize(full) > 20_000:
            out.append(finding(p.slug, "memory_progress_log", "info", f"memory/{f} is {os.path.getsize(full) // 1024} KB of "
                               "progress notes", "task status belongs in Sampo briefs/STATE; keep memory for durable learnings"))
    return out


def _check_instructions(slug, base, md_files, rules_dir, max_lines):
    out, texts = [], {}
    for path in md_files:
        text = _read(path)
        if text is None:
            continue
        texts[path] = text
        n = len(text.splitlines())
        if n > max_lines:
            out.append(finding(slug, "claude_md_size", "warn", f"{path} is {n} lines (budget {max_lines})",
                               "move detail to rules with paths: or to docs read on demand"))
        for tok in dead_paths(text, base):
            out.append(finding(slug, "dead_path", "warn", f"{os.path.basename(path)} mentions missing path `{tok}`",
                               "fix or remove the line"))
        for cmd in stale_commands(text, base):
            out.append(finding(slug, "stale_command", "warn", f"{os.path.basename(path)} mentions `{cmd}`, not defined in "
                               "package.json/Makefile", "update the command"))
    rules = {}
    if os.path.isdir(rules_dir):
        for f in sorted(os.listdir(rules_dir)):
            if f.endswith(".md"):
                rules[f] = _read(os.path.join(rules_dir, f)) or ""
                for tok in dead_paths(rules[f], base):
                    out.append(finding(slug, "dead_path", "warn", f"rules/{f} mentions missing path `{tok}`", "fix the rule"))
    md_lines = {_norm(l) for t in texts.values() for l in t.splitlines() if len(_norm(l)) > 25}
    for f, t in rules.items():
        for line in t.splitlines():
            if len(_norm(line)) > 25 and _norm(line) in md_lines:
                out.append(finding(slug, "rule_duplicate", "warn", f"rules/{f} repeats a CLAUDE.md line: {line.strip()[:80]}",
                                   "keep it in one place"))
    return out


# ---------------------------------------------------------------- caps (T-5948)

CAPS = {"outputs_days": SNAPSHOT_MAX_DAYS, "stacks_days": STACKS_MAX_DAYS, "logs_gzip_days": 1, "logs_days": 30,
        "run_cache_days": 14}  # name: default; each is a setting, SAMPO_CAP_<NAME> in the environment ("off" turns it off)
CAP_ENV = "SAMPO" + "_CAP_"  # a prefix, not a switch name: written apart so test_run's env-name scan (T-3625) sees no name "CAP_"
GZIP_SHARE = 0.85  # what the report counts a gzip frees: a text log compresses to about a seventh
CAPS_EVERY_S = 6 * 3600  # the land's idle pass looks at the caps at most this often
LOG_ROTATED = re.compile(r"^\w+-\d{8}-\d{6}\.(?:jsonl|log)(?:\.gz)?$")  # a log tidy itself rotated (the live ones never match)
RUN_CACHE_NAME = re.compile(r"^\w+\.(?:times\.json|cpu\.jsonl|events\.jsonl|json)(?:\.\d+|\.lock)?$")


def cap(name):
    """A cap's value (days): SAMPO_CAP_<NAME> when it is a positive finite number, None when it is "off", else the
    default in CAPS (an unreadable setting is the default, never zero: nothing is aged out by a typo). KeyError for a
    name that is no cap."""
    default = CAPS[name]
    raw = os.environ.get(CAP_ENV + name.upper(), "").strip().lower()
    if raw == "off":
        return None
    try:
        v = float(raw)
    except ValueError:
        return default
    if not 0 < v < float("inf"):
        return default
    return int(v) if v == int(v) else v


def _listing(d):
    try:
        return sorted(os.listdir(d))
    except OSError:
        return []


def _reg(path):
    """lstat of a regular file (never a link, never a folder), else None."""
    try:
        st = os.lstat(path)
    except OSError:
        return None
    return st if stat.S_ISREG(st.st_mode) else None


def log_plan(now=None):
    """[(path, "gzip"|"remove", bytes it frees)] the log caps take now: the logs tidy rotated into state/logs (never a live
    log), plain ones past logs_gzip_days gzipped, any past logs_days dropped."""
    now = time.time() if now is None else now
    d = os.path.join(c.state_dir(), "logs")
    gz, rm = cap("logs_gzip_days"), cap("logs_days")
    out = []
    for n in _listing(d):
        st = _reg(os.path.join(d, n)) if LOG_ROTATED.match(n) else None
        if st is None:
            continue
        age, size, path = (now - st.st_mtime) / 86400, st.st_blocks * 512, os.path.join(d, n)
        if rm is not None and age > rm:
            out.append((path, "remove", size))
        elif gz is not None and not n.endswith(".gz") and age > gz:
            out.append((path, "gzip", int(size * GZIP_SHARE)))
    return out


def run_cache_dir():
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(base, "sampo", "run-cache")


def run_cache_plan(now=None):
    """[(path, "remove"|"remove-lock", bytes)] the test runner's cache files last written more than run_cache_days ago
    (its timings, cpu and event logs: a timing hint, rebuilt by the next run). A lock file goes only with its own file (or
    when that is gone) and only while nobody holds it (_run_item)."""
    days = cap("run_cache_days")
    if days is None:
        return []
    now = time.time() if now is None else now
    d = run_cache_dir()
    names = _listing(d)
    have, old, out = set(names), set(), []
    for n in names:
        if RUN_CACHE_NAME.match(n) and not n.endswith(".lock"):
            st = _reg(os.path.join(d, n))
            if st is not None and (now - st.st_mtime) / 86400 > days:
                old.add(n)
                out.append((os.path.join(d, n), "remove", st.st_blocks * 512))
    for n in names:
        if RUN_CACHE_NAME.match(n) and n.endswith(".lock") and (n[:-5] in old or n[:-5] not in have):
            st = _reg(os.path.join(d, n))
            if st is not None and (now - st.st_mtime) / 86400 > days:
                out.append((os.path.join(d, n), "remove-lock", st.st_blocks * 512))
    return out


def _gzip_file(state_path):
    """gzip `state_path` (a rotated log in <state_dir>/logs, from log_plan) beside itself (<path>.gz, the file's own mtime
    kept) and drop the plain one; the bytes freed, or None when it could not be done whole: a link, a file written while it
    was read, a write that failed. Nothing is left half."""
    import gzip
    path = state_path
    tmp = f"{state_path}.gz.{os.getpid()}.tmp"
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        with os.fdopen(fd, "rb") as src:
            st = os.fstat(src.fileno())
            if not stat.S_ISREG(st.st_mode):
                return None
            with open(tmp, "wb", opener=c.nofollow) as raw, gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=int(st.st_mtime)) as z:
                shutil.copyfileobj(src, z, 1 << 20)
            now = os.fstat(src.fileno())
        if (now.st_size, now.st_mtime_ns) != (st.st_size, st.st_mtime_ns):
            os.remove(tmp)  # written meanwhile: not a finished log
            return None
        os.utime(tmp, (st.st_atime, st.st_mtime))
        os.replace(tmp, path + ".gz")
        os.remove(path)
        return max(0, st.st_blocks * 512 - os.lstat(path + ".gz").st_blocks * 512)
    except OSError:
        with __import__("contextlib").suppress(OSError):
            os.remove(tmp)
        return None


def _run_item(state_path, do):
    """Do one planned step on `state_path` (a log under <state_dir>/logs or a runner cache file under ~/.cache/sampo, both
    local and never synced); the bytes it freed, or None when it was not done (gone meanwhile, held, failed)."""
    path = state_path
    if do == "gzip":
        return _gzip_file(state_path)
    st = _reg(path)
    if st is None:
        return None
    try:
        if do == "remove-lock":  # a lock somebody holds is not ours to unlink: take it first, then remove it
            fd = os.open(path, os.O_RDWR | getattr(os, "O_NOFOLLOW", 0))
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                os.remove(path)
            finally:
                os.close(fd)
        else:
            os.remove(path)
    except OSError:  # held (BlockingIOError), gone, or not ours
        return None
    return st.st_blocks * 512


def _stale(d, days):
    out = []
    for f in os.listdir(d) if os.path.isdir(d) else []:
        if f == "shadow.jsonl":  # T-0963 review: fm compact-output shadow's measurement, not a cache
            continue
        try:  # T-0839: a heartbeat its watcher removes between listdir and here
            if time.time() - os.path.getmtime(os.path.join(d, f)) > days * 86400:
                out.append(os.path.join(d, f))
        except OSError:
            pass
    return out


def aged_findings(apply, actions, log=None):
    """The derived folders pruned by age: statusline snapshots, compact-output texts (outputs_days), mail watcher heartbeats
    and long verbs' stack dumps (stacks_days). `log` collects (kind, path, bytes freed) of what --apply removed."""
    out = []
    state = c.state_dir()
    outs, stacks = cap("outputs_days"), cap("stacks_days")
    for kind, what, old, days in (
            ("old_snapshots", "old session file(s)",  # by-pid/ is pruned by SessionStart (T-0777). T-14177: snapshots,
             # claims, skill marks, read counters, and the folders a tripwire mark once made (4,300 on 2026-12-22)
             [f for f in _stale(os.path.join(state, "sessions"), SNAPSHOT_MAX_DAYS)
              if os.path.basename(f) != "by-pid" and not os.path.islink(f)], SNAPSHOT_MAX_DAYS),
            ("old_outputs", "sessions' compact-output full texts (T-0811)",
             _stale(os.path.join(state, "outputs"), outs) if outs is not None else [], outs),
            ("old_heartbeats", "mail watcher heartbeat(s) of ended sessions (T-0819)",  # a live one beats every 2 s;
             [f for f in _stale(os.path.join(state, "bus"), SNAPSHOT_MAX_DAYS)  # seen-<sid> stays: a resumed session's read mark
              if os.path.basename(f).startswith("watch-")], SNAPSHOT_MAX_DAYS),
            ("old_stacks", "long verbs' stack dumps (T-1405)",
             _stale(os.path.join(state, "logs", "stacks"), stacks) if stacks is not None else [], stacks)):
        if old:
            out.append(finding(None, kind, "action", f"{len(old)} {what} older than {days}d",
                               "delete (derived cache)", auto=True))
            if apply:
                for f in old:
                    t = _tree(f, time.monotonic() + 30) if log is not None else None
                    try:
                        shutil.rmtree(f) if os.path.isdir(f) else os.remove(f)
                    except OSError:  # gone meanwhile
                        continue
                    if log is not None:
                        log.append((kind, f, t[0] if t else 0))
                actions.append(("global", kind))
    return out


def cap_findings(apply, actions, log=None, now=None):
    """The age caps on the rotated logs and the test runner's cache, as tidy findings (T-5948). --apply gzips, drops."""
    out = []
    for kind, what, plan in (("cap_logs", "rotated log(s) in state/logs", log_plan(now)),
                             ("cap_run_cache", "test-runner cache file(s)", run_cache_plan(now))):
        if not plan:
            continue
        zipped = sum(1 for _, do, _ in plan if do == "gzip")
        out.append(finding(None, kind, "action",
                           f"{len(plan) - zipped} {what} past their age cap" + (f", {zipped} to gzip" if zipped else "")
                           + f" ({human(sum(b for _, _, b in plan))})", "gzip, then delete past the cap (derived)", auto=True))
        if apply:
            for path, do, _ in plan:
                freed = _run_item(path, do)
                if freed is not None and log is not None:
                    log.append((kind, path, freed))
            actions.append(("global", kind))
    return out


def apply_caps(projects):
    """T-5948: every cap, now: the age caps (aged_findings, cap_findings) and each project's lane cargo cap
    (lanes.prune_cargo_cache: the least recently used first, whoever owns it; nothing of a project is exempt or named).
    Run under each project's train lock taken without waiting: a train building holds it, so then nothing is taken
    ({deferred: True}). {deferred, why, freed (bytes), removed [(kind, path)], actions}. Never touches a project's record."""
    import contextlib
    res = {"deferred": False, "why": "", "freed": 0, "removed": [], "actions": []}
    log, actions = [], []
    with contextlib.ExitStack() as st:
        for p in projects:
            try:
                st.enter_context(lanes.train_lock(p, timeout=0))
            except c.LockTimeout:
                res.update(deferred=True, why=f"a train holds {p.slug}'s lock")
                return res
        aged_findings(True, actions, log)
        cap_findings(True, actions, log)
        for p in projects:
            try:
                r = lanes.prune_cargo_cache(p, deadline=time.monotonic() + lanes.AUTO_PRUNE_BUDGET_S)
            except Exception as e:  # one project's cache must not stop the rest
                res["why"] += f"{p.slug}: cargo cap not run ({type(e).__name__}) "
                continue
            log += [("cargo_lanes", name, size) for name, size in r["removed"]]
    res.update(freed=sum(b for _, _, b in log), removed=[(k, path) for k, path, _ in log],
               actions=[f"{k}:{v}" for k, v in actions])
    return res


def idle_caps(p):
    """T-5948: the land's idle pass: after a train ends, the caps (apply_caps for this project), at most once in
    CAPS_EVERY_S machine-wide (a stamp in the state folder; a deferred run leaves no stamp, so the next train end retries).
    None when the stamp is fresh; else apply_caps's answer, with what went logged as one event."""
    stamp = os.path.join(c.state_dir(), "caps.stamp")
    with __import__("contextlib").suppress(OSError):
        if time.time() - os.stat(stamp).st_mtime < CAPS_EVERY_S:
            return None
    res = apply_caps([p])
    if not res["deferred"]:
        with __import__("contextlib").suppress(OSError):
            c.write_atomic(stamp, f"{int(time.time())}\n")
        if res["removed"]:
            c.log_event(p, "caps_applied", data={"freed": res["freed"], "n": len(res["removed"])})
    return res


# ---------------------------------------------------------------- global checks

def check_global(apply, actions, plugins=False):
    """T-3423: hooks.log is rotated by hooks.log_error itself now (to hooks.log.1); the rotate_hooks_log finding below is
    mostly a fallback for direct appenders that bypass log_error."""
    home_claude = os.path.join(os.path.expanduser("~"), ".claude")
    out = _check_instructions(None, os.path.expanduser("~"), [os.path.join(home_claude, "CLAUDE.md")],
                              os.path.join(home_claude, "rules"), GLOBAL_MD_MAX)
    logs = os.path.join(c.state_dir(), "logs")
    for name, limit, kind in (("events.jsonl", EVENTS_ROTATE_BYTES, "rotate_events"),
                              (os.path.join("logs", "hooks.log"), HOOKS_LOG_ROTATE_BYTES, "rotate_hooks_log")):
        path = os.path.join(c.state_dir(), name)
        try:
            size = os.path.getsize(path)
        except OSError:
            continue
        if size <= limit:
            continue
        out.append(finding(None, kind, "action", f"{name} is {size // 1024} KB", "rotate into state/logs/", auto=True))
        if apply:
            os.makedirs(logs, exist_ok=True)
            stem, ext = os.path.basename(name).rsplit(".", 1)
            os.replace(path, os.path.join(logs, f"{stem}-{time.strftime('%Y%m%d-%H%M%S')}.{ext}"))
            open(path, "a").close()
            rotated = sorted(f for f in os.listdir(logs) if f.startswith(stem + "-"))
            for old in rotated[:-ROTATED_KEEP]:
                os.remove(os.path.join(logs, old))
            actions.append(("global", kind))
    out += aged_findings(apply, actions)
    out += cap_findings(apply, actions)
    out += _dead_projects(apply, actions)
    projects = os.path.join(home_claude, "projects")  # T-0856: shells Claude Code made for Foreman's child folders
    shells = [os.path.join(projects, d) for d in (os.listdir(projects) if os.path.isdir(projects) else [])
              if re.match(r"-(run-user-\d+|tmp)-fm-", d)
              and not any(files for _, _, files in os.walk(os.path.join(projects, d)))]
    if shells:
        out.append(finding(None, "child_shells", "action", f"{len(shells)} empty ~/.claude/projects folder(s) left by "
                           "Sampo's own claude -p runs", "delete (no files in them)", auto=True))
        if apply:
            for d in shells:
                shutil.rmtree(d, ignore_errors=True)
            actions.append(("global", "child_shells"))
    out += leftover_findings(apply, actions)
    out += scratch_findings(apply, actions)
    if plugins:
        out += _check_plugins()
    return out


def scratch_findings(apply, actions):
    """T-4735: trees in Sampo's own scratch root (~/.cache/sampo-scratch-<uid>/, or $XDG_CACHE_HOME; T-9185 moved it out of
    the temp root, and an earlier temp-root folder is still read) left by an owner that is gone (a killed
    train, a verify cut off). Each tree holds a lock beside it while its owner lives, so only a tree whose lock is free AND
    whose owner pid is gone is listed or removed (--apply: the folder, its git registration, its lock file). Nothing
    outside those roots is ever read, and a young tree with no lock yet is left alone."""
    found = c.scratch_leftovers()
    if not found:
        return []
    n = len(found)
    out = [finding(None, "scratch_leftovers", "action",
                   f"{n} scratch tree{'s' if n > 1 else ''} left by a Sampo run that is gone "
                   f"({c.joinmore([os.path.basename(f['path']) for f in found], 3)})",
                   "remove them (lock free, owner gone)", auto=True)]
    if apply:
        gone = c.scratch_sweep(found)
        actions.append(("global", f"scratch_leftovers:{len(gone)}"))
    return out


def leftover_findings(apply, actions, reader=None, kept=None):
    """T-4720: processes standing in a deleted test folder (/tmp/fmtest-*): a test's hook that outlived its run, looping
    (325 of them once added about 40 to the load average, which Sampo's load gate reads as a busy host). --apply ends
    them (SIGTERM, then SIGKILL). They are found by where they stand, never by name; only this user's, never this
    process or its ancestors, never one with a terminal (a person's shell: listed apart, left alone) and never one in
    another mount namespace (a sandbox's own /tmp). `reader` returns [(pid, folder)] and `kept` is [(pid, folder,
    command)] (tests name their own children; None reads the machine)."""
    from sampo import lanes as slanes
    if reader is None:
        note = {}
        found = slanes.deleted_test_procs(note=note)
        kept = [(pid, f, comm) for pid, (f, comm, tty) in sorted(note.items()) if tty]
        read = slanes.deleted_test_procs
    else:
        read, found = reader, reader()
    out = []
    if found:
        folders = {slanes.test_folder(f) or f for _, f in found}
        n = len(found)
        out.append(finding(None, "leftover_procs", "action",
                           f"{n} process{'es' if n > 1 else ''} standing in {len(folders)} deleted test folder"
                           f"{'s' if len(folders) > 1 else ''}", "end them (SIGTERM, then SIGKILL)", auto=True))
        if apply:  # T-6231: a leftover an earlier run started is not this process's child, so kill_other signals it, and only
            # while still_ours approves it, read again before each signal (kill_other with no ok signals nothing: fail closed)
            from sampo import killsafe
            sent = slanes.end_procs(read, kill=killsafe.kill_other,
                                    ok=lambda pid: slanes.still_ours(pid, slanes.gone_test_folder))
            if sent:  # the record names only what was signalled: a pid still_ours refused is not an action taken
                actions.append(("global", "leftover_procs"))
    if kept:
        shown = ", ".join(f"{pid} {comm}".strip() for pid, _, comm in kept[:5]) + (", ..." if len(kept) > 5 else "")
        out.append(finding(None, "leftover_procs_kept", "info",
                           f"{len(kept)} process{'es' if len(kept) > 1 else ''} with a terminal "
                           f"{'stand' if len(kept) > 1 else 'stands'} in deleted test folders (left alone): {shown}",
                           "end them yourself if they are not in use", auto=False))
    return out


def _dead_projects(apply, actions):
    """T-2091: a project whose root folder is gone. Under a temp dir it was a throwaway trial: --apply moves its state
    to state/archive/projects/ (nothing deleted). Anywhere else the folder may only be unplugged or moved: reported."""
    import tempfile
    temps = {os.path.realpath(d) for d in ("/tmp", "/var/tmp", tempfile.gettempdir())}
    out = []
    for p, _ in c.all_projects():
        if os.path.isdir(p.root):
            continue
        root = os.path.realpath(p.root)
        temp = any(os.path.commonpath([root, t]) == t for t in temps)
        out.append(finding(None, "dead_project", "action" if temp else "warn", f"{p.slug} {c.plain(p.root)} is gone",
                           "move its state to state/archive/projects/" if temp else
                           "folder moved or unplugged? fm tidy leaves it", auto=temp))
        if apply and temp:
            dest = os.path.join(c.state_dir(), "archive", "projects", p.slug)
            if os.path.exists(dest):
                dest += time.strftime("-%Y%m%d-%H%M%S")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            try:
                shutil.move(os.path.join(c.projects_dir(), p.slug), dest)
            except OSError:  # another tidy moved it first
                continue
            actions.append(("global", f"dead_project {p.slug}"))
    return out


def _check_plugins():
    import subprocess
    out = []
    try:
        listing = json.loads(subprocess.run(["claude", "plugin", "list", "--json"], capture_output=True, text=True,
                                            timeout=60).stdout or "[]")
    except (OSError, ValueError, subprocess.SubprocessError):
        return [finding(None, "plugins", "info", "could not run `claude plugin list --json`")]
    for pl in listing:
        pid = pl.get("id", "")
        name = pid.split("@")[0]
        if not pl.get("enabled", True):
            continue
        if name not in KNOWN_PLUGINS:
            out.append(finding(None, "plugin_unclassified", "warn", f"{pid} isn't classified in BUILD_PROMPT §4.6",
                               "map it to a lifecycle stage, scope it to projects, or disable it"))
        if name in LSP_BINARIES and not shutil.which(LSP_BINARIES[name]):
            out.append(finding(None, "plugin_lsp_missing", "warn", f"{pid} is enabled but `{LSP_BINARIES[name]}` isn't on PATH",
                               f"install the server or: claude plugin disable {pid}"))
        try:
            details = subprocess.run(["claude", "plugin", "details", pid], capture_output=True, text=True, timeout=60).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        m = re.search(r"Always-on:\s+~?([\d,.]+k?) tok", details)
        if m:
            out.append(finding(None, "plugin_footprint", "info", f"{pid}: ~{m.group(1)} always-on tokens"))
    return out


# ---------------------------------------------------------------- footprint (T-5951)

REPORT_BUDGET_S = 60.0  # sampo tidy --report: one clock for the whole sizing; what it could not size is named
REPORT_BUDGET_MAX_S = 3600.0
TEXT_ITEMS = 5  # items the text report lists under a row (the biggest, then "+K more"); the JSON keeps every one


def _tree(path, deadline):
    """(bytes, files, newest mtime of a file) of `path` and everything below it, the path's own blocks counted; None when
    `deadline` (a time.monotonic() value) passes first. The walk is lanes.dir_bytes: allocated blocks, a hard-linked file
    once, a link sized as a link and never followed, a folder that can't be read counts as empty, a clock check per folder
    and every WALK_CHECK_EVERY entries. A path that is gone is empty."""
    if time.monotonic() >= deadline:
        return None
    try:
        st = os.lstat(path)
    except OSError:
        return 0, 0, 0.0
    own = st.st_blocks * 512
    if not stat.S_ISDIR(st.st_mode):
        reg = stat.S_ISREG(st.st_mode)
        return own, int(reg), st.st_mtime if reg else 0.0
    got = lanes.dir_bytes(path, deadline, detail=True)
    return None if got is None else (own + got[0], got[1], got[2])


def _names(root, deadline):
    """(names, complete) of the entries directly in the real folder `root`, scandir with the clock checked every
    WALK_CHECK_EVERY entries: complete False when the deadline cut the listing short. None when `root` is not a real
    folder (a link is never followed) or can't be read."""
    try:
        if not stat.S_ISDIR(os.lstat(root).st_mode):
            return None
        out = []
        with os.scandir(root) as it:
            for e in it:
                if len(out) % lanes.WALK_CHECK_EVERY == 0 and time.monotonic() >= deadline:
                    return sorted(out), False
                out.append(e.name)
        return sorted(out), True
    except OSError:
        return None


def _item(path, tree, owner):
    return {"path": path, "bytes": tree[0] if tree else None, "newest": (tree[2] or None) if tree else None, "owner": owner}


def _entry_items(root, deadline, owner, pick=None):
    """[item] of each entry directly in the folder `root` (`pick(path)` keeps some; `owner` is a text or a function of the
    entry's name), `bytes` None for an entry the deadline cut off, and one such item for a listing it cut short. None when
    `root` is not a real folder (a link is never followed)."""
    got = _names(root, deadline)
    if got is None:
        return None
    names, whole = got
    out = []
    for n in names:
        path = os.path.join(root, n)
        if pick is not None and not pick(path):
            continue
        out.append(_item(path, _tree(path, deadline), owner(n) if callable(owner) else owner))
    if not whole:
        out.append(_item(os.path.join(root, "..."), None, "the rest of the listing (time ran out)"))
    return out


def _row(kind, owner, cap, items, frees=None, frees_known=True):
    """One kind's row. `frees`: what the cap would free (None: no cap); `frees_known` False when that sum is itself a
    guess a deadline or an unreadable view cut short."""
    items = sorted(items, key=lambda i: (i["bytes"] is None, -(i["bytes"] or 0), i["path"]))
    left = sum(1 for i in items if i["bytes"] is None)
    newest = max([i["newest"] for i in items if i["newest"]] or [0.0]) or None
    return {"kind": kind, "bytes": sum(i["bytes"] or 0 for i in items), "count": len(items), "newest": newest,
            "owner": owner, "cap": cap, "frees": frees, "complete": left == 0 and frees_known, "unsized": left,
            "items": items}


def _old_bytes(root, deadline, days, skip=()):
    """(bytes, complete) of the entries directly in `root` last written more than `days` ago (what a tidy removal takes)."""
    got = _names(root, deadline)
    if got is None:
        return 0, True
    names, ok = got
    cut, total = time.time() - days * 86400, 0
    for n in names:
        path = os.path.join(root, n)
        try:
            if n in skip or os.lstat(path).st_mtime >= cut:
                continue
        except OSError:
            continue
        t = _tree(path, deadline)
        if t is None:
            ok = False
        else:
            total += t[0]
    return total, ok


def _folder_row(kind, root, deadline, owner, cap, old=None, pick=None, item_owner=None):
    items = _entry_items(root, deadline, item_owner or owner, pick)
    if items is None:
        return []
    frees, known = old(deadline) if old else (None, True)
    return [_row(kind, owner, cap, items, frees, known)]


def _roots_row(kind, roots, deadline, owner, cap, pick=None):
    """One row over several folders (a SAMPO_CARGO_ROOT set later leaves the folders made before it where they were):
    [] when none of them is a real folder."""
    items, found = [], False
    for root in roots:
        got = _entry_items(root, deadline, owner, pick)
        if got is not None:
            found, items = True, items + got
    return [_row(kind, owner, cap, items)] if found else []


def _briefs(p):
    """The project's briefs, [] when they can't be read (a broken record loses the owners, not the report)."""
    try:
        return c.load_briefs(p)
    except Exception:
        return []


def _lane_owners(briefs):
    """{real path of a lane folder: the task that names it} from the project's briefs: an open task is preferred, a
    closed one is marked."""
    out = {}
    for b in sorted(briefs, key=lambda b: b.status in c.CLOSED, reverse=True):
        if b.meta.get("lane"):
            out[os.path.realpath(b.meta["lane"])] = f"{b.id}{' (closed)' if b.status in c.CLOSED else ''}"
    return out


def _cargo_rows(p, deadline, briefs):
    """The project's lane cargo folders (what the cap prunes), sized once and handed to the cap's own dry run for what it
    would free; and whatever else sits beside them (the gate's folders)."""
    owners = _lane_owners(briefs)
    root = lanes._lanes_root(p.slug)
    if root is None:
        return []
    items, infos = [], {}
    for _, path in lanes._lane_folders(root):
        lane = lanes._lane_marker(path)
        tid = owners.get(os.path.realpath(lane)) if lane else None
        who = (f"lane {os.path.basename(lane)}" if lane else "no lane marker") + (f" ({tid})" if tid else "") \
            + (" (lane gone)" if lane and not os.path.exists(lane) else "")
        try:
            info, size = lanes._cache_tree(path, deadline)
        except lanes._SizingOut:
            items.append(_item(path, None, who))
            continue
        used = info.get(path, (0, 0.0, True))[1]
        infos[path] = (size, used)
        items.append(_item(path, (size, 0, used), who))
    rows = []
    if items:
        cap, frees, known, why = None, None, False, ""
        if len(infos) == len(items):  # every folder sized: the cap's dry run reads nothing again, removes nothing
            res = lanes.prune_cargo_cache(p, dry=True, deadline=deadline, sized=(infos, sum(v[0] for v in infos.values())))
            cap, why = res["cap"], res["why"]
            if not (res.get("out_of_time") or (why and not res["removed"])):
                frees, known = sum(b for _, b in res["removed"]), True
        text = f"cap {human(cap)}" if cap is not None else "cap unread"
        if why:
            text += f"; {why}"
        rows.append(_row("cargo_lanes", p.slug, text, items, frees, known))
    rows += _folder_row("cargo_gate", root, deadline, p.slug, "no cap", pick=lambda x: not lanes.LANE_FOLDER.match(os.path.basename(x)))
    return rows


def _worktree_rows(p, deadline, briefs):
    """The project's lane worktrees (<repo>.lanes/*, <repo>/.claude/worktrees/*) with what a finished lane frees."""
    owners = _lane_owners(briefs)
    main = c.main_worktree(p.root) or p.root
    if not os.path.isdir(main):
        return []
    real = os.path.realpath(main)
    items = []
    for home in (real + ".lanes", os.path.join(real, ".claude", "worktrees")):
        items += _entry_items(home, deadline, lambda n, home=home: owners.get(os.path.realpath(os.path.join(home, n))) or "no task",
                              pick=lambda x: os.path.isdir(x) and not os.path.islink(x)) or []
    if not items:
        return []
    # what tidy --apply takes is finished_findings' set: a done lane's worktree goes with its task (stale), not here
    done = lanes.finished(p, briefs, budget=max(0.0, deadline - time.monotonic()))
    takes = [r for r in done if r["kind"] != "done_lane"]
    known = time.monotonic() < deadline and all(r["bytes"] is not None for r in takes)  # a spent clock: the scan is partial
    return [_row("lane_worktrees", p.slug, "finished lanes go with sampo tidy --apply", items,
                 sum(r["bytes"] or 0 for r in takes), known)]


def _backup_frees(d, deadline):
    """(bytes, complete) of the backups tidy removes: all but the newest BACKUP_KEEP archives in `d`."""
    got = _names(d, deadline)
    if got is None:
        return 0, True
    names, ok = got
    total = 0
    for f in [f for f in names if f.endswith(".tar.gz")][:-BACKUP_KEEP]:
        try:
            total += os.lstat(os.path.join(d, f)).st_blocks * 512
        except OSError:
            pass
    return total, ok


def _record_rows(p, deadline):
    """The project's own state folder: its backups (all but the newest BACKUP_KEEP go at the next tidy --apply) and the
    rest of it (the record: briefs, ledger, views, research)."""
    d = os.path.join(p.dir, "backups")
    return (_folder_row("project_record", p.dir, deadline, p.slug, "no cap", pick=lambda x: os.path.basename(x) != "backups")
            + _folder_row("project_backups", d, deadline, p.slug, f"the newest {BACKUP_KEEP} are kept",
                          old=lambda dl: _backup_frees(d, dl)))


def _run_cache_rows(projects, deadline):
    """The test runner's cache (one file per repo, named by a hash of its git common dir), each file owned by the project
    whose repo it is."""
    import hashlib
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    keys = {}
    for p in projects:
        if time.monotonic() >= deadline:
            break
        dot = os.path.join(p.root, ".git")
        common = os.path.realpath(dot) if os.path.isdir(dot) else \
            (c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir", fail=None) if os.path.isdir(p.root) else None)
        if common:
            keys[hashlib.sha1(os.fsencode(os.path.realpath(common.strip()))).hexdigest()[:16]] = p.slug
    who = lambda n: f"project {keys[n.split('.')[0]]}" if n.split(".")[0] in keys else "no project here"
    return _folder_row("run_cache", os.path.join(base, "sampo", "run-cache"), deadline, "sampo check (the test runner)",
                       _cap_text(f"files unused for {cap('run_cache_days')}d go with tidy --apply", "run_cache_days"),
                       old=lambda dl: (sum(b for _, _, b in run_cache_plan()), True), item_owner=who)


def _cap_text(text, name):
    return text if cap(name) is not None else f"{name} cap is off"


def _logs_frees(deadline):
    """What the log caps free: stack dumps past stacks_days, and the rotated logs' gzip/removal (log_plan)."""
    days = cap("stacks_days")
    stack, ok = (_old_bytes(os.path.join(c.state_dir(), "logs", "stacks"), deadline, days) if days is not None else (0, True))
    return stack + sum(b for _, _, b in log_plan()), ok


def _cargo_homes(state):
    """Every folder cargo-lanes folders may sit in: the lanes' home now (SAMPO_CARGO_ROOT), and the cache folder made
    before a root setting. The retired cargo-target folder is not one of them: state_cache counts it whole, registered
    projects' folders included, so no folder is counted twice or in no row (T-6710 review)."""
    homes = (c.cargo_lanes_home(), os.path.join(state, "cache", c.CARGO_LANES))
    return list(dict.fromkeys(os.path.normpath(h) for h in homes))


def _machine_units(projects):
    """[(weight, kind, function of a deadline -> rows)] of the folders that belong to no one project."""
    state = c.state_dir()
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    registered = {p.slug for p, _ in c.all_projects()}
    claimed = {"projects", "outputs", "logs", "snapshots", "ward-index", "lib-sources", "cache"}
    return [
        (2, "outputs", lambda d: _folder_row("outputs", os.path.join(state, "outputs"), d, "sessions' compact-output texts",
                                             _cap_text(f"older than {cap('outputs_days')}d go with tidy --apply", "outputs_days"),
                                             old=lambda dl: _old_bytes(os.path.join(state, "outputs"), dl, cap("outputs_days"),
                                                                       skip=("shadow.jsonl",))
                                             if cap("outputs_days") is not None else (None, True))),
        (1, "logs", lambda d: _folder_row("logs", os.path.join(state, "logs"), d, "hooks and long verbs",
                                          f"stack dumps older than {cap('stacks_days')}d, rotated logs gzipped after "
                                          f"{cap('logs_gzip_days')}d and dropped after {cap('logs_days')}d: tidy --apply, the land's idle time",
                                          old=_logs_frees)),
        (1, "snapshots", lambda d: _folder_row("snapshots", os.path.join(state, "snapshots"), d, "sampo upgrade and rollback",
                                               "rollback keeps the newest few of each kind; tidy takes none")),
        (1, "ward_index", lambda d: _folder_row("ward_index", os.path.join(state, "ward-index"), d, "the guard's ward index", "no cap")),
        (1, "lib_sources", lambda d: _folder_row("lib_sources", os.path.join(state, "lib-sources"), d, "sampo lib", "no cap")),
        (1, "run_cache", lambda d: _run_cache_rows(projects, d)),
        (3, "plugin_cache", lambda d: _folder_row("plugin_cache", os.path.join(os.path.expanduser("~"), ".claude", "plugins", "cache"),
                                                  d, "Claude Code's plugin installs", "no cap")),
        (4, "user_cache", lambda d: _folder_row("user_cache", os.path.join(base, "sampo"), d, "the user's cache folder for sampo",
                                                "no cap", pick=lambda x: os.path.basename(x) != "run-cache")),
        (6, "cargo_lanes_orphan", lambda d: _roots_row("cargo_lanes_orphan", _cargo_homes(state), d,
                                                       "no registered project", "no cap",
                                                       pick=lambda x: os.path.basename(x) not in registered)),
        (2, "state_cache", lambda d: _folder_row("state_cache", os.path.join(state, "cache"), d, "sampo's derived caches", "no cap",
                                                 pick=lambda x: os.path.basename(x) != c.CARGO_LANES)),
        (3, "state_other", lambda d: _folder_row("state_other", state, d, "sampo's own state", "no cap",
                                                 pick=lambda x: os.path.basename(x) not in claimed)),
    ]


def footprint(projects: list, budget: float = REPORT_BUDGET_S) -> dict:
    """T-5951: the disk Sampo's own paths hold, per project and for the machine: each kind's bytes, count (items), newest
    use, owner, its cap and what the cap would free, plus totals by kind. Read-only: nothing is removed, no process is
    touched. One clock of `budget` seconds covers it all, split by weight across the units (time a unit leaves unused
    goes to the next); a unit or an item the clock cut off is named in `unsized`, its bytes a lower bound. Sizes are
    allocated blocks, links never followed."""
    t0 = time.monotonic()
    end = t0 + max(0.0, budget)
    units = []  # (weight, owner slug or None, kind, function of a deadline -> rows)
    for p in projects:
        memo = []  # the project's briefs: read once, by the first unit that needs them, then handed to the others
        briefs = lambda p=p, memo=memo: (memo.append(_briefs(p)) if not memo else None) or memo[0]
        units += [(10, p.slug, "cargo_lanes", lambda d, p=p, b=briefs: _cargo_rows(p, d, b())),
                  (3, p.slug, "lane_worktrees", lambda d, p=p, b=briefs: _worktree_rows(p, d, b())),
                  (2, p.slug, "project_record", lambda d, p=p: _record_rows(p, d))]
    units += [(w, None, kind, fn) for w, kind, fn in _machine_units(projects)]
    left_weight, unsized, rows_by = sum(u[0] for u in units), [], {}
    for weight, slug, kind, fn in units:
        now = time.monotonic()
        share = max(0.0, end - now) * weight / left_weight
        left_weight -= weight
        label = slug or "machine"
        if end - now <= 0:
            unsized.append(f"{kind} ({label}): not looked at")
            continue
        try:
            rows = fn(now + share)
        except Exception as e:  # one unit's trouble must not lose the rest of the report
            unsized.append(f"{kind} ({label}): could not be read ({type(e).__name__})")
            continue
        for r in rows:
            if r["unsized"]:
                unsized.append(f"{r['kind']} ({label}): {r['unsized']} of {r['count']} not sized")
            elif not r["complete"]:
                unsized.append(f"{r['kind']} ({label}): what its cap frees is not known")
        rows_by.setdefault(slug, []).extend(rows)
    order = lambda rows: sorted(rows, key=lambda r: (-r["bytes"], r["kind"]))
    projects_out = sorted(({"slug": p.slug, "bytes": sum(r["bytes"] for r in rows_by.get(p.slug, [])),
                            "rows": order(rows_by.get(p.slug, []))} for p in projects), key=lambda x: (-x["bytes"], x["slug"]))
    machine = rows_by.get(None, [])
    every = [r for x in projects_out for r in x["rows"]] + machine
    kinds = {}
    for r in every:
        k = kinds.setdefault(r["kind"], {"kind": r["kind"], "bytes": 0, "count": 0, "frees": None})
        k["bytes"] += r["bytes"]
        k["count"] += r["count"]
        if r["frees"] is not None:
            k["frees"] = (k["frees"] or 0) + r["frees"]
    return {"budget_s": budget, "elapsed_s": round(time.monotonic() - t0, 2),
            "kinds": sorted(kinds.values(), key=lambda k: (-k["bytes"], k["kind"])),
            "machine": {"bytes": sum(r["bytes"] for r in machine), "rows": order(machine)},
            "projects": projects_out, "total_bytes": sum(r["bytes"] for r in every),
            "total_frees": sum(r["frees"] or 0 for r in every), "unsized": unsized}


def _ago(t, now):
    if not t:
        return "-"
    s = max(0, now - t)
    return f"{int(s // 60)}m" if s < 3600 else f"{int(s // 3600)}h" if s < 172800 else f"{int(s // 86400)}d"


def render_footprint(r: dict) -> str:
    """The text of `sampo tidy --report`: totals by kind, then each project's rows and the machine's, each row with its
    TEXT_ITEMS biggest paths (size, newest use, owner) and "+K more" (the JSON has every one)."""
    now = time.time()
    shown = lambda x: [f"      {human(i['bytes']) if i['bytes'] is not None else '?':>10} {_ago(i.get('newest'), now):>7}  "
                       f"{i['owner']}  {i['path']}" for i in x.get("items", [])[:TEXT_ITEMS]] \
        + ([f"      +{len(x['items']) - TEXT_ITEMS} more"] if len(x.get("items", [])) > TEXT_ITEMS else [])
    frees = lambda x: "-" if x is None else human(x)
    head = f"{'kind':<20} {'n':>5} {'size':>10} {'newest':>7} {'frees':>10}  owner / cap"
    row = lambda x: (f"{x['kind']:<20} {x['count']:>5} {human(x['bytes']):>10} {_ago(x.get('newest'), now):>7} "
                     f"{frees(x['frees']):>10}" + (f"  {x['owner']} / {x['cap']}" if "owner" in x else "")
                     + ("" if x.get("complete", True) else "  (not fully sized)"))
    out = [f"Sampo footprint: {human(r['total_bytes'])} in {len(r['projects'])} project(s) and the machine; the caps would "
           f"free {human(r['total_frees'])} (read in {r['elapsed_s']}s of {r['budget_s']:g}s)", "", "By kind", head]
    out += [row(k) for k in r["kinds"]]
    out += [f"{'Total':<20} {'':>5} {human(r['total_bytes']):>10} {'':>7} {human(r['total_frees']):>10}"]
    for title, section in [(f"Project {x['slug']}", x) for x in r["projects"]] + [("Machine", r["machine"])]:
        out += ["", f"{title}: {human(section['bytes'])}"]
        for x in section["rows"]:
            out += ["  " + row(x)] + shown(x)
        out += [] if section["rows"] else ["  (nothing found)"]
    if r["unsized"]:
        out += ["", "Could not size (the time budget ran out; sizes above are lower bounds):"] + [f"  {u}" for u in r["unsized"]]
    return "\n".join(out)


# ---------------------------------------------------------------- command

def cmd_tidy(args):
    from sampo import cli
    captures = getattr(args, "captures_only", False)
    if captures and (args.all or args.lanes_only or args.plugins or args.report or args.budget is not None):
        raise cli.UsageError("--captures-only reviews one project. Use it alone or with --apply and --json.")
    caches = getattr(args, "caches_only", False)  # T-14698
    if caches and any(getattr(args, k, None) for k in ("captures_only", "lanes_only", "plugins", "report", "budget")):
        raise cli.UsageError("--caches-only prunes build folders. Use it alone or with --all, --apply and --json.")
    if getattr(args, "report", False) or getattr(args, "budget", None) is not None:
        if not getattr(args, "report", False) or args.apply:
            print("sampo tidy --report only reads (no --apply); --budget belongs to --report", file=sys.stderr)
            return 2
        budget = REPORT_BUDGET_S if args.budget is None else min(REPORT_BUDGET_MAX_S, max(0.0, args.budget))
        rep = footprint([p for p, _ in c.all_projects()], budget)
        print((json.dumps(rep, indent=2, ensure_ascii=False) if args.json else render_footprint(rep)).encode("utf-8", "replace").decode("utf-8"))  # T-14068
        return 0
    projects = [p for p, _ in c.all_projects()] if args.all else [cli.resolve(args)]
    actions, findings = [], []
    lanes = getattr(args, "lanes_only", False)  # T-1071: what fm night runs: nothing but closed tasks' lanes
    finished = getattr(args, "finished", False)  # T-13538: the disk keeper's sweep: finished lanes' clean worktrees, alone
    for p in projects:
        if captures:
            findings, counts, saved = capture_review(p, args.apply)
            if saved:
                actions.append(("capture_review", p.slug))
        elif caches:
            from sampo import lanes as slanes
            findings += slanes.cargo_cache_findings(p, args.apply, actions, finding)
        elif getattr(args, "queue", False):  # T-6921: the night's queue step (lanes-only skips check_project)
            findings += _sweep_queue(p, args.apply, actions)
        elif lanes:
            from sampo import lanes as slanes
            findings += slanes.stale(p, c.load_briefs(p), args.apply, actions, finding)
        elif finished:
            from sampo import lanes as slanes
            findings += slanes.finished_findings(p, c.load_briefs(p), args.apply, actions, finding)
        else:
            findings += check_project(p, args.apply, actions)
    if not (lanes or captures or caches or finished or getattr(args, "queue", False)):
        findings += check_global(args.apply, actions, plugins=getattr(args, "plugins", False))
    report = {"applied": bool(args.apply), "projects": [p.slug for p in projects], "findings": findings,
              "actions": [f"{k}:{v}" for k, v in actions]}
    if captures:
        report["stale_captures"] = counts
    if args.json:
        c.print_json(report, indent=2)  # T-14068, T-14908: a lone surrogate prints
        return
    if not findings:
        print("Tidy: nothing to do.")
        return
    order = {"action": 0, "warn": 1, "info": 2}
    for f in sorted(findings, key=lambda f: (order[f["severity"]], f["project"] or "", f["kind"], -(f.get("bytes") or 0))):
        mark = {"action": "DONE" if args.apply else "APPLY", "warn": "DECIDE", "info": "info"}[f["severity"]]
        print(f"{mark:6} [{f['project'] or 'global'}] {f['kind']}: {f['detail']}" + (f"  → {f['fix']}" if f["fix"] else ""))
    if not args.apply and any(f["auto"] for f in findings):
        print("Dry run. `fm tidy --apply` performs the APPLY items (archives first, never deletes user requests).")
