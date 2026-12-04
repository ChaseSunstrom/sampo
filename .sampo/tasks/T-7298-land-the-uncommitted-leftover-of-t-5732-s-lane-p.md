---
id: T-7298
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_land_settle.py]
depends_on: []
source: discovered
created: 2026-11-27T10:31:42Z
updated: 2026-11-29T23:25:33Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -I -m pytest plugin/tests/test_land_settle.py -q, python3 -I plugin/tests/run.py]
batched_in: T-8302
---
# Land the uncommitted leftover of T-5732's lane: _pm_paths, _pm_untouched, close_cpu_per_hour, _pm_revert_known (patch saved)
## Raw request
> Land the uncommitted leftover of T-5732's lane: _pm_paths, _pm_untouched, close_cpu_per_hour, _pm_revert_known (patch saved)
## Interpretation
Reading 1: keep only the hunks of the T-5732 leftover patch that trunk does not already have (_pm_paths, _pm_untouched, close_cpu_per_hour, _pm_revert_known), test first, then land them and remove the old lane worktree. Reading 2: apply the whole patch as saved; ruled out because it reapplies hunks that trunk already has and can break test_land_settle. Reading 1 holds, since the criterion allows a dropped hunk only with a logged reason.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the leftover hunks that still apply are committed with tests green, or each dropped with a reason in the log — verify with `python3 plugin/tests/run.py test_land_settle`
## Non-goals
## Approach (options → choice → why)
1. use what exists: check each hunk against trunk with a dry-run apply in a scratch copy, keep the hunks that apply cleanly, and log a reason for each one dropped; fails if: a hunk applies with wrong context and changes unrelated lines. 2. do less: drop the whole patch and log that it was not landed; likely outcome: the four helper functions stay missing from trunk and the lane's work is lost. 3. rewrite the four functions from the patch's intent without applying it; fails if: the rewrite drifts from what T-5732 specified and the tests written against trunk pass for the wrong reason. Choice 1 (80%): option 1 keeps the exact text that was already reviewed and is checked against trunk before anything lands, and the log records any dropped hunk. Option 2 loses work that trunk lacks, and option 3 risks drift from the reviewed spec.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] read ~/.cache/claude-ops/patches/T-5732-leftover.patch against trunk (cli.py, lanes.py, test_land_settle.py); keep the hunks trunk lacks, test-first; then remove the old lane .claude/worktrees/agent-a500d9e1db1ab0cf1  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T10:31:42Z created
- 2026-11-27T14:02:41Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:02:50Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_land_settle.py
- 2026-11-29T23:25:33Z batched into T-8302
## Follow-ups captured
