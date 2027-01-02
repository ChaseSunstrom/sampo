"""junit-failures' checker: a fresh reading of each file in scope (the same reading as gen.py, run again on the snapshot),
then the facts are compared with it: the file, case and kind counts, every unparsed file, and every listed row."""
import glob
import math
import os
import xml.etree.ElementTree as ET

from cardkit import fail, has_dtd, read_input, utf8_text

ROWS = 300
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
    kind, message, stack = "passed", "", ""
    for ch in el:
        if local(ch.tag) in KIND:
            kind = KIND[local(ch.tag)]
            lines = [x.strip() for x in (ch.text or "").splitlines() if x.strip()]
            attr = (ch.get("message") or "").strip()
            if attr:
                message, stack = attr.splitlines()[0].strip(), (lines[0] if lines else "")
            else:
                message, stack = (lines[0] if lines else ""), (lines[1] if len(lines) > 1 else "")
            break
    return {"suite": suite, "classname": el.get("classname", ""), "name": el.get("name", ""),
            "time": seconds(el.get("time")), "kind": kind, "message": message[:300], "stack": stack[:300]}


def junit_parse(text):
    data = text.lstrip("\ufeff").encode("utf-8")
    if has_dtd(data):
        return None, None, None, "has a DTD or entity declaration, refused (a report never needs one)"
    try:
        root = ET.fromstring(data)
    except (ET.ParseError, LookupError, ValueError) as e:
        return None, None, None, f"not well-formed XML: {e}"
    if local(root.tag) not in ("testsuite", "testsuites"):
        return None, None, None, f"not a JUnit report: its root is <{local(root.tag)}>"
    cases, suites = [], []

    def visit(el, rec):
        for ch in el:
            tag = local(ch.tag)
            if tag == "testsuite":
                sub = {"suite": ch.get("name", ""), "reported": seconds(ch.get("time")), "summed": 0.0}
                suites.append(sub)
                visit(ch, sub)
            elif tag == "testcase":
                c = case_of(ch, rec["suite"] if rec else "")
                cases.append(c)
                if rec is not None and c["time"] is not None:
                    rec["summed"] += c["time"]

    if local(root.tag) == "testsuite":
        top = {"suite": root.get("name", ""), "reported": seconds(root.get("time")), "summed": 0.0}
        suites.append(top)
        visit(root, top)
    else:
        visit(root, None)
    return cases, suites, seconds(root.get("time")), None


inp = read_input()
facts, path = inp["facts"], inp["inputs"]["path"]
if not isinstance(facts, dict) or not isinstance(facts.get("rows"), list) or not isinstance(facts.get("unparsed"), list):
    fail("the failure list isn't an object with rows and unparsed lists")
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
rows, unparsed, files, cases_n = [], [], 0, 0
kinds = {"passed": 0, "failure": 0, "error": 0, "skipped": 0}
for name in names:
    text = utf8_text(name)
    if text is None:
        unparsed.append({"file": name, "error": "not UTF-8 text"})
        continue
    cases, _, _, why = junit_parse(text)
    if why:
        unparsed.append({"file": name, "error": why})
        continue
    files += 1
    for c in cases:
        cases_n += 1
        kinds[c["kind"]] += 1
        if c["kind"] != "passed":
            rows.append({"file": name, "suite": c["suite"], "classname": c["classname"], "name": c["name"],
                         "kind": c["kind"], "message": c["message"], "stack": c["stack"]})
if facts.get("files") != files or facts.get("cases") != cases_n:
    fail(f"the scope holds {files} JUnit files and {cases_n} test cases; the facts say {facts.get('files')} and "
         f"{facts.get('cases')}")
if (facts.get("passed"), facts.get("failures"), facts.get("errors"), facts.get("skipped")) != (
        kinds["passed"], kinds["failure"], kinds["error"], kinds["skipped"]):
    fail(f"the fresh kind counts are {kinds}; the facts say passed {facts.get('passed')}, failures "
         f"{facts.get('failures')}, errors {facts.get('errors')}, skipped {facts.get('skipped')}")
if facts.get("unparsed") != unparsed:
    fail(f"the unparsed files are {unparsed}; the facts say {facts.get('unparsed')}")
if facts["rows"] != rows[:ROWS] or facts.get("omitted") != max(0, len(rows) - ROWS):
    fail(f"the listed cases differ from a fresh reading: first fresh row {rows[:1]}, facts {facts['rows'][:1]}")
