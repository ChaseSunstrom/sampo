"""py-sinks: the calls in a Python file that need a second look, each with its line. Read only: nothing is changed."""
import ast

from cardkit import emit, fail, read_input, source

path = read_input()["inputs"]["path"]
try:
    tree = ast.parse(source(path), path)
except SyntaxError as e:
    fail(f"{path} does not parse: {e.msg} at line {e.lineno}")


def sink_kind(call):
    """The sink this call is, or None. One kind per call: the first that matches."""
    fn = call.func
    dotted = ast.unparse(fn)
    if any(k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value is True for k in call.keywords):
        return "shell=True"
    if isinstance(fn, ast.Name) and fn.id in ("eval", "exec"):
        return fn.id
    if dotted in ("os.system", "pickle.loads", "hashlib.md5", "hashlib.sha1"):
        return dotted
    if dotted == "yaml.load":
        loader = next((k.value for k in call.keywords if k.arg == "Loader"), call.args[1] if len(call.args) > 1 else None)
        return None if loader is not None and "Safe" in ast.unparse(loader) else "yaml.load"
    if any(k.arg == "verify" and isinstance(k.value, ast.Constant) and k.value.value is False for k in call.keywords):
        return "verify=False"
    return None


sinks = []
for node in ast.walk(tree):
    kind = sink_kind(node) if isinstance(node, ast.Call) else None
    if kind:
        sinks.append({"line": node.lineno, "kind": kind, "text": ast.unparse(node)[:120]})
sinks.sort(key=lambda s: (s["line"], s["kind"]))
emit({"path": path, "count": len(sinks), "sinks": sinks})
