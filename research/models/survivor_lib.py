"""T-8220 (T-2983 step 3): world model of exam tool results, rehearsal kill test on held-out runs.

Unit: one exam action (tool call). Label: 1 when its result is refused or error. Features: only events before the call
(kind, previous call and its result, last verify exit, target seen before, counts so far). A third of runs are held out by
hash. The use under test acts before a call: a pre-call flag on a predicted failure, judged on held-out runs only.
"""
import glob
import hashlib
import json
import math
import os

ROOT = os.path.expanduser('~/.claude/foreman/state/projects/foreman-4a056f/exam')
KINDS = ['read', 'run', 'done', 'edit', 'search', 'write', 'card', 'py-outline', 'unprovable', 'lib', 'bash', 'failing-frame']
EXTS = ['.py', '.c', '.h', '.rb', '.rs', '.js', '.ts', '.go', '.md', '.json', '.txt']
FAILED = ('refused', 'error')
BAR_POINTS = 0.15        # criterion (T-2983): +15 points over the majority class, on plain accuracy (the literal bar)
LOUHI_SET = 'louhi'      # T-8222: criterion 1 names the Louhi journals: only answer sets with this name are read
USE_LIFT = 2.0           # the pre-call flag must be at least 2x the base failure rate (decision, see the note)
MIN_FAILURES = 30        # held-out failures needed before a verdict counts (decision, see the note)


def held_out(run):
    return int(hashlib.sha256(run.encode()).hexdigest(), 16) % 3 == 0


def run_units(run, lines):
    """Units for one run's events. Each unit's features read only the lines before its own action."""
    held = held_out(run)
    units = []
    last_verify, prev_kind, prev_res = 'none', 'none', 'none'
    seen, nref, nerr, turn = set(), 0, 0, 0
    for line in lines:
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if not isinstance(d, dict):   # valid JSON that is not an event (e.g. a bare list)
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
        units.append({'run': run, 'held': held, 'x': x, 'y': 1 if res in FAILED else 0})
        # the state below is what later calls may read; it is updated only after this call's unit is built
        seen.add(tgt)
        prev_kind, prev_res = kind, res
        if res == 'refused':
            nref += 1
        if res == 'error':
            nerr += 1
        turn += 1
    return units


def load_units(root=ROOT, answer_set=LOUHI_SET):
    """Units from the exam journals of one answer set (<run>/answers/<answer_set>/...). Other answer sets are not Louhi's."""
    units = []
    for f in sorted(glob.glob(root + '/**/*.events.jsonl', recursive=True)):
        run = os.path.relpath(f, root)
        if '/answers/%s/' % answer_set not in '/' + run.replace(os.sep, '/'):
            continue
        try:
            lines = open(f, errors='replace').read().splitlines()
        except OSError:
            continue
        units.extend(run_units(run, lines))
    return units


def fit(train, epochs=400, lr=0.2, l2=0.01):
    """Class-balanced logistic regression, plain gradient descent on z-scored features."""
    if not train:
        raise ValueError('fit: empty train set')
    names = sorted(train[0]['x'].keys())
    n = len(train)
    vecs = [[float(u['x'][k]) for k in names] for u in train]
    mu = [sum(v[i] for v in vecs) / n for i in range(len(names))]
    sd = [max(1e-6, math.sqrt(sum((v[i] - mu[i]) ** 2 for v in vecs) / n)) for i in range(len(names))]
    X = [[(v[i] - mu[i]) / sd[i] for i in range(len(names))] for v in vecs]
    Y = [u['y'] for u in train]
    n1 = sum(Y)
    n0 = n - n1
    if n0 == 0 or n1 == 0:
        raise ValueError('fit: train set has one class only (need both ok and failed calls)')
    w0, w1 = n / (2 * n0), n / (2 * n1)
    w = [0.0] * len(names)
    b = 0.0
    for _ in range(epochs):
        gw = [0.0] * len(names)
        gb = 0.0
        for x, y in zip(X, Y):
            p = 1 / (1 + math.exp(-(sum(wi * xi for wi, xi in zip(w, x)) + b)))
            c = (w1 if y else w0) * (p - y)
            for i in range(len(w)):
                gw[i] += c * x[i]
            gb += c
        w = [wi - lr * (g / n + l2 * wi) for wi, g in zip(w, gw)]
        b -= lr * gb / n
    return {'names': names, 'w': w, 'b': b, 'mu': mu, 'sd': sd}


def prob(model, unit):
    z = 0.0
    for wi, k, m, s in zip(model['w'], model['names'], model['mu'], model['sd']):
        z += wi * ((float(unit['x'][k]) - m) / s)
    return 1 / (1 + math.exp(-(z + model['b'])))


def balanced_accuracy(y, yhat):
    tp = sum(1 for a, b in zip(y, yhat) if a and b)
    fn = sum(1 for a, b in zip(y, yhat) if a and not b)
    tn = sum(1 for a, b in zip(y, yhat) if not a and not b)
    fp = sum(1 for a, b in zip(y, yhat) if not a and b)
    tpr = tp / (tp + fn) if tp + fn else 0.5
    tnr = tn / (tn + fp) if tn + fp else 0.5
    return (tpr + tnr) / 2


def choose_threshold(model, train):
    """The probability cut that maximises balanced accuracy on the training runs only."""
    y = [u['y'] for u in train]
    scores = [prob(model, u) for u in train]
    best = (-1.0, 0.5)
    for i in range(5, 96):
        t = i / 100
        bacc = balanced_accuracy(y, [1 if s >= t else 0 for s in scores])
        if bacc > best[0]:
            best = (bacc, t)
    return best[1]


def evaluate(model, units, threshold):
    y = [u['y'] for u in units]
    yhat = [1 if prob(model, u) >= threshold else 0 for u in units]
    acc = sum(1 for a, b in zip(y, yhat) if a == b) / len(y)
    majority = max(sum(y), len(y) - sum(y)) / len(y) if y else 0.0
    majority_pred = 0 if len(y) - sum(y) >= sum(y) else 1
    majority_bacc = balanced_accuracy(y, [majority_pred] * len(y))
    return {'acc': acc, 'bacc': balanced_accuracy(y, yhat), 'majority_acc': majority,
            'majority_bacc': majority_bacc, 'n': len(y), 'failures': sum(y)}


def pre_call_use(model, units, threshold):
    """The use that acts before a call: flag a call whose predicted failure is at or above the threshold."""
    n = len(units)
    failures = sum(u['y'] for u in units)
    flagged = [u for u in units if prob(model, u) >= threshold]
    hit = sum(u['y'] for u in flagged)
    precision = hit / len(flagged) if flagged else None
    base = failures / n if n else 0.0
    return {'units': n, 'failures': failures, 'flagged': len(flagged), 'flagged_failures': hit,
            'precision': precision, 'recall': hit / failures if failures else None, 'base': base,
            'lift': precision / base if precision is not None and base > 0 else None}


def survivor_verdict(acc, majority_acc, use_lift, held_out_failures):
    """The literal bar (T-2983): plain accuracy +15 points over the majority class, and a pre-call use that lifts."""
    if held_out_failures < MIN_FAILURES:
        return 'NOT-YET (underpowered)'
    gap_ok = acc - majority_acc >= BAR_POINTS
    use_ok = use_lift is not None and use_lift >= USE_LIFT
    return 'SURVIVES' if gap_ok and use_ok else 'NOT-YET'


def main():
    units = load_units()
    train = [u for u in units if not u['held']]
    held = [u for u in units if u['held']]
    if not units or not train or not held:  # T-8222: no Louhi journal (or no split of it) is no verdict
        print('WORLD MODEL SURVIVOR (T-8220 rehearsal kill test): not run, no %s exam event journals under %s '
              '(answers/%s); no verdict' % (LOUHI_SET, ROOT, LOUHI_SET))
        return
    model = fit(train)
    threshold = choose_threshold(model, train)
    res = evaluate(model, held, threshold)
    use = pre_call_use(model, held, threshold)
    verdict = survivor_verdict(res['acc'], res['majority_acc'], use['lift'], use['failures'])
    print('WORLD MODEL SURVIVOR (T-8220 rehearsal kill test): Louhi exam tool-call results, held-out runs')
    print('  units: %d actions; train %d, held-out %d (a third of runs by hash); held-out failures %d (%.1f%%)' % (
        len(units), len(train), res['n'], res['failures'], 100 * res['failures'] / max(1, res['n'])))
    print('  majority class (predict ok): plain accuracy %.3f' % res['majority_acc'])
    print('  model (threshold %.2f chosen on train): plain accuracy %.3f, balanced accuracy %.3f' % (
        threshold, res['acc'], res['bacc']))
    print('  bar: plain accuracy gap %+.1f points (needs +15) -> %s (balanced accuracy gap %+.1f, diagnostic only)' % (
        100 * (res['acc'] - res['majority_acc']), 'PASS' if res['acc'] - res['majority_acc'] >= BAR_POINTS else 'NOT-YET',
        100 * (res['bacc'] - res['majority_bacc'])))
    print('  use before a call (flag at the threshold, held-out): flagged %d, failures caught %d, precision %s, recall %s, base %.3f, lift %s' % (
        use['flagged'], use['flagged_failures'],
        '%.3f' % use['precision'] if use['precision'] is not None else 'n/a',
        '%.3f' % use['recall'] if use['recall'] is not None else 'n/a',
        use['base'], '%.2fx' % use['lift'] if use['lift'] is not None else 'n/a'))
    print('  top weights: ' + ', '.join('%s=%.2f' % (k, w) for k, w in sorted(zip(model['names'], model['w']), key=lambda t: -abs(t[1]))[:6]))
    print('VERDICT: ' + verdict)


if __name__ == '__main__':
    main()
