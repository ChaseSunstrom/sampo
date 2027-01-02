"""test-durations-diff's checker: both reports are read again from the snapshot (the same reading as gen.py), the compared,
unchanged, only-in-one counts and the slowdown and speedup lists are rebuilt, and each fact must match them."""
import math
import xml.etree.ElementTree as ET

from cardkit import fail, has_dtd, read_input, utf8_text


def local(tag):
    return tag.rsplit("}", 1)[-1]


def seconds(v):
    try:
        t = float(v)
    except (TypeError, ValueError):
        return None
    return t if math.isfinite(t) and 0 <= t <= 1e12 else None


def junit_times(text):
    data = text.lstrip("\ufeff").encode("utf-8")
    if has_dtd(data):
        return None, "has a DTD or entity declaration, refused (a report never needs one)"
    try:
        root = ET.fromstring(data)
    except (ET.ParseError, LookupError, ValueError) as e:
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


inp = read_input()
facts, a_path, b_path, top = inp["facts"], inp["inputs"]["a"], inp["inputs"]["b"], inp["inputs"].get("top", 10)
if not isinstance(facts, dict) or not isinstance(facts.get("slowdowns"), list) or not isinstance(facts.get("speedups"), list):
    fail("the comparison isn't an object with slowdowns and speedups lists")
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
moves = [(tb[k] - ta[k], {"classname": k[0], "name": k[1], "a": round(ta[k], 3), "b": round(tb[k], 3),
                          "delta": round(tb[k] - ta[k], 3)}) for k in both]
slow = sorted((x for x in moves if x[0] > 0), key=lambda x: (-x[0], x[1]["classname"], x[1]["name"]))
fast = sorted((x for x in moves if x[0] < 0), key=lambda x: (x[0], x[1]["classname"], x[1]["name"]))
counts = (len(both), sum(1 for x in moves if x[0] == 0), sum(1 for k in ta if k not in tb),
          sum(1 for k in tb if k not in ta))
if (facts.get("compared"), facts.get("unchanged"), facts.get("only_in_a"), facts.get("only_in_b")) != counts:
    fail(f"the runs give compared, unchanged, only in a, only in b = {counts}; the facts say "
         f"{facts.get('compared')}, {facts.get('unchanged')}, {facts.get('only_in_a')}, {facts.get('only_in_b')}")
if facts["slowdowns"] != [x[1] for x in slow[:top]]:
    fail(f"the slowdowns are {[x[1] for x in slow[:top]][:1]}...; the facts say {facts['slowdowns'][:1]}...")
if facts["speedups"] != [x[1] for x in fast[:top]]:
    fail(f"the speedups are {[x[1] for x in fast[:top]][:1]}...; the facts say {facts['speedups'][:1]}...")
