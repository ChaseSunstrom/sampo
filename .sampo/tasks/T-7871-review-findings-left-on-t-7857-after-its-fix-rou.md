---
id: T-7871
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/tests/test_guard.py, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard_try.py, plugin/lib/sampo/train.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-11-29T05:41:44Z
updated: 2026-11-29T23:28:15Z
asked: derived
deferred_from: T-7857
batched_in: T-8438
---
# Review findings left on T-7857 after its fix rounds
## Raw request
> The lane pilot accepted T-7857 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/train.py:1706 The request says _shape_cull must never park a lane on a class that is red on the base, but when a lane owns the class's module (own=['test_x']) or own is None, the base-red class is not dropped and the lanes stay parked, so the reported symptom ('shape 
> - intent: LOW plugin/tests/helpers.py:392 The PYTHON* scrub sits in SampoTestCase.setUp, so every test class built on ForemanTestCase (an alias of SampoTestCase at helpers.py:653, used by most test files) now runs with PYTHONPATH and related vars removed, though the request names only the guard test c
> - intent: LOW plugin/lib/sampo/train.py:2926 Notes are now appended for every class a parked lane names, including a partial park where the class is green on the base and the lane stays parked, but the caller still prints 'red in all N subset trees ... no lane parked for it', so the land log says the 
> - operator: MEDIUM plugin/lib/sampo/train.py:1706 Every partial park now runs one base rerun per class its parked lanes name: each is a worktree add plus a narrowed shape run that may take up to SHAPE_BATCH_WALL_S = 1800 s (train.py:7398, env override at 7406-7409), and none of that time is added to `
> - operator: LOW plugin/lib/sampo/train.py:1714 The notes are appended before the partial-park `continue` at 1715-1716, so a class that is green on the base and only parks a lane is logged as 'red in all N subset trees: base rerun green, no lane parked for it' with event kind 'flaky under load' (train.
> - operator: LOW plugin/lib/sampo/train.py:1877 A base rerun that comes back red on a partial park now reaches _trunk_red_capture, which files an urgent 'Trunk red' FIX task on the board (train.py:1825 sets priority urgent), where before this diff only an all-parked train did so; one lane's park can no
> - maintainer: MEDIUM plugin/lib/sampo/train.py:2925 The caller prints and logs every note, but _shape_cull now appends a note for every class a parked lane names (train.py:1713-1714), including a class that is green on the base and kept on a partial park, so with a lane parked for it the land log says
> - maintainer: MEDIUM plugin/lib/sampo/train.py:1652 The docstring says a green class is dropped 'only when it is red in every parked lane's tree', but the code drops it only when every lane of the batch is parked and len(ids) > 1 (train.py:1704-1705, 1715); a single parked lane that is red on the clas
> - maintainer: LOW plugin/tests/helpers.py:401 The PYTHON* scrub is now written three times (helpers.py:398-402, test_guard.py:42-46, test_guard_option_inventory.py:739-742) rather than once in a shared helper, and helpers.py:396-397 carries a '# noqa: F401' on an import that line 401 uses plus an awkw
> - maintainer: LOW plugin/tests/test_guard_option_inventory.py:739 OptionInventory.setUpClass starts the patch.dict before super().setUpClass(), and the stop is in tearDownClass; if super().setUpClass() raises, unittest does not run tearDownClass, so the scrubbed environment leaks into later test class
> - maintainer: LOW plugin/tests/test_train.py:182 The new test in CullAllRed rebuilds a rerun recorder and a shape closure that repeat the ones at test_train.py:208-211 and CullAllRed.cull (lines 155-158), and it sits in class CullAllRed although it tests a class red in only some lanes, so the class na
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
- 2026-11-29T05:41:44Z created
- 2026-11-29T23:28:15Z batched into T-8438
## Follow-ups captured
