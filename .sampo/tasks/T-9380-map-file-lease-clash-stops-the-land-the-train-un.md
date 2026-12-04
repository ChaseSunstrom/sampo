---
id: T-9380
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py]
depends_on: []
source: discovered
created: 2026-12-01T10:17:19Z
updated: 2026-12-01T10:18:26Z
asked: derived
base: 6b39f343e5553f614fd3d10f8c215ba7b48fa692
base_tree: 719718b4590c8b4de2c469375699e17a6d8e7494
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T10:17:50Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py]
builder_model: local
builder_local: jarvis
recoveries: [run_unfinished@2026-12-01T10:18:18Z]
run_kept: ~/.claude/foreman.lanes/T-9380
done_in: T-9049
---
# Map-file lease clash stops the land: the train union-merges MASTER.md and docs/map/*.md (train._MAP_FILE), yet lanes._lease_clashes refuses a lane whose change touches one another builder leases (land 3426119 landed 0 lanes in 40 min: T-8341 vs T-6823's docs/map/files-lib-4.md::* lease)
## Raw request
> Map-file lease clash stops the land: the train union-merges MASTER.md and docs/map/*.md (train._MAP_FILE), yet lanes._lease_clashes refuses a lane whose change touches one another builder leases (land 3426119 landed 0 lanes in 40 min: T-8341 vs T-6823's docs/map/files-lib-4.md::* lease)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a builder lease on MASTER.md or docs/map/X.md is no clash, a lease on a code file still is — verify with `python3 plugin/tests/run.py test_lane_train -k LeaseClash`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: a test in plugin/tests/test_lane_train.py (class LeaseClashSkip or a sibling) calls lanes._lease_clashes with a fake bus lease on docs/map/files-lib-4.md::* and on MASTER.md::* and expects [], and a lease on mod.py::* still clashes; sampo task prove  <- CURRENT
2. [ ] In plugin/lib/sampo/lanes.py _lease_clashes (line ~9296) skip files that train._MAP_FILE.fullmatch (lazy import inside the function, as it imports bus), with a T-number comment: the train union-merges them (T-4375), so a lease there never blocks a merge
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T10:17:19Z created
- 2026-12-01T10:17:26Z set priority=urgent
- 2026-12-01T10:17:27Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lane_train.py']
- 2026-12-01T10:17:44Z lane: ~/.claude/foreman.lanes/T-9380 on foreman/T-9380
- 2026-12-01T10:17:50Z focused
- 2026-12-01T10:17:50Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T10:18:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9380.builder.md
- 2026-12-01T10:18:08Z focused
- 2026-12-01T10:18:18Z lane removed: ~/.claude/foreman.lanes/T-9380; ended 2 leftover processes: claude, python3
- 2026-12-01T10:18:26Z done in T-9049: duplicate: T-9049's lane (T-9041 part) already skips union/merge-driver hub files in lanes._lease_clashes via serve._hub, which covers MASTER.md and docs/map/*.md (.gitattributes merge=sampo-map)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, active, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A ratc…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-4349 [FEATURE M, blocked, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-11-30: [confidence: 80%] A lease park is a wait: lane_stop kind leased, no stop cause, no recovery re-run; the next land retries it
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
