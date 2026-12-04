---
id: T-3613
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/core.py, plugin/tests/test_regen_deferred.py]
depends_on: []
source: discovered
created: 2026-11-07T04:34:06Z
updated: 2026-11-08T17:52:09Z
base: 509223c5aa8e2ed065a2cde80e671304482c41e4
base_tree: b64c0eadb800fa3f5dbc9023d53b4ebe77d5b8f3
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T10:55:10Z
plan0_scope: []
builder_returned: 2026-11-07T11:16:21Z
lane_stop: merged 2026-11-07T11:44:28Z
verified: strong
unproven: [perf-typed]
---
# ~50 regen_views callers (cli batch/intake/init/_settle_batch, doctor, eco, find, rune,…
## Raw request
> PERF: ~50 regen_views callers (cli batch/intake/init/_settle_batch, doctor, eco, find, rune, serve, sync, tidy, grants, incident …) still regenerate the views under the project lock; T-3558/T-3582 moved mutate, focus, capture, task new and the prompt/session hooks to export_mirror under it + regen_views(mirror=False) after it: sample /proc/locks under 8 lanes and move the ones that show (found in T-3582)
## Interpretation
Reading 1 (chosen): every c.regen_views call made while its thread holds the project lock waits for the lock's release (done once in core.lock/regen_views), mirror export staying under the lock; fixes all ~50 callers at once. Reading 2 (ruled out): edit each caller by hand to export_mirror + regen_views(mirror=False): 50 edits, and the next new caller regresses.
## Assumptions (confidence)
## Acceptance criteria
- [x] regen_views under the project lock runs after its release; mirror stays under it — verify with `python3 -m unittest plugin/tests/test_regen_deferred.py`
- [x] prompt-hook lock behaviour unchanged — verify with `python3 -m unittest plugin/tests/test_prompt_lock.py`
## Non-goals
## Approach (options → choice → why)
1) per-caller edits to export_mirror + regen_views(mirror=False): likely outcome: works, 50-edit diff; fails if: a caller is missed or a new one regresses. 2) use what exists: the lock context manager already wraps every caller; defer in core.lock/regen_views once, mirror export stays under it: likely outcome: all callers fixed; fails if: a caller reads views inside its block. 3) do less: only the named files: likely outcome: partial; fails if: the others show in /proc/locks. Choice 2 (85%): same pattern as T-3558/T-3582, one place.
## Risks and rollback
A caller reading STATE.md/status.json inside its own lock block sees stale views; an explicit briefs snapshot is not deferred; return value is None when deferred (only hooks use it, outside locks). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] Write tests, then defer regen_views under lock in core
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_regen_deferred test_prompt_lock test_focus_lock test_resilience test_ecosystem` → ✗ exit 1 · Ran 36 tests in 37.4s (31 jobs, 16 at a time; slowest: HarnessCanary.test_a_new_claude_code_version_runs_the_checks 35s, ViewsRepair 24s, Mutation 16s) / FAILED (1 classes: test_regen_deferred.RegenDe [ran] [tree 6925dab27a36] [world 2f1906870a] (2026-11-07T10:57:18Z)
- `sampo check --affected (affected tests only): cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 180 tests across 6 files. [49.04s] [ran] [tree 6925dab27a36] [world 2f1906870a] (2026-11-07T10:58:13Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_regen_deferred test_prompt_lock test_focus_lock test_resilience test_ecosystem test_goal test_genesis test_statusline_ui` → exit 0 · Ran 316 tests in 30.9s (65 jobs, 16 at a time; slowest: GenesisRead 19s, GenerationReview 18s, GenesisCheck 16s) / OK [ran] [tree 5b2a96149dce] [world 2f1906870a] (2026-11-07T10:59:03Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_regen_deferred test_prompt_lock test_focus_lock` → ✗ exit 1 · Ran 16 tests in 4.1s (3 jobs, 16 at a time; slowest: PromptLock 3s, FocusLock 3s, RegenDeferred 1s) / FAILED (1 classes: test_regen_deferred.RegenDeferred) [ran] [tree bc1107da5373] [world 2f1906870a] (2026-11-07T11:02:34Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_regen_deferred test_prompt_lock test_focus_lock` → exit 0 · Ran 16 tests in 1.3s (3 jobs, 16 at a time; slowest: PromptLock 1s, FocusLock 1s, RegenDeferred 0s) / OK [ran] [tree cebd47b60e88] [world 2f1906870a] (2026-11-07T11:03:00Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 137fc366f083] (2026-11-07T17:01:16Z)
- (ac 1) `python3 -m unittest plugin/tests/test_regen_deferred.py` → exit 0 · Ran 9 tests in 1.3s (1 jobs, 16 at a time; slowest: RegenDeferred 1s) / OK [ran] [tree 137fc366f083] [world 2f1906870a] (2026-11-07T17:01:27Z)
- (ac 2) `python3 -m unittest plugin/tests/test_prompt_lock.py` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 16 at a time; slowest: PromptLock 2s) / OK [ran] [tree 137fc366f083] [world 2f1906870a] (2026-11-07T17:01:27Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 137fc366f083] (2026-11-07T17:01:27Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 137fc366f083] (2026-11-07T17:01:27Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 137fc366f083] (2026-11-07T17:01:27Z)
## Log
- 2026-11-07T04:34:06Z created
- 2026-11-07T10:54:59Z planned: it has criteria and steps
- 2026-11-07T10:55:00Z set approved=True
- 2026-11-07T10:55:10Z focused
- 2026-11-07T10:55:10Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T11:44:28Z merged worktree-agent-a47e26f3c5804ac09 in merge train
- 2026-11-07T17:01:16Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/core.py', 'plugin/tests/test_regen_deferred.py']
- 2026-11-07T17:01:16Z scope: widened at merge to the reviewed lane's own diff (24d568948), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T17:01:38Z done
- 2026-11-07T17:01:43Z committed 040ef58da (1 file)
- 2026-11-08T17:52:09Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a47e26f3c5804ac09
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3582 [PERFORMANCE M, active, 3 steps] The UserPromptSubmit hook (hooks.py ~1568) holds the project lock across load_briefs,…
- T-3558 [PERFORMANCE M, done, 3 steps] Sampo focus holds the project lock 1.8-7.3 s (sampled from /proc/locks while 8 lanes… — lesson: Do slow reads from an unlocked peek…
- T-2756 [FIX S, done, 1 steps] fm doctor's steer-check hint says 'fm decide … --check CMD --revisited WORDS', but a row… — lesson: Key a dedupe on the stable identifier (…
- decision 2026-11-06: Sync is off until its export is cheap: every state write re-exported all ~3,300 briefs under the project lock (sync.export inside regen_views), so c…
- similar finished tasks took 1–3 steps
## Measurements
lock body with regen_views ~0.08-0.14 s -> 0.006 s (this repo's project, hold.py timer)
## Lessons
- Fix a pattern once in the shared primitive (the lock) rather than in each of its ~50 callers.
## Plan gaps
- failed first: step 1 Write tests, then defer regen_views under lock in core
## Files touched
- plugin/tests/test_regen_deferred.py
- plugin/lib/sampo/core.py
- .fm-scratch/hold.py
- CHANGELOG.md
