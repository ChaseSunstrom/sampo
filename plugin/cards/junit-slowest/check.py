"""junit-slowest's checker: a fresh reading of each file in scope (the same reading as gen.py, run again on the snapshot),
then each fact is compared: the file, case and timed counts, the unparsed files, the slowest cases and suites in order, and
the per-file totals."""
import glob
import math
import os
import xml.etree.ElementTree as ET

from cardkit import fail, has_dtd, read_input, utf8_text

ROWS = 300


def local(tag):
    return tag.rsplit("}", 1)[-1]


def seconds(v):
    try:
        t = float(v)
    except (TypeError, ValueError):
        return None
    return t if math.isfinite(t) and 0 <= t <= 1e12 else None


def case_of(el, suite):
    return {"suite": suite, "classname": el.get("classname", ""), "name": el.get("name", ""),
            "time": seconds(el.get("time"))}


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
facts, top = inp["facts"], inp["inputs"].get("top", 10)
if not isinstance(facts, dict) or not isinstance(facts.get("slowest_cases"), list) \
        or not isinstance(facts.get("slowest_suites"), list) or not isinstance(facts.get("files_total"), list):
    fail("the timing isn't an object with slowest_cases, slowest_suites and files_total lists")
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
case_rows, suite_rows, file_rows, unparsed = [], [], [], []
files = cases_n = timed = 0
for name in names:
    text = utf8_text(name)
    if text is None:
        unparsed.append({"file": name, "error": "not UTF-8 text"})
        continue
    cases, suites, reported, why = junit_parse(text)
    if why:
        unparsed.append({"file": name, "error": why})
        continue
    files += 1
    total = 0.0
    for c in cases:
        cases_n += 1
        if c["time"] is None:
            continue
        timed += 1
        total += c["time"]
        case_rows.append({"file": name, "suite": c["suite"], "classname": c["classname"], "name": c["name"],
                          "seconds": round(c["time"], 3)})
    for s in suites:
        has = s["reported"] is not None
        suite_rows.append({"file": name, "suite": s["suite"], "seconds": round(s["reported"] if has else s["summed"], 3),
                           "source": "reported" if has else "summed"})
    file_rows.append({"file": name, "seconds": round(total, 3),
                      "reported": round(reported, 3) if reported is not None else None})
case_rows.sort(key=lambda r: (-r["seconds"], r["file"], r["suite"], r["classname"], r["name"]))
suite_rows.sort(key=lambda r: (-r["seconds"], r["file"], r["suite"]))
if facts.get("files") != files or facts.get("cases") != cases_n or facts.get("timed") != timed \
        or facts.get("untimed") != cases_n - timed:
    fail(f"the scope holds {files} JUnit files, {cases_n} cases, {timed} timed; the facts say {facts.get('files')}, "
         f"{facts.get('cases')}, {facts.get('timed')}")
if facts.get("unparsed") != unparsed:
    fail(f"the unparsed files are {unparsed}; the facts say {facts.get('unparsed')}")
if facts.get("slowest_cases") != case_rows[:top]:
    fail(f"the slowest cases are {case_rows[:top][:1]}...; the facts say {facts.get('slowest_cases')[:1]}...")
if facts.get("slowest_suites") != suite_rows[:top]:
    fail(f"the slowest suites are {suite_rows[:top][:1]}...; the facts say {facts.get('slowest_suites')[:1]}...")
if facts["files_total"] != file_rows[:ROWS] or facts.get("omitted_files") != max(0, len(file_rows) - ROWS):
    fail(f"the per-file totals differ from a fresh reading: first fresh {file_rows[:1]}, facts {facts['files_total'][:1]}")
