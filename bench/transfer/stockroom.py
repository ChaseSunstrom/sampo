"""Independent changes to a small warehouse. All day numbers and quantities are integers."""

BASE = {
    "stockroom/__init__.py": "",
    "stockroom/lots.py": '''from dataclasses import dataclass


@dataclass
class Lot:
    code: str
    sku: str
    units: int
    expires: int | None = None


def available(lots, sku):
    return sum(x.units for x in lots if x.sku == sku)
''',
    "stockroom/orders.py": '''from stockroom.lots import available


def shortages(lots, order):
    return {sku: n - available(lots, sku) for sku, n in order.items()
            if n > available(lots, sku)}
''',
}
REGRESSION = '''from stockroom.lots import Lot, available
from stockroom.orders import shortages
lots = [Lot("C","p",2,0), Lot("A","q",6), Lot("B","p",1)]
self.assertEqual(available(lots, "p"), 3)
self.assertEqual(shortages(lots, {"p":4,"q":6,"r":3}), {"p":1,"r":3})
'''

TASKS = {
    "expiry": (
        """Implement expiry-aware reservations in stockroom.orders.
Lots are a list of Lot objects with distinct codes and nonnegative units. Add optional day=None to
orders.shortages. Keep its old behavior when omitted. Keep lots.available unchanged. On an integer day a lot is usable
only if expires is None or expires > day. Add orders.reserve(lots, order, day), with an integer day.
The order maps SKU strings to positive integer quantities. Raise ValueError on any shortage with
no changes at all. Otherwise decrement the original Lot objects without reordering or removing any.
For each SKU in order insertion order, take the earliest expiry first (None last), breaking ties
by ascending code. Return a list of (code, units_taken) pairs for positive takes in that order.
Leave the order alone. Empty orders succeed.""",
        {
            "orders": '''def shortages(lots, order, day=None):
    from stockroom.lots import available
    usable = [x for x in lots if day is None or x.expires is None or x.expires > day]
    return {sku: n - available(usable, sku) for sku, n in order.items()
            if n > available(usable, sku)}

def reserve(lots, order, day):
    if shortages(lots, order, day):
        raise ValueError
    taken = []
    for sku, n in order.items():
        for item in sorted(lots, key=lambda x: (x.expires is None, x.expires, x.code)):
            if item.sku != sku or item.expires is not None and item.expires <= day:
                continue
            count = min(n, item.units)
            if count:
                item.units -= count
                taken.append((item.code, count))
                n -= count
    return taken
''',
        },
        '''from stockroom.lots import Lot, available
from stockroom.orders import reserve, shortages
lots = [Lot("a","x",7), Lot("c","x",1,3), Lot("z","x",4,0), Lot("b","x",2,3), Lot("q","y",2)]
ids = list(map(id, lots))
self.assertEqual(available(lots, "x"), 14)
self.assertEqual(shortages(lots, {"x":11, "y":1}, 0), {"x":1})
self.assertEqual(shortages(lots, {"x":11}, -1), {})
with self.assertRaises(ValueError):
    reserve(lots, {"y":1,"x":11}, 0)
self.assertEqual([x.units for x in lots], [7,1,4,2,2])
order = {"y":1,"x":4}
self.assertEqual(reserve(lots, order, 0), [("q",1),("b",2),("c",1),("a",1)])
self.assertEqual([x.units for x in lots], [6,0,4,0,1])
self.assertEqual(list(map(id, lots)), ids)
self.assertEqual(order, {"y":1,"x":4})
self.assertEqual(reserve(lots, {}, 4), [])
'''),
    "journals": (
        """Implement stockroom.journal.apply(lots, events). Lots is a list of Lot objects with unique
codes. Events is a one-shot iterable of (event_id, source_code, destination_code, quantity).
The first three fields are strings. Each event moves a positive int number of units between distinct
existing lots of the same SKU. Booleans are invalid. Ignore identical repetitions of an event ID
within this call, but reject any ID reused with different fields. Validate every event, including
repeats. Apply in order, never borrowing from a later credit. Raise ValueError on any violation
including negative balances, leaving every original lot untouched. On success update units on the
original objects, keep list order, and return a dict mapping just the changed lot codes to signed
net changes. Omit zeros. No persistence across calls.""",
        {"journal": '''def apply(lots, events):
    stock = {x.code: x for x in lots}
    left = {x.code: x.units for x in lots}
    seen = {}
    for key, src, dst, n in events:
        if type(n) is not int or n <= 0 or src == dst or src not in stock or dst not in stock:
            raise ValueError
        if stock[src].sku != stock[dst].sku:
            raise ValueError
        if key in seen:
            if seen[key] != (src, dst, n):
                raise ValueError
            continue
        if left[src] < n:
            raise ValueError
        seen[key] = (src, dst, n)
        left[src] -= n
        left[dst] += n
    result = {x.code: left[x.code]-x.units for x in lots if left[x.code] != x.units}
    for x in lots:
        x.units = left[x.code]
    return result
'''},
        '''from stockroom.lots import Lot
from stockroom.journal import apply
a,b,c,d = Lot("a","X",3),Lot("b","X",0),Lot("c","X",1),Lot("d","Y",0)
lots = [a,c,b,d]
one = ("one","a","b",1)
for bad in [("one","a","b",2),("one","a","b",True),("x","a","b",3),("x","a","d",1),
            ("x","a","b",0),("x","a","b",-1),("x","a","a",1),("x","D","b",1)]:
    with self.assertRaises(ValueError):
        apply(lots, iter([one,bad,("undo","b","a",1)]))
    self.assertEqual((a.units,b.units,c.units,d.units),(3,0,1,0))
self.assertEqual(apply(lots, iter([one,("two","b","c",1),one])), {"a":-1,"c":1})
self.assertEqual((a.units,b.units,c.units),(2,0,2))
self.assertEqual(apply(lots,[one]), {"a":-1,"b":1})
self.assertEqual(list(map(id,lots)), list(map(id,[a,c,b,d])))
'''),
    "sealed": (
        """Implement stockroom.orders.sealed(lots, sku, need). Return a sorted tuple of unique lot
codes to ship at least need units of sku in whole lots. First minimize excess units, then number of
lots, then the sorted code tuple lexicographically. Return None if impossible and () for need zero.
Ignore expiry. Do not mutate inputs. Codes are unique, units and need nonnegative integers.
Handle at least 64 lots totaling 5,000 units without enumerating subsets.""",
        {"orders": BASE["stockroom/orders.py"] + '''

def sealed(lots, sku, need):
    choices = {0: ()}
    for x in sorted(lots, key=lambda x: x.code):
        if x.sku != sku:
            continue
        for units, codes in list(choices.items()):
            total, candidate = units+x.units, codes+(x.code,)
            old = choices.get(total)
            if old is None or (len(candidate), candidate) < (len(old), old):
                choices[total] = candidate
    return choices.get(min((n for n in choices if n >= need), default=None))
'''},
        '''from itertools import combinations
from stockroom.lots import Lot
from stockroom.orders import sealed
lots = [Lot(str(i),"z",n) for i,n in enumerate([6,8,6,2,5,0,9,2])]
lots.reverse()
lots.append(Lot("q","other",7))
original = repr(lots)
choices = [(sum(t.units for t in c),len(c),tuple(sorted(t.code for t in c)))
           for n in range(9) for c in combinations(lots[:-1], n)]
for need in range(42):
    best = min((x for x in choices if x[0]>=need), default=None)
    self.assertEqual(sealed(lots, "z", need), best and best[2])
self.assertEqual(repr(lots), original)
many = [Lot(f"{i:02}", "a", 75) for i in range(64)]
self.assertEqual(sealed(many,"a",2399), tuple(f"{i:02}" for i in range(32)))
'''),
    "inventory": (
        """Add stockroom.snapshot.dumps(lots) and loads(text). Write one JSON line per Lot sorted
by code, with exactly code, sku, units, expires keys sorted alphabetically, no extra whitespace,
Unicode literal as in ensure_ascii=False, and a final newline for every record (empty input gives
the empty string). Accept an iterable and leave lot objects alone. Read nonblank lines as JSON
objects, ignoring blank lines. Accept just those four keys or the older three without expires
(default None). Reject duplicate JSON keys even when equal. Return a list of Lot objects in file
order. Both ways require unique nonempty string codes, nonempty string SKUs, nonnegative int units
and int or None expires. Reject booleans as numbers. Raise ValueError on any invalid data. For
loads include 'line N' in the error for the first invalid physical line, counting blanks from 1.""",
        {"snapshot": '''import json
from stockroom.lots import Lot


def validate(x, seen):
    if not isinstance(x.code, str) or not x.code or x.code in seen or not isinstance(x.sku, str) or not x.sku:
        raise ValueError
    if type(x.units) is not int or x.units < 0 or (x.expires is not None and type(x.expires) is not int):
        raise ValueError
    seen.add(x.code)


def dumps(lots):
    rows = list(lots)
    seen = set()
    for x in rows:
        validate(x, seen)
    return "".join(json.dumps(dict(code=x.code, sku=x.sku, units=x.units, expires=x.expires),
                              ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\\n"
                   for x in sorted(rows, key=lambda item: item.code))


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def loads(text):
    out, seen = [], set()
    for n, line in enumerate(text.split("\\n"), 1):
        if not line.strip():
            continue
        try:
            x = Lot(**json.loads(line, object_pairs_hook=unique))
            validate(x, seen)
            out.append(x)
        except (TypeError, ValueError):
            raise ValueError(f"line {n}")
    return out
'''},
        r'''from stockroom.lots import Lot
from stockroom.snapshot import dumps, loads
a,b = Lot("a","café",3,-2), Lot("b","a\nb",0)
self.assertEqual(dumps(iter([b,a])), '{"code":"a","expires":-2,"sku":"café","units":3}\n{"code":"b","expires":null,"sku":"a\\nb","units":0}\n')
self.assertEqual(dumps([]), "")
self.assertEqual(loads(dumps([b])+dumps([a])), [b,a])
legacy = '{"code":"x","sku":"tea","units":0}'
self.assertEqual(loads(legacy), [Lot("x","tea",0)])
for bad in [legacy, '[]', 'oops', '{"code":"z","sku":"x","units":1,"units":1}',
            '{"code":"y","sku":"x","units":true}', '{"code":"y","sku":"x","units":3,"x":0}']:
    with self.assertRaisesRegex(ValueError,"line 3"):
        loads(legacy+"\n\n"+bad)
for bad in [a, Lot("b","s",True), Lot("b","",2), Lot("b","s",-1), Lot("b","s",0,False)]:
    with self.assertRaises(ValueError):
        dumps([a,bad])
'''),
}

# A plausible partial implementation for each request. Replace exactly one fragment in the reference.
MUTATIONS = {
    "expiry": ("orders", "x.expires > day", "x.expires >= day"),
    "journals": ("journal", "if seen[key] != (src, dst, n):", "if False:"),
    "sealed": ("orders", "(len(candidate), candidate) < (len(old), old)", "candidate < old"),
    "inventory": ("snapshot", "json.loads(line, object_pairs_hook=unique)", "json.loads(line)"),
}
