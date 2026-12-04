---
id: T-6191
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T05:24:03Z
updated: 2026-12-02T05:52:42Z
asked: derived
done_in: T-6843
---
# Pilot findings are checked before a paid fix round: a finding the fixer turns down (no commit, 'changed nothing') counts as a false positive per lens and model, and a lens whose precision falls under 70% on a model gets a cheap skeptic pass before its next fix round
## Raw request
> Pilot findings are checked before a paid fix round: a finding the fixer turns down (no commit, 'changed nothing') counts as a false positive per lens and model, and a lens whose precision falls under 70% on a model gets a cheap skeptic pass before its next fix round
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] each fix round records acted (a commit touching the finding's file) or declined (no commit); a lens under 70% precision over its last 20 findings on a model runs one Haiku skeptic per finding before the fixer, and a refuted finding is logged, not fixed; sampo lane pilot --stats prints precision by lens and model — verify with `python3 plugin/tests/run.py test_lanepilot -k FindingPrecision`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: FindingPrecision red on trunk (T-6160's intent finding paid a fix round that changed nothing)  <- CURRENT
2. [ ] lanepilot.py: record acted/declined per finding, the skeptic gate by precision, --stats; NUMBERS: fix rounds per accepted lane and pilot USD per lane before and after on the last 50 pilot runs
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T05:24:03Z created
- 2026-11-26T01:51:48Z batched into T-6843
- 2026-12-02T05:52:42Z done in T-6843 (batch)
## Follow-ups captured
