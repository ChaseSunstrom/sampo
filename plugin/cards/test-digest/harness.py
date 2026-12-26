"""Parse a captured transcript. Frame labels are never filesystem paths to open."""
import os
import re
import stat

from cardkit import fail

CAP = 2 << 20  # same per-file bound as the card loader
TAIL = 15  # the last lines a truncated log keeps
CONTEXT = 3  # source lines shown either side of the line that raised
COUNT_KEYS = ("passed", "failed", "errors", "skipped")
PY_HEAD = re.compile(r"^_{3,} (.+?) _{3,}$")  # pytest's failure section, named for its test
UT_HEAD = re.compile(r"^(?:FAIL|ERROR): (\S+) \((.+)\)$")  # unittest's; the full test id is in the brackets
RS_HEAD = re.compile(r"^---- (.+?) stdout ----$")  # cargo's panic section, named for its test
FRAME = re.compile(r'^  File "(.+)", line (\d+), in (.+)$')  # a Python traceback frame
RS_PANIC = re.compile(r"^thread '.*' panicked at (\S+):(\d+):\d+:$")  # newer cargo: the message is the next line
RS_PANIC_OLD = re.compile(r"^thread '.*' panicked at '(.*)', (\S+):(\d+):\d+$")  # older cargo: the message comes first
END = re.compile(r"^(={5,}|Ran \d+ tests? in |failures:$|test result:|NO TESTS RAN)")  # where a section stops
EXC = re.compile(r"^([A-Za-z_][\w.]*)(?:: ?(.*))?$")  # an exception's line: its name, then its message
RESULT = re.compile(r"^(OK|FAILED)\b")  # unittest's result line
PY_FINAL = re.compile(r"^=*\s*((?:\d+ [a-z]+(?:, \d+ [a-z]+)*) in [\d.]+s)")  # pytest: 1 failed, 2 passed in 0.02s
PY_EMPTY = re.compile(r"^=*\s*no tests ran in [\d.]+s")
PY_SHORT = re.compile(r"^(FAILED|ERROR) (?!\()(\S+)(?: - (.*))?$")  # exclude unittest's FAILED (errors=1)
CARGO = re.compile(r"^test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored")
PY_WORDS = {"passed": "passed", "failed": "failed", "error": "errors", "errors": "errors", "skipped": "skipped"}

def source(rel):
    """Only the explicit files copied into the card's working directory or the checker's immutable view."""
    if any(name in ("", ".", "..") for name in rel.split("/")):
        fail("digest input must stay within its declared snapshot")
    try:
        parent = os.open(".", os.O_RDONLY | os.O_DIRECTORY)
        try:
            for name in rel.split("/")[:-1]:
                child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
                os.close(parent)
                parent = child
            fd = os.open(os.path.basename(rel), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        finally:
            os.close(parent)
        with os.fdopen(fd, "rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                fail("digest input must be a regular file")
            data = f.read(CAP + 1)
        if len(data) > CAP:
            fail("digest input exceeds the file limit")
        return data.decode("utf-8")
    except (OSError, UnicodeError):
        fail("cannot read a declared digest input as UTF-8")


def receipt():
    return os.path.join(os.environ["TMPDIR"], "test-digest.out")


TEST_SOURCE = (".py", ".rs", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".go", ".rb", ".java", ".kt", ".php", ".c", ".cc",
               ".cpp", ".swift", ".sh")  # T-14094: a test_* name counts only as a source file (test_data.json is data)


def is_test(rel):
    base = rel.rsplit("/", 1)[-1]
    return ((base.startswith("test_") and base.endswith(TEST_SOURCE)) or base.endswith("_test.py")
            or base in ("conftest.py", "tests.rs")
            or any(p in ("test", "tests") for p in rel.split("/")[:-1]))


def summary_of(lines):
    """(runner, counts or None, the result line(s) as written). None counts: no result line, the log is truncated."""
    cargo = [x for x in lines if x.startswith("test result:")]
    ran = [i for i, x in enumerate(lines) if re.fullmatch(r"Ran \d+ tests? in [\d.]+s(?: \(.*\))?", x)]
    pytest = [x for x in lines if PY_FINAL.match(x) or PY_EMPTY.match(x)]
    # Cargo reports a separate total per test binary. A second Python total can hide a previous red.
    if len(ran) + len(pytest) + bool(cargo) > 1:
        return "ambiguous", None, ""
    if cargo:
        c = dict.fromkeys(COUNT_KEYS, 0)
        for x in cargo:
            m = CARGO.match(x)
            if not m or x.startswith("test result: FAILED.") != bool(int(m[2])):
                return "cargo", None, ""
            c["passed"] += int(m[1])
            c["failed"] += int(m[2])
            c["skipped"] += int(m[3])
        return "cargo", c, " | ".join(cargo)
    if ran:  # unittest: the count, then OK or FAILED (failures=1, errors=0, skipped=0)
        i = ran[-1]
        result = next((x for x in lines[i + 1:i + 4] if RESULT.match(x)), "")
        if not result:
            return "unittest", None, ""
        if " jobs," in lines[i]:
            # Sampo names failed classes. A class count does not identify failed or skipped tests.
            if result != "OK":
                return "sampo", None, ""
        elif not re.fullmatch(r"(?:OK|FAILED)(?: \([^)]+\))?", result):
            return "unittest", None, ""
        # expected failures pass; an unexpected success fails the run, so it counts as failed
        kv = dict((key, int(n)) for key, n in re.findall(r"(?<!expected )(failures|errors|skipped|unexpected successes)=(\d+)",
                                                         result))
        c = dict.fromkeys(COUNT_KEYS, 0)
        c["failed"] = kv.get("failures", 0) + kv.get("unexpected successes", 0)
        c["errors"], c["skipped"] = kv.get("errors", 0), kv.get("skipped", 0)
        c["passed"] = int(lines[i].split()[1]) - c["failed"] - c["errors"] - c["skipped"]
        if c["passed"] < 0 or result.startswith("FAILED") != bool(c["failed"] or c["errors"]):
            return "unittest", None, ""
        return ("sampo" if " jobs," in lines[i] else "unittest"), c, f"{lines[i]} | {result}"
    for x in pytest:
        m = PY_FINAL.match(x)
        if m:
            c = dict.fromkeys(COUNT_KEYS, 0)
            for n, word in re.findall(r"(\d+) ([a-z]+)", m[1]):
                if word in PY_WORDS:
                    c[PY_WORDS[word]] += int(n)
            return "pytest", c, x
        if PY_EMPTY.match(x):
            return "pytest", dict.fromkeys(COUNT_KEYS, 0), x
    return "unknown", None, ""


def sections_of(lines):
    """[(kind, test name, [the section's lines])] for each failure section, in the report's order."""
    out, cur = [], None
    for x in lines:
        ut, rs, py = UT_HEAD.match(x), RS_HEAD.match(x), PY_HEAD.match(x)
        if ut:
            cur = ("unittest", ut[2], [])
        elif rs:
            cur = ("rust", rs[1], [])
        elif py:
            cur = ("pytest", py[1], [])
        elif END.match(x):
            cur = None
            continue
        else:
            if cur is not None:
                cur[2].append(x)
            continue
        out.append(cur)
    return out


def traceback_of(body):
    """([(path, line, function)], exception name, its message) of a section's Python traceback: the last frame's
    exception is the first unindented line after the frame's code."""
    idx = [i for i, x in enumerate(body) if FRAME.match(x)]
    if not idx:
        return [], None, ""
    frames = [(FRAME.match(body[i])[1], int(FRAME.match(body[i])[2]), FRAME.match(body[i])[3].strip()) for i in idx]
    j = idx[-1] + 1
    while j < len(body) and body[j].startswith(" "):  # the code line and its markers
        j += 1
    m = EXC.match(body[j]) if j < len(body) else None
    return frames, (m[1] if m else None), ((m[2] or "")[:300] if m else "")


def panic_of(body, test):
    """([(path, line, test)], "panic", the message) of a cargo panic section."""
    for i, x in enumerate(body):
        m = RS_PANIC.match(x)
        if m:
            nxt = next((y.strip() for y in body[i + 1:] if y.strip()), "")
            return [(m[1], int(m[2]), test)], "panic", nxt[:300]
        m = RS_PANIC_OLD.match(x)
        if m:
            return [(m[2], int(m[3]), test)], "panic", m[1][:300]
    return [], "panic", ""


def failures_of(lines):
    """Every failing test: its id, its frames (path, line, function), the exception and its message."""
    short = [m for m in (PY_SHORT.match(x) for x in lines) if m]
    out = []
    for kind, test, body in sections_of(lines):
        frames, exc, msg = panic_of(body, test) if kind == "rust" else traceback_of(body)
        out.append({"test": test, "frames": frames, "exception": exc, "message": msg, "kind": kind})
    py = [f for f in out if f["kind"] == "pytest"]
    if not py:
        for m in short:
            out.append({"test": m[2], "frames": [], "kind": "pytest", "exception": None, "message": (m[3] or "")[:300]})
    if py and len(py) == len(short):  # the short summary names each failure, in the same order
        for f, m in zip(py, short):
            f["test"] = m[2]
            f["message"] = f["message"] or (m[3] or "")[:300]
    return out


def rel_of(path, files):
    name = path.replace("\\", "/")
    if ".." in name.split("/") or "\x00" in name:
        return None
    if not os.path.isabs(name):
        rel = os.path.normpath(name)
        return rel if rel in files else None
    # A saved run may have been made under another checkout root. Only use declared files.
    return max((rel for rel in files if name.endswith("/" + rel)), key=len, default=None)


def numbered(lines, n):
    lo, hi = max(1, n - CONTEXT), min(len(lines), n + CONTEXT)
    return "\n".join(f"{'>' if i == n else ' '}{i:>4} | {lines[i - 1]}" for i in range(lo, hi + 1))


def digest(lines, files):
    """Each failure with its project frames, every frame's line read from the file it names, and where it was raised."""
    cache, out = {}, []
    for f in failures_of(lines):
        frames = []
        for path, n, func in f["frames"]:
            rel = rel_of(path, files)
            if rel is None or n < 1:
                continue
            if rel not in cache:
                cache[rel] = source(rel).splitlines()
            if not cache[rel]:
                continue
            if n <= len(cache[rel]):
                frames.append({"file": rel, "line": n, "function": func, "code": cache[rel][n - 1].strip()})
        code = [fr for fr in frames if not is_test(fr["file"])]
        where = dict((code or frames)[-1]) if frames else None
        if where:
            where["source"] = numbered(cache[where["file"]], where["line"])
        out.append({"test": f["test"], "exception": f["exception"], "message": f["message"], "frames": frames,
                    "where": where})
    return out


def captured():
    try:
        fd = os.open(receipt(), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                fail("invalid test transcript")
            status = f.readline(24).strip()
            data = f.read(CAP + 1)
    except OSError:
        fail("missing test transcript")
    if not re.fullmatch(rb"timeout|-?\d+", status) or len(data) > CAP:
        fail("invalid test transcript")
    return status.decode("ascii"), data.decode("utf-8", errors="replace")


def analyze(request):
    inputs, files = request["inputs"], set(request["files"])
    run = inputs.get("mode") == "run"
    if run:
        status, text = captured()
    else:
        log = inputs.get("log")
        if not log or log not in files:
            fail("log mode needs log: a named project file")
        if any(k in inputs for k in ("target", "runner", "k")):
            fail("log mode does not run tests, omit target, runner and k")
        files.remove(log)
        status, text = None, source(log)
    lines = text.splitlines()
    runner, counts, summary = summary_of(lines)
    failures = digest(lines, files)
    if counts is not None:
        bad = counts["failed"] + counts["errors"]
        if (not sum(counts.values()) or len(failures) > bad or
                (run and (runner != inputs["runner"] or status != ("1" if bad else "0")))):
            counts, summary = None, ""
    incomplete = counts is None
    facts = {"failed": incomplete or bool(counts["failed"] or counts["errors"]), "runner": runner,
             "counts": counts, "summary_line": summary, "truncated": incomplete, "failures": failures,
             "diagnostic_only": True}
    if runner == "sampo" and incomplete:
        for row in lines:
            if ran := re.match(r"Ran (\d+) tests? in ", row):
                facts["reported_tests"] = int(ran[1])
            if classes := re.match(r"FAILED \((\d+) classes:", row):
                facts["failed_classes"] = int(classes[1])
    if incomplete:
        facts["tail"] = lines[-TAIL:]
        facts["summary"] = "No complete, consistent test counts. Inspect the output tail."
    else:
        facts["summary"] = ", ".join(f"{counts[k]} {k}" for k in COUNT_KEYS)
        missing = counts["failed"] + counts["errors"] - len(failures)
        if missing:
            facts["unreported_failures"] = missing
    if run and runner == "unittest":  # T-14094: unittest runs classes only, so a mixed file read as passed with half unrun
        if left := re.findall(r"(?m)^(?:async[ \t]+)?def[ \t]+(test\w*)[ \t]*\(", source(inputs["target"])):
            facts["not_run"] = left[:20]
            facts["summary"] += f". {len(left)} test functions outside a class did not run: use runner=pytest"
    if run:
        facts["timed_out"] = status == "timeout"
        facts["exit_code"] = None if facts["timed_out"] else int(status)
    return facts
