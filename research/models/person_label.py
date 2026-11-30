"""T-8221 (T-2983 step 2): a person-only label for the ledger surprise kill test.

A positive is a task whose merge a person reverted. Git revert commits made by Sampo's own postmerge loop are not a person's:
they are recognised by the reverted sha, which the ledger records in its postmerge and lane revert events.
"""
import os
import re
import subprocess

AUTOMATIC = ('postmerge_revert_waiting', 'postmerge_revert_unstuck', 'lane_revert_conflict')
AUTOMATIC_WHY = ('red after merge',)   # lane_reopened_by_revert is also written for a hand revert: only Sampo's red-after-merge reopen counts
SHA_RE = re.compile(r'This reverts commit ([0-9a-f]{7,40})')
TASK_RE = re.compile(r'T-\d{3,5}')
MIN_POSITIVES = 10   # test-split positives needed before a precision reading means anything (decision, see the note)


def automatic_revert_shas(ledger_rows):
    """The shas Sampo's own revert events name (full or short in the ledger)."""
    out = set()
    for r in ledger_rows:
        data = r.get('data') or {}
        automatic = r.get('event') in AUTOMATIC or (
            r.get('event') == 'lane_reopened_by_revert' and str(data.get('why', '')).startswith(AUTOMATIC_WHY))
        sha = data.get('sha')
        if automatic and sha:
            out.add(sha)
    return out


def _automatic(sha, auto):
    return any(sha.startswith(a) or a.startswith(sha) for a in auto)


def human_reverted_tasks(commits, auto):
    """Tasks named by a revert commit that no Sampo revert event produced. commits: dicts with subject and body."""
    tasks = set()
    for c in commits:
        subject = c.get('subject', '')
        body = c.get('body', '')
        if not subject.startswith('Revert'):
            continue
        m = SHA_RE.search(body)
        if m and _automatic(m.group(1), auto):
            continue
        t = TASK_RE.search(subject) or TASK_RE.search(body)
        if t:
            tasks.add(t.group(0))
    return tasks


def load_commits(repo, ref='foreman/build'):
    """Commits on the trunk ref (foreman/build, Sampo's trunk; main if that is missing), git history only, no GIT_* env."""
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    out = subprocess.run(['git', '-C', repo, 'rev-parse', '--verify', '--quiet', ref], capture_output=True, text=True, env=env, timeout=60)
    if out.returncode != 0:
        ref = 'main'
    out = subprocess.run(['git', '-C', repo, 'log', '--format=%s%x1f%b%x1e', ref],
                         capture_output=True, text=True, check=True, env=env, timeout=120).stdout
    commits = []
    for rec in out.split('\x1e'):
        if '\x1f' not in rec:
            continue
        subject, body = rec.split('\x1f', 1)
        commits.append({'subject': subject.strip('\n'), 'body': body})
    return commits


def person_only_verdict(precision, base, test_positives):
    """Bar: precision at 10% recall at least 0.5 and at least the base rate + 0.2, on enough test positives."""
    if precision is None or test_positives < MIN_POSITIVES:
        return 'NOT-YET (underpowered)'
    return 'PASS' if precision >= max(0.5, base + 0.2) else 'NOT-YET'
