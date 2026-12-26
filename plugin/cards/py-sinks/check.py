"""py-sinks' checker: the facts are the file's own: the same path, a count that matches the list, the lines in order and
inside the file, and only the kinds the card names."""
from cardkit import fail, read_input, source

inp = read_input()
path = inp["inputs"]["path"]
facts = inp["facts"]
KINDS = {"shell=True", "os.system", "eval", "exec", "pickle.loads", "yaml.load", "verify=False", "hashlib.md5",
         "hashlib.sha1"}
if not isinstance(facts, dict) or facts.get("path") != path:
    fail(f"facts say path {facts.get('path') if isinstance(facts, dict) else facts!r}, expected {path!r}")
sinks = facts.get("sinks")
if not isinstance(sinks, list) or facts.get("count") != len(sinks):
    fail(f"facts list {len(sinks) if isinstance(sinks, list) else 'no'} sinks, count says {facts.get('count')!r}")
lines = len(source(path).splitlines())
last = 0
for i, s in enumerate(sinks):
    if not isinstance(s, dict) or s.get("kind") not in KINDS:
        fail(f"sink {i} has an unknown kind {s.get('kind') if isinstance(s, dict) else s!r}")
    if not isinstance(s.get("line"), int) or not last <= s["line"] <= lines:
        fail(f"sink {i} line {s.get('line')!r} is out of order or outside the file's {lines} lines")
    last = s["line"]
