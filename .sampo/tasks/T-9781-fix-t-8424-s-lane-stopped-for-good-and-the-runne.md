---
id: T-9781
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:30:07Z
updated: 2026-12-03T17:47:08Z
asked: derived
trigger: lane-stuck
trigger_key: 550f91e4d9191d84
inferred_deps: [T-8424, T-9034]
inferred_why: T-8424: named in its request; T-9034: named in its request
---
# FIX: T-8424's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8424's lane stopped for good, and the runner won't resume it
> lane stuck: T-8424
> CONTEXT: lane ~/.claude/foreman.lanes/T-8424 at e9cbbde0574c holds its work. Its last reasons: - 2026-11-30T19:57:10Z blocked: Doctor steer FAIL is cleared (fm doctor 0 fail; 8 steer rows re-recorded with checks: 3 real tests, 5 pending T-9034). Not closed: the brief's criterion 'python3 plugin/tests/run.py test_core' is red on 2 classes outside this change (test_core.SampoEnvNames: lanes.py:9446 SAMPO_CPU_GATE without its FOREMAN_ twin; test_core.LazyPatterns: fmguard.py:5273/5276/5375 mo…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8424: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:30:07Z created
- 2026-12-03T17:47:08Z dropped: stale: T-8424 was unblocked 2026-12-03T08:15 and is planned again; done-when met
## Follow-ups captured
