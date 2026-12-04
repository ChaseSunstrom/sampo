---
id: T-6359
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/userwords.py]
depends_on: []
source: discovered
created: 2026-11-25T09:36:09Z
updated: 2026-11-25T21:32:18Z
asked: derived
builder_model: haiku
base: eb2bd4a86567b3a65fc1896137a5a4ee19a86075
base_tree: 7597679966286cedfbd5478070c451c6ca017d26
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-25T20:52:57Z
plan0_scope: [plugin/lib/sampo/userwords.py]
review_tree: 5e139fb1db6a
changes_asked: a056c23d9619e3aa5
changes_asked_at: 2026-11-25T21:04:21Z
changes_asked_tree: af113b49c655
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-25T21:24:14Z
reviewed_tip: 8884e709cc093fff4c1ad547e4e4a54f2fe72409
accepted_tip: 8884e709cc093fff4c1ad547e4e4a54f2fe72409
accepted_at: 1795641927.0
pilot_outcome: accepted
lane_stop: merged 2026-11-25T21:32:15Z
---
# Standing ship never turns on from the user's own polite asks: 'can you make sure to keep pushing to main?' (2026-11-22) is refused as a question, so main went unpushed 20 h (last ship 2026-11-24 07:00) though the user asked four times
## Raw request
> Standing ship never turns on from the user's own polite asks: 'can you make sure to keep pushing to main?' (2026-11-22) is refused as a question, so main went unpushed 20 h (last ship 2026-11-24 07:00) though the user asked four times
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a request-form question ('can you / could you / would you / will you … keep pushing to main?', 'please keep main pushed') is a standing-ship ask the quote check accepts; a real question ('why is main not pushed?', 'should we keep pushing?'), a negation and a quoted text are still refused — verify with `python3 plugin/tests/run.py test_userwords -k PoliteShipAsk`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: PoliteShipAsk red on trunk with the user's four recorded wordings
2. [x] userwords: a modal request (can/could/would/will you + verb, or please) is an ask, not a question; adversary review: a pasted or quoted text and a headless prompt still never count
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_userwords -k PoliteShipAsk 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)" | head -20` → ✗ exit 1 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: PoliteShipAsk 0s; cpu 1.2 s) / FAILED (1 classes: test_userwords.PoliteShipAsk) [ran] [tree 53d7184ecb69] [world c30dcdb9a4] (2026-11-25T20:56:01Z)
- (ac 1) `timeout 110 python3 plugin/tests/run.py test_userwords -k PoliteShipAsk 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)" | head` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: PoliteShipAsk 0s; cpu 1.2 s) / OK [ran] [tree af113b49c655] [world c30dcdb9a4] (2026-11-25T20:59:01Z)
- (step 1) `timeout 110 python3 plugin/tests/run.py test_userwords -k PoliteShipAsk 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)" | head` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: PoliteShipAsk 0s; cpu 1.2 s) / OK [ran] [tree af113b49c655] [world c30dcdb9a4] (2026-11-25T20:59:01Z)
- (step 2) `python3 plugin/tests/run.py test_userwords test_land_ship test_hooks test_guard_exec_vectors` → exit 0 · Ran 475 tests in 93.1s (355 jobs, 16 at a time; slowest: Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 13s, Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land 12s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s; cpu 326.4 s; waited 60 s of 93 s wall for a slot (64%), 474 s summed over jobs); 348 more green in the cache / OK [ran] [tree af113b49c655] [world c30dcdb9a4] (2026-11-25T21:01:04Z)
- (step 1) `python3 plugin/tests/run.py test_userwords -k PoliteShipAsk` → ✗ exit 1 · Ran 4 tests in 6.2s (1 jobs, 16 at a time; slowest: PoliteShipAsk 0s; cpu 5.8 s) / FAILED (1 classes: test_userwords.PoliteShipAsk) (start tree + this task's tests) [ran] [tree af113b49c655] [world c30dcdb9a4] (2026-11-25T21:01:21Z)
- (step 1) `python3 plugin/tests/run.py test_userwords -k PoliteShipAsk` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: PoliteShipAsk 0s; cpu 1.2 s) / OK [ran] [tree af113b49c655] [world c30dcdb9a4] (2026-11-25T21:01:21Z)
- (audit self) `self-review of the diff` → clean: a polite request (can/could/would/will you, please, optional and/so lead) to keep main pushed is the standing-ship ask; any other question, a negation, a quote, a paste, or a second question is refused; the budget verb keeps plain-sentence rules [tree af113b49c655] (2026-11-25T21:01:33Z)
- (audit adversary) `fm-reviewer pass (one, haiku): HIGH: 'can you tell me whether we should keep pushing to main?' passed (the lead admitted any five words)` → fixed: the words between the request and the ask must be request words (make, sure, to, keep, …); tests: a request wrapping an information question is refused (4 cases) [tree c71e1899ef98] (2026-11-25T21:05:10Z)
- (audit intent) `fm-reviewer pass (one, haiku): LOW: 'keep pushing to main, please?' refused; a Can-we/Do-you-think lead refused` → fixed: a trailing please is the polite form unless the sentence opens as a question (tests); Can-we and Do-you-think leads stay refused on purpose (fail closed) [tree c71e1899ef98] (2026-11-25T21:05:12Z)
- (audit self) `self-review after the review fixes` → clean: the lead is request words only; the trailing please counts unless the sentence opens as a question; the CLI quote gate reads the same matcher [tree c71e1899ef98] (2026-11-25T21:05:14Z)
- (step 1) `python3 plugin/tests/run.py test_userwords -k PoliteShipAsk` → ✗ exit 1 · Ran 6 tests in 4.3s (1 jobs, 16 at a time; slowest: PoliteShipAsk 0s; cpu 4.1 s) / FAILED (1 classes: test_userwords.PoliteShipAsk) (start tree + this task's tests) [ran] [tree c71e1899ef98] [world c30dcdb9a4] (2026-11-25T21:05:23Z)
- (step 1) `python3 plugin/tests/run.py test_userwords -k PoliteShipAsk` → exit 0 · Ran 6 tests in 0.9s (1 jobs, 16 at a time; slowest: PoliteShipAsk 0s; cpu 0.7 s) / OK [ran] [tree c71e1899ef98] [world c30dcdb9a4] (2026-11-25T21:05:23Z)
- (step 2) `python3 plugin/tests/run.py test_userwords test_hooks test_guard_exec_vectors` → exit 0 · Ran 762 tests in 63.6s (297 jobs, 16 at a time; slowest: Stop 44s, ScriptReadSpeed 22s, PreToolUse 18s; cpu 263.3 s; waited 20 s of 64 s wall for a slot (31%), 39 s summed over jobs) / OK [ran] [tree c71e1899ef98] [world c30dcdb9a4] (2026-11-25T21:06:29Z)
- (ac 1) `python3 plugin/tests/run.py test_userwords -k PoliteShipAsk` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T21:05:23Z [ran] [tree c71e1899ef98] [world c30dcdb9a4] (2026-11-25T21:06:47Z)
- (audit edge) `red->green proved (PoliteShipAsk: red on start tree, green with the change); 762 tests green on the final code (userwords, hooks, guard exec vectors, cache off); adversary and intent review: one HIGH (request wrapping an information question turned the standing ship on) fixed with tests, LOWs addressed` → a request wrapping an information question ('can you tell me whether we should keep pushing to main?') is refused; the trailing please form is accepted unless it opens a question [tree c71e1899ef98] (2026-11-25T21:06:47Z)
- (audit adversary) `red->green proved (PoliteShipAsk: red on start tree, green with the change); 762 tests green on the final code (userwords, hooks, guard exec vectors, cache off); adversary and intent review: one HIGH (request wrapping an information question turned the standing ship on) fixed with tests, LOWs addressed` → the same matcher feeds the CLI quote gate, so the fix covers both sinks [tree c71e1899ef98] (2026-11-25T21:06:47Z)
- (audit self) `red->green proved (PoliteShipAsk: red on start tree, green with the change); 762 tests green on the final code (userwords, hooks, guard exec vectors, cache off); adversary and intent review: one HIGH (request wrapping an information question turned the standing ship on) fixed with tests, LOWs addressed` → no findings [tree c71e1899ef98] (2026-11-25T21:06:47Z)
- (audit edge) `red->green proved (PoliteShipAsk: red on start tree, green with the change); 762 tests green on the final code (userwords, hooks, guard exec vectors, cache off); adversary and intent review: one HIGH (request wrapping an information question turned the standing ship on) fixed with tests, LOWs addressed` → a request wrapping an information question ('can you tell me whether we should keep pushing to main?') is refused; the trailing please form is accepted unless it opens a question [tree c71e1899ef98] (2026-11-25T21:07:11Z)
- (audit adversary) `red->green proved (PoliteShipAsk: red on start tree, green with the change); 762 tests green on the final code (userwords, hooks, guard exec vectors, cache off); adversary and intent review: one HIGH (request wrapping an information question turned the standing ship on) fixed with tests, LOWs addressed` → the same matcher feeds the CLI quote gate, so the fix covers both sinks [tree c71e1899ef98] (2026-11-25T21:07:11Z)
- (audit self) `red->green proved (PoliteShipAsk: red on start tree, green with the change); 762 tests green on the final code (userwords, hooks, guard exec vectors, cache off); adversary and intent review: one HIGH (request wrapping an information question turned the standing ship on) fixed with tests, LOWs addressed` → no findings [tree c71e1899ef98] (2026-11-25T21:07:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5e139fb1db6a] (2026-11-25T21:25:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5e139fb1db6a] (2026-11-25T21:25:24Z)
## Log
- 2026-11-25T09:36:09Z created
- 2026-11-25T20:52:45Z lane: ~/.claude/foreman.lanes/T-6359 on foreman/T-6359
- 2026-11-25T20:52:57Z focused
- 2026-11-25T20:52:57Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-25T21:07:20Z affected tests waived: sampo run worker: the full gate runs once at this lane's merge (sampo run), and the affected set (705 of 720 files) cannot run inside a close; the touched suites (userwords, hooks, guard exec vectors:
- 2026-11-25T21:07:24Z done
- 2026-11-25T21:07:30Z committed 8884e709c (3 files)
- 2026-11-25T21:24:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-25T21:32:15Z merged foreman/T-6359 in merge train
- 2026-11-25T21:32:18Z lane removed: ~/.claude/foreman.lanes/T-6359
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5938 [FEATURE S, done, 1 steps] Keep main pushed: after each post-merge verify passes in full, the land ships trunk to the remote's main itself (no hand sampo ship) — …
- T-4185 [FEATURE L, done, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to… — lesson: A parent whose parts each closed with t…
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- decision 2026-10-30: [revisited: feel free to push to main] [cites: user steer 2026-10-29: push to main without asking] [check: python3 plugin/tests/run.py test_ship.Shi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_userwords.py
## Files touched
- plugin/tests/test_userwords.py
- plugin/lib/sampo/userwords.py
