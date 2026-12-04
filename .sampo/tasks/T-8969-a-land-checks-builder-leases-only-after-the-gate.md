---
id: T-8969
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-11-30T17:46:16Z
updated: 2026-12-03T21:22:42Z
asked: derived
lane_branch: worktree-wf_c55aabdf-f07-110
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
lane_born: 2026-12-02T08:43:32Z
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-12-02T08:43:36Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8969
resume_model: sonnet
builder: 2026-12-03T06:00:22Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-110
lane_started: 2026-12-03T08:30:54Z
reviewed_tip: af7a64f62978c292de876294ca7d100859862d47
ptier: normal
ptier_why: claimed M; 186 changed lines
accepted_tip: af7a64f62978c292de876294ca7d100859862d47
accepted_at: 1796332962.5
---
# A land parks gated lanes for builder leases taken mid-gate, and a lease-parked lane waits for the next land
## Raw request
> FIX: a land checks builder leases only after the gate; a lane parked for a lease waits for the next land even when the lease ends a minute later. Re-admit lease-parked lanes at each batch of the running land, and run the lease check before the gate so a leased lane never costs a gate run (T-8299 follow-up; 7 accepted lanes stranded a median 10.9 h on 2026-11-30)
## Interpretation
Reading 1 (taken): _merge_in (train.py:1153) runs _lease_clashed (train.py:1137) at every build: the lane's merge (train.py:2978) and the split's subset builds and kept build (train.py:7737, 8259, both p=p). A builder lease taken during a 35-65 min gate (files over 64 KB allow 8-16 lease holders) therefore parks a lane whose gate already ran: 2026-11-30 20:32, 3 of 4 lanes parked after 64.8 min of gate, only one landed. And a lease-parked lane waits for the next land even when the lease ends minutes later (7 lanes stranded a median 10.9 h on 2026-11-30). The fix: judge leases once, at batch admission, against a snapshot of the lease keys; the later builds of that batch use the snapshot; a lease-parked lane is re-tried at each new batch of the running land. Reading 2 (ruled out): refuse new builder leases on the files of an admitted batch: ruled out because it stalls builders for a whole gate on every train.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane merged into a batch before a builder's lease on its symbol was taken is not parked by that lease at the split's subset builds or the kept build; it lands, and an event names the lease it landed over — verify with `python3 plugin/tests/run.py test_train -k LeaseAtAdmission`
- [ ] A lane whose clash exists at admission is still left out before any gate runs (T-3178 kept) and costs no gate run — verify with `python3 plugin/tests/run.py test_train -k LeaseAtAdmission`
- [ ] A lane parked for a lease that ends while the land runs joins the next batch of the same land, not the next land — verify with `python3 plugin/tests/run.py test_train -k LeaseAtAdmission`
## Non-goals
## Approach (options → choice → why)
1) Admission snapshot (chosen): the first build of a batch records the lease keys (file::symbol plus task) that lanes._lease_clashes saw; the split's subset builds and the kept build judge clashes only against that snapshot (lease records hold no start time, so the snapshot is the record); a lane that lands over a newer lease logs an event naming it. Likely outcome: no gate run is voided by a mid-gate lease. Fails if: a person relies on a lease to hold a symbol against an already-admitted lane; T-3178's admission check still holds it for every lane not yet admitted. 2) Re-admit only: before each new batch the land re-reads lanes parked for a lease (stop kind refused/leased) and adds those whose clash is now empty. Likely outcome: a lease-parked lane joins the same land, not the next one. Fails if: a leaseholder renews forever; then the park stays as today and a long gate can still be voided. 3) Do less: keep the per-build check and accept the parks. Likely outcome: 3 of 4 lanes still park after a long gate, as on 2026-11-30. Fails if: the 7 stranded lanes stay stranded and the gate runs are wasted. 4) Use what exists: lanes._lease_clashes, the refused/leased stop kind (T-8705) and the green empty subset (T-9437); no new lease store. Likely outcome: options 1 and 2 built on it add no new store. Fails if: the snapshot record is needed anyway, so it adds nothing beyond 1 and 2. Sibling T-9706 (leases of done tasks or ended sessions) uses the same check; keep both compatible. Choice 1 with 2, built on 4 (75%): it removes the voided gates and the next-land wait while keeping T-3178's pre-gate refusal; the 25% is a lease taken before admission but recorded late, which the snapshot can miss.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, docs/map/files-lib-6.md; past FIXes T-6768, T-6896, T-6950, T-7189, T-7195.
## Execution prompt
## Steps
1. [x] Failing tests in test_train class LeaseAtAdmission on a fixture repo with a fake lease store: a lease added between the first build and a subset build, a lease present at admission, a lease that ends between batches
2. [x] train.py: the admission snapshot threaded from the first build into the split's subset and kept builds (_merge_in's p= callers at 7737 and 8259); the re-admit of lease-parked lanes before each batch; the event line
## Resume here
<!-- auto -->
- 2026-12-02T08:47:15Z step 2/2: train.py: the admission snapshot threaded from the first build into the split's subset and kept builds (_merge_in's p= callers at 7737 and 8259); the re-admit of lease-parked lanes before each batch; the event line
- git: foreman/T-8969; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py, plugin/lib/sampo/train.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission` → ✗ exit 1 · run.py: no test matches test_train with -k LeaseAtAdmission [ran] [world c30dcdb9a4] (2026-12-02T08:43:49Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission` → ✗ exit 1 · run.py: no test matches test_train with -k LeaseAtAdmission [ran] [world c30dcdb9a4] (2026-12-02T08:43:49Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission` → ✗ exit 1 · run.py: no test matches test_train with -k LeaseAtAdmission [ran] [world c30dcdb9a4] (2026-12-02T08:43:49Z)
- (step 1) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission` → ✗ exit 1 · Ran 5 tests in 3.8s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.6 s) / FAILED (1 classes: test_train.LeaseAtAdmission) [ran] [tree bf22ccb89d61] [world c30dcdb9a4] (2026-12-02T08:47:07Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -40` → ✗ exit 1 · Ran 5 tests in 4.1s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.7 s) / FAILED (1 classes: test_train.LeaseAtAdmission) [ran] [tree ae2e223c3575] [world c30dcdb9a4] (2026-12-02T08:48:53Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -40` → ✗ exit 1 · Ran 5 tests in 4.1s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.7 s) / FAILED (1 classes: test_train.LeaseAtAdmission) [ran] [tree ae2e223c3575] [world c30dcdb9a4] (2026-12-02T08:48:53Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -40` → ✗ exit 1 · Ran 5 tests in 4.1s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.7 s) / FAILED (1 classes: test_train.LeaseAtAdmission) [ran] [tree ae2e223c3575] [world c30dcdb9a4] (2026-12-02T08:48:53Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -30` → exit 0 · Ran 5 tests in 2.9s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.6 s) / OK [ran] [tree 6dc53c571cb7] [world c30dcdb9a4] (2026-12-02T08:49:02Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -30` → exit 0 · Ran 5 tests in 2.9s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.6 s) / OK [ran] [tree 6dc53c571cb7] [world c30dcdb9a4] (2026-12-02T08:49:02Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -30` → exit 0 · Ran 5 tests in 2.9s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.6 s) / OK [ran] [tree 6dc53c571cb7] [world c30dcdb9a4] (2026-12-02T08:49:02Z)
- (step 2) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -30` → exit 0 · Ran 5 tests in 2.9s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.6 s) / OK [ran] [tree 6dc53c571cb7] [world c30dcdb9a4] (2026-12-02T08:49:02Z)
- (step 1) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission` → exit 0 · Ran 5 tests in 5.4s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.6 s) / OK [ran] [tree ea77c993d52d] [world c30dcdb9a4] (2026-12-02T09:44:53Z)
- (step 2) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission` → exit 0 · Ran 5 tests in 8.1s (1 jobs, 14 at a time; slowest: LeaseAtAdmission 1s; cpu 1.5 s; waited 5 s of 8 s wall for a slot (66%), 5 s summed over jobs) / OK [ran] [tree ea77c993d52d] [world c30dcdb9a4] (2026-12-02T09:45:03Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission` → ✗ exit 1 · run.py: no test matches test_train with -k LeaseAtAdmission [ran] [world c30dcdb9a4] (2026-12-03T05:59:53Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission` → ✗ exit 1 · run.py: no test matches test_train with -k LeaseAtAdmission [ran] [world c30dcdb9a4] (2026-12-03T05:59:53Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k LeaseAtAdmission` → ✗ exit 1 · run.py: no test matches test_train with -k LeaseAtAdmission [ran] [world c30dcdb9a4] (2026-12-03T05:59:53Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-110 && nice -n 15 python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -30` → exit 0 · Ran 5 tests in 9.9s (1 jobs, 16 at a time; slowest: LeaseAtAdmission 1s; cpu 6.5 s) / OK [ran] [tree ada9235c73e9] [world c30dcdb9a4] (2026-12-03T14:24:22Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-110 && nice -n 15 python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -30` → exit 0 · Ran 5 tests in 9.9s (1 jobs, 16 at a time; slowest: LeaseAtAdmission 1s; cpu 6.5 s) / OK [ran] [tree ada9235c73e9] [world c30dcdb9a4] (2026-12-03T14:24:22Z)
- (ac 3) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-110 && nice -n 15 python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -30` → exit 0 · Ran 5 tests in 9.9s (1 jobs, 16 at a time; slowest: LeaseAtAdmission 1s; cpu 6.5 s) / OK [ran] [tree ada9235c73e9] [world c30dcdb9a4] (2026-12-03T14:24:22Z)
- (audit intent) `builder self-review at tip af7a64f629; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_train -k LeaseAtAdmission: 5 tests OK; admission snapshot threaded from first build to subset/kept builds, lease-back re-admit per batch, event names the lease; the three criteria map to its tests [tree ada9235c73e9] (2026-12-03T14:24:37Z)
- (audit adversary) `builder self-review at tip af7a64f629; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read train.py diff as adversary: no guard/secret/exec code touched; lease check only relaxed for lanes already admitted at the first build (T-3178 admission check kept); no injection surface [tree ada9235c73e9] (2026-12-03T14:24:37Z)
- (audit edge) `builder self-review at tip af7a64f629; lead check: trunk merged, criteria and repo-shape re-run in the lane` → 5 LeaseAtAdmission tests OK: lease at admission, lease after admission, lease ending between batches; vanished lane leaves wait set [tree ada9235c73e9] (2026-12-03T14:24:38Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-110 && nice -n 15 python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -15` → exit 0 · Ran 5 tests in 5.1s (1 jobs, 16 at a time; slowest: LeaseAtAdmission 1s; cpu 1.6 s) / OK [ran] [tree ada9235c73e9] [world c30dcdb9a4] (2026-12-03T21:00:33Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-110 && nice -n 15 python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -15` → exit 0 · Ran 5 tests in 5.1s (1 jobs, 16 at a time; slowest: LeaseAtAdmission 1s; cpu 1.6 s) / OK [ran] [tree ada9235c73e9] [world c30dcdb9a4] (2026-12-03T21:00:33Z)
- (ac 3) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-110 && nice -n 15 python3 plugin/tests/run.py test_train -k LeaseAtAdmission 2>&1 | tail -15` → exit 0 · Ran 5 tests in 5.1s (1 jobs, 16 at a time; slowest: LeaseAtAdmission 1s; cpu 1.6 s) / OK [ran] [tree ada9235c73e9] [world c30dcdb9a4] (2026-12-03T21:00:33Z)
- (audit intent) `builder self-review at tip af7a64f62978; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_train -k LeaseAtAdmission 5 tests OK; test_docs test_left_out test_fast_equiv 205 tests OK; diff matches the 3 criteria (admission snapshot, left out before gate, lease-parked lane rejoins the land's queue) [tree ada9235c73e9] (2026-12-03T21:22:34Z)
- (audit adversary) `builder self-review at tip af7a64f62978; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read train.py diff: not guard/auth code; lease ends only relax a park for lanes already judged clean at admission, and lease_back re-judges with the admission test and only re-queues open lanes; no secret, exec or injection surface; no secfindings section [tree ada9235c73e9] (2026-12-03T21:22:34Z)
- (audit edge) `builder self-review at tip af7a64f62978; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: lane with no changed files still judged (clashes empty, admitted); lane gone/closed leaves lease_wait; lane still leased stays parked; LeaseAtAdmission 5 OK [tree ada9235c73e9] (2026-12-03T21:22:34Z)
## Log
- 2026-11-30T17:46:16Z created
- 2026-12-02T02:55:28Z planned from capture
- 2026-12-02T02:55:32Z set priority=urgent
- 2026-12-02T08:43:32Z lane: ~/.claude/foreman.lanes/T-8969 on foreman/T-8969
- 2026-12-02T08:43:36Z focused
- 2026-12-02T08:43:36Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-12-02T08:43:58Z focused
- 2026-12-02T08:44:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8969.builder.md
- 2026-12-03T04:39:47Z blocked: T-8969 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T09:41:41Z (?); attempt 2 at 2026-12-02T17:15:26Z (?)
- 2026-12-03T05:58:13Z lane removed: ~/.claude/foreman.lanes/T-8969 (branch foreman/T-8969 kept: not merged)
- 2026-12-03T05:58:36Z unblocked
- 2026-12-03T06:00:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8969.builder.md
- 2026-12-03T08:28:46Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-110: its start point is now this checkout's (was 4ced5e57a); work done in the other is not in this diff
- 2026-12-03T08:28:46Z focused
- 2026-12-03T08:29:59Z focused
- 2026-12-03T08:30:24Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-12-01: A lease park is stamped leased (no stop cause), not refused: the T-8705 test in test_lanes now expects leased
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/train.py, plugin/tests/test_train.py; re-ground the plan against them before editing
