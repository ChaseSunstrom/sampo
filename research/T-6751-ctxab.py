"""T-6751 / T-5602: offline replay of lead autocompact thresholds on recorded turns.

No Claude run is started. Reads the recorded lead transcript, keeps the window
used by automation-lead.md (2026-11-19T00:08 to 2026-11-22T05:45 UTC), fits the
per-epoch context curve ctx(k) = F + g*k from the recorded turns, then replays
two trigger levels: the recorded 75% of a 400k window (300k) and 50% (200k).
Cost unit: input-equivalent tokens (cache read 0.1, cache write 1.25, fresh 1,
output 5). The weights mirror WEIGHTS in plugin/lib/sampo/cost.py:17 (5-minute
cache write 1.25); keep them equal to that source if it changes.
"""
import json, re, statistics, sys

PATH = sys.argv[1]
W_CACHE_READ = 0.1   # = WEIGHTS["cache_read_input_tokens"], cost.py:17
W_CACHE_WRITE = 1.25  # = WEIGHTS["cache_creation_input_tokens"], cost.py:17
W_OUTPUT = 5         # = WEIGHTS["output_tokens"], cost.py:17
W0, W1 = '2026-11-19T00:08', '2026-11-22T05:45'
FINISH = re.compile(r'sampo task finish\s+(T-\d+)')

turns = {}          # message id -> (ts, ctx, out, cc, cr, inp)
order = []          # message ids in order
bounds = []         # ordinal positions in `order` where compaction happened
finished = set()
with open(PATH, 'rb') as f:
    for line in f:
        if b'"usage"' not in line and b'compact_boundary' not in line and b'sampo task finish' not in line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        ts = d.get('timestamp', '')
        if not (W0 <= ts[:16] <= W1):
            continue
        if d.get('type') == 'system' and d.get('subtype') == 'compact_boundary':
            bounds.append(len(order))
            continue
        if d.get('type') == 'assistant':
            m = d.get('message') or {}
            u = m.get('usage')
            mid = m.get('id')
            if u and mid:
                inp = u.get('input_tokens', 0)
                cc = u.get('cache_creation_input_tokens', 0)
                cr = u.get('cache_read_input_tokens', 0)
                out = u.get('output_tokens', 0)
                if mid not in turns:
                    order.append(mid)
                turns[mid] = (ts, inp + cc + cr, out, cc, cr, inp)
            for blk in (m.get('content') or []):
                if blk.get('type') == 'tool_use' and blk.get('name') == 'Bash':
                    for t in FINISH.findall((blk.get('input') or {}).get('command', '')):
                        finished.add(t)

rows = [turns[m] for m in order]
ctx = [r[1] for r in rows]
out = [r[2] for r in rows]
cost = [W_CACHE_READ * r[4] + W_CACHE_WRITE * r[3] + r[5] + W_OUTPUT * r[2] for r in rows]

# epochs between compactions (bounds are turn ordinals)
edges = [0] + [b for b in bounds if 0 < b < len(order)] + [len(order)]
fits = []
for a, b in zip(edges, edges[1:]):
    seg = ctx[a:b]
    if len(seg) < 12:
        continue
    k = list(range(len(seg)))
    kb, cb = statistics.mean(k), statistics.mean(seg)
    slope = sum((x - kb) * (y - cb) for x, y in zip(k, seg)) / sum((x - kb) ** 2 for x in k)
    F = cb - slope * kb
    fits.append((F, slope, len(seg), statistics.mean(out[a:b]), statistics.mean(cost[a:b])))

Fm = statistics.mean(x[0] for x in fits)
gm = statistics.mean(x[1] for x in fits)
om = statistics.mean(out)
boundary_cost = []
for bi in bounds:
    if 0 < bi < len(cost):
        boundary_cost.append(cost[bi])
Bc = statistics.mean(boundary_cost) if boundary_cost else 0.0
ntask = len(finished)
window_turns = len(order)
days = 3.2

def replay(cap):
    """Simulate a compaction whenever context would pass cap; per turn cost follows ctx."""
    total, k, compactions = 0.0, 0, 0
    ctxk = Fm
    for _ in range(window_turns):
        if ctxk + gm > cap:
            k = 0
            ctxk = Fm
            compactions += 1
            total += Bc
        total += W_CACHE_READ * ctxk + W_CACHE_WRITE * gm + W_OUTPUT * om
        k += 1
        ctxk = Fm + gm * k
    return total, compactions

base_sim, base_n = replay(0.75 * 400000)
cap_sim, cap_n = replay(0.50 * 400000)
obs_total = sum(cost)
print('window turns', window_turns, 'compactions observed', len(bounds), 'tasks finished in window', ntask)
print('mean ctx %.0f median %.0f' % (statistics.mean(ctx), statistics.median(ctx)))
print('fitted post-compaction floor F %.0f, growth per turn g %.0f, mean output %.0f, mean boundary turn cost %.0f' % (Fm, gm, om, Bc))
print('observed cost total %.1fM ieT (%.0f per task closed)' % (obs_total / 1e6, obs_total / max(ntask, 1)))
print('replay 75%% (300k): %.1fM ieT, %d compactions, %.0f per task' % (base_sim / 1e6, base_n, base_sim / max(ntask, 1)))
print('replay 50%% (200k): %.1fM ieT, %d compactions, %.0f per task' % (cap_sim / 1e6, cap_n, cap_sim / max(ntask, 1)))
print('change at 50%%: %+.1f%% per closed task; per day %+.2fM ieT' % (100 * (cap_sim / base_sim - 1), (cap_sim - base_sim) / days / 1e6))
