---
id: T-5000
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-18T20:12:48Z
updated: 2026-11-22T14:05:30Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-18T21:24:53Z
plan0_scope: []
reviewed_tip: 93f04aadcd658964c14f0c655be9ca01368ae212
lane_stop: merged 2026-11-21T21:02:58Z
verified: strong
unproven: [perf-typed]
---
# write_atomic fsyncs every throwaway hook cache (core.py write_atomic; 138 of 189…
## Raw request
> write_atomic fsyncs every throwaway hook cache (core.py write_atomic; 138 of 189 watchdog samples in a slow hook were inside it): a durable=False path for caches the hooks rebuild
## Interpretation
Reading 1 (chosen): core.write_atomic(path, text) gains durable=True; durable=False skips the fsync (still temp+replace, so no torn file), and the hook caches the hooks rebuild (breaker.json, lock-busy record, leads, seen-marks, outline seen, notes marks in hooks.py) pass durable=False. Reading 2 (ruled out): drop fsync everywhere, because state files (tasks, gates, asks, STATE) must survive a power cut.
## Assumptions (confidence)
## Acceptance criteria
- [x] write_atomic(durable=False) skips fsync, default still fsyncs, content and mode preserved — verify with `python3 plugin/tests/run.py test_core`
- [x] hook cache writes (breaker, lock-busy, leads, seen marks) call durable=False; state writes (gate, asks) do not — verify with `python3 plugin/tests/run.py test_hooks`
## Non-goals
## Approach (options → choice → why)
1) use what exists: add a durable kwarg to write_atomic and switch the cache call sites; likely outcome: slow-hook samples drop, no behaviour change. 2) do less: only the breaker.json site; fails if the other caches still fsync and the hook stays slow. 3) make fsync global-off by env var; fails if a crash loses real state. Choice 1 (90%): smallest, explicit, keeps durable default.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: fsync monkeypatched, count calls for durable True/False; then add kwarg and flip cache sites
## Resume here
## Docs impact
none: internal write helper, no user-facing surface.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 411 tests in 1581.0s (195 jobs, 8 at a time; slowest: Stop 72s, PreToolUse 34s, PromptApprovals 12s; cpu 219.8 s; waited 1563 s of 1581 s wall for a slot (99%), 9657 s summed over jobs; left free slots to others: a priority run 4 s of 1581 s wall) / OK [ran] [tree fb2dce4f30b4] [world c30dcdb9a4] (2026-11-18T22:02:09Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k DurableWrites -k LockBusy -k Lead -k Breaker -k Outline -k Card` → exit 0 · Ran 7 tests in 5.4s (2 jobs, 8 at a time; slowest: LockBusy 2s, DurableWrites 0s; cpu 2.0 s) / OK [ran] [tree fb2dce4f30b4] [world c30dcdb9a4] (2026-11-18T22:02:21Z)
- (ac 1) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 7 tests in 23.8s (7 jobs, 8 at a time; slowest: Migrate 4s, AffectedHubs 1s, HotPathImports 0s; cpu 10.2 s; waited 13 s of 24 s wall for a slot (55%), 58 s summed over jobs); 197 more green in the cache / OK [ran] [tree fb2dce4f30b4] [world c30dcdb9a4] (2026-11-18T22:02:54Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 38 tests in 1473.7s (29 jobs, 8 at a time; slowest: UserPromptSubmit.test_session_is_named_after_its_task 6s, PromptLock 3s, UserPromptSubmit.test_a_session_is_told_the_names_its_claude_code_loaded 3s; cpu 42.7 s; waited 1460 s of 1474 s wall for a slot (99%), 7106 s summed over jobs; left free slots to others: a priority run 2 s of 1474 s wall); 373 more green in the cache / OK [ran] [tree fb2dce4f30b4] [world c30dcdb9a4] (2026-11-18T22:27:31Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the diff and core.py:3241 and hooks.py call sites; checked both named test files exist and assert fsync counts and per-site durable flags.` → Met: durable=True default and durable=False skip are tested with a wrapped os.fsync count, mode and bytes are tested, and breaker, lock-busy, leads, start-seen and cards are asserted durable=False while gate and prompts/asks keep the fsync. [tree 77c633b960fd] (2026-11-19T12:54:23Z)
- (audit edge) `fm-reviewer 2026-11-19: Read every reader of each newly non-durable file (breaker, outline seen, cards, claude-version, healed-boot, session seen mark) for empty or torn content after a power cut.` → Each reader catches OSError/ValueError and falls back (empty dict, empty list, re-run), so a zero-length file after a crash only costs a recomputation; temp-and-replace still prevents torn reads. [tree 77c633b960fd] (2026-11-19T12:54:24Z)
- (audit adversary) `fm-reviewer 2026-11-19: Checked whether durable=False can reach state, guard or gate files, and whether any new path, secret or untrusted text is handled.` → No new input, path or output; _write_gate and the _prompts_path/asks writes keep the durable default. The change touches hooks.py and the breaker, so security_sensitive is set, but I found no bypass. [tree 77c633b960fd] (2026-11-19T12:54:24Z)
- (audit operator) `fm-reviewer 2026-11-19: Counted write_atomic call sites changed in hooks.py and what each does per hook call.` → It removes one fsync per cache write on hot hook paths (_touch_seen, _outline_first, _card_mark, _breaker_set); there is no added cost. The task did not re-measure the 138/189 watchdog share, so the speed-up is claimed but not measured. [tree 77c633b960fd] (2026-11-19T12:54:24Z)
- (audit adversary) `patch-id of the lane's own diff before and after merging trunk (git patch-id --stable)` → met: trunk merged clean and the lane's own patch is unchanged (536a03a429f1cc5bfd78a0a8c6ecae7ef4001240); its earlier fm-reviewer lenses stand [tree c8dd0c789b5a] (2026-11-19T16:46:50Z)
- (ac 1) `python3 plugin/tests/run.py test_core` → ✗ exit 1 · Ran 173 tests in 13.6s (32 jobs, 16 at a time; slowest: ConfidenceRoutes 4s, Migrate 4s, Ledger 3s; cpu 24.8 s); 13 more green in the cache / FAILED (1 classes: test_core.LazyPatterns) [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:09:06Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 440 tests in 82.2s (168 jobs, 16 at a time; slowest: Stop 50s, PreToolUse 28s, Approvals 21s; cpu 243.7 s; waited 27 s of 82 s wall for a slot (33%), 54 s summed over jobs); flaky 1 (red before on these inputs, green now) / OK [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:09:06Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:09:06Z)
- (ac 1) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 146 tests in 33.0s (42 jobs, 16 at a time; slowest: Migrate 3s, Ledger 3s, BriefIndex 2s; cpu 26.3 s; waited 22 s of 33 s wall for a slot (67%), 269 s summed over jobs); 42 more green in the cache / OK [ran] [tree af963a2dbbc8] [world c30dcdb9a4] (2026-11-22T02:01:49Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree af963a2dbbc8] [world c30dcdb9a4] (2026-11-22T02:01:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 93f04aadc)` → as recorded before the merge, after lane tip 93f04aadc [tree af963a2dbbc8] (2026-11-22T02:01:49Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 93f04aadc)` → as recorded before the merge, after lane tip 93f04aadc [tree af963a2dbbc8] (2026-11-22T02:01:49Z)
## Log
- 2026-11-18T20:12:48Z created
- 2026-11-18T20:58:05Z planned: it has criteria and steps
- 2026-11-18T20:59:00Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_core`
- 2026-11-18T20:59:06Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_hooks`
- 2026-11-18T20:59:10Z set status=planned
- 2026-11-18T21:24:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5000.builder.md
- 2026-11-18T21:24:53Z focused
- 2026-11-18T21:24:53Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-18T22:57:18Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T12:54:22Z review nit (LOW) wf_221f8b38-b22-6/plugin/lib/sampo/core.py:3245: Typo introduced by the diff: `d =os.path.dirname(path)` lost its space after `=` (E225 style break; runs fine). Fix: Restore `d = os.path.dirname(path) or "."`.
- 2026-11-19T12:54:22Z review nit (LOW) wf_221f8b38-b22-6/plugin/tests/test_hooks.py:236: The test that state writes keep the fsync greps hooks.py source lines for 'asks.json', '_prompts_path' and 'path, json.dumps(seen[-20:])', which breaks silently on a rename or reformat. Also, no test covers the other sites flipped to durable=False: _outline_first, _touch_seen, _heal_note, wait_timer pidfile, _cc_version. Fix: Assert via the recording mock on the real functions (_prompts_path writers, _touch_seen, _outline_first); drop the source grep.
- 2026-11-19T12:54:22Z review nit (LOW) wf_221f8b38-b22-6/plugin/native/crates/sampo-fast/src/main.rs:43: The _outline_first mirror hash was edited by hand to 249f68c310cb. I could not recompute it, and no evidence shows main.rs was re-checked, though the only change in the function is the durable flag. test_fast_equiv.test_mirrored_python_is_unchanged guards it. Fix: Confirm test_fast_equiv passes in the lane; the change does not affect Rust behaviour.
- 2026-11-19T12:54:23Z review nit (LOW) ~/.claude/foreman/state/projects/foreman-4a056f/tasks/T-5000-write-atomic-fsyncs-every-throwaway-hook-cache-c.md:71: This is a PERFORMANCE task, but NUMBERS says none and the watchdog share was not re-measured, so 'faster' is unmeasured. Fix: Re-run the watchdog sample, or time a hook call before and after, and record the numbers.
- 2026-11-19T16:46:54Z check started on 93f04aadc (pid 856462, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5000.log)
- 2026-11-19T16:58:13Z repo-shape modules green on 93f04aadc: the check runs the rest without the classes
- 2026-11-19T16:58:13Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T18:57:20Z batch check of 8 lanes was cut off on 93f04aadc: each lane is checked alone in turn
- 2026-11-19T21:37:11Z batch check of 8 lanes was cut off on 93f04aadc: each lane is checked alone in turn
- 2026-11-21T21:02:58Z merged worktree-wf_221f8b38-b22-6 in merge train
- 2026-11-21T21:09:06Z land: close refused: T-5000 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_core → ✗ exit 1 · Ran 173 tests in 13.6s (32 jobs, 16 at a time; slowest: ConfidenceRoutes 4s, Migrate 4s, Ledger 3s; cpu 24.8 s); 13 more green in the cache / FAILED (1 classes: test_core.LazyPatterns); test_core.LazyPatterns; final: fm prove --infra → fail install.sh [shellcheck]: exit 1: In install.sh line 109…; i… @ 80afd388d56e 93f04aadc 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:02:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:02:04Z done
- 2026-11-22T02:02:11Z committed 0c23738f9 (1 file)
- 2026-11-22T02:02:14Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_221f8b38-b22-6
- 2026-11-22T14:05:30Z not reverted: test_docs.PluginFiles, test_guard.KnownVars, test_lane_train.PrivateTerm, test_map_room.MapRoom, test_run.EnvClassified already fail on de0383557's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3542 [PERFORMANCE M, done, 3 steps] The Sampo UI's fm ui --json starts about every 3 s and uses most of a core each time… — lesson: A cache key that includes a folder'…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-3727 [FIX M, done, 4 steps] Crash recovery. A reboot at 14:48 right after a merge train left 37 files the train had… — lesson: A write that is not fsynced can reach di…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: Hook caches (breaker, lock-busy record, leads, seen-marks, session and boot marks) are written without an fsync via write_atomic(durable=False), cutting the fsync stalls in slow hooks while state files keep the durable default (T-5000).
TITLE: write_atomic durable=False: hook caches skip the fsync (T-5000)
LESSON: A write helper that always pays for durability taxes every rebuildable cache on a hot path; make durability an explicit per-call choice with the safe default.
NUMBERS: none: the test counts fsync calls (default 1, durable=False 0); the slow-hook watchdog share was not re-measured.
DOCS: none: internal write helper, no user-facing surface.
WHY-NOT-CAUGHT: none: no gate measures per-write fsync cost on the hook path; it only showed up in a watchdog sample of a slow hook.
## Measurements
none: the test counts fsync calls (default 1, durable=False 0); the slow-hook watchdog share was not re-measured.
## Why not caught
none: no gate measures per-write fsync cost on the hook path; it only showed up in a watchdog sample of a slow hook.
## Lessons
- A write helper that always pays for durability taxes every rebuildable cache on a hot path; make durability an explicit per-call choice with the safe default.
## Files touched
- plugin/tests/test_core.py
- plugin/lib/sampo/core.py
- plugin/tests/test_hooks.py
- .fm-scratch/batch.json
- .fm-scratch/hooks.json
- plugin/lib/sampo/hooks.py
- plugin/native/crates/sampo-fast/src/main.rs
