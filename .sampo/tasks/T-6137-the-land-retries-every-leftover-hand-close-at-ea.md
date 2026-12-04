---
id: T-6137
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:33:58Z
updated: 2026-11-30T09:06:30Z
asked: derived
inferred_deps: [T-5107]
inferred_why: T-5107: named in its request
done_in: T-6822
---
# The land retries every leftover hand close at each train boundary, and a close whose…
## Raw request
> The land retries every leftover hand close at each train boundary, and a close whose criterion runs a class that is red on trunk re-runs it each time (about 1 min each, about 10 per boundary on 2026-11-21: test_kalevala_landed, test_panels_term, test_readme_claims): the land spends more time on doomed retries than on trains. Fix: skip a retry while its failing class is in the trunk-red set (run.py's known-red records) and its inputs are unchanged, and run the retries beside the next train instead of before it
> (a follow-up captured on T-5107)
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
- 2026-11-23T03:33:58Z created
- 2026-11-26T01:51:37Z batched into T-6822
- 2026-11-27T18:23:59Z set priority=urgent
- 2026-11-30T09:06:30Z done in T-6822 (batch)
## Follow-ups captured
