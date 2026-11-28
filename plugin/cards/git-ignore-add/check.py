"""git-ignore-add's checker: .gitignore is the only file touched, and its lines are the old lines plus the pattern last."""
from cardkit import fail, orig, read_input, source

inp = read_input()
want = inp["inputs"]["pattern"].strip()
if inp["changed"] + inp["created"] != [".gitignore"]:
    fail(f"the card changed {inp['changed'] + inp['created']}, not just .gitignore")
old = "" if ".gitignore" in inp["created"] else orig(inp, ".gitignore")
new = source(".gitignore")
if new.splitlines() != old.splitlines() + [want]:
    fail(f".gitignore should gain only {want!r} as its last line, but its last lines are {new.splitlines()[-3:]!r}")
