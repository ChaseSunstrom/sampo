---
id: T-6131
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:33:57Z
updated: 2026-12-02T19:12:28Z
asked: derived
done_in: T-6761
---
# Guard false positive: 'cd ~/.claude/foreman; python3 plugin/tests/run.py…
## Raw request
> Guard false positive: 'cd ~/.claude/foreman; python3 plugin/tests/run.py test_state_write_inventory' (also with a timeout prefix) is refused as 'sets TMPDIR and runs Sampo's code'; the same command without the cd passes. state_env_run's runner-alone exemption should allow a leading cd into the repo and a timeout wrapper
> (a follow-up captured on T-5093)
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
- 2026-11-23T03:33:57Z created
- 2026-11-26T01:51:03Z batched into T-6761
- 2026-12-02T19:12:28Z done in T-6761 (batch)
## Follow-ups captured
