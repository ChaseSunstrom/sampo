# Criterion 1 names Louhi journals; this reads Smith exam events under exam/ (a different dataset).
import glob, hashlib, json, math, os, collections
ROOT = os.path.expanduser('~/.claude/foreman/state/projects/foreman-4a056f/exam')
KINDS = ['read', 'run', 'done', 'edit', 'search', 'write', 'card', 'py-outline', 'unprovable', 'lib', 'bash', 'failing-frame']
EXTS = ['.py', '.c', '.h', '.rb', '.rs', '.js', '.ts', '.go', '.md', '.json', '.txt']
units = []
for f in sorted(glob.glob(ROOT + '/**/*.events.jsonl', recursive=True)):
    run = os.path.relpath(f, ROOT)
    held = int(hashlib.sha256(run.encode()).hexdigest(), 16) % 3 == 0   # a third of runs held out
    last_verify, prev_kind, prev_res = 'none', 'none', 'none'
    seen, nref, nerr, turn = set(), 0, 0, 0
    try:
        lines = open(f, errors='replace').read().splitlines()
    except Exception:
        continue
    for line in lines:
        try:
            d = json.loads(line)
        except Exception:
            continue
        e = d.get('event')
        if e == 'verify':
            last_verify = 'zero' if d.get('exit') == 0 else 'nonzero'
            continue
        if e != 'action':
            continue
        kind = d.get('action') or 'other'
        res = d.get('result') or 'none'
        tgt = str(d.get('target') or '')
        ext = next((x for x in EXTS if tgt.endswith(x)), 'other')
        feats = {
            'k_' + kind: 1.0 for kind in [kind]
        }
        x = {}
        for k in KINDS:
            x['k_' + k] = 1.0 if kind == k else 0.0
        for k in KINDS:
            x['p_' + k] = 1.0 if prev_kind == k else 0.0
        for ex in EXTS + ['other']:
            x['ext_' + ex] = 1.0 if ext == ex else 0.0
        x['prev_refused'] = 1.0 if prev_res == 'refused' else 0.0
        x['prev_error'] = 1.0 if prev_res == 'error' else 0.0
        x['vz_zero'] = 1.0 if last_verify == 'zero' else 0.0
        x['vz_nonzero'] = 1.0 if last_verify == 'nonzero' else 0.0
        x['seen_target'] = 1.0 if tgt in seen else 0.0
        x['log_refusals'] = math.log1p(nref)
        x['log_errors'] = math.log1p(nerr)
        x['log_turn'] = math.log1p(turn)
        y = 0 if res == 'ok' else 1
        units.append({'run': run, 'held': held, 'x': x, 'y': y})
        seen.add(tgt)
        prev_kind, prev_res = kind, res
        if res == 'refused': nref += 1
        if res == 'error': nerr += 1
        turn += 1
train = [u for u in units if not u['held']]
test = [u for u in units if u['held']]
names = sorted(train[0]['x'].keys())
def vec(u): return [u['x'][k] for k in names]
mu = [sum(vec(u)[i] for u in train) / len(train) for i in range(len(names))]
sd = [max(1e-6, math.sqrt(sum((vec(u)[i] - mu[i]) ** 2 for u in train) / len(train))) for i in range(len(names))]
def z(u): return [(v - m) / s for v, m, s in zip(vec(u), mu, sd)]
n1 = sum(u['y'] for u in train); n0 = len(train) - n1
w0, w1 = len(train) / (2 * n0), len(train) / (2 * n1)   # class-balanced loss
def fit(data, epochs=300, lr=0.3, l2=0.01):
    w = [0.0] * len(names); b = 0.0
    X = [z(u) for u in data]
    for _ in range(epochs):
        gw = [0.0] * len(names); gb = 0.0
        for x, u in zip(X, data):
            p = 1 / (1 + math.exp(-max(-30, min(30, sum(a * c for a, c in zip(w, x)) + b))))
            wt = w1 if u['y'] else w0
            g = (p - u['y']) * wt
            for i in range(len(w)): gw[i] += g * x[i]
            gb += g
        w = [a - lr * (g / len(X) + l2 * a) for a, g in zip(w, gw)]
        b -= lr * gb / len(X)
    return w, b
w, b = fit(train)
def pred(u):
    return 1 if sum(a * c for a, c in zip(w, z(u))) + b > 0 else 0
def metrics(pairs):
    tp = sum(1 for p, y in pairs if p == 1 and y == 1); fn = sum(1 for p, y in pairs if p == 0 and y == 1)
    tn = sum(1 for p, y in pairs if p == 0 and y == 0); fp = sum(1 for p, y in pairs if p == 1 and y == 0)
    acc = (tp + tn) / len(pairs)
    rec1 = tp / max(1, tp + fn); rec0 = tn / max(1, tn + fp)
    return acc, (rec0 + rec1) / 2
tp_pairs = [(pred(u), u['y']) for u in test]
maj_pairs = [(0, u['y']) for u in test]
acc, bacc = metrics(tp_pairs)
macc, mbacc = metrics(maj_pairs)
fail_rate = sum(u['y'] for u in test) / len(test)
print('WORLD MODEL (kill test): tool-result prediction from exam events (Smith runs under exam/)')
print('  units: %d actions in %d runs; train %d, held-out %d (a third of runs by hash); failures (refused/error) %.1f%% of held-out' % (
    len(units), len(set(u['run'] for u in units)), len(train), len(test), 100 * fail_rate))
print('  majority-class (predict ok): accuracy %.3f, balanced accuracy %.3f' % (macc, mbacc))
print('  model: accuracy %.3f, balanced accuracy %.3f' % (acc, bacc))
print('  literal bar (plain accuracy >= majority + 15 points): %+.1f points -> %s' % (100 * (acc - macc), 'PASS' if acc - macc >= 0.15 else 'NOT-YET'))
print('  diagnostic only (balanced accuracy gap, not the criterion): %+.1f points' % (100 * (bacc - mbacc)))
print('  data: Smith exam events, not Louhi journals as criterion 1 names; criterion 1 verdict NOT-YET until a Louhi-journal run exists')
print('  top weights: ' + ', '.join('%s=%.2f' % (nm, wi) for nm, wi in sorted(zip(names, w), key=lambda t: -abs(t[1]))[:6]))
