"""junit-slowest: the slowest test cases and testsuites of the JUnit XML files in scope, by their time attributes. A case
with no usable time attribute is untimed and left out of the timing. A suite's seconds are its time attribute, or, when it
has none, the sum of its own cases' times (source says which). A file's seconds are the sum of its timed cases, and its
reported is the root element's time attribute. A file that is not well-formed XML, or not a JUnit report, is named in unparsed."""
import glob
import math
import os
import xml.etree.ElementTree as ET

from cardkit import emit, fail, has_dtd, read_input, utf8_text

ROWS = 300  # file rows the facts keep (the rest are counted in omitted_files)


def local(tag):
    return tag.rsplit("}", 1)[-1]  # a namespaced tag, {uri}testcase, reads as testcase


def seconds(v):
    try:
        t = float(v)
    except (TypeError, ValueError):
        return None
    return t if math.isfinite(t) and 0 <= t <= 1e12 else None  # no run takes longer, and sums stay finite


def case_of(el, suite):
    return {"suite": suite, "classname": el.get("classname", ""), "name": el.get("name", ""),
            "time": seconds(el.get("time"))}


def junit_parse(text):
    """(cases, suites, the root's reported seconds, None), or (None, None, None, why) when the text is no JUnit report."""
    data = text.lstrip("\ufeff").encode("utf-8")
    if has_dtd(data):  # a DTD can expand entities: such a file is refused, not parsed
        return None, None, None, "has a DTD or entity declaration, refused (a report never needs one)"
    try:
        root = ET.fromstring(data)
    except (ET.ParseError, LookupError, ValueError) as e:  # the last two: an encoding the parser doesn't know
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


inp = read_input()["inputs"]
path, top = inp["path"], inp.get("top", 10)
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
if not names:
    fail(f"no file in the worktree matches {path!r}")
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
emit({"path": path, "top": top, "files": files, "cases": cases_n, "timed": timed, "untimed": cases_n - timed,
      "slowest_cases": case_rows[:top], "slowest_suites": suite_rows[:top], "files_total": file_rows[:ROWS],
      "omitted_files": max(0, len(file_rows) - ROWS), "unparsed": unparsed})
