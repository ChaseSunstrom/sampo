---
id: T-6759
type: FIX
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/selfaware.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_autonomy_user.py, plugin/tests/test_selfgate.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:02Z
updated: 2026-12-03T17:10:46Z
asked: derived
batch: [T-4569, T-4678, T-5571, T-5573, T-5580]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_autonomy_user.py -q, python3 -m pytest plugin/tests/test_selfgate.py -q]
base: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
base_tree: d274528be06d552b0573a4c4060aed61664df888
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T14:51:47Z
plan0_scope: [plugin/lib/sampo/selfaware.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_autonomy_user.py, plugin/tests/test_selfgate.py]
builder_model: haiku
lane: ~/.claude/foreman.lanes/T-6759
lane_branch: foreman/T-6759
lane_started: 2026-11-30T07:11:48Z
paused_tree: d274528be06d552b0573a4c4060aed61664df888
run_kept: ~/.claude/foreman.lanes/T-6759
parked_tip: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
---
# Batch: Reading MOONSHOT.md (K-3CF047, said 2x); Autonomy and continuous progress (K-38E…; Self-fix T-2438 didn't hold: …
## Raw request
> T-4569: Reading MOONSHOT.md (K-3CF047, said 2x)
> CONTEXT: K-3CF047 reported again on 2026-11-03T00:49:22Z: said again after its linked task closed; the earlier cause was wrong or incomplete; the close was 2026-11-02T19:16:28Z
> T-4678: Autonomy and continuous progress (K-38EA74, said 2x)
> CONTEXT: K-38EA74 reported again on 2026-11-03T14:21:37Z: said again after its linked task closed; the earlier cause was wrong or incomplete; the close was 2026-11-03T04:47:21Z
> T-5571: Self-fix T-2438 didn't hold: its trigger ci fired again
> (the key was seen 1 times in the 30 days before the fix and 40 times in the 14 days after it landed; to revert locally: git log --grep T-2438 names its commit, git revert it; or fix the cause again)
> T-5573: Self-fix T-2446 didn't hold: its trigger ci-red fired again
> (the key was seen 1 times in the 30 days before the fix and 67 times in the 14 days after it landed; to revert locally: git log --grep T-2446 names its commit, git revert it; or fix the cause again)
> T-5580: Self-fix T-3220 didn't hold: its trigger ci-red fired again
> (the key was seen 13 times in the 30 days before the fix and 71 times in the 14 days after it landed; to revert locally: git log --grep T-3220 names its commit, git revert it; or fix the cause again)
## Interpretation
Reading 1: do T-4569, T-4678, T-5571, T-5573, T-5580 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6759. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4569: Reading MOONSHOT.md (K-3CF047, said 2x) works — verify with `python3 plugin/tests/run.py test_moonshot_reading`
- [ ] T-4678: Autonomy and continuous progress (K-38EA74, said 2x) works — verify with `python3 plugin/tests/run.py test_autonomy_progress`
- [ ] T-5571: Self-fix T-2438 didn't hold: its trigger ci fired again works — verify with `python3 plugin/tests/run.py test_self_fix_T2438`
- [ ] T-5573: Self-fix T-2446 didn't hold: its trigger ci-red fired again works — verify with `python3 plugin/tests/run.py test_self_fix_T2446`
- [ ] T-5580: Self-fix T-3220 didn't hold: its trigger ci-red fired again works — verify with `python3 plugin/tests/run.py test_self_fix_T3220`
## Non-goals
## Approach (options → choice → why)
1. use what exists: open SAMPO.md and the sampo smoke and sampo shot output first, record what the user sees, then fix the cause those show; likely outcome: the stale text or the wrong doc is found and corrected. 2. do less: fix only the five named items' text in SAMPO.md and skip the self-fix reverts; fails if: the self-fixes T-2438, T-2446 and T-3220 keep firing because their cause is still in code. 3. do more: revert the three self-fix commits by hash and rewrite the autonomy and reading docs together; fails if: a revert breaks tests that depend on those commits. Choice 1 (75%): the real surface shows the cause before any edit, which the brief requires, and the reverts are only needed if the cause is in those commits. The test names are placeholders to confirm against plugin/tests.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/tests/test_targets.py, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, plugin/tests/test_misses_catches.py; past FIXes T-7148.
## Execution prompt
## Steps
1. [x] T-4569: Look at the real surface first (K-3CF047): open the real thing the user looks at (SAMPO.md) and record what you see (sampo smoke, sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything
2. [x] T-4678: Autonomy and continuous progress (K-38EA74, said 2x)
3. [x] T-5571: Self-fix T-2438 didn't hold: its trigger ci fired again
4. [ ] T-5573: Self-fix T-2446 didn't hold: its trigger ci-red fired again  <- CURRENT
5. [ ] T-5580: Self-fix T-3220 didn't hold: its trigger ci-red fired again
## Resume here
## Docs impact
## Verification evidence
- (step 1) `head -4 SAMPO.md; grep -n 'Part C is exam data' MOONSHOT.md` → exit 0 · 2. Do the rename. / 1:steer: two standing additions, recorded with fm decide, each with its automatic check. Part C is exam data only: its rules are already in force, so don't apply them again or file tasks for them. [ran] [tree c209ea2448c9] [world c30dcdb9a4] [rewound] (2026-11-28T14:53:00Z)
- (step 1) `head -4 SAMPO.md; grep -n 'Part C is exam data' MOONSHOT.md` → exit 0 · 2. Do the rename. / 1:steer: two standing additions, recorded with fm decide, each with its automatic check. Part C is exam data only: its rules are already in force, so don't apply them again or file tasks for them. [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:13:36Z)
- (step 2) `uv run --no-project --python /usr/bin/python3 --with pytest -- python -m pytest plugin/tests/test_autonomy_user.py -q` → exit 0 · ...............                                                          [100%] / 15 passed in 5.88s [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:13:43Z)
- (step 3) `uv run --no-project --python /usr/bin/python3 --with pytest -- python -m pytest plugin/tests/test_selfgate.py -q` → exit 0 · ........                                                                 [100%] / 72 passed, 8 subtests passed in 1.46s [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:13:45Z)
## Log
- 2026-11-26T01:51:02Z created
- 2026-11-28T12:40:58Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T12:41:16Z planning pass: scope plugin/lib/sampo/selfaware.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_autonomy_user.py, plugin/tests/test_selfgate.py
- 2026-11-28T14:51:46Z lane: ~/.claude/foreman.lanes/T-6759 on foreman/T-6759
- 2026-11-28T14:51:47Z focused
- 2026-11-28T14:51:47Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T14:51:57Z focused
- 2026-11-28T14:53:27Z blocked: Not finishable as briefed: (1) the five criteria verify with plugin/tests/run.py names test_moonshot_reading, test_autonomy_progress, test_self_fix_T2438/T2446/T3220; none exist, so a pass would mean inventing tests that pass by construction; (2) step 1 found the real surface (SAMPO.md is the rename steer; MOONSHOT.md part C says its steers are already in force and must not be filed again) but no code path is shown to re-file K-3CF047 or K-38EA74 (no ledger rows; sampo why finds no commits); (3) the self-fix triggers (ci, ci-red: foresight.py:179, ci.py:260) fire on historical red CI, and GitHub main CI is green (pages, 2026-11-28); no reproduction exists. Needs: the raw user messages behind K-3CF047/K-38EA74 and a decision on whether the batch's self-fix criteria should be re-scoped.
- 2026-11-28T14:53:41Z lane removed: ~/.claude/foreman.lanes/T-6759
- 2026-11-30T04:00:28Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-11-30T07:11:42Z lane: ~/.claude/foreman.lanes/T-6759 on foreman/T-6759
- 2026-11-30T07:11:43Z focused
- 2026-11-30T07:11:52Z rewind: the working files (tree d274528be06d) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-30T07:13:56Z blocked: Not finishable as briefed. (1) Criteria 1-5 verify with plugin/tests/run.py names (test_moonshot_reading, test_autonomy_progress, test_self_fix_T2438/T2446/T3220) that do not exist; a pass would mean inventing tests that pass by construction. (2) K-3CF047 ('read SAMPO.md', 2026-11-03) and K-38EA74 ('stop asking me questions', 2026-11-03) are instruction-following concerns; step 1 found SAMPO.md's top is the RENAME steer and MOONSHOT.md part C is exam data. No code path in scope turns them into a testable proof; a surface proof needs the user's check. (3) The three self-fixes (T-2438 postgres, T-2446 release-proof skips, T-3220 moons embedder) are not the ones keeping CI red: main's tests workflow (run 46364405147) fails in test_tidy, test_anergy and test_lanepilot_fix, outside this scope; captured as T-8699 (urgent). Scope tests pass: test_autonomy_user 15 passed, test_selfgate 72 passed (pytest via uv, python3 has no pytest). Decision (default, full autonomy): block rather than fake the criteria; the user should rewrite the criteria or confirm the concerns' proof.
- 2026-12-03T17:10:28Z unblocked: re-planned: criteria rewritten to real test classes
- 2026-12-03T17:10:46Z blocked: needs replan: plan refused (started brief). Plan at ~/.cache/claude-ops/night/plans/replan-T-6759.json: key the CI trial by failure cause in ci.py
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6811 [FIX M, planned, 8 steps] Batch: Self-fix T-2439 didn't hold: its trigge…; Self-fix T-2492 didn't hold: its trigge…; Self-fix T-2508 didn't hold:…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_selfcheck.py, plugin/tests/test_selfgate.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/selfgate.py, plugin/tests/test_selfgate.py; re-ground the plan against them before editing
