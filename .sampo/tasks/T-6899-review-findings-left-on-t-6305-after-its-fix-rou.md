---
id: T-6899
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T04:33:24Z
updated: 2026-11-29T23:26:18Z
asked: derived
deferred_from: T-6305
batched_in: T-8340
---
# Review findings left on T-6305 after its fix rounds
## Raw request
> The lane pilot accepted T-6305 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/triggers.py:949 The example cue only matches when a cue word sits directly before the task id, so a finding whose only mention of a task is an example with words between the cue and the id still folds into that example task, which is the bug the request names.
> - intent: LOW plugin/lib/sampo/triggers.py:992 The lane_target docstring (lines 976-978) and the test test_a_mention_of_two_tasks_names_neither_and_makes_a_task say a text naming two or more tasks gets no lane, but the loop returns the first open subject, so a text naming two open-lane tasks as subjec
> - intent: LOW plugin/lib/sampo/lanepilot.py:2109 The new pilot gate refuses any fix round whose lane holds uncommitted work before the session, a behaviour change the request never asked for; a lane with a stray untracked file that the pilot used to commit now stops with 'uncommitted work'.
> - adversary: MEDIUM plugin/lib/sampo/lanes.py:2362 _is_cache accepts any ignored path whose name matches _CACHE (e.g. "build/") without reading its contents, so when a lane's ignored build/ folder holds a .env or key file, _changes_asked_ended still returns True and _ignored omits it from the refusal;
> - adversary: LOW plugin/lib/sampo/lanes.py:1678 The gate has no process-liveness check: a builder resumed by SendMessage keeps builder_returned (hooks.py:6756-6759 logs only bg_start and never clears it), so while that builder is live but has not yet written to its worktree, a clean lane whose commits
> - adversary: LOW plugin/lib/sampo/lanes.py:2505 reset() pops builder_returned and returned_tip but leaves changes_asked and changes_asked_at, so a stale changes_asked_at from the old review survives into a new builder's lane and _changes_asked_age (1704-1708) reads it, bypassing the one-hour grace in 
> - operator: MEDIUM plugin/lib/sampo/lanes.py:1753 A changes_asked pilot lane stuck past an hour is re-read on every Stop turn with no work, because the memo was removed and nothing replaces it: hooks.py:8580, 8581 and 8592 each call stop_causes (via lanes.py:1861 and lanes.py:1900), so three uncached 
> - operator: LOW plugin/lib/sampo/hooks.py:9157 _mark_builder's mark() runs return_tip (a git rev-parse, 10 s timeout) inside cli.mutate, which holds the project lock across fn(b) (cli.py:131), so a slow git makes every other session's mutate wait; the 5 s lock wait (hooks.py:9172) then raises LockTime
> - maintainer: MEDIUM plugin/tests/test_lanes.py:7001 The test named test_a_mention_of_two_tasks_names_neither_and_makes_a_task captures 'FIX: T-0009 and T-0001 both read the cap...' with no example cue, and in FoldFollowUp's setUp T-0001 has an open lane (the test at line 6996 folds into it), so lane_
> - maintainer: MEDIUM plugin/lib/sampo/triggers.py:978 The lane_target docstring says 'neither is a text naming two or more' (no lane), but the code at lines 992-995 returns the first open subject lane, and the tests at test_lanes.py:9447-9449 assert that rule, so the contract doc states the opposite o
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
- 2026-11-26T04:33:24Z created
- 2026-11-29T23:26:18Z batched into T-8340
## Follow-ups captured
