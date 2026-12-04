---
id: T-5875
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T15:51:00Z
updated: 2026-11-22T16:40:05Z
asked: derived
builder_model: sonnet
base: c364c771f27badc4143669b6f83408f9cc1fead5
base_tree: ba3dc8059e0bfe788df992d07a596d08a4c52a2d
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T15:51:30Z
plan0_scope: []
pilot_for: 2026-11-22T16:16:52Z
review_tree: c6da2cc423e2
builder_returned: 2026-11-22T16:16:52Z
reviewed_tip: 29ab21278c7a3e0a4821771b333f22bd1d0173ec
ptier: small
ptier_why: claimed S
accepted_at: 1795364414.3
lane_stop: merged 2026-11-22T16:38:11Z
verified: strong
unproven: [docs, perf-typed]
---
# PreToolUse guard context (state stage) averages 1.4 s in 443 slow hooks since 20:07; total 2.5 s mean, 95 over 3 s
## Raw request
> PreToolUse guard context (state stage) averages 1.4 s in 443 slow hooks since 20:07; total 2.5 s mean, 95 over 3 s
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the state stage (_guard_ctx in hooks._guard_decision) costs under 200 ms on this repo at idle, measured by a repeatable bench, and the slow-hook line still names it — verify with `python3 plugin/tests/run.py test_hooks -k GuardCtxCost`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] measure: python3 -X importtime / cProfile one PreToolUse payload (a Bash ls) through hooks.main with this repo's state; write the top 10 cumulative in the task log
2. [x] cache or narrow what _guard_ctx loads (briefs, lanes, grants) by mtime key, or defer it to the findings that need it; keep every refusal identical (test_fmguard, test_hooks green)
3. [x] a test pins the stage cost budget with a synthetic state of 6,000 briefs
## Resume here
<!-- auto -->
- 2026-11-22T15:57:34Z step 2/3: cache or narrow what _guard_ctx loads (briefs, lanes, grants) by mtime key, or defer it to the findings that need it; keep every refusal identical (test_fmguard, test_hooks green)
- git: worktree-agent-ac78a1f33eeecebb8; 2 uncommitted: plugin/lib/sampo/core.py, plugin/tests/test_hooks.py
- touched since last checkpoint: .fm-scratch/prof.py, .fm-scratch/payload.json, .fm-scratch/runhook.sh, .fm-scratch/prof2.py, .fm-scratch/prof3.py, .fm-scratch/prof4.py, plugin/lib/sampo/core.py, plugin/tests/test_hooks.py
## Docs impact
docs/map/files-1.md (briefs-*.json cache row now lists briefs-active.json)
## Verification evidence
- (step 1) `python3 .fm-scratch/prof3.py` → exit 0 · project_root_for   median     0.0  p90     0.0  max     1.0 ms / whole_ctx          median    29.8  p90    41.9  max    86.9 ms [ran] [tree 7f89d805590e] [world c30dcdb9a4] (2026-11-22T15:54:45Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k GuardCtxCost --deadline 300` → exit 0 · Ran 10 tests in 4.4s (1 jobs, 16 at a time; slowest: GuardCtxCost 3s; cpu 2.8 s) / OK [ran] [tree c6da2cc423e2] [world c30dcdb9a4] (2026-11-22T16:01:52Z)
- (step 3) `python3 plugin/tests/run.py test_core -k BriefIndex` → exit 0 · Ran 12 tests in 4.4s (1 jobs, 16 at a time; slowest: BriefIndex 3s; cpu 3.0 s) / OK [ran] [tree c6da2cc423e2] [world c30dcdb9a4] (2026-11-22T16:01:58Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k GuardCtxCost` → exit 0 · Ran 10 tests in 5.1s (1 jobs, 16 at a time; slowest: GuardCtxCost 3s; cpu 2.8 s) / OK [ran] [tree c6da2cc423e2] [world c30dcdb9a4] (2026-11-22T16:02:07Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k GuardCtxCost --deadline 300` → exit 0 · Ran 11 tests in 3.5s (1 jobs, 16 at a time; slowest: GuardCtxCost 2s; cpu 2.8 s) / OK [ran] [tree 092fd609ef2d] [world c30dcdb9a4] (2026-11-22T16:16:32Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k GuardCtxCost` → exit 0 · Ran 11 tests in 3.7s (1 jobs, 16 at a time; slowest: GuardCtxCost 2s; cpu 2.9 s) / OK [ran] [tree 092fd609ef2d] [world c30dcdb9a4] (2026-11-22T16:16:37Z)
- (audit intent) `builder ran test_hooks test_guard test_guard_cases test_guard_state_key test_guard_latency test_guard_cpu test_guard_sampo test_guard_git test_lane_guard_agent together (1296 OK) after merging foreman/build; GuardCtxCost 11 OK; test_core -k Brief 31 OK` → pass: the guard state stage reads briefs-active.json for unchanged active briefs instead of opening every brief [tree 092fd609ef2d] (2026-11-22T16:20:12Z)
- (audit adversary) `round-1 reviewer found the status-comment and young-brief stale-entry holes` → pass: round 2 parses a trailing # comment like _parse_value and indexes only files already over 2 s old at recording time; both pinned by tests [tree 092fd609ef2d] (2026-11-22T16:20:12Z)
- (audit edge) `checked an in-place rewrite with the same size and mtime, and a brief younger than 2 s` → pass: a young brief is read from its file, a later load indexes it; same-key rewrite after 2 s is the key's stated limit [tree 092fd609ef2d] (2026-11-22T16:20:12Z)
- (audit operator) `builder measured on the real repo, 60 interleaved cold runs at load 48` → pass: _guard_ctx 43.8 to 27.4 ms median; the per-file stat floor is follow-up T-5881 [tree 092fd609ef2d] (2026-11-22T16:20:12Z)
- (audit maintainer) `read _active_slice, _active_hits and _ACTIVE_LINE` → pass: one index builder in core; files-1 map row names briefs-active.json [tree 092fd609ef2d] (2026-11-22T16:20:12Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k GuardCtxCost` → exit 0 · Ran 11 tests in 1.9s (1 jobs, 16 at a time; slowest: GuardCtxCost 1s; cpu 1.7 s) / OK [ran] [tree 6c9ecfc0e130] [world c30dcdb9a4] (2026-11-22T16:39:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29ab21278)` → as recorded before the merge, after lane tip 29ab21278 [tree 6c9ecfc0e130] (2026-11-22T16:39:52Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29ab21278)` → as recorded before the merge, after lane tip 29ab21278 [tree 6c9ecfc0e130] (2026-11-22T16:39:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29ab21278)` → as recorded before the merge, after lane tip 29ab21278 [tree 6c9ecfc0e130] (2026-11-22T16:39:52Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29ab21278)` → as recorded before the merge, after lane tip 29ab21278 [tree 6c9ecfc0e130] (2026-11-22T16:39:52Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29ab21278)` → as recorded before the merge, after lane tip 29ab21278 [tree 6c9ecfc0e130] (2026-11-22T16:39:52Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29ab21278)` → as recorded before the merge, after lane tip 29ab21278 [tree 6c9ecfc0e130] (2026-11-22T16:39:52Z)
## Log
- 2026-11-22T15:51:00Z created
- 2026-11-22T15:51:05Z set priority=urgent
- 2026-11-22T15:51:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5875.builder.md
- 2026-11-22T15:51:30Z focused
- 2026-11-22T15:51:30Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T15:54:30Z profile (cProfile of one PreToolUse Bash ls in this lane, 126 active of 3536 briefs): hook 111 ms total; _guard_decision 64; _guard_ctx 61 = active_brief_fast 51 (_active_hits: 3.7k stat 10 ms, brief_paths 11 ms, 126 _read_brief 16 ms incl parse 12) + find_project/main_worktree 2 git spawns 9 ms + read_meta 1.6. Idle state stage 50-59 ms in-process (fmguard import 6 ms). hooks.log: 393 slow PreToolUse lines, state mean 1383 ms but bimodal (159 under 100 ms, 186 over 500, max 3450) in bursts: the cost is the file/process work done under host contention, not a single slow call
- 2026-11-22T16:02:31Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T16:16:52Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T16:38:11Z merged worktree-agent-ac78a1f33eeecebb8 in merge train
- 2026-11-22T16:39:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T16:39:59Z done
- 2026-11-22T16:39:59Z land: close commit pending
- 2026-11-22T16:40:05Z committed 582b287fb (1 file)
- 2026-11-22T16:40:05Z land: close committed
- 2026-11-22T16:40:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac78a1f33eeecebb8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4780 [FIX M, done, 1 steps] The PreToolUse Bash hook timed out three times on 2026-11-15 while a train ran (load 17… — lesson: a measurement added to a security hook m…
- T-4932 [PERFORMANCE M, done, 3 steps] PERFORMANCE: PreToolUse 'after' stage takes ~1 s (174 of 203 slow lines on 2026-11-17… — lesson: A log that says only "after 3343 m…
- T-4788 [FIX M, done, 1 steps] Sampo ship's affected-tests stage stops at a ~880 s deadline: with 208 affected files… — lesson: a fixed limit on work whose size varies cu…
- decision 2026-10-22: Project playbook overlays live at <project>/.claude/playbooks/<stage>/<name>.md, not under .foreman/
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The PreToolUse guard's state stage serves unchanged active briefs from a small briefs-active.json index and asks git for the main checkout once per hook run, so it no longer opens every active brief on each tool call (T-5875)
TITLE: Guard state stage reads an active-brief index instead of every brief (T-5875)
LESSON: When a per-call stage cost scales with file opens and process spawns, cache a small index of just the entries that stage needs, keyed by file stat, and fall back to reading on any mismatch.
NUMBERS: guard state stage at idle, in-hook: 50-59 ms → 25-41 ms (profile script on this repo, median of 150 runs); the 1.4 s mean under load was not reproduced
DOCS: docs/map/files-1.md (briefs-*.json cache row now lists briefs-active.json)
## Measurements
guard state stage at idle, in-hook: 50-59 ms → 25-41 ms (profile script on this repo, median of 150 runs); the 1.4 s mean under load was not reproduced
## Lessons
- When a per-call stage cost scales with file opens and process spawns, cache a small index of just the entries that stage needs, keyed by file stat, and fall back to reading on any mismatch.
## Files touched
- .fm-scratch/prof.py
- .fm-scratch/payload.json
- .fm-scratch/runhook.sh
- .fm-scratch/prof2.py
- .fm-scratch/prof3.py
- plugin/tests/test_hooks.py
- plugin/lib/sampo/core.py
- .fm-scratch/prof4.py
- docs/map/files-1.md
- .fm-scratch/one.py
- .fm-scratch/ab.py
- .fm-scratch/refresh.py
