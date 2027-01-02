"""flaky-tests' checker: each run is read again from the snapshot (the same reading as gen.py), the test keys and their
per-run results are rebuilt, and the facts must match: the runs in order, the distinct test count, and every flaky test
with the runs that passed and failed it and each failing run's message."""
import math
import xml.etree.ElementTree as ET

from cardkit import fail, has_dtd, read_input, utf8_text

ROWS = 300
KIND = {"failure": "failure", "error": "error", "skipped": "skipped"}


def local(tag):
    return tag.rsplit("}", 1)[-1]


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
    data = text.lstrip("\ufeff").encode("utf-8")
    if has_dtd(data):
        return None, "has a DTD or entity declaration, refused (a report never needs one)"
    try:
        root = ET.fromstring(data)
    except (ET.ParseError, LookupError, ValueError) as e:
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


inp = read_input()
facts, paths = inp["facts"], inp["inputs"]["paths"]
if not isinstance(facts, dict) or not isinstance(facts.get("rows"), list):
    fail("the flaky list isn't an object with a rows list")
seen = {}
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
if facts.get("runs") != paths or facts.get("tests") != len(seen) or facts.get("flaky") != len(flaky):
    fail(f"the runs hold {len(seen)} distinct tests and {len(flaky)} flaky ones; the facts say {facts.get('tests')} and "
         f"{facts.get('flaky')}")
if facts["rows"] != flaky[:ROWS] or facts.get("omitted") != max(0, len(flaky) - ROWS):
    fail(f"the flaky tests differ from a fresh comparison: first fresh {flaky[:1]}, facts {facts['rows'][:1]}")
