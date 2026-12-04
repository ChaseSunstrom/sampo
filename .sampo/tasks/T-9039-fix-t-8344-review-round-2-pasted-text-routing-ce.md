---
id: T-9039
type: FIX
tier: S
status: active
priority: normal
scope: [plugin/skills/routing.json, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/reach.py, plugin/tests/test_reach_needs.py, plugin/tests/test_never_ran.py, plugin/tests/test_census_doctor.py]
depends_on: []
source: user
created: 2026-11-30T19:57:29Z
updated: 2026-12-03T07:11:30Z
asked: derived
base: a839afdf9a5b81b5e101aaf1f77000696283c6c4
base_tree: 8a935081048c22aae0e56ab0771fa9645f208fae
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T19:57:36Z
plan0_scope: []
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
pilot_for: tip:215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0
review_tree: 2bc188a3f9f7
deferred_to: T-9069
deferred_tree: 2bc188a3f9f7
reviewed_tip: dff9128ba715bcaba1b7b7aa79c1995aa3ceee8a
ptier: normal
ptier_why: agent-driving prose: plugin/skills/routing.json
accepted_tip: dff9128ba715bcaba1b7b7aa79c1995aa3ceee8a
accepted_at: 1796072400.0
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0
pilot_done_tip: 215eb5d010061e38b3f6a9b28c6d8fcf63ab74b0
pilot_done_at: 2026-11-30T21:00:01Z
lane_stop: merged 2026-12-01T01:27:00Z
hand_close: 2026-12-03T07:11:30Z
---
# FIX: T-8344 review round 2: pasted-text routing, census never-used flag, routing words, reach note
## Raw request
> FIX: T-8344 review round 2: pasted-text routing, census never-used flag, routing words, reach note
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] build hint reads the pasted block only for build; census keeps the never-used flag for playbooks and captures excuse reached books — verify with `.venv/bin/python -m pytest -q plugin/tests/test_lanepilot_trigger.py -k BuildPlaybooksReached`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] apply the review fixes in core, hooks, outcomes, routing.json and the census test  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 50f4e528b8d1] (2026-11-30T20:55:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 50f4e528b8d1] (2026-11-30T20:55:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 50f4e528b8d1] (2026-11-30T20:55:53Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 50f4e528b8d1] (2026-11-30T20:55:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2bc188a3f9f7] (2026-11-30T20:59:51Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2bc188a3f9f7] (2026-11-30T20:59:51Z)
- (audit intent) `fm audit run (findings deferred to T-9069)` → ok [tree 2bc188a3f9f7] (2026-11-30T20:59:52Z)
- (audit edge) `fm audit run (findings deferred to T-9069)` → ok [tree 2bc188a3f9f7] (2026-11-30T20:59:53Z)
- (audit operator) `fm audit run (findings deferred to T-9069)` → ok [tree 2bc188a3f9f7] (2026-11-30T20:59:54Z)
## Log
- 2026-11-30T19:57:29Z created
- 2026-11-30T19:57:36Z focused
- 2026-11-30T19:57:36Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T19:57:43Z planning pass: scope plugin/skills/routing.json, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/reach.py, plugin/tests/test_reach_needs.py, plugin/tests/test_never_ran.py, plugin/tests/test_census_doctor.py
- 2026-11-30T19:57:48Z focused
- 2026-12-01T01:27:00Z merged foreman/T-8344 in merge train
- 2026-12-03T07:11:30Z lane removed: ~/.claude/foreman.lanes/T-8344
- 2026-12-03T07:11:30Z left for a hand close T-9039: its merge is on trunk; its lane is removed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8342 [FEATURE M, done, 8 steps] Batch: Outcome census: verb outcomes is used, …; Outcome census: verb adopt is never use…; Outcome census: verb agents … — lesson: A ve…
- T-8485 [FIX S, active, 1 steps] FIX: T-6670 review round 2: guard gaps (pipe-shell computed word, store flags, PowerShell var paths and option words, alias names, glob r…
- T-8344 [FEATURE M, done, 8 steps] Batch: Outcome census: playbook build/INDEX is…; Outcome census: playbook build/cpp-buil…; Outcome census: playbook bui… — lesson: A ce…
- decision 2026-11-30: [confidence: 70%] Outcome census reach (T-8342): the eight never-used verbs (outcomes, adopt, agents, ahead, approve-reads, ask, at, autonomy) stay,…
