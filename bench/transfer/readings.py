"""Three callers evolve together. Every case starts from the same unmodified package."""

BASE = {
    "readings/__init__.py": "",
    "readings/series.py": '''"""Readings are (integer time, integer value or None) pairs."""


def points(events):
    return [(t, v) for t, v in events if v is not None]
''',
    "readings/stats.py": '''def summary(events):
    values = [v for _, v in events if v is not None]
    return (len(values), sum(values))
''',
    "readings/export.py": r'''def rows(events):
    return "".join(f"{t},{v}\n" for t, v in events if v is not None)
''',
}

REGRESSION = r'''from readings import series, stats, export
a = [(1,None), (2,0), (3,-2)]
self.assertEqual(series.points(a), a[1:])
self.assertEqual(stats.summary(a), (2,-2))
self.assertEqual(export.rows(a), "2,0\n3,-2\n")
self.assertEqual(stats.summary([]), (0,0))
self.assertEqual(export.rows([]), "")
'''

SERIES, STATS, EXPORT = (BASE[f"readings/{name}.py"] for name in ("series", "stats", "export"))
CONSUMERS = {
    "stats": '''from readings import series


def summary(events):
    values = [v for _, v in series.points(events)]
    return len(values), sum(values)
''',
    "export": r'''from readings import series


def rows(events):
    return "".join(f"{t},{v}\n" for t, v in series.points(events))
''',
}

TASKS = {
    "backfill": (
        """After a reconnect, the reading count and exported rows are sometimes too high and show
outdated values. Both must agree with the plot from series.points. A reading stream is a possibly
one-shot iterable of (integer timestamp, integer value or None) pairs. For all three APIs only the
last event at each time counts, including None which erases an earlier value. A later value can
restore it. Present surviving points in increasing timestamp order, independent of arrival order.
Keep the existing list, (count, sum) and CSV string return formats. Leave input lists unchanged.""",
        {**CONSUMERS, "series": '''def points(events):
    return sorted((t, v) for t, v in dict(events).items() if v is not None)
'''},
        r'''from readings import series, stats, export
from random import Random
rng = Random(51)
for size in range(60):
    events = [(rng.randrange(-5,6), rng.choice([None,0,-1,3])) for _ in range(size)]
    original = events[:]
    expected = []
    for t in sorted(set(k for k,v in events)):
        last = next(v for k,v in reversed(events) if k == t)
        if last is not None:
            expected.append((t,last))
    self.assertEqual(series.points(events), expected)
    self.assertEqual(stats.summary(iter(events)), (len(expected),sum(v for t,v in expected)))
    self.assertEqual(export.rows(iter(events)), "".join(f"{t},{v}\n" for t,v in expected))
    self.assertEqual(events, original)
'''),
    "singlepass": (
        """Refactor without changing behavior. Centralize the missing-value filter in a new
readings.series.iter_points(events), a lazy iterator over non-None points in input order. A call
must consume nothing until next(), then only enough input to return one point. Do not materialize
the full input. All three public functions series.points, stats.summary and export.rows must each
call series.iter_points exactly once and operate only on its result, so replacing that function
at runtime changes every caller. Keep duplicate times, zero values, ordering and the exact current
output types and formats. Support one-shot iterators.""",
        {"series": '''def iter_points(events):
    for t, v in events:
        if v is not None:
            yield t, v


def points(events):
    return list(iter_points(events))
''', **{key: text.replace("series.points(", "series.iter_points(") for key, text in CONSUMERS.items()}},
        r'''from readings import series, stats, export
from unittest.mock import patch
seen = []
def stream():
    for i in range(3):
        seen.append(i)
        yield (i,None if i == 0 else i)
it = series.iter_points(stream())
self.assertEqual(seen,[])
self.assertIs(iter(it),it)
self.assertEqual(next(it),(1,1))
self.assertEqual(seen,[0,1])
data = [(3,0),(1,None),(1,4),(3,-2)]
self.assertEqual(series.points(iter(data)), [(3,0),(1,4),(3,-2)])
self.assertEqual(stats.summary(iter(data)), (3,2))
self.assertEqual(export.rows(iter(data)), "3,0\n1,4\n3,-2\n")
for call, result in [(series.points,[(8,4)]),(stats.summary,(1,4)),(export.rows,"8,4\n")]:
    with patch.object(series, "iter_points", return_value=iter([(8,4)])) as hook:
        self.assertEqual(call(iter([(1,2)])),result)
        self.assertEqual(hook.call_count,1)
'''),
    "grid": (
        """Add series.grid(events, times), stats.grid_mean(events, times) and export.grid_rows(events,
times). Both inputs can be one-shot iterables. Events have strictly increasing integer times and
integer or None values. Evaluate each requested integer time, preserving order and repetitions.
Use the exact observed value at an event time. Otherwise linearly interpolate strictly between
two consecutive events with nonmissing values. Outside the observed range or across a missing
event the value is None. Return a list of (requested_time, Fraction or None), including Fraction
for exact integers. Mean returns the exact Fraction over nonmissing results including repetitions
or None without any. CSV returns 'time,value' followed by LF for every result, using str(Fraction)
or an empty value for None. Existing APIs keep their behavior.""",
        {"series": SERIES + '''

def grid(events, times):
    from fractions import Fraction
    from bisect import bisect_left
    points = list(events)
    keys = [t for t,_ in points]
    result = []
    for t in times:
        i = bisect_left(keys, t)
        v = None
        if i < len(keys) and keys[i] == t:
            if points[i][1] is not None:
                v = Fraction(points[i][1])
        elif 0 < i < len(keys):
            a, x = points[i-1]
            b, y = points[i]
            if x is not None and y is not None:
                v = x + Fraction((y-x)*(t-a), b-a)
        result.append((t,v))
    return result
''',
         "stats": STATS + '''

def grid_mean(events, times):
    from readings.series import grid
    valid = [v for _, v in grid(events,times) if v is not None]
    return sum(valid)/len(valid) if valid else None
''',
         "export": EXPORT + r'''

def grid_rows(events, times):
    from readings.series import grid
    return "".join(f"{t},{'' if v is None else v}\n" for t,v in grid(events,times))
'''},
        r'''from readings import series, stats, export
from fractions import Fraction as F
n = 10**23
points = [(-1,n), (2,n-5), (4,None), (7,0)]
times = [3,7,8,5,4,2,-1,1,1,0,-2]
want = [None,F(0),None,None,None,F(n-5),F(n),n-F(10,3),n-F(10,3),n-F(5,3),None]
actual = series.grid(iter(points),iter(times))
self.assertEqual(actual,list(zip(times,want)))
self.assertTrue(all(v is None or isinstance(v,F) for _,v in actual))
mean = stats.grid_mean(iter(points),iter(times))
self.assertIsInstance(mean,F)
self.assertEqual(mean,sum(v for v in want if v is not None)/6)
self.assertIsNone(stats.grid_mean(points,[4]))
self.assertIsNone(stats.grid_mean([],[]))
self.assertEqual(export.grid_rows(iter(points),iter(times)), "".join(f"{t},{v if v is not None else ''}\n" for t,v in zip(times,want)))
self.assertEqual(series.grid([], [1]),[(1,None)])
'''),
    "episodes": (
        """Implement series.episodes(events, low, high, end), stats.active_time and export.periods
with the same arguments. Events is a one-shot iterable of (strictly increasing integer time,
integer value or None) pairs. Integer end must be strictly after every event, and integer low
must be below high. Invalid time order, end or thresholds raise ValueError on all three APIs.
Start inactive. Enter when a value is >= high. Stay active through intermediate readings, and
exit at a value <= low or a missing value. If still active, close at end. Return a list of
(start, stop) half-open active periods. active_time returns their total length. periods returns
one 'start,stop,duration' row with LF per period and no header. Keep existing APIs unchanged.""",
        {"series": SERIES + '''

def episodes(events, low, high, end):
    if low >= high:
        raise ValueError
    start = last = None
    result = []
    for t, v in events:
        if t >= end or last is not None and last >= t:
            raise ValueError
        last = t
        if start is None:
            if v is not None and v >= high:
                start = t
        elif v is None or v <= low:
            result.append((start,t))
            start = None
    if start is not None:
        result.append((start,end))
    return result
''',
         "stats": STATS + '''

def active_time(events, low, high, end):
    from readings.series import episodes
    return sum(b-a for a,b in episodes(events,low,high,end))
''',
         "export": EXPORT + r'''

def periods(events, low, high, end):
    from readings.series import episodes
    return "".join(f"{a},{b},{b-a}\n" for a,b in episodes(events,low,high,end))
'''},
        r'''from readings import series, stats, export
a = [(-2,3),(0,4),(1,3),(2,4),(3,None),(4,3),(6,5),(7,2),(8,4)]
self.assertEqual(series.episodes(iter(a),2,4,10),[(0,3),(6,7),(8,10)])
self.assertEqual(stats.active_time(iter(a),2,4,10),6)
self.assertEqual(export.periods(iter(a),2,4,10),"0,3,3\n6,7,1\n8,10,2\n")
for f,empty in [(series.episodes,[]),(stats.active_time,0),(export.periods,"")]:
    self.assertEqual(f([],1,2,0),empty)
    for args in [([],2,2,1),([],3,2,4),(a,2,4,8),(a+a,2,4,30),([(0,1),(0,2)],1,2,3)]:
        with self.assertRaises(ValueError):
            f(*args)
'''),
}

MUTATIONS = {
    "backfill": ("series", "dict(events)", "dict((k,v) for k,v in events if v is not None)"),
    "singlepass": ("series", "for t, v in events:", "for t, v in list(events):"),
    "grid": ("series", "points = list(events)", "points = [(t,v) for t,v in events if v is not None]"),
    "episodes": ("series", "v <= low", "v < low"),
}
