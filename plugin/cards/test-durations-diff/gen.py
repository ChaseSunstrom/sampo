"""test-durations-diff: the per-test durations of two JUnit XML runs, compared. A test is keyed by its classname (its suite when it
has none) and its name; its time in a run is the sum of its timed cases (a repeated test adds up). A test is compared when
both runs time it. Slowdowns are the tests whose time rose (largest first), speedups those whose time fell (largest first).
A report that is not a JUnit report stops the card, named."""
import math
import xml.etree.ElementTree as ET

from cardkit import emit, fail, has_dtd, read_input, utf8_text


def local(tag):
    return tag.rsplit("}", 1)[-1]


def seconds(v):
    try:
        t = float(v)
    except (TypeError, ValueError):
        return None
    return t if math.isfinite(t) and 0 <= t <= 1e12 else None  # no run takes longer, and sums stay finite


def junit_times(text):
    """({test key: total seconds} for the timed tests, None), or (None, why) when the text is no JUnit report."""
    data = text.lstrip("\ufeff").encode("utf-8")
    if has_dtd(data):  # a DTD can expand entities: such a file is refused, not parsed
        return None, "has a DTD or entity declaration, refused (a report never needs one)"
    try:
        root = ET.fromstring(data)
    except (ET.ParseError, LookupError, ValueError) as e:  # the last two: an encoding the parser doesn't know
        return None, f"not well-formed XML: {e}"
    if local(root.tag) not in ("testsuite", "testsuites"):
        return None, f"not a JUnit report: its root is <{local(root.tag)}>"
    times = {}

    def visit(el, suite):
        for ch in el:
            tag = local(ch.tag)
            if tag == "testsuite":
                visit(ch, ch.get("name", ""))
            elif tag == "testcase":
                t = seconds(ch.get("time"))
                if t is not None:
                    key = (ch.get("classname", "") or suite, ch.get("name", ""))
                    times[key] = times.get(key, 0.0) + t

    visit(root, root.get("name", "") if local(root.tag) == "testsuite" else "")
    return times, None


inp = read_input()["inputs"]
a_path, b_path, top = inp["a"], inp["b"], inp.get("top", 10)
runs = {}
for p in (a_path, b_path):
    text = utf8_text(p)
    if text is None:
        fail(f"{p} isn't UTF-8 text, so it is no JUnit report")
    times, why = junit_times(text)
    if why:
        fail(f"{p} isn't a JUnit report: {why}")
    runs[p] = times
ta, tb = runs[a_path], runs[b_path]
both = [k for k in ta if k in tb]
# the raw difference decides the side; the rounded figures are only what is shown
moves = [(tb[k] - ta[k], {"classname": k[0], "name": k[1], "a": round(ta[k], 3), "b": round(tb[k], 3),
                          "delta": round(tb[k] - ta[k], 3)}) for k in both]
slow = sorted((x for x in moves if x[0] > 0), key=lambda x: (-x[0], x[1]["classname"], x[1]["name"]))
fast = sorted((x for x in moves if x[0] < 0), key=lambda x: (x[0], x[1]["classname"], x[1]["name"]))
emit({"a": a_path, "b": b_path, "top": top, "compared": len(both),
      "unchanged": sum(1 for x in moves if x[0] == 0), "only_in_a": sum(1 for k in ta if k not in tb),
      "only_in_b": sum(1 for k in tb if k not in ta),
      "slowdowns": [x[1] for x in slow[:top]], "speedups": [x[1] for x in fast[:top]]})
