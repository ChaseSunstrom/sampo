---
id: T-6189
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T05:17:28Z
updated: 2026-11-27T04:48:23Z
asked: derived
builder_model: haiku
base: b599414488f996c97741b2badc23f4fd6ff071b3
base_tree: e956eba3f2a2c70bc32d8da38d92a2103fa721fe
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-11-23T06:00:48Z
plan0_scope: []
builder_returned: 2026-11-23T06:05:44Z
pilot_for: 2026-11-23T06:05:44Z
review_tree: 4374ccd6c40d
pilot_tip: 7aebd68df32238e981a5e7b28cef78240fa9a16c
pilot_ok: [intent:7aebd68df32238e981a5e7b28cef78240fa9a16c, operator:7aebd68df32238e981a5e7b28cef78240fa9a16c]
changes_asked: a1c81ea18049a99d6
changes_asked_at: 2026-11-26T22:25:24Z
changes_asked_tree: 4374ccd6c40d
pilot_done_for: 2026-11-23T06:05:44Z
pilot_done_tip: 7aebd68df32238e981a5e7b28cef78240fa9a16c
pilot_outcome: exception
lane_stop: merged 2026-11-23T06:18:48Z
ptier: risky
ptier_why: SECURITY
verified: strong
---
# Confined builder sessions may write anywhere a scratch folder is, including Sampo's own scratch root (/tmp/sampo-scratch-<uid>: verify, brief and ship trees) and fork-server folders, whose code unsandboxed runs later execute
## Raw request
> Confined builder sessions may write anywhere a scratch folder is, including Sampo's own scratch root (/tmp/sampo-scratch-<uid>: verify, brief and ship trees) and fork-server folders, whose code unsandboxed runs later execute
## Interpretation
Reading 1 (chosen): the confine rule in fmguard.py lets a confined lane session write anywhere under ctx.scratch (which includes the temp root /tmp). That covers Sampo's own scratch root (core.scratch_root(): /tmp/sampo-scratch-<uid> or $FOREMAN_SCRATCH_ROOT, holding verify, brief, ship and train trees that unsandboxed Sampo runs later execute), fork-server folders, and other lanes' worktrees. A builder could plant code there that a trusted run executes. The exemption must keep the session's own scratchpad and unrelated temp files writable, but exclude those trusted trees by both named and real path. Reading 2: drop the scratch exemption entirely for confined sessions. Ruled out: builders legitimately write their own scratchpad and /tmp temp files (test runs, pytest tmp), so every lane would stall.
## Assumptions (confidence)
## Acceptance criteria
- [x] a confined session's Write, Edit or shell write into Sampo's scratch root, a fork-server folder or another lane is refused as confine; its own scratchpad and an unrelated temp file still pass; a subagent builder and a headless run are judged alike — verify with `python3 plugin/tests/run.py test_guard -k ConfineScratchRoot`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: in the confine check, a path under ctx.scratch that is also under core.scratch_root() (named and realpath), a fork-server folder (the forksrv socket dir core already names), or any lane worktree other than the session's own (git worktree list / lanes dir) counts as outside. Likely outcome: the planted-code path closes with no change for normal temp writes; fails if a tree is reached through a symlink, so judge the realpath too. 2) A sandbox (bwrap) around every confined session. Fails because it is a large change on the hook's hot path and duplicates the T-5960 headless sandbox. 3) Do less: refuse only writes under core.scratch_root(). Fails because fork-server folders and other lanes stay open, which the criterion names. Choice 1 (85%): smallest change that covers all three named targets, pure path checks on the hot path (no subprocess: lane roots from the lanes dir listing, cached per process).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ConfineScratchRoot red on trunk (a confined Write into a verify scratch tree passes today)
2. [x] fmguard.py: the confine rule's scratch exemption excludes core.scratch_tree's owned root (as named and real), fork-server folders and every lane worktree; adversary audit; NUMBERS: guard p95 before and after (selfgate)
## Resume here
## Docs impact
none: no doc names the confine scratch exemption; the new checks sit in fmguard and its tests
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard -k ConfineScratchRoot` → ✗ exit 1 · Ran 4 tests in 3.6s (1 jobs, 16 at a time; slowest: ConfineScratchRoot 0s; cpu 3.3 s) / FAILED (1 classes: test_guard.ConfineScratchRoot) [ran] [tree 32636010fde9] [world c30dcdb9a4] (2026-11-23T06:02:02Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k ConfineScratchRoot` → ✗ exit 1 · Ran 4 tests in 1.0s (1 jobs, 16 at a time; slowest: ConfineScratchRoot 0s; cpu 0.8 s) / FAILED (1 classes: test_guard.ConfineScratchRoot) [ran] [tree 32636010fde9] [world c30dcdb9a4] (2026-11-23T06:02:06Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ConfineScratchRoot` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: ConfineScratchRoot 0s; cpu 1.2 s) / OK [ran] [tree 4374ccd6c40d] [world c30dcdb9a4] (2026-11-23T06:02:27Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k ConfineScratchRoot` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: ConfineScratchRoot 0s; cpu 1.2 s) / OK [ran] [tree 4374ccd6c40d] [world c30dcdb9a4] (2026-11-23T06:02:27Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k ConfineScratchRoot` → exit 0 · Ran 4 tests in 1.0s (1 jobs, 16 at a time; slowest: ConfineScratchRoot 0s; cpu 0.8 s) / OK [ran] [tree 4374ccd6c40d] [world c30dcdb9a4] (2026-11-23T06:05:22Z)
- `python3 plugin/tests/run.py test_guard -k ConfineScratchRoot` → ✗ exit 1 · Ran 4 tests in 4.0s (1 jobs, 16 at a time; slowest: ConfineScratchRoot 0s; cpu 3.8 s) / FAILED (1 classes: test_guard.ConfineScratchRoot) (start tree + this task's tests) [ran] [tree 4374ccd6c40d] [world c30dcdb9a4] (2026-11-23T06:05:29Z)
- `python3 plugin/tests/run.py test_guard -k ConfineScratchRoot` → exit 0 · Ran 4 tests in 0.9s (1 jobs, 16 at a time; slowest: ConfineScratchRoot 0s; cpu 0.8 s) / OK [ran] [tree 4374ccd6c40d] [world c30dcdb9a4] (2026-11-23T06:05:29Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4374ccd6c40d] (2026-11-23T06:08:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4374ccd6c40d] (2026-11-23T06:08:25Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ConfineScratchRoot` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: ConfineScratchRoot 0s; cpu 1.2 s) / OK [ran] [tree 56f26074626b] [world c30dcdb9a4] (2026-11-27T04:38:25Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7aebd68df)` → as recorded before the merge, after lane tip 7aebd68df [tree 56f26074626b] (2026-11-27T04:38:25Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7aebd68df)` → as recorded before the merge, after lane tip 7aebd68df [tree 56f26074626b] (2026-11-27T04:38:25Z)
## Log
- 2026-11-23T05:17:28Z created
- 2026-11-23T05:17:34Z set priority=urgent
- 2026-11-23T06:00:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6189.builder.md
- 2026-11-23T06:00:48Z focused
- 2026-11-23T06:00:48Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-11-23T06:09:01Z lane pilot: changes needed: adversary, edge, maintainer after 1 fix round (the fix session made no commit (it changed nothing)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-23T06:18:48Z merged worktree-agent-a2f0c69e6c422ad53 in merge train
- 2026-11-23T06:24:29Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df 0eeb9fb860bd
- 2026-11-23T07:12:34Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df dc21332e3cb1
- 2026-11-25T07:12:32Z land: close refused: T-6189 not finished, nothing ran: 3 things missing; T-6189: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you t… @ 6fcddceb0a1e 7aebd68df 0c49e6061781
- 2026-11-25T08:16:58Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df 3d89891a6ebc
- 2026-11-25T10:32:20Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df f347f9683a22
- 2026-11-25T12:54:42Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df 430eda522507
- 2026-11-25T15:41:39Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df 484eab598f2e
- 2026-11-25T17:07:42Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df 41f3fa7ccf8c
- 2026-11-25T19:48:20Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df e8365f825d75
- 2026-11-26T01:08:50Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df acd0dbcb1f1c
- 2026-11-26T19:52:26Z land: close refused: T-6189 not finished, nothing ran: 2 things missing; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard.py, plugin/lib/fmguard.py)… @ 6fcddceb0a1e 7aebd68df 8924ac398def
- 2026-11-27T04:38:31Z done
- 2026-11-27T04:38:31Z land: close commit pending
- 2026-11-27T04:48:21Z committed 920421295 (1 file)
- 2026-11-27T04:48:22Z land: close committed
- 2026-11-27T04:48:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2f0c69e6c422ad53
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4735-review: Verdict: changes needed.** Two MEDIUM findings and three LOW. I could not run anything (read-only), so each finding is traced by reading the code.
- research T-4735-recheck: Approve with nits.** Fixes (1) to (5) are present and correct in `core.py` and `train.py`. No HIGH or MEDIUM findings remain. [stale: plugin/tes…
- T-4735 [FIX M, done, 5 steps] The remover of a live merge train's scratch worktree under the temp root (train 1115e,… — lesson: Long-lived scratch state must not sit und…
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- the similar finished task took 5 steps
## Measurements
guard confine check p95 on a 900-path mix: 288.5 us → 291.3 us (classify_write, perf_counter, 5 rounds)
## Why not caught
none: the confine rule had no test for a scratch tree that Sampo's code later runs; ConfineScratchRoot now holds it
## Lessons
- A scratch folder exemption must name the trees Sampo's own code later runs, by name and by real path, or a confined session can plant code there
