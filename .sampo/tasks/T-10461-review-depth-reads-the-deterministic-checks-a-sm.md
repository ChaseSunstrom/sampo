---
id: T-10461
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:42Z
updated: 2026-12-03T16:58:45Z
asked: derived
---
# Review depth reads the deterministic checks: a small lane with green tests, clean pre-audit and no protected path drops intent and edge, adversary always runs
## Raw request
> Review depth reads the deterministic checks: a small lane with green tests, clean pre-audit and no protected path drops intent and edge, adversary always runs
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] review_depth(b, files, diff, p, tests_linked, checks_clean=True) on a small docs-or-test lane returns lenses ('adversary',); a protected-path or SECURITY lane returns all five; adversary is in both; no checks result leaves today's lenses — verify with `python3 plugin/tests/run.py test_lanes -k ReviewDepthChecks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write test_lanes ReviewDepthChecks red: clean small lane gets adversary only, protected or SECURITY gets all five, unclean or unknown checks keep today's lenses, SAMPO_REVIEW_DEPTH=full overrides  <- CURRENT
2. [ ] Add a checks_clean input to lanes.review_depth (green linked tests, no pre_audit findings, diff at or under a small line cap, no protected path or SECURITY tag) that trims intent and edge, adversary kept
3. [ ] Compute checks_clean in cli audit prep from smap.pre_audit's found list and _tests_linked, pass it to review_depth; run test_lanes and the gates
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:58:42Z created
## Follow-ups captured
