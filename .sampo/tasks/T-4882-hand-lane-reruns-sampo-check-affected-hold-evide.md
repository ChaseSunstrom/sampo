---
id: T-4882
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-17T08:14:36Z
updated: 2026-11-30T07:47:31Z
batched_in: T-6739
---
# Hand lane reruns (sampo check --affected --hold --evidence ID) run beside the accept…
## Raw request
> Hand lane reruns (sampo check --affected --hold --evidence ID) run beside the accept queue's own checks instead of taking a turn in it: on 2026-11-17 six affected runs shared this session's 8-CPU cgroup (cpu.max 800000, nproc --all 16), load 8-9, and each ran 1-3 h and was cut at its deadline, so 18 reviewed lanes landed nothing for 5 h. A --hold rerun should queue in the accept runner (one or two runs at a time, sized from the cgroup's CPUs, not nproc --all), and the drive should say so instead of a session starting reruns in parallel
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
- 2026-11-17T08:14:36Z created
- 2026-11-17T08:36:10Z evidence 2026-11-17: T-3303's targeted run (581 tests, 8 at a time) waited 747 s of 754 s wall for a CPU slot (99%), 5725 s summed over jobs, cpu 194 s
- 2026-11-26T01:50:52Z batched into T-6739
## Follow-ups captured
- [ ] PERFORMANCE: land's _merged_lanes runs ls-tree -r on trunk once per lane with untracked files (train.py _worktree_dirty via removal_left); memoise trunk blobs per sweep and give NUMBERS (f-38fd05e8 discovered)
