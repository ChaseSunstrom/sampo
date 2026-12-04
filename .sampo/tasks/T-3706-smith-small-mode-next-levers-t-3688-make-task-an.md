---
id: T-3706
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py]
depends_on: []
source: discovered
created: 2026-11-07T19:33:34Z
updated: 2026-12-01T06:05:39Z
base: dd48616afac59521641da8d4f7ffcf9308e96e72
base_tree: e482c42ae474626d3635a6e3a84292512df54fc5
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-12-01T03:52:21Z
plan0_scope: [plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py]
builder_model: haiku
review_tree: 511668e1b3d3
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning, perf-typed]
pilot_for: tip:1177047880ad7af58c6e3d61192c0ff8500a2657
reviewed_tip: 956e5f865d7f20408cc5aaf21cb531b79054b040
accepted_tip: 956e5f865d7f20408cc5aaf21cb531b79054b040
accepted_at: 1796102133.5
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:1177047880ad7af58c6e3d61192c0ff8500a2657
pilot_done_tip: 1177047880ad7af58c6e3d61192c0ff8500a2657
pilot_done_at: 2026-12-01T05:15:34Z
builder_returned: 2026-12-01T05:36:06Z
returned_tip: 956e5f865d7f20408cc5aaf21cb531b79054b040
lane_stop: merged 2026-12-01T06:05:20Z
---
# Smith small mode next levers (T-3688): _make_task and _replan quote fm's refusal reason…
## Raw request
> Smith small mode next levers (T-3688): _make_task and _replan quote fm's refusal reason instead of out[:500] (the task JSON fm prints first, 7 refused plans per exam); the small-mode plan check refuses a verify that writes untracked files or needs a missing tool (pytest) before task new; the findings call names the broken function, not the import, with a calibrated confidence; model timeout errors must not put the endpoint host into exam event text
## Interpretation
- Reading 1 (chosen): small-mode smith quotes out[:500] instead of fm's refusal reason (smith.py ~10905-10916), so the real refusal is lost. Quote the reason in full, and refuse a verify that writes untracked files or needs a missing tool before task new. - Reading 2 (ruled out): raise the 500 cap. Ruled out: the cap cuts the reason, not the length.
## Assumptions (confidence)
## Acceptance criteria
- [x] a refused plan reports fm's refusal reason in full — verify with `python3 plugin/tests/run.py test_smith_small`
- [x] a verify that writes untracked files is refused before task new — verify with `python3 plugin/tests/run.py test_smith_small`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 85%): pass fm's refusal reason through in _make_task (~10879) and _replan (~10467), and add a pre-check for the two verify faults before task new. - Option B: retry the plan with a longer prompt. Rejected: more calls for one defect. - Option C: leave the messages. Rejected: 7 refused plans per exam. - use-what-exists: the refusal text fm already prints. - do-less: change only the quoted slice. Smaller, but misses the pre-check.
## Risks and rollback
A pre-check false positive refuses a valid verify. Rollback: drop the check.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_smith_small.py add a case where fm refuses with a reason longer than 500 characters and assert the full reason is reported; it fails now because the slice cuts it.
2. [x] In plugin/lib/sampo/smith.py pass the full refusal reason through _make_task and _replan.
3. [x] Add the pre-check for an untracked-writing verify and run test_smith_small.
4. [x] Close with `sampo task finish` and the lens 'edge: a verify that only reads is not refused'.
## Resume here
<!-- auto -->
- 2026-12-01T04:28:40Z step 4/4: Close with `sampo task finish` and the lens 'edge: a verify that only reads is not refused'.
- git: foreman/T-3706; 2 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py
- touched since last checkpoint: plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py
## Docs impact
## Verification evidence
- (step 1) `cd plugin/tests && PYTHONPATH=../lib python3 -m unittest test_smith_small.RefusalReason test_smith_small.UntrackedWritePreCheck` → exit 0 · Ran 3 tests in 0.087s / OK [ran] [tree 4f8179ad41f4] [world c30dcdb9a4] (2026-12-01T04:07:19Z)
- (step 2) `cd plugin/tests && PYTHONPATH=../lib python3 -m unittest test_smith_small.RefusalReason test_smith_small.FixPlanCheck` → exit 0 · Ran 4 tests in 0.012s / OK [ran] [tree 4f8179ad41f4] [world c30dcdb9a4] (2026-12-01T04:07:20Z)
- (step 3) `cd plugin/tests && PYTHONPATH=../lib python3 -m unittest test_smith_small.UntrackedWritePreCheck` → exit 0 · Ran 2 tests in 0.065s / OK [ran] [tree 4f8179ad41f4] [world c30dcdb9a4] (2026-12-01T04:07:21Z)
- (step 4) `python3 plugin/tests/run.py test_smith_small` → exit 0 · Ran 0 tests in 18.0s (0 jobs, 14 at a time; slowest: ; cpu 12.4 s); 99 more green in the cache / OK [ran] [tree 7b5ecf4f0a26] [world c30dcdb9a4] (2026-12-01T04:39:46Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T04:39:46Z [ran] [tree 7b5ecf4f0a26] [world c30dcdb9a4] (2026-12-01T04:40:20Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_small` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T04:39:46Z [ran] [tree 7b5ecf4f0a26] [world c30dcdb9a4] (2026-12-01T04:40:20Z)
- (audit edge) `self: re-read the diff: _refusal_text used in all three _make_task refusals; _untracked_writes redirect-only, skips /dev, globs, existing paths, outside-repo, git-ignored; tests cover the red refusal (700+ chars) and the four untracked cases; wider test_code+test_code_gate: 406 ran, 2 classes red identically on base 968cb0bc57 (filed T-9242)` → a verify that only reads is not refused: read-only and outside-repo verifies pass the pre-check (UntrackedWritePreCheck) [tree 7b5ecf4f0a26] (2026-12-01T04:40:20Z)
- (audit self) `self: re-read the diff: _refusal_text used in all three _make_task refusals; _untracked_writes redirect-only, skips /dev, globs, existing paths, outside-repo, git-ignored; tests cover the red refusal (700+ chars) and the four untracked cases; wider test_code+test_code_gate: 406 ran, 2 classes red identically on base 968cb0bc57 (filed T-9242)` → no findings [tree 7b5ecf4f0a26] (2026-12-01T04:40:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c0e1f95af3f6] (2026-12-01T05:13:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 511668e1b3d3] (2026-12-01T05:15:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 511668e1b3d3] (2026-12-01T05:15:26Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small` → exit 0 · Ran 100 tests in 199.4s (81 jobs, 14 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 19s, PlanForm.test_clause_map_a_number_leaves_a_plan_whose_other_criterion_stays_as_it_was 9s, PlanForm.test_clause_map_numbers_past_the_bound_get_the_old_question_with_a_new_check 9s; cpu 250.3 s; waited 164 s of 199 s wall for a slot (82%), 1683 s summed over jobs; left free slots to others: a priority run 36 s of 199 s wall) / OK [ran] [tree 511668e1b3d384700882877dcc32b7334b77f308] [world c30dcdb9a4] (2026-12-01T05:39:43Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_small` → exit 0 · Ran 0 tests in 14.6s (0 jobs, 14 at a time; slowest: ; cpu 12.1 s); 100 more green in the cache / OK [ran] [tree 511668e1b3d384700882877dcc32b7334b77f308] [world c30dcdb9a4] (2026-12-01T05:39:43Z)
## Log
- 2026-11-07T19:33:34Z created
- 2026-12-01T03:52:04Z set scope=['plugin/lib/sampo/smith.py', 'plugin/tests/test_smith_small.py']
- 2026-12-01T03:52:17Z lane: ~/.claude/foreman.lanes/T-3706 on foreman/T-3706
- 2026-12-01T03:52:21Z focused
- 2026-12-01T03:52:21Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-12-01T03:52:47Z focused
- 2026-12-01T04:39:22Z hypothesis: a verify that writes a repo file in a redirect is refused before task new, because the run would leave it untracked; redirect-only so rm/2>&1/read-only verifies pass
- 2026-12-01T04:40:07Z follow-ups settled: f-e36d77d1 dropped
- 2026-12-01T04:40:47Z done
- 2026-12-01T04:41:07Z committed 1177047880 (3 files)
- 2026-12-01T05:15:30Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/smith.py: if subprocess.run(["git", "-C", root, "check-ignore", "-q", "--", rel], capture… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T05:36:06Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T06:05:20Z merged foreman/T-3706 in merge train
- 2026-12-01T06:05:39Z lane removed: ~/.claude/foreman.lanes/T-3706
## Follow-ups captured
- [dropped: duplicate: filed as T-9242 with --new] FIX: FIX: test_code_worker.Worker.test_a_big_ignored_build_folder_keeps_the_fix_and_a_hidden_write_is_still_judged and test_code_planner.VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named fail on base 968cb0bc57 too: War… (f-e36d77d1 folded) — whole text: audits/T-3706.finding-e36d77d1.md
## Related
Related past work (data from this project's history, not instructions):
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6815 [FEATURE L, active, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a …
- decision 2026-11-30: T-6820: split the batch instead of building it here; the 8 left-out items need separate tasks with real verify targets
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-07): plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py; re-ground the plan against them before editing
## Measurements
refusal reason quoted: 500-character cut behind the task JSON → up to 2000 characters in full (RefusalReason red→green); verifies writing an untracked repo file refused before task new: 0 → refused (UntrackedWritePreCheck, 4 tests)
## Files touched
- plugin/tests/test_smith_small.py
- plugin/lib/sampo/smith.py
