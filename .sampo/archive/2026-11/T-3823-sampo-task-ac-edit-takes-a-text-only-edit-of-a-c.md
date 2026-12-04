---
id: T-3823
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T04:15:18Z
updated: 2026-11-08T08:17:25Z
base: 1c74379ca66e8f0ce23ec99efc855d26cbffbf6a
base_tree: 51740874556099898cd8f6a1d774fd753acc9cba
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-08T04:22:44Z
plan0_scope: []
lane_stop: merged 2026-11-08T05:25:55Z
lane_verified: 4960d0e729836a6e1993af1b556abb343671dcde
verified: strong
---
# sampo task ac edit takes a text-only edit of a criterion with evidence when its verify command stays the same (the T-3699 builder couldn't correct 'six panels' to nine)
## Raw request
> sampo task ac edit takes a text-only edit of a criterion with evidence when its verify command stays the same (the T-3699 builder couldn't correct 'six panels' to nine)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a text-only edit of a checked criterion is applied and logged; a verify change is still refused — verify with `nice -n 10 python3 plugin/tests/run.py test_task_ergonomics -k ac_text_edit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] allow the edit in Brief.edit_ac when verify is None or equals the old one; test both ways
## Resume here
## Docs impact
none: the refusal's scope narrows, no doc describes it
## Verification evidence
- `nice -n 10 python3 plugin/tests/run.py test_task_ergonomics -k ac_text_edit` → ✗ exit 1 · Ran 2 tests in 2.4s (2 jobs, 16 at a time; slowest: TaskErgonomics 0s, SplitVerify 0s) / FAILED (2 classes: test_task_ergonomics.SplitVerify, test_task_ergonomics.TaskErgonomics) (start tree + this task's tests) [ran] [tree 5cd5f7e4942e] [world 3c28630d6b] (2026-11-08T04:23:25Z)
- `nice -n 10 python3 plugin/tests/run.py test_task_ergonomics -k ac_text_edit` → exit 0 · Ran 2 tests in 0.7s (2 jobs, 16 at a time; slowest: SplitVerify 0s, TaskErgonomics 0s) / OK [ran] [tree 5cd5f7e4942e] [world 3c28630d6b] (2026-11-08T04:23:25Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_task_ergonomics -k ac_text_edit` → exit 0 · Ran 2 tests in 0.7s (2 jobs, 16 at a time; slowest: SplitVerify 0s, TaskErgonomics 0s) / OK [ran] [tree 5cd5f7e4942e] [world 3c28630d6b] (2026-11-08T04:23:26Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_task_ergonomics test_cli_ergonomics` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ); 46 more green in the cache / OK [ran] [tree 5cd5f7e4942e] [world 3c28630d6b] (2026-11-08T04:23:27Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_task_ergonomics.TaskErgonomics` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ); 16 more green in the cache / OK [ran] [tree 5cd5f7e4942e] [world 3c28630d6b] (2026-11-08T04:23:33Z)
- (audit self) `diff read whole: only a criterion with a verify command whose verify stays (None or the same) may change words; a verify change, a text carrying a different verify (:: false) and a typed-evidence criterion (no verify) stay refused; the text change is logged (criterion N text: old → new) as before; 46 ergonomics tests green` → no issues [tree 5cd5f7e4942e] (2026-11-08T04:23:39Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_task_ergonomics -k ac_text_edit` → exit 0 · Ran 2 tests in 7.2s (2 jobs, 16 at a time; slowest: TaskErgonomics 0s, SplitVerify 0s) / OK [ran] [tree 4d5338337db0] [world 3c28630d6b] (2026-11-08T08:14:01Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fe737e908)` → as recorded before the merge, after lane tip fe737e908 [tree 4d5338337db0] (2026-11-08T08:14:01Z)
## Log
- 2026-11-08T04:15:18Z created
- 2026-11-08T04:22:21Z lane: ~/.claude/foreman.lanes/T-3823 on foreman/T-3823
- 2026-11-08T04:22:44Z focused
- 2026-11-08T04:22:44Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-08T05:25:55Z merged foreman/T-3823 in merge train
- 2026-11-08T05:27:28Z verified: the full suite is green on e40817720, which contains 4960d0e72
- 2026-11-08T08:17:17Z done
- 2026-11-08T08:17:19Z committed ceffd4d9a (1 file)
- 2026-11-08T08:17:25Z lane removed: ~/.claude/foreman.lanes/T-3823
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-3699-review: Verdict:** approve with nits. The one finding that matters is an unmeasured cost on an idle Board: it reads every collector every 30 s and redraw…
- T-2768 [CLEAN M, done, 3 steps] The skills, commands and output style say Sampo (T-2742 step 5b): every prose Foreman in plugin/skills, plugin/commands and plugin/output…
- T-2786 [FIX S, done, 1 steps] fm task ac ID edit N --text reads a verify command typed in the text: 'TEXT :: CMD' (as add and task new take it) or a trailing '— verify w…
- decision 2026-10-06: fm task ac edit (T-0333) kept but limited to criteria with no evidence and logged (T-0342), reconciling the 2026-10-04 drop of T-0305: planning-time…
## Close fields
CHANGELOG: sampo task ac edit corrects the words of a criterion that already has evidence when its verify command stays the same (logged), so a brief can say what was built; a changed check is still refused (T-3823)
TITLE: Criterion words can be corrected after evidence; the check stays (T-3823)
LESSON: A lock meant to protect a check should lock the check, not the words around it.
DOCS: none: the refusal's scope narrows, no doc describes it
## Lessons
- A lock meant to protect a check should lock the check, not the words around it.
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/core.py
- plugin/tests/test_task_ergonomics.py
