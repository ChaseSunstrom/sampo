"""automations-draft's checker: the answer is one entry of the template, shaped for its point. That the commands work is
not asked here: Sampo writes the entry untrusted and runs its dry_run only after a person trusts the file."""
from cardkit import fail, read_input

inp = read_input()
facts, given = inp["facts"], inp["inputs"]
if not isinstance(facts, dict):
    fail("the answer isn't an entry object")
for key in ("name", "point"):
    if facts.get(key) != given.get(key):
        fail(f"{key} is {facts.get(key)!r}; it must be {given.get(key)!r}, as asked")
folders = "paths" in facts
if folders == ("run" in facts):
    fail("an entry has either run (a command point) or paths (a folders point), not both and not neither")
if folders and not facts["paths"]:
    fail("paths is empty")
if not folders and not str(facts["run"]).strip():
    fail("run is empty")
if not str(facts.get("dry_run", "")).strip():
    fail("dry_run is empty: say how to check the entry will work")
if not facts.get("inputs"):
    fail("inputs is empty: name the files the entry depends on")
