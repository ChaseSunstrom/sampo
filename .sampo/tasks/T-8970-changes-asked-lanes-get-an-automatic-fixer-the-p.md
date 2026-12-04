---
id: T-8970
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/watchdog.py, plugin/lib/sampo/lanes.py, plugin/agents/fm-fixer.md]
depends_on: []
source: discovered
created: 2026-11-30T17:46:35Z
updated: 2026-11-30T19:45:14Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_watchdog -k ownerless]
batched_in: T-9032
---
# Changes-asked lanes get an automatic fixer: the pilot's changes_asked mark only relays to sampo next; 11 finished lanes sat with no fixer on 2026-11-30
## Raw request
> Changes-asked lanes get an automatic fixer: the pilot's changes_asked mark only relays to sampo next; 11 finished lanes sat with no fixer on 2026-11-30
## Interpretation
Reading 1: the runner's fill pass sees each lane the pilot marks changes_asked and launches a Haiku fixer for it whenever a runner slot is free, so the pilot's mark becomes a launch. Reading 2: a separate trigger reacts to the changes_asked mark outside the runner and launches fixers on its own schedule, with the runner's slots not consulted. The brief says 'launched by the runner within its free slots', so Reading 1 holds. The gap it closes is that changes_asked currently only relays to sampo next, which left 11 finished lanes with no fixer on 2026-11-30.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane the pilot marks changes_asked gets a fixer launched by the runner within its free slots, Haiku first — verify with `python3 plugin/tests/run.py test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the runner's existing fill pass so it also selects changes_asked lanes and launches a Haiku fixer into each free slot, reusing the slot accounting and launch path already there. fails if: the fill pass cannot see the pilot's changes_asked mark, so the lane state has to be passed in first. 2. do less: record a changes_asked entry in a queue and leave launching to sampo next, as now. likely outcome: the 11 stranded lanes keep waiting, because the relay to sampo next is the path that already failed. 3. new: add a dedicated changes_asked trigger that launches fixers outside the runner, checked by plugin.tests.test_lanepilot_trigger. fails if: it duplicates slot accounting, so two launchers can take the same free slot. Choice 1 (80%): it closes the gap inside the component the brief names and reuses the slot logic already in the runner, so it adds no second launcher. The main uncertainty is whether the fill pass already has access to the pilot's lane state.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test: a changes_asked lane with a free runner slot gets a fixer launch  <- CURRENT
2. [ ] launch it from the runner's fill pass
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T17:46:35Z created
- 2026-11-30T17:47:18Z planning pass: wrote interpretation, approach from one model call
- 2026-11-30T17:47:26Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/watchdog.py, plugin/lib/sampo/lanes.py, plugin/agents/fm-fixer.md
- 2026-11-30T17:55:12Z root cause found 2026-11-30: pilotsig's resolver already launches the changes-asked fix round (fm-builder, _asked_prompt) but returns None when lanes._ignored(lane) is non-empty; Sampo's own __pycache__/regex-*.cpython-314.marshal and playbooks/verb-docs .json caches made every hook-run lane read as 'ignored files: a person reads it'. Fixed in T-8971; re-check this task's premise after it lands
- 2026-11-30T19:45:14Z batched into T-9032
## Follow-ups captured
