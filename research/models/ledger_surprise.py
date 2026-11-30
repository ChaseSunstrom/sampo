import json, math, collections, datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import person_label
P = os.path.expanduser('~/.claude/foreman/state/projects/foreman-4a056f/ledger.jsonl')
# LABEL=refix (default, the T-2983 label: file overlap within 14 days, or any revert event) or LABEL=person (T-8221: a person's reverts only)
LABEL = os.environ.get('LABEL', 'refix')
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REFIX_DAYS = int(os.environ.get("REFIX_DAYS", "14"))
rows = []
for line in open(P, errors='replace'):
    try:
        rows.append(json.loads(line))
    except Exception:
        pass
rows.sort(key=lambda r: r.get('ts', ''))
done = {}          # task -> (ts, data) for the last task_done
files = collections.defaultdict(set)   # task -> files touched
ftime = collections.defaultdict(list)  # task -> [(ts, file)]
cnt = collections.defaultdict(lambda: collections.Counter())  # task -> event counts before its done
snap = {}  # task -> files touched before its first done (features use only this)
reverted = set()
for r in rows:
    t, e = r.get('task'), r.get('event')
    if not t:
        if e in ('postmerge_revert_waiting', 'postmerge_revert_unstuck', 'lane_reopened_by_revert', 'lane_revert_conflict'):
            pass
        continue
    if e == 'touched':
        f = (r.get('data') or {}).get('file')
        if f:
            files[t].add(f)
            ftime[t].append((r['ts'], f))
    if e in ('task_done',):
        if t not in done:
            done[t] = (r['ts'], r.get('data') or {}, dict(cnt[t]))
            snap[t] = set(files[t])  # features known at close: touches up to its first done only
    if e in ('guard_block', 'gate_refused', 'audit', 'evidence', 'checkpoint', 'pilot_lens', 'step_edit', 'finding'):
        cnt[t][e] += 1
    if e in ('lane_reopened_by_revert', 'postmerge_revert_waiting', 'lane_revert_conflict'):
        reverted.add(t)
# positives: a later FIX task closed within REFIX_DAYS touching the same file (file overlap, not a person's re-fix), or the task itself reverted
def day(ts):
    return datetime.datetime.strptime(ts, '%Y-%m-%dT%H:%M:%SZ')
human = person_label.human_reverted_tasks(person_label.load_commits(REPO), person_label.automatic_revert_shas(rows)) if LABEL == 'person' else set()
fix_tasks = [(tid, ts, d) for tid, (ts, d, _) in done.items() if (d.get('type') or '') == 'FIX']
units = []
for tid, (ts, d, c) in done.items():
    if not ts:
        continue
    if LABEL == 'person':
        pos = tid in human
    else:
        pos = tid in reverted
    if not pos and files[tid] and LABEL != 'person':
        for fid, fts, _ in fix_tasks:
            if fid == tid or not (ts < fts <= (day(ts) + datetime.timedelta(days=REFIX_DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ')):
                continue
            if files[fid] & files[tid]:
                pos = True
                break
    typ = d.get('type') or 'other'
    tier = d.get('tier') or 'other'
    feats = {
        'FIX': typ == 'FIX', 'FEATURE': typ == 'FEATURE', 'CLEAN': typ == 'CLEAN', 'PERF': typ == 'PERF',
        'tier_S': tier == 'S', 'tier_M': tier == 'M', 'tier_L': tier == 'L',
        'log_changed': math.log1p(d.get('changed') or 0), 'log_outside': math.log1p(d.get('outside') or 0),
        'log_planned': math.log1p(d.get('planned') or 0), 'log_minutes': math.log1p(d.get('predict_minutes') or 0),
        'strong': (d.get('verified') or '') == 'strong', 'n_unproven': len(d.get('unproven') or []),
        'log_files': math.log1p(len(snap.get(tid, ()))),'guard_blocks': math.log1p(c.get('guard_block', 0)),
        'gate_refused': math.log1p(c.get('gate_refused', 0)), 'audits': math.log1p(c.get('audit', 0)),
        'findings': math.log1p(c.get('finding', 0)), 'evidence': math.log1p(c.get('evidence', 0)),
    }
    units.append({'task': tid, 'ts': ts, 'y': 1 if pos else 0, 'x': feats})
units.sort(key=lambda u: u['ts'])
n = len(units)
cut = units[int(n * 0.7)]['ts']
train = [u for u in units if u['ts'] < cut]
test = [u for u in units if u['ts'] >= cut]
names = sorted(units[0]['x'].keys())
def vec(u):
    return [float(u['x'][k]) for k in names]
mu = [sum(vec(u)[i] for u in train) / len(train) for i in range(len(names))]
sd = [max(1e-6, math.sqrt(sum((vec(u)[i] - mu[i]) ** 2 for u in train) / len(train))) for i in range(len(names))]
def z(u):
    return [(v - m) / s for v, m, s in zip(vec(u), mu, sd)]
def fit(data, epochs=400, lr=0.2, l2=0.01):
    w = [0.0] * len(names); b = 0.0
    X = [z(u) for u in data]; Y = [u['y'] for u in data]
    for _ in range(epochs):
        gw = [0.0] * len(names); gb = 0.0
        for x, y in zip(X, Y):
            p = 1 / (1 + math.exp(-(sum(wi * xi for wi, xi in zip(w, x)) + b)))
            for i in range(len(w)):
                gw[i] += (p - y) * x[i]
            gb += p - y
        w = [wi - lr * (g / len(X) + l2 * wi) for wi, g in zip(w, gw)]
        b -= lr * gb / len(X)
    return w, b
def score(w, b, u):
    return sum(wi * xi for wi, xi in zip(w, z(u))) + b
def prec_at_recall(scored, target=0.10):
    P_ = sum(y for _, y in scored)
    if P_ == 0:
        return None, 0, 0
    need = math.ceil(target * P_)
    got = 0
    for k, (s, y) in enumerate(sorted(scored, key=lambda t: -t[0]), 1):
        got += y
        if got >= need:
            return got / k, k, P_
    return None, 0, P_
w, b = fit(train)
test_scored = [(score(w, b, u), u['y']) for u in test]
p, k, Pt = prec_at_recall(test_scored, 0.10)
base = sum(u['y'] for u in test) / max(1, len(test))
print('LEDGER SURPRISE (kill test): %d closed tasks (task_done); label=%s (%s). time split at %s' % (n, LABEL, 'a person\'s reverts only' if LABEL == 'person' else 'file-overlap re-fix/revert, not a person-only label', cut[:10]))
print('  positives: all %d (%.0f%%); train %d; test %d with %d positive (base rate %.2f)' % (
    sum(u['y'] for u in units), 100 * sum(u['y'] for u in units) / n, len(train), len(test), Pt, base))
rev = human if LABEL == 'person' else reverted
if LABEL == 'person':
    print('  revert-labelled tasks: %d' % sum(1 for u in units if u['task'] in rev))
else:
    print('  revert-labelled tasks: %d; re-fix-labelled: %d' % (
        sum(1 for u in units if u['task'] in rev), sum(1 for u in units if u['y'] and u['task'] not in rev)))
if p is None:
    print('  precision at 10%% recall: undefined (no positives reached recall in test)')
else:
    print('  precision at 10%% recall on test: %.2f (top %d flagged, %d positives); base %.2f; literal bar 0.50 -> %s; lift over base %.2fx' % (
        p, k, Pt, base, 'PASS' if p >= 0.5 else 'NOT-YET', p / max(base, 1e-9)))
if LABEL == 'person':
    print('  person-only bar (precision >= max(0.5, base + 0.2), >= %d test positives): %s' % (person_label.MIN_POSITIVES, person_label.person_only_verdict(p, base, Pt)))
print('  weights (z-scored): ' + ', '.join('%s=%.2f' % (nm, wi) for nm, wi in sorted(zip(names, w), key=lambda t: -abs(t[1]))[:6]))
