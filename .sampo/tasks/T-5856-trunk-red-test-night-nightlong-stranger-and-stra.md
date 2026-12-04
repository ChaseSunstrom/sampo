---
id: T-5856
type: CLEAN
tier: S
status: done
priority: urgent
scope: [plugin/tests/test_night.py]
depends_on: []
source: discovered
created: 2026-11-22T14:09:38Z
updated: 2026-11-25T19:46:19Z
asked: derived
builder_model: sonnet
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: 13acb7d4a03abc4cf4d1e5f23eae367a45bfbd57
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T14:10:21Z
plan0_scope: [plugin/tests/test_night.py]
builder_returned: 2026-11-22T14:14:44Z
pilot_for: 2026-11-22T14:14:44Z
reviewed_tip: d9291847d88f4ab0642b204f0d727509f47ed0b6
accepted_at: 1795356919.3
lane_stop: merged 2026-11-22T15:10:10Z
inferred_deps: [T-5584]
inferred_why: T-5584: named in its request
ptier: trivial
ptier_why: tests only
verified: strong
---
# Trunk red: test_night NightLong, Stranger and StrangerGuards fail on the claude_bench gate (T-5584): their fixtures call exam long cycle and bench stranger with the gate off
## Raw request
> Trunk red: test_night NightLong, Stranger and StrangerGuards fail on the claude_bench gate (T-5584): their fixtures call exam long cycle and bench stranger with the gate off
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_night's NightLong, Stranger and StrangerGuards pass with the gate turned on in their fixture project only — verify with `python3 plugin/tests/run.py test_night -k NightLong -k Stranger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red now on trunk (3 classes). In each class's setUp, turn claude_bench on for the fixture project the way test_claude_gate does (its fixture meta, never the real state), and keep one assertion that with the gate off the verb refuses naming '! sampo claude-bench on'
## Resume here
## Docs impact
none: tests only
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_night -k NightLong -k Stranger` → exit 0 · Ran 17 tests in 6.4s (3 jobs, 16 at a time; slowest: NightLong 3s, Stranger 1s, StrangerGuards 1s; cpu 3.4 s) / OK [ran] [tree e0beaf81b81b] [world c30dcdb9a4] (2026-11-22T14:12:38Z)
- `python3 plugin/tests/run.py test_night -k NightLong -k Stranger` → exit 0 · Ran 17 tests in 15.1s (3 jobs, 16 at a time; slowest: NightLong 2s, Stranger 1s, StrangerGuards 1s; cpu 7.5 s; waited 7 s of 15 s wall for a slot (48%), 13 s summed over jobs) / OK (start tree + this task's tests) [ran] [tree e0beaf81b81b] [world c30dcdb9a4] (2026-11-22T14:13:02Z)
- `python3 plugin/tests/run.py test_night -k NightLong -k Stranger` → exit 0 · Ran 17 tests in 5.5s (3 jobs, 16 at a time; slowest: NightLong 2s, Stranger 1s, StrangerGuards 1s; cpu 3.3 s) / OK [ran] [tree e0beaf81b81b] [world c30dcdb9a4] (2026-11-22T14:13:02Z)
- (audit intent) `read the test diff; test_night -k NightLong -k Stranger 17 OK; shape trio green` → pass: the three classes turn claude_bench on in their own fixture project; trunk red from T-5584 ends [tree e0beaf81b81b] (2026-11-22T14:15:17Z)
- (audit adversary) `checked that the gate's refusal stays tested` → pass: new gate-off tests assert bench stranger and exam long cycle refuse naming '! sampo claude-bench on' and list no long job [tree e0beaf81b81b] (2026-11-22T14:15:17Z)
- (audit edge) `checked fixture isolation` → pass: fresh temp state per run, no real meta touched [tree e0beaf81b81b] (2026-11-22T14:15:17Z)
- (audit operator) `checked cost` → pass: three cheap claude-bench on calls per run [tree e0beaf81b81b] (2026-11-22T14:15:17Z)
- (audit maintainer) `read test_night setUps` → pass: init moved into setUp; retyped CLEAN (test-only, the library was right) [tree e0beaf81b81b] (2026-11-22T14:15:17Z)
- (ac 1) `python3 plugin/tests/run.py test_night -k NightLong -k Stranger` → exit 0 · Ran 17 tests in 4.8s (3 jobs, 16 at a time; slowest: NightLong 1s, Stranger 1s, StrangerGuards 0s; cpu 3.1 s) / OK [ran] [tree f364a31aa6ec] [world c30dcdb9a4] (2026-11-25T19:45:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9291847d)` → as recorded before the merge, after lane tip d9291847d [tree f364a31aa6ec] (2026-11-25T19:45:52Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9291847d)` → as recorded before the merge, after lane tip d9291847d [tree f364a31aa6ec] (2026-11-25T19:45:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9291847d)` → as recorded before the merge, after lane tip d9291847d [tree f364a31aa6ec] (2026-11-25T19:45:52Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9291847d)` → as recorded before the merge, after lane tip d9291847d [tree f364a31aa6ec] (2026-11-25T19:45:52Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9291847d)` → as recorded before the merge, after lane tip d9291847d [tree f364a31aa6ec] (2026-11-25T19:45:52Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9291847d)` → as recorded before the merge, after lane tip d9291847d [tree f364a31aa6ec] (2026-11-25T19:45:52Z)
## Log
- 2026-11-22T14:09:38Z created
- 2026-11-22T14:09:54Z set priority=urgent
- 2026-11-22T14:09:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5856.builder.md
- 2026-11-22T14:10:21Z focused
- 2026-11-22T14:10:21Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T14:14:45Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T14:15:15Z set type=CLEAN
- 2026-11-22T15:10:10Z merged worktree-agent-a79435151207691e3 in merge train
- 2026-11-22T19:54:22Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d 5215d38a4919
- 2026-11-22T20:28:08Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d 43dedc7f8b7d
- 2026-11-22T21:19:50Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d 1b55ee0c5f21
- 2026-11-22T22:05:36Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d 539f36767e4f
- 2026-11-22T23:28:17Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d eb68c6d14cee
- 2026-11-23T02:50:47Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d 24364bcbfdc4
- 2026-11-25T07:11:21Z land: close refused: T-5856 not finished, nothing ran: 2 things missing; T-5856: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why… @ e5014f7bcf91 d9291847d 0c49e6061781
- 2026-11-25T07:44:43Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d 6bd95acfcbe2
- 2026-11-25T09:15:37Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d db5c60376a6e
- 2026-11-25T10:17:05Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d bfd6e0494c38
- 2026-11-25T12:40:01Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d 74d7f6e7e626
- 2026-11-25T15:27:36Z land: close refused: T-5856 not finished, nothing ran: 1 thing missing; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-5856 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-5856 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ e5014f7bcf91 d9291847d 484eab598f2e
- 2026-11-25T19:45:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T19:46:03Z done
- 2026-11-25T19:46:03Z land: close commit pending
- 2026-11-25T19:46:16Z committed 32c967bb6 (1 file)
- 2026-11-25T19:46:19Z land: close committed
- 2026-11-25T19:46:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a79435151207691e3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5584 [FEATURE M, active, 5 steps] **Claude gate:** Run no benchmark, eval, or comparison that calls a Claude model until…
- T-5504 [FIX M, done, 3 steps] A machine switch keeps every on-machine model off: the hourly night loaded Ollama here despite the user's stop — lesson: A user's stop must…
- T-2155 [SECURITY M, done, 3 steps] fm genesis put exam.jsonl can overwrite the exam record that fm genesis select and fm… — lesson: A gate's evidence file must be writab…
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: test_night's NightLong, Stranger and StrangerGuards fixtures turn claude_bench on for their own fixture project, and one test each checks the gate off refuses naming '! sampo claude-bench on', ending the trunk red from T-5584 (T-5856)
TITLE: test_night fixtures turn the claude gate on (T-5856)
LESSON: a gate added to a verb needs every test fixture that runs the verb to turn it on in the same commit; the gate's own scan covers start paths, not the tests that call them
NUMBERS: none: a test-only fix; test_night NightLong, Stranger and StrangerGuards red (3 classes) → green
DOCS: none: tests only
WHY-NOT-CAUGHT: T-5584 ran test_claude_gate but not test_night, whose fixtures call exam long cycle and bench stranger; its affected check should have listed it
LENSES: cost: no added cost, 3 cheap `claude-bench on` calls per test run x ~100 agents; error: fails closed, gate-off tests assert the refusal; races: none, fixture state only; test: Stranger.test_the_gate_off_refuses_naming_the_user_command and NightLong.test_the_gate_off_refuses_a_cycle_naming_the_user_command_and_lists_no_long_job; input: none untrusted
## Measurements
none: a test-only fix; test_night NightLong, Stranger and StrangerGuards red (3 classes) → green
## Why not caught
T-5584 ran test_claude_gate but not test_night, whose fixtures call exam long cycle and bench stranger; its affected check should have listed it
## Lessons
- a gate added to a verb needs every test fixture that runs the verb to turn it on in the same commit; the gate's own scan covers start paths, not the tests that call them
## Files touched
- plugin/tests/test_night.py
