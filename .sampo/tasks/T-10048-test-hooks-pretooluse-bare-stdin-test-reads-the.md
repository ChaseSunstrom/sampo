---
id: T-10048
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-12-02T13:51:25Z
updated: 2026-12-03T17:49:01Z
asked: derived
base: 411e87d4ae7393ee55d0b9d3c58b2e741c69f9d2
base_tree: 5ad6a2e0d8b3b09578d1b263a20bef22cfc69166
lane_born: 2026-12-02T13:51:48Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T13:51:50Z
plan0_scope: [plugin/tests/test_hooks.py]
builder_model: haiku
ptier: trivial
ptier_why: tests only
verified: strong
review_tree: 69bec0f32898
pilot_tip: e3f594f7297cb4ddc224aefa3b8afb10161bd116
pilot_inputs: 18a7b6811d8094e4019fd482e1858ecb2f46e055c74b30feeb2ab27551f9221e
pilot_code: cf4e55ae907b
pilot_ok: [intent:e3f594f7297cb4ddc224aefa3b8afb10161bd116, adversary:e3f594f7297cb4ddc224aefa3b8afb10161bd116]
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary after 1 fix round (sampo: refused: T-10048 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: T-10048 fix round 1, scope finding on MASTER.md (answer it with sampo lane andon). Accept again with the audit
pilot_relayed: 2026-12-02T14:08:02Z
recoveries: [run_unfinished@2026-12-02T15:00:59Z]
pilot_for: tip:e3f594f7297cb4ddc224aefa3b8afb10161bd116
pilot_escalated: after one builder relaunch, still red: intent, adversary (1 fix round): sampo: refused: T-10048 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: T-10048 fix round 1, scope finding on MASTER.md (answer it with
pilot_done_for: tip:e3f594f7297cb4ddc224aefa3b8afb10161bd116
pilot_done_tip: e3f594f7297cb4ddc224aefa3b8afb10161bd116
pilot_done_at: 2026-12-02T15:05:34Z
pilot_exc_tip: e3f594f7297cb4ddc224aefa3b8afb10161bd116
pilot_exc_tries: 1
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T15:05:34Z
builder_returned: 2026-12-02T15:05:35Z
returned_tip: e3f594f7297cb4ddc224aefa3b8afb10161bd116
lane_stop: merged 2026-12-02T17:09:05Z
---
# test_hooks.PreToolUse bare-stdin test reads the machine's real /tmp/x: a stray draft there naming Sampo modules turns it red
## Raw request
> test_hooks.PreToolUse bare-stdin test reads the machine's real /tmp/x: a stray draft there naming Sampo modules turns it red
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_a_bare_stdin_reader_is_refused_before_it_hangs passes whatever a real /tmp/x holds (its cat target is a path inside the test's own temp dir) — verify with `python3 plugin/tests/run.py test_hooks.PreToolUse`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Swap the subTest's /tmp/x for a path under the test's temp dir, keeping the cat-then-heredoc shape T-1129 recorded
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks.PreToolUse` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 14 at a time; slowest: ; cpu 2.6 s); 38 more green in the cache / OK [ran] [tree a3f6ea3d7204] [world c30dcdb9a4] (2026-12-02T13:54:10Z)
- `python3 plugin/tests/run.py test_hooks.PreToolUse.test_a_bare_stdin_reader_is_refused_before_it_hangs` → ✗ exit 1 · Ran 1 tests in 20.7s (1 jobs, 14 at a time; slowest: PreToolUse 3s; cpu 9.7 s) / FAILED (1 classes: test_hooks.PreToolUse) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree a3f6ea3d7204] [world c30dcdb9a4] (2026-12-02T13:54:58Z)
- `python3 plugin/tests/run.py test_hooks.PreToolUse.test_a_bare_stdin_reader_is_refused_before_it_hangs` → exit 0 · Ran 0 tests in 10.6s (0 jobs, 14 at a time; slowest: ; cpu 6.1 s); 38 more green in the cache / OK [ran] [tree a3f6ea3d7204] [world c30dcdb9a4] (2026-12-02T13:54:58Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.PreToolUse` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T13:54:10Z [ran] [tree a3f6ea3d7204] [world c30dcdb9a4] (2026-12-02T13:55:18Z)
- (audit self) `test_hooks.PreToolUse green 38/38 with the stray /tmp/x present; the bare-stdin case's draft now lives under the test temp dir; red before (ward refused on the stray draft's content), green after` → no findings [tree a3f6ea3d7204] (2026-12-02T13:55:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 69bec0f32898] (2026-12-02T14:01:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 69bec0f32898] (2026-12-02T14:01:33Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.PreToolUse` → exit 0 · Ran 38 tests in 44.1s (38 jobs, 14 at a time; slowest: PreToolUse.test_a_broken_core_library_keeps_grants_visible_and_protection_on 8s, PreToolUse.test_the_committed_fallback_never_runs_working_tree_siblings 5s, PreToolUse.test_a_broken_working_copy_of_the_guard_falls_back_to_the_committed_one 4s; cpu 61.0 s) / OK [ran] [tree 69bec0f328984d3c13368b3de60a565583f69089] [world c30dcdb9a4] (2026-12-02T14:07:53Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 69bec0f32898] (2026-12-02T14:07:58Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 69bec0f32898] (2026-12-02T14:07:59Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.PreToolUse` → exit 0 · Ran 0 tests in 20.7s (0 jobs, 14 at a time; slowest: ; cpu 13.2 s); 38 more green in the cache / OK [ran] [tree 69bec0f32898] [world c30dcdb9a4] (2026-12-02T15:03:11Z)
- (audit self) `re-read the close diff: the draft path is self.tmp, the same temp dir the other cases use; the f-string quoting is sound; os is imported; the PreToolUse module passes 38/38 on HEAD` → no findings [tree 69bec0f32898] (2026-12-02T15:03:21Z)
- (audit edge) `PreToolUse 38/38 green on HEAD e3f594f; the scope refusal (MASTER.md) and the intent note answered in the log; intent and adversary verdicts ok on the same tree 69bec0f32898` → a stray /tmp/x on the machine is no longer read; the case writes under self.tmp [tree 69bec0f32898] (2026-12-02T15:03:48Z)
- (audit self) `PreToolUse 38/38 green on HEAD e3f594f; the scope refusal (MASTER.md) and the intent note answered in the log; intent and adversary verdicts ok on the same tree 69bec0f32898` → no findings [tree 69bec0f32898] (2026-12-02T15:03:48Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 69bec0f32898] (2026-12-02T15:04:51Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 69bec0f32898] (2026-12-02T15:04:55Z)
## Log
- 2026-12-02T13:51:25Z created
- 2026-12-02T13:51:48Z lane: ~/.claude/foreman.lanes/T-10048 on foreman/T-10048
- 2026-12-02T13:51:50Z focused
- 2026-12-02T13:51:50Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T13:55:39Z done
- 2026-12-02T13:55:55Z committed 795cc2b35c (2 files)
- 2026-12-02T14:07:06Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T15:02:47Z scope: MASTER.md is not edited by this lane. git diff against base 9060bbf7f5 lists only CHANGELOG.md and plugin/tests/test_hooks.py; MASTER.md's mtime (07:51) is the lane checkout time, so the scope guard saw a touch, not an edit.
- 2026-12-02T15:02:49Z intent: the CHANGELOG.md line is the close gate's required user-facing note (a lane close needs --changelog), not a separate hunk; it describes the one test fix.
- 2026-12-02T15:04:26Z done
- 2026-12-02T15:05:35Z lane pilot: changes needed: intent, adversary after 1 fix round (sampo: refused: T-10048 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: T-10048 fix round 1, scope finding on MASTER.md (answer it with sampo lane andon). Accept again with the audit
- 2026-12-02T15:05:35Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T17:09:05Z merged foreman/T-10048 in merge train
- 2026-12-02T17:09:29Z lane removed: ~/.claude/foreman.lanes/T-10048
- 2026-12-03T17:49:01Z includes T-9938: test_hooks PreToolUse stdin-reader subtest (cat > /tmp/x; python3 - <<EOF) fails on base…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6668 [FIX L, blocked, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new…
- T-3330 [FEATURE M, done, 2 steps] Fleet: starting a task takes its claim; hooks refuse edits once the claim is lost, naming the holder's machine — lesson: A new sampo mo…
- T-9302 [FIX M, done, 5 steps] Trunk red: environment and load dependent tests (site_build.ModelBench, lane_cargo_target, speed_promises.SharedRunner) — lesson: a test's …
- decision 2026-11-29: T-7903 DataPythonAfter: the BASH_ENV case points at a path that never exists (the test's own temp folder), not /tmp/x: a stray 97 KB /tmp/x is read …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Files touched
- plugin/tests/test_hooks.py
- CHANGELOG.md
