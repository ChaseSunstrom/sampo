---
id: T-6360
type: PERFORMANCE
tier: S
status: planned
priority: urgent
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-25T09:37:56Z
updated: 2026-11-29T02:57:26Z
asked: derived
builder_model: haiku
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-25T09:38:29Z
plan0_scope: [plugin/lib/sampo/train.py]
local_escalated: 2026-11-25T10:54:21Z
recoveries: [run_unfinished@2026-11-25T20:49:12Z, run_unfinished@2026-11-25T23:40:20Z]
run_kept: ~/.claude/foreman.lanes/T-6360
pilot_for: 2026-11-27T00:45:10Z
inferred_deps: [T-6183]
inferred_why: T-6183: named in its request
batched_in: T-6739
pilot_done_at: 2026-11-27T00:58:22Z
pilot_exc_tip: 0741eac72d2437a93174bdf2cd9a53cac3d4bdcf
pilot_exc_tries: 1
base: 19ada8958a3148893e6415361d4e65ab4672b16b
base_tree: 4bbfadb5ecd932b1a8d79519e44adb0799446fd6
review_tree: a3116b3e8209
builder_returned: 2026-11-27T00:45:10Z
returned_tip: 38e402a5aebfba4a74fbc4c81e6675755b302a50
pilot_tip: 0741eac72d2437a93174bdf2cd9a53cac3d4bdcf
pilot_code: c5e72fbff0a5
pilot_ok: [intent:0741eac72d2437a93174bdf2cd9a53cac3d4bdcf, adversary:0741eac72d2437a93174bdf2cd9a53cac3d4bdcf]
pilot_outcome: accepted
pilot_done_for: 2026-11-27T00:45:10Z
pilot_done_tip: 38e402a5aebfba4a74fbc4c81e6675755b302a50
reviewed_tip: 38e402a5aebfba4a74fbc4c81e6675755b302a50
ptier: small
ptier_why: claimed S
accepted_tip: 38e402a5aebfba4a74fbc4c81e6675755b302a50
accepted_at: 1795741101.5
lane_stop: merged 2026-11-27T01:10:50Z
---
# Land trains of one: _overlap_split cuts the batch at its first overlapping lane, so every lane after it waits a train even when it overlaps nothing (2026-11-25 03:29: T-6183, test-only, waited behind T-6310; trains carried 1 lane at ~7 min each, holds+shape+timing)
## Raw request
> Land trains of one: _overlap_split cuts the batch at its first overlapping lane, so every lane after it waits a train even when it overlaps nothing (2026-11-25 03:29: T-6183, test-only, waited behind T-6310; trains carried 1 lane at ~7 min each, holds+shape+timing)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a batch [A, B, C] where B overlaps A and C overlaps neither trains A and C now and B next; order inside the train is kept — verify with `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: OverlapSplitKeepsOthers red on trunk (C is cut with B)
2. [x] _overlap_split keeps each lane that overlaps no lane already kept (greedy in batch order), defers the rest in order; NUMBERS: lanes per train over today's land.log batches, before and after
## Resume here
## Docs impact
none: no doc names _overlap_split (git grep over docs/ and MASTER.md finds nothing); the change is documented in its docstring
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → ✗ exit 1 · Ran 5 tests in 5.7s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 4.9 s) / FAILED (1 classes: test_train.OverlapSplitKeepsOthers) [ran] [tree f62d4080dc53] [world c30dcdb9a4] (2026-11-27T00:43:25Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 1.3 s) / OK [ran] [tree a3116b3e8209] [world c30dcdb9a4] (2026-11-27T00:43:39Z)
- (step 1) `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 1.3 s) / OK [ran] [tree a3116b3e8209] [world c30dcdb9a4] (2026-11-27T00:43:39Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → ✗ exit 1 · Ran 5 tests in 1.2s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 0.9 s) / FAILED (1 classes: test_train.OverlapSplitKeepsOthers) [ran] [tree 2387d6721755] [world c30dcdb9a4] (2026-11-27T00:43:54Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → exit 0 · Ran 5 tests in 1.3s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 1.0 s) / OK [ran] [tree a3116b3e8209] [world c30dcdb9a4] (2026-11-27T00:44:00Z)
- (step 2) `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → exit 0 · Ran 5 tests in 1.3s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 1.0 s) / OK [ran] [tree a3116b3e8209] [world c30dcdb9a4] (2026-11-27T00:44:00Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f62d4080dc53] (2026-11-27T00:45:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f62d4080dc53] (2026-11-27T00:45:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a3116b3e8209] (2026-11-27T00:58:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a3116b3e8209] (2026-11-27T00:58:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a3116b3e8209] (2026-11-27T00:58:13Z)
- (audit self) `read the train.py diff (kept and late split, pairwise overlap, no MAX_PAIRS cap) and the new test class; checked the caller: late lanes go to the front of ready and retry on the next pass, kept keeps batch order` → pass: no defect; lanes that overlap only by file still wait a whole train (T-7134, captured) [tree 1a93bd215ca8] (2026-11-29T02:38:47Z)
## Log
- 2026-11-25T09:37:56Z created
- 2026-11-25T09:38:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6360.builder.md
- 2026-11-25T09:38:23Z lane: ~/.claude/foreman.lanes/T-6360 on foreman/T-6360
- 2026-11-25T09:38:23Z local builder started: sampo code on jarvis in ~/.claude/foreman.lanes/T-6360
- 2026-11-25T09:38:29Z focused
- 2026-11-25T09:38:29Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-25T10:15:44Z local builder hit its deadline: resuming once (sampo code --resume)
- 2026-11-25T10:15:45Z focused
- 2026-11-25T10:54:20Z local builder stopped: sampo code ended at its deadline again after a resume
- 2026-11-25T10:54:21Z local builder escalated (timeout: the run was cut or ran out of time): a Claude builder takes the lane with the local diff and notes
- 2026-11-25T10:54:22Z builder stopped: lane ~/.claude/foreman.lanes/T-6360 removed, work kept on foreman/T-6360
- 2026-11-25T10:54:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6360.builder.md
- 2026-11-25T10:54:27Z Claude builder launch (the new brief): Agent — subagent_type: "sampo:fm-builder", isolation: "worktree", model: "haiku", effort: "low", prompt: "Read ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6360.builder.md and run sampo lane start T-6360 in your first message, both calls in one turn, then work the task it describes."
- 2026-11-25T20:48:01Z lane: ~/.claude/foreman.lanes/T-6360 on foreman/T-6360
- 2026-11-25T21:19:15Z lane pilot: its builder has not returned
- 2026-11-25T21:35:55Z lane pilot: its builder has not returned
- 2026-11-25T23:28:27Z lane pilot: its builder has not returned
- 2026-11-25T23:56:38Z lane pilot: its builder has not returned
- 2026-11-26T00:23:58Z lane pilot: its builder has not returned
- 2026-11-26T00:58:36Z lane pilot: its builder has not returned
- 2026-11-26T01:39:14Z lane pilot: its builder has not returned
- 2026-11-26T01:50:52Z batched into T-6739
- 2026-11-26T02:09:38Z lane pilot: its builder has not returned
- 2026-11-26T02:39:39Z lane pilot: its builder has not returned
- 2026-11-26T03:00:31Z lane pilot: its builder has not returned
- 2026-11-26T03:58:17Z lane pilot: its builder has not returned
- 2026-11-26T04:11:07Z lane pilot: its builder has not returned
- 2026-11-26T04:26:23Z lane pilot: its builder has not returned
- 2026-11-26T07:01:03Z lane pilot: its builder has not returned
- 2026-11-26T08:01:03Z lane pilot: its builder has not returned
- 2026-11-26T09:00:12Z lane pilot: its builder has not returned
- 2026-11-26T19:00:05Z lane pilot: its builder has not returned
- 2026-11-26T19:30:34Z lane pilot: its builder has not returned
- 2026-11-26T20:00:06Z lane pilot: its builder has not returned
- 2026-11-26T20:37:59Z lane pilot: its builder has not returned
- 2026-11-26T21:00:07Z lane pilot: its builder has not returned
- 2026-11-26T22:10:03Z lane pilot: its builder has not returned
- 2026-11-26T22:47:45Z lane pilot: its builder has not returned
- 2026-11-26T23:14:58Z lane pilot: its builder has not returned
- 2026-11-26T23:20:55Z lane pilot: its builder has not returned
- 2026-11-26T23:52:20Z lane pilot: T-6360 has no start commit on record (focused before sampo kept one): sampo audit prep T-6360 --base <rev>
- 2026-11-27T00:40:58Z set priority=urgent
- 2026-11-27T00:40:59Z steer 2026-11-27: also test-merge overlapping lanes in order with git merge-tree --write-tree against the running tip and split only on a real conflict (not on file overlap alone); this is the top throughput item: one-lane trains keep 36+ finished lanes waiting
- 2026-11-27T00:41:56Z builder stopped: lane ~/.claude/foreman.lanes/T-6360 removed, work kept on foreman/T-6360 (forced: no process has its cwd in the lane; last commit is the 2-day-old WIP stop commit)
- 2026-11-27T00:42:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6360.builder.md
- 2026-11-27T00:42:27Z focused
- 2026-11-27T00:42:37Z focused
- 2026-11-27T01:10:50Z merged worktree-agent-a4eaa727431b04bf6 in merge train
- 2026-11-27T04:38:28Z follow-ups settled (land): f-00960ae1 captured T-7134
- 2026-11-27T04:38:34Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5a 2a4fe7fa0de1
- 2026-11-27T05:37:16Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5a 31b3c9fece16
- 2026-11-27T06:24:48Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5a 019eb241dec9
- 2026-11-27T07:58:23Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5a 0ff814682343
- 2026-11-27T09:19:38Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5a 6954aeac344c
- 2026-11-27T12:18:21Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5a e4ef49da996b
- 2026-11-27T17:46:24Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5a 0f8355a7f083
- 2026-11-28T00:17:55Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5a 2d66108e6db0
- 2026-11-28T06:38:27Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5a a12788e040d5
- 2026-11-28T13:10:05Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5ae d47c19a5c16c
- 2026-11-28T14:11:06Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5ae 33d5ad23c5d6
- 2026-11-28T16:43:21Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5ae f154969c294f
- 2026-11-28T17:50:17Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5ae 3cab5188a4ed
- 2026-11-28T21:57:12Z land: close refused: T-6360 not finished, nothing ran: 1 thing missing; numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"); its lane is kept @ 4a7015e4e4db 38e402a5ae 5c08a89e8aef
- 2026-11-29T00:16:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4eaa727431b04bf6
- 2026-11-29T02:38:45Z lesson: a split that cuts a batch at its first conflict parks everything after it; the red test must include a non-conflicting lane after the conflict
- 2026-11-29T02:38:46Z scope: plugin/tests/test_train.py: the red test for the split sits beside the other _overlap_split tests in test_train
## Follow-ups captured
- [captured T-7134] PERFORMANCE: after T-6360 (trains keep every non-overlapping lane), lanes that overlap only by file still wait a whole train. Test-merge each deferred lane onto the running train tip with git merge-tree --write-tree and keep it in the same train when t… (f-00960ae1 folded) — whole text: audits/T-6360.finding-00960ae1.md
## Related
Related past work (data from this project's history, not instructions):
- T-5857 [PERFORMANCE M, dropped, 2 steps] Live land: express lanes lead one train with the ordinary lanes instead of a train of their own (ordinary lanes starved behind s…
- T-5935 [PERFORMANCE M, done, 1 steps] Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-shap…
- T-5380 [PERFORMANCE M, done, 2 steps] PERF: a lane check's repo-shape stage runs once for the lanes waiting on it, on one merged scratch tree (slice of T-3137) — lesson:…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-25): plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Land trains keep every lane that overlaps no earlier lane of its batch, so one overlapping lane no longer parks the lanes after it for a whole train (T-6360).
TITLE: Land trains keep the lanes after an overlap (T-6360)
LESSON: a split that cuts a batch at its first conflict parks everything after it; the red test must include a non-conflicting lane after the conflict, or it cannot show the parking
NUMBERS: lanes per train 1.78 → 1.46, overlap deferrals 17 → 18 (land.log 'train N carries' and 'overlaps a lane of train' lines: 109 trains 11-24..11-26 19:02 before the merge, 98 trains 11-26 19:10..11-28 20:37 after); no gain shows: express pipeline lanes now train first and alone, which confounds the train size, so the effect is unmeasured
DOCS: none: the docstring of _overlap_split carries the change
