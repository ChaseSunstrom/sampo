---
id: T-3805
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T01:46:14Z
updated: 2026-11-08T04:07:14Z
base: 3d198acb624fc1e6a38489eab38031dc484b77ac
base_tree: 8c33d1d5a3172f0bec9a9048b251dea895d898f9
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T02:51:33Z
plan0_scope: []
lane_stop: merged 2026-11-08T03:34:54Z
lane_verified: 53409e64ebc06dbf067c29729724e73fc509123d
verified: strong
---
# Sampo task set: --section is repeatable and its help says each takes the --text (or…
## Raw request
> sampo task set: --section is repeatable and its help says each takes the --text (or --file) after it, but --file isn't: four --section/--file pairs fail with 'each --section needs its own --text: 4 section(s), 0 text(s)'; make --file append like --text
## Interpretation
sampo task set ID --section A --file a --section B --file b fills both sections, each from its own file, as its help says; mixed or unequal pairs are refused as before.
## Assumptions (confidence)
## Acceptance criteria
- [x] Two --section/--file pairs in one sampo task set both land; the --text pairing and its refusal are unchanged — verify with `nice -n 10 python3 plugin/tests/run.py test_cli -k several_sections_in_one_call`
## Non-goals
- Mixing --text and --file in one call.
## Approach (options → choice → why)
1. --file action="append"; _section_pairs reads one file per --section when no --text is given.
2. A custom argparse action that reads each file into the --text list in order: also allows mixing, but reads files at parse time (errors before the brief is found) for a mix nobody has needed.
3. Fix the help text only: the multi-file call stays impossible.

Choice 1 (90%): two lines at the one place the pairs are made; the help already promises it.
## Risks and rollback
## Execution prompt
## Steps
1. [x] --file appends; pairs per --section; test
## Resume here
## Docs impact
none: the help already described it
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_cli -k several_sections_in_one_call` → ✗ exit 1 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: SetLists 0s) / FAILED (1 classes: test_cli.SetLists) [ran] [tree 62c5c91c047a] [world 3c28630d6b] (2026-11-08T02:53:03Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_cli -k several_sections_in_one_call` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: SetLists 0s) / OK [ran] [tree 781049c9d9a6] [world 3c28630d6b] (2026-11-08T02:53:13Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_cli -k several_sections_in_one_call` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: SetLists 0s) / OK [ran] [tree 781049c9d9a6] [world 3c28630d6b] (2026-11-08T02:53:40Z)
- `python3 plugin/tests/run.py test_cli -k several_sections_in_one_call` → ✗ exit 1 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: SetLists 0s) / FAILED (1 classes: test_cli.SetLists) (start tree + this task's tests) [ran] [tree 781049c9d9a6] [world 3c28630d6b] (2026-11-08T02:53:44Z)
- `python3 plugin/tests/run.py test_cli -k several_sections_in_one_call` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: SetLists 0s) / OK [ran] [tree 781049c9d9a6] [world 3c28630d6b] (2026-11-08T02:53:44Z)
- (audit self) `read the diff: --file appends, _section_pairs reads one per --section when no --text; test_cli and test_brief green; no other reader of task set's --file` → no issues [tree 781049c9d9a6] (2026-11-08T02:53:55Z)
- (audit edge) `mixed --text and --file, or unequal counts, still refuse with the old message; a single --section --file works as before` → no issues [tree 781049c9d9a6] (2026-11-08T02:53:55Z)
- (audit intent) `four --section/--file pairs in one call now land` → no issues [tree 781049c9d9a6] (2026-11-08T02:53:55Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_cli -k several_sections_in_one_call` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: SetLists 0s) / OK [ran] [tree efb9d69ae63c] [world 3c28630d6b] (2026-11-08T04:07:01Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a384160ff)` → as recorded before the merge, after lane tip a384160ff [tree efb9d69ae63c] (2026-11-08T04:07:01Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a384160ff)` → as recorded before the merge, after lane tip a384160ff [tree efb9d69ae63c] (2026-11-08T04:07:01Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a384160ff)` → as recorded before the merge, after lane tip a384160ff [tree efb9d69ae63c] (2026-11-08T04:07:01Z)
## Log
- 2026-11-08T01:46:14Z created
- 2026-11-08T02:51:32Z lane: ~/.claude/foreman.lanes/T-3805 on foreman/T-3805
- 2026-11-08T02:51:32Z planned: it has criteria and steps
- 2026-11-08T02:51:33Z focused
- 2026-11-08T02:51:33Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T03:34:54Z merged foreman/T-3805 in merge train
- 2026-11-08T03:36:44Z verified: the full suite is green on b69c1086f, which contains 53409e64e
- 2026-11-08T04:07:10Z done
- 2026-11-08T04:07:12Z committed 192b6fdbe (1 file)
- 2026-11-08T04:07:14Z lane removed: ~/.claude/foreman.lanes/T-3805
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-1518-review: Verdict:** approve with nits. I found nothing in `--repeat` that forges or weakens evidence. The canary has two real weaknesses. I had no shell, …
- T-2789 [CLEAN S, done, 2 steps] The verify-phrase parsing lives in four places (task new --ac, task ac add, task ac edit…
- T-1124 [FIX S, done, 1 steps] Fm task set ID --section A --text x --section B --text y applies only the last pair silent — lesson: A repeated flag without action=append …
- decision 2026-11-03: [outward] [cites: user steer 2026-11-03: picked 1 Kirjokansi, then 'I like both 1 and 2'] Sampo's look is Kirjokansi fused with Ilmarinen's forge: t…
- similar finished tasks took 1–2 steps
## Close fields
CHANGELOG: sampo task set ID --section A --file a --section B --file b fills both sections, each from its own file, as its help said; only the last --file was kept before (T-3805)
TITLE: sampo task set: one --file per --section (T-3805)
LESSON: A repeatable flag's partner must be repeatable too, or the pairing its help promises silently keeps the last value.
NUMBERS: none: no metric moves
DOCS: none: the help already described it
## Measurements
none: no metric moves
## Lessons
- A repeatable flag's partner must be repeatable too, or the pairing its help promises silently keeps the last value.
## Plan gaps
- failed first: step 1 --file appends; pairs per --section; test
## Files touched
- CHANGELOG.md
