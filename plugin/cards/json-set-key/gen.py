"""json-set-key: set one dotted key of a JSON object to a JSON value, keeping key order and the file's indentation."""
import json

from cardkit import fail, read_input, save, source

inp = read_input()["inputs"]
path, key = inp["path"], inp["key"]


def no_constant(name):  # T-7517: json.loads takes NaN and Infinity, which JSON itself doesn't have: refuse them
    raise ValueError(f"{name} isn't a JSON value")


def finite(text):  # 1e400 parses to inf and 1e-400 to 0.0: a number that changes value on the way in is refused
    v = float(text)
    if v in (float("inf"), float("-inf")) or (v == 0 and any(ch in "123456789" for ch in text.lower().split("e")[0])):
        raise ValueError(f"{text} is out of range")
    return v


try:
    value = json.loads(inp["value"], parse_constant=no_constant, parse_float=finite)
except (ValueError, RecursionError) as e:  # T-13944: a value nested past the limit is refused too
    fail(f"value {inp['value']!r} isn't JSON ({getattr(e, 'msg', e)}): write text in quotes, e.g. \"x\", true, 3 or null")
text = source(path)
try:  # the same strict parse as the value: a 1e400 or NaN in the file would be written back as a bare Infinity
    data = json.loads(text, parse_constant=no_constant, parse_float=finite)
except (ValueError, RecursionError) as e:  # RecursionError: a file nested past the limit is refused, not a crash
    where = f" at line {e.lineno}" if hasattr(e, "lineno") else ""
    fail(f"{path} isn't valid JSON: {getattr(e, 'msg', e)}{where}")
if not isinstance(data, dict):
    fail(f"{path} isn't a JSON object at its top level")
parts, node = key.split("."), data
for i, part in enumerate(parts[:-1]):
    if not isinstance(node.get(part), dict):
        where = ".".join(parts[:i + 1])
        fail(f"{where} is not an object in {path}" + (" (missing)" if part not in node else ""))
    node = node[part]
node[parts[-1]] = value
indent = next(("\t" if ln[0] == "\t" else len(ln) - len(ln.lstrip(" ")) for ln in text.splitlines() if ln[:1] in (" ", "\t")), 2)  # T-13944: a tab indent is kept
save(path, json.dumps(data, indent=indent, ensure_ascii=False) + ("\n" if text.endswith("\n") else ""))
