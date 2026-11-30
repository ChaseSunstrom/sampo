import glob, hashlib, json, os, re, collections
ROOT = os.path.expanduser('~/.claude/foreman/state/projects/foreman-4a056f/exam')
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
                s = json.loads(d['text'])
                decision = s.get('find_fix')
            except Exception:
                pass
    if decision is None or request is None:
        continue
    truth = 1 if key.get('defects') else 0
    held = int(hashlib.sha256(goal.encode()).hexdigest(), 16) % 3 == 0
    units.append({'goal': goal, 'held': held, 'req': request, 'dec': 1 if decision else 0, 'truth': truth, 'kind': key.get('kind')})
n = len(units)
print('RULEBOOK (kill test): decider = Smith triage say.find_fix; truth = key has defects; %d scored runs, %d held out' % (n, sum(u['held'] for u in units)))
print('  decider decision rate %.2f; truth rate %.2f' % (sum(u['dec'] for u in units) / n, sum(u['truth'] for u in units) / n))
print('  decider accuracy vs truth %.3f' % (sum(u['dec'] == u['truth'] for u in units) / n))
ct = collections.Counter((u['dec'], u['truth']) for u in units)
print('  (decision, truth) counts: %s' % dict(sorted(ct.items())))
print('  truth by key kind: %s' % dict(collections.Counter((u['kind'], u['truth']) for u in units).most_common(8)))
