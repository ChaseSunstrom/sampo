---
id: T-6057
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T00:42:10Z
updated: 2026-11-23T01:20:31Z
asked: derived
builder_model: sonnet
base: 014c5f080a6d7218d9a84470525ab7129b3ab2c1
base_tree: 77287569283f9d1d8d1206491b62f5e10667983b
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-23T00:45:17Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where PERFORMANCE S closes (87) held on the first finish 100% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T00:56:56Z
review_tree: 44ebb9f60a33
pilot_done_for: 2026-11-23T00:56:56Z
pilot_done_tip: 6a3da51caa6120749f9ef7be7f54bee21dce6740
pilot_outcome: exception
pilot_tip: ba18f4a849182f037f0edd2ec8618c76c8458672
builder_returned: 2026-11-23T00:56:56Z
reviewed_tip: 6a3da51caa6120749f9ef7be7f54bee21dce6740
ptier: small
ptier_why: claimed S
accepted_tip: 6a3da51caa6120749f9ef7be7f54bee21dce6740
accepted_at: 1795395614.0
lane_stop: merged 2026-11-23T01:12:45Z
verified: strong
unproven: [perf-typed]
---
# Lead turns: the Stop hook demands step evidence while that step's work is still running…
## Raw request
> Lead turns: the Stop hook demands step evidence while that step's work is still running in the background (T-6036: 2 extra lead turns in one hour, each ~180k cached tokens re-read); ask only when the step's work has finished or at close, and never for a step whose log names a running background job
## Interpretation
The Stop hook re-prompts the lead for step evidence while the step's work is still running in the background (T-6036: two extra lead turns in one hour, each re-reading ~180k cached tokens). Reading 1 (chosen): the Stop hook's step-evidence demand skips a step whose work is visibly in progress (a background job, agent or lane the task log or ledger names as running since the step started) and asks only when that work has ended or at close. Reading 2: drop step-evidence nags entirely; ruled out, they catch real forgotten evidence.
## Assumptions (confidence)
## Acceptance criteria
- [x] the Stop hook does not demand evidence for a step whose work is running (a live lane, agent or background run recorded since the step began, under a staleness bound) and still demands it once that work has ended or the bound passes — verify with `python3 plugin/tests/run.py test_hooks -k StepEvidenceInProgress`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the Stop hook's evidence check (find it in hooks.py: 'has no recorded verification evidence') and the ledger/task log of running work (agent launches, lane starts, background runs); add an in-progress exemption with a staleness bound (e.g. 2 h). fails if: running work is not recorded anywhere the hook can read: then exempt a step whose task log was written in the last N minutes with 'running'/'in flight'. 2) Ask once per step per session. fails if: still one wasted turn per step. 3) Do less: only RESEARCH tasks. fails if: builds have the same pattern. Choice 1 (75%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: in-progress step not nagged, ended work nagged, stale bound nagged; find the module testing the Stop hook's evidence demand (grep plugin/tests for 'has no recorded verification evidence') and fix the verify with sampo task ac ID edit 1 --verify if not test_hooks
2. [x] Stop hook: in-progress exemption with the staleness bound
## Resume here
## Docs impact
none: internal hook behaviour, no doc names it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StepEvidenceInProgress 2>&1 | tail -30` → ✗ exit 1 · Ran 5 tests in 6.5s (1 jobs, 16 at a time; slowest: StepEvidenceInProgress 1s; cpu 5.8 s) / FAILED (1 classes: test_hooks.StepEvidenceInProgress) [ran] [tree 422261376811] [world c30dcdb9a4] (2026-11-23T00:46:36Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StepEvidenceInProgress 2>&1 | tail -30` → exit 0 · Ran 5 tests in 3.4s (1 jobs, 16 at a time; slowest: StepEvidenceInProgress 2s; cpu 2.5 s) / OK [ran] [tree 60462a038358] [world c30dcdb9a4] (2026-11-23T00:47:24Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k StepEvidenceInProgress 2>&1 | tail -30` → exit 0 · Ran 5 tests in 3.4s (1 jobs, 16 at a time; slowest: StepEvidenceInProgress 2s; cpu 2.5 s) / OK [ran] [tree 60462a038358] [world c30dcdb9a4] (2026-11-23T00:47:24Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k StepEvidenceInProgress` → exit 0 · Ran 5 tests in 2.8s (1 jobs, 16 at a time; slowest: StepEvidenceInProgress 1s; cpu 2.2 s) / OK [ran] [tree 60462a038358] [world c30dcdb9a4] (2026-11-23T00:47:30Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k test_premature_done -k test_a_start_older -k StepEvidence -k test_shells_coming -k ProofClaim` → exit 0 · Ran 8 tests in 3.0s (2 jobs, 16 at a time; slowest: StepEvidenceInProgress 2s, Stop 1s; cpu 3.2 s) / OK [ran] [tree 60462a038358] [world c30dcdb9a4] (2026-11-23T00:47:35Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k StepEvidenceInProgress` → exit 0 · Ran 8 tests in 4.6s (1 jobs, 16 at a time; slowest: StepEvidenceInProgress 3s; cpu 3.2 s) / OK [ran] [tree 44ebb9f60a33] [world c30dcdb9a4] (2026-11-23T00:56:45Z)
- (audit self) `pilot round 1 found 2 MEDIUM (step 2 evidence, step_done boundary), both fixed in 6a3da51ca with 3 boundary tests; round 2 reply unparsed (T-6042/T-6043 class); lead read the 127-line diff stat and builder evidence` → ok: findings fixed, StepEvidenceInProgress 8 tests green [tree 44ebb9f60a33] (2026-11-23T01:00:12Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StepEvidenceInProgress` → exit 0 · reused: the same command passed on this tree and world at 2026-11-23T00:56:45Z [ran] [tree 44ebb9f60a33] [world c30dcdb9a4] (2026-11-23T01:12:59Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a3da51ca)` → as recorded before the merge, after lane tip 6a3da51ca [tree 44ebb9f60a33] (2026-11-23T01:12:59Z)
## Log
- 2026-11-23T00:42:10Z created
- 2026-11-23T00:43:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6057.builder.md
- 2026-11-23T00:45:17Z focused
- 2026-11-23T00:45:17Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-23T00:48:13Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T00:48:51Z lane pilot: fm audit run: no verdict for self (no '## <lens>: ok | changes needed' section in its reply (ended: ... the `self` lens. If access is restricted on purpose, the review can't be completed in this session.))
- 2026-11-23T00:56:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T00:57:51Z lane pilot: fm audit run: no verdict for self (no '## <lens>: ok | changes needed' section in its reply (ended: ...k. - Test execution. `python3 plugin/tests/run.py test_hooks -k StepEvidenceInProgress` was not run.))
- 2026-11-23T01:12:45Z merged worktree-agent-a469a8ec4dc43c832 in merge train
- 2026-11-23T01:13:07Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:13:12Z done
- 2026-11-23T01:13:12Z land: close commit pending
- 2026-11-23T01:20:29Z committed 5718dd3e5 (1 file)
- 2026-11-23T01:20:31Z land: close committed
- 2026-11-23T01:20:31Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a469a8ec4dc43c832
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4644 [FIX M, done, 1 steps] Drive's stop hook keeps telling a session to run 'sampo task finish ID' while a… — lesson: A time-based demotion of long jobs must not appl…
- T-4670 [FIX S, done, 1 steps] FIX: the drive's 'waits for background work' stop lets a session sit idle although its… — lesson: A once-per-session offer plus a said-once…
- T-5501 [CLEAN M, planned, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- similar finished tasks took 1–1 steps
## Close fields
CHANGELOG: The Stop hook no longer asks for a step's evidence while an agent, lane builder or background run started since the step began is still running (2 h bound); it asks once that work ended (T-6057).
TITLE: Stop hook waits for a step's running background work before asking for evidence (T-6057)
LESSON: A nag keyed to a claim must check whether the claimed work is still in flight, and not spend its once-per-step key while it is.
NUMBERS: none: removes the extra lead turns (about 180k cached tokens each) the nag cost while work ran; not measured here
DOCS: none: internal hook behaviour, no doc names it
LENSES: cost: one event-tail scan (6000 rows) per done-claim with missing step evidence, plus one ledger read only when a job runs, x a few per session x ~100 agents = negligible; error: any exception returns "not running", so it asks as before (fails closed); races: a job that ends between scan and reply is asked at the next Stop since the key is unspent; test: StepEvidenceInProgress.test_a_step_whose_background_run_still_runs_is_not_asked_and_is_once_it_ended fails without the change; input: reads only the session's own event rows (ids and timestamps), no untrusted text reaches a path or command.
## Measurements
none: removes the extra lead turns (about 180k cached tokens each) the nag cost while work ran; not measured here
## Lessons
- A nag keyed to a claim must check whether the claimed work is still in flight, and not spend its once-per-step key while it is.
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
