"""json-remove-key's checker: the file still parses and is the original object with only the asked key gone, order kept."""
import json

from cardkit import fail, orig, read_input, source

inp = read_input()
args = inp["inputs"]
path, parts = args["path"], args["key"].split(".")
if inp["changed"] != [path] or inp["created"]:
    fail(f"the card changed {inp['changed'] + inp['created']}, not just {path}")
try:
    old = json.loads(orig(inp, path))
    new = json.loads(source(path))
except ValueError as e:
    fail(f"{path} doesn't parse as JSON after the card: {e.msg} at line {e.lineno}")
node = old
for part in parts[:-1]:
    node = node[part]
del node[parts[-1]]
if json.dumps(new, ensure_ascii=False) != json.dumps(old, ensure_ascii=False):
    fail(f"{path} should be the original with {args['key']} removed, and it is not: "
         f"{json.dumps(new, ensure_ascii=False)[:200]}")
