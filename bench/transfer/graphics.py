"""A snapshot of four real Sampo modules. Only source under this pinned revision enters the worker."""
import hashlib
from pathlib import Path
import subprocess

REVISION = "dabb7fff85bc8dc36495c3c24f44a78667e89532"
DIGESTS = {
    "img": "41dbd097e2dd6ceac45858d07ad6f1f35599efac0ef0a563be89cb0165000536",
    "picture": "1b13a751395564b33ea6475e04e4ed6363001e342dcc90fba37ca26f09f07445",
    "marks": "d23b88aacdfda258475078bf1424b4f5ed8a451d7e79ed9c11f1c795bf3ddcef",
    "panelmotion": "c593eaaa63e77d7e32e69466d1cd4a0080ed926d59086266d7b0b781ad66644a",
}


def module(name):
    root = Path(__file__).resolve().parents[2]
    path = f"plugin/lib/sampo/{name}.py"
    data = (root / path).read_bytes() if (root / path).is_file() else b""
    if hashlib.sha256(data).hexdigest() != DIGESTS[name]:
        data = subprocess.check_output(["git", "-C", str(root), "show", REVISION + ":" + path])
    if hashlib.sha256(data).hexdigest() != DIGESTS[name]:
        raise RuntimeError("snapshot changed")
    return data.decode()


BASE = {"graphics/__init__.py": "", **{f"graphics/{name}.py": module(name) for name in DIGESTS}}
REGRESSION = '''from graphics import img, marks, panelmotion, picture
a = img.Image(1,1,"rgba",8,bytes([0,1,2,0]))
b = a._replace(rgba=bytes([255,255,255,0]))
self.assertEqual(img.diff(a,b), {"changed":0,"total":1,"bbox":None})
self.assertEqual(img.diff(a,b._replace(rgba=bytes([0,1,2,255])))["changed"],1)
self.assertEqual(marks.sprite().count("<symbol "), len(marks.ICONS))
self.assertEqual(picture.stations({})[0]["head"],"0 building")
self.assertIn("<svg", panelmotion.frame("<svg/>", 0))
'''

IMAGE = BASE["graphics/img.py"]
MOTION = BASE["graphics/panelmotion.py"]
MARKS = BASE["graphics/marks.py"]
PICTURE = BASE["graphics/picture.py"]

TASKS = {
    "masks": (
        """We compare screen captures with several moving clocks. Extend graphics.img.diff with an
optional keyword ignore=(), an iterable of integer rectangles (left, top, right, bottom) in pixel
coordinates. Treat each as half-open on the right and bottom, clip to the image and ignore empty
or reversed rectangles. Pixels in their union always count as unchanged, including for bbox and
the optional faded image. Keep total equal to the whole image area. Rectangles can be a one-shot
generator. Preserve tolerance, transparency, size checks and old positional calls.""",
        {"img": IMAGE.replace("def diff(a, b, tol=0, image=False):", "def diff(a, b, tol=0, image=False, *, ignore=()):")
         .replace("    w, row, changed, box, out =", "    masks = list(ignore)\n    w, row, changed, box, out =")
         .replace("if _differ(ra[", "if not any(l <= x < r and t <= y < btm for l,t,r,btm in masks) and _differ(ra[")},
        '''from pristine import img as old
from graphics import img
from random import Random
rng = Random(94)
def picture(data):
    return img.Image(11,7,"rgba",8,bytes(data))
a = picture(rng.randbytes(11*7*4))
b = picture(rng.randbytes(11*7*4))
for count in range(15):
    boxes = [tuple(rng.randrange(-5,16) for i in range(4)) for _ in range(count)]
    if count == 1:
        boxes = [(0,0,11,7)]
    pixels = bytearray(b.rgba)
    for l,t,r,bottom in boxes:
        for y in range(max(0,t),min(7,bottom)):
            for x in range(max(0,l),min(11,r)):
                i = 4*(y*11+x)
                pixels[i:i+4] = a.rgba[i:i+4]
    for tol in [0,115,255]:
        self.assertEqual(img.diff(a,b,tol,True,ignore=iter(boxes)), old.diff(a,picture(pixels),tol,True))
with self.assertRaises(ValueError):
    img.diff(a,b._replace(width=12),ignore=[(-1,-1,80,80)])
'''),
    "symbols": (
        """Two inline icon sheets can have the same symbol IDs. Extend graphics.marks.sprite
with keyword-only names=None and prefix="". When names is None use the complete original icon
order. Otherwise use the iterable's order, dropping repeats after the first. Allow one-shot inputs
and an empty iterable. Each symbol ID is the prefix plus its original name, escaped so a prefix
containing ampersand or quotes round-trips through XML. Unknown names raise KeyError. Keep path
data, viewBox, styling and stroke width. Calling with the old arguments must produce byte-identical
output, even after selecting a subset. Leave ICONS untouched.""",
        {"marks": MARKS.replace("def sprite(stroke=2.0):", 'def sprite(stroke=2.0, *, names=None, prefix=""):')
         .replace('id="{n}" viewBox=', 'id="{html.escape(prefix)}{n}" viewBox=')
         .replace("for n, d in ICONS.items())", "for n, d in ((k, ICONS[k]) for k in dict.fromkeys(ICONS if names is None else names)))")},
        '''from pristine import marks as old
from graphics import marks
import xml.etree.ElementTree as ET
icons = dict(marks.ICONS)
original = old.sprite(1.5)
a,b = list(icons)[:2]
prefix = '5"&<'
nodes = list(ET.fromstring(marks.sprite(1.5,names=iter([b,a,b]),prefix=prefix)))
self.assertEqual([n.get("id") for n in nodes],[prefix+b,prefix+a])
for name, node in zip((b,a),nodes):
    self.assertEqual(node[0].get("d"),icons[name])
    self.assertEqual(node.get("stroke-width"),"1.5")
    self.assertEqual(node.get("viewBox"),f"0 0 {marks.GRID} {marks.GRID}")
self.assertEqual(list(ET.fromstring(marks.sprite(names=[]))),[])
with self.assertRaises(KeyError):
    marks.sprite(names=[a,"absent_symbol_551"])
self.assertEqual(icons,marks.ICONS)
self.assertEqual(marks.sprite(1.5,names=list(icons)),original)
self.assertEqual(marks.sprite(1.5),original)
'''),
    "frames": (
        """Add graphics.panelmotion.frames(svg_text, phases, loop_s=1.0) to render a sequence
without parsing XML again for each phase. Return a list of strings, exactly the results of calling
frame on each input in order, including repeats, negative phases and phase jumps. Parse once with
the same ET.fromstring as frame, even when phases is empty. Keep the original input validation
including invalid SVG, finite phases and finite positive loop duration. With no phases still validate
the duration, markup and root. Accept one-shot iterables. Keep frame's API and results unchanged.""",
        {"panelmotion": MOTION[:MOTION.index("def frame(")] + '''def frame(svg_text, t, loop_s=1.0):
    return frames(svg_text, (t,), loop_s)[0]


def frames(svg_text, phases, loop_s=1.0):
    import copy
''' + MOTION[MOTION.index("    if not (isinstance(loop_s"):MOTION.index("    if not (isinstance(t,")]
         + MOTION[MOTION.index('    if "<!DOCTYPE"'):MOTION.index("    _play(root,")] + '''
    results = []
    for t in phases:
        if not (isinstance(t, (int,float)) and math.isfinite(t)):
            raise ValueError("expected a finite phase")
        current = copy.deepcopy(root)
        _play(current, float(t)*float(loop_s))
        out = []
        _write(current,out)
        results.append("".join(out))
    return results
''' + MOTION[MOTION.index("\n\n# ----", MOTION.index("def frame(")):]},
        '''from pristine import panelmotion as old
from graphics import panelmotion as m
from unittest.mock import patch
doc = '<svg><rect x="10"><animate attributeName="x" values="4;12;4" dur="2s" repeatCount="indefinite"/></rect></svg>'
times = [0.25,0.5,0.25,1,-0.5]
expected = [old.frame(doc,t,2) for t in times]
self.assertEqual([m.frame(doc,t,2) for t in times],expected)
self.assertGreater(len(set(expected)),1)
for phases in (times,[]):
    with patch.object(m.ET,"fromstring",wraps=m.ET.fromstring) as parse:
        self.assertEqual(m.frames(doc,iter(phases),2),expected if phases else [])
        self.assertEqual(parse.call_count,1)
for args in [("<svg>",[]), ("<g/>",[]), (doc,[],0), (doc,[],float("inf")), (doc,[0,float("nan")])]:
    with self.assertRaises(ValueError):
        m.frames(*args)
'''),
    "activity": (
        """The Factory map needs to explain what changed as samples arrive. Add the lazy iterator
graphics.picture.changes(samples), where samples yields (integer sequence number, view) pairs.
Ignore samples whose sequence number is not strictly greater than the last accepted number. Accept
any first number, even negative. Always update the last accepted number, even on a visually identical
sample. For the first accepted view emit (sequence, station_dict) for each entry in stations(view).
For later views emit only rows that changed from the last accepted view, matching by station name,
comparing the complete dict, in current station order. All views have the same set of stations.
Yield independent dicts, so a caller changing one will not affect comparisons. Never read the next
sample while there are still rows to emit. Leave views alone. No changes to the existing station
display.""",
        {"picture": PICTURE + '''

def changes(samples):
    last, previous = None, {}
    for seq, view in samples:
        if last is not None and seq <= last:
            continue
        last = seq
        current = {r["name"]:r for r in stations(view)}
        for name,row in current.items():
            if previous.get(name) != row:
                yield seq, row.copy()
        previous = current
'''},
        '''from pristine import picture as old
from graphics import picture
import copy
samples = [(-2,{}), (5,{}), (4,{"queue_total":9}), (5,{"queue_total":6}),
           (6,{"train":{"running":True},"queue_total":2}), (7,{})]
backup = copy.deepcopy(samples)
seen = []
def stream():
    for item in samples:
        seen.append(item[0])
        yield item
events = iter(picture.changes(stream()))
for expected in old.stations({}):
    n,row = next(events)
    self.assertEqual((n,row),(-2,expected))
    self.assertEqual(seen,[-2])
    row["head"] = "edited"
expected = [(n,row) for n,view in samples[-2:] for row in old.stations(view) if row["name"] in ("QUEUE","TRAIN")]
self.assertEqual(list(events),expected)
self.assertEqual(samples,backup)
self.assertEqual(list(picture.changes([])),[])
'''),
}

MUTATIONS = {
    "masks": ("img", "l <= x < r", "l <= x <= r"),
    "symbols": ("marks", "ICONS if names is None else names", "names or ICONS"),
    "frames": ("panelmotion", "current = copy.deepcopy(root)", "current = root"),
    "activity": ("picture", "yield seq, row.copy()", "yield seq, row"),
}
