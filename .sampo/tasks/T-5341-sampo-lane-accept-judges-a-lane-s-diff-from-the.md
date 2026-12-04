---
id: T-5341
type: FIX
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:48:51Z
updated: 2026-11-29T17:05:54Z
review_freed: 2026-11-22T19:00:38Z
done_in: T-6659
---
# Sampo lane accept judges a lane's diff from the task's base (train._accept_gaps), so a…
## Raw request
> sampo lane accept judges a lane's diff from the task's base (train._accept_gaps), so a lane with trunk merged in is asked for an adversary audit over trunk's own security-sensitive files (2026-11-19: T-4914's one playbook line was flagged for install.sh, hooks.json and fmguard.py); judge it on its own commits as the close does (cli._own_view, T-3968/T-4628)
> (a follow-up captured on T-4931)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo lane accept judges a lane that merged trunk on its own commits: train._accept_gaps reads the diff from c.lane_base (the merge-base with trunk once the lane merged it), so a lane whose own diff touches no security-sensitive file is not asked for an adversary audit over trunk's files; a lane whose own diff does is still asked — verify with `python3 plugin/tests/run.py test_accept_check`
## Non-goals
## Approach (options → choice → why)
1) c.lane_base in _accept_gaps (T-3696's reading, already used for test selection): one line. 2) Port the close's _own_view: heavier, and before the land there is no landing span to read. 3) Skip the adversary rule on trunk-merge commits only: misses a lane that merged trunk then edited a sensitive file. Choice: 1.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test in test_accept_check: a lane that merged a trunk commit touching a sensitive file, its own change a doc line, gets no adversary gap; its own sensitive change still does  <- CURRENT
2. [ ] train._accept_gaps: base = c.lane_base(path, b) (falls back to task_base as before)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:48:51Z created
- 2026-11-19T06:54:00Z planned: it has criteria and steps
- 2026-11-19T06:54:40Z blocked: lane brief refused: 23 finished lanes wait unmerged (cap 20); plan is ready; it moves when train 7 lands
- 2026-11-22T19:00:55Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-26T01:50:10Z batched into T-6659
- 2026-11-29T17:05:54Z done in T-6659 (batch)
## Follow-ups captured
