"""flaky-tests: the test cases that pass in one run and fail in another, across the JUnit XML reports given in run order. A
test is keyed by its classname (its suite when it has none) and its name. In one run a test failed if any of its cases
failed or errored, else passed if any passed, else was skipped; a test a run does not hold is not in that run. A test is
flaky when it passed in some run and failed in another. A report that is not a JUnit report stops the card, named."""
import math
import xml.etree.ElementTree as ET

from cardkit import emit, fail, has_dtd, read_input, utf8_text

ROWS = 300  # rows the facts keep (the rest are counted in omitted)
KIND = {"failure": "failure", "error": "error", "skipped": "skipped"}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def seconds(v):
    try:
        t = float(v)
    except (TypeError, ValueError):
        return None
    return t if math.isfinite(t) and t >= 0 else None


def case_of(el, suite):
    kind, message = "passed", ""
    for ch in el:
        if local(ch.tag) in KIND:
            kind = KIND[local(ch.tag)]
            lines = [x.strip() for x in (ch.text or "").splitlines() if x.strip()]
            attr = (ch.get("message") or "").strip()
            message = attr.splitlines()[0].strip() if attr else (lines[0] if lines else "")
            break
    return {"suite": suite, "classname": el.get("classname", ""), "name": el.get("name", ""), "kind": kind,
            "message": message[:300]}


def junit_cases(text):
    """(cases, None), or (None, why) when the text is no JUnit report."""
    data = text.lstrip("\ufeff").encode("utf-8")
    if has_dtd(data):  # a DTD can expand entities: such a file is refused, not parsed
        return None, "has a DTD or entity declaration, refused (a report never needs one)"
    try:
        root = ET.fromstring(data)
    except (ET.ParseError, LookupError, ValueError) as e:  # the last two: an encoding the parser doesn't know
        return None, f"not well-formed XML: {e}"
    if local(root.tag) not in ("testsuite", "testsuites"):
        return None, f"not a JUnit report: its root is <{local(root.tag)}>"
    cases = []

    def visit(el, suite):
        for ch in el:
            tag = local(ch.tag)
            if tag == "testsuite":
                visit(ch, ch.get("name", ""))
            elif tag == "testcase":
                cases.append(case_of(ch, suite))

    visit(root, root.get("name", "") if local(root.tag) == "testsuite" else "")
    return cases, None


def key_of(c):
    return (c["classname"] or c["suite"], c["name"])


def run_status(cases):
    """{test key: (passed, failed or skipped, message)} for one run."""
    out = {}
    for c in cases:
        k, cur, kind = key_of(c), out.get(key_of(c)), c["kind"]
        if kind in ("failure", "error"):
            if cur is None or cur[0] != "failed":
                out[k] = ("failed", c["message"])
        elif kind == "passed":
            if cur is None or cur[0] == "skipped":
                out[k] = ("passed", "")
        elif cur is None:
            out[k] = ("skipped", "")
    return out


inp = read_input()["inputs"]
paths = inp["paths"]
seen = {}  # test key -> [(run file, status, message)] in run order
for p in paths:
    text = utf8_text(p)
    if text is None:
        fail(f"{p} isn't UTF-8 text, so it is no JUnit report")
    cases, why = junit_cases(text)
    if why:
        fail(f"{p} isn't a JUnit report: {why}")
    for k, (status, message) in run_status(cases).items():
        seen.setdefault(k, []).append((p, status, message))
flaky = []
for k, runs in seen.items():
    statuses = {s for _, s, _ in runs}
    if "passed" in statuses and "failed" in statuses:
        flaky.append({"classname": k[0], "name": k[1],
                      "passed_in": [p for p, s, _ in runs if s == "passed"],
                      "failed_in": [p for p, s, _ in runs if s == "failed"],
                      "messages": [{"file": p, "message": m} for p, s, m in runs if s == "failed"]})
flaky.sort(key=lambda r: (r["classname"], r["name"]))
emit({"runs": paths, "tests": len(seen), "flaky": len(flaky), "rows": flaky[:ROWS],
      "omitted": max(0, len(flaky) - ROWS)})
