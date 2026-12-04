Reviewer pass on T-6668 (sampo:fm-reviewer, read-only, no shell: findings from reading only)

## lens: intent: changes needed
- MEDIUM plugin/tests/test_guard.py:1917-1920: T-5547 weakened an expectation (BASH_ENV asserted only as pipe-shell). Fixed: restored HEAD's expectation; the red is pre-existing on HEAD (captured).
- MEDIUM plugin/tests/test_guard.py:3303-3306: T-7822 row changed "system" to "plugin". Fixed: restored HEAD; pre-existing red (captured).

## lens: adversary: changes needed
- HIGH plugin/lib/fmguard.py:5296-5300 (_py_draft_reaches): a script in the draft folder without a .py suffix (python3 {S}/tool) was not refused. Reproduced: lane PASS, HEAD BLOCK (a regression from the .py exemption). Fixed: a token naming a script in the folder (slash, .py, or an existing file) refuses; test added (t3610 `python3 {S}/tool`).
- MEDIUM python3 /tmp/code.py that sys.path-imports the draft passes. Reproduced: lane PASS, HEAD BLOCK. Same class as the pre-existing .txt exec hole (HEAD passes an exec'd .txt draft). Not fixed here: captured as T-8809.
- MEDIUM fmguard.py:5273 (_AUTOLOAD_WRITE): printf '...' > sitecustomize.py then a python run passed. Reproduced: lane PASS, HEAD PASS (pre-existing). Fixed: a redirect to sitecustomize/usercustomize/conftest refuses whatever the verb; test added (t3610 printf form).

## lens: operator: changes needed
- LOW plugin/lib/sampo/hooks.py PASSING_SHAPES and the guard hot path: no NUMBERS line. Recorded: NUMBERS: none: the change is a string constant in PASSING_SHAPES; no runtime path changed. Per-call guard cost not measured (gap).

## lens: edge: ok on the parts read; no verified finding.

## Not checked
- maintainer lens: not in this reviewer's report (gap).
- No shell: all test results come from this lane's own runs.
- state_write inventory: the custompanels.py/cpu.py entries are pre-existing on HEAD (same four locations); the _lone_cd entry added here is reviewed.
