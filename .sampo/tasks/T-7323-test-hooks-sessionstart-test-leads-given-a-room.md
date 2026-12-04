---
id: T-7323
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-27T11:34:27Z
updated: 2026-12-01T09:17:25Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_hooks.py -q]
base: 775f526e0adf6d12b5e069fe66d5ec1dfc2cfc27
base_tree: 45820b351b8fc9ae0acfe64403c6a16963e88f99
done_in: T-8407
start_refused: T-7323 is done
---
# test_hooks.SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it is red on trunk: 'unexpectedly None: a row or two fit half the room'
## Raw request
> test_hooks.SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it is red on trunk: 'unexpectedly None: a row or two fit half the room'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the test passes on foreman/build — verify with `python3 plugin/tests/run.py test_hooks -k test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] read the test and SessionStart's room cut; find why no row fits half the room; fix test-first  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T11:34:27Z created
- 2026-11-27T12:29:36Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- 2026-11-29T23:27:40Z batched into T-8407
- 2026-12-01T09:17:21Z lane: ~/.claude/foreman.lanes/T-7323 on foreman/T-7323
- 2026-12-01T09:17:23Z done in T-8407 (batch)
- 2026-12-01T09:17:25Z lane removed: ~/.claude/foreman.lanes/T-7323
## Follow-ups captured
