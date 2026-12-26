"""Paired loopback replay of four historical Sampo edits. No writes to the checkout or queue."""
import argparse
import ast
import hashlib
import http.client
import io
import json
from pathlib import Path
import re
import subprocess
import tempfile
import textwrap

import sampo_feedback_eval as feedback
import sampo_quality as quality
from sampo import edit

lead = feedback.lead
# Both arms get the same edit boundary. Only the guided arm gets related API declarations from the parent.
TARGETS = dict(
    citations=("lanes", "_finding"),
    board=("lanes", "_pm_cover"),
    runner=("core", "run_record"),
    rotation=("lib", "cmd_lib"),
)
TAIL = "c.ledger_tail(p, 20000)"
LOOP = "    for s in todo:\n"


def source(case, module, fixed=False):
    return quality.git("show", case.revision + ("" if fixed else "^") + ":plugin/lib/sampo/" + module + ".py").decode()


def block(code, name):
    node = next(n for n in ast.parse(code).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return "".join(io.StringIO(code, newline="").readlines()[node.lineno - 1:node.end_lineno])


def prompt(key, guided):
    case = quality.CASES[key]
    module, name = TARGETS[key]
    original = source(case, module)
    body = block(original, name)
    contract = f"Return only the corrected Python function {name} with identical signature. Preserve other behavior."
    hints = ""
    if key == "rotation":
        body = body.split("        names = set(counts)", 1)[0]
        contract = f"Return only a single Python expression replacing {TAIL} in this excerpt."
    elif key == "board":
        body = body.split(LOOP)[0] + LOOP + "        ...  # per-record writes and view updates\n"
        contract = "Return only the Python context manager expression for a with statement wrapping the entire loop."
    if guided:
        core = source(case, "core")
        if key == "citations":
            hints = "\n".join(line for line in (core + "\n" + original).splitlines() if line.startswith(
                ("FINDING_LINE =", "_FINDING =", "_FINDING_LOOSE =", "_FINDING_BARE =", "_FINDING_AT =")))
            hints += "\nThe issue can contain further dashes. A location can contain spaces."
        elif key == "runner":
            cli = quality.git("show", case.revision + "^:plugin/tests/run.py").decode()
            hints = "\n".join(s.strip() for s in cli.splitlines()
                              if s.strip().startswith(('ap.add_argument("--last"', 'ap.add_argument("--run-id"')))
            hints += "\nOlder scripts can ignore unknown flags. Inspect the script before launching it."
        else:
            method = "ledger_events" if key == "rotation" else "views_later"
            hints = "c is sampo.core. Related API in core" + (" (@contextmanager)" if key == "board" else "")
            example = ast.parse(block(core, method)).body[0]
            doc = " ".join((ast.get_docstring(example) or "").split())[:220]
            hints += f"\ndef {method}({ast.unparse(example.args)}):\n    {doc!r}\n    ..."
    return "\n".join(filter(None, (case.request, contract, hints, body)))


# Hand-authored lead decomposition. The model only fills the missing expression or statement block.
SLOTS = {
    "board": ("    for s in todo:", "    with <gap>:\n        for s in todo:"),
    "rotation": (TAIL, "<gap>"),
    "runner": ("        r = subprocess.run(", "        <gap>\n        r = subprocess.run("),
    "citations": ("    at = _FINDING_AT.", "    <gap>\n    at = _FINDING_AT."),
}
CONSTRAINTS = {
    "board": "Use the supplied context manager in module c. The expression takes p and wraps all iterations.",
    "rotation": "Use the supplied history reader in module c with this project, both relevant event kinds "
                "and the existing since cutoff. Supply an iterable, no for loop.",
    "runner": "Without executing anything, check the Python file at run_py for both lookup options. "
              "Return None if either is unavailable. The existing subprocess call handles success.",
    "citations": "m.group(2) may look like '— x y:8 + z:14 — lost — restore'. In that case return "
                 "(m.group(1), 'x y:8 + z:14', 'lost — restore'). A location contains a colon and line number. "
                 "Keep the existing fallback for other inputs. Module re is available.",
}


def gap_prompt(key):
    text = prompt(key, True)
    task, _, context = text.split("\n", 2)
    marker, replacement = SLOTS[key]
    if context.count(marker) != 1:
        raise ValueError("expected one gap")
    context = context.replace(marker, replacement)
    if key == "board":
        context = context.replace("        ...  # per-record", "            ...  # per-record")
    if key in ("rotation", "board"):
        contract = "Return a single Python expression of the form c.method(arguments)."
    else:
        contract = "Return only the missing Python statements. Begin at column zero. No function definition."
    return (task + "\n" + context + "\nFill only the marked gap. " + CONSTRAINTS[key] + "\n" + contract
            + " No commentary, no surrounding lines.")


def compact_prompt(key, base):
    """Show the same insertion and constraints with no implementation comments or historical notes.
    The callable on the imported module is qualified as used in the source. No reference revision or tests."""
    target = "def " + TARGETS[key][1] + "("
    header, sep, tail = base.partition(target)
    if not sep or base.count("<gap>") != 1 or "_sampo_slot_" in base:
        raise ValueError("expected exactly one insertion")
    body, _, _ = tail.partition("\nFill only the marked gap.")
    node = ast.parse(target + body.replace("<gap>", "_sampo_slot_")).body[0]
    if ast.get_docstring(node) is not None:
        node.body.pop(0)
    excerpt = ast.unparse(node).replace("_sampo_slot_", "<gap>")
    task, _, details = header.partition("\n")
    if key in ("board", "rotation"):
        declaration = ast.parse(details[details.index("def "):]).body[0]
        details = f"Available API: c.{declaration.name}({ast.unparse(declaration.args)})"
        answer = "one Python call to this API"
    else:
        if key == "runner":
            details = "Runner options: " + ", ".join(re.findall(r'ap.add_argument\("([^"]+)"', details))
        else:
            details = ""
        answer = "only Python statements starting at column zero"
    return (task + "\n" + excerpt + "\n\n" + details + "\n" + CONSTRAINTS[key] +
            "\nFill the gap with " + answer + ". Output only the insertion.")


CALL = r"^c\.[A-Za-z_][A-Za-z0-9_]*\(.*\)$"


def typed_prompt(key, compact):
    """Only the output contract changes. No API name or expected answer is supplied by the schema."""
    call = key in ("board", "rotation")
    field = "expression" if call else "statements"
    value = {"type": "string"}
    if call:
        value["pattern"] = CALL
    schema = dict(type="object", properties={field: value}, required=[field], additionalProperties=False)
    prompt = compact.removesuffix(" Output only the insertion.")
    return prompt + f' Reply as JSON with only the string "{field}" containing the insertion.', schema


def unwrap(key, text):
    field = "expression" if key in ("board", "rotation") else "statements"
    try:
        obj = json.loads(text)
    except (TypeError, ValueError, RecursionError):
        return None
    if not isinstance(obj, dict) or set(obj) != {field} or not isinstance(obj[field], str):
        return None
    if field == "expression" and not re.fullmatch(CALL, obj[field]):
        return None
    return obj[field]


def fill(key, code, old):
    if key in ("rotation", "board"):
        return code
    marker, replacement = SLOTS[key]
    if old.count(marker) != 1:
        raise ValueError("expected one insertion point")
    indent = replacement.split("<gap>")[0]
    return old.replace(marker, textwrap.indent(textwrap.dedent(code), indent) + "\n" + marker)


def patch(key, original, reply, *, gap=False):
    """Parse a bounded snippet as data. The only interpreter to load it is in the disposable guest."""
    if not isinstance(reply, str) or len(reply) > 6000:
        raise ValueError("invalid length")
    code = textwrap.dedent(reply).strip() if gap else reply.strip()
    if code.startswith(chr(96)*3):
        code = re.fullmatch(r"(?:\x60{3})(?:python|py)?\s*\n(.*?)\n\x60{3}", code, re.S)
        if code is None:
            raise ValueError("invalid fence")
        body = code.group(1)
        code = textwrap.dedent(body).strip() if gap else body.strip()
    name = TARGETS[key][1]
    old = block(original, name)
    if gap:
        code = fill(key, code, old)
    if key in ("rotation", "board"):
        expr = ast.parse(code, mode="eval").body
        if not (isinstance(expr, ast.Call) and isinstance(expr.func, ast.Attribute)
                and isinstance(expr.func.value, ast.Name) and expr.func.value.id == "c"):
            raise ValueError("expected core call")
        code = ast.unparse(expr)
        if key == "rotation":
            code = old.replace(TAIL, code, 1)
        else:
            start, loop = old.split(LOOP)
            code = start + "    with " + code + ":\n" + textwrap.indent(LOOP + loop, "    ")
    new = ast.parse(code).body
    if (len(new) != 1 or not isinstance(new[0], ast.FunctionDef) or new[0].decorator_list
            or ast.dump(new[0].args) != ast.dump(ast.parse(old).body[0].args)):
        raise ValueError("definition changed")
    return edit.replace_fn(original, name, code)


def siblings(case, source):
    """Select the rest of the pinned class on the host, before loading any submitted code."""
    cls, method = case.intended.rsplit(".", 1)
    other_cls, other = case.adjacent.rsplit(".", 1)
    (node,) = (n for n in ast.parse(source).body if isinstance(n, ast.ClassDef)
               and n.name == cls.rsplit(".", 1)[1])
    tests = [n.name for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
             and n.name.startswith("test")]
    if (cls != other_cls or method == other or not {method, other} <= set(tests)
            or len(tests) != len(set(tests)) or len(tests) < 3):
        raise ValueError("historical test class changed")
    return [cls + "." + name for name in tests if name not in (method, other)]


def wider(root, case, names):
    # Separate, resource-bounded guests keep long classes under the wall and CPU limits.
    for i in range(0, len(names), 2):
        pair = names[i:i + 2]
        if len(pair) == 1:
            pair.append(case.adjacent)
        if not quality.passed(check(root, case, pair)):
            return False
    return bool(names)


def check(root, case, pair=None):
    cmd = ["/usr/bin/bwrap", "--unshare-all", "--die-with-parent", "--new-session",
           "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib",
           "--symlink", "usr/lib64", "/lib64", "--dev", "/dev", "--proc", "/proc",
           "--size", str(128 << 20), "--tmpfs", "/tmp", "--ro-bind", str(root), "/repo", "--chdir", "/repo",
           "/usr/bin/prlimit", "--cpu=15", "--fsize=8388608", "--as=805306368", "--",
           "/usr/bin/python3", "-B", "-c", quality.RUN, *(pair or (case.intended, case.adjacent))]
    env = dict(HOME="/tmp", TMPDIR="/tmp", PATH="/usr/bin:/bin", LANG="C.UTF-8", PYTHONDONTWRITEBYTECODE="1",
               PYTHONPATH="/repo/plugin/lib:/repo/plugin/tests", SAMPO_SLOTS="1", GIT_CONFIG_NOSYSTEM="1",
               FOREMAN_NO_BACKGROUND="1", FOREMAN_NO_LOCAL_MODELS="1")
    with tempfile.TemporaryFile() as out:
        run = subprocess.run(cmd, env=env, stdout=out, stderr=subprocess.DEVNULL,
                             stdin=subprocess.DEVNULL, timeout=30)
        out.seek(0)
        lines = [s for s in out.read().splitlines() if s.startswith(b"SAMPO_RESULT=")]
    if run.returncode or len(lines) != 1:
        raise RuntimeError("invalid guest result")
    return json.loads(lines[0].split(b"=", 1)[1])


def replay(key, submissions=None, *, gap=False):
    case = quality.CASES[key]
    module = TARGETS[key][0]
    with tempfile.TemporaryDirectory(prefix="sampo-repair-") as work:
        root = Path(work)
        quality.extract(root, case.revision + "^", "plugin")
        path = "plugin/tests/" + case.intended.split(".", 1)[0] + ".py"
        tests = quality.git("show", case.revision + ":" + path)
        names = siblings(case, tests)
        (root / path).write_bytes(tests)
        target = root / f"plugin/lib/sampo/{module}.py"
        original = target.read_text()
        before = check(root, case)
        # Calibrate through exactly the same boundary, including snippet extraction and installation.
        if key == "board":
            answer = "c.views_later(p)"
        elif key == "rotation":
            answer = 'c.ledger_events(p, ("enforce", "lib"), since)'
        else:
            answer = block(source(case, module, fixed=True), TARGETS[key][1])
        if gap and key in ("citations", "runner"):
            marker = SLOTS[key][0]
            start = block(original, TARGETS[key][1]).index(marker)
            answer = answer[start:answer.index(marker)]
        target.write_text(patch(key, original, answer, gap=gap))
        fixed = check(root, case)
        if not quality.calibrated(before, fixed) or not wider(root, case, names):
            raise RuntimeError("calibration failed for " + key)
        rows = []
        for arm, reply in (submissions or {}).items():
            try:
                candidate = patch(key, original, reply, gap=arm in ("gap", "compact", "typed"))
            except (SyntaxError, ValueError, RecursionError, TypeError):
                rows.append(dict(case=key, arm=arm, accepted=False, passed=False))
                continue
            target.write_text(candidate)
            result = check(root, case)
            pair_passed = quality.passed(result)
            rows.append(dict(case=key, arm=arm, accepted=True, pair_passed=pair_passed,
                             additional_tests=len(names), passed=pair_passed and wider(root, case, names),
                             result=result))
        return rows


def plan(model, case=None, gap=False, compact=False, typed=False):
    cases = [case] if case else list(TARGETS)
    arms = ["gap", "compact"] if compact else ["gap"] if gap else ["plain", "guided"]
    if typed:
        arms = ["compact", "typed"]
    h = hashlib.sha256((model + str(cases) + str(arms)).encode())
    for mod in (quality, edit, feedback, feedback.local, lead):
        h.update(Path(mod.__file__).read_bytes())
    h.update(Path(__file__).read_bytes())
    return dict(model=model, weights=lead.MODELS[model], digest=h.hexdigest(), port=lead.PORT, cases=cases,
                max_calls=1+len(arms)*len(cases), retries=0, token_stop=feedback.LIMIT, arms=arms)


def run(model, emit, case=None, gap=False, compact=False, typed=False):
    prompts, schemas = {}, {}
    for key in TARGETS:
        if case and key != case:
            continue
        if typed:
            short = compact_prompt(key, gap_prompt(key))
            question, schemas[key] = typed_prompt(key, short)
            pair = {"compact": short, "typed": question}
        elif compact:
            base = gap_prompt(key)
            pair = {"gap": base, "compact": compact_prompt(key, base)}
        elif gap:
            pair = {"gap": gap_prompt(key)}
        else:
            pair = {"plain": prompt(key, False), "guided": prompt(key, True)}
        prompts[key] = dict(reversed(pair.items())) if list(TARGETS).index(key) % 2 else pair
    request, usage = feedback.session(model, emit)
    replies = {}
    for key, pair in prompts.items():
        replies[key] = {}
        for arm, text in pair.items():
            try:
                if arm == "typed":
                    replies[key][arm] = unwrap(key, request(key, arm, text, schema=schemas[key]))
                else:
                    replies[key][arm] = request(key, arm, text)
            except feedback.OutputLimit:
                replies[key][arm] = None  # Score as rejected. Never parse or retry an incomplete answer.
    # Freeze every answer before the first hidden check. No feedback path into inference.
    for key in replies:
        for row in replay(key, replies[key], gap=gap or compact or typed):
            emit(row)
    emit(dict(complete=True, tokens=usage()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=list(lead.MODELS), required=True)
    parser.add_argument("--case", choices=list(TARGETS))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gap", action="store_true", help="Score one scoped insertion per task")
    mode.add_argument("--compact", action="store_true", help="Compare the scoped prompt and a compact version")
    mode.add_argument("--typed", action="store_true", help="Compare compact text with a constrained JSON field")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--execute")
    group.add_argument("--calibrate", action="store_true")
    args = parser.parse_args()
    preview = plan(args.model, args.case, args.gap, args.compact, args.typed)

    def emit(row):
        print(json.dumps(row, sort_keys=True), flush=True)

    emit(dict(preview=preview))
    if args.execute is not None and args.execute != preview["digest"]:
        parser.error("preview changed")
    try:
        if args.calibrate:
            for key in preview["cases"]:
                replay(key, gap=args.gap or args.compact or args.typed)
                emit(dict(case=key, calibrated=True))
        elif args.execute is not None:
            run(args.model, emit, args.case, args.gap, args.compact, args.typed)
    except (KeyError, TypeError, ValueError, RuntimeError, OSError, http.client.HTTPException, subprocess.SubprocessError) as exc:
        emit(dict(complete=False, error=str(exc) if type(exc) is RuntimeError else type(exc).__name__))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
