"""json-set-key: set one dotted key of a JSON object to a JSON value, keeping key order and the file's indentation."""
import json

from cardkit import fail, read_input, save, source

inp = read_input()["inputs"]
path, key = inp["path"], inp["key"]
try:
    value = json.loads(inp["value"])
except ValueError as e:
    fail(f"value {inp['value']!r} isn't JSON ({e.msg}): write text in quotes, e.g. \"x\", true, 3 or null")
text = source(path)
try:
    data = json.loads(text)
except ValueError as e:
    fail(f"{path} isn't valid JSON: {e.msg} at line {e.lineno}")
if not isinstance(data, dict):
    fail(f"{path} isn't a JSON object at its top level")
parts, node = key.split("."), data
for i, part in enumerate(parts[:-1]):
    if not isinstance(node.get(part), dict):
        where = ".".join(parts[:i + 1])
        fail(f"{where} is not an object in {path}" + (" (missing)" if part not in node else ""))
    node = node[part]
node[parts[-1]] = value
indent = next((len(ln) - len(ln.lstrip(" ")) for ln in text.splitlines() if ln.startswith(" ")), 2)
save(path, json.dumps(data, indent=indent, ensure_ascii=False) + ("\n" if text.endswith("\n") else ""))
