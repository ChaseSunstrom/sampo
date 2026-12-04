---
id: T-3819
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T03:54:43Z
updated: 2026-11-08T08:07:29Z
base: 765a22b77b22af18a892211fd3de9d0406e32331
base_tree: 071ce7ade6d7c67455589e1ccf1849a17065d3fa
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-08T04:10:07Z
plan0_scope: []
lane_stop: merged 2026-11-08T05:08:31Z
lane_verified: 0d064a20e30a837e14e1863c0f79cdc9c95d47df
verified: strong
---
# sampo lane land's progress line for a hand close names why (the reason was printed only in the final report, hours later)
## Raw request
> sampo lane land's progress line for a hand close names why (the reason was printed only in the final report, hours later)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane left for a hand close prints its reason on its progress line, and a lane whose close lacks a line (DOCS, NUMBERS, LESSON, why not caught) is named before the first train — verify with `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_gap_is_named`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reason on the progress line; test
## Resume here
## Docs impact
none: progress lines of sampo lane land, which no doc lists
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land test_lane_train test_diagnosis test_diff_gates test_task_ergonomics` → exit 0 · Ran 125 tests in 25.3s (20 jobs, 16 at a time; slowest: Land 22s, Train 20s, AffectedGate 15s) / OK [ran] [tree acf478305e48] [world 3c28630d6b] (2026-11-08T04:11:58Z)
- `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_gap_is_named` → ✗ exit 1 · Ran 1 tests in 94.3s (1 jobs, 16 at a time; slowest: Land 3s) / FAILED (1 classes: test_lane_land.Land) (start tree + this task's tests) [ran] [tree acf478305e48] [world 3c28630d6b] (2026-11-08T04:14:22Z)
- `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_gap_is_named` → exit 0 · Ran 1 tests in 41.6s (1 jobs, 16 at a time; slowest: Land 5s) / OK [ran] [tree acf478305e48] [world 3c28630d6b] (2026-11-08T04:14:22Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_gap_is_named` → exit 0 · Ran 1 tests in 7.9s (1 jobs, 16 at a time; slowest: Land 6s) / OK [ran] [tree acf478305e48] [world 3c28630d6b] (2026-11-08T04:14:31Z)
- (audit self) `diff read whole: _field_gaps is _finish_gaps' field half moved out unchanged (125 land/train/finish-gap tests green); _close_gaps reads only the brief (no git, no subprocess) so the pre-train pass costs nothing per lane; the progress line caps the reason at 400 chars; a lane with every line prints nothing extra (tested)` → no issues [tree acf478305e48] (2026-11-08T04:14:45Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_gap_is_named` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Land 1s) / OK [ran] [tree 0767669a0ab7] [world 3c28630d6b] (2026-11-08T08:05:04Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 0767669a0ab7] [world 3c28630d6b] (2026-11-08T08:05:04Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c80425116)` → as recorded before the merge, after lane tip c80425116 [tree 0767669a0ab7] (2026-11-08T08:05:04Z)
## Log
- 2026-11-08T03:54:43Z created
- 2026-11-08T04:07:49Z lane: ~/.claude/foreman.lanes/T-3819 on foreman/T-3819
- 2026-11-08T04:10:07Z focused
- 2026-11-08T04:10:07Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-08T04:11:20Z criterion 1 verify: `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_before_the_next_train` → `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_gap_is_named`
- 2026-11-08T04:11:20Z criterion 1 text: a lane left for a hand close prints its reason on its progress line → a lane left for a hand close prints its reason on its progress line, and a lane whose close lacks a line (DOCS, NUMBERS, LESSON, why not caught) is named before the first train
- 2026-11-08T05:08:31Z merged foreman/T-3819 in merge train
- 2026-11-08T05:09:49Z verified: the full suite is green on 1c74379ca, which contains 0d064a20e
- 2026-11-08T08:07:25Z done
- 2026-11-08T08:07:28Z committed ba389e7ba (1 file)
- 2026-11-08T08:07:29Z lane removed: ~/.claude/foreman.lanes/T-3819
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3500 [FEATURE M, done, 4 steps] Sampo lands its own lanes: the builder's return records the changelog line, lesson and numbers, and sampo lane land trains, closes, par…
- T-3478 [FEATURE S, done, 1 steps] Self-check: the landing rate: N finished lanes wait, M landed in the last 2 h (minutes each), the pile clears in H hours at that rate; …
- T-3596 [FEATURE M, done, 1 steps] PERFORMANCE merge latency (user 2026-11-06 21:40: why is merging still so slow): a… — lesson: Measure which phase of a merge is slow be…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
## Close fields
CHANGELOG: sampo lane land names, before its first train, each lane whose close will be refused for a missing line (DOCS, NUMBERS, LESSON, why not caught), so the line can be added while the gates run, and each hand close's progress line says why, not only the final report hours later (T-3819)
TITLE: sampo lane land names close gaps up front and on each hand close line (T-3819)
LESSON: A reason a long job only prints in its final report is a reason nobody acts on until the job is over; print it where the event happens.
DOCS: none: progress lines of sampo lane land, which no doc lists
## Lessons
- A reason a long job only prints in its final report is a reason nobody acts on until the job is over; print it where the event happens.
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_land.py
