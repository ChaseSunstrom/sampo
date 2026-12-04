---
id: T-9312
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/tests/test_pm_reopen.py]
depends_on: []
source: discovered
created: 2026-12-01T07:50:45Z
updated: 2026-12-01T08:20:34Z
asked: derived
base: e312e1fdbf9a98e74528dd290c4a87f81cff22f4
base_tree: d1802e428936e9dfba52c57ad7aa9ece9ccc6e15
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T07:55:39Z
plan0_scope: [plugin/tests/test_pm_reopen.py]
builder_model: haiku
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
builder_returned: 2026-12-01T08:02:21Z
returned_tip: 1e7e722b6cdafc338f7b816980e9007602e10381
review_tree: 0cf44f97b396
reviewed_tip: 1e7e722b6cdafc338f7b816980e9007602e10381
accepted_tip: 1e7e722b6cdafc338f7b816980e9007602e10381
accepted_at: 1796112240.0
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T08:20:23Z
---
# test_pm_reopen.AncestorExitCodes red on trunk: its scanner (explicit(),…
## Raw request
> test_pm_reopen.AncestorExitCodes red on trunk: its scanner (explicit(), test_pm_reopen.py ~488-512) only follows a single-Name assignment, so update.py _plan's tuple-unpacked 'rc, _, err = _git(... --is-ancestor ...)' then 'if rc == 0/1' (lines 215, 221, from T-8298 f3bd4018c6) reads as loose; blocks T-6705's close
## Interpretation
Reading 1 (chosen): the scanner AncestorExitCodes.explicit() (plugin/tests/test_pm_reopen.py ~489-512) follows only a single Name assignment target, so update.py _plan lines 215 and 221 (`rc, _, err = _git(top, "merge-base", "--is-ancestor", ...)`, then `if rc == 0` / `if rc == 1`) read as loose. _git returns (returncode, stdout, stderr) (update.py:36-44), so the first tuple element is the exit code and the code is correct. The fix belongs in the scanner. Reading 2 (ruled out): update.py is wrong and must change. Ruled out: its two comparisons on lines 216 and 222 already compare the exit code to 0 and 1 explicitly, and the failing run reports only the two _plan sites.
## Assumptions (confidence)
## Acceptance criteria
- [x] AncestorExitCodes passes with the scanner reading a tuple-unpacked exit code, and a loose tuple still flagged — verify with `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: keep explicit() and let its single-Name branch also take a Tuple target whose first element is a Name, read as the extracted exit code (test_pm_reopen.py ~500-507); likely outcome: both _plan sites pass and every other site keeps its verdict. Option 2: change update.py: write `rc = _git(...)[0]` at lines 215 and 221, the subscript form explicit() already reads; likely outcome: the class passes with no scanner change; fails if: the next tuple-unpacked site is still unscanned. Option 3: do less: list the two _plan sites in ALLOWED with the reason their git fault is handled at the next line; likely outcome: the class is green; fails if: a timed-out git reads as not an ancestor at those sites, the T-5981 fault this test guards. Choice 1 (80%): the code is correct and the scanner misreads a common tuple idiom, so the scanner gets the fix and the sites stay as written.
## Risks and rollback
A helper that returns (value, exit code) with the code in the first slot would now read as explicit; the scanner trusts the first tuple element, which is _git's convention (update.py:36-44). The new fixtures must show that a loose tuple (its first element only tested for truth, e.g. `if err:`) still reads as loose.
## Execution prompt
## Steps
1. [x] Red first: run test_pm_reopen -k AncestorExitCodes alone on the start tree (it lists update.py _plan at 215 and 221); sampo task prove
2. [x] In plugin/tests/test_pm_reopen.py explicit() (~489-512): a Tuple target whose first element is a Name counts as the extracted exit code, the same as a single Name target; the rest of the branch is unchanged
3. [x] Pin both forms in AncestorExitCodes with two snippets run through explicit(): the tuple form compared to 0 reads explicit; the tuple form tested only by truth reads loose
4. [x] Run the class; it passes with no change to plugin/lib/sampo/update.py
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes 2>&1 | tail -40` → ✗ exit 1 · Ran 1 tests in 30.0s (1 jobs, 14 at a time; slowest: AncestorExitCodes 11s; cpu 14.5 s) / FAILED (1 classes: test_pm_reopen.AncestorExitCodes) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:56:46Z)
- (step 1) `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → ✗ exit 1 · Ran 1 tests in 24.7s (1 jobs, 14 at a time; slowest: AncestorExitCodes 11s; cpu 9.7 s) / FAILED (1 classes: test_pm_reopen.AncestorExitCodes) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:57:13Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes 2>&1 | tail -15` → exit 0 · Ran 2 tests in 9.8s (2 jobs, 14 at a time; slowest: AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_says_why_not 7s, AncestorExitCodes.test_a_tuple_unpacked_exit_code_reads_explicit_only_when_its_first_element_is_compared 0s; cpu 8.3 s) / OK [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T07:57:53Z)
- (step 2) `timeout 300 python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes 2>&1 | tail -15` → exit 0 · Ran 2 tests in 9.8s (2 jobs, 14 at a time; slowest: AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_says_why_not 7s, AncestorExitCodes.test_a_tuple_unpacked_exit_code_reads_explicit_only_when_its_first_element_is_compared 0s; cpu 8.3 s) / OK [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T07:57:53Z)
- (step 4) `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → exit 0 · Ran 2 tests in 10.9s (2 jobs, 14 at a time; slowest: AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_says_why_not 9s, AncestorExitCodes.test_a_tuple_unpacked_exit_code_reads_explicit_only_when_its_first_element_is_compared 0s; cpu 9.5 s) / OK [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T07:58:07Z)
- (step 2) `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → exit 0 · Ran 2 tests in 11.3s (2 jobs, 14 at a time; slowest: AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_says_why_not 9s, AncestorExitCodes.test_a_tuple_unpacked_exit_code_reads_explicit_only_when_its_first_element_is_compared 0s; cpu 9.5 s) / OK [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T07:59:03Z)
- (step 3) `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → exit 0 · Ran 2 tests in 11.1s (2 jobs, 14 at a time; slowest: AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_says_why_not 9s, AncestorExitCodes.test_a_tuple_unpacked_exit_code_reads_explicit_only_when_its_first_element_is_compared 0s; cpu 9.6 s) / OK [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T07:59:16Z)
- `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → ✗ exit 1 · Ran 1 tests in 24.9s (1 jobs, 14 at a time; slowest: AncestorExitCodes 9s; cpu 14.0 s) / FAILED (1 classes: test_pm_reopen.AncestorExitCodes) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T08:00:00Z)
- `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → exit 0 · Ran 2 tests in 12.9s (2 jobs, 14 at a time; slowest: AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_says_why_not 10s, AncestorExitCodes.test_a_tuple_unpacked_exit_code_reads_explicit_only_when_its_first_element_is_compared 0s; cpu 10.1 s) / OK [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T08:00:00Z)
- `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → ✗ exit 1 · Ran 1 tests in 29.1s (1 jobs, 14 at a time; slowest: AncestorExitCodes 11s; cpu 14.8 s) / FAILED (1 classes: test_pm_reopen.AncestorExitCodes) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T08:00:54Z)
- `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → exit 0 · Ran 2 tests in 8.4s (2 jobs, 14 at a time; slowest: AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_says_why_not 7s, AncestorExitCodes.test_a_tuple_unpacked_exit_code_reads_explicit_only_when_its_first_element_is_compared 0s; cpu 7.9 s) / OK [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T08:00:54Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T08:00:54Z [ran] [tree ccc8d53363ce] [world c30dcdb9a4] (2026-12-01T08:01:22Z)
- (audit self) `self: diff is one test file; the tuple branch only counts the first element as the exit code (what _git returns); the loose-tuple and second-element forms stay flagged; update.py untouched; full test_pm_reopen module 29/29 OK` → no findings [tree ccc8d53363ce] (2026-12-01T08:01:22Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → exit 0 · Ran 2 tests in 12.5s (2 jobs, 14 at a time; slowest: AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_says_why_not 11s, AncestorExitCodes.test_a_tuple_unpacked_exit_code_reads_explicit_only_when_its_first_element_is_compared 0s; cpu 10.3 s; waited 8 s of 13 s wall for a slot (67%), 8 s summed over jobs) / OK [ran] [tree 0cf44f97b396e8fb15def15475caec7059de6c46] [world c30dcdb9a4] (2026-12-01T08:02:35Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0cf44f97b396] (2026-12-01T08:03:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0cf44f97b396] (2026-12-01T08:03:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0cf44f97b396] (2026-12-01T08:03:52Z)
## Log
- 2026-12-01T07:50:45Z created
- 2026-12-01T07:55:28Z set scope=['plugin/tests/test_pm_reopen.py']
- 2026-12-01T07:55:31Z lane: ~/.claude/foreman.lanes/T-9312 on foreman/T-9312
- 2026-12-01T07:55:39Z focused
- 2026-12-01T07:55:39Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T07:55:56Z focused
- 2026-12-01T08:01:49Z done
- 2026-12-01T08:02:00Z committed 23a98afb0d (2 files)
- 2026-12-01T08:02:21Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T08:20:23Z merged foreman/T-9312 in merge train
- 2026-12-01T08:20:34Z lane removed: ~/.claude/foreman.lanes/T-9312
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8298 [FEATURE M, done, 5 steps] Batch: Check test_smith_cards.Portable and tes…; 20 non-pm git merge-base --is-ancestor …; Four test classes are red at… — lesson: A fa…
- T-8300 [FIX M, done, 2 steps] Batch: Small correctness notes from builders: …; test_verifying.Independent red on trunk… — lesson: Test a verify path by calling it direct…
- T-6746 [FIX M, planned, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- decision 2026-12-01: T-8298: AncestorExitCodes walker follows stored exit codes (assign then compare) and ALLOWED is empty; reverify.py:70 kept as is: its 124/127 early …
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Plan gaps
- failed first: step 1 Red first: run test_pm_reopen -k AncestorExitCodes alone on the start tree (it lists update.py _pla…
## Files touched
- plugin/tests/test_pm_reopen.py
