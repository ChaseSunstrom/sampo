"""Offline file discovery replay. No model calls, checkout changes or access to commit bodies.

Use each parent's tracked paths, its recent path history and the next commit's subject.
Score against paths modified in that commit, excluding generated task mirrors and new files.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

from sampo import smith_context as context

ROOT = Path(__file__).resolve().parents[1]
REVISION = "38024ef90f862c9789cd6d08de8f361d727a2dd8"
COUNT = 100
CUTS = (20, 50, 100, 200)
METHODS = ("git", "without_state", "recent", "request", "combined")
SOURCE = (".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".css", ".html", ".sh")


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT).decode("utf-8")


def names(*args):
    result = git(*args)
    if result and not result.endswith("\0"):
        raise ValueError("incomplete path list")
    return result.split("\0")[:-1]


def history(skip):
    commits = git("rev-list", "--first-parent", "--no-merges", f"--max-count={COUNT}", f"--skip={skip}", REVISION).splitlines()
    if len(commits) != COUNT or git("rev-parse", "--is-shallow-repository").strip() != "false":
        raise ValueError("replay needs the full pinned history")
    for sha in commits:
        subject = git("show", "--no-show-signature", "--no-patch", "--format=%s", sha).strip()
        parent = sha + "^"
        changed = names("diff-tree", "-r", "-z", "--name-only", "--no-renames", "--diff-filter=M", parent, sha)
        targets = {p for p in changed if p.endswith(SOURCE) and not p.startswith(".sampo/")}
        if targets:
            yield subject, names("ls-tree", "-r", "-z", "--name-only", parent), names(*context.history_args(parent)), targets


def summarize(rows):
    totals = dict(requests=0, multi=0, paths=0)
    methods = {method: {str(n): dict(paths=0, any=0, all=0, all_multi=0) for n in CUTS}
               for method in METHODS}
    for subject, tracked, recent, targets in rows:
        multi = len(targets) > 1
        totals["requests"] += 1
        totals["paths"] += len(targets)
        totals["multi"] += int(multi)
        # Two controls isolate gains from just hiding metadata or just listing recent work.
        ordinary = [p for p in tracked if not p.startswith(".sampo/")]
        tracked_set = set(ordinary)
        counts = Counter(p for p in recent[:context.HISTORY_PATHS] if p in tracked_set)
        by_frequency = [p for p, _ in counts.most_common()] + [p for p in ordinary if p not in counts]
        ranked = context.ordered(tracked, subject)
        combined = context.ordered(tracked, subject, recent)
        for method, paths in (("git", tracked), ("without_state", ordinary), ("recent", by_frequency),
                              ("request", ranked), ("combined", combined)):
            for n in CUTS:
                row = methods[method][str(n)]
                found = len(targets.intersection(paths[:n]))
                row["paths"] += found
                row["any"] += int(found > 0)
                row["all"] += int(found == len(targets))
                row["all_multi"] += int(multi and found == len(targets))
    return dict(totals=totals, **methods)


def report():
    return dict(revision=REVISION, commits_per_group=COUNT,
                ranker=hashlib.sha256(Path(context.__file__).read_bytes()).hexdigest(),
                development=summarize(history(0)), earlier=summarize(history(COUNT)),
                check=summarize(history(2 * COUNT)))


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
