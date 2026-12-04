---
id: T-9010
type: FIX
tier: S
status: active
priority: normal
scope: [plugin/web/live/board.js, plugin/lib/sampo/board.py, plugin/web/live/board.css, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-30T19:06:24Z
updated: 2026-12-01T00:06:22Z
asked: derived
lane: ~/.claude/foreman.lanes/T-3731
lane_branch: foreman/T-3731
base: c6dce81fd98f1914e6d2ca5d1f0d0edc4b530ad7
base_tree: 3c5c8f501146577251eba4fb3f3810118e5bde99
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T19:06:50Z
plan0_scope: []
plan_verify: [python3 plugin/tests/run.py test_board, python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes -k Cache]
lane_started: 2026-11-30T19:08:33Z
pilot_for: tip:f69166813041ae4d282d28d74200bb987b83dde6
review_tree: 5814167efdb5
pilot_tip: f69166813041ae4d282d28d74200bb987b83dde6
pilot_inputs: 9eec729d204609a72f75c95bb52b36ebe722b5bb25c4666044b4278e059a1ce7
pilot_code: a17b29229de6
pilot_ok: [adversary:f69166813041ae4d282d28d74200bb987b83dde6, edge:f69166813041ae4d282d28d74200bb987b83dde6]
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T20:51:55Z
changes_asked_tree: 5814167efdb5
pilot_reason: reviewed at f69166813041, changes needed: waiting for the builder's next commit
pilot_done_at: 2026-12-01T00:06:22Z
pilot_exc_tip: f69166813041ae4d282d28d74200bb987b83dde6
pilot_exc_tries: 1
pilot_exc_code: 9bd9ddc77bdd
pilot_exc_at: 2026-12-01T00:06:22Z
pilot_done_for: tip:f69166813041ae4d282d28d74200bb987b83dde6
pilot_done_tip: f69166813041ae4d282d28d74200bb987b83dde6
pilot_outcome: exception
---
# FIX: Board narrow lines: every fitWords site falls back to fit, and drop the stray CHANGELOG line from the T-3731 lane (review of c6dce81)
## Raw request
> FIX: Board narrow lines: every fitWords site falls back to fit, and drop the stray CHANGELOG line from the T-3731 lane (review of c6dce81)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] no narrow Board footer or subject line is blank: the test modules pass — verify with `python3 plugin/tests/run.py test_board test_live`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] add the fit fallback at the remaining fitWords sites in board.js; revert the CHANGELOG.md line  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b6507a836992] (2026-11-30T20:50:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b6507a836992] (2026-11-30T20:50:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5814167efdb5] (2026-11-30T20:52:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5814167efdb5] (2026-11-30T20:52:59Z)
## Log
- 2026-11-30T19:06:24Z created
- 2026-11-30T19:06:50Z focused
- 2026-11-30T19:06:50Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T19:06:55Z planning pass: scope plugin/web/live/board.js, plugin/lib/sampo/board.py, plugin/web/live/board.css, CHANGELOG.md
- 2026-11-30T19:07:37Z focused
- 2026-11-30T19:07:57Z focused
- 2026-11-30T20:53:00Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T21:00:22Z lane pilot: reviewed at f69166813041, changes needed: waiting for the builder's next commit
- 2026-11-30T21:51:44Z lane pilot: reviewed at f69166813041, changes needed: waiting for the builder's next commit
- 2026-11-30T23:02:03Z lane pilot: reviewed at f69166813041, changes needed: waiting for the builder's next commit
- 2026-12-01T00:06:22Z lane pilot: reviewed at f69166813041, changes needed: waiting for the builder's next commit
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-3731-review: Verdict: approve with nits. Pass 1 findings were fixed afterwards (see the lens lines).
- T-8267 [FEATURE M, planned, 3 steps] Batch: Catch it earlier: test_ship moved main …; Catch it earlier (T-7153): no test asse…; Catch it earlier (T-5900): T…
- T-7834 [SECURITY M, done, 2 steps] Lane removal deletes untracked build trees; shadow build child sees the real HOME — lesson: none: not stated by the builder
- decision 2026-11-29: [costly] [confidence: 80%] T-5909 blocked: the shared refs and state narrowing hold for linked lanes; plain checkouts and objects/ stay open
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
