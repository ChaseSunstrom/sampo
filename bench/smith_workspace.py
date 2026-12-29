"""Public side of the large-package trial. Runs in a fresh jail with exactly one public task."""
import ast
import json
from pathlib import Path
import re
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from smith_blind import fingerprint, size, unfence
from smith_blind_reader import _hunks, _place


READ_BYTES = 35_000
TURNS = 4
WRITERS = 2
READS = 2
LOOK = """Select source to inspect before implementing this request. Reply with a JSON array, and nothing else.
Each entry is either an exact path string for a whole file, or [path, first, last] for an inclusive line range.
Budget: 35000 UTF-8 bytes, in preference order. Include all affected callers. Use ranges from the index for
large files. Leave room for all affected files. Include exports, imports and helpers you will need."""
CODE = """Implement the entire request. You can edit only source lines you have read. Keep unrelated behavior.
If you still need context before editing, reply with READ on the first line and a JSON array of additional paths
or [path, first, last] line ranges. Otherwise return just one patch in the following format:
*** Begin Patch
*** Update File: exact/path.ext
@@
 context line as it stands
-line to remove
+new line
 more unchanged context
*** End Patch
Use a separate *** Update File: section for each file, and @@ between separate changes. Copy enough exact
unchanged lines to locate each change uniquely. Keep indentation after the first marker character. No ellipses.
Include every affected module in one answer. Only edit existing files. Use the standard library. No test edits."""
PY_TEST = """Return a complete Python unittest file. Import the package inside test methods so that the tests load
even on the original source. Use synchronous test_ methods with assertions. Do not call unittest.main()."""
JS_TEST = """Return JavaScript statements to append to the supplied public test in the SAME Node script.
Use its existing DOM, assertion library and loaded APIs. Do not redeclare existing variables. Use a new block
for your own declarations. First assert that any new API exists, then exercise it. Do not log or exit."""
TEST = """Independently test the requested changes using only the original code and public request. Write checks
that fail on the old implementation and pass on a correct one. Derive expectations from the stated contract.
Cover each affected caller, edge conditions and ordinary use. No extra requirements. Return only source."""


def symbols(path, source):
    """A cheap public index. Source lines are sent to the model only on request."""
    if path.endswith(".py"):
        for node in ast.parse(source).body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                yield node.name, node.lineno, node.end_lineno
    else:
        lines = source.splitlines()
        defs = [(m[1], i) for i, line in enumerate(lines, 1)
                if (m := re.match(r"^\s*(?:(?:async )?function|class|const|let|var)\s+([\w$]+)", line))]
        for i, (name, start) in enumerate(defs):
            yield name, start, defs[i + 1][1] - 1 if i + 1 < len(defs) else len(lines)


def index(case):
    words = set(re.findall(r"\w+", case["message"].lower()))
    files, matches, other = [], [], []
    for path, source in sorted(case["base"].items()):
        files.append(f"{path}  {len(source.splitlines())} lines  {size(source)} bytes")
        for name, start, stop in symbols(path, source):
            (matches if name.lower() in words else other).append(f"{path} {start}-{stop} {name}")
    return "\n".join(files) + "\n\nMatching symbols\n" + "\n".join(matches)[:5000] + "\n\nOther symbols\n" + "\n".join(other)[:3800]


def coalesce(spans):
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(b, out[-1][1]))
        else:
            out.append((a, b))
    return out


def selections(source, paths, previous=None):
    """Resolve reads in priority order. Never truncate a line or silently include an unread region."""
    windows = dict(previous or {})
    issues = []
    if isinstance(paths, dict):
        paths = paths.get("reads", paths.get("files"))
    if not isinstance(paths, list):
        return windows, ["Expected a JSON list of paths or [path, first, last]."]
    for item in paths[:32]:
        if isinstance(item, dict) and "path" in item:
            item = [item["path"], item.get("first", item.get("start", 1)), item.get("last", item.get("end"))]
        if isinstance(item, str):
            path, a, b = item, 1, None
        elif isinstance(item, list) and len(item) == 3:
            path, a, b = item
        else:
            issues.append("Invalid read entry")
            continue
        if not isinstance(path, str) or path not in source:
            issues.append("Use an exact indexed path")
            continue
        n = len(source[path].splitlines())
        if b is None:
            b = n
        if type(a) is not int or type(b) is not int or not 1 <= a <= b <= n:
            issues.append(f"Invalid range for {path}, use lines 1-{n}")
            continue
        spans = coalesce(windows.get(path, []) + [(a-1, b)])
        trial = {**windows, path: spans}
        if read_size(source, trial) > READ_BYTES:
            issues.append(f"{path} {a}-{b} exceeds the total reading budget. Choose a smaller range.")
            continue
        windows = trial
    return windows, issues


def read_size(source, windows):
    return sum(size("".join(source[p].splitlines(keepends=True)[a:b])) for p in windows for a, b in windows[p])


def listing(source, windows):
    chunks = []
    for path, ranges in windows.items():
        lines = source[path].splitlines()
        for start, stop in ranges:
            chunks.append(f"=== {path} lines {start+1}-{stop}\n" + "\n".join(lines[start:stop]))
    return "\n\n".join(chunks)


def sections(reply):
    """Require a complete patch. A bad header must not attach edits to the previous module."""
    lines = reply.strip().splitlines()
    if lines and lines[0].startswith("```") and lines[-1].strip() == "```":
        lines = lines[1:-1]
    if not lines or lines[0].strip() != "*** Begin Patch" or lines[-1].strip() != "*** End Patch":
        raise ValueError("Use *** Begin Patch and finish with *** End Patch.")
    blocks = []
    for line in lines[1:-1]:
        if line.startswith("*** Update File: "):
            blocks.append((line.partition(": ")[2].strip(), []))
        elif line.startswith("***") or (not blocks and line.strip()):
            raise ValueError("Expected *** Update File: exact/path.ext")
        elif blocks:
            blocks[-1][1].append(line)
    if not blocks:
        raise ValueError("No files in patch")
    return blocks


def apply(case, current, visible, reply):
    """Apply all hunks to a private copy. A repair can see its own newly inserted lines."""
    proposed, windows = dict(current), dict(visible)
    for path, block in sections(reply):
        if path not in windows:
            raise ValueError(f"File not read: {path}")
        hunks = _hunks(block)
        if not hunks:
            raise ValueError(f"No changes in {path}")
        # Keep every untouched byte, including a missing final newline. The public export uses LF.
        lines, cursor = proposed[path].removesuffix("\n").split("\n"), 0
        for i, (old, new) in enumerate(hunks, 1):
            if not any(x.strip() for x in old):
                raise ValueError(f"{path} hunk {i}: include unchanged context for insertions")
            place = _place(lines, old, new, cursor)
            if place is None:
                present = {x.strip() for x in lines}
                hint = next((s for s in old if s.strip() and s.strip() not in present), "")
                raise ValueError(f"{path} hunk {i}: no unique match, copy exact context. Missing line: {hint[:180]}")
            at, count, content = place
            if at < cursor or not any(a <= at and at + count <= b for a, b in windows[path]):
                raise ValueError(f"{path} hunk {i}: outside the read ranges or out of order")
            delta = len(content) - count
            windows[path] = [(a + (delta if a > at else 0), b + (delta if b > at else 0))
                             for a, b in windows[path]]
            lines[at:at+count] = content
            cursor = at + len(content)
        code = "\n".join(lines) + ("\n" if proposed[path].endswith("\n") else "")
        if not code.strip() or "\x00" in code:
            raise ValueError(f"Invalid module: {path}")
        if path.endswith(".py"):
            try:
                compile(code, path, "exec", dont_inherit=True)
            except SyntaxError as e:
                raise ValueError(f"{path}:{e.lineno}: {e.msg}") from None
        proposed[path] = code
    edits = {k: v for k, v in proposed.items() if v != case["base"][k]}
    if not edits or proposed == current or sum(map(size, edits.values())) > case["changed_bytes"]:
        raise ValueError("Patch is empty or exceeds the changed-module budget")
    return proposed, windows, edits


def decode_reads(reply):
    try:
        return json.loads(unfence(reply))
    except (ValueError, RecursionError):
        return None


def test_source(language, text):
    """Check structure before exercising the tests on both versions."""
    block = re.fullmatch(r"```(?:py|python|js|javascript)?[ \t]*\n(.*?)\n```", text.strip(), re.S)
    code = (block[1] if block else text.strip()) + "\n"
    if not code.strip() or "\0" in code:
        return None
    if language == "python":
        try:
            tree = ast.parse(code)
            compile(tree, "test_generated.py", "exec", dont_inherit=True)
        except (SyntaxError, ValueError, RecursionError):
            return None
        found = False
        for cls in (c for c in tree.body if isinstance(c, ast.ClassDef)):
            tests = [n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                     and n.name.startswith("test")]
            if len({t.name for t in tests}) != len(tests) or any(isinstance(t, ast.AsyncFunctionDef) for t in tests):
                return None
            found |= bool(tests)
        if not found:
            return None
    return code


def solve(case, exchange):
    original, language = case["base"], case["language"]
    intro = f"Language: {language}\nRequest\n{case['message']}\n\nPublic regression\n{case['regression']}\n"
    files = index(case)
    windows, problems = {}, []
    reads = 0
    while not windows and reads < READS:
        answer = exchange(dict(kind="select", system=LOOK, prompt=intro + files + "\n" + "\n".join(problems)))
        reads += 1
        windows, problems = selections(original, decode_reads(answer))
    current = original
    best, suite, status = {}, None, "format"
    feedback = "\n".join(problems)
    preimage, used = listing(original, windows), read_size(original, windows)

    def finish(terminal):
        return dict(terminal=terminal, edits=best, read_bytes=used, read_files=len(windows))

    if not windows:
        return finish("no_source")
    edits_made, turns = False, 0
    while turns < TURNS:
        can_read = not edits_made and reads < READS
        choices = (f"{READ_BYTES-used} additional UTF-8 bytes available.\n" + files if can_read
                   else "No further READ calls. Return a patch.")
        prompt = intro + "\n" + choices + "\nCurrent files\n" + listing(current, windows) + "\n" + feedback
        reply = exchange(dict(kind="code" if turns == 0 else "repair", system=CODE, prompt=prompt))
        if can_read and reply.strip().startswith("READ"):
            reads += 1
            windows, problems = selections(original, decode_reads(reply.strip()[4:].strip()), windows)
            feedback = "\n".join(problems)
            preimage, used = listing(original, windows), read_size(original, windows)
            continue
        turns += 1
        try:
            current, windows, edits = apply(case, current, windows, reply)
            edits_made = True
        except (ValueError, RecursionError, OverflowError) as e:
            feedback = f"\nNothing applied. {e}\nLast attempt:\n{reply[-5000:]}"
            continue
        check = exchange(dict(kind="regression", edits=edits))
        if not check["passed"]:
            if not best:
                status = "regression_failed"
            feedback = "\nFix the current files. Existing tests fail:\n" + check["detail"]
            continue
        best = edits
        if suite is None:
            system = TEST + "\n" + (PY_TEST if language == "python" else JS_TEST)
            task = intro + "\nOriginal sources\n" + preimage
            error = ""
            for i in range(WRITERS):
                answer = exchange(dict(kind="tests", system=system, prompt=task + error))
                tests = test_source(language, answer)
                if not tests:
                    error = "\nThe previous test file was unusable. Return a complete, shorter test file."
                    continue
                control = exchange(dict(kind="control", edits={}, tests=tests))
                if control["failure"]:
                    suite = tests
                    break
                error = ("\nThe last tests did not expose a failing check on the ORIGINAL code. "
                         "Test the requested change directly. Ensure the file loads.\n" + control["detail"][-1200:])
            if suite is None:
                return finish("no_effective_suite")
        check = exchange(dict(kind="spec", edits=edits, tests=suite))
        if check["passed"]:
            return finish("verified")
        status = "spec_failed"
        feedback = ("\nYour files passed regressions but an independently written test failed. "
                    "Check its expectations against the request. Fix your implementation where needed."
                    "\nTests\n" + suite[:4500] + "\nOutput\n" + check["detail"])
    return finish(status)


def step(case, history):
    """Replay a transcript to the next public action, without ambient access to the repository or model."""
    pending = iter(history)

    class NeedAction(Exception):
        pass

    def exchange(request):
        item = next(pending, None)
        if item is None:
            raise NeedAction(request)
        if item["kind"] != request["kind"] or item["request"] != fingerprint(request):
            raise ValueError("public action changed")
        result = item["response"]
        if "prompt" in request:
            return result["reply"] if result["reason"] == "stop" else ""
        return result

    try:
        answer = solve(case, exchange)
    except NeedAction as result:
        return result.args[0]
    if next(pending, None) is not None:
        raise ValueError("unexpected extra response")
    return dict(kind="done", **answer)


if __name__ == "__main__":
    packet = json.load(sys.stdin)
    with open(sys.argv[1], "x") as output:
        json.dump(step(packet["case"], packet["history"]), output)
