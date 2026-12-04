---
id: T-9551
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:52Z
updated: 2026-12-03T17:40:52Z
asked: derived
trigger: lane-stuck
trigger_key: ea238c5b69bf2e22
done_in: T-8437
---
# FIX: T-8437's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8437's lane stopped for good, and the runner won't resume it
> lane stuck: T-8437
> CONTEXT: lane ~/.claude/foreman.lanes/T-8437 at ff86b92f2ec2 holds its work. Its last reasons: - 2026-11-30T07:19:24Z blocked: Criteria 1 and the code are done and green: T-7668 proof red on the start tree, green now; test_audit_run 101/101; test_brief_path 4/4 and test_hooks_subagent 38/38 with PYTHONPATH. Criterion 2's stored verify (python3 -m unittest plugin.tests.test_brief_path -k T7875 2>&1 | grep -qx OK) lacks PYTHONPATH, so it fails with or without the change; criterion 2 has evid…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8437: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:52Z created
- 2026-12-03T17:40:52Z done in T-8437: done: T-8437 is status done (2026-12-02), its lane's work landed
## Follow-ups captured
