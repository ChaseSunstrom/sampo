"""json-remove-key: remove one dotted key from a JSON object, keeping the other keys in their order and the indentation."""
import json

from cardkit import fail, read_input, save, source

inp = read_input()["inputs"]
path, key = inp["path"], inp["key"]


def no_constant(name):  # T-13944: the strict parse json-set-key uses: NaN and Infinity are not JSON
    raise ValueError(f"{name} isn't a JSON value")


def finite(text):  # 1e400 parses to inf and 1e-400 to 0.0: a number that changes value on the way in is refused
    v = float(text)
    if v in (float("inf"), float("-inf")) or (v == 0 and any(ch in "123456789" for ch in text.lower().split("e")[0])):
        raise ValueError(f"{text} is out of range")
    return v


text = source(path)
try:
    data = json.loads(text, parse_constant=no_constant, parse_float=finite)
except (ValueError, RecursionError) as e:  # RecursionError: a file nested past the limit is refused, not a crash
    where = f" at line {e.lineno}" if hasattr(e, "lineno") else ""
    fail(f"{path} isn't valid JSON: {getattr(e, 'msg', e)}{where}")
if not isinstance(data, dict):
    fail(f"{path} isn't a JSON object at its top level")
parts, node = key.split("."), data
for i, part in enumerate(parts[:-1]):
    if not isinstance(node.get(part), dict):
        fail(f"{'.'.join(parts[:i + 1])} is not an object in {path}" + (" (missing)" if part not in node else ""))
    node = node[part]
if parts[-1] not in node:
    fail(f"{key} is not in {path}: nothing to remove")
del node[parts[-1]]
indent = next(("\t" if ln[0] == "\t" else len(ln) - len(ln.lstrip(" ")) for ln in text.splitlines() if ln[:1] in (" ", "\t")), 2)  # T-13944: a tab indent is kept
save(path, json.dumps(data, indent=indent, ensure_ascii=False) + ("\n" if text.endswith("\n") else ""))
