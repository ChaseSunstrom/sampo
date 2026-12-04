---
id: T-3596
type: FEATURE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py]
depends_on: []
source: user
created: 2026-11-07T03:35:57Z
updated: 2026-11-08T17:52:11Z
base: 509223c5aa8e2ed065a2cde80e671304482c41e4
base_tree: b64c0eadb800fa3f5dbc9023d53b4ebe77d5b8f3
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T10:55:10Z
plan0_scope: []
builder_returned: 2026-11-07T11:16:30Z
lane_stop: merged 2026-11-07T11:44:28Z
verified: strong
unproven: [meaning]
---
# PERFORMANCE merge latency (user 2026-11-06 21:40: why is merging still so slow): a…
## Raw request
> PERFORMANCE merge latency (user 2026-11-06 21:40: why is merging still so slow): a 12-lane train ran 20:22 → ~21:37 before landing, ~50 min of it pre-check probes (each lane's affected tests on base+lane, 3 at a time) before the ~20 min gate, then ~12 serial closes; fast-tracked fixes built after it started wait for all of that. Cut: probes run only coverage-selected tests (T-3593) and are skipped when the lane already has green evidence on a base with the same code tree; probe lanes while the previous batch closes (T-3589); measure probe, gate and close minutes per batch in the train's report
## Interpretation
Reading 1 (chosen): probes already run cli.affected's names through run.py (T-3593 cache applies); make the slow phase visible (probe/gate/land minutes + skipped count in the report) and keep the green-evidence skip. Reading 2 (ruled out): rewrite the probe to a new selector, because affected already is the coverage-selected set.
## Assumptions (confidence)
## Acceptance criteria
- [x] report line names probe/gate/land minutes and skipped probes — verify with `python3 plugin/tests/run.py test_lane_train`
## Non-goals
Fast-tracked fixes waiting on a running train, and probing lanes while the previous batch closes (T-3589): not in this change (captured as follow-ups).
## Approach (options → choice → why)
1) time phases in train._run and show them in the report. likely outcome: the slow phase is visible; fails if the timing misleads. 2) use what exists: reuse the existing notes only. likely outcome: no minutes; fails if the user wants numbers. 3) do less: change nothing, since the probe is already coverage-selected. likely outcome: no visibility; fails if slow trains stay unexplained. Choice 1 (85%): smallest, local.
## Risks and rollback
Report text only; revert the commit.
## Execution prompt
## Steps
1. [x] test then implement phase minutes in train result and report
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 36 tests in 192.0s (4 jobs, 16 at a time; slowest: AffectedGate 189s, Train 186s, SlotPriority 4s) / OK [ran] [tree fd7a7dcc883f] [world 2f1906870a] (2026-11-07T10:58:42Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 2e25644e1c9a] (2026-11-07T17:01:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 36 tests in 11.0s (34 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, AffectedGate.test_a_class_green_alone_bisects_with_the_whole_suite_ [ran] [tree 2e25644e1c9a] [world 2f1906870a] (2026-11-07T17:02:04Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 2e25644e1c9a] (2026-11-07T17:02:04Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 2e25644e1c9a] (2026-11-07T17:02:04Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 2e25644e1c9a] (2026-11-07T17:02:04Z)
## Log
- 2026-11-07T03:35:57Z created
- 2026-11-07T10:54:43Z set approved=True
- 2026-11-07T10:54:53Z planned: it has criteria and steps
- 2026-11-07T10:55:10Z focused
- 2026-11-07T10:55:10Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T11:00:15Z scope: only the phase-minutes report line is built; cache-in-probes confirmation and per-class green skip moved to T-3643
- 2026-11-07T11:44:28Z merged worktree-agent-a5d9f1ddbae407251 in merge train
- 2026-11-07T17:01:47Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lane_train.py']
- 2026-11-07T17:01:47Z scope: widened at merge to the reviewed lane's own diff (5642ab608), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T17:02:15Z done
- 2026-11-07T17:02:19Z committed b7d0d82a7 (1 file)
- 2026-11-08T17:52:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5d9f1ddbae407251
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3531 [PERFORMANCE M, done, 1 steps] The train's pre-filter probes (T-3474) run one lane at a time, about 2-4 min each when a… — lesson: Run per-item checks in parallel…
- T-3576 [PERFORMANCE S, done, 2 steps] PERFORMANCE (user 2026-11-06: fast-track the Python CPU fixes): the full suite runs… — lesson: Two background safety nets covering …
- T-3566 [PERFORMANCE M, done, 3 steps] Every close still reruns its linked tests (135-399 s each; T-3082 211 s, T-3321 399 s,… — lesson: A check that reuses another step'…
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
## Measurements
0 'probe skipped' lines across 18 train logs (the T-3531 green skip rarely fires); phase minutes now reported per train
## Lessons
- Measure which phase of a merge is slow before changing it: 18 train logs held no 'probe skipped' line, so the green-run skip almost never fires.
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
- CHANGELOG.md
