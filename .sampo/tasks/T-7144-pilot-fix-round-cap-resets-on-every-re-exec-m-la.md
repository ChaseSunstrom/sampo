---
id: T-7144
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-11-27T04:53:29Z
updated: 2026-11-28T00:54:56Z
asked: derived
base: d3c0d91a3b738d0048a1d009e3260e411a7009de
base_tree: cb122b0c30e6f7fbb817ee1b0ce35456650ef772
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-28T00:01:55Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py]
builder_model: haiku
inferred_deps: [T-6161]
inferred_why: T-6161: named in its request
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-28T00:31:19Z
returned_tip: 27c45e9d7046f71a4ac42dde0cac91133cb496cc
review_tree: ef0b510e318b
deferred_to: T-7534
deferred_tree: ef0b510e318b
reviewed_tip: 92f130be3c9708487d74d2bab0a2bb1a99f141ff
accepted_tip: 92f130be3c9708487d74d2bab0a2bb1a99f141ff
accepted_at: 1795826103.1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-28T00:54:53Z
---
# Pilot fix-round cap resets on every re-exec: M lanes loop 5-lens review + fix for 10-25 min (T-6161 3+ cycles, T-6238 814 s accept)
## Raw request
> Pilot fix-round cap resets on every re-exec: M lanes loop 5-lens review + fix for 10-25 min (T-6161 3+ cycles, T-6238 814 s accept)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] A pilot that already spent its fix round(s) on a lane, then re-execs (code changed) or is started again by the sweep, starts no further fix round on that lane and goes straight to its stop/accept decision — verify with `python3 plugin/tests/run.py test_lanepilot_fix`
- [x] The cap counts pilot_fix ledger events for this lane since its builder's last commit (persisted), not an in-process counter, so neither os.execv nor a new sweep resets it — verify with `python3 plugin/tests/run.py test_lanepilot`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test in plugin/tests/test_lanepilot_fix.py: log one pilot_fix for a lane, re-enter pilot() (simulate the re-exec by calling it again), assert fix_round is not called a second time
2. [x] lanepilot.pilot (~2124): seed fixes from the ledger's pilot_fix count for b.id since the lane's last builder commit; keep the in-loop _reexec_if_code_changed but only while fixes == 0 (after a fix round, finish this lane on the current code)
3. [x] Run test_lanepilot, test_lanepilot_fix, test_lanepilot_trigger green
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix.SpentRounds` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 3 more green in the cache / OK [ran] [tree 155fd6994658] [world c30dcdb9a4] (2026-11-28T00:04:16Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix.SpentRounds` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 3 more green in the cache / OK [ran] [tree 155fd6994658] [world c30dcdb9a4] (2026-11-28T00:07:43Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_lanepilot_trigger` → exit 0 · Ran 477 tests in 486.3s (371 jobs, 16 at a time; slowest: LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, DriverNames 5s; cpu 444.1 s; waited 459 s of 486 s wall for a slot (94%), 6346 s summed over jobs; left free slots to others: a priority run 33 s of 486 s wall); 14 more green in the cache / OK [ran] [tree 155fd6994658] [world c30dcdb9a4] (2026-11-28T00:15:51Z)
- `python3 plugin/tests/run.py test_lanepilot_fix.SpentRounds` → ✗ exit 1 · Ran 3 tests in 23.1s (1 jobs, 16 at a time; slowest: SpentRounds 6s; cpu 15.6 s) / FAILED (1 classes: test_lanepilot_fix.SpentRounds) (start tree + this task's tests) [ran] [tree 155fd6994658] [world c30dcdb9a4] (2026-11-28T00:16:39Z)
- `python3 plugin/tests/run.py test_lanepilot_fix.SpentRounds` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 3 more green in the cache / OK [ran] [tree 155fd6994658] [world c30dcdb9a4] (2026-11-28T00:16:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 0 tests in 14.3s (0 jobs, 16 at a time; slowest: ; cpu 13.5 s); 158 more green in the cache / OK [ran] [tree 155fd6994658] [world c30dcdb9a4] (2026-11-28T00:17:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 15.4s (0 jobs, 16 at a time; slowest: ; cpu 14.0 s); 491 more green in the cache / OK [ran] [tree 155fd6994658] [world c30dcdb9a4] (2026-11-28T00:17:25Z)
- (audit self) `self-review: the round count and USD cap seed from the ledger's pilot_fix events since builder_returned; a re-exec or new sweep reads them back; the in-process counter stays the same within one process; no lock, git or hook path changed; the fix round numbering continues from the ledger` → no findings [tree 155fd6994658] (2026-11-28T00:17:25Z)
- (audit self) `self-review: the round count and USD cap seed from the ledger's pilot_fix events since builder_returned; a re-exec or new sweep reads them back; no lock, git or hook path changed; round numbering continues from the ledger` → no findings [tree 155fd6994658] (2026-11-28T00:17:54Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_lanepilot_trigger` → exit 0 · Ran 393 tests in 780.1s (371 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, Exhausted 5s, DryAndAll 5s; cpu 397.1 s; waited 757 s of 780 s wall for a slot (97%), 11530 s summed over jobs; left free slots to others: a priority run 116 s of 780 s wall); 14 more green in the cache; joined 12 (84 tests green in a run beside this one) / OK [ran] [tree 576e4a319953] [world c30dcdb9a4] (2026-11-28T00:25:59Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 576e4a319953] (2026-11-28T00:32:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 576e4a319953] (2026-11-28T00:32:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ef0b510e318b] (2026-11-28T00:34:58Z)
- (audit adversary) `fm audit run (findings deferred to T-7534)` → ok [tree ef0b510e318b] (2026-11-28T00:34:59Z)
- (audit edge) `fm audit run (findings deferred to T-7534)` → ok [tree ef0b510e318b] (2026-11-28T00:35:00Z)
## Log
- 2026-11-27T04:53:29Z created
- 2026-11-27T04:53:35Z set priority=urgent
- 2026-11-27T04:54:19Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot_fix.py']
- 2026-11-28T00:01:52Z lane: ~/.claude/foreman.lanes/T-7144 on foreman/T-7144
- 2026-11-28T00:01:55Z focused
- 2026-11-28T00:01:55Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-28T00:17:59Z affected tests waived: affected set is 69 test files (~4116 s on 2 workers, over the 1500 s close limit); the lane's train runs the full gate on this tree before merge, and the three pilot suites passed here (491 then 477 t
- 2026-11-28T00:18:06Z done
- 2026-11-28T00:18:18Z committed 27c45e9d7 (3 files)
- 2026-11-28T00:31:19Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T00:54:53Z merged foreman/T-7144 in merge train
- 2026-11-28T00:54:56Z lane removed: ~/.claude/foreman.lanes/T-7144
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-7145 [PERFORMANCE M, planned, 4 steps] Pilot's Haiku review of an M lane takes 255-469 s and 100k-150k output tokens per round (5 lenses): run the lenses concurrently …
- T-7047 [FEATURE M, blocked, 3 steps] Circuit breakers: any pipeline loop that repeats stops itself and files one task — lesson: An unknown tip, a detached HEAD, or a sto…
- decision 2026-11-27: T-7047 pilot fix-round loop and retry loops not breaker-guarded
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/lanepilot.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_lanepilot_fix.py
- plugin/lib/sampo/lanepilot.py
