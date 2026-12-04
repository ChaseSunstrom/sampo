---
id: T-9379
type: FIX
tier: S
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-01T10:15:08Z
updated: 2026-12-01T15:49:01Z
asked: derived
lane: ~/.claude/foreman.lanes/T-8407
lane_branch: foreman/T-8407
base: 070c1b98d86dc03056831b89e83442a0b9a0475d
base_tree: ce1950414a37461fe72a7be2967778c545deee17
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T10:15:25Z
plan0_scope: []
lane_started: 2026-12-01T10:16:25Z
run_kept: ~/.claude/foreman.lanes/T-8407
recoveries: [run_unfinished@2026-12-01T11:23:53Z]
builder_model: haiku
paused_tree: 26af62469c1124ebb339cb028ce347b34caf29c9
pilot_for: tip:d4d386d4f647408e38a4c0400808f2da6ca5c974
review_tree: e4527b4d5266
deferred_to: T-9459
deferred_tree: e4527b4d5266
pilot_tip: 525be7730e85b90707183530d1ff56f1d5194634
pilot_inputs: fd52e78fad1a9ec7b9b47899e043701e9f622948dc20fa9e26db481481258b61
pilot_code: 576f6194dca2
pilot_ok: [edge:525be7730e85b90707183530d1ff56f1d5194634, operator:525be7730e85b90707183530d1ff56f1d5194634, maintainer:525be7730e85b90707183530d1ff56f1d5194634]
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-9379 not accepted, nothing recorded: the close would refuse this lane: capability miss: `pytest` (ran `python3 -m pytest -q plugin/tests/test_train_stacked_hold.py`) is unresolved; find it (fm which "p
pilot_done_for: tip:d4d386d4f647408e38a4c0400808f2da6ca5c974
pilot_done_tip: d4d386d4f647408e38a4c0400808f2da6ca5c974
pilot_done_at: 2026-12-01T13:08:02Z
pilot_exc_tip: d4d386d4f647408e38a4c0400808f2da6ca5c974
pilot_exc_tries: 1
pilot_exc_code: 576f6194dca2
pilot_exc_at: 2026-12-01T13:08:02Z
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T15:12:46Z
changes_asked_tree: e4527b4d5266
pilot_gate_key: 525be7730e85b90707183530d1ff56f1d5194634|fd52e78fad1a9ec7b9b47899e043701e9f622948dc20fa9e26db481481258b61
---
# FIX: stacked-hold review findings round 2 on T-8407 (cap block text, lane stop on person block, lock timeout, re-check under lock, throttle tests, scratch pin)
## Raw request
> FIX: stacked-hold review findings round 2 on T-8407 (cap block text, lane stop on person block, lock timeout, re-check under lock, throttle tests, scratch pin)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the stacked-hold and state-write-inventory tests pass — verify with `python3 plugin/tests/test_train_stacked_hold.py && python3 plugin/tests/test_state_write_inventory.py`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix each review finding test-first, then run the two modules
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/test_train_stacked_hold.py && python3 plugin/tests/test_state_write_inventory.py` → exit 0 · Ran 7 tests in 12.098s / OK [ran] [tree 26af62469c11] [world c30dcdb9a4] (2026-12-01T11:30:20Z)
- (step 1) `python3 -m pytest -q plugin/tests/test_train_stacked_hold.py` → ✗ exit 1 · /usr/bin/python3: No module named pytest [ran] [tree 26af62469c11] [world c30dcdb9a4] (2026-12-01T11:36:19Z)
- (step 1) `~/.local/bin/pytest -q plugin/tests/test_train_stacked_hold.py` → exit 0 · ............                                                             [100%] / 12 passed in 0.68s [ran] [tree 26af62469c11] [world c30dcdb9a4] (2026-12-01T11:36:24Z)
- `python3 plugin/tests/run.py test_train_stacked_hold test_cli.TaskLifecycle.test_a_person_block_drops_a_stale_lane_stop` → ✗ exit 1 · Ran 13 tests in 15.9s (2 jobs, 14 at a time; slowest: TaskLifecycle 0s, StackedOnBlockedBase 0s; cpu 14.6 s) / FAILED (2 classes: test_cli.TaskLifecycle, test_train_stacked_hold.StackedOnBlockedBase) (start tree + this task's tests) [ran] [tree 26af62469c11] [world c30dcdb9a4] (2026-12-01T11:36:57Z)
- `python3 plugin/tests/run.py test_train_stacked_hold test_cli.TaskLifecycle.test_a_person_block_drops_a_stale_lane_stop` → exit 0 · Ran 0 tests in 11.7s (0 jobs, 14 at a time; slowest: ; cpu 11.0 s); 47 more green in the cache / OK [ran] [tree 26af62469c11] [world c30dcdb9a4] (2026-12-01T11:36:57Z)
- (step 1) `PATH=~/.local/share/uv/tools/pytest/bin:$PATH python3 -m pytest -q plugin/tests/test_train_stacked_hold.py` → exit 0 · ............                                                             [100%] / 12 passed in 0.13s [ran] [tree 26af62469c11] [world c30dcdb9a4] (2026-12-01T11:37:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 26af62469c11] (2026-12-01T13:02:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 26af62469c11] (2026-12-01T13:02:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 26af62469c11] (2026-12-01T13:02:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:07:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:07:40Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:07:41Z)
- (audit intent) `fm audit run (findings deferred to T-9442)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:07:43Z)
- (audit adversary) `fm audit run (findings deferred to T-9442)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:07:46Z)
- (audit intent) `fm audit run (findings deferred to T-9442)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:32:17Z)
- (audit adversary) `fm audit run (findings deferred to T-9442)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:32:17Z)
- (audit edge) `fm audit run (findings deferred to T-9442)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:32:18Z)
- (audit operator) `fm audit run (findings deferred to T-9442)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:32:18Z)
- (audit maintainer) `fm audit run (findings deferred to T-9442)` → ok [tree 5067bb2bc3a4] (2026-12-01T13:32:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f9b161415076] (2026-12-01T14:21:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f9b161415076] (2026-12-01T14:21:04Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f9b161415076] (2026-12-01T14:21:05Z)
- (audit intent) `fm audit run (findings deferred to T-9453)` → ok [tree f9b161415076] (2026-12-01T14:21:05Z)
- (audit maintainer) `fm audit run (findings deferred to T-9453)` → ok [tree f9b161415076] (2026-12-01T14:21:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 239a066fe791] (2026-12-01T14:33:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 239a066fe791] (2026-12-01T14:33:34Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 239a066fe791] (2026-12-01T14:33:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2df81bb51787] (2026-12-01T14:46:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2df81bb51787] (2026-12-01T14:46:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2df81bb51787] (2026-12-01T14:46:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e4527b4d5266] (2026-12-01T15:20:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e4527b4d5266] (2026-12-01T15:20:22Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e4527b4d5266] (2026-12-01T15:20:22Z)
- (audit intent) `fm audit run (findings deferred to T-9459)` → ok [tree e4527b4d5266] (2026-12-01T15:20:22Z)
- (audit adversary) `fm audit run (findings deferred to T-9459)` → ok [tree e4527b4d5266] (2026-12-01T15:20:23Z)
## Log
- 2026-12-01T10:15:08Z created
- 2026-12-01T10:15:25Z focused
- 2026-12-01T10:15:25Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T10:16:05Z focused
- 2026-12-01T11:30:03Z cli.py task block drops a stale lane_stop unless it is merged (merged waits on its close); tests: test_cli TaskLifecycle (2 new), BLOCK_LINE fixture restored to the real third-stop line
- 2026-12-01T11:37:49Z andon answered: (1) cli.py task block drops a stale lane_stop: done in d4d386d4f6 (not for merged); (2) scratch_default pin: kept, decision recorded (fm decide)
- 2026-12-01T11:38:02Z blocked: work done and committed (d4d386d4f6); verify green (evidence, both modules, pytest from its venv). Close refused only by the open pytest miss: system python3 has no pytest, and the miss needs a plain python3 -m pytest pass. Unblock: install pytest for /usr/bin/python3 (or grant it: sampo ask T-9379 plugin), run python3 -m pytest -q plugin/tests/test_train_stacked_hold.py, then sampo task finish T-9379 --changelog ... --audit ...
- 2026-12-01T13:08:02Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-9379 not accepted, nothing recorded: the close would refuse this lane: capability miss: `pytest` (ran `python3 -m pytest -q plugin/tests/test_train_stacked_hold.py`) is unresolved; find it (fm which "p
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8407 [FIX M, done, 5 steps] Batch: Review findings left on T-7047 after it…; Review findings left on T-7279 after it…; A lane stacked on a blocked … — lesson: a reset …
- T-8339 [FIX M, blocked, 8 steps] Batch: Review findings left on T-6238 after it…; Review findings left on T-6238 after it…; Review findings left on T-61…
- T-6357 [FIX M, active, 3 steps] Pilot git guard trips on Sampo's own writes to the shared .git/info/exclude: T-6335's fix round was spent (2026-11-25 03:30) because a le…
- decision 2026-11-30: T-9005: round-2 findings already fixed on T-8312; this task adds tests that pin existing behaviour, no behaviour change
- similar past tasks were M: consider --tier M
