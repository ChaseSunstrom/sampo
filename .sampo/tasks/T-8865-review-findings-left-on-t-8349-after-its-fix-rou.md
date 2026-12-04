---
id: T-8865
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/cpu.py, plugin/tests/run.py, plugin/tests/test_measure.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/selfcheck.py]
depends_on: []
source: discovered
created: 2026-11-30T15:09:53Z
updated: 2026-11-30T15:09:53Z
asked: derived
deferred_from: T-8349
inferred_deps: [T-8349]
inferred_why: T-8349: named in its request
---
# Review findings left on T-8349 after its fix rounds
## Raw request
> The lane pilot accepted T-8349 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - adversary: MEDIUM plugin/lib/sampo/measure.py:408 The delta's fix caps record t and held_s in run.py::_pruned_row, but the rollup keys and values read back in measure.py::rollup are not range-checked: a rollup.json key such as "100000000000000000000" gives day=10**20, and measure.py:505 calls _day(d
> - adversary: LOW plugin/tests/run.py:1612 math.isfinite is applied to unbounded JSON integers outside any OverflowError handler: a pruned record with "t" as a 401-digit integer makes _pruned_row raise OverflowError before the unlink, and prune_runs' suppress(OSError) does not catch it, so record_run (
> - adversary: LOW plugin/tests/run.py:1642 A rollup.json that is valid JSON but not an object (for example [] or null) is silently replaced by {} at lines 1642-1643 and then overwritten by _write_json, with no .bad copy kept, so the only copy of the pruned days' CPU is destroyed. Also, a second torn ro
> - edge: MEDIUM plugin/tests/run.py:1612 The delta's cap at line 1613 runs after math.isfinite(x) at line 1612, which raises OverflowError on a JSON integer of about 310+ digits; prune_runs only suppresses OSError and _pruned_row only catches OSError/ValueError/RecursionError, so the exception escapes 
> - edge: MEDIUM plugin/lib/sampo/measure.py:414 The reader rollup() applies no range or size check: a rollup.json holding an integer literal of 310+ digits raises OverflowError at _isnum (line 414, outside its try), and a day key such as 99999999999999999 passes int() and reaches _day at line 505 where
> - edge: LOW plugin/tests/run.py:1586 prune_runs unlinks the record before _fold_rollup runs, and _write_json (run.py:1218) swallows OSError, so if the rollup write fails (e.g. disk full) the pruned CPU is lost while measure._runs (measure.py:434) sets cover to min(folded)+DAY, so later days read as co
> - edge: LOW plugin/lib/sampo/measure.py:504 _report reads the records in _runs (lines 498-499) and then re-reads the rollup at line 504; a prune_runs that runs between the two folds the already-read records into the rollup, so those records are counted twice in that day's CPU.
> - edge: LOW plugin/tests/run.py:1640 A torn rollup.json is moved to rollup.json.bad with os.replace, which overwrites an existing .bad from an earlier tear, so the first torn copy the comment calls the days' only copy is lost.
> - intent: MEDIUM plugin/lib/sampo/measure.py:432 The T-7075 ask was that a 7-day window stop reading n/a on the days already pruned, but the rollup only starts collecting from the first prune after this change lands: days pruned before deploy are never folded, and `_runs` sets `cover = min(folded) + D
> - intent: LOW plugin/lib/sampo/selfcheck.py:465 `_open_outcome` matches an open task by its title prefix alone, so while one task stays open the regression never re-files with new numbers, and its title keeps the old figure (e.g. 'steers 17.14') while the meter reads 19.71; the user will see a stale n
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T15:09:53Z created
## Follow-ups captured
