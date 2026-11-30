import glob, hashlib, json, os, re, collections
ROOT = os.path.expanduser('~/.claude/foreman/state/projects/foreman-4a056f/exam')
MAX_RULES = 40
units = []
for f in sorted(glob.glob(ROOT + '/*/answers/*/*.events.jsonl')):
    goal = os.path.basename(f).replace('.events.jsonl', '')
    scen = f.split('/exam/')[1].split('/')[0]
    keyp = os.path.join(ROOT, scen, goal, 'key.json')
    if not os.path.exists(keyp):
        continue
    key = json.load(open(keyp))
    request, decision = None, None
    for line in open(f, errors='replace'):
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get('event') == 'start' and request is None:
            request = d.get('request') or ''
        if d.get('event') == 'say' and decision is None and '"find_fix"' in str(d.get('text')):
            try:
                decision = json.loads(d['text']).get('find_fix')
            except Exception:
                pass
    if decision is None or request is None:
        continue
    truth = 1 if key.get('defects') else 0
    held = int(hashlib.sha256(goal.encode()).hexdigest(), 16) % 3 == 0
    # features: the request's own words plus the answer-side cues the decider could see (run length)
    words = set(re.findall(r'[a-z]+', request.lower()))
    units.append({'held': held, 'words': words, 'dec': 1 if decision else 0, 'truth': truth, 'req': request})
train = [u for u in units if not u['held']]
test = [u for u in units if u['held']]
vocab = sorted({w for u in train for w in u['words']})
# greedy decision list: each rule = (word, present?, label); pick the rule that fixes the most remaining train cases
rules = []
remaining = list(train)
default = 1 if sum(u['dec'] for u in train) * 2 >= len(train) else 0
while len(rules) < MAX_RULES and remaining:
    best, best_gain = None, 0
    for w in vocab:
        for present in (True, False):
            covered = [u for u in remaining if (w in u['words']) == present]
            if not covered:
                continue
            for lab in (0, 1):
                gain = sum(1 for u in covered if u['dec'] == lab) - sum(1 for u in covered if u['dec'] != lab)
                if gain > best_gain:
                    best, best_gain = (w, present, lab), gain
    if best is None or best_gain <= 0:
        break
    rules.append(best)
    remaining = [u for u in remaining if (best[0] in u['words']) != best[1]]
def predict(u):
    for w, present, lab in rules:
        if (w in u['words']) == present:
            return lab
    return default
def acc(data, attr):
    return sum(1 for u in data if predict(u) == u[attr]) / len(data)
print('RULEBOOK distilled from Smith triage find_fix, not the backtest best decider (train %d, held %d): %d rules (cap %d), default %d' % (len(train), len(test), len(rules), MAX_RULES, default))
for w, present, lab in rules[:12]:
    print('  %s "%s" -> %d' % ('if' if present else 'if not', w, lab))
if len(rules) > 12:
    print('  ... %d more' % (len(rules) - 12))
dec_acc = sum(1 for u in test if u['dec'] == u['truth']) / len(test)
rb_agree = acc(test, 'dec')
rb_truth = acc(test, 'truth')
print('held-out: decider accuracy vs truth %.3f; rulebook agreement with decider %.3f; rulebook accuracy vs truth %.3f' % (dec_acc, rb_agree, rb_truth))
trivial = len(set(u['truth'] for u in units)) < 2 or all(lab == default for _, _, lab in rules)
print('kill bar: rulebook within 5 points of the decider accuracy (%.3f -> >= %.3f) and under 40 rules -> %s' % (
    dec_acc, dec_acc - 0.05, 'PASS' if (rb_truth >= dec_acc - 0.05 and len(rules) < 40 and not trivial) else 'NOT-YET'))
print('triviality check: truth constant or every rule repeats the default -> %s' % ('TRIVIAL (no readable rule learned)' if trivial else 'non-trivial'))
