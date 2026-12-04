---
id: T-3713
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T19:59:27Z
updated: 2026-11-08T23:57:29Z
builder_model: haiku
base: ef69471faef8b3bf178ccd18af41cc54631eceb5
base_tree: b94d5940999818f47e5c17b28a8734a5a49c46ae
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T18:35:04Z
plan0_scope: []
builder_returned: 2026-11-08T18:48:07Z
lane_stop: merged 2026-11-08T22:21:38Z
lane_verified: 0d35bd8e07a0765aae7f0cd928bee089b81725a6
verified: strong
unproven: [meaning, ui-unshot]
---
# Ward: a sampo verb that only records (task log, capture, note, …) no longer makes a later cd 'may fail', so a scratch edit after it isn't read as an edit in the project
## Raw request
> Ward: a sampo verb that only records (task log, capture, note, …) no longer makes a later cd 'may fail', so a scratch edit after it isn't read as an edit in the project

Also asked (T-3716, done here):
> Ward: an f-string format spec ({dt:.0f}) in python heredoc code is no longer read as a write to a file named .0f
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] cd /repo && sampo task log T-1 steer | tail -1 NEWLINE cd SCRATCH && true; sed -i s/a/b/ x.conf passes with no brief, and the same after a folder-removing command (mv d e) still resolves both folders — verify with `python3 plugin/tests/run.py test_guard`
- [x] a brief refusal whose target only exists because a cd may have failed names that cd and says to chain it with && — verify with `python3 plugin/tests/run.py test_guard`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in test_guard for both criteria
2. [x] _keeps_folders: Sampo's own record-only verbs (a short allowlist: task log/new/set/evidence/show, capture, note, decide, checkpoint, focus, next, status, which, find, outline, queue, inbox) keep folders; every other verb still counts as one that may remove a folder
3. [x] the brief refusal names the cd that may fail and says to chain it with &&
## Resume here
## Docs impact
none: the refusal text is self-documenting
## Verification evidence
- (audit self) `read fmguard.py diff: check_bash tracks failcd (the last cd that can fail, not certain, resolvable) and suffixes brief findings' detail with '(the cd to X may have failed)'; _hint turns the suffix into the && advice; the CHANGELOG special case strips the suffix first; test_guard 182 OK per builder plus FocusHint and mv-after-task-log tests` → no issues [tree cb28e2a65a79] (2026-11-08T18:46:39Z)
- (audit adversary) `tried: does the suffix change what is blocked or allowed? brief is NOT_AUTHORIZABLE, so no grant matches its detail; the only detail readers for brief are _hint and the CHANGELOG check (stripped); the lane '.' filter reads the target not the detail; a crafted cd target is shlex-quoted into message text only` → held: message-only change, fails closed; nothing new is allowed [tree cb28e2a65a79] (2026-11-08T18:46:39Z)
- (step 1) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 396 tests in 218.9s (118 jobs, 16 at a time; slowest: GuardAgainstBash 21s, Mutation 21s, Latency 7s; cpu 84.4 s); 3 more green in the cache / OK [ran] [tree cb28e2a65a79] [world 3c28630d6b] (2026-11-08T18:48:03Z)
- `python3 plugin/tests/run.py test_guard.KnownVars.test_a_sampo_verb_that_only_records_keeps_a_later_cd_certain test_guard.FocusHint.test_brief_refusal_names_the_cd_that_may_have_failed` → ✗ exit 1 · Ran 2 tests in 20.6s (2 jobs, 16 at a time; slowest: FocusHint 0s, KnownVars 0s; cpu 4.2 s) / FAILED (1 classes: test_guard.FocusHint) (start tree + this task's tests) [ran] [tree cb28e2a65a79] [world 3c28630d6b] (2026-11-08T22:30:19Z)
- `python3 plugin/tests/run.py test_guard.KnownVars.test_a_sampo_verb_that_only_records_keeps_a_later_cd_certain test_guard.FocusHint.test_brief_refusal_names_the_cd_that_may_have_failed` → exit 0 · Ran 2 tests in 84.4s (2 jobs, 16 at a time; slowest: FocusHint 0s, KnownVars 0s; cpu 2.1 s) / OK [ran] [tree cb28e2a65a79] [world 3c28630d6b] (2026-11-08T22:30:19Z)
- (ac 1) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 95 tests in 15.4s (21 jobs, 4 at a time; slowest: Mutation 12s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 3s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_c [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:52:01Z)
- (ac 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 95 tests in 15.4s (21 jobs, 4 at a time; slowest: Mutation 12s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 3s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_c [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:52:01Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 95 tests in 15.4s (21 jobs, 4 at a time; slowest: Mutation 12s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 3s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_c [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:52:01Z)
- (step 3) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 95 tests in 15.4s (21 jobs, 4 at a time; slowest: Mutation 12s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 3s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_c [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:52:01Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e60eaaee5)` → as recorded before the merge, after lane tip e60eaaee5 [tree d35440978ebc] (2026-11-08T23:52:01Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e60eaaee5)` → as recorded before the merge, after lane tip e60eaaee5 [tree d35440978ebc] (2026-11-08T23:52:01Z)
## Log
- 2026-11-07T19:59:27Z created
- 2026-11-08T18:34:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3713.builder.md
- 2026-11-08T18:35:04Z focused
- 2026-11-08T18:35:04Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T18:45:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T20:14:40Z merged worktree-agent-ae15de369fcf1712d in merge train
- 2026-11-08T22:07:17Z includes T-3716: Ward: an f-string format spec ({dt:.0f}) in python heredoc code is no longer read as a write to a file named .0f
- 2026-11-08T22:21:38Z merged worktree-agent-ae15de369fcf1712d in merge train
- 2026-11-08T22:21:47Z land: close refused: T-3713 not finished, nothing ran:; no red→green proof: sampo task prove T-3713 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3713 --run "<test cmd>", both times), or say why there is none (sampo task set T-3713 --section "Regression test" --text "none: <why>"); its lane is kept @ 52182c3144d7 e60eaaee5
- 2026-11-08T22:35:15Z verified: the full suite is green on fc2569741, which contains 0d35bd8e0
- 2026-11-08T23:57:24Z done
- 2026-11-08T23:57:27Z committed c713a5ae8 (1 file)
- 2026-11-08T23:57:29Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae15de369fcf1712d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3803 [FIX S, done, 1 steps] Ward: a value spelled like a variable's name (tier=S) no longer makes $S unknown, so a scratch write through it isn't refused as a project …
- T-3704 [FIX M, active, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override…
- T-2768 [CLEAN M, done, 3 steps] The skills, commands and output style say Sampo (T-2742 step 5b): every prose Foreman in plugin/skills, plugin/commands and plugin/output…
- decision 2026-11-03: [costly] [cites: user steer: read SAMPO.md (protected core queued for the user; nothing a user has may break)] The rename's guard step comes first: …
## Close fields
CHANGELOG: Ward: a brief refusal whose write target is in the project only because a cd may have failed now names that cd and says to chain it with && (T-3713)
TITLE: Ward: a brief refusal names the cd that may have failed (T-3713)
LESSON: Check what the base commit already ships before building: half of this task was done under an earlier commit.
NUMBERS: none: a guard message change
DOCS: none: the refusal text is self-documenting
## Measurements
none: a guard message change
## Lessons
- Check what the base commit already ships before building: half of this task was done under an earlier commit.
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- MASTER.md
- docs/map/ops-1.md
- docs/map/ops-2.md
- plugin/agents/fm-builder.md
- plugin/lib/sampo/claims.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/infra.py
- plugin/lib/sampo/kalevala.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/mandate.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/repeats.py
- plugin/tests/test_docs.py
- plugin/tests/test_doctor.py
- plugin/tests/test_drift_fleet.py
- plugin/tests/test_genesis.py
- plugin/tests/test_kalevala_fleet.py
- plugin/tests/test_lanes.py
- plugin/tests/test_live.py
- plugin/tests/test_outcome_probes.py
- plugin/tests/test_prove.py
- plugin/tests/test_repeats.py
- plugin/tests/test_ship.py
- plugin/tests/test_site.py
- plugin/tests/test_site_build.py
