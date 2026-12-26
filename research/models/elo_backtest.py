import itertools, json, collections, os
P = os.path.expanduser('~/.claude/foreman/state/code-bench.jsonl')
HELD = {'danger'}      # held-out scenario, never used to rate
MIN_TRAIN = 4          # valid train outcomes needed to be rated at all
rows = [json.loads(l) for l in open(P) if l.strip()]
runs = []
for r in rows:
    if not r.get('model') or not r.get('results'):
        continue
    outs, infra = {}, 0
    for y in r['results']:
        why = y.get('reason') or ''
        if 'Timeout' in why or 'timed out' in why:
            outs[y['seed']] = None   # infrastructure timeout: not a model loss
            infra += 1
        else:
            outs[y['seed']] = bool(y.get('closed'))
    runs.append({'ts': r['ts'], 'model': r['model'], 'outs': outs, 'infra': infra})
latest = {}
for run in runs:
    latest[run['model']] = run  # chronological file: last wins
def valid(run, seeds):
    return [run['outs'][s] for s in seeds if run['outs'].get(s) is not None]
seeds = sorted({s for run in runs for s in run['outs']})
train = [s for s in seeds if s not in HELD]
held = [s for s in seeds if s in HELD]
eligible = [m for m in sorted(latest) if len(valid(latest[m], train)) >= MIN_TRAIN]
def res(a, b, s):
    x, y = latest[a]['outs'].get(s), latest[b]['outs'].get(s)
    if x is None or y is None: return None
    return 0.5 if x == y else (1.0 if x else 0.0)
def elo(ms, seed_list, passes=40, k=8.0):
    r = {m: 1500.0 for m in ms}
    for _ in range(passes):
        for a, b in itertools.combinations(ms, 2):
            for s in seed_list:
                v = res(a, b, s)
                if v is None: continue
                ea = 1 / (1 + 10 ** ((r[b] - r[a]) / 400))
                r[a] += k * (v - ea); r[b] += k * ((1 - v) - (1 - ea))
    return r
rating = elo(eligible, train)
ladder = sorted(eligible, key=lambda m: -rating[m])
print('LADDER: models only (scenarios are not rated); code-bench rows only, exam rows unused; %d scenarios %s; models with >=%d valid outcomes; latest run per model' % (len(train), train, MIN_TRAIN))
for m in ladder:
    v = valid(latest[m], train)
    print('  %-16s elo %7.1f  closed %d/%d  infra-timeouts %d' % (m, rating[m], sum(v), len(v), latest[m]['infra']))
excluded = [m for m in sorted(latest) if m not in eligible]
print('  not rated (too few valid outcomes): %s' % ', '.join(excluded))
if not ladder:  # T-8223: no model has enough valid train outcomes to rate, so there is no top to score
    raise SystemExit('LADDER: no model is rated (each needs >=%d valid outcomes): nothing to score' % MIN_TRAIN)
top = ladder[0]
tot = 0.0; n = 0; dec = 0; dec_w = 0
for m in ladder:
    if m == top: continue
    for s in held:
        v = res(top, m, s)
        if v is None: continue
        tot += v; n += 1
        if v != 0.5: dec += 1; dec_w += v == 1.0
print('TOP %s on held-out %s: %d matchups valid; score %.2f = %.0f%% (ties 0.5); decisive %d, won %d' % (
    top, held, n, tot, 100 * tot / max(n, 1), dec, dec_w))
print('TOP strict win rate (ties not wins): %d of %d = %.0f%%' % (dec_w, max(n, 1), 100 * dec_w / max(n, 1)))
print()
print('BACKTEST: generation g (run order). Decider = eligible model (>=%d valid earlier outcomes) with the best earlier closed-rate.' % MIN_TRAIN)
print('          Scored only where the decider was itself run at g (no future data used); worse than the last scored g is flagged.')
prev = None; scored = 0; flagged = []
for g, run in enumerate(runs):
    earlier = {}
    for x in runs[:g]:
        earlier.setdefault(x['model'], []).extend(valid(x, seeds))
    cand = {m: sum(v) / len(v) for m, v in earlier.items() if len(v) >= MIN_TRAIN}
    if not cand:
        print('  g%02d %s run=%-16s decider: none eligible yet' % (g, run['ts'][:10], run['model']))
        continue
    pick = max(cand, key=lambda m: (cand[m], m))
    at_g = valid(run, seeds) if pick == run['model'] else None
    if not at_g:
        print('  g%02d %s run=%-16s decider=%-16s rate-earlier=%.2f  scored-at-g: n/a (decider not run at g)' % (g, run['ts'][:10], run['model'], pick, cand[pick]))
        continue
    q = sum(at_g) / len(at_g)
    scored += 1
    flag = '  <- WORSE than last scored generation' if prev is not None and q < prev else ''
    prev = q
    if flag: flagged.append(g)
    print('  g%02d %s run=%-16s decider=%-16s scored-at-g=%.2f%s' % (g, run['ts'][:10], run['model'], pick, q, flag))
print('BACKTEST SUMMARY: %d of %d generations scoreable; worse-than-previous generations: %s' % (scored, len(runs), flagged or 'none'))
