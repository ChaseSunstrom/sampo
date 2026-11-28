"""json-remove-key: remove one dotted key from a JSON object, keeping the other keys in their order and the indentation."""
import json

from cardkit import fail, read_input, save, source

inp = read_input()["inputs"]
path, key = inp["path"], inp["key"]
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
        fail(f"{'.'.join(parts[:i + 1])} is not an object in {path}" + (" (missing)" if part not in node else ""))
    node = node[part]
if parts[-1] not in node:
    fail(f"{key} is not in {path}: nothing to remove")
del node[parts[-1]]
indent = next((len(ln) - len(ln.lstrip(" ")) for ln in text.splitlines() if ln.startswith(" ")), 2)
save(path, json.dumps(data, indent=indent, ensure_ascii=False) + ("\n" if text.endswith("\n") else ""))
