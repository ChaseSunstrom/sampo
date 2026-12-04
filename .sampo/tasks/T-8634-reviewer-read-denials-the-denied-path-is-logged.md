---
id: T-8634
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:04:50Z
updated: 2026-12-03T17:12:50Z
asked: verbatim
inferred_deps: [T-8608]
inferred_why: T-8608: named in its request
builder_model: haiku
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T08:17:46Z
plan0_scope: []
---
# Reviewer read denials: the denied path is logged, trunk paths the brief names are…
## Raw request
> FIX: Reviewer read denials: the denied path is logged, trunk paths the brief names are readable, and a deterministic denial fails at once instead of a paid retry and repair
>   161 audit-lens escalations; 56 runs, 198 calls, USD 104.62 on denied reads (a spike of USD 95.55 on 2026-11-28; USD 0.07 on 11-29, none on 11-30, so the trigger is gone but the retry class remains).
>   Cause: auditrun.py:189 _argv passes --permission-mode dontAsk --tools Read,Grep,Glob with only the lane dir; auditrun.py:718 re-runs the same argv with the RETRY prompt (auditrun.py:391) on every refusal, then auditrun.py:738-742 pays a repair child; the ledger drops permission_denials, so nobody can see which path was refused.
>   Fix: record permission_denials (path and tool) on the review row; add the trunk files the brief cites as read-only dirs; classify a denial of a path outside every allowed dir as deterministic and fail it without retry or repair; keep the retry only for transient refusals.
>   Overlaps: T-8608.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a lens refused a path outside its dirs fails once with the path recorded and starts no retry or repair child; a brief-cited trunk path is readable :: python3 plugin/tests/run.py test_audit_run
## Interpretation
T-7730 (on trunk) already stops a denied read that hid nothing the reviewer reviews (a trunk path outside the lane, the embedded audits folder) from counting as a refusal, so brief-cited trunk paths need no new read-only dir (the brief embeds them, auditrun._embed) and the USD 95 spike class is closed. What remains in plugin/lib/sampo/auditrun.py is (a) a blocking denial that names an uncut path (a lane file or a credential) is fixed by the rules, yet run() still pays the RETRY child and then a repair child for it, and (b) the review_cost event written at the end of run() carries no denied count or paths, so nobody sees what was refused. This plan is re-cut so it can pass here: every criterion names a test class this task creates in plugin/tests/test_audit_run.py (the earlier run found 'no test matches' because no builder got past the intent guard before writing them), the run() change is one small edit made first, and it assumes no more than the stub claude already in that file (STUB_DENIED, STUB_DENIED_PATH). Out of scope: adding trunk dirs with --add-dir (the embed already covers them), and any edit to T-6823's local-review code.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lens whose only blocking denial names a path (a lane file or a credential) fails once with that path in its reason and runs no retry or repair child (one claude call) — verify with `python3 plugin/tests/run.py test_audit_run -k DeterministicDenial`
- [ ] the review_cost ledger event of a run carries the denied count and each denied tool and path (cut to 5) — verify with `python3 plugin/tests/run.py test_audit_run -k DenialsOnLedger`
- [ ] a denial with no named path is still retried once, and a transient refusal the retry clears is still read (the existing DeniedLens tests, kept green, with their stub denials made unnamed where they meant a transient refusal) — verify with `python3 plugin/tests/run.py test_audit_run -k DeniedLens`
- [ ] the cost class stays closed: a reviewer whose only denied read is a trunk path outside the lane costs exactly one claude call (no retry, no repair), its verdict is read, and the denied path is on the review_cost event — verify with `python3 plugin/tests/run.py test_audit_run -k TrunkDenialOneCall`
## Non-goals
## Approach (options → choice → why)
Option 1 ... in auditrun.py add a pure helper _deterministic(row, lane, p) beside blocking_denials (true when there is at least one blocking denial and every one names a non-empty, uncut path through _paths); in run() split the refusals so a deterministic one goes straight to failed[lens] with the reason 'refused: <_denied> was denied, and the rules fix that, so no retry' and only the others (unnamed, cut or padded denials, or a refusal told only by the reply's words) get the RETRY child; add denied (sum of x.get('denied')) and denials (first 5 {tool, path} pairs of the spent rows, redacted, cut to 200 chars) to the review_cost event; likely outcome: one claude call per deterministic refusal, no repair child, path on the ledger; fails if a retry could have cleared a path denial, which is not so because the rules, not the model, refuse it. Option 2 ... only log the denied paths on review_cost and keep the retry as is; likely outcome: paths visible but two calls still paid per refusal, so the retry class stays. Option 3 ... close as done by T-7730; fails because a lane-file or credential denial still costs a retry plus a repair and the ledger still hides the path. Option 4 ... add the trunk files the brief cites as --add-dir read-only dirs; fails here: T-6296 already embeds them, and it widens what a reviewer may read. Choice 1 (85%)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/lanes.py; past FIXes T-6677, T-6698, T-6896, T-7418, T-8282.
## Execution prompt
## Steps
1. [ ] Test-first in plugin/tests/test_audit_run.py, new classes added at the end with Edit (never a whole-file Write): DeterministicDenial (a denied lane path and a denied credential path via DeniedLens.denied: one claude call, the reason holds the Read of that path, no audit); DenialsOnLedger (read the review_cost event with c.ledger_tail: denied count, denials tool and path, cut to 5); TrunkDenialOneCall (a denied absolute path outside the lane: one call, verdict ok, the path on the event). Run each with -k and confirm red for the right reason, not for a missing test  <- CURRENT
2. [ ] In plugin/lib/sampo/auditrun.py add _deterministic(row, lane, p) after blocking_denials (a non-empty blocking list, each entry uncut with every path a non-empty str). Make the run() edit once, in one Edit on the refusals block: a deterministic refusal goes to failed[lens] with the reason refused: <_denied> was denied, and the rules fix that, so no retry; the others keep the one retry, so the retry call and its budget check cover only them. If the Edit hook refuses citing a peer branch (foreman/T-6823) not in HEAD: stop, do not merge it, do not Write; sampo task block T-8634 with the refusal text
3. [ ] In the review_cost event at the end of run() add denied (sum of x.get of denied over spent) and denials (the first 5 tool and path pairs of every spent row, harmless ones too, each path redacted and cut to 200 characters); check plugin/lib/sampo/cost.py and test_cost accept the extra keys
4. [ ] Update the existing DeniedLens tests: the retried-once and retry-clears tests set STUB_DENIED_PATH to empty (a denial naming no path is still retried); the lane-path and credential tests that expect two calls now expect one (the DeterministicDenial case, one copy of each assertion); keep the no-path and older-row tests
5. [ ] Run python3 plugin/tests/run.py test_audit_run (whole module, foreground) and test_cost, then each criterion command with sampo task evidence T-8634 --step N --run, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k DeterministicDenial` → ✗ exit 1 · run.py: no test matches test_audit_run with -k DeterministicDenial [ran] [world c30dcdb9a4] (2026-12-03T06:12:08Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run -k DenialsOnLedger` → ✗ exit 1 · run.py: no test matches test_audit_run with -k DenialsOnLedger [ran] [world c30dcdb9a4] (2026-12-03T06:12:08Z)
- (ac 4) `python3 plugin/tests/run.py test_audit_run -k TrunkDenialOneCall` → ✗ exit 1 · run.py: no test matches test_audit_run with -k TrunkDenialOneCall [ran] [world c30dcdb9a4] (2026-12-03T06:12:08Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k DeterministicDenial` → ✗ exit 1 · run.py: no test matches test_audit_run with -k DeterministicDenial [ran] [world c30dcdb9a4] (2026-12-03T17:12:50Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run -k DenialsOnLedger` → ✗ exit 1 · run.py: no test matches test_audit_run with -k DenialsOnLedger [ran] [world c30dcdb9a4] (2026-12-03T17:12:50Z)
- (ac 4) `python3 plugin/tests/run.py test_audit_run -k TrunkDenialOneCall` → ✗ exit 1 · run.py: no test matches test_audit_run with -k TrunkDenialOneCall [ran] [world c30dcdb9a4] (2026-12-03T17:12:50Z)
## Log
- 2026-11-30T06:04:50Z created
- 2026-11-30T06:40:57Z data: denied reads cost USD 104.62 since 2026-11-22 (spike 2026-11-28); the denied path is not on the row (brainstorm T-8623)
- 2026-12-03T06:12:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8634.builder.md
- 2026-12-03T08:17:46Z focused
- 2026-12-03T08:17:46Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T08:20:05Z focused
- 2026-12-03T17:12:07Z criterion 3 text: a denial with no named path is still retried once, and a transient refusal the retry clears is still read → a denial with no named path is still retried once, and a transient refusal the retry clears is still read (the existing DeniedLens tests, kept green, with their stub denials made unnamed where they meant a transient refusal)
- 2026-12-03T17:12:08Z criterion 4 text: the cost class behind the 161 audit-lens escalations; 56 runs, 198 calls, USD 104.62 on denied reads stays closed: a reviewer whose only denied read is a trunk path outside the lane costs exactly one claude call (no retry, no repair) and its denied path is on the ledger → the cost class stays closed: a reviewer whose only denied read is a trunk path outside the lane costs exactly one claude call (no retry, no repair), its verdict is read, and the denied path is on the review_cost event
- 2026-12-03T17:12:14Z step 1 text: Tests first in plugin/tests/test_audit_run.py: class DeterministicDenial (a denial of a lane path and of a credential path via the denied helper: assert len(self.calls()) == 1, failed reason names the Read path, no audit); class DenialsOnLedger (run with STUB_DENIED_PATH, read the review_cost event with c.ledger_tail, assert denied and denials hold tool and path); confirm both red; update the three existing tests that expect 2 calls for a named-path denial to expect 1 and keep the unnamed-path case at 2 → Test-first in plugin/tests/test_audit_run.py, new classes added at the end with Edit (never a whole-file Write): DeterministicDenial (a denied lane path and a denied credential path via DeniedLens.denied: one claude call, the reason holds the Read of that path, no audit); DenialsOnLedger (read the review_cost event with c.ledger_tail: denied count, denials tool and path, cut to 5); TrunkDenialOneCall (a denied absolute path outside the lane: one call, verdict ok, the path on the event). Run each with -k and confirm red for the right reason, not for a missing test
- 2026-12-03T17:12:16Z step 2 text: In plugin/lib/sampo/auditrun.py add _deterministic(row, lane, p) beside blocking_denials (every blocking denial has a non-empty, uncut path); in run() split refusals into fail-at-once (failed[lens] = _reason(f"refused: {_denied(row, lane, p)} was denied, and it is fixed by the rules, so no retry")) and retry-eligible; build the retry and its budget check only from the eligible ones → In plugin/lib/sampo/auditrun.py add _deterministic(row, lane, p) after blocking_denials (a non-empty blocking list, each entry uncut with every path a non-empty str). Make the run() edit once, in one Edit on the refusals block: a deterministic refusal goes to failed[lens] with the reason refused: <_denied> was denied, and the rules fix that, so no retry; the others keep the one retry, so the retry call and its budget check cover only them. If the Edit hook refuses citing a peer branch (foreman/T-6823) not in HEAD: stop, do not merge it, do not Write; sampo task block T-8634 with the refusal text
- 2026-12-03T17:12:17Z step 3 text: In run() add denied (sum of x.get('denied')) and denials (first 5 tool/path pairs from spent rows) to the review_cost log_event data, then run python3 plugin/tests/run.py test_audit_run test_cost and the criteria; record an --evidence run for each criterion → In the review_cost event at the end of run() add denied (sum of x.get of denied over spent) and denials (the first 5 tool and path pairs of every spent row, harmless ones too, each path redacted and cut to 200 characters); check plugin/lib/sampo/cost.py and test_cost accept the extra keys
- 2026-12-03T17:12:22Z replan: plan cut so it can pass here: the T-6823 peer post had lapsed, the run() edit is one Edit made once, new test classes DeterministicDenial, DenialsOnLedger, TrunkDenialOneCall are created by step 1, existing DeniedLens stubs updated in step 4
- 2026-12-03T17:12:27Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-120
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-8672 [FIX L, blocked, 6 steps] Batch: escapes caught in the lane: class sweeps, scanner registry, drift lints
- T-8635 [FIX M, planned, 5 steps] Every paid child writes a usage row with its USD: builders, fixers, the lead, research,…
- decision 2026-11-28: T-6296 step 4: the context file reaches the reviewer embedded in the prompt (auditrun._embed), the lane by --add-dir; argv unchanged
