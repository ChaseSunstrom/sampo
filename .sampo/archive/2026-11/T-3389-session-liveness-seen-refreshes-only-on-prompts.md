---
id: T-3389
type: FIX
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-06T06:54:34Z
updated: 2026-11-08T17:52:14Z
base: 594e3403aaf7e5d4ca1a3a48c6acff56625f350f
base_tree: 82097f790409983e47cb4e6e8eec9beeb04c5edb
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-06T09:34:00Z
plan0_scope: []
builder_returned: 2026-11-06T09:55:09Z
inferred_deps: [T-3331]
inferred_why: T-3331: named in its request
group: fleet claims and session liveness
lane_stop: merged 2026-11-07T13:50:53Z
verified: strong
---
# Session liveness ('seen') refreshes only on prompts, so a holder doing 15+ min of…
## Raw request
> FIX: session liveness ('seen') refreshes only on prompts, so a holder doing 15+ min of autonomous work looks dead to the second-session lane gate and the 'another session' note; refresh it from PostToolUse cheaply (T-3331 builder)
## Interpretation
Reading 1: a tool call refreshes the owning session's meta session.seen, throttled to 60 s, no lock wait. Reading 2: a new per-session heartbeat file; ruled out because readers (focus note, lane gate) read meta session.seen.
## Assumptions (confidence)
## Acceptance criteria
- [x] PostToolUse refreshes seen after 60 s, not within — verify with `python3 -m unittest plugin.tests.test_hooks.PostToolUse`
## Non-goals
Multi-session liveness table; changing readers.
## Approach (options → choice → why)
1) in-hook unlocked read, then lock(timeout=0) write at most each 60 s; likely outcome: one cheap read per call. 2) use what exists: reuse update_meta/write_meta, but its lock waits 5 s; fails if the lock is busy under load. 3) do less: leave as is; fails if a long autonomous run looks dead. Choice 1 (80%): smallest, no reader change, no lock wait.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test then _touch_seen in post_tool_use
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_hooks.PostToolUse plugin.tests.test_hooks.BatchNoteOnce` → ✗ exit 1 (never ran: the test module test_hooks couldn't import) · Ran 2 tests in 0.000s / FAILED (errors=2) [ran] [tree 426f1e097e57] [world 2f1906870a] (2026-11-06T09:34:28Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_hooks.py -k PostToolUse` → exit 0 · Ran 5 tests in 4.065s / OK [ran] [tree 426f1e097e57] [world 2f1906870a] (2026-11-06T09:34:38Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_compact test_core test_doctor test_hooks test_left_out test_models test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [15.41s] [ran] [tree 426f1e097e57] [world 2f1906870a] (2026-11-06T09:43:30Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_hooks.py -k PostToolUse` → exit 0 · Ran 6 tests in 1.983s / OK [ran] [tree 54726a2ccf5c] [world 2f1906870a] (2026-11-06T09:48:05Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_compact test_core test_doctor test_hooks test_left_out test_models test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 633 tests in 151.8s (373 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 9s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_take [ran] [tree 54726a2ccf5c] [world 2f1906870a] (2026-11-06T09:50:47Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 262 tests in 137.2s (222 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 7s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_take [ran] [tree ab31cc0d2ec8] [world 2f1906870a] (2026-11-06T09:54:57Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree ccf40c733ed4] (2026-11-07T13:51:25Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · ^^^^^^^^^^^^^^^^ / AttributeError: module 'sampo.core' has no attribute 'load_factor' (start tree + this task's tests) [ran] [tree ccf40c733ed4] [world 2f1906870a] (2026-11-07T13:51:43Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 288 tests in 12.1s (254 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 8s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes [ran] [tree ccf40c733ed4] [world 2f1906870a] (2026-11-07T13:51:43Z)
- (step 1) `python3 -m unittest plugin.tests.test_hooks.PostToolUse plugin.tests.test_hooks.BatchNoteOnce` → exit 0 · Ran 7 tests in 1.2s (2 jobs, 16 at a time; slowest: PostToolUse 1s, BatchNoteOnce 0s) / OK [ran] [tree ccf40c733ed4] [world 2f1906870a] (2026-11-07T13:51:45Z)
- (ac 1) `python3 -m unittest plugin.tests.test_hooks.PostToolUse` → exit 0 · Ran 6 tests in 1.1s (1 jobs, 16 at a time; slowest: PostToolUse 1s) / OK [ran] [tree ccf40c733ed4] [world 2f1906870a] (2026-11-07T13:51:49Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree ccf40c733ed4] (2026-11-07T13:51:49Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree ccf40c733ed4] (2026-11-07T13:51:49Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree ccf40c733ed4] (2026-11-07T13:51:49Z)
## Log
- 2026-11-06T06:54:34Z created
- 2026-11-06T09:33:31Z planned: it has criteria and steps
- 2026-11-06T09:33:57Z focused
- 2026-11-06T09:34:00Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-07T13:50:53Z merged worktree-agent-aa1439dafb598cd7c in merge train
- 2026-11-07T13:51:25Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-11-07T13:51:25Z scope: widened at merge to the reviewed lane's own diff (222afdf49), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T13:52:06Z done
- 2026-11-07T13:52:09Z committed 5b964e92d (1 file)
- 2026-11-08T17:52:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa1439dafb598cd7c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3283 [FIX S, done, 2 steps] A builder's lease take isn't refused by another lane's brief pre-claim (advisory since T-1138 for edits, still refusing in fm lease take) —…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-3129 [FIX M, planned, 5 steps] Batch: The drive offers tasks to plan and clos…; Fm-builder prompt: builders keep hittin…; An unknown verb (fm models, …
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
- similar finished tasks took 2–3 steps
## Why not caught
the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Lessons
- none: a reviewed builder lane; its lessons are in the builder's report and the review findings
## Plan gaps
- failed first: step 1 test then _touch_seen in post_tool_use
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- CHANGELOG.md
