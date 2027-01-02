"""junit-failures: the failing, erroring and skipped test cases of the JUnit XML files in scope, each with its file, suite,
name, kind, message and first stack line. A case with a failure or error child is that kind; its message is the element's
message attribute, else the first line of its text, and its stack line is the first text line after that. A file that is
not well-formed XML, or whose root is not testsuite or testsuites, is named in unparsed."""
import glob
import math
import os
import xml.etree.ElementTree as ET

from cardkit import emit, fail, has_dtd, read_input, utf8_text

ROWS = 300  # rows the facts keep (the rest are counted in omitted)
KIND ={"failure": "failure", "error": "error", "skipped": "skipped"}


def local(tag):
    return tag.rsplit("}", 1)[-1]  # a namespaced tag, {uri}testcase, reads as testcase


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
    """(cases, suites, the root's reported seconds, None), or (None, None, None, why) when the text is no JUnit report.
    A suite is {suite, reported, summed}: its time attribute, and the sum of its own testcases' times."""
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
path = inp["path"]
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
if not names:
    fail(f"no file in the worktree matches {path!r}")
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
emit({"path": path, "files": files, "cases": cases_n, "passed": kinds["passed"], "failures": kinds["failure"],
      "errors": kinds["error"], "skipped": kinds["skipped"], "rows": rows[:ROWS],
      "omitted": max(0, len(rows) - ROWS), "unparsed": unparsed})
